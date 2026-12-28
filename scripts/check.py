"""Check the Hypertrial standards documents against the document spec.

Usage: python3 scripts/check.py [--root DIR]

Prints one `path:line: message` line per problem to stderr. Exits 1 when any
problem is found and 0 otherwise.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from standards_lib import (
    Markdown,
    extract_terms,
    parse_markdown,
    release_versions,
    standard_versions,
    title_of,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
REQUIRED_FILES = ("AGENTS.md", "CHANGELOG.md", "README.md")
REQUIRED_SECTIONS = ("Applicability", "Terms", "Acceptance checks")
HANDBOOK_URL = re.compile(
    r"""(?:https?://|ssh://)?(?:git@)?(?:www\.)?github\.com[/:]hypertrial/handbook"""
    r"""(?:\.git)?(?![\w-]|\.\w)(/[^\s<>"'()\[\]]*)?""",
    re.IGNORECASE,
)
SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")


@dataclass(frozen=True, order=True)
class Problem:
    path: str
    line: int
    message: str

    def render(self) -> str:
        return f"{self.path}:{self.line}: {self.message}"


class _Checker:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.problems: list[Problem] = []
        self._docs: dict[str, Markdown | None] = {}

    def add(self, path: str, line: int, message: str) -> None:
        self.problems.append(Problem(path, line, message))

    def doc(self, rel: str) -> Markdown | None:
        if rel not in self._docs:
            path = self.root / rel
            text = path.read_text(encoding="utf-8") if path.is_file() else None
            self._docs[rel] = parse_markdown(text) if text is not None else None
        return self._docs[rel]


def check_repo(root: Path) -> list[Problem]:
    root = root.resolve()
    checker = _Checker(root)
    standards = _glob(root, "standards")
    templates = _glob(root, "templates")
    release_notes = _glob(root, "releases")
    if not standards:
        checker.add("standards", 1, "no standards/*.md documents found")
    for rel in REQUIRED_FILES:
        if checker.doc(rel) is None:
            checker.add(rel, 1, "required file is missing")

    changelog_version = _newest_release(checker)
    for rel in standards:
        _check_standard(checker, rel, changelog_version)
    _check_terms(checker, standards)

    checked = sorted({*standards, *templates, *release_notes, *REQUIRED_FILES})
    for rel in checked:
        if checker.doc(rel) is not None:
            _check_links(checker, rel)
    _check_handbook_links(checker, [rel for rel in checked if checker.doc(rel) is not None])
    _check_readme(checker, standards)
    return sorted(set(checker.problems))


def _glob(root: Path, folder: str) -> list[str]:
    directory = root / folder
    if not directory.is_dir():
        return []
    return sorted(path.relative_to(root).as_posix() for path in directory.glob("*.md"))


def _newest_release(checker: _Checker) -> str | None:
    changelog = checker.doc("CHANGELOG.md")
    if changelog is None:
        return None
    releases = release_versions(changelog)
    if not releases:
        checker.add("CHANGELOG.md", 1, "no '## vX.Y.Z' release heading")
        return None
    return releases[0][1]


def _check_standard(checker: _Checker, rel: str, changelog_version: str | None) -> None:
    md = checker.doc(rel)
    if md is None:
        return
    if title_of(md) is None:
        checker.add(rel, 1, "line 1 must be '# <Title> standard'")

    versions = standard_versions(md)
    if not versions:
        checker.add(rel, 1, "missing version line '**Hypertrial Standards · v<semver>**'")
    elif changelog_version is not None:
        for line, version in versions:
            if version != changelog_version:
                checker.add(
                    rel,
                    line,
                    f"version v{version} does not match newest CHANGELOG.md release "
                    f"v{changelog_version}",
                )

    h2_headings = [heading for heading in md.headings if heading.level == 2]
    h2_names = [heading.text for heading in h2_headings]
    for name in REQUIRED_SECTIONS:
        if name not in h2_names:
            checker.add(rel, 1, f"missing required section '## {name}'")
    if h2_headings and "Applicability" in h2_names and h2_names[0] != "Applicability":
        checker.add(rel, h2_headings[0].line, "'## Applicability' must be the first H2 section")
    if h2_headings and "Acceptance checks" in h2_names and h2_names[-1] != "Acceptance checks":
        checker.add(rel, h2_headings[-1].line, "'## Acceptance checks' must be the last H2 section")


