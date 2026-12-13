"""The landing page diagrams fit every screen without sideways scrolling. Each diagram has a narrow
drawing with larger type for phones and a wide drawing for large screens. CSS shows one of them."""
import re
import unittest
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
HTML = (SITE / "index.html").read_text()
CSS = (SITE / "assets" / "site.css").read_text()


class DiagramFitTest(unittest.TestCase):
    def test_each_diagram_has_a_narrow_and_a_wide_drawing(self):
        for slug in ("d1-how-it-works", "d2-gate-sequence"):
            self.assertIn(f'id="{slug}-narrow-root"', HTML)
            self.assertIn(f'id="{slug}-root"', HTML)
        self.assertEqual(HTML.count('class="diagram-narrow"'), 2)
        self.assertEqual(HTML.count('class="diagram-wide"'), 2)

    def test_no_sideways_scroll_box_remains(self):
        self.assertNotIn("diagram-scroll", HTML + CSS)
        self.assertNotIn("Scroll sideways", HTML)

    def test_diagrams_scale_to_the_column(self):
        self.assertRegex(CSS, r"\.diagram svg \{[^}]*width: 100%")
        self.assertRegex(CSS, r"\.diagram-wide \{ display: none; \}")
        self.assertRegex(CSS, r"@container \(min-width: [\d.]+rem\) \{\s*\.diagram-narrow \{ display: none; \}")

    def test_ids_are_unique(self):
        ids = re.findall(r'\bid="([^"]+)"', HTML)
        self.assertEqual(sorted(set(i for i in ids if ids.count(i) > 1)), [])


if __name__ == "__main__":
    unittest.main()
