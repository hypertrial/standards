"""Verify the released documents and generated website independently of the live site."""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

import build
from shared.heading_names import STANDARD_NAMES, display_name
from shared.layout import page_outline, reference_grid, related_resources


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"] or "")
        if tag in ("a", "link", "script"):
            target = attributes.get("href") or attributes.get("src")
            if target:
                self.links.append(target)


class StandardsWebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.site = Path(cls.tmp.name) / "site"
        build.build(cls.site)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def test_shared_display_names(self) -> None:
        self.assertEqual(display_name("Acceptance test"), "Acceptance Test")
        self.assertEqual(display_name("API v2"), "API v2")
        for slug, title in STANDARD_NAMES.items():
            article = (self.site / slug / "index.html").read_text(encoding="utf-8")
            self.assertIn(f">{title} Standard</h1>", article)

    def test_shared_link_grids(self) -> None:
        self.assertEqual(related_resources([]), "")
        links = related_resources([("A & B", "/?a=1&b=2")], anchor="handbook")
        self.assertIn('<section id="handbook"><h2 id="related-resources">', links)
        self.assertIn('<a href="/?a=1&amp;b=2">A &amp; B</a>', links)
        grid = reference_grid("A < B", [("File", "/data", ""), ("Example", "/code", 'A"B')])
        self.assertIn("<p>A &lt; B</p>", grid)
        self.assertIn('<a href="/data" download>', grid)
        self.assertIn('<a href="/code" download="A&quot;B">', grid)
        for prefix in ("", "v1.0.0"):
            home = (self.site / prefix / "index.html").read_text(encoding="utf-8")
            reference = home.split('<section id="reference">')[1].split("</section>")[0]
            entries = reference.split('<ul class="index-list overview-list">')[1].split("</ul>")[0]
            self.assertIn('href="/v1.0.0/examples/Makefile.txt" download="Makefile"', entries)
            self.assertIn('href="/v1.0.0/standards.json">Machine-readable index</a>', entries)

    def test_header_resource_menu(self) -> None:
        for path in ("index.html", "v1.0.0/index.html"):
            document = (self.site / path).read_text(encoding="utf-8")
            header = document.split('</header>', 1)[0]
            self.assertLess(header.index('<summary>Research Labs</summary>'), header.index('<summary>Resources</summary>'))
            resources = header.split('<summary>Resources</summary>', 1)[1].split('</details>', 1)[0]
            self.assertEqual(resources.count('<a '), 3)
            self.assertLess(resources.index('>Standards</a>'), resources.index('>Handbook</a>'))
            self.assertLess(resources.index('>Handbook</a>'), resources.index('>Anki</a>'))
            for site in ('standards', 'handbook', 'anki'):
                self.assertIn(f'href="https://{site}.hypertrial.ai/"', resources)
            self.assertNotIn('target=', resources)

    def test_release_snapshot_is_rejected_if_a_file_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            altered = Path(temp) / "release"
            shutil.copytree(build.RELEASE, altered)
            with (altered / "standards" / "make.md").open("a", encoding="utf-8") as file:
                file.write("\nChanged\n")
            with patch.object(build, "RELEASE", altered):
                with self.assertRaisesRegex(ValueError, "checksum"):
                    build.checked_release()

    def test_index_matches_the_approved_release(self) -> None:
        index = (self.site / "v1.0.0" / "standards.json").read_bytes()
        self.assertEqual(
            hashlib.sha256(index).hexdigest(),
            "c407cab1ad661d43645e5b5980584fe093a08d93e9cc1ba61a0eac268b58fd52",
        )
        self.assertEqual((self.site / "standards.json").read_bytes(), index)
        entries = json.loads(index)["standards"]
        self.assertEqual(len(entries), 12)
        self.assertEqual(len(list((self.site / "v1.0.0" / "templates").glob("*.md"))), 4)
        for entry in entries:
            for prefix in ("", "v1.0.0"):
                document = self.site / prefix / entry["id"] / "index.html"
                self.assertTrue(document.is_file(), document)
                parsed = Links()
                parsed.feed(document.read_text(encoding="utf-8"))
                self.assertEqual(len(parsed.ids), len(set(parsed.ids)), document)
                self.assertTrue(set(entry["anchors"]).issubset(parsed.ids), document)
        for prefix in ("", "v1.0.0"):
            root = self.site / prefix
            for source, target in (
                ("examples/Makefile", "examples/Makefile.txt"),
                ("LICENSE", "LICENSE.txt"),
            ):
                published = root / target
                expected = (build.RELEASE / source).read_bytes()
                self.assertEqual(
                    hashlib.sha256(published.read_bytes()).digest(),
                    hashlib.sha256(expected).digest(),
                )
                self.assertFalse((root / source).exists(), source)
        homepage = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/v1.0.0/examples/Makefile.txt" download="Makefile"', homepage)
        self.assertIn('href="/v1.0.0/LICENSE.txt"', homepage)

    def test_every_local_document_link_and_fragment_exists(self) -> None:
        for source in self.site.rglob("*.html"):
            parsed = Links()
            parsed.feed(source.read_text(encoding="utf-8"))
            for href in parsed.links:
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                if url.path.startswith("/"):
                    target = self.site / url.path.lstrip("/")
                else:
                    target = source.parent / url.path
                if target.is_dir():
                    target /= "index.html"
                self.assertTrue(target.is_file(), f"{source}: {href}")
                if url.fragment:
                    destination = Links()
                    destination.feed(target.read_text(encoding="utf-8"))
                    self.assertIn(unquote(url.fragment), destination.ids, f"{source}: {href}")

    def test_rejects_mislabelled_release(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            publication = Path(temp)
            (publication / "releases").mkdir()
            shutil.copytree(build.RELEASE, publication / "releases" / "v1.1.0")
            manifest = json.loads(build.MANIFEST.read_text())
            manifest["tag"] = "v1.1.0"
            (publication / "releases" / "v1.1.0.json").write_text(json.dumps(manifest))
            with patch.object(build, "HERE", publication):
                with self.assertRaisesRegex(ValueError, "index version"):
                    build.checked_release("v1.1.0")

    def test_rejects_mislabelled_standard(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            release = Path(temp) / "release"
            shutil.copytree(build.RELEASE, release)
            standard = release / "standards" / "make.md"
            standard.write_text(standard.read_text().replace("v1.0.0", "v1.1.0"))
            manifest = json.loads(build.MANIFEST.read_text())
            manifest["files"]["standards/make.md"] = build.digest(standard.read_bytes())
            candidate = Path(temp) / "manifest.json"
            candidate.write_text(json.dumps(manifest))
            with (
                patch.object(build, "RELEASE", release),
                patch.object(build, "MANIFEST", candidate),
            ):
                with self.assertRaisesRegex(ValueError, "visible version"):
                    build.checked_release()

    def test_display_labels_preserve_release_headings_and_anchors(self) -> None:
        source = (build.RELEASE / "standards" / "make.md").read_text(encoding="utf-8")
        rendered = build.render_document(source)
        self.assertIn('<h1 id="make-command-standard">Make Command Standard</h1>', rendered)
        self.assertIn('<h2 id="acceptance-checks">Acceptance Checks</h2>', rendered)
        self.assertIn('<a href="#acceptance-checks">Acceptance Checks</a>', page_outline(rendered))
        self.assertIn("## Acceptance checks", source)
        homepage = (self.site / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="standards"', homepage)
        self.assertIn('id="standard-search"', homepage)
        self.assertIn('id="search-panel"', homepage)
        self.assertIn('id="reference"', homepage)
        self.assertIn('id="versions"', homepage)
        self.assertIn('>Claims and Evidence</a>', homepage)
        detail = (self.site / "claims-and-evidence" / "index.html").read_text(encoding="utf-8")
        self.assertIn('>Claims and Evidence Standard</h1>', detail)
        self.assertIn('href="#verification-claims"', detail)

    def test_outline_uses_visible_heading_text_and_existing_ids(self) -> None:
        body = (
            '<h1>Title</h1><section id="first">\n<h2>Code &amp; <em>data</em></h2>'
            '<h3 id="sub">Details</h3></section>'
            '<div id="answer"><h2>Answer</h2><h2 id="example">Example</h2></div>'
        )
        self.assertEqual(
            page_outline(body),
            '<a href="#first">Code &amp; data</a><a href="#answer">Answer</a>'
            '<a href="#example">Example</a>',
        )
        for invalid in (
            '<h2>Missing anchor</h2>',
            '<h2 id="x">First</h2><h2 id="x">Second</h2>',
            '<h2 id="x"> </h2>',
            '<section id="x"><p>Intro</p><h2>Missing anchor</h2></section>',
        ):
            with self.subTest(body=invalid), self.assertRaises(ValueError):
                page_outline(invalid)

    def test_wide_tables_and_code_are_keyboard_scrollable(self) -> None:
        text = "# Test standard\n\n| Header | Header |\n| --- | --- |\n| One | Two |\n\n```\ncode\n```\n"
        rendered = build.render_document(text)
        self.assertIn('role="region" tabindex="0" aria-label="Scrollable Table"', rendered)
        self.assertIn('<pre tabindex="0" aria-label="Code Example">', rendered)

    def test_index_links_use_the_edition_being_viewed(self) -> None:
        current = (self.site / "index.html").read_text(encoding="utf-8")
        previous = (self.site / "v1.0.0" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="/make/"', current)
        self.assertIn('href="/v1.0.0/make/"', previous)
        self.assertIn("https://github.com/hypertrial/standards/tree/v0.1.0", current)
        self.assertEqual(previous.count('name="robots"'), 1)

    def test_details_follow_sidebar_order_in_both_editions(self) -> None:
        order = [slug for _, slugs in build.NAV_GROUPS for slug in slugs]
        for prefix in ("", "/v1.0.0"):
            for i, slug in enumerate(order):
                with self.subTest(prefix=prefix, slug=slug):
                    page = (self.site / prefix.lstrip("/") / slug / "index.html").read_text()
                    article = page.split('<article class="doc-content">')[1].split('</article>')[0]
                    self.assertIn('</h1><p class="doc-meta">', article)
                    self.assertIn(f'<a href="{prefix}/#browse">All standards</a>', article)
                    self.assertIn('>v1.0.0</a></p><p class="lede">', article)
                    pager = Links()
                    pager.feed(article.split('<nav class="pager"')[1])
                    expected = [f"{prefix}/{order[j]}/" for j in (i - 1, i + 1) if 0 <= j < len(order)]
                    self.assertEqual(pager.links, expected)

    def test_detail_keeps_inline_markup_and_rejects_an_unexpected_byline(self) -> None:
        source = "# Title\n\n**Hypertrial Standards · v1.0.0**\n\nRead `make` and *verify*.\n\n## Terms\n"
        detail = build.render_document(source, metadata="Edition")
        self.assertIn('<p class="lede">Read <code>make</code> and <em>verify</em>.</p>', detail)
        self.assertIn('<h2 id="terms">Terms</h2>', detail)
        with self.assertRaises(ValueError):
            build.render_document(source.replace("v1.0.0", "v0.9.0"), metadata="Edition")

    def test_an_older_release_remains_available(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            publication = root / "publication"
            publication.mkdir()
            shutil.copyfile(build.HERE / "site.css", publication / "site.css")
            shutil.copyfile(build.HERE / "search.js", publication / "search.js")
            snapshots = publication / "releases"
            snapshots.mkdir()
            shutil.copyfile(build.MANIFEST, snapshots / "v1.0.0.json")
            older = snapshots / "v0.9.0"
            shutil.copytree(build.RELEASE, older)
            for standard in (older / "standards").glob("*.md"):
                standard.write_text(
                    standard.read_text().replace("v1.0.0", "v0.9.0"), encoding="utf-8"
                )
            renamed = older / "standards" / "make.md"
            renamed.write_text(
                renamed.read_text().replace("# Make command standard", "# Build command standard", 1),
                encoding="utf-8",
            )
            change = older / "CHANGELOG.md"
            change.write_text(change.read_text().replace("v1.0.0", "v0.9.0"), encoding="utf-8")
            files = {
                p.relative_to(older).as_posix(): build.digest(p.read_bytes())
                for p in older.rglob("*")
                if p.is_file()
            }
            manifest = {
                "tag": "v0.9.0",
                "commit": "test",
                "files": files,
                "index_sha256": build.digest(build.render_index(older).encode()),
            }
            (snapshots / "v0.9.0.json").write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(build, "HERE", publication):
                output = root / "site"
                build.build(output)
            self.assertTrue((output / "v0.9.0" / "make" / "index.html").is_file())
            self.assertIn('href="/v0.9.0/"', (output / "index.html").read_text())
            self.assertIn('href="/v0.9.0/make/"', (output / "v0.9.0" / "index.html").read_text())
            self.assertIn('href="/make/"', (output / "index.html").read_text())
            older_home = (output / "v0.9.0" / "index.html").read_text()
            self.assertIn('href="/v0.9.0/', older_home)
            self.assertIn('>Build command standard</a>', older_home)
            self.assertTrue((output / "v0.9.0" / "search-index.json").exists())
            older_page = (output / "v0.9.0" / "make" / "index.html").read_text()
            self.assertIn('href="/v0.9.0/make/', older_page)
            self.assertIn('<title>Build command standard | Hypertrial Labs</title>', older_page)
            older_index = json.loads((output / "v0.9.0" / "search-index.json").read_text())
            make_entry = next(item for item in older_index if item["url"] == "/v0.9.0/make/")
            self.assertEqual(make_entry["title"], "Build command standard")
            self.assertIn("v0.9.0", make_entry["text"])
            self.assertNotIn("v1.0.0", make_entry["text"])

    def test_source_links_stay_on_version_and_unsafe_input_is_rejected(self) -> None:
        content = build.render_document(
            "# Test standard\n\n## Terms\n\n[Make](make.md#terms) <script>alert(1)</script>"
        )
        self.assertIn('href="/v1.0.0/make/#terms"', content)
        self.assertIn('id="terms"', content)
        self.assertNotIn("<script>", content)
        self.assertEqual(page_outline(content), '<a href="#terms">Terms</a>')
        with self.assertRaises(ValueError):
            build.link_to_release("//example.com/file")
        with self.assertRaises(ValueError):
            build.link_to_release("../secrets.txt")

    def test_search_index_and_repeatable_build(self) -> None:
        entries = json.loads((self.site / "search-index.json").read_text(encoding="utf-8"))
        self.assertEqual(len(entries), 12)
        self.assertTrue(any("required check" in item["text"].lower() for item in entries))
        self.assertFalse(
            any("a completely unfindable phrase" in item["text"].lower() for item in entries)
        )
        with tempfile.TemporaryDirectory() as temp:
            second = Path(temp) / "site"
            build.build(second)
            first_files = {
                p.relative_to(self.site): p.read_bytes()
                for p in self.site.rglob("*")
                if p.is_file()
            }
            second_files = {
                p.relative_to(second): p.read_bytes() for p in second.rglob("*") if p.is_file()
            }
            self.assertEqual(first_files, second_files)

    def test_documentation_search_has_edition_scoped_valid_sections(self) -> None:
        for prefix in ("", "v1.0.0"):
            data = json.loads((self.site / prefix / "resources-search/v1.json").read_text())
            self.assertEqual(data["site"], "standards")
            self.assertEqual(data["version"], "v1.0.0")
            self.assertEqual(data["count"], len(data["entries"]))
            self.assertEqual(len({entry["id"] for entry in data["entries"]}), data["count"])
            entry = next(item for item in data["entries"] if item.get("section") == "Verification Claims")
            self.assertEqual(entry["path"], f"/{prefix + '/' if prefix else ''}claims-and-evidence/#verification-claims")
            self.assertIn("property", entry["text"])
            for item in data["entries"]:
                url = urlsplit(item["path"])
                document = self.site / url.path.lstrip("/") / "index.html"
                self.assertTrue(document.is_file(), item["path"])
                if url.fragment:
                    parsed = Links()
                    parsed.feed(document.read_text(encoding="utf-8"))
                    self.assertIn(url.fragment, parsed.ids, item["path"])

    def test_navigation_includes_unknown_future_standards(self) -> None:
        documents = [
            {"id": "review", "title": "Review standard"},
            {"id": "new-standard", "title": "A new standard"},
        ]
        nav = build.navigation(documents, "/v2.0.0", "new-standard")
        self.assertIn('<summary>Other standards</summary>', nav)
        self.assertIn('href="/v2.0.0/new-standard/" aria-current="page"', nav)
        self.assertEqual(nav.count('href="/v2.0.0/review/"'), 1)


if __name__ == "__main__":
    unittest.main()
