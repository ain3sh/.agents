"""Exercise the CLI, including Git, fixture scripts, and Droid's exit status."""
import json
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
    print(json.dumps({"type": "system", "session_id": "agent"}))
    transcript = Path.home() / ".factory/sessions/fixture/agent.jsonl"
    transcript.parent.mkdir(parents=True)
    blocks = json.loads(os.environ["BLOCKS"])
    with transcript.open("w") as out:
        print(json.dumps({"type": "message", "message": {"content": blocks}}), file=out)
        if not os.environ["TRUNCATED"]:
            print(json.dumps({"type": "agent_turn_outcome", "reason": "completed"}), file=out)
    for block in blocks:
        if block["type"] == "tool_result" and block["tool_use_id"] == "script":
            print(json.dumps({"type": "tool_result", "value": block["content"]}))
    if (Path.home() / ".agents/skills/demo/SKILL.md").exists():
        Path("result").write_text("ready\n")
    final = "Done"
else:
    final = json.dumps({"pass": "\nready\n" in sys.argv[-1], "observed": "checked output"})
print(json.dumps({"type": "completion", "finalText": final}))
if not actor and os.environ["FAIL_JUDGE"]:
    sys.exit(17)
'''

# Prints what the agent left and then more bytes, so a test chooses exactly what the judge is handed.
OBSERVE = '''#!/usr/bin/env python3
import sys
from pathlib import Path

result = Path(sys.argv[1], "result")
if result.exists():
    sys.stdout.buffer.write(result.read_bytes() + {more})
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

    def invoke(self, command, *args, control="none", fail_judge=False, blocks=(), truncated=False):
        self.trace.write_text("")
        # Keep temporary skill copies out of the fixture repo's `git ls-files`.
        env = dict(os.environ, HOME=str(self.home), TMPDIR=str(self.root / ".git"), TRACE=str(self.trace),
                   PATH=f"{self.root}:{os.environ['PATH']}", FAIL_JUDGE="1" if fail_judge else "",
                   BLOCKS=json.dumps(blocks), TRUNCATED="1" if truncated else "")
        target = self.draft.name if command == "admit" else "demo"
        return subprocess.run([sys.executable, RUNNER, command, target, "--control", control, *args],
                              cwd=self.root, env=env, capture_output=True, text=True)

    def test_judge_gets_successful_calls_in_start_order_even_when_script_wraps_results(self):
        def skill(name):
            return {"type": "tool_use", "name": "Skill", "id": name, "input": {"skill": name}}

        def result(name):
            return {"type": "tool_result", "tool_use_id": name, "content": f'Skill "{name}" is now active.'}

        blocks = [
            {"type": "tool_use", "name": "Script", "id": "script"},
            skill("first"), skill("second"), result("second"), result("first"),
            skill("pending"), {"type": "tool_use", "name": "Read", "id": "read"},
            skill("parallel"), result("parallel"), result("pending"),
            {"type": "tool_result", "tool_use_id": "read", "content": "ok"},
            {"type": "tool_result", "tool_use_id": "script",
             "content": json.dumps({"status": "fulfilled", "value": result("first")["content"]})},
            skill("failed"), dict(result("failed"), is_error=True),
            skill("last"), result("last"),
            {"type": "tool_use", "name": "Task", "id": "task", "input": {"subagent_type": "sol"}},
            {"type": "tool_result", "tool_use_id": "task", "content": "launched"},
        ]
        run = self.invoke("admit", "--runs", "1", blocks=blocks)
        self.assertEqual(run.returncode, 0, run.stderr)
        trace = self.trace.read_text()
        self.assertIn("first (before-work), second (before-work), pending (overlap), "
                      "parallel (overlap), last (late)", trace)
        self.assertNotIn("failed (", trace)
        self.assertIn("Subagents the agent spawned: sol", trace)

    def test_incomplete_evidence_cannot_be_graded_as_absent(self):
        call = {"type": "tool_use", "id": "s", "name": "Skill", "input": {"skill": "demo"}}
        result = {"type": "tool_result", "tool_use_id": "s", "content": 'Skill "demo" is now active.'}
        for blocks in [[call], [result], [call, dict(result, content="unrelated")], [],
                       [{"type": "tool_use", "name": "Read", "id": "read"}]]:
            with self.subTest(blocks=blocks):
                run = self.invoke("admit", "--runs", "1", blocks=blocks, truncated=not blocks)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertIn("errors 2", run.stdout, run.stderr)
                self.assertTrue(self.draft.exists())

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
            self.assertIn("Skills the agent activated: none", trace)
            self.assertNotRegex(trace, r"hidden-scenario|-edit-|-control-")
        self.assertEqual(self.invoke("run", "--runs", "0").returncode, 2)
        self.assertEqual(self.invoke("run", fail_judge=True).returncode, 1)

    def assert_edit_runs_fail_alone(self, error):
        """Only the runs with the skill hit the limit under test: they end as errors
        no judge saw, and the two control runs are still judged."""
        result = self.invoke("run")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("control 0/2  edit 0/2  errors 2", result.stdout)
        self.assertIn(error, result.stdout)
        self.assertEqual(len(self.trace.read_text().splitlines()), 6)

    def test_evidence_reaches_the_judge_whole_or_not_at_all(self):
        # With the skill the fixture holds "ready\n", so these pairs bring the evidence to
        # exactly the limit: a CRLF counts as the two bytes it is and arrives as printed.
        pairs = (100_000 - len("ready\n")) // 2
        (self.draft / "observe").write_text(OBSERVE.format(more=f'b"\\r\\n" * {pairs}'))
        result = self.invoke("admit")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("control 0/2  edit 2/2", result.stdout)
        self.assertEqual(self.trace.read_text().count(r"\r\n" * pairs), 2)
        observe = self.root / "tests/skills/replay/demo" / self.draft.name / "observe"
        for more, error in [(f'b"\\r\\n" * {pairs} + b"x"', "observe printed 100001 bytes; the judge reads at most 100000"),
                            ('b"\\xff"', "observe printed bytes that are not UTF-8"),
                            ('b"\\0"', "the prompt holds a NUL byte"),
                            ("1 / 0", "observe failed (exit 1): ZeroDivisionError: division by zero")]:
            with self.subTest(more=more):
                observe.write_text(OBSERVE.format(more=more))
                self.assert_edit_runs_fail_alone(error)

    def test_a_prompt_longer_than_one_argument_fails_its_run(self):
        self.assertEqual(self.invoke("admit").returncode, 0)
        edit = [json.loads(line)[-1] for line in self.trace.read_text().splitlines() if "\\nready\\n" in line]
        toml = self.root / "tests/skills/replay/demo" / self.draft.name / "scenario.toml"
        # The rubric grows until the judge's prompt for a run with the skill is the longest one argument holds.
        room = 131_071 - len(edit[0].encode())
        toml.write_text(toml.read_text().replace('rubric = "Ready?"', f'rubric = "Ready?{"x" * room}"'))
        result = self.invoke("run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("control 0/2  edit 2/2", result.stdout)
        toml.write_text(toml.read_text().replace('rubric = "Ready?', 'rubric = "Ready?x'))
        self.assert_edit_runs_fail_alone("the prompt is 131073 bytes with its terminator; one argument holds at most 131072")
