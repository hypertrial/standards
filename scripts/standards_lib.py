"""Markdown parsing shared by scripts/check.py and scripts/build_index.py.

Stdlib only. The parser covers the Markdown the standards use: ATX headings,
fenced code, inline code, inline and reference links, HTML href/src/id
attributes and GitHub-flavoured pipe tables.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass

SEMVER = (
    r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?"
)
VERSION_LINE = re.compile(rf"\*\*Hypertrial Standards · v({SEMVER})\*\*")
RELEASE_HEADING = re.compile(rf"v({SEMVER})(?:\s|$)")
TITLE_LINE = re.compile(r"# .+ standard")
TERM_NAME = re.compile(r"\*\*([^*\s](?:[^*]*[^*\s])?)\*\*")
HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*?))?[ \t]*")
FENCE_OPEN = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
FENCE_CLOSE = re.compile(r" {0,3}(`{3,}|~{3,})[ \t]*")
DELIMITER_ROW = re.compile(r"\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?")
CODE_SPAN = re.compile(r"(`+).+?\1")
CODE_SPAN_TEXT = re.compile(r"(`+)(.+?)\1")
LINK_TARGET = re.compile(r"\]\([ \t]*(<[^>]*>|[^\s)]*)")
REFERENCE_DEF = re.compile(r" {0,3}\[[^\]]+\]:[ \t]*(<[^>]*>|\S+)")
HTML_TARGET = re.compile(r"""\b(?:href|src)[ \t]*=[ \t]*["']([^"']*)["']""", re.IGNORECASE)
HTML_ID = re.compile(r"""<a\s[^>]*?\bid[ \t]*=[ \t]*["']([^"']+)["']""", re.IGNORECASE)
MARKUP_LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"<[^>]+>")


@dataclass(frozen=True)
class Heading:
    line: int
    level: int
    text: str
    slug: str


@dataclass(frozen=True)
class TableRow:
    line: int
    cells: list[str]
    h2: str | None
    group: Heading | None


@dataclass(frozen=True)
class Term:
    name: str
    definition: str
    line: int
    anchor: str


@dataclass
class Markdown:
    lines: list[str]
    prose: list[str]
    headings: list[Heading]
    anchors: list[tuple[int, str]]
    links: list[tuple[int, str]]
    rows: list[TableRow]

    def anchor_slugs(self) -> set[str]:
        return {slug for _, slug in self.anchors}


def slugify(text: str) -> str:
    """Return the GitHub heading anchor for plain heading text."""
    chars: list[str] = []
    for char in text.lower():
        if char == " ":
            chars.append("-")
        elif char in "-_" or char.isalnum() or unicodedata.category(char) == "Mn":
            chars.append(char)
    return "".join(chars)


def parse_markdown(text: str) -> Markdown:
    lines = text.replace("\r\n", "\n").split("\n")
    code = _code_mask(lines)
    prose = ["" if code[i] else CODE_SPAN.sub(_blank, lines[i]) for i in range(len(lines))]
    headings = _headings(lines, code)
    anchors = [(h.line, h.slug) for h in headings]
    for number, text_line in enumerate(prose, start=1):
        anchors.extend((number, anchor) for anchor in HTML_ID.findall(text_line))
    anchors.sort(key=lambda item: item[0])

    links: list[tuple[int, str]] = []
    for number, text_line in enumerate(prose, start=1):
        found = [*LINK_TARGET.findall(text_line), *HTML_TARGET.findall(text_line)]
        match = REFERENCE_DEF.match(text_line)
        if match:
            found.append(match.group(1))
        for target in found:
            cleaned = _unwrap(target)
            if cleaned:
                links.append((number, cleaned))

    rows = _table_rows(lines, code, headings)
    return Markdown(lines, prose, headings, anchors, links, rows)


def title_of(md: Markdown) -> str | None:
    """Return the H1 text when line 1 is `# <Title> standard`."""
    if md.lines and TITLE_LINE.fullmatch(md.lines[0]):
        return md.lines[0][2:]
    return None


def standard_versions(md: Markdown) -> list[tuple[int, str]]:
    """Return (line, version) for each `**Hypertrial Standards · vX.Y.Z**` line."""
    found: list[tuple[int, str]] = []
    for number, text_line in enumerate(md.prose, start=1):
        match = VERSION_LINE.fullmatch(text_line.strip())
        if match:
            found.append((number, match.group(1)))
    return found


def release_versions(md: Markdown) -> list[tuple[int, str]]:
    """Return (line, version) for each `## vX.Y.Z` heading, in file order."""
    found: list[tuple[int, str]] = []
    for heading in md.headings:
        if heading.level != 2:
            continue
        match = RELEASE_HEADING.match(heading.text)
        if match:
            found.append((heading.line, match.group(1)))
    return found


def extract_terms(md: Markdown) -> list[Term]:
    """Return rows under `## Terms` whose first cell is exactly `**name**`."""
    terms: list[Term] = []
    for row in md.rows:
        if row.h2 != "Terms" or row.group is None or not row.cells:
            continue
        match = TERM_NAME.fullmatch(row.cells[0])
        if match is None:
            continue
        definition = plain_text(row.cells[1]) if len(row.cells) > 1 else ""
        terms.append(Term(match.group(1), definition, row.line, row.group.slug))
    return terms


def plain_text(cell: str) -> str:
    """Reduce a Markdown table cell to plain text.

    Code spans are protected first, so their content keeps `__init__` and
    `<component>` literally instead of losing them to emphasis or tag rules.
    """
    text, spans = _protect_code(cell.replace("\\|", "|"))
    text = MARKUP_LINK.sub(r"\1", text)
    text = HTML_TAG.sub("", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"__(.+?)__", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"\1", text)
    return " ".join(_restore_code(text, spans).split())


def _protect_code(text: str) -> tuple[str, list[str]]:
    """Swap each code span for a placeholder and return the span contents."""
    spans: list[str] = []

    def keep(match: re.Match[str]) -> str:
        spans.append(match.group(2))
        return f"\x00{len(spans) - 1}\x00"

    return CODE_SPAN_TEXT.sub(keep, text), spans


def _restore_code(text: str, spans: list[str]) -> str:
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def _blank(match: re.Match[str]) -> str:
    return " " * len(match.group(0))


def _unwrap(target: str) -> str:
    cleaned = target.strip()
    if cleaned.startswith("<") and cleaned.endswith(">"):
        cleaned = cleaned[1:-1]
    return cleaned


def _code_mask(lines: list[str]) -> list[bool]:
    """Mark fence lines and the lines inside fenced code blocks."""
    mask = [False] * len(lines)
    fence: str | None = None
    for index, line in enumerate(lines):
        if fence is None:
            opening = FENCE_OPEN.fullmatch(line)
            if opening and not (opening.group(1)[0] == "`" and "`" in opening.group(2)):
                fence = opening.group(1)
                mask[index] = True
            continue
        mask[index] = True
        closing = FENCE_CLOSE.fullmatch(line)
        if closing and closing.group(1)[0] == fence[0] and len(closing.group(1)) >= len(fence):
            fence = None
    return mask


def _heading_text(raw: str) -> str:
    text = re.sub(r"(?:^|[ \t]+)#+$", "", raw.strip()).strip()
    text, spans = _protect_code(text)
    text = MARKUP_LINK.sub(r"\1", text)
    text = HTML_TAG.sub("", text)
    return _restore_code(text.replace("*", ""), spans).strip()


def _unique_slugs(bases: Iterable[str]) -> list[str]:
    """Apply GitHub's duplicate suffixes: `name`, `name-1`, `name-2`, ..."""
    used: set[str] = set()
    counts: dict[str, int] = {}
    result: list[str] = []
    for base in bases:
        slug = base
        if slug in used:
            count = counts.get(base, 0)
            while True:
                count += 1
                slug = f"{base}-{count}"
                if slug not in used:
                    break
            counts[base] = count
        used.add(slug)
        result.append(slug)
    return result


