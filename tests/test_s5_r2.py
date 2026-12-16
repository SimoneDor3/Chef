"""F-010 slice S5 round 2: findings 1 and 2 of S5-findings-r1.md, plus guards."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s5_glossary import Base  # noqa: E402


class R2(Base):
    def put(self, text):
        self.gloss.write_text(text, encoding="utf-8", newline="\n")

    def get(self):
        return self.gloss.read_bytes().decode("utf-8")

    def update(self, term="Chapter", definition="NEW."):
        self.ok("add-term", term, definition)
        return self.get()

    # Finding 1: blocks directly under the definition (no blank line) stay.
    def _under(self, block):
        before = "# G\n\n## Chapter\nOLD.\n" + block + "\n_Avoid_: a\n\n## Other\nKeep.\n_Avoid_:\n"
        self.put(before)
        t = self.update()
        self.assertIn("NEW.", t)
        self.assertNotIn("OLD.", t)
        self.assertIn(block, t, "block under the definition was deleted")
        self.assertIn("_Avoid_: a", t)
        self.assertTrue(t.endswith("## Other\nKeep.\n_Avoid_:\n"), t)

    def test_ac_014_list_under_definition_kept(self):
        self._under("- one\n- two\n")

    def test_ac_014_numbered_list_under_definition_kept(self):
        self._under("1. one\n2. two\n")

    def test_ac_014_quote_under_definition_kept(self):
        self._under("> quoted\n> more\n")

    def test_ac_014_table_under_definition_kept(self):
        self._under("| a | b |\n|---|---|\n| 1 | 2 |\n")

    def test_ac_014_fenced_block_under_definition_kept(self):
        self._under("```\ncode\n```\n")

    def test_ac_014_tilde_fenced_block_under_definition_kept(self):
        self._under("~~~\ncode\n~~~\n")

    # Finding 2: fences hide headings and _Avoid_ lines.
    def _fence_before(self, f):
        before = ("# G\n\nExample:\n\n" + f + "\n## Chapter\nEXAMPLE.\n_Avoid_: ex\n" + f + "\n\n"
                  "## Chapter\nOLD.\n_Avoid_: real\n")
        self.put(before)
        t = self.update()
        self.assertIn("## Chapter\nEXAMPLE.\n_Avoid_: ex\n", t, "fenced example was rewritten")
        self.assertIn("NEW.", t)
        self.assertNotIn("OLD.", t)
        self.assertIn("_Avoid_: real", t)

    def test_ac_014_backtick_fenced_example_heading_before_real_term(self):
        self._fence_before("```")

    def test_ac_014_tilde_fenced_example_heading_before_real_term(self):
        self._fence_before("~~~")

    def _fence_inside(self, f):
        before = ("## Chapter\nOLD.\n\n" + f + "\n# Not a heading\n## Not either\n_Avoid_: fake\n" + f +
                  "\n\n_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n")
        self.put(before)
        t = self.update()
        self.assertIn("NEW.", t)
        self.assertIn("# Not a heading\n## Not either\n_Avoid_: fake\n", t, "fence content lost")
        self.assertIn("_Avoid_: real", t, "section cut short at the fence")
        self.assertTrue(t.endswith("## Other\nKeep.\n_Avoid_:\n"), t)
        self.assertEqual(t.count("_Avoid_: real"), 1)

    def test_ac_014_backtick_fence_with_headings_inside_term_section(self):
        self._fence_inside("```")

    def test_ac_014_tilde_fence_with_headings_inside_term_section(self):
        self._fence_inside("~~~")

    def _fence_inside_avoid(self, f):
        self.put("## Chapter\nOLD.\n\n" + f + "\n# Not a heading\n_Avoid_: fake\n" + f +
                 "\n\n_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n")
        self.ok("add-term", "Chapter", "NEW.", "--avoid", "fresh")
        t = self.get()
        self.assertIn("# Not a heading\n_Avoid_: fake\n", t, "fence content changed")
        self.assertIn("_Avoid_: fresh", t)
        self.assertNotIn("_Avoid_: real", t, "real avoid line not replaced")
        self.assertTrue(t.endswith("## Other\nKeep.\n_Avoid_:\n"), t)

    def test_ac_014_backtick_fence_headings_and_new_avoid(self):
        self._fence_inside_avoid("```")

    def test_ac_014_tilde_fence_headings_and_new_avoid(self):
        self._fence_inside_avoid("~~~")

    def test_ac_014_avoid_line_in_fence_not_taken_as_the_avoid_line(self):
        before = "## Chapter\nOLD.\n```\n_Avoid_: fake\n```\n\n_Avoid_: real\n"
        self.put(before)
        t = self.update()
        self.assertIn("_Avoid_: fake", t)
        self.assertEqual(t.rstrip().splitlines()[-1], "_Avoid_: real")
        self.ok("add-term", "Chapter", "NEWER.", "--avoid", "fresh")
        t = self.get()
        self.assertIn("_Avoid_: fake", t)
        self.assertNotIn("_Avoid_: real", t)
        self.assertEqual(t.rstrip().splitlines()[-1], "_Avoid_: fresh")

    # Guards: pass today.
    def test_ac_014_wrapped_definition_replaced_whole(self):
        self.put("## Chapter\nOld line one\nold line two\nold line three.\n_Avoid_: a\n\n## Other\nKeep.\n_Avoid_:\n")
        t = self.update()
        self.assertIn("NEW.", t)
        for old in ("Old line one", "old line two", "old line three"):
            self.assertNotIn(old, t)
        self.assertIn("_Avoid_: a", t)
        self.assertTrue(t.endswith("## Other\nKeep.\n_Avoid_:\n"), t)

    def test_ac_014_plain_update_leaves_everything_else_byte_for_byte(self):
        head = "# Mine\n\nIntro, café.\n\n## First\nOne.\n_Avoid_: x\n\n"
        tail = "\n## Last\nThree.\n_Avoid_: z\n\nClosing words.\n"
        self.put(head + "## Chapter\nOLD.\n_Avoid_: a\n" + tail)
        t = self.update()
        self.assertTrue(t.startswith(head), t)
        self.assertTrue(t.endswith(tail), t)
        self.assertIn("NEW.", t)
        self.assertNotIn("OLD.", t)

    # Round 2 edges.
    def test_ac_014_definition_starting_with_block_mark_refused_nothing_written(self):
        marks = ["- item", "* item", "+ item", "1. item", "1) item", "> quote", "| a | b |",
                 "```", "```py", "~~~", "  - item", "  > q", "# head", "***"]
        for d in marks:
            with self.subTest(definition=d):
                before = self.snapshot()
                self.refused("add-term", "Chapter", d)
                self.assertEqual(self.snapshot(), before)
                self.assertFalse(self.gloss.exists())
        self.put("## Chapter\nOLD.\n_Avoid_: a\n")
        before = self.snapshot()
        self.refused("add-term", "Chapter", "- item")
        self.assertEqual(self.snapshot(), before)

    def test_ac_014_longer_fence_with_inner_short_fence_kept(self):
        self.put("## Chapter\nOLD.\n````\n```\n## X\n_Avoid_: fake\n```\n````\n_Avoid_: real\n\n## Other\nKeep.\n_Avoid_:\n")
        self.ok("add-term", "Chapter", "NEW.", "--avoid", "fresh")
        t = self.get()
        self.assertIn("````\n```\n## X\n_Avoid_: fake\n```\n````\n", t)
        self.assertNotIn("_Avoid_: real", t)
        self.assertIn("_Avoid_: fresh", t)
        self.assertTrue(t.endswith("## Other\nKeep.\n_Avoid_:\n"), t)

    def test_ac_014_block_under_definition_kept_when_no_avoid_line(self):
        self.put("## Chapter\nOLD.\n- one\n- two\n\n## Other\nKeep.\n_Avoid_:\n")
        t = self.update()
        self.assertIn("- one\n- two\n", t)
        self.assertNotIn("OLD.", t)
        self.assertEqual(t.count("## Chapter"), 1)

    def test_ac_014_update_twice_with_block_stable(self):
        self.put("## Chapter\nOLD.\n- one\n_Avoid_: a\n")
        self.update(definition="N1.")
        t = self.update(definition="N2.")
        self.assertIn("- one\n", t)
        self.assertIn("N2.", t)
        self.assertNotIn("N1.", t)
        self.assertEqual(t.count("_Avoid_: a"), 1)

    def test_ac_014_crlf_file_with_fence_and_block(self):
        self.gloss.write_bytes(b"## Chapter\r\nOLD.\r\n- one\r\n```\r\n## X\r\n```\r\n_Avoid_: a\r\n")
        self.ok("add-term", "Chapter", "NEW.")
        b = self.gloss.read_bytes()
        self.assertIn(b"- one\r\n```\r\n## X\r\n```\r\n_Avoid_: a\r\n", b)
        self.assertIn(b"NEW.", b)
        self.assertNotIn(b"OLD.", b)


if __name__ == "__main__":
    unittest.main()