def _check_terms(checker: _Checker, standards: list[str]) -> None:
    first_seen: dict[str, tuple[str, int]] = {}
    for rel in standards:
        md = checker.doc(rel)
        if md is None:
            continue
        terms = extract_terms(md)
        terms_heading = next(
            (h for h in md.headings if h.level == 2 and h.text == "Terms"),
            None,
        )
        if terms_heading is not None and not terms:
            checker.add(rel, terms_heading.line, "Terms section has no '**term**' table rows")
        for term in terms:
            if not term.definition:
                checker.add(rel, term.line, f"term '{term.name}' has no definition")
            key = term.name.casefold()
            if key in first_seen:
                other_rel, other_line = first_seen[key]
                checker.add(
                    rel,
                    term.line,
                    f"term '{term.name}' is already defined at {other_rel}:{other_line}",
                )
            else:
                first_seen[key] = (rel, term.line)


def _resolve(root: Path, source: str, raw: str) -> tuple[str | None, str]:
    """Return the repo-relative target (None if it leaves the repo) and the fragment."""
    path_part, _, fragment = raw.partition("#")
    path_part = path_part.partition("?")[0]
    if not path_part:
        return source, fragment
    base = root if path_part.startswith("/") else (root / source).parent
    candidate = (base / path_part.lstrip("/")).resolve()
    try:
        return candidate.relative_to(root).as_posix(), fragment
    except ValueError:
        return None, fragment


def _is_external(raw: str) -> bool:
    return raw.startswith("//") or SCHEME.match(raw) is not None


def _check_links(checker: _Checker, rel: str) -> None:
    md = checker.doc(rel)
    if md is None:
        return
    for line, raw in md.links:
        if _is_external(raw):
            continue
        target, fragment = _resolve(checker.root, rel, raw)
        if target is None:
            checker.add(rel, line, f"link '{raw}' leaves the repository")
            continue
        if not (checker.root / target).is_file():
            checker.add(rel, line, f"broken link '{raw}': {target} does not exist")
            continue
        if fragment and target.endswith(".md"):
            target_md = checker.doc(target)
            if target_md is not None and fragment not in target_md.anchor_slugs():
                checker.add(rel, line, f"broken anchor '#{fragment}' in {target}")


def _check_handbook_links(checker: _Checker, rels: list[str]) -> None:
    for rel in rels:
        md = checker.doc(rel)
        if md is None:
            continue
        for number, text in enumerate(md.prose, start=1):
            for match in HANDBOOK_URL.finditer(text):
                rest = match.group(1) or ""
                if rel.startswith("standards/"):
                    if re.match(r"/(?:blob|tree)/", rest, re.IGNORECASE):
                        message = (
                            "must not link to handbook blob or tree pages; "
                            "handbook is downstream of standards"
                        )
                    else:
                        message = (
                            "must not link to the handbook; only README.md links "
                            "the handbook repo root"
                        )
                    checker.add(rel, number, message)
                elif rel == "README.md" and rest in ("", "/"):
                    continue
                else:
                    checker.add(
                        rel,
                        number,
                        "handbook may be linked only as the repo root in README.md",
                    )


def _check_readme(checker: _Checker, standards: list[str]) -> None:
    md = checker.doc("README.md")
    if md is None:
        return
    linked: set[str] = set()
    for _, raw in md.links:
        if _is_external(raw):
            continue
        target, _ = _resolve(checker.root, "README.md", raw)
        if target is not None:
            linked.add(target)
    for rel in standards:
        if rel not in linked:
            checker.add("README.md", 1, f"does not link to {rel}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the standards documents.")
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="repository root to check (default: this repository)",
    )
    args = parser.parse_args(argv)
    problems = check_repo(args.root)
    for problem in problems:
        print(problem.render(), file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
