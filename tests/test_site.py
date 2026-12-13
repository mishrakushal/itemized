"""Site rules: no third-party requests, relative URLs, the locked palette, self-hosted fonts,
inline diagrams, first load under 300 KB."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PAGES = [SITE / "index.html", SITE / "docs" / "index.html"]
CSS = SITE / "assets" / "site.css"
FONTS = SITE / "assets" / "fonts"
HEX = re.compile(r"#[0-9a-fA-F]{3,8}\b")


class Refs(HTMLParser):
    """Collects resource URLs (fetched by the browser) and anchor URLs (followed by the reader)."""

    def __init__(self):
        super().__init__()
        self.resources, self.anchors, self.diagrams, self.svg_imgs = [], [], 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.anchors.append(a["href"])
        for key in ("src", "srcset", "poster", "data"):
            if a.get(key):
                self.resources.append(a[key])
        if tag == "link" and a.get("href"):
            self.resources.append(a["href"])
        if tag == "img" and a.get("src", "").endswith(".svg"):
            self.svg_imgs += 1
        if tag == "svg" and a.get("role") == "img":
            self.diagrams += 1


def parse(page):
    refs = Refs()
    refs.feed(page.read_text())
    return refs


# The locked palette: paper, paper-2, rule, ink, muted, accent, on-accent, link, verified, dropped.
LOCKED_PALETTE = {"#f4ede0", "#eae0ce", "#d6c8b0", "#26211c", "#5e5449",
                  "#a63a24", "#fffbf3", "#2d5683", "#2e6a46", "#8a500b"}


class Site(unittest.TestCase):
    def test_every_resource_is_local(self):
        css_urls = re.findall(r"url\(\s*['\"]?([^'\")]+)", CSS.read_text())
        self.assertNotIn("@import", CSS.read_text())
        for page in PAGES:
            for url in parse(page).resources + css_urls:
                with self.subTest(page=page.name, url=url[:60]):
                    self.assertFalse(re.match(r"(?i)([a-z]+:)?//", url), "third-party request")
                    self.assertFalse(url.startswith("/"), "absolute path breaks under /itemized/")

    def test_internal_links_are_relative(self):
        for page in PAGES:
            for url in parse(page).anchors:
                if not re.match(r"(?i)(https?:|mailto:|#)", url):
                    with self.subTest(page=page.name, url=url):
                        self.assertFalse(url.startswith("/"))

    def test_colors_come_from_the_locked_palette(self):
        palette = LOCKED_PALETTE
        self.assertEqual(len(palette), 10)
        css = CSS.read_text()
        # Masks use #000 and #0000 as alpha only, and #0000 is a transparent stop: neither is painted.
        css = re.sub(r"--edge-[a-z]+:[^;]+;", "", css).replace("#0000", "")
        for name, text in [("site.css", css)] + [(p.name, p.read_text()) for p in PAGES]:
            for color in HEX.findall(text):
                with self.subTest(file=name, color=color):
                    self.assertIn(color.lower(), palette)
        self.assertNotRegex(css, r"(?i)\b(rgba?|hsla?|oklch|lab|lch)\(")

    def test_fonts_are_self_hosted_woff2_and_all_used(self):
        used = {Path(u).name for u in re.findall(r"url\(\"fonts/([^\"]+)\"\)", CSS.read_text())}
        files = {f.name for f in FONTS.glob("*.woff2")}
        self.assertTrue(used)
        self.assertEqual(used, files)

    def test_diagrams_are_inline_svg(self):
        refs = parse(PAGES[0])
        self.assertGreaterEqual(refs.diagrams, 2)
        self.assertEqual(refs.svg_imgs, 0)

    def test_first_load_is_under_300_kb(self):
        files = [PAGES[0], CSS, SITE / "assets" / "copy.js", *FONTS.glob("*.woff2")]
        self.assertLess(sum(f.stat().st_size for f in files), 300_000)


if __name__ == "__main__":
    unittest.main()
