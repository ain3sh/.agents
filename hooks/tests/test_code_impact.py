"""Exercise the installed hook through Droid's stdin/stdout protocol."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().parents[1] / "post_tool_use/code_impact.py"


class CodeImpactTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / "work"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", self.root], check=True)

    def report(self, tool, args, **fields):
        event = dict(
            hook_event_name="PostToolUse",
            tool_name=tool,
            tool_input=args,
            cwd=str(self.root),
            session_id="test",
            tool_response={},
            **fields,
        )
        env = {
            **os.environ,
            "UV_CACHE_DIR": os.environ.get(
                "UV_CACHE_DIR", str(Path.home() / ".cache/uv")
            ),
            "HOME": str(self.home),
        }
        raw = subprocess.check_output(
            [
                "uv",
                "run",
                "--offline",
                "--no-config",
                "--no-project",
                "--python",
                "/usr/bin/python3",
                "--script",
                HOOK,
            ],
            input=json.dumps(event),
            text=True,
            env=env,
            cwd=self.root,
        )
        return json.loads(raw)["hookSpecificOutput"].get("additionalContext")

    def test_all_four_extensions(self):
        for ext in ["ts", "tsx", "js", "jsx"]:
            with self.subTest(ext=ext):
                target = f"model_{ext}"
                cur = "export const parse = (value, flag) => value;\n"
                (self.root / f"{target}.{ext}").write_text(cur)
                for i in range(4):
                    (self.root / f"user{i}.{ext}").write_text(
                        f'import {{parse as parseValue}} from "./{target}";\n'
                    )
                edit = dict(
                    file_path=f"{target}.{ext}",
                    old_str="(value)",
                    new_str="(value, flag)",
                )
                note = self.report("Edit", edit)
                self.assertIn(f"user0.{ext}:1", note)
                self.assertIn("(+1 more)", note)
                self.assertNotIn("user3", note)
                self.assertIsNone(self.report("Edit", edit))
                self.assertIsNone(
                    self.report(
                        "Edit", dict(edit, old_str="=> flag", new_str="=> value")
                    )
                )

    def test_patch_excludes_edited_importer_and_keeps_type_consumers(self):
        (self.root / "api.ts").write_text("export interface X { n: string }\n")
        for p in ["changed.ts", "untouched.ts"]:
            (self.root / p).write_text('import type { X as Y } from "./api";\n')
        (self.root / "false.ts").write_text(
            '// import { X } from "./api";\nimport {X} from "./another/api";\n'
        )
        patch = "*** Begin Patch\n*** Update File: api.ts\n@@\n-export interface X { n: number }\n+export interface X { n: string }\n*** Add File: changed.ts\n+// edited\n*** End Patch"
        self.assertEqual(
            self.report("ApplyPatch", {"input": patch}),
            "Export contract changed. Direct imports outside this edit: X → untouched.ts:1.",
        )
        self.assertIsNone(
            self.report(
                "ApplyPatch",
                {"input": patch.replace("n: string", "not the current text")},
            )
        )

    def test_rename_checks_old_binding_and_does_not_pretend_global_coverage(self):
        (self.root / "api.ts").write_text("export function newName() {}\n")
        (self.root / "dep.ts").write_text('import { oldName } from "./api.js";\n')
        self.assertIn(
            "oldName → dep.ts:1",
            self.report(
                "Edit", dict(file_path="api.ts", old_str="oldName", new_str="newName")
            ),
        )
        self.assertIsNone(self.report("Create", dict(file_path="api.ts")))

    def test_script_matches_only_the_unfinished_outer_call_and_successful_edits(self):
        (self.root / "api.ts").write_text("export type Value = number;\n")
        (self.root / "dep.ts").write_text('import type {Value} from "./api";\n')
        path = self.home / "test.jsonl"
        script = {"script": "/* opaque */"}
        outer = dict(type="tool_use", name="Script", id="outer", input=script)
        edit = dict(
            type="tool_use",
            name="Edit",
            id="edit",
            input=dict(file_path="api.ts", old_str="string", new_str="number"),
            script_execution={"outer_tool_use_id": "outer"},
        )
        result = dict(type="tool_result", tool_use_id="edit")

        def invoke(blocks):
            path.write_text(
                "".join(
                    json.dumps({"message": {"content": [b]}}) + "\n" for b in blocks
                )
            )
            return self.report("Script", script, transcript_path=str(path))

        self.assertIsNone(invoke([outer, edit, dict(result, is_error=True)]))
        self.assertIsNone(
            invoke([outer, edit, result, dict(type="tool_result", tool_use_id="outer")])
        )
        self.assertIsNone(invoke([outer, dict(outer, id="other"), edit, result]))
        self.assertIn("Value → dep.ts:1", invoke([outer, edit, result]))
