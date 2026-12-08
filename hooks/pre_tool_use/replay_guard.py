#!/usr/bin/env python3
"""Deny shipping unproven skill or AGENTS.md changes in a skill-replay repo.

Blocks `git push` and `gh pr create` when the branch changes `skills/<name>/`
(outside `tests/`) or `AGENTS.md` without verifiable `skill-replay` proof for
each changed target's exact file content:

- at least one scenario committed in `tests/skills/replay/<target>/` moved on
  this revision (`admit`, or `run` beating a real control), and
- every scenario committed for `<target>` passed `skill-replay` on this
  revision (no unchecked regressions).

Checks committed `base...HEAD` (and working-tree changes when `git commit`
precedes `git push` in the same command). Fails open on non-replay repos,
missing base refs, unresolved paths, or hook errors.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import (  # type: ignore
    HookInputError,
    PreToolUseInput,
    exit,
    get_toml_section,
    load_toml,
    read_input_as,
)
from utils.shell import (  # type: ignore
    ASSIGNMENT_RE,
    normalize_tokens,
    segments,
    strip_heredocs,
    tokenize,
)

HOOK_EVENT = "PreToolUse"
AGENTS = "AGENTS.md"
PROOF_FILE = "skill-replay-proof.json"
BANK_REL = Path("tests/skills/replay")
RUNNER_REL = Path("scripts/skill-replay")

_KEYWORDS = {"do", "then", "else", "elif", "while", "until", "if", "{", "(", "!"}
_PREFIXES = {"command", "exec", "time", "nohup", "env"}
_SHELL_VAR_RE = re.compile(
    r"\$(?:\{(?P<braced>[A-Za-z_][A-Za-z0-9_]*)\}|(?P<plain>[A-Za-z_][A-Za-z0-9_]*))"
)
_GIT_VALUE_FLAGS = {
    "-C",
    "-c",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--config-env",
}
_DELETE_FLAGS = {"-d", "--delete", "-n", "--dry-run"}


def _expand_path(raw: str, env_vars: dict[str, str], base: Path) -> Path | None:
    expanded = _SHELL_VAR_RE.sub(
        lambda m: env_vars.get(m.group("braced") or m.group("plain"), m.group(0)),
        raw,
    )
    if "$" in expanded:
        return None
    path = Path(expanded).expanduser()
    return path if path.is_absolute() else (base / path).resolve()


def _strip_prefix(tokens: list[str]) -> tuple[list[str], dict[str, str]]:
    idx = 0
    assignments: dict[str, str] = {}
    while idx < len(tokens):
        tok = tokens[idx]
        if tok in _KEYWORDS or tok in _PREFIXES:
            idx += 1
            continue
        if ASSIGNMENT_RE.fullmatch(tok):
            k, v = tok.split("=", 1)
            assignments[k] = v
            idx += 1
            continue
        break
    return tokens[idx:], assignments


def _git_subcommand(args: list[str]) -> tuple[str | None, list[str], str | None]:
    """Return (subcommand, subcommand_args, -C dir) for a git invocation."""
    c_dir: str | None = None
    idx = 0
    while idx < len(args):
        tok = args[idx]
        if tok == "-C" and idx + 1 < len(args):
            c_dir = args[idx + 1]
            idx += 2
            continue
        if tok.startswith("-C") and len(tok) > 2:
            c_dir = tok[2:]
            idx += 1
            continue
        if tok in _GIT_VALUE_FLAGS and idx + 1 < len(args):
            idx += 2
            continue
        if tok.startswith("-"):
            idx += 1
            continue
        return tok, args[idx + 1 :], c_dir
    return None, [], c_dir


def _is_non_shipping_push(push_args: list[str]) -> bool:
    if any(a in _DELETE_FLAGS for a in push_args):
        return True
    positionals = [a for a in push_args if not a.startswith("-")]
    # `git push origin :branch` deletes a remote ref without pushing commits.
    return len(positionals) >= 2 and all(ref.startswith(":") for ref in positionals[1:])


def _gh_pr_create_repo(args: list[str]) -> tuple[bool, str | None]:
    """Return (is_pr_create, explicit_repo) for a `gh` invocation."""
    repo: str | None = None
    positionals: list[str] = []
    idx = 0
    while idx < len(args):
        tok = args[idx]
        if tok in ("-R", "--repo") and idx + 1 < len(args):
            repo = args[idx + 1]
            idx += 2
            continue
        if tok.startswith("--repo="):
            repo = tok.split("=", 1)[1]
            idx += 1
            continue
        if tok.startswith("-"):
            idx += 1
            continue
        positionals.append(tok)
        idx += 1
    return positionals[:2] == ["pr", "create"], repo


def _parse_ship_targets(
    command: str, fallback_cwd: Path
) -> list[tuple[Path, str | None, bool, list[list[str]]]]:
    """Return [(cwd, gh_repo_override, has_preceding_commit, preceding_adds)] for each ship segment."""
    env_vars = dict(os.environ)
    cwd = fallback_cwd
    has_commit = False
    preceding_adds: list[list[str]] = []
    ships: list[tuple[Path, str | None, bool, list[list[str]]]] = []

    for seg in segments(tokenize(strip_heredocs(command))):
        norm = normalize_tokens(seg)
        head, assigns = _strip_prefix(norm)
        if not head:
            env_vars.update(assigns)
            continue
        merged_env = {**env_vars, **assigns}
        cmd_name = Path(head[0]).name

        if cmd_name == "cd" and len(head) >= 2 and head[1] != "-":
            target = _expand_path(head[1], merged_env, cwd)
            if target is not None:
                cwd = target
            continue

        if cmd_name == "git":
            sub, sub_args, c_dir = _git_subcommand(head[1:])
            if sub == "add":
                preceding_adds.append(sub_args)
            elif sub == "commit":
                has_commit = True
            elif sub == "push" and not _is_non_shipping_push(sub_args):
                ship_cwd = (
                    _expand_path(c_dir, merged_env, cwd) if c_dir is not None else cwd
                )
                if ship_cwd is not None:
                    ships.append((ship_cwd, None, has_commit, list(preceding_adds)))
            continue

        if cmd_name == "gh":
            is_create, repo_flag = _gh_pr_create_repo(head[1:])
            if is_create:
                ships.append((cwd, repo_flag, has_commit, list(preceding_adds)))

    return ships


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def _git_bytes(cwd: Path, *args: str) -> bytes | None:
    res = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        check=False,
    )
    return res.stdout if res.returncode == 0 else None


def _origin_slug(repo: Path) -> str | None:
    res = _git(repo, "remote", "get-url", "origin")
    if res.returncode != 0:
        return None
    url = res.stdout.strip().removesuffix(".git")
    m = re.search(r"[:/]([^/:]+/[^/:]+)$", url)
    return m.group(1).lower() if m else None


def _base_ref(repo: Path) -> str | None:
    head = _git(repo, "symbolic-ref", "refs/remotes/origin/HEAD")
    if head.returncode == 0 and head.stdout.strip().startswith("refs/remotes/"):
        return head.stdout.strip().removeprefix("refs/remotes/")
    for ref in ("origin/main", "origin/master"):
        if _git(repo, "rev-parse", "--verify", "--quiet", ref).returncode == 0:
            return ref
    return None


def _path_to_target(rel: str) -> str | None:
    if rel == AGENTS:
        return AGENTS
    parts = Path(rel).parts
    if len(parts) < 3 or parts[0] != "skills":
        return None
    if parts[2] == "tests" or "__pycache__" in parts or rel.endswith(".pyc"):
        return None
    return parts[1]


def _is_skill_behavior_path(rel: str, target: str) -> bool:
    if target == AGENTS:
        return rel == AGENTS
    parts = Path(rel).parts
    if len(parts) < 3 or parts[0] != "skills" or parts[1] != target:
        return False
    return (
        parts[2] != "tests" and "__pycache__" not in parts and not rel.endswith(".pyc")
    )


def _committed_target_digest(repo: Path, target: str) -> str | None:
    """SHA-256 of a target's committed HEAD behavior files (matches skill-replay)."""
    spec = AGENTS if target == AGENTS else f"skills/{target}"
    raw = _git_bytes(repo, "ls-tree", "-r", "-z", "HEAD", "--", spec)
    if not raw:
        return None
    entries: list[tuple[str, str, str]] = []
    for rec in raw.split(b"\0"):
        if not rec:
            continue
        meta, _, path_b = rec.partition(b"\t")
        mode, kind, oid = meta.decode().split(" ", 2)
        if kind != "blob":
            continue
        rel = path_b.decode()
        if _is_skill_behavior_path(rel, target):
            entries.append((rel, mode, oid))
    if not entries:
        return None
    entries.sort(key=lambda item: item[0])
    h = hashlib.sha256()
    for rel, mode, oid in entries:
        data = _git_bytes(repo, "cat-file", "blob", oid)
        if data is None:
            return None
        flag = "x" if mode == "100755" else "-"
        h.update(f"{rel}\0{flag}\0{len(data)}\0".encode())
        h.update(data)
    return h.hexdigest()