def _headings(lines: list[str], code: list[bool]) -> list[Heading]:
    raw: list[tuple[int, int, str]] = []
    for index, line in enumerate(lines):
        if code[index]:
            continue
        match = HEADING.fullmatch(line)
        if match:
            raw.append((index + 1, len(match.group(1)), _heading_text(match.group(2) or "")))
    slugs = _unique_slugs(slugify(text) for _, _, text in raw)
    return [
        Heading(line, level, text, slug)
        for (line, level, text), slug in zip(raw, slugs, strict=True)
    ]


def _enclosing(headings: list[Heading], line: int) -> tuple[str | None, Heading | None]:
    """Return the nearest H2 text and the nearest H2 or H3 heading before `line`."""
    h2: str | None = None
    group: Heading | None = None
    for heading in headings:
        if heading.line >= line:
            break
        if heading.level == 1:
            h2, group = None, None
        elif heading.level == 2:
            h2, group = heading.text, heading
        elif heading.level == 3:
            group = heading
    return h2, group


def _split_cells(line: str) -> list[str]:
    text = line.strip()
    parts: list[str] = []
    buffer: list[str] = []
    index = 0
    while index < len(text):
        if text.startswith("\\|", index):
            buffer.append("\\|")
            index += 2
            continue
        if text[index] == "|":
            parts.append("".join(buffer).strip())
            buffer = []
        else:
            buffer.append(text[index])
        index += 1
    parts.append("".join(buffer).strip())
    if text.startswith("|"):
        parts = parts[1:]
    if len(parts) > 1 and parts[-1] == "":
        parts.pop()
    return parts


def _table_rows(lines: list[str], code: list[bool], headings: list[Heading]) -> list[TableRow]:
    rows: list[TableRow] = []
    count = len(lines)
    index = 0
    while index + 1 < count:
        is_table = (
            not code[index]
            and not code[index + 1]
            and "|" in lines[index]
            and "|" in lines[index + 1]
            and DELIMITER_ROW.fullmatch(lines[index + 1].strip()) is not None
        )
        if not is_table:
            index += 1
            continue
        row = index + 2
        while row < count and not code[row] and lines[row].strip() and "|" in lines[row]:
            h2, group = _enclosing(headings, row + 1)
            rows.append(TableRow(row + 1, _split_cells(lines[row]), h2, group))
            row += 1
        index = row
    return rows
