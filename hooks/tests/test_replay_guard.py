from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hooks.pre_tool_use.replay_guard import (
    _committed_target_digest,
    _worktree_target_digest,
    check_command,
)

ROOT = Path(__file__).resolve().parents[2]
GUARD = ROOT / "hooks" / "pre_tool_use" / "replay_guard.py"
CONFIG = ROOT / "configs" / "droid.toml"
RUNNER = ROOT / "scripts" / "skill-replay"


def _load_runner():
    loader = importlib.machinery.SourceFileLoader("skill_replay_mod", str(RUNNER))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    assert spec is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=True)


def _init_replay_repo(
    root: Path, *, with_existing_scenario: bool = True
) -> tuple[Path, Path]:
    bare = root / "origin.git"
    repo = root / "repo"
    bare.mkdir()
    repo.mkdir()
    _run(["git", "init", "--bare", "-b", "main"], bare)
    _run(["git", "init", "-b", "main"], repo)
    _run(["git", "config", "user.name", "Test"], repo)
    _run(["git", "config", "user.email", "test@example.com"], repo)
    _run(["git", "remote", "add", "origin", str(bare)], repo)

    (repo / "scripts").mkdir()
    (repo / "scripts" / "skill-replay").write_text("#!/usr/bin/env python3\n")
    (repo / "AGENTS.md").write_text("# agents\n")
    (repo / "skills" / "babysit" / "scripts").mkdir(parents=True)
    (repo / "skills" / "babysit" / "SKILL.md").write_text("# babysit\n")
    pw = repo / "skills" / "babysit" / "scripts" / "pr-watch"
    pw.write_text("#!/usr/bin/env python3\nprint('old')\n")
    pw.chmod(0o755)
    (repo / "skills" / "babysit" / "tests").mkdir(parents=True)
    (repo / "skills" / "babysit" / "tests" / "test_pw.py").write_text("assert True\n")

    bank = repo / "tests" / "skills" / "replay"
    bank.mkdir(parents=True)
    if with_existing_scenario:
        _add_scenario_files(repo, "babysit", "existing-case")

    _run(["git", "add", "-A"], repo)
    _run(["git", "commit", "-q", "-m", "init"], repo)
    _run(["git", "push", "-q", "-u", "origin", "main"], repo)
    _run(["git", "remote", "set-head", "origin", "main"], repo)
    _run(["git", "checkout", "-q", "-b", "fix/test"], repo)
    return repo, bare


def _add_scenario_files(repo: Path, target: str, name: str) -> Path:
    scen = repo / "tests" / "skills" / "replay" / target / name
    scen.mkdir(parents=True, exist_ok=True)
    (scen / "scenario.toml").write_text(
        f'skill = "{target}"\nprovenance = "p"\ngoal = "g"\nbrief = "b"\n'
        'rubric = "r"\nadmitted = "2026-12-08 control 0/2 at origin/main, edit 2/2 at abc+worktree"\n'
    )
    for step in ("setup", "observe"):
        p = scen / step
        p.write_text("#!/usr/bin/env bash\nexit 0\n")
        p.chmod(0o755)
    return scen


def _write_proof(
    repo: Path, target: str, digest: str, passed: list[str], improved: list[str]
) -> None:
    git_dir = Path(_run(["git", "rev-parse", "--git-dir"], repo).stdout.strip())
    if not git_dir.is_absolute():
        git_dir = (repo / git_dir).resolve()
    proof_path = git_dir / "skill-replay-proof.json"
    data = json.loads(proof_path.read_text()) if proof_path.is_file() else {}
    data.setdefault(target, {})[digest] = {"passed": passed, "improved": improved}
    proof_path.write_text(json.dumps(data))