def _worktree_target_digest(repo: Path, target: str) -> str | None:
    """SHA-256 of a target's working-tree behavior files (matches skill-replay)."""
    entries: list[tuple[str, bool, bytes]] = []
    if target == AGENTS:
        p = repo / AGENTS
        if not p.is_file():
            return None
        entries.append((AGENTS, bool(p.stat().st_mode & 0o111), p.read_bytes()))
    else:
        root = repo / "skills" / target
        if not root.is_dir():
            return None
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(repo).as_posix()
            if _is_skill_behavior_path(rel, target):
                entries.append((rel, bool(p.stat().st_mode & 0o111), p.read_bytes()))
    if not entries:
        return None
    entries.sort(key=lambda item: item[0])
    h = hashlib.sha256()
    for rel, is_exec, data in entries:
        flag = "x" if is_exec else "-"
        h.update(f"{rel}\0{flag}\0{len(data)}\0".encode())
        h.update(data)
    return h.hexdigest()


def _committed_scenarios(repo: Path, target: str) -> set[str]:
    prefix = f"{BANK_REL.as_posix()}/{target}"
    res = _git(repo, "ls-tree", "-r", "--name-only", "HEAD", "--", prefix)
    if res.returncode != 0:
        return set()
    names: set[str] = set()
    for line in res.stdout.splitlines():
        parts = Path(line).parts
        if len(parts) == 6 and parts[5] == "scenario.toml":
            names.add(parts[4])
    return names


