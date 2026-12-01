# /// script
# requires-python = ">=3.11"
# dependencies = ["tree-sitter==0.25.2", "tree-sitter-typescript==0.23.2", "tree-sitter-javascript==0.25.0"]
# ///
"""Report direct import sites of changed exported contracts, never guessed callers."""

import hashlib
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
from pathlib import Path

from tree_sitter import Language, Parser
import tree_sitter_javascript as js
import tree_sitter_typescript as ts

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import (
    HookOutput,
    PostToolUseInput,
    PostToolUseOutput,
    exit,
    load_toml,
    read_input_as,
)

SUFFIXES = {".js", ".jsx", ".ts", ".tsx"}
LANG = {".ts": ts.language_typescript, ".tsx": ts.language_tsx}
EDIT_TOOLS = {"Edit", "ApplyPatch", "Create"}
MAX_BYTES = 512 * 1024
CONFIG = Path(__file__).resolve().parents[2] / "configs/droid.toml"


def syntax(path, text):
    return (
        Parser(Language(LANG.get(path.suffix, js.language)()))
        .parse(text.encode())
        .root_node
    )


def tokens(node, omit=None):
    if node == omit or node.type in {"comment", ";", ","}:
        return ()
    if not node.children:
        return (node.text,)
    return tuple(t for child in node.children for t in tokens(child, omit))


def contracts(path, text):
    root = syntax(path, text)
    if root.has_error:
        raise ValueError("incomplete syntax")
    found = {}
    for export in root.named_children:
        if export.type != "export_statement":
            continue
        decl = export.child_by_field_name("declaration")
        if not decl:
            continue
        for node in (
            decl.named_children if decl.type == "lexical_declaration" else [decl]
        ):
            name = node.child_by_field_name("name")
            if not name or not re.fullmatch(rb"[a-zA-Z_$][\w$]{0,79}", name.text):
                continue
            if node.type in {"interface_declaration", "type_alias_declaration"}:
                signature = tokens(node)
            elif node.type in {
                "function_declaration",
                "function_signature",
                "generator_function_declaration",
            }:
                signature = tokens(node, node.child_by_field_name("body"))
            elif node.type == "variable_declarator":
                value = node.child_by_field_name("value")
                if node.child_by_field_name("type"):
                    signature = tokens(node, value)
                elif value and value.type in {"arrow_function", "function_expression"}:
                    signature = tokens(node, value.child_by_field_name("body"))
                else:
                    continue
            else:
                continue
            key = (
                "default"
                if any(c.type == "default" for c in export.children)
                else name.text.decode()
            )
            found.setdefault(key, []).append(signature)
    return found


def patch_files(patch):
    """Invert only uniquely matched, in-place hunks against the just-written file."""
    entries = {}
    path = None
    for line in patch.splitlines():
        if m := re.fullmatch(r"\*\*\* (Update|Add|Delete) File: (.+)", line):
            path = m[2]
            entries[path] = [[]] if m[1] == "Update" else []
        elif line.startswith("*** Move to: ") and path:
            entries[path] = entries[line[13:]] = []
        elif path and entries[path]:
            if line.startswith("@@"):
                entries[path].append([])
            elif line.startswith((" ", "+", "-")):
                entries[path][-1].append(line)
    return entries


def before(current, hunks):
    lines = current.split("\n")
    for h in reversed(hunks):
        if not h:
            continue
        new = [s[1:] for s in h if s[0] != "-"]
        old = [s[1:] for s in h if s[0] != "+"]
        if not new:
            return None
        matches = [
            i
            for i, line in enumerate(lines)
            if line == new[0] and lines[i : i + len(new)] == new
        ]
        if len(matches) != 1:
            return None
        i = matches[0]
        lines[i : i + len(new)] = old
    return "\n".join(lines)


def edits(event):
    if event.tool_name != "Script":
        return [(event.tool_name, event.tool_input)]
    # Script's nested calls do not fire PostToolUse. Match the actual outer
    # invocation and its successful child records, never parse JS or stdout.
    path = Path(event.transcript_path)
    if path.name != f"{event.session_id}.jsonl":
        return []
    with path.open("rb") as f:
        start = max(0, f.seek(0, 2) - 2 * MAX_BYTES)
        f.seek(start)
        if start:
            f.readline()
        rows = [
            json.loads(line).get("message", {}) for line in f if line.endswith(b"\n")
        ]
    blocks = [b for row in rows for b in row.get("content", []) if isinstance(b, dict)]
    # Only an outstanding matching call: completed or ambiguous batches are unsafe.
    outcomes = {
        b["tool_use_id"]: not b.get("is_error")
        for b in blocks
        if b.get("type") == "tool_result"
    }
    outer = [
        b["id"]
        for b in blocks
        if b.get("name") == "Script"
        and b.get("input") == event.tool_input
        and b["id"] not in outcomes
    ]
    if len(outer) != 1:
        return []
    return [
        (b["name"], b["input"])
        for b in blocks
        if b.get("name") in EDIT_TOOLS
        and outcomes.get(b.get("id"))
        and b.get("script_execution", {}).get("outer_tool_use_id") == outer[0]
    ]


def resolved_module(parent, spec):
    if not spec.startswith(("./", "../")):
        return None
    p = parent / spec
    candidates = [p]
    if p.suffix == ".js":
        candidates += [p.with_suffix(ext) for ext in (".ts", ".tsx")]
    if p.suffix not in SUFFIXES:
        candidates += [Path(f"{p}{ext}") for ext in SUFFIXES] + [
            p / f"index{ext}" for ext in SUFFIXES
        ]
    hits = [entry.resolve() for entry in candidates if entry.is_file()]
    return hits[0] if len(hits) == 1 else None


