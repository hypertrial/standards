"""Check that examples/Makefile behaves as its comments document.

Run by `make verify` (not `make test`) because it needs Node.js and npm.

The suite builds a minimal npm project in a temporary directory, copies the
example Makefile in and drives it with the real make and npm. Missing make,
npm or node is a failure, not a skip: this suite is a required gate.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_MAKEFILE = REPO_ROOT / "examples" / "Makefile"
SCRIPT_NAMES = ("build", "test", "lint", "format", "format-check", "typecheck", "verify", "clean")
# A file named like a target must not stop that target from running (.PHONY).
TARGET_NAMED_FILES = (
    "help",
    "setup",
    "build",
    "test",
    "lint",
    "format",
    "format-check",
    "typecheck",
    "check",
    "verify",
    "ci",
    "clean",
)
MAKE_VARIABLES_TO_DROP = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")


def _script(name: str) -> str:
    """Return a node one-liner that logs its run to ran.log and does its work."""
    js = f'require("fs").appendFileSync("ran.log", "{name}\\n");'
    if name == "build":
        js += (
            ' require("fs").mkdirSync("dist", {recursive: true});'
            ' require("fs").writeFileSync("dist/out.txt", "built\\n");'
        )
    if name == "clean":
        js += ' require("fs").rmSync("dist", {recursive: true, force: true});'
    return f"node -e '{js}'"


class ExampleMakefileTest(unittest.TestCase):
    def setUp(self) -> None:
        for tool in ("make", "npm", "node"):
            self.assertIsNotNone(shutil.which(tool), f"{tool} is required to run this suite")

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copyfile(EXAMPLE_MAKEFILE, self.root / "Makefile")
        package = {
            "name": "example-fixture",
            "version": "1.0.0",
            "private": True,
            "scripts": {name: _script(name) for name in SCRIPT_NAMES},
        }
        self._write_json("package.json", package)
        self._write_json(
            "package-lock.json",
            {
                "name": "example-fixture",
                "version": "1.0.0",
                "lockfileVersion": 3,
                "requires": True,
                "packages": {"": {"name": "example-fixture", "version": "1.0.0"}},
            },
        )
        for name in TARGET_NAMED_FILES:
            (self.root / name).write_text("not a make target\n", encoding="utf-8")

    def _write_json(self, rel: str, data: object) -> None:
        (self.root / rel).write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def _read_package(self) -> dict[str, object]:
        data: dict[str, object] = json.loads((self.root / "package.json").read_text("utf-8"))
        return data

    def make(self, *targets: str) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k not in MAKE_VARIABLES_TO_DROP}
        return subprocess.run(
            ["make", *targets],
            cwd=self.root,
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )

    def assertMakeSucceeds(self, *targets: str) -> subprocess.CompletedProcess[str]:
        result = self.make(*targets)
        self.assertEqual(
            result.returncode,
            0,
            f"make {' '.join(targets)} should exit 0\n{result.stdout}{result.stderr}",
        )
        return result

    def assertMakeFails(self, *targets: str) -> None:
        result = self.make(*targets)
        self.assertNotEqual(
            result.returncode,
            0,
            f"make {' '.join(targets)} should exit nonzero\n{result.stdout}{result.stderr}",
        )

    def test_help_works_before_setup_without_changing_the_project(self) -> None:
        result = self.assertMakeSucceeds("help")
        self.assertIn("setup", result.stdout)
        self.assertMakeSucceeds()
        self.assertFalse((self.root / "node_modules").exists())

    def test_ci_passes_after_setup_and_runs_each_shared_step_once(self) -> None:
        self.assertMakeSucceeds("setup")
        self.assertMakeSucceeds("ci")

        ran = (self.root / "ran.log").read_text(encoding="utf-8").split()
        for name in ("build", "format-check", "lint", "typecheck", "test", "verify"):
            self.assertIn(name, ran)
        self.assertEqual(ran.count("build"), 1, "build is a shared prerequisite and runs once")
        self.assertEqual(ran.count("test"), 1, "test is a shared prerequisite and runs once")

    def test_clean_removes_dist_and_preserves_evidence(self) -> None:
        self.assertMakeSucceeds("setup")
        self.assertMakeSucceeds("build")
        (self.root / "evidence").mkdir()
        (self.root / "evidence" / "result.txt").write_text("kept\n", encoding="utf-8")

        self.assertMakeSucceeds("clean")

        self.assertFalse((self.root / "dist").exists())
        self.assertEqual(
            (self.root / "evidence" / "result.txt").read_text(encoding="utf-8"),
            "kept\n",
        )

    def test_missing_required_script_fails_when_npmrc_allows_missing_scripts(self) -> None:
        self.assertMakeSucceeds("setup")
        (self.root / ".npmrc").write_text("if-present=true\n", encoding="utf-8")
        package = self._read_package()
        scripts = package["scripts"]
        assert isinstance(scripts, dict)
        del scripts["lint"]
        self._write_json("package.json", package)

        lint = self.make("lint")
        self.assertNotEqual(lint.returncode, 0, lint.stdout + lint.stderr)
        self.assertRegex(
            lint.stdout + lint.stderr,
            r"Missing script:.*\blint\b",
            "the failure must name the missing lint script",
        )
        self.assertMakeFails("check")
        self.assertMakeFails("ci")


if __name__ == "__main__":
    unittest.main()
