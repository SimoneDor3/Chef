"""F-010 slice S5 round 3: HTML comments hide headings and _Avoid_ lines, like fences (S5-findings-r2.md).

Each test compares the whole file: every byte outside the term's definition and avoided words stays.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s5_glossary import Base  # noqa: E402


class R3(Base):
    def run_case(self, before, after, nl, *extra):
        """before/after use LF; nl is the line ending the file is written with."""
        self.gloss.write_bytes(before.replace("\n", nl).encode("utf-8"))
        self.ok("add-term", "Chapter", "NEW.", *extra)
        self.assertEqual(self.gloss.read_bytes().decode("utf-8"), after.replace("\n", nl))

    def both(self, before, after, *extra):
        for nl in ("\n", "\r\n"):
            with self.subTest(newline=repr(nl)):
                self.run_case(before, after, nl, *extra)

    # Commented example with the same heading before the real term.
    def _example(self, blank, *extra, avoid_after="_Avoid_: real\n"):
        gap = "\n" if blank else ""
        pre = "# G\n\n<!--\n## Chapter\nEXAMPLE.\n_Avoid_: ex\n" + gap + "-->\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n" + avoid_after + post, *extra)

    def test_ac_014_comment_example_heading_before_real_term(self):
        self._example(False)

    def test_ac_014_comment_example_heading_blank_line_before_close(self):
        self._example(True)

    def test_ac_014_comment_example_heading_with_new_avoid(self):
        self._example(False, "--avoid", "fresh", avoid_after="_Avoid_: fresh\n")

    def test_ac_014_comment_example_heading_blank_line_with_new_avoid(self):
        self._example(True, "--avoid", "fresh", avoid_after="_Avoid_: fresh\n")

    def test_ac_014_one_line_comment_example_before_real_term(self):
        pre = "# G\n\n<!-- ## Chapter -->\n\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n", pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n")

    # Comment inside the term's own section.
    def _inside(self, *extra, avoid_after):
        mid = "\n<!--\n# Not a heading\n## Not either\n_Avoid_: fake\n-->\n\n"
        self.both("## Chapter\n\nOLD.\n" + mid + "_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n",
                  "## Chapter\n\nNEW.\n" + mid + avoid_after + "\n## Other\nKeep.\n_Avoid_:\n", *extra)

    def test_ac_014_comment_with_heading_and_avoid_inside_term_section(self):
        self._inside(avoid_after="_Avoid_: real\n")

    def test_ac_014_comment_with_heading_inside_term_section_new_avoid(self):
        self._inside("--avoid", "fresh", avoid_after="_Avoid_: fresh\n")

    # A comment opener inside a fence is part of the fence.
    def test_ac_014_comment_inside_fence_is_fence_content(self):
        pre = "# G\n\n```\n<!--\n## Chapter\nEXAMPLE.\n```\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n" + post)

    def test_ac_014_comment_opener_in_fence_in_term_section(self):
        mid = "\n```\n<!--\n## X\n```\n\n"
        self.both("## Chapter\n\nOLD.\n" + mid + "_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n",
                  "## Chapter\n\nNEW.\n" + mid + "_Avoid_: fresh\n\n## Other\nKeep.\n_Avoid_:\n",
                  "--avoid", "fresh")

    # A fence inside a comment is part of the comment.
    def test_ac_014_fence_inside_comment_is_comment_content(self):
        pre = "# G\n\n<!--\n```\n## Chapter\nEXAMPLE.\n_Avoid_: ex\n```\n-->\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n" + post)

    def test_ac_014_heading_after_closed_fence_inside_comment_is_comment_content(self):
        pre = "# G\n\n<!--\n```\ncode\n```\n## Chapter\nEXAMPLE.\n_Avoid_: ex\n-->\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n" + post)

    def test_ac_014_fence_in_comment_in_term_section(self):
        mid = "\n<!--\n```\n## X\n_Avoid_: fake\n```\n-->\n\n"
        self.both("## Chapter\n\nOLD.\n" + mid + "_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n",
                  "## Chapter\n\nNEW.\n" + mid + "_Avoid_: fresh\n\n## Other\nKeep.\n_Avoid_:\n",
                  "--avoid", "fresh")

    def test_ac_014_two_comments_each_hold_the_same_heading(self):
        pre = "# G\n\n<!--\n## Chapter\nA.\n-->\n\nText.\n\n<!-- ## Chapter\nB.\n_Avoid_: b -->\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n" + post)

    def test_ac_014_text_after_comment_close_on_same_line_is_visible(self):
        pre = "# G\n\n<!--\nnote\n--> visible\n\n"
        post = "\n## Other\nKeep.\n_Avoid_:\n"
        self.both(pre + "## Chapter\n\nOLD.\n\n_Avoid_: real\n" + post,
                  pre + "## Chapter\n\nNEW.\n\n_Avoid_: real\n" + post)

    def test_ac_014_new_term_appended_after_commented_example_of_same_name(self):
        before = "# G\n\n<!--\n## Chapter\nA.\n_Avoid_: a\n-->\n"
        self.gloss.write_bytes(before.encode())
        self.ok("add-term", "Chapter", "NEW.")
        t = self.gloss.read_bytes().decode()
        self.assertTrue(t.startswith(before), t)
        self.assertEqual(t[len(before):].count("## Chapter"), 1, t)
        self.assertIn("NEW.", t[len(before):])


if __name__ == "__main__":
    unittest.main()
