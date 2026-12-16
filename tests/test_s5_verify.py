"""F-010 slice S5 verify: edge cases for AC-014 and S5-note.md."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s5_glossary import Base, KIT  # noqa: E402


class Edges(Base):
    def test_ac_014_whitespace_only_term_or_definition_refused(self):
        self.refused("add-term", "   ", "Def.")
        self.refused("add-term", "Chapter", "   ")
        self.assertFalse(self.gloss.exists())

    def test_ac_014_term_with_padding_found_again_without_it(self):
        self.ok("add-term", "  Chapter  ", "One.")
        self.ok("add-term", "Chapter", "Two.")
        t = self.text()
        self.assertEqual(t.lower().count("## chapter"), 1, t)
        self.assertIn("Two.", t)
        self.assertNotIn("One.", t)

    def test_ac_014_accented_capitals_update_in_place(self):
        self.ok("add-term", "Élan", "One.")
        self.ok("add-term", "élan", "Two.")
        t = self.text()
        self.assertEqual(t.lower().count("## élan"), 1, t)

    def test_ac_014_avoid_empty_entries_dropped(self):
        self.ok("add-term", "Chapter", "A part.", "--avoid", "a,,b, ,c")
        self.assertEqual(self.text().rstrip().splitlines()[-1], "_Avoid_: a, b, c")

    def test_ac_014_empty_avoid_on_update_clears_or_keeps_but_stays_valid(self):
        self.ok("add-term", "Chapter", "A part.", "--avoid", "a,b")
        self.ok("add-term", "Chapter", "A part 2.", "--avoid", "")
        t = self.text()
        self.assertEqual(t.lower().count("## chapter"), 1)
        self.assertTrue(t.rstrip().splitlines()[-1].startswith("_Avoid_:"))

    def test_ac_014_definition_starting_with_hash_cannot_make_a_second_section(self):
        code, out = self.cmd("add-term", "Chapter", "## Fake", "--avoid", "x")
        t = self.text() if self.gloss.exists() else ""
        self.assertEqual(t.count("\n## "), t.count("## Chapter") if code == 0 else 0, t)

    def test_ac_014_avoid_with_hash_or_break_refused_or_safe(self):
        code, out = self.cmd("add-term", "Chapter", "A part.", "--avoid", "a\n## Evil")
        self.assertNotEqual(code, 0)
        self.assertFalse(self.gloss.exists())

    def test_ac_014_existing_file_without_final_newline_and_crlf_kept(self):
        self.gloss.write_bytes(b"# Glossary\r\n\r\n## Old\r\nOld def.\r\n_Avoid_: x")
        self.ok("add-term", "New", "New def.")
        b = self.gloss.read_bytes()
        self.assertIn(b"## Old\r\nOld def.\r\n_Avoid_: x", b)
        t = b.decode("utf-8")
        self.assertIn("## New", t)
        self.assertNotIn("_Avoid_: x## New", t)
        self.assertIn("\n## New", t)

    def test_ac_014_existing_map_without_final_newline_gets_line_on_its_own(self):
        self.map.write_bytes(b"# Map\n\n- [Other](./OTHER.md): x")
        self.ok("add-term", "Chapter", "A part.")
        lines = self.text(self.map).splitlines()
        self.assertIn("- [Other](./OTHER.md): x", lines)
        self.assertEqual(sum("PRODUCT-GLOSSARY.md" in l for l in lines), 1, lines)

    def test_ac_014_map_pointing_with_other_spelling_gets_no_second_line(self):
        self.map.write_text("# Map\n\n- [X](PRODUCT-GLOSSARY.md): mine\n", encoding="utf-8")
        before = self.map.read_bytes()
        self.ok("add-term", "Chapter", "A part.")
        self.assertEqual(self.map.read_bytes(), before)

    def test_ac_014_long_definition_kept_whole(self):
        d = "word " * 4000
        self.ok("add-term", "Chapter", d.strip())
        self.assertIn(d.strip(), self.text())

    def test_ac_014_term_with_markdown_chars_round_trips(self):
        self.ok("add-term", "Do & Don't *x*", "Def.")
        self.ok("add-term", "Do & Don't *x*", "Def 2.")
        self.assertEqual(self.text().count("## Do & Don't *x*"), 1)

    def test_ac_014_no_product_folder_refused_plainly(self):
        import shutil
        shutil.rmtree(self.root)
        code, out = self.cmd("add-term", "Chapter", "A part.")
        self.assertNotIn("Traceback", out)

    def test_ac_014_read_only_glossary_fails_plainly(self):
        self.ok("add-term", "A", "One.")
        os.chmod(self.gloss, 0o444)
        try:
            code, out = self.cmd("add-term", "B", "Two.")
            self.assertNotIn("Traceback", out)
        finally:
            os.chmod(self.gloss, 0o666)

    def test_ac_014_chef_repo_map_stays_when_term_is_new_and_updated(self):
        (self.tmp / "CHEF-GLOSSARY.md").write_text("# Chef\n\n## Slice\nA piece.\n_Avoid_: part\n", encoding="utf-8")
        self.map.write_text("# Map\n\n- [Chef](./CHEF-GLOSSARY.md): mine\n", encoding="utf-8")
        before = self.map.read_bytes()
        self.ok("add-term", "Slice", "A cut.")
        self.ok("add-term", "Other", "Thing.")
        self.assertEqual(self.map.read_bytes(), before)
        self.assertFalse(self.gloss.exists())
        t = self.text(self.tmp / "CHEF-GLOSSARY.md")
        self.assertEqual(t.count("## Slice"), 1)
        self.assertIn("_Avoid_: part", t)


if __name__ == "__main__":
    unittest.main()
