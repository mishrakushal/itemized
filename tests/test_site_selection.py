"""Selected text stays readable. The site's ::selection rule sets color, but SVG text paints with
fill, so the inline diagrams need their own ::selection fill. Without it, selected diagram text
is ink on the ink highlight."""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "site" / "assets" / "site.css").read_text()


def rule(selector):
    match = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", CSS)
    return match.group(1) if match else ""


class SelectionTest(unittest.TestCase):
    def test_html_selection_sets_background_and_color(self):
        self.assertIn("background: var(--ink)", rule("::selection"))
        self.assertIn("color: var(--paper)", rule("::selection"))

    def test_svg_selection_sets_fill_to_the_selection_color(self):
        self.assertIn("fill: var(--paper)", rule("svg ::selection"))


if __name__ == "__main__":
    unittest.main()
