"""Check that the root Makefile keeps the contracts in standards/make.md.

Run by `make verify`, not `make test`, because it runs make inside a temporary
copy of the repository. The copy reuses the real .venv through a symlink, so
no network is needed. Missing make is a failure, not a skip.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GENERATED_NAMES = frozenset({".git", ".venv", "dist", ".mypy_cache", ".ruff_cache", "__pycache__"})
MAKE_VARIABLES_TO_DROP = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")


def _entries(root: Path) -> dict[str, str]:
    """Map every path under root to a content hash, or to its kind for dirs and links."""
    found: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        base = Path(dirpath)
        for name in dirnames:
            path = base / name
            rel = path.relative_to(root).as_posix()
            found[rel] = "symlink" if path.is_symlink() else "dir"
        for name in filenames:
            path = base / name
            rel = path.relative_to(root).as_posix()
            found[rel] = os.readlink(path) if path.is_symlink() else _digest(path)
    return found


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _without_generated(entries: dict[str, str]) -> dict[str, str]:
    return {
        rel: value
        for rel, value in entries.items()
        if not any(part in GENERATED_NAMES for part in Path(rel).parts)
    }


def _without_dist(entries: dict[str, str]) -> dict[str, str]:
    return {
        rel: value
        for rel, value in entries.items()
        if rel != "dist" and not rel.startswith("dist/")
    }


class RootMakefileTest(unittest.TestCase):
    def setUp(self) -> None:
        self.assertIsNotNone(shutil.which("make"), "make is required to run this suite")
        self.assertTrue(
            (REPO_ROOT / ".venv" / "bin" / "python").exists(),
            "the root Makefile suite needs .venv; run make setup first",
        )
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.copy = Path(tmp.name) / "repo"
        shutil.copytree(
            REPO_ROOT,
            self.copy,
            ignore=shutil.ignore_patterns(*GENERATED_NAMES),
            copy_function=shutil.copy2,
        )
        os.symlink(REPO_ROOT / ".venv", self.copy / ".venv")

    def make(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k not in MAKE_VARIABLES_TO_DROP}
        return subprocess.run(
            ["make", *args],
            cwd=self.copy,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def assertMakeSucceeds(self, *args: str) -> subprocess.CompletedProcess[str]:
        result = self.make(*args)
        self.assertEqual(
            result.returncode,
            0,
            f"make {' '.join(args)} should exit 0\n{result.stdout}{result.stderr}",
        )
        return result

    def test_bare_make_matches_help_and_creates_nothing(self) -> None:
        before = _entries(self.copy)
        bare = self.assertMakeSucceeds()
        helped = self.assertMakeSucceeds("help")
        self.assertEqual(bare.stdout, helped.stdout)
        self.assertEqual(_entries(self.copy), before)

    def test_dry_run_check_uses_format_check_not_a_rewrite(self) -> None:
        lines = self.assertMakeSucceeds("-n", "check").stdout.splitlines()
        self.assertTrue(any("ruff format --check" in line for line in lines), lines)
        rewrites = [line for line in lines if re.search(r"ruff format(?! --check)", line)]
        self.assertEqual(rewrites, [], "check must never run a rewriting formatter")

    def test_dry_run_ci_runs_build_then_check_then_verify_once(self) -> None:
        lines = self.assertMakeSucceeds("-n", "ci").stdout.splitlines()

        def position(fragment: str) -> int:
            matches = [i for i, line in enumerate(lines) if fragment in line]
            self.assertTrue(matches, f"ci plan lacks {fragment!r}: {lines}")
            return matches[0]

        build = position("build_index.py --output dist/standards.json")
        unit_tests = position("-p 'test_*.py'")
        suites = position("-p '*_suite.py'")
        self.assertLess(build, unit_tests)
        self.assertLess(unit_tests, suites)
        self.assertEqual(sum("scripts/check.py" in line for line in lines), 1)
        self.assertEqual(sum("ruff format --check" in line for line in lines), 1)

    def test_clean_removes_only_dist(self) -> None:
        (self.copy / "dist").mkdir()
        (self.copy / "dist" / "out.txt").write_text("built\n", encoding="utf-8")
        before = _entries(self.copy)

        self.assertMakeSucceeds("clean")

        self.assertEqual(_entries(self.copy), _without_dist(before))

    def test_clean_cannot_be_widened_from_the_command_line(self) -> None:
        (self.copy / "dist").mkdir()
        before = _entries(self.copy)

        self.assertMakeSucceeds("clean", "DIST=.")

        after = _entries(self.copy)
        self.assertEqual(after, _without_dist(before))
        self.assertTrue((self.copy / "README.md").is_file())
        self.assertTrue((self.copy / "standards").is_dir())

    def test_check_leaves_tracked_files_byte_identical(self) -> None:
        before = _without_generated(_entries(self.copy))

        self.assertMakeSucceeds("check")

        self.assertEqual(_without_generated(_entries(self.copy)), before)


if __name__ == "__main__":
    unittest.main()
