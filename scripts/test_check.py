"""Tests for scripts/check.py using temporary fixture repositories."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

from check import check_repo, main
from standards_lib import parse_markdown, plain_text, slugify

VALID_STANDARD = """# Demo standard

**Hypertrial Standards · v1.0.0**

Intro text.

## Applicability

Applies to demo projects.

## Terms

| Term | Definition | Source |
| --- | --- | --- |
| **gate** | A required check. | local |

## Acceptance checks

- Run the demo.
"""

CHANGELOG = """# Changelog

## Unreleased

## v1.0.0 — 2026-01-01

- First release.
"""

README = """# Demo

- [Demo standard](standards/demo.md)
"""

AGENTS = "# Agents\n"


class RepoFixture(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.write("standards/demo.md", VALID_STANDARD)
        self.write("README.md", README)
        self.write("CHANGELOG.md", CHANGELOG)
        self.write("AGENTS.md", AGENTS)

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def problems(self) -> list[str]:
        return [problem.render() for problem in check_repo(self.root)]

    def assert_problem(self, fragment: str) -> None:
        messages = self.problems()
        self.assertTrue(
            any(fragment in message for message in messages),
            f"expected a problem containing {fragment!r}, got {messages}",
        )


class ValidRepoTest(RepoFixture):
    def test_valid_fixture_has_no_problems(self) -> None:
        self.assertEqual(self.problems(), [])

    def test_main_returns_zero_and_prints_nothing_for_valid_repo(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["--root", str(self.root)])
        self.assertEqual(code, 0)
        self.assertEqual(stderr.getvalue(), "")

    def test_main_returns_one_and_reports_location_for_problem(self) -> None:
        self.write("standards/demo.md", VALID_STANDARD.replace("## Terms", "## Glossary"))
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("standards/demo.md:1: missing required section '## Terms'", stderr.getvalue())


class StructureTest(RepoFixture):
    def test_missing_required_section_is_reported(self) -> None:
        self.write(
            "standards/demo.md",
            VALID_STANDARD.replace("## Acceptance checks", "## Checks"),
        )
        self.assert_problem("missing required section '## Acceptance checks'")

    def test_applicability_must_come_first(self) -> None:
        text = VALID_STANDARD.replace("## Applicability", "## Scope").replace(
            "## Terms", "## Applicability\n\nLate.\n\n## Terms"
        )
        self.write("standards/demo.md", text)
        self.assert_problem("'## Applicability' must be the first H2 section")

    def test_acceptance_checks_must_come_last(self) -> None:
        text = VALID_STANDARD + "\n## Appendix\n\nExtra.\n"
        self.write("standards/demo.md", text)
        self.assert_problem("'## Acceptance checks' must be the last H2 section")

    def test_other_h2_sections_are_allowed_between(self) -> None:
        text = VALID_STANDARD.replace("## Terms", "## Commands\n\nText.\n\n## Terms")
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])

    def test_title_line_must_name_a_standard(self) -> None:
        self.write("standards/demo.md", VALID_STANDARD.replace("# Demo standard", "# Demo"))
        self.assert_problem("line 1 must be '# <Title> standard'")


class VersionTest(RepoFixture):
    def test_wrong_version_line_is_reported(self) -> None:
        self.write(
            "standards/demo.md",
            VALID_STANDARD.replace("v1.0.0**", "v0.9.0**"),
        )
        self.assert_problem("version v0.9.0 does not match newest CHANGELOG.md release v1.0.0")

    def test_missing_version_line_is_reported(self) -> None:
        self.write(
            "standards/demo.md",
            VALID_STANDARD.replace("**Hypertrial Standards · v1.0.0**", "Version: 1.0.0"),
        )
        self.assert_problem("missing version line")

    def test_newest_release_is_the_first_version_heading(self) -> None:
        self.write(
            "CHANGELOG.md",
            "# Changelog\n\n## Unreleased\n\n## v1.1.0 — 2026-02-01\n\n## v1.0.0 — 2026-01-01\n",
        )
        self.write("standards/demo.md", VALID_STANDARD.replace("v1.0.0**", "v1.1.0**"))
        self.assertEqual(self.problems(), [])

    def test_changelog_without_release_heading_is_reported(self) -> None:
        self.write("CHANGELOG.md", "# Changelog\n\n## Unreleased\n")
        self.assert_problem("no '## vX.Y.Z' release heading")


class TermTest(RepoFixture):
    def test_duplicate_term_across_standards_is_reported(self) -> None:
        self.write(
            "standards/other.md",
            VALID_STANDARD.replace("# Demo standard", "# Other standard").replace(
                "**gate**", "**GATE**"
            ),
        )
        self.write("README.md", README + "- [Other](standards/other.md)\n")
        self.assert_problem("term 'GATE' is already defined at standards/demo.md:")

    def test_standard_without_term_rows_is_reported(self) -> None:
        text = VALID_STANDARD.replace(
            "| **gate** | A required check. | local |", "| gate | Plain. | local |"
        )
        self.write("standards/demo.md", text)
        self.assert_problem("Terms section has no '**term**' table rows")

    def test_term_without_definition_is_reported(self) -> None:
        text = VALID_STANDARD.replace(
            "| **gate** | A required check. | local |", "| **gate** |  | local |"
        )
        self.write("standards/demo.md", text)
        self.assert_problem("term 'gate' has no definition")


class LinkTest(RepoFixture):
    def test_broken_relative_link_is_reported(self) -> None:
        self.write(
            "standards/demo.md",
            VALID_STANDARD.replace("Intro text.", "See [missing](missing.md)."),
        )
        self.assert_problem("broken link 'missing.md'")

    def test_broken_anchor_is_reported(self) -> None:
        self.write(
            "standards/demo.md",
            VALID_STANDARD.replace("Intro text.", "See [here](#nowhere)."),
        )
        self.assert_problem("broken anchor '#nowhere' in standards/demo.md")

    def test_valid_heading_and_explicit_anchors_resolve(self) -> None:
        links = "[a](#acceptance-checks) [b](demo.md#terms) [c](#custom-point)"
        text = VALID_STANDARD.replace(
            "Intro text.",
            f'{links} <a id="custom-point"></a>',
        )
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])

    def test_link_inside_code_fence_is_ignored(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "```markdown\n[x](missing.md) and [y](#nowhere)\n```\n",
        )
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])

    def test_link_inside_inline_code_is_ignored(self) -> None:
        text = VALID_STANDARD.replace("Intro text.", "Write `[x](missing.md)` literally.")
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])

    def test_external_links_are_not_fetched(self) -> None:
        text = VALID_STANDARD.replace("Intro text.", "See [site](https://example.com/page).")
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])


class HandbookLinkTest(RepoFixture):
    def test_handbook_blob_link_is_rejected(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "See [file](https://github.com/hypertrial/handbook/blob/main/README.md).",
        )
        self.write("standards/demo.md", text)
        self.assert_problem("must not link to handbook blob or tree pages")

    def test_handbook_tree_link_is_rejected(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "See https://github.com/hypertrial/handbook/tree/main/docs.",
        )
        self.write("standards/demo.md", text)
        self.assert_problem("must not link to handbook blob or tree pages")

    def test_handbook_root_link_is_rejected_in_standards(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "See [handbook](https://github.com/hypertrial/handbook).",
        )
        self.write("standards/demo.md", text)
        self.assert_problem("only README.md links the handbook repo root")

    def test_handbook_root_link_is_allowed_in_readme(self) -> None:
        self.write(
            "README.md", README + "\nSee [handbook](https://github.com/hypertrial/handbook).\n"
        )
        self.assertEqual(self.problems(), [])

    def test_similar_repository_name_is_not_handbook(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "See https://github.com/hypertrial/handbook-tools/blob/main/x.md.",
        )
        self.write("standards/demo.md", text)
        self.assertEqual(self.problems(), [])


class ReadmeTest(RepoFixture):
    def test_readme_missing_a_standard_is_reported(self) -> None:
        self.write(
            "standards/other.md", VALID_STANDARD.replace("# Demo standard", "# Other standard")
        )
        self.assert_problem("README.md:1: does not link to standards/other.md")

    def test_readme_linking_every_standard_passes(self) -> None:
        other = VALID_STANDARD.replace("# Demo standard", "# Other standard").replace(
            "**gate**", "**other**"
        )
        self.write("standards/other.md", other)
        self.write("README.md", README + "- [Other](standards/other.md)\n")
        self.assertEqual(self.problems(), [])


class SlugTest(unittest.TestCase):
    def test_github_slug_rules(self) -> None:
        self.assertEqual(slugify("Acceptance checks"), "acceptance-checks")
        self.assertEqual(slugify("Hypertrial Standards · v0.1.0"), "hypertrial-standards--v010")
        self.assertEqual(slugify("Use `make check`"), "use-make-check")
        self.assertEqual(slugify("snake_case Name"), "snake_case-name")

    def test_duplicate_headings_get_numeric_suffixes(self) -> None:
        md = parse_markdown("# Title\n\n## Notes\n\n## Notes\n\n## Notes\n")
        self.assertEqual(
            [heading.slug for heading in md.headings],
            ["title", "notes", "notes-1", "notes-2"],
        )


class HandbookSpellingTest(RepoFixture):
    def test_handbook_git_suffix_link_is_rejected_in_standards(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "Clone https://github.com/hypertrial/handbook.git for the glossary.",
        )
        self.write("standards/demo.md", text)
        self.assert_problem("must not link to the handbook")

    def test_handbook_ssh_form_is_rejected_in_standards(self) -> None:
        text = VALID_STANDARD.replace(
            "Intro text.",
            "Clone git@github.com:hypertrial/handbook for the glossary.",
        )
        self.write("standards/demo.md", text)
        self.assert_problem("must not link to the handbook")

    def test_handbook_ssh_form_is_rejected_outside_readme(self) -> None:
        self.write("AGENTS.md", "# Agents\n\nSee git@github.com:hypertrial/handbook.\n")
        self.assert_problem("handbook may be linked only as the repo root in README.md")


class ReleaseNotesTest(RepoFixture):
    def test_broken_link_in_release_notes_is_reported(self) -> None:
        self.write("releases/v1.0.0.md", "# v1.0.0\n\nSee [gone](missing.md).\n")
        self.assert_problem("releases/v1.0.0.md:3: broken link 'missing.md'")

    def test_valid_release_notes_link_passes(self) -> None:
        self.write("releases/v1.0.0.md", "# v1.0.0\n\nSee [demo](../standards/demo.md#terms).\n")
        self.assertEqual(self.problems(), [])


class ProtectedCodeTest(unittest.TestCase):
    def test_dunder_name_in_code_survives_plain_text(self) -> None:
        self.assertEqual(plain_text("Call `__init__` first."), "Call __init__ first.")

    def test_angle_bracket_in_code_survives_plain_text(self) -> None:
        self.assertEqual(plain_text("Use `<component>` here."), "Use <component> here.")

    def test_emphasis_outside_code_is_still_removed(self) -> None:
        self.assertEqual(
            plain_text("**bold** and `__x__` and *em*"),
            "bold and __x__ and em",
        )

    def test_dunder_and_tag_in_heading_survive_slug(self) -> None:
        md = parse_markdown("## `__init__` and `<component>`\n")
        self.assertEqual(md.headings[0].text, "__init__ and <component>")
        self.assertEqual(md.headings[0].slug, "__init__-and-component")


if __name__ == "__main__":
    unittest.main()
