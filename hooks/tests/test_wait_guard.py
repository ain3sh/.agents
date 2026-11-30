from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from hooks.pre_tool_use.wait_guard import _violation

WAIT_GUARD = Path(__file__).resolve().parents[1] / "pre_tool_use" / "wait_guard.py"

INCIDENT = (
    "sleep 90; for i in $(seq 1 50); do gh pr checks 30614 --repo "
    "Factory-AI/factory-mono > /tmp/c4.txt 2>&1; "
    "p=$(awk -F'\\t' '$2==\"pending\"' /tmp/c4.txt | wc -l); "
    '[ "$p" = 0 ] && break; sleep 60; done; '
    "awk -F'\\t' '{print $2}' /tmp/c4.txt | sort | uniq -c"
)


RUN_WAIT = "pr-watch https://github.com/<owner>/<name>/actions/runs/<run-id>"


def hook(tool_input: dict[str, object]) -> str:
    payload = {
        "session_id": "s",
        "transcript_path": "/tmp/t.jsonl",
        "cwd": "/tmp",
        "permission_mode": "default",
        "hook_event_name": "PreToolUse",
        "tool_name": "Execute",
        "tool_input": tool_input,
    }
    result = subprocess.run(
        [sys.executable, str(WAIT_GUARD)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout + result.stderr


class WaitGuardTest(unittest.TestCase):
    def test_rejects_the_incident_poll_loop(self) -> None:
        self.assertEqual(
            _violation(INCIDENT), "this polls GitHub state with sleep or watch"
        )

    def test_rejects_while_loops_and_api_polls(self) -> None:
        command = (
            "while true; do gh api repos/o/r/commits/abc/check-runs "
            "--jq .total_count; sleep 30; done"
        )
        self.assertIsNotNone(_violation(command))
        self.assertIsNotNone(_violation("watch -n 60 gh run list --limit 3"))

    def test_allows_one_shot_queries_and_the_watcher(self) -> None:
        for command in (
            "gh pr checks 30614 --repo Factory-AI/factory-mono",
            "gh run view 41528162681 --log-failed",
            "~/.agents/skills/babysit/scripts/pr-watch 30614 --repo o/r",
            "~/.agents/skills/babysit/scripts/pr-watch https://github.com/o/r/actions/runs/9",
            "sleep 5 && curl -s localhost:3000/health",
            "gh run rerun 41528162681 --failed",
        ):
            self.assertIsNone(_violation(command), command)

    def test_ignores_heredoc_bodies(self) -> None:
        command = "cat > /tmp/notes.md <<'EOF'\nsleep 60; gh pr checks 1\nEOF"
        self.assertIsNone(_violation(command))

    def test_registered_hook_denies_with_the_watcher_grammar(self) -> None:
        output = hook({"command": INCIDENT})
        self.assertIn("pr-watch", output)
        self.assertIn("deny", output)

    def test_registered_hook_denies_a_background_gh_watch_with_the_run_grammar(
        self,
    ) -> None:
        for command in ("gh run watch 123 --exit-status", "gh pr checks 7 --watch"):
            output = hook({"command": command, "fireAndForget": True})
            self.assertIn("deny", output, command)
            self.assertIn(RUN_WAIT, output, command)
            self.assertNotIn("run watch", output, command)


if __name__ == "__main__":
    unittest.main()
