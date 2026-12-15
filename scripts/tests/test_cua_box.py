"""Live Linux integration checks. Run on a machine where cua-box doctor passes."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


BOX = Path(__file__).resolve().parents[1] / "cua-box"
PROBE = """
import json, os, subprocess, sys
def windows():
    return json.loads(subprocess.check_output(['cua-box','call','list_windows','{}']))['windows']
print(json.dumps([os.environ['DISPLAY'], os.environ['CUA_BOX_DIR'], windows()[0]['pid']]), flush=True)
sys.stdin.readline()
print(windows()[0]['pid'])
"""


class DesktopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.env = dict(
            os.environ, XDG_RUNTIME_DIR=tmp.name, XDG_STATE_HOME=tmp.name + "/state"
        )

    def launch(self, *args):
        p = subprocess.Popen(
            [BOX, *args, "run", "python3", "-c", PROBE],
            env=self.env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        self.addCleanup(p.__exit__, None, None, None)
        self.addCleanup(p.terminate)
        return p

    def test_parallel_owners(self):
        first, second = self.launch(), self.launch()
        display, path, browser = json.loads(first.stdout.readline())
        other, other_path, other_browser = json.loads(second.stdout.readline())
        self.assertNotEqual(display, other)
        self.assertNotEqual(path, other_path)
        self.assertNotEqual(browser, other_browser)
        first.terminate()
        first.wait(timeout=15)
        self.assertFalse(Path(path).exists())
        out, _ = second.communicate("\n", timeout=15)
        self.assertEqual(second.returncode, 0)
        self.assertEqual(int(out), other_browser)
        self.assertFalse(Path(other_path).exists())

    def test_fail_closed_outside_owner(self):
        env = self.env.copy()
        env.pop("CUA_BOX_DIR", None)
        result = subprocess.run(
            [BOX, "call", "get_screen_size"], capture_output=True, env=env
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"active cua-box run", result.stderr)

    def test_persistent_profile_has_only_one_owner(self):
        args = ["--profile", "saved"]
        first = self.launch(*args)
        self.assertTrue(first.stdout.readline())
        other = subprocess.run(
            [BOX, *args, "run", "true"], env=self.env, capture_output=True, timeout=10
        )
        self.assertNotEqual(other.returncode, 0)
        self.assertIn(b"busy", other.stderr)
        first.communicate("\n", timeout=15)
        self.assertEqual(first.returncode, 0)
        profile = Path(self.env["XDG_STATE_HOME"]) / "cua-box/profiles/saved/firefox"
        self.assertTrue((profile / "prefs.js").is_file())
