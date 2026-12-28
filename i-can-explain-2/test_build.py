"""Run: python -m unittest test_build"""
import re
import unittest

import build
import cover


class BuildTest(unittest.TestCase):
    def test_quotes_and_styles(self):
        self.assertEqual(build.inline('"*Howdy!*"'), "\u201c<i>Howdy!</i>\u201d")
        self.assertEqual(build.inline("\"Isn't he\u2014\" She"), "\u201cIsn\u2019t he\u2060\u2014\u201d She")
        self.assertEqual(build.inline("RIDE 'EM"), "RIDE \u2019EM")
        self.assertEqual(build.inline("said, 'Yes.'"), "said, \u2018Yes.\u2019")

    def test_manuscript(self):
        story, back = build.load()
        kinds = [k for k, _ in story]
        self.assertEqual(kinds.count("part"), 5)
        self.assertEqual(kinds.count("chapter"), 27)
        for k, v in story + back:
            if k == "img":
                self.assertIn(v, build.IMG)
            elif k not in ("part", "chapter", "extra", "count"):
                text = re.sub("<[^>]+>", "", build.block(k, v, "."))
                self.assertNotIn("*", text)
                self.assertNotIn("::", text)

    def test_spine(self):
        self.assertAlmostEqual(cover.spine(200), .4504)


if __name__ == "__main__":
    unittest.main()
