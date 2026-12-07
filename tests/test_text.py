"""Prompt sentence splitting for "Prompt text with no item". SPEC.md, "Receipt format"."""
import unittest

import support  # noqa: F401  (puts the CLI folder on the path)
import itemized


class Sentences(unittest.TestCase):
    def test_closing_quote_or_bracket_ends_a_sentence(self):  # found in the docs/demo.md run
        _, spans = itemized.sentences('Stop with "All done." Do not start (see x.) Then go.')
        self.assertEqual([s[0] for s in spans], ['Stop with "All done."', "Do not start (see x.)", "Then go."])

    def test_offsets_point_into_the_joined_text(self):
        text, spans = itemized.sentences("One two.\n\n```\nskip.\n```\nThree four!")
        self.assertEqual([text[a:b] for _, a, b in spans], ["One two.", "Three four!"])


if __name__ == "__main__":
    unittest.main()
