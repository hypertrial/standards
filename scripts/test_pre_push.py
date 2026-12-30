"""Tests for .githooks/pre-push using throwaway git repositories.

A stub `make` on PATH records its arguments, so the tests show whether the
gate reached `make ci` without running the real gate. git must be installed;
a missing git fails the suite rather than skipping it.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
HOOK = REPO_ROOT / ".githooks" / "pre-push"
ZERO_SHA = "0" * 40
STUB_MAKE = """#!/bin/sh
printf '%s\\n' "$*" >> "$STUB_LOG"
exit 0
"""


def _env_without_git() -> dict[str, str]:
    """Drop GIT_* so a hook's GIT_DIR cannot point the tests at the real repository."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class PrePushHookTest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertIsNotNone(shutil.which("git"), "git is required to run this suite")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.work = base / "work"
        self.stub_dir = base / "bin"
        self.stub_log = base / "make-calls.log"
        self.work.mkdir()
        self.stub_dir.mkdir()
        stub = self.stub_dir / "make"
        stub.write_text(STUB_MAKE, encoding="utf-8")
        stub.chmod(0o755)

        self._git("init", "-q", "-b", "main")
        (self.work / "README.md").write_text("one\n", encoding="utf-8")
        self._commit("first")
        self.first_sha = self._git("rev-parse", "HEAD").strip()

    def _git(self, *args: str) -> str:
        result = subprocess.run(
            ["git", "-c", "commit.gpgsign=false", *args],
            cwd=self.work,
            capture_output=True,
            text=True,
            env=_env_without_git(),
            check=True,
        )
        return result.stdout

    def _commit(self, message: str) -> None:
        self._git("add", "-A")
        self._git(
            "-c",
            "user.name=Hook Test",
            "-c",
            "user.email=hook-test@example.invalid",
            "commit",
            "-q",
            "-m",
            message,
        )

    def _head(self) -> str:
        return self._git("rev-parse", "HEAD").strip()

    def run_hook(self, stdin: str) -> subprocess.CompletedProcess[str]:
        env = _env_without_git()
        env["PATH"] = f"{self.stub_dir}{os.pathsep}{env.get('PATH', '')}"
        env["STUB_LOG"] = str(self.stub_log)
        return subprocess.run(
            ["sh", str(HOOK)],
            cwd=self.work,
            input=stdin,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def push_line(self, local_sha: str, local_ref: str = "refs/heads/main") -> str:
        return f"{local_ref} {local_sha} refs/heads/main {ZERO_SHA}\n"

    def make_calls(self) -> list[str]:
        if not self.stub_log.exists():
            return []
        return self.stub_log.read_text(encoding="utf-8").splitlines()

    def test_git_commands_ignore_an_inherited_git_dir(self) -> None:
        with mock.patch.dict(os.environ, {"GIT_DIR": str(self.work / "missing.git")}):
            self.assertEqual(self._head(), self.first_sha)

    def test_clean_tree_pushing_head_runs_make_ci(self) -> None:
        result = self.run_hook(self.push_line(self._head()))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.make_calls(), ["ci"])

    def test_annotated_tag_on_head_runs_make_ci(self) -> None:
        self._git(
            "-c",
            "user.name=Hook Test",
            "-c",
            "user.email=hook-test@example.invalid",
            "tag",
            "-a",
            "v9.9.9",
            "-m",
            "release",
        )
        tag_sha = self._git("rev-parse", "refs/tags/v9.9.9").strip()
        self.assertNotEqual(tag_sha, self._head())
        result = self.run_hook(self.push_line(tag_sha, "refs/tags/v9.9.9"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.make_calls(), ["ci"])

    def test_unterminated_line_is_still_gated(self) -> None:
        line = self.push_line(self.first_sha).rstrip("\n")
        (self.work / "README.md").write_text("two\n", encoding="utf-8")
        self._commit("second")
        result = self.run_hook(line)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.make_calls(), [])

    def test_dirty_tree_fails_and_does_not_run_make(self) -> None:
        (self.work / "untracked.txt").write_text("draft\n", encoding="utf-8")
        result = self.run_hook(self.push_line(self._head()))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("uncommitted or untracked changes", result.stderr)
        self.assertEqual(self.make_calls(), [])

    def test_modified_tracked_file_fails_and_does_not_run_make(self) -> None:
        (self.work / "README.md").write_text("two\n", encoding="utf-8")
        result = self.run_hook(self.push_line(self._head()))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.make_calls(), [])

    def test_pushing_a_non_head_sha_fails_and_does_not_run_make(self) -> None:
        (self.work / "README.md").write_text("two\n", encoding="utf-8")
        self._commit("second")
        self.assertNotEqual(self.first_sha, self._head())
        result = self.run_hook(self.push_line(self.first_sha))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refusing to push", result.stderr)
        self.assertEqual(self.make_calls(), [])

    def test_deletion_only_push_exits_zero_without_running_make(self) -> None:
        result = self.run_hook(
            f"(delete) {ZERO_SHA} refs/heads/old {self.first_sha} refs/heads/old\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.make_calls(), [])

    def test_deletion_is_skipped_but_a_mixed_push_is_still_gated(self) -> None:
        stdin = (
            f"(delete) {ZERO_SHA} refs/heads/old {self.first_sha} refs/heads/old\n"
            + self.push_line(self._head())
        )
        result = self.run_hook(stdin)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.make_calls(), ["ci"])


if __name__ == "__main__":
    unittest.main()
