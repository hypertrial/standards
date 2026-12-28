"""Build the public Standards site from the selected, immutable release snapshot."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
from shared.layout import EXTERNAL, copy_assets, hero, page, version_link  # noqa: E402

from build_index import render_index  # noqa: E402
from standards_lib import parse_markdown, standard_versions  # noqa: E402

TAG = "v1.0.0"
RELEASE = HERE / "releases" / TAG
MANIFEST = HERE / "releases" / f"{TAG}.json"
OUTPUT = ROOT / "dist" / "site"
BASE_URL = "https://standards.hypertrial.ai"

# Display copy is independent of the immutable release text and its GitHub anchors.
HEADING_LABELS = {
    "Make command standard": "Make Command Standard",
    "Evidence records standard": "Evidence Records Standard",
    "Reporting standard": "Reporting Standard",
    "Environments standard": "Environments Standard",
    "Terminology standard": "Terminology Standard",
    "Repository layout standard": "Repository Layout Standard",
    "Claims and evidence standard": "Claims and Evidence Standard",
    "Review standard": "Review Standard",
    "Version control standard": "Version Control Standard",
    "Continuous integration standard": "Continuous Integration Standard",
    "Documentation standard": "Documentation Standard",
    "Release standard": "Release Standard",
    "Execution and results": "Execution and Results",
    "Acceptance checks": "Acceptance Checks",
    "What a record binds to": "What a Record Binds To",
    "Reporting rules": "Reporting Rules",
    "Distinctions commonly confused": "Distinctions Commonly Confused",
    "Defaults when the request is vague": "Defaults When the Request Is Vague",
    "Declared platforms, shell and tool versions": "Declared Platforms, Shell and Tool Versions",
    "Dependency pinning": "Dependency Pinning",
    "Secrets and generated files": "Secrets and Generated Files",
    "Services and credentials": "Services and Credentials",
    "Setting up": "Setting Up",
    "What is claimed": "What Is Claimed",
    "What it is claimed about": "What It Is Claimed About",
    "What comes out": "What Comes Out",
    "Words that change meaning": "Words That Change Meaning",
    "Describing the method and results": "Describing the Method and Results",
    "Required root files": "Required Root Files",
    "Stable paths for published material": "Stable Paths for Published Material",
    "Verification claims": "Verification Claims",
    "Evidence kinds": "Evidence Kinds",
    "Check results": "Check Results",
    "Solver outcomes": "Solver Outcomes",
    "Verification plan": "Verification Plan",
    "Review record": "Review Record",
    "Material fixes": "Material Fixes",
    "Material claims": "Material Claims",
    "Unresolved disagreement": "Unresolved Disagreement",
    "Default branch health": "Default Branch Health",
    "Commit content and messages": "Commit Content and Messages",
    "Identifying the revision under review": "Identifying the Revision Under Review",
    "Tags are immutable": "Tags Are Immutable",
    "Changes that invalidate evidence": "Changes That Invalidate Evidence",
    "Gates run on the candidate revision": "Gates Run on the Candidate Revision",
    "Local and hosted parity": "Local and Hosted Parity",
    "Missing or inconclusive required checks fail": "Missing or Inconclusive Required Checks Fail",
    "Hosted-only prerequisites": "Hosted-Only Prerequisites",
    "Conservative selection of affected checks": "Conservative Selection of Affected Checks",
    "README contents": "README Contents",
    "Agent instructions contents": "Agent Instructions Contents",
    "One canonical page per topic": "One Canonical Page per Topic",
    "Owners and reopening": "Owners and Reopening",
    "Semantic versioning": "Semantic Versioning",
    "Release decision record": "Release Decision Record",
    "Deployment scope and health criteria": "Deployment Scope and Health Criteria",
}

STANDARD_LABELS = {
    "Claims and evidence standard": "Claims and Evidence",
    "Continuous integration standard": "Continuous Integration",
    "Documentation standard": "Documentation",
    "Environments standard": "Environments",
    "Evidence records standard": "Evidence Records",
    "Make command standard": "Make Command",
    "Release standard": "Release",
    "Reporting standard": "Reporting",
    "Repository layout standard": "Repository Layout",
    "Review standard": "Review",
    "Terminology standard": "Terminology",
    "Version control standard": "Version Control",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def release_path(tag: str) -> Path:
    return RELEASE if tag == TAG else HERE / "releases" / tag


def checked_release(tag: str = TAG) -> dict:
    release = release_path(tag)
    manifest_path = MANIFEST if tag == TAG else HERE / "releases" / f"{tag}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["tag"] != tag:
        raise ValueError("Release tag does not match the selected edition")
    expected = manifest["files"]
    actual = {
        path.relative_to(release).as_posix(): digest(path.read_bytes())
        for path in release.rglob("*")
        if path.is_file()
    }
    if actual != expected:
        raise ValueError(
            "Release snapshot does not match the approved file inventory and checksums"
        )
    index_text = render_index(release)
    if digest(index_text.encode("utf-8")) != manifest["index_sha256"]:
        raise ValueError("Generated release index does not match the published release")
    version = tag.removeprefix("v")
    if json.loads(index_text)["version"] != version:
        raise ValueError("Release tag does not match the generated index version")
    for path in (release / "standards").glob("*.md"):
        versions = standard_versions(parse_markdown(path.read_text(encoding="utf-8")))
        if [item[1] for item in versions] != [version]:
            raise ValueError(f"Release tag does not match the visible version in {path.name}")
    return manifest


def link_to_release(href: str, tag: str = TAG) -> str:
    """Keep document links on the release being viewed and reject unexpected links."""
    parsed = urlsplit(href)
    if parsed.scheme:
        if parsed.scheme not in {"http", "https", "mailto"}:
            raise ValueError(f"Unsupported URL in release: {href}")
        return href
    if parsed.netloc:
        raise ValueError(f"Protocol-relative URL in release: {href}")
    if not parsed.path:
        return href
    if parsed.path.startswith("../templates/") and parsed.path.endswith(".md"):
        name = Path(parsed.path).name
        if not (release_path(tag) / "templates" / name).is_file():
            raise ValueError(f"Missing template: {href}")
        target = f"/{tag}/templates/{name}"
    elif parsed.path.endswith(".md") and "/" not in parsed.path:
        name = Path(parsed.path).stem
        if not (release_path(tag) / "standards" / f"{name}.md").is_file():
            raise ValueError(f"Missing standard: {href}")
        target = f"/{tag}/{name}/"
    else:
        raise ValueError(f"Unexpected relative URL in release: {href}")
    return (
        target
        + (f"?{parsed.query}" if parsed.query else "")
        + (f"#{parsed.fragment}" if parsed.fragment else "")
    )


def render_document(text: str, tag: str = TAG) -> tuple[str, list[tuple[str, str, int]]]:
    """Use the index builder's GitHub heading IDs on the rendered Markdown."""
    markdown = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = markdown.parse(text)
    headings = parse_markdown(text).headings
    rendered_headings = [t for t in tokens if t.type == "heading_open"]
    if len(rendered_headings) != len(headings):
        raise ValueError("Markdown headings disagree with the release index")
    for token, heading in zip(rendered_headings, headings, strict=True):
        token.attrSet("id", heading.slug)
        label = HEADING_LABELS.get(heading.text)
        if label:
            inline = tokens[tokens.index(token) + 1]
            if inline.children and len(inline.children) == 1 and inline.children[0].type == "text":
                inline.children[0].content = label
    for token in tokens:
        if token.children:
            for child in token.children:
                if child.type == "link_open":
                    child.attrSet("href", link_to_release(child.attrGet("href") or "", tag))
    rendered = markdown.renderer.render(tokens, markdown.options, {})
    rendered = rendered.replace(
        "<table>",
        '<p class="std-scroll-hint">Scroll horizontally to read the full table</p>'
        '<div class="std-table-scroll" role="region" tabindex="0" '
        'aria-label="Scrollable Table"><table>',
    ).replace("</table>", "</table></div>")
    rendered = rendered.replace("<pre><code", '<pre tabindex="0" aria-label="Code Example"><code')
    return rendered, [(HEADING_LABELS.get(h.text, h.text), h.slug, h.level) for h in headings if h.level in (2, 3)]


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build(out: Path = OUTPUT) -> None:
    selected = out.resolve()
    allowed = ((ROOT / "dist").resolve(), Path(tempfile.gettempdir()).resolve())
    if not any(selected != parent and selected.is_relative_to(parent) for parent in allowed):
        raise ValueError("Site output must be inside dist or a temporary directory")
    releases = []
    for path in sorted((HERE / "releases").glob("v*.json")):
        tag = path.stem
        if not re.fullmatch(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", tag):
            raise ValueError(f"Invalid release tag: {tag}")
        checked_release(tag)
        releases.append(tag)
    if TAG not in releases:
        raise ValueError("The selected release has no approved manifest")
    releases.sort(
        key=lambda version: tuple(int(part) for part in version[1:].split(".")), reverse=True
    )
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    copy_assets(out, "standards", TAG)
    shutil.copyfile(HERE / "site.css", out / "standards.css")
    shutil.copyfile(HERE / "search.js", out / "search.js")
    for tag in releases:
        build_release(out, tag, releases)


def build_release(out: Path, tag: str, releases: list[str]) -> None:
    release = release_path(tag)
    index_text = render_index(release)
    index = json.loads(index_text)
    documents = index["standards"]
    if not documents:
        raise ValueError(f"No standards found in {tag}")
    assets = '<link rel="stylesheet" href="/standards.css">'

    def search(prefix: str) -> str:
        return (
            '<section class="std-search" id="search-panel" hidden aria-labelledby="search-heading">'
            '<h2 id="search-heading">Search the Standards</h2>'
            '<label for="standard-search">Search Headings and Text</label>'
            f'<input id="standard-search" type="search" placeholder="Search the Standards" autocomplete="off" data-search-index="{prefix}/search-index.json">'
            '<p id="search-status" role="status" aria-live="polite">Enter a word or phrase to search</p>'
            '<ul id="search-results" class="std-results"></ul>'
            '<button type="button" id="retry-search" hidden>Try Again</button>'
            "</section>"
        )

    variants = (False, True) if tag == TAG else (True,)
    for versioned in variants:
        prefix = f"/{tag}" if versioned else ""
        home_path = f"{prefix}/"
        search_entries = []
        site_links = "".join(
            f'<li><a href="{prefix}/{html.escape(item["id"])}/">{html.escape(STANDARD_LABELS.get(item["title"], item["title"]))}</a></li>'
            for item in documents
        )
        templates = "".join(
            f'<li><a href="/{tag}/templates/{html.escape(p.name)}" download>{html.escape(p.stem.replace("-", " ").title())}</a></li>'
            for p in sorted((release / "templates").glob("*.md"))
        )
        version_links = " · ".join(f'<a href="/{version}/">{version}</a>' for version in releases)
        version_links += ' · <a href="https://github.com/hypertrial/standards/tree/v0.1.0">v0.1.0 (Make Standard Archive)</a>'
        version_description = "Current Release" if tag == TAG else "Archived Release"
        home = (
            f'<p class="std-release">{version_description} · {version_link("standards", tag)} · <a href="https://github.com/hypertrial/standards/releases/tag/{tag}">View Release on GitHub</a> · <a href="/{tag}/standards.json">Machine-Readable Index</a></p>'
            + search(prefix)
            + '<section class="lab-section" id="standards"><h2>Standards</h2><p class="lede">Each standard sets out its requirements, terms and acceptance checks.</p>'
            f'<div class="lab-card std-catalog"><ul class="std-list">{site_links}</ul></div></section>'
            '<section class="lab-section"><h2>Templates and Examples</h2><p class="lede">Use these files to apply the standards in your own work.</p>'
            f'<div class="lab-card std-resources"><ul class="std-list">{templates}<li><a href="/{tag}/examples/Makefile.txt" download="Makefile">Annotated Makefile</a></li></ul></div></section>'
            f'<section class="lab-section"><h2>Versions</h2><p>{version_links}</p>'
            f'<p>Released under the <a href="/{tag}/LICENSE.txt">MIT license</a>.</p></section>'
        )
        extra = assets + '<script src="/search.js" defer></script>'
        write(
            out / prefix.lstrip("/") / "index.html",
            page(
                "standards",
                "Engineering Standards",
                "Engineering standards for people and AI agents.",
                home_path,
                home,
                version=tag,
                extra_head=extra,
                hero=hero("Engineering Standards", "Clear engineering standards for people and AI agents building reliable software.", "Browse Standards", "#standards", "View on GitHub", "https://github.com/hypertrial/standards"),
            ),
        )
        for item in documents:
            slug = item["id"]
            text = (release / item["path"]).read_text(encoding="utf-8")
            document, headings = render_document(text, tag)
            toc = "".join(
                f'<li class="std-toc-level-{level}"><a href="#{html.escape(anchor)}">{html.escape(title)}</a></li>'
                for title, anchor, level in headings
            )
            sidebar = (
                f'<details class="std-mobile-nav"><summary>Browse Standards</summary><nav aria-label="Standards"><ul>{site_links}</ul></nav></details>'
            )
            contents = f'<details class="std-toc"><summary>On This Page</summary><nav aria-label="On This Page"><ul>{toc}</ul></nav></details>'
            document = document.replace("</h1>", "</h1>" + contents, 1)
            content = (
                f'<div class="std-detail"><p class="std-back"><a href="{home_path}">← All Standards</a> · {version_link("standards", tag)} · <a href="https://github.com/hypertrial/standards" {EXTERNAL}>View on GitHub</a></p>'
                f'<div class="std-layout">{sidebar}<article class="std-article">'
                f"{document}</article></div></div>"
            )
            write(
                out / prefix.lstrip("/") / slug / "index.html",
                page(
                    "standards",
                    STANDARD_LABELS.get(item["title"], item["title"]),
                    f"{item['title']} for Hypertrial projects.",
                    f"{prefix}/{slug}/",
                    content,
                    version=tag,
                    extra_head=assets,
                ),
            )
            search_entries.append({"title": STANDARD_LABELS.get(item["title"], item["title"]), "url": f"{prefix}/{slug}/", "text": text})
        write(out / prefix.lstrip("/") / "search-index.json", json.dumps(search_entries, ensure_ascii=False))
    for prefix in ["", tag] if tag == TAG else [tag]:
        root = out / prefix
        for file in sorted((release / "templates").glob("*.md")):
            (root / "templates").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(file, root / "templates" / file.name)
        (root / "examples").mkdir(parents=True, exist_ok=True)
        shutil.copyfile(release / "examples" / "Makefile", root / "examples" / "Makefile.txt")
        shutil.copyfile(release / "LICENSE", root / "LICENSE.txt")
        write(root / "standards.json", index_text)


if __name__ == "__main__":
    build()
