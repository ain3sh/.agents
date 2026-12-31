"""Exercise the CLI, including Git, fixture scripts, and Droid's exit status."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).resolve().parents[1] / "skill-replay"

# Only the external service is simulated. The judge sees the output through observe.
DROID = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path

if sys.argv[1:] == ["mcp", "list"]:
    print("No MCP servers configured.")
    sys.exit()
with open(os.environ["TRACE"], "a") as log:
    print(json.dumps([os.getcwd(), os.environ["HOME"], *sys.argv]), file=log)
actor = "--cwd" in sys.argv
if actor:
    if (Path.home() / ".agents/skills/demo/SKILL.md").exists():
        Path("result").write_text("ready\n")
    final = "Done"
else:
    final = json.dumps({"pass": "\nready\n" in sys.argv[-1], "observed": "checked output"})
print(json.dumps({"type": "completion", "finalText": final}))
if not actor and os.environ["FAIL_JUDGE"]:
    sys.exit(17)
'''


class ReplayTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.trace = self.root / "trace"
        self.home = self.root / "home"
        self.home.mkdir()
        self.draft = self.root / "hidden-scenario"
        self.draft.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        "commit", "-qm", "before demo", "--allow-empty"], cwd=self.root, check=True)
        skill = self.root / "skills/demo"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("Write ready.")
        (self.draft / "scenario.toml").write_text(
            'skill = "demo"\nprovenance = "CLI test"\ngoal = "demo"\nbrief = "Try."\nrubric = "Ready?"\n')
        for path, code in [(self.root / "droid", DROID), (self.draft / "setup", "#!/bin/sh\nexit 0\n"),
                           (self.draft / "observe", '#!/bin/sh\nif test -f "$1/result"; then cat "$1/result"; fi\n')]:
            path.write_text(code)
            path.chmod(0o755)

    def invoke(self, command, *args, control="none", fail_judge=False):
        self.trace.write_text("")
        env = dict(os.environ, HOME=str(self.home), TMPDIR=str(self.root), TRACE=str(self.trace),
                   PATH=f"{self.root}:{os.environ['PATH']}", FAIL_JUDGE="1" if fail_judge else "")
        target = self.draft.name if command == "admit" else "demo"
        return subprocess.run([sys.executable, RUNNER, command, target, "--control", control, *args],
                              cwd=self.root, env=env, capture_output=True, text=True)

    def test_invalid_input_never_starts_or_admits(self):
        for args, control in [(("--runs", "0"), "none"), ((), "no-such-revision")]:
            with self.subTest(args=args, control=control):
                result = self.invoke("admit", *args, control=control)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertTrue(self.draft.exists())
                self.assertEqual(self.trace.read_text(), "")

    def test_failed_judge_cannot_admit_even_with_valid_json(self):
        result = self.invoke("admit", fail_judge=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("errors 4", result.stdout)
        self.assertTrue(self.draft.exists())

    def test_admit_and_repeat(self):
        for command, control in [("admit", "HEAD"), ("run", "none")]:
            result = self.invoke(command, control=control)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("control 0/2  edit 2/2", result.stdout)
            trace = self.trace.read_text()
            self.assertEqual(len(trace.splitlines()), 8)
            self.assertNotRegex(trace, r"hidden-scenario|-edit-|-control-")
        self.assertEqual(self.invoke("run", "--runs", "0").returncode, 2)
        self.assertEqual(self.invoke("run", fail_judge=True).returncode, 1)

    def test_evidence_reaches_the_judge_whole_or_not_at_all(self):
        def observe(padding):
            return ('#!/bin/sh\nif test -f "$1/result"; then cat "$1/result"; fi\n'
                    f'head -c {padding} /dev/zero | tr "\\0" x\n')

        # With the skill, the fixture holds "ready\n": the evidence is exactly at the limit.
        (self.draft / "observe").write_text(observe(100_000 - len("ready\n")))
        result = self.invoke("admit")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("control 0/2  edit 2/2", result.stdout)
        # One byte more: those two runs fail unjudged, and the shorter control runs are still judged.
        (self.root / "tests/skills/replay/demo" / self.draft.name / "observe").write_text(observe(100_001 - len("ready\n")))
        result = self.invoke("run")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("errors 2", result.stdout)
        self.assertIn("observe printed 100001 bytes; the judge reads at most 100000", result.stdout)
        self.assertEqual(len(self.trace.read_text().splitlines()), 6)