def _invoke_hook(
    command: str, cwd: Path, *, config: Path | None = CONFIG
) -> dict[str, object]:
    argv = [sys.executable, str(GUARD)]
    if config is not None:
        argv.extend(["--config-file", str(config)])
    out = subprocess.run(
        argv,
        input=json.dumps(
            {
                "hook_event_name": "PreToolUse",
                "tool_name": "Execute",
                "cwd": str(cwd),
                "tool_input": {"command": command},
            }
        ),
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(out.stdout or "{}").get("hookSpecificOutput", {})


class ReplayGuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_denies_incident_chained_commit_and_push_without_replay(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "scripts" / "pr-watch").write_text(
            "#!/usr/bin/env python3\nprint('new')\n"
        )
        cmd = (
            f"cd {repo} && git add skills/babysit && "
            "git commit -q -m 'fix(babysit): sync' && git push -u origin HEAD"
        )
        reason = check_command(cmd, str(self.root))
        self.assertIsNotNone(reason)
        assert reason is not None
        self.assertIn("babysit", reason)
        self.assertIn("skill-replay admit", reason)

    def test_denies_when_only_unrelated_scenario_passed_both_arms(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "scripts" / "pr-watch").write_text(
            "#!/usr/bin/env python3\nprint('new')\n"
        )
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "fix(babysit): sync"], repo)
        digest = _committed_target_digest(repo, "babysit")
        assert digest is not None
        # Mirrors PR #45: existing scenario passed 2/2 on both arms (improved=[]).
        _write_proof(repo, "babysit", digest, passed=["existing-case"], improved=[])

        for cmd in ("git push -u origin HEAD", "gh pr create --title x --body y"):
            reason = check_command(cmd, str(repo))
            self.assertIsNotNone(reason, cmd)
            assert reason is not None
            self.assertIn("no scenario moved", reason)

    def test_denies_when_admitted_scenario_not_committed_yet(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "scripts" / "pr-watch").write_text(
            "#!/usr/bin/env python3\nprint('new')\n"
        )
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "fix(babysit): sync"], repo)
        _add_scenario_files(repo, "babysit", "new-case")
        digest = _committed_target_digest(repo, "babysit")
        assert digest is not None
        _write_proof(
            repo,
            "babysit",
            digest,
            passed=["existing-case", "new-case"],
            improved=["new-case"],
        )

        reason = check_command("git push -u origin HEAD", str(repo))
        self.assertIsNotNone(reason)
        assert reason is not None
        self.assertIn("not committed yet", reason)

    def test_denies_when_existing_scenario_not_verified_after_admit(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "scripts" / "pr-watch").write_text(
            "#!/usr/bin/env python3\nprint('new')\n"
        )
        _add_scenario_files(repo, "babysit", "new-case")
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "fix(babysit): sync + scenario"], repo)
        digest = _committed_target_digest(repo, "babysit")
        assert digest is not None
        # Only admit ran; existing-case was never run.
        _write_proof(
            repo, "babysit", digest, passed=["new-case"], improved=["new-case"]
        )

        reason = check_command("git push -u origin HEAD", str(repo))
        self.assertIsNotNone(reason)
        assert reason is not None
        self.assertIn("existing-case", reason)
        self.assertIn("skill-replay run babysit", reason)

    def test_allows_when_admitted_committed_and_existing_verified(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "scripts" / "pr-watch").write_text(
            "#!/usr/bin/env python3\nprint('new')\n"
        )
        _add_scenario_files(repo, "babysit", "new-case")
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "fix(babysit): sync + scenario"], repo)
        digest = _committed_target_digest(repo, "babysit")
        assert digest is not None
        _write_proof(
            repo,
            "babysit",
            digest,
            passed=["existing-case", "new-case"],
            improved=["new-case"],
        )

        self.assertIsNone(check_command("git push -u origin HEAD", str(repo)))
        self.assertIsNone(check_command("gh pr create --title x --body y", str(repo)))

    def test_allows_when_existing_scenario_improves_on_run(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "SKILL.md").write_text("# babysit refined\n")
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "fix(babysit): refine"], repo)
        digest = _committed_target_digest(repo, "babysit")
        assert digest is not None
        _write_proof(
            repo,
            "babysit",
            digest,
            passed=["existing-case"],
            improved=["existing-case"],
        )

        self.assertIsNone(check_command("git push -u origin HEAD", str(repo)))

    def test_denies_if_skill_edited_after_replay_proof(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        pw = repo / "skills" / "babysit" / "scripts" / "pr-watch"
        pw.write_text("#!/usr/bin/env python3\nprint('v1')\n")
        _add_scenario_files(repo, "babysit", "new-case")
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "v1"], repo)
        v1_digest = _committed_target_digest(repo, "babysit")
        assert v1_digest is not None
        _write_proof(
            repo,
            "babysit",
            v1_digest,
            passed=["existing-case", "new-case"],
            improved=["new-case"],
        )
        # Edit again without re-running skill-replay.
        pw.write_text("#!/usr/bin/env python3\nprint('v2')\n")
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "v2"], repo)

        self.assertIsNotNone(check_command("git push -u origin HEAD", str(repo)))

    def test_guards_agents_md_changes(self) -> None:
        repo, _ = _init_replay_repo(self.root, with_existing_scenario=False)
        (repo / "AGENTS.md").write_text("# agents updated\n")
        _run(["git", "add", "AGENTS.md"], repo)
        _run(["git", "commit", "-q", "-m", "fix(agents): rule"], repo)

        reason = check_command("git push -u origin HEAD", str(repo))
        self.assertIsNotNone(reason)
        assert reason is not None
        self.assertIn("AGENTS.md", reason)

        _add_scenario_files(repo, "AGENTS.md", "new-agents-case")
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "test(agents): scenario"], repo)
        digest = _committed_target_digest(repo, "AGENTS.md")
        assert digest is not None
        _write_proof(
            repo,
            "AGENTS.md",
            digest,
            passed=["new-agents-case"],
            improved=["new-agents-case"],
        )
        self.assertIsNone(check_command("git push -u origin HEAD", str(repo)))

    def test_digest_matches_skill_replay_runner(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        # Ensure __pycache__ and tests/ are ignored identically by both.
        cache = repo / "skills" / "babysit" / "__pycache__"
        cache.mkdir()
        (cache / "x.pyc").write_bytes(b"\x00\x01")
        (repo / "skills" / "babysit" / "tests" / "test_pw.py").write_text(
            "assert 1 == 1\n"
        )

        runner = _load_runner()
        for target in ("babysit", "AGENTS.md"):
            self.assertEqual(
                runner.target_digest(repo, target),
                _worktree_target_digest(repo, target),
            )
            self.assertEqual(
                runner.target_digest(repo, target),
                _committed_target_digest(repo, target),
            )

        # record_proof writes a proof file that replay_guard reads and accepts.
        (repo / "skills" / "babysit" / "SKILL.md").write_text("# updated\n")
        _add_scenario_files(repo, "babysit", "fresh-case")
        runner.record_proof(
            repo, "babysit", {"existing-case", "fresh-case"}, {"fresh-case"}
        )
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "proved"], repo)
        self.assertIsNone(check_command("git push -u origin HEAD", str(repo)))

    def test_allows_non_skill_edits_tests_only_deletes_and_other_repos(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        # Unit test only + non-skill file.
        (repo / "skills" / "babysit" / "tests" / "test_pw.py").write_text(
            "assert 2 == 2\n"
        )
        (repo / "README.md").write_text("hello\n")
        _run(["git", "add", "-A"], repo)
        _run(["git", "commit", "-q", "-m", "test: unit only"], repo)
        self.assertIsNone(check_command("git push -u origin HEAD", str(repo)))

        # Unproven skill edit still allowed for dry-run, delete, heredoc, or other repo.
        (repo / "skills" / "babysit" / "SKILL.md").write_text("# changed\n")
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "unproven"], repo)
        for cmd in (
            "git push --dry-run origin HEAD",
            "git push --delete origin old-branch",
            "git push origin :old-branch",
            "gh pr create --repo other/repo --title x --body y",
            "cat <<'EOF'\ngit push -u origin HEAD\nEOF",
            "git -C $UNKNOWN_DIR push origin HEAD",
        ):
            self.assertIsNone(check_command(cmd, str(repo)), cmd)

        # Non-skill-replay repo fails open.
        other = self.root / "other"
        other.mkdir()
        _run(["git", "init", "-b", "main"], other)
        self.assertIsNone(check_command("git push origin main", str(other)))

    def test_registered_hook_cli_denies_and_respects_config_toggle(self) -> None:
        repo, _ = _init_replay_repo(self.root)
        (repo / "skills" / "babysit" / "SKILL.md").write_text("# changed\n")
        _run(["git", "add", "skills/babysit"], repo)
        _run(["git", "commit", "-q", "-m", "unproven"], repo)

        denied = _invoke_hook("git push -u origin HEAD", repo)
        self.assertEqual(denied.get("permissionDecision"), "deny")
        self.assertIn("skill-replay admit", str(denied.get("permissionDecisionReason")))

        disabled_cfg = self.root / "disabled.toml"
        disabled_cfg.write_text("[hooks.pre_tool_use.replay]\nenabled = false\n")
        allowed = _invoke_hook("git push -u origin HEAD", repo, config=disabled_cfg)
        self.assertNotEqual(allowed.get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
