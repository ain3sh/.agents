from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from hooks.pre_tool_use.heldout_guard import held_out

GUARD = Path(__file__).resolve().parents[1] / "pre_tool_use" / "heldout_guard.py"
CONFIG = Path(__file__).resolve().parents[2] / "configs" / "droid.toml"
BANK = ("tests/skills/replay",)


def decide(tool_name: str, tool_input: dict[str, object]) -> dict[str, object]:
    out = subprocess.run(
        [sys.executable, str(GUARD), "--config-file", str(CONFIG)],
        input=json.dumps(
            {
                "hook_event_name": "PreToolUse",
                "tool_name": tool_name,
                "tool_input": tool_input,
            }
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(out.stdout or "{}").get("hookSpecificOutput", {})


class HeldoutGuardTest(unittest.TestCase):
    def test_names_the_bank_in_any_tool_input(self) -> None:
        for tool_input in (
            {
                "file_path": "/home/u/.agents/tests/skills/replay/babysit/x/scenario.toml"
            },
            {"command": "cat tests/skills/replay/babysit/x/scenario.toml"},
            {"patterns": ["tests/skills/replay/**"], "folder": "/home/u/.agents"},
        ):
            self.assertEqual(held_out(tool_input, BANK), BANK[0])

    def test_passes_the_runner_and_the_rest_of_the_repo(self) -> None:
        for tool_input in (
            {"command": "~/.agents/scripts/skill-replay run babysit"},
            {"file_path": "/home/u/.agents/skills/babysit/SKILL.md"},
            {"command": "~/.agents/scripts/skill-replay admit .agents/replay-drafts/x"},
            {
                "file_path": "/home/u/.agents/skills/update-skill/SKILL.md",
                "new_str": "Never open `tests/skills/replay/`: its scenarios are held out.",
            },
        ):
            self.assertIsNone(held_out(tool_input, BANK))

    def test_the_registered_hook_denies_a_read_of_the_bank_and_passes_others(
        self,
    ) -> None:
        denied = decide(
            "Read",
            {
                "file_path": "/home/u/.agents/tests/skills/replay/babysit/x/scenario.toml"
            },
        )
        self.assertEqual(denied.get("permissionDecision"), "deny")
        self.assertIn("skill-replay run", str(denied.get("permissionDecisionReason")))
        self.assertNotEqual(
            decide(
                "Read", {"file_path": "/home/u/.agents/skills/babysit/SKILL.md"}
            ).get("permissionDecision"),
            "deny",
        )


if __name__ == "__main__":
    unittest.main()
