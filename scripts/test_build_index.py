"""Tests for scripts/build_index.py using temporary fixture repositories."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from typing import Any

from build_index import BuildError, main, render_index

DEMO_STANDARD = """# Demo standard

**Hypertrial Standards · v1.0.0**

Intro text.

## Applicability

Applies to demo projects.

## Terms

### Gates

| Term | Definition | Source |
| --- | --- | --- |
| **gate** | A *required* `check` with [docs](#applicability). | local |
| plain | Not a term, because the name is not bold. | local |

### Runs

| Term | Definition |
| --- | --- |
| **run** | One invocation of a \\| pipeline. | local |

## Acceptance checks

- Run the demo.
"""

OTHER_STANDARD = """# Alpha standard

**Hypertrial Standards · v1.0.0**

## Applicability

Applies.

## Terms

| Term | Definition |
| --- | --- |
| **alpha term** | First definition. |

## Acceptance checks

- Check it.
"""

CHANGELOG = """# Changelog

## Unreleased

## v1.0.0 — 2026-01-01

- First release.
"""

README = "# Demo\n\n- [Demo standard](standards/demo.md)\n- [Alpha](standards/alpha.md)\n"


class FixtureTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("standards/demo.md", DEMO_STANDARD)
        self.write("standards/alpha.md", OTHER_STANDARD)
        self.write("README.md", README)
        self.write("CHANGELOG.md", CHANGELOG)
        self.write("AGENTS.md", "# Agents\n")

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class IndexShapeTest(FixtureTest):
    def test_index_has_schema_version_and_sorted_standards(self) -> None:
        index = json.loads(render_index(self.root))
        self.assertEqual(index["schema"], 1)
        self.assertEqual(index["version"], "1.0.0")
        self.assertEqual([entry["id"] for entry in index["standards"]], ["alpha", "demo"])

    def test_standard_entry_fields(self) -> None:
        demo = _entry(self.root, "demo")
        self.assertEqual(demo["title"], "Demo standard")
        self.assertEqual(demo["path"], "standards/demo.md")
        self.assertEqual(
            demo["anchors"],
            ["demo-standard", "applicability", "terms", "gates", "runs", "acceptance-checks"],
        )

    def test_terms_are_extracted_from_h3_subsections_and_bold_rows_only(self) -> None:
        demo = _entry(self.root, "demo")
        self.assertEqual(
            demo["terms"],
            [
                {
                    "term": "gate",
                    "id": "gate",
                    "anchor": "gates",
                    "definition": "A required check with docs.",
                },
                {
                    "term": "run",
                    "id": "run",
                    "anchor": "runs",
                    "definition": "One invocation of a | pipeline.",
                },
            ],
        )

    def test_term_id_is_slug_of_name(self) -> None:
        alpha = _entry(self.root, "alpha")
        self.assertEqual(alpha["terms"][0]["id"], "alpha-term")

    def test_output_has_sorted_keys_and_trailing_newline(self) -> None:
        text = render_index(self.root)
        self.assertTrue(text.endswith("}\n"))
        self.assertFalse(text.endswith("\n\n"))
        expected = json.dumps(json.loads(text), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        self.assertEqual(text, expected)


class DeterminismTest(FixtureTest):
    def test_rendering_twice_is_identical(self) -> None:
        self.assertEqual(render_index(self.root), render_index(self.root))

    def test_main_writes_byte_identical_files_on_repeat_runs(self) -> None:
        first = self.root / "out" / "first.json"
        second = self.root / "out" / "second.json"
        self.assertEqual(main(["--root", str(self.root), "--output", str(first)]), 0)
        self.assertEqual(main(["--root", str(self.root), "--output", str(second)]), 0)
        self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_default_output_is_dist_standards_json(self) -> None:
        self.assertEqual(main(["--root", str(self.root)]), 0)
        self.assertTrue((self.root / "dist" / "standards.json").is_file())


class ErrorTest(FixtureTest):
    def test_standard_without_title_line_fails(self) -> None:
        self.write("standards/demo.md", DEMO_STANDARD.replace("# Demo standard", "# Demo"))
        with self.assertRaises(BuildError):
            render_index(self.root)

    def test_missing_release_heading_fails(self) -> None:
        self.write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n")
        with self.assertRaises(BuildError):
            render_index(self.root)

    def test_main_returns_one_on_build_error(self) -> None:
        self.write("CHANGELOG.md", "# Changelog\n")
        with redirect_stderr(io.StringIO()):
            code = main(["--root", str(self.root), "--output", str(self.root / "x.json")])
        self.assertEqual(code, 1)
        self.assertFalse((self.root / "x.json").exists())


def _entry(root: Path, standard_id: str) -> dict[str, Any]:
    index: dict[str, Any] = json.loads(render_index(root))
    for entry in index["standards"]:
        if entry["id"] == standard_id:
            found: dict[str, Any] = entry
            return found
    raise AssertionError(f"no standard {standard_id!r} in index")


if __name__ == "__main__":
    unittest.main()
