---
name: cua-box
description: Run GUI work on Linux in an on-demand private desktop without stealing focus, including Firefox, X11 apps, or concurrent Droid sessions.
---

# CUA Box

One owner command holds a private X display, Firefox profile and CUA socket for the entire task. Nothing starts at login.

## Act

| Goal | Command |
|---|---|
| Check this machine without starting a desktop | `cua-box doctor` |
| Verify real input and shutdown | `cua-box smoke` |
| Run a GUI workflow | `cua-box run bash /absolute/path/to/workflow.sh` |
| Inspect the desktop **inside** that workflow | `cua-box call get_desktop_state '{"session":"qa"}' --screenshot-out-file /absolute/path/to/screen.png` |
| Let the user watch or take over a named run | Start with `cua-box --session demo run ...`; the user runs `cua-box --session demo watch` or `cua-box --session demo view` on the same machine. |
| Open an interactive browser with saved state | `cua-box --profile personal view` |
| Connect a task-scoped stdio client | `cua-box mcp` |

## Detect

Use `command -v cua-box` on Linux when the task needs GUI interaction but not an existing window. Load `cua-driver` for action semantics.

## Rules

- Keep all steps in one `run` or MCP connection. Inside `run`, use `cua-box call` instead of bare `cua-driver call` or the host's CUA MCP: those control the user's desktop. Observe the result before claiming success.
- Leave session names and profiles unset for independent temporary runs. Set `--profile NAME` only for explicitly requested persistence. One owner at a time per saved profile. The user signs in through the viewer; never copy a live browser profile.
- Don't register a global MCP server or enable a login service: either can keep a browser running at idle.
- For an existing Zen tab or a local app with unsaved state, a fresh display cannot see it. Confirm before taking foreground control, and verify the target before typing.

## Failure map

| Symptom | Action |
|---|---|
| Missing executable | Check `~/.agents/scripts/cua-box doctor` and `software-factory/environments/ain3sh-dev/README.md`. |
| Busy session or profile | Pick a different name or wait for the owner to finish. |
| No viewer on a headless Computer | Use `run` with screenshots; never expose a network viewer. |
