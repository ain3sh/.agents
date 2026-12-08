# Agent Hooks

High-level, reusable hooks for Factory Droid that prioritize clear behavior, reliable defaults, and minimal boilerplate. This repository is the one-stop reference for how hooks are organized, how they’re configured, and how to extend them without re-reading the codebase.

## At a Glance

- **Hooks are grouped by event** (`pre_tool_use/`, `session_start/`, etc.).
- **Utilities live in `utils/`**, providing typed I/O, env helpers, and cross-platform tools.
- **Configuration lives outside this repo** (behavior in `~/.agents/configs/droid.toml`).

## Directory Layout

```
hooks/
├── tests/
│   ├── test_check_guard.py
│   ├── test_wait_guard.py
│   ├── test_env_vars.py
│   ├── test_io.py
│   └── test_tool_wrappers.py
├── utils/
│   ├── __init__.py
│   ├── types.py
│   ├── io.py
│   ├── config.py
│   ├── env.py
│   ├── tokens.py
│   ├── shell.py
│   ├── clipboard.py
│   └── vscode_workspace.py
├── pre_tool_use/
│   ├── policy.py
│   ├── commit_review_guard.py
│   ├── rtk_rewrite.py
│   ├── check_guard.py
│   ├── wait_guard.py
│   ├── tirith_guard.py
│   └── vscode_auto_ensure.py
├── post_tool_use/
│   ├── code_impact.py
│   └── instructions.py
├── pre_compact/
│   └── instructions.py
├── session_start/
│   ├── env_vars.py
│   ├── instructions.py
│   ├── reap_vscode_workspaces.py
│   └── debug.sh
├── session_end/
│   └── retire_vscode_workspaces.py
└── user_prompt_submit/
    └── conflict_guard.py
```

## Tests

All hook tests live under `hooks/tests/`:

```bash
python -m unittest discover -s hooks/tests
```

## Quick Start (Minimal Hook)

Example `PreToolUse` hook that blocks dangerous commands:

```python
#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from utils import HookInputError, PreToolUseInput, exit, read_input_as  # type: ignore


def main() -> None:
    try:
        hook_input = read_input_as(PreToolUseInput)
    except HookInputError as exc:
        exit(1, text=f"[example] Hook input error: {exc}", to_stderr=True)

    if hook_input.tool_name == "Bash" and "rm -rf /" in str(hook_input.tool_input.get("command", "")):
        exit(decision="deny", reason="Blocked: dangerous command")

    exit()


if __name__ == "__main__":
    main()
```

## Utilities (What You Should Use)

### `utils.io`
- `read_input()` and `read_input_as(...)` parse stdin into typed inputs.
- `emit(...)` sends hook output (permission decisions, additional context, etc.).
- `exit(...)` exits with optional output or error text.

### `utils.instructions`
- Shared instruction rendering for SessionStart/PostToolUse.
- Supports `include` + `include_text` with `${...}` interpolation.
- Soft-warns on unresolved/ambiguous placeholders (stderr), but never blocks.

### `utils.types`
- Typed dataclasses for **all hook inputs/outputs**, plus helper types like `PermissionResult`.
- Use `PreToolUseInput`, `SessionStartInput`, etc. to avoid stringly-typed code.

### `utils.config`
- Typed env parsing: `env_bool`, `env_int`, `env_float`, `env_path`, `env_list`, `env_set`, `env_choice`, `require_env`.
- TOML helpers: `read_toml`, `load_toml`, `get_toml_section`.

### `utils.env`
- Persist env vars via `DROID_ENV_FILE` using `set_env`/`set_envs`.
- Session helpers: `get_project_dir`, `get_plugin_root`, `is_droid_context`.

### `utils.tokens`
- Token counts with tiktoken when available (`count_tokens`, `count_tokens_exact`).
- Fast heuristics and threshold checks (`estimate_tokens`, `exceeds_threshold`).

### `utils.clipboard`
- Cross-platform clipboard access: `copy_to_clipboard`, `get_from_clipboard`.
- Platform detection: `is_wsl`, `is_macos`, `is_windows`, `is_linux`.

## Hook Catalog (Behavior Summary)

