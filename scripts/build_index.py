"""Write the machine-readable standards index to dist/standards.json.

Usage: python3 scripts/build_index.py [--root DIR] [--output FILE]

The output is deterministic: sorted keys, standards sorted by id, a trailing
newline, UTF-8 and no timestamps.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from standards_lib import (
    extract_terms,
    parse_markdown,
    release_versions,
    slugify,
    title_of,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA = 1


class BuildError(Exception):
    """Raised when the documents lack data the index needs."""


@dataclass(frozen=True)
class TermEntry:
    term: str
    id: str
    anchor: str
    definition: str


@dataclass(frozen=True)
class StandardEntry:
    id: str
    title: str
    path: str
    anchors: list[str]
    terms: list[TermEntry]


def build_index(root: Path) -> dict[str, object]:
    root = root.resolve()
    changelog_path = root / "CHANGELOG.md"
    if not changelog_path.is_file():
        raise BuildError("CHANGELOG.md:1: required file is missing")
    releases = release_versions(parse_markdown(changelog_path.read_text(encoding="utf-8")))
    if not releases:
        raise BuildError("CHANGELOG.md:1: no '## vX.Y.Z' release heading")

    entries: list[StandardEntry] = []
    for path in sorted((root / "standards").glob("*.md")):
        rel = path.relative_to(root).as_posix()
        md = parse_markdown(path.read_text(encoding="utf-8"))
        title = title_of(md)
        if title is None:
            raise BuildError(f"{rel}:1: line 1 must be '# <Title> standard'")
        terms = [
            TermEntry(term.name, slugify(term.name), term.anchor, term.definition)
            for term in extract_terms(md)
        ]
        entries.append(
            StandardEntry(
                id=path.stem,
                title=title,
                path=rel,
                anchors=[slug for _, slug in md.anchors],
                terms=terms,
            )
        )

    entries.sort(key=lambda entry: entry.id)
    index: dict[str, object] = {
        "schema": SCHEMA,
        "version": releases[0][1],
        "standards": [asdict(entry) for entry in entries],
    }
    return index


def render_index(root: Path) -> str:
    index = build_index(root)
    return json.dumps(index, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build dist/standards.json.")
    parser.add_argument(
        "--root",
        type=Path,
        default=REPO_ROOT,
        help="repository root to read (default: this repository)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="file to write (default: <root>/dist/standards.json)",
    )
    args = parser.parse_args(argv)
    try:
        text = render_index(args.root)
    except BuildError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    output: Path = args.output if args.output is not None else args.root / "dist" / "standards.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
