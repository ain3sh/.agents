import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
ANSI = re.compile(r"\033\[[0-9;]*m")


def render(state, script="statusline.sh"):
    result = subprocess.run(
        [SCRIPTS / script],
        input=json.dumps(state),
        capture_output=True,
        text=True,
        env={**os.environ, "VIRTUAL_ENV": "/local/.venv"},
        check=True,
    )
    assert not result.stderr
    return ANSI.sub("", result.stdout).rstrip("\n")


class StatusLineTest(unittest.TestCase):
    def test_same_path_on_different_machines(self):
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp) / "src/team/app"
            cwd.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", "-b", "local", cwd], check=True)
            (cwd / "untracked").touch()
            state = {
                "machine": {"kind": "local", "name": "laptop"},
                "cwd": str(cwd),
                "model": {"id": "auto", "displayName": "Auto Model", "reasoningEffort": "high"},
                "sessionId": "12345678-abcdef",
                "version": "1.40.0",
                "context": {"percentage": 9, "tokens": 31750, "tokenLimit": 160000},
                "pullRequest": {"kind": "pullRequest", "label": "#123"},
            }
            self.assertRegex(
                render(state),
                r"^🕐 \d\d:\d\d ◦ 🤖 auto-model-high \[9% : 31\.75k\] ◦ "
                r"📁 app \(src/team\) ◦ 🐍 venv ◦ 🌿 local \(1\) \(#123\) ◦ "
                r"💻 laptop/12345678-abcdef \(v1\.40\.0\)$",
            )
            state["machine"] = {"kind": "remote", "name": "build"}
            state["context"] = {"percentage": 0, "tokens": None, "tokenLimit": None}
            self.assertEqual(
                render(state).split(" ◦ ", 1)[1],
                "🤖 auto-model-high [<1%] ◦ 📁 app (src/team) ◦ 🌿 (#123) ◦ 💻 build/12345678-abcdef (v1.40.0)",
            )
            state["pullRequest"] = {"kind": "remoteBranch", "branch": "topic"}
            self.assertIn(" ◦ 🌿 topic ◦ ", render(state))
            self.assertEqual(
                render(state, "statusline-handoff.sh"),
                "📡 build ◦ 🤖 auto-model ◦ 📁 app ◦ 12345678",
            )

    def test_remote_before_state_arrives(self):
        state = {
            "machine": {"kind": "remote", "name": "build", "daemonVersion": None},
            "cwd": None,
            "model": None,
            "sessionId": None,
            "context": None,
            "pullRequest": {"kind": "remoteBranch", "branch": None},
            "version": "1.40.0",
        }
        self.assertEqual(render(state).split(" ◦ ", 1)[1], "🤖 droid ◦ 💻 build (v1.40.0)")