def import_sites(root, target, names, excluded):
    # Restrict disk reads to plausible quoted relative imports, before parsing.
    stem = re.escape(target.stem)
    if target.stem == "index":
        stem = rf"(?:index|{re.escape(target.parent.name)})"
    pattern = rf"""['"]\.[^'"\n]*/{stem}(?:\.[tj]sx?)?['"]"""
    result = subprocess.run(
        [
            "/usr/bin/rg",
            "--no-config",
            "--files-with-matches",
            "--null",
            "--max-filesize",
            "512K",
            "--glob",
            "*.{ts,tsx,js,jsx}",
            "--glob",
            "!**/node_modules/**",
            "--",
            pattern,
            ".",
        ],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=1,
    )
    if result.returncode != 0:
        return []
    files = result.stdout.rstrip(b"\0").split(b"\0")
    found = []
    for raw in sorted(files):
        p = (root / os.fsdecode(raw)).resolve()
        if p in excluded or not p.is_relative_to(root):
            continue
        if (
            not str(p.relative_to(root)).isprintable()
            or len(str(p.relative_to(root))) > 200
        ):
            continue
        for stmt in syntax(p, p.read_text()).named_children:
            if stmt.type != "import_statement":
                continue
            src = stmt.child_by_field_name("source")
            if not src or resolved_module(p.parent, src.text[1:-1].decode()) != target:
                continue
            for clause in stmt.named_children:
                if clause.type != "import_clause":
                    continue
                for child in clause.named_children:
                    bindings = [
                        (n.child_by_field_name("name"), n)
                        for n in child.named_children
                        if n.type == "import_specifier"
                    ]
                    if child.type == "identifier" and "default" in names:
                        found.append(
                            (
                                "default",
                                str(p.relative_to(root)),
                                child.start_point.row + 1,
                            )
                        )
                    found.extend(
                        (
                            n.text.decode(),
                            str(p.relative_to(root)),
                            site.start_point.row + 1,
                        )
                        for n, site in bindings
                        if n and n.text.decode() in names
                    )
    return found


def notice(event):
    calls = edits(event)
    if not calls:
        return None
    changes = {}
    for tool, args in calls:
        if tool == "ApplyPatch":
            entries = patch_files(args.get("input", ""))
        elif tool in EDIT_TOOLS and args.get("file_path"):
            entries = {args["file_path"]: args if tool == "Edit" else None}
        else:
            continue
        for name, edit in entries.items():
            p = (Path(event.cwd) / name).resolve()
            changes[p] = None if p in changes else edit
    if not any(e and p.suffix in SUFFIXES for p, e in changes.items()):
        return None
    root = Path(
        subprocess.check_output(
            ["/usr/bin/git", "rev-parse", "--show-toplevel"],
            cwd=event.cwd,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=0.3,
        ).strip()
    ).resolve()
    spots, signatures = [], []
    for p, edit in changes.items():
        if (
            not edit
            or p.suffix not in SUFFIXES
            or not p.is_relative_to(root)
            or p.stat().st_size > MAX_BYTES
        ):
            continue
        current = p.read_text()
        if isinstance(edit, dict):
            new = edit.get("new_str")
            old = (
                current.replace(new, edit["old_str"], 1)
                if new and current.count(new) == 1
                else None
            )
        else:
            old = before(current, edit)
        if old is None:
            continue
        previous, now = contracts(p, old), contracts(p, current)
        changed = {n for n in previous if previous[n] != now.get(n)}
        if changed:
            sites = import_sites(root, p, changed, changes)
            spots.extend(sites)
            signatures.extend(
                (str(p.relative_to(root)), n, now.get(n))
                for n in sorted({s[0] for s in sites})
            )
    if not spots or not event.session_id:
        return None
    spots = sorted(set(spots))
    fingerprint = hashlib.sha256(
        repr(
            (event.session_id, root, signatures, sorted({(n, p) for n, p, _ in spots}))
        ).encode()
    ).digest()
    store = Path.home() / ".cache/agents/code-impact"
    store.mkdir(mode=0o700, parents=True, exist_ok=True)
    with sqlite3.connect(store / "notices.sqlite", timeout=0.05) as db:
        db.execute("CREATE TABLE IF NOT EXISTS notices (key BLOB UNIQUE)")
        if not db.execute(
            "INSERT OR IGNORE INTO notices VALUES (?)", (fingerprint,)
        ).rowcount:
            return None
        db.execute("DELETE FROM notices WHERE rowid <= last_insert_rowid() - 2048")
    locations = ", ".join(f"{n} → {p}:{line}" for n, p, line in spots[:3])
    more = f" (+{len(spots) - 3} more)" if len(spots) > 3 else ""
    return (
        f"Export contract changed. Direct imports outside this edit: {locations}{more}."
    )


def budget_elapsed(*_):
    raise TimeoutError("impact analysis budget exhausted")


if __name__ == "__main__":
    try:
        signal.signal(signal.SIGALRM, budget_elapsed)
        signal.setitimer(signal.ITIMER_REAL, 1.25)
        cfg = load_toml(CONFIG)["hooks"]["post_tool_use"]["code_impact"]
        msg = notice(read_input_as(PostToolUseInput)) if cfg.get("enabled") else None
    except Exception:
        msg = None  # Advisory only: unknown payload, unavailable parser/index or stale file.
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
    exit(
        output=HookOutput(
            suppress_output=True,
            hook_specific_output=PostToolUseOutput(additional_context=msg),
        )
    )