### PreToolUse
- **`policy.py`**: rule-based tool policy with glob matching and `server:tool` pattern matching. Supports allow, ask, or deny decisions.
- **`commit_review_guard.py`**: blocks `git push` if CodeRabbit CLI reports findings; runs on detected push commands.
- **`rtk_rewrite.py`**: transparently rewrites `Execute` commands through [`rtk`](https://github.com/rtk-ai/rtk) (`rtk rewrite <cmd>`) to compress tool output and save 60-90% tokens. Fails open: missing rtk, unsupported command, or explicit surface disable → pass-through. Per-surface toggles live under `[hooks.pre_tool_use.rtk.surfaces]` in `configs/droid.toml`.
- **`check_guard.py`**: requires recognized validators to use the no-shell `scripts/run-check <label> [--cwd ...] [--env ...] [--exclusive] -- <argv...>` grammar. The Python runner owns cwd, environment, attached execution, complete live stdout/stderr, bounded logs, signal forwarding, and exact exit status. Its optional `--exclusive` slot queues heavy checks across sessions/worktrees without blocking cheap checks. The guard tokenizes with Python's standard shell lexer, denies recognized raw validators and shell composition around the canonical runner, and never reconstructs commands. It is a cooperation guard, not a Bash sandbox. Violations also hard-fail `droid exec` by design; internal hook errors fail open. The validator vocabulary is the `tools` list under `[hooks.pre_tool_use.checks]` in `configs/droid.toml`; structural package/test runners live in the hook. Registered for `PreToolUse` on `Execute`.
- **`wait_guard.py`**: denies polling GitHub, in the foreground or as a fireAndForget job: a `sleep` or `watch` primitive in the same command as a `gh pr checks|view|status`, `gh run view|list`, or PR/CI `gh api` query, and gh's own `gh run watch` / `gh pr checks --watch`, which poll every few seconds. The deny returns the one watcher grammar, babysit's `pr-watch <pr>` or, for a workflow run with no PR, `pr-watch <run-url>`, as a fireAndForget Execute whose exit wakes the agent. It shares the shell lexer in `utils/shell.py` with `check_guard.py`, ignores heredoc bodies, and fails open on anything else. Toggle: `[hooks.pre_tool_use.waits]` in `configs/droid.toml`. Registered for `PreToolUse` on `Execute`.
- **`replay_guard.py`**: denies `git push` and `gh pr create` in a skill-replay repo when `skills/<name>/` (outside `tests/`) or `AGENTS.md` changed without verifiable `skill-replay` proof (`<git-dir>/skill-replay-proof.json` matching the target's exact file digest: at least one committed scenario moved and every committed scenario passed). Handles chained `git commit && git push`, ignores heredocs and non-replay repos, and fails open on uncertainty. Toggle: `[hooks.pre_tool_use.replay]` in `configs/droid.toml`. Registered for `PreToolUse` on `Execute`.
- **`vscode_auto_ensure.py`**: transparently spawns/reuses the isolated headless VSCode instance behind `vscode:*` MCP tool calls (see `skills/vscode-workspace`). First call on a cold workspace blocks ~10-30s; later calls cost one socket health check. A failed ensure denies with the real reason; hook errors fail open.

### PostToolUse
- **`code_impact.py`** (Factory dev pilot only): compares the exported declarations before and after the *current edit*, not against Git HEAD. When a function signature, interface, or type changes, emits up to three direct **import** locations outside the patch. Skips body-only changes, uncertain edits, new files, and repeated contract/consumer sets in the same session. This is not a call graph: it resolves explicit relative ESM imports only, not path aliases, namespace imports, barrels, runtime dispatch or inferred return types. For `Script`, it reads only the bounded tail of the session transcript and matches successful nested edits to the outstanding invocation; missing evidence means silence. No source code is cached; only bounded notice fingerprints are retained. Toggle `[hooks.post_tool_use.code_impact].enabled` in `configs/droid.toml`. Uses `rg`, Git, and PEP 723 pinned Tree-sitter wheels. Prime once with `uv run --no-config --no-project --python /usr/bin/python3 --script ~/.agents/hooks/post_tool_use/code_impact.py </dev/null`; runtime registration adds `--offline`. The hook never builds a project index and drops analysis after 1.25 seconds.
- **`instructions.py`**: rule-based instruction injection by tool, with optional input/output matching (string, regex, or structured dict) and `${...}` interpolation for dynamic text.

### PreCompact
- **`instructions.py`**: injects default compression instructions from `commands/compress.md` when manual compression has none.

### SessionStart
- **`env_vars.py`**: loads inline config env vars plus optional secrets file on `startup`, `resume`, and `clear`. With `export_session_id = true` also persists the session id as `DROID_SESSION_ID`.
- **`instructions.py`**: injects instructions via ordered rules (`when` + `include`/`include_text`) with interpolation support. On `startup`, `resume`, `clear`, and `compact`, the configured session-history rule includes the current session ID and a targeted dsx search reminder for recovering pre-compression details.
- **`reap_vscode_workspaces.py`**: retires vscode workspaces idle beyond `[hooks.session_start.vscode_workspaces] idle_hours` (default 12h); catches orphans from crashed sessions. Fails open.
- **`debug.sh`**: emits detailed diagnostics for env discovery and tool availability.

### SessionEnd
- **`retire_vscode_workspaces.py`**: releases the ending session's claim on vscode workspaces (refcounted) and reaps dead instances/stale sockets. Fails open.

### UserPromptSubmit
- **`conflict_guard.py`**: blocks long prompts, stores them on disk, and instructs use of `/check-conflicts`.

## Configuration

### `~/.agents/configs/droid.toml` (Behavior)

```toml
[hooks.session_start.environment]
when = ["startup", "resume", "clear"]
secrets = "~/.factory/.env"
EXAMPLE_CONFIG_VAR = "clod"

[hooks.session_start.instructions]
prompts_dir = "~/.agents/prompts"
[[hooks.session_start.instructions.rules]]
when = ["startup", "clear"]
include = ["instructions/OPERATOR.md"]
[[hooks.session_start.instructions.rules]]
when = ["compact"]
include = ["instructions/POST_COMPACT.md"]
[[hooks.session_start.instructions.rules]]
when = ["clear"]
include = ["SOUL.md"]

[hooks.post_tool_use.instructions]
prompts_dir = "~/.agents/prompts"
debug = false

[[hooks.post_tool_use.instructions.rules]]
match.tool = "ExitSpecMode"
match.output = { approved = true, isEdited = true }
include = ["instructions/IMPLEMENT_SPEC.md"]
include_text = ["Read ${filePath} fully to make a mental note of all changes made first."]

[hooks.pre_tool_use.policy]
[hooks.pre_tool_use.policy.allow]
tools = ["codebase:warpgrep_*"]
message = "[policy] {tool_name} is allowlisted"

[hooks.user_prompt_submit.conflict_guard]
cache_dir = "/tmp/conflicts"
token_threshold = 20000
skip_prefix = ""
```


## Operating Model (How These Hooks Fit Together)

1. **SessionStart** loads defaults and optional env vars.
2. **UserPromptSubmit** can block overly long prompts and route them for analysis.
3. **PreToolUse** enforces permissions and pre-flight checks (policy, CodeRabbit on push).
4. **PostToolUse** injects reminders after specific tool actions.
5. **PreCompact** governs compression behavior and instructions.
6. **SessionEnd** stores run artifacts (tail + todo snapshot).

## Adding a New Hook (Minimal Checklist)

1. Create a script in the correct event directory.
2. Parse input with `read_input_as(...)` and handle errors.
3. Emit decisions or context with `exit(...)` and exit cleanly.
4. Register the hook in your runtime-specific configuration (matcher, command, timeout).

## Troubleshooting

- **Hook not firing:** verify your runtime hook registration (matcher, command, timeout).
- **Env vars not persisting:** ensure `DROID_ENV_FILE` or `CLAUDE_ENV_FILE` is set.
- **Need diagnostics:** run `session_start/debug.sh` to inspect env discovery.

## References

- Factory Hooks Reference: https://docs.factory.ai/reference/hooks-reference
- Claude Code Hooks: https://code.claude.com/docs/en/hooks.md