def _worktree_scenarios(repo: Path, target: str) -> set[str]:
    bank_dir = repo / BANK_REL / target
    if not bank_dir.is_dir():
        return set()
    return {p.parent.name for p in bank_dir.glob("*/scenario.toml")}


def _add_stages_path(preceding_adds: list[list[str]], rel_path: str) -> bool:
    for add_args in preceding_adds:
        if any(a in ("-A", "--all", "-a", ".") for a in add_args):
            return True
        for arg in add_args:
            if arg.startswith("-"):
                continue
            cleaned = arg.strip("/").removeprefix("./")
            if rel_path == cleaned or rel_path.startswith(f"{cleaned}/"):
                return True
    return False


def _load_proof(repo: Path) -> dict[str, Any]:
    res = _git(repo, "rev-parse", "--git-dir")
    if res.returncode != 0 or not res.stdout.strip():
        return {}
    git_dir = Path(res.stdout.strip())
    if not git_dir.is_absolute():
        git_dir = (repo / git_dir).resolve()
    proof_path = git_dir / PROOF_FILE
    if not proof_path.is_file():
        return {}
    try:
        data = json.loads(proof_path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _changed_targets(repo: Path, base: str, include_worktree: bool) -> set[str]:
    diff_cmd = (
        ("diff", "--name-only", base)
        if include_worktree
        else ("diff", "--name-only", f"{base}...HEAD")
    )
    res = _git(repo, *diff_cmd)
    paths = res.stdout.splitlines() if res.returncode == 0 else []
    if include_worktree:
        untracked = _git(repo, "ls-files", "--others", "--exclude-standard")
        if untracked.returncode == 0:
            paths.extend(untracked.stdout.splitlines())
    return {t for p in paths if (t := _path_to_target(p)) is not None}


def _check_repo(
    cwd: Path,
    gh_repo_override: str | None,
    has_preceding_commit: bool,
    preceding_adds: list[list[str]],
) -> list[str]:
    top = _git(cwd, "rev-parse", "--show-toplevel")
    if top.returncode != 0 or not top.stdout.strip():
        return []
    repo = Path(top.stdout.strip())
    if not ((repo / RUNNER_REL).is_file() and (repo / BANK_REL).is_dir()):
        return []

    if gh_repo_override:
        slug = _origin_slug(repo)
        if slug and gh_repo_override.lower() != slug:
            return []

    base = _base_ref(repo)
    if base is None:
        return []

    targets = sorted(
        _changed_targets(repo, base, include_worktree=has_preceding_commit)
    )
    if not targets:
        return []

    proof = _load_proof(repo)
    problems: list[str] = []

    for target in targets:
        digest = (
            _worktree_target_digest(repo, target)
            if has_preceding_commit
            else _committed_target_digest(repo, target)
        )
        if digest is None:
            # Target deleted completely: no replay applies.
            continue

        entry = proof.get(target, {}).get(digest, {})
        passed = set(entry.get("passed", ())) if isinstance(entry, dict) else set()
        improved = set(entry.get("improved", ())) if isinstance(entry, dict) else set()

        committed = _committed_scenarios(repo, target)
        if has_preceding_commit:
            on_disk = _worktree_scenarios(repo, target)
            available = set(committed)
            for name in on_disk - committed:
                scen_rel = f"{BANK_REL.as_posix()}/{target}/{name}"
                # Count a new scenario only if already staged or added in this command.
                staged = _git(
                    repo, "ls-files", "--", f"{scen_rel}/scenario.toml"
                ).stdout.strip()
                if staged or _add_stages_path(preceding_adds, scen_rel):
                    available.add(name)
        else:
            available = committed

        moved = improved & available
        if not moved:
            if improved:
                problems.append(
                    f"{target}: admitted scenario(s) {', '.join(sorted(improved))} "
                    f"are not committed yet; stage and commit {BANK_REL.as_posix()}/{target}/"
                )
            else:
                problems.append(
                    f"{target}: no scenario moved on this revision "
                    f"(draft and run `~/.agents/scripts/skill-replay admit <dir>`)"
                )
            continue

        unverified = available - passed
        if unverified:
            problems.append(
                f"{target}: held-out scenario(s) {', '.join(sorted(unverified))} "
                f"not run on this revision (run `~/.agents/scripts/skill-replay run {target}`)"
            )

    return problems


def check_command(command: str, cwd: str) -> str | None:
    """Return a deny reason if command ships unproven skill/AGENTS.md edits, else None."""
    ships = _parse_ship_targets(command, Path(cwd or ".").expanduser().resolve())
    problems: list[str] = []
    for ship_cwd, gh_repo, has_commit, adds in ships:
        problems.extend(_check_repo(ship_cwd, gh_repo, has_commit, adds))
    if not problems:
        return None
    bullets = "\n".join(f"- {p}" for p in problems)
    return (
        "[replay-guard] Refusing to ship unproven skill/AGENTS.md changes:\n"
        f"{bullets}\n\n"
        "Every decision-changing skill or AGENTS.md edit must move a replay scenario "
        "and pass existing held-out scenarios before pushing or opening a PR:\n"
        "  1. Draft a scenario outside tests/skills/replay/ (see `skill-replay --help`)\n"
        "  2. Run `~/.agents/scripts/skill-replay admit <dir>`\n"
        "  3. Run `~/.agents/scripts/skill-replay run <target>`\n"
        "  4. Commit `tests/skills/replay/<target>/` before `git push` or `gh pr create` "
        "(update-skill §6)."
    )


def _enabled() -> bool:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config-file", default="")
    config_path = parser.parse_args(sys.argv[1:]).config_file
    if not config_path:
        return True
    section = get_toml_section(
        load_toml(config_path), "hooks", "pre_tool_use", "replay"
    )
    return section.get("enabled") is not False


def main() -> None:
    try:
        hook_input = read_input_as(PreToolUseInput)
    except HookInputError as exc:
        exit(1, text=f"[replay-guard] input error: {exc}", to_stderr=True)

    command = hook_input.tool_input.get("command")
    if hook_input.tool_name not in {"Execute", "Bash"} or not isinstance(command, str):
        exit(hook_event_name=HOOK_EVENT)

    try:
        reason = check_command(command, hook_input.cwd) if _enabled() else None
    except Exception:  # noqa: BLE001 - hooks fail open on unexpected errors
        exit(hook_event_name=HOOK_EVENT)

    if reason is None:
        exit(hook_event_name=HOOK_EVENT)

    exit(decision="deny", reason=reason, hook_event_name=HOOK_EVENT)


if __name__ == "__main__":
    raise SystemExit(main())
