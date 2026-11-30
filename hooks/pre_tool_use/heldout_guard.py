#!/usr/bin/env python3
"""Deny tool calls that name a held-out path: the skill replay bank.

A skill written against the scenarios that grade it passes them without
getting better, so agents never read them; scripts/skill-replay reads the bank
itself and reports only verdicts. The repository's .ignore keeps ripgrep, and
so Grep and Glob, out of the bank; this guard catches a call that names it
directly. It matches substrings of the input fields that name paths or run
commands, never file contents, and fails open on anything else.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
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

HOOK_EVENT = "PreToolUse"
# Input fields that locate what a tool touches; content fields such as an
# edit's new_str may mention the bank without opening it.
PATH_FIELDS = ("file_path", "path", "folder", "directory_path", "patterns", "command")


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def held_out(tool_input: dict[str, Any], paths: tuple[str, ...]) -> str | None:
    """The first held-out path the tool input names, if any."""
    located = (tool_input.get(field) for field in PATH_FIELDS)
    return next(
        (path for text in _strings(list(located)) for path in paths if path in text),
        None,
    )


def _paths() -> tuple[str, ...]:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config-file", default="")
    config_path = parser.parse_args(sys.argv[1:]).config_file
    if not config_path:
        return ()
    section = get_toml_section(
        load_toml(config_path), "hooks", "pre_tool_use", "heldout"
    )
    if section.get("enabled") is False:
        return ()
    return tuple(p for p in section.get("paths", ()) if isinstance(p, str) and p)


def main() -> None:
    try:
        hook_input = read_input_as(PreToolUseInput)
    except HookInputError as exc:
        exit(1, text=f"[heldout-guard] input error: {exc}", to_stderr=True)

    try:
        path = held_out(hook_input.tool_input, _paths())
    except (OSError, ValueError):
        exit(hook_event_name=HOOK_EVENT)

    if path is None:
        exit(hook_event_name=HOOK_EVENT)

    exit(
        decision="deny",
        reason=(
            f"[heldout-guard] {path} is held out: a skill written against the "
            "scenarios that grade it passes them without getting better. Run "
            "`~/.agents/scripts/skill-replay run <skill>` for each scenario's "
            "verdict and observed action, and draft a new scenario outside the "
            "bank for `skill-replay admit <dir>` (update-skill §6)."
        ),
        hook_event_name=HOOK_EVENT,
    )


if __name__ == "__main__":
    raise SystemExit(main())
