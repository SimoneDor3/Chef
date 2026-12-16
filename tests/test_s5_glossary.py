"""F-010 slice S5: the product's own glossary (AC-014) and the points of S5-note.md.

Run: python -m unittest discover -s tests
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from test_chef import run  # noqa: E402

KIT = Path(__file__).resolve().parents[1]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "product"
        self.dir = str(self.root)
        code, out = self.cmd("init", "--name", "Sample App")
        self.assertEqual(code, 0, out)
        self.gloss = self.tmp / "PRODUCT-GLOSSARY.md"
        self.map = self.tmp / "GLOSSARY-MAP.md"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def cmd(self, *argv):
        return run("--dir", self.dir, *argv)

    def ok(self, *argv):
        code, out = self.cmd(*argv)
        self.assertEqual(code, 0, f"{argv}: {out}")
        return out

    def refused(self, *argv):
        code, out = self.cmd(*argv)
        self.assertNotEqual(code, 0, f"{argv} should be refused: {out}")
        self.assertTrue(out.strip(), "refusal needs a plain message")
        self.assertNotIn("Traceback", out)
        return out

    def snapshot(self):
        return sorted((str(p.relative_to(self.tmp)), p.read_bytes()) for p in self.tmp.rglob("*") if p.is_file())

    def text(self, path=None):
        return (path or self.gloss).read_text(encoding="utf-8")


class AddTerm(Base):
    def test_ac_014_term_written_at_product_root_in_s1_format(self):
        self.ok("add-term", "Chapter", "A part of a book.", "--avoid", "section,part")
        self.assertTrue(self.gloss.is_file(), "PRODUCT-GLOSSARY.md missing beside product/")
        self.assertFalse((self.root / "PRODUCT-GLOSSARY.md").exists(), "must not sit inside product/")
        text = self.text()
        self.assertTrue(text.lstrip().startswith("#"), "file needs a title")
        self.assertIn("\n## Chapter\n", "\n" + text)
        self.assertIn("A part of a book.", text)
        self.assertEqual(text.rstrip().splitlines()[-1], "_Avoid_: section, part")

    def test_ac_014_no_avoid_leaves_empty_avoid_line(self):
        self.ok("add-term", "Chapter", "A part of a book.")
        last = self.text().rstrip().splitlines()[-1]
        self.assertEqual(last.rstrip(), "_Avoid_:")

    def test_ac_014_map_created_with_one_line_pointing_to_glossary(self):
        self.ok("add-term", "Chapter", "A part of a book.")
        self.assertTrue(self.map.is_file(), "GLOSSARY-MAP.md missing at the root")
        lines = [l for l in self.text(self.map).splitlines() if "PRODUCT-GLOSSARY.md" in l]
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("- [Sample App](./PRODUCT-GLOSSARY.md)"), lines[0])

    def test_ac_014_second_term_added_map_unchanged(self):
        self.ok("add-term", "Chapter", "A part of a book.")
        map_before = self.map.read_bytes()
        self.ok("add-term", "Page", "One side of a leaf.")
        text = self.text()
        self.assertIn("## Chapter", text)
        self.assertIn("## Page", text)
        self.assertEqual(self.map.read_bytes(), map_before)

    def test_ac_014_existing_term_updated_in_place_case_insensitive(self):
        self.ok("add-term", "Chapter", "Old.", "--avoid", "section")
        self.ok("add-term", "Page", "Leaf side.")
        self.ok("add-term", "chapter", "New meaning.")
        text = self.text()
        self.assertEqual(text.lower().count("## chapter"), 1)
        self.assertIn("New meaning.", text)
        self.assertNotIn("Old.", text)
        self.assertIn("_Avoid_: section", text)              # avoided words stay
        self.assertLess(text.index("New meaning."), text.index("## Page"), "updated in place")

    def test_ac_014_avoid_given_replaces_avoid_on_update(self):
        self.ok("add-term", "Chapter", "Old.", "--avoid", "section")
        self.ok("add-term", "Chapter", "New.", "--avoid", "unit,block")
        text = self.text()
        self.assertIn("_Avoid_: unit, block", text)
        self.assertNotIn("section", text)

    def test_ac_014_owner_text_and_accents_kept(self):
        owner = "# Mein Glossar\n\nEigener Text: Größe, café.\n\n## Café\n\nUn lieu.\n\n_Avoid_: bar\n"
        self.gloss.write_text(owner, encoding="utf-8", newline="\n")
        self.ok("add-term", "Chapter", "A part.")
        text = self.gloss.read_bytes().decode("utf-8")
        self.assertTrue(text.startswith(owner.rstrip("\n")), "owner's text must stay exactly")
        self.assertIn("## Chapter", text)
        self.ok("add-term", "café", "Un endroit.")
        text = self.text()
        self.assertEqual(text.lower().count("## café"), 1)
        self.assertIn("Eigener Text: Größe, café.", text)
        self.assertIn("Un endroit.", text)

    def test_ac_014_accented_term_and_definition_written_utf8(self):
        self.ok("add-term", "Größe", "Über café.")
        self.assertIn("## Größe", self.text())
        self.assertIn("Über café.", self.text())

    def test_ac_014_existing_map_keeps_lines_and_gets_one_line(self):
        self.map.write_text("# Map\n\n- [Other](./OTHER.md): other things\n", encoding="utf-8", newline="\n")
        self.ok("add-term", "Chapter", "A part.")
        text = self.text(self.map)
        self.assertIn("- [Other](./OTHER.md): other things", text)
        self.assertEqual(text.count("PRODUCT-GLOSSARY.md"), 1)
        self.ok("add-term", "Page", "A side.")
        self.assertEqual(self.text(self.map).count("PRODUCT-GLOSSARY.md"), 1)

    def test_ac_014_map_already_pointing_stays_unchanged(self):
        mine = "# Map\n\n- [Mine](./PRODUCT-GLOSSARY.md): my words\n"
        self.map.write_text(mine, encoding="utf-8", newline="\n")
        self.ok("add-term", "Chapter", "A part.")
        self.assertEqual(self.map.read_bytes().decode("utf-8"), mine)

    def test_ac_014_same_call_twice_changes_nothing(self):
        self.ok("add-term", "Chapter", "A part.", "--avoid", "section")
        first = self.snapshot()
        self.ok("add-term", "Chapter", "A part.", "--avoid", "section")
        self.assertEqual(self.snapshot(), first)

    def test_ac_014_chef_own_repo_writes_to_chef_glossary(self):
        chef_text = "# Chef glossary\n\n## Feature\n\nA thing.\n\n_Avoid_: story\n"
        (self.tmp / "CHEF-GLOSSARY.md").write_text(chef_text, encoding="utf-8", newline="\n")
        mine = "# Map\n\n- [Chef](./CHEF-GLOSSARY.md): Chef's words\n"
        self.map.write_text(mine, encoding="utf-8", newline="\n")
        self.ok("add-term", "Crew", "The agents of a build.")
        self.assertFalse(self.gloss.exists(), "no PRODUCT-GLOSSARY.md in Chef's own repository")
        self.assertEqual(self.map.read_bytes().decode("utf-8"), mine)
        text = self.text(self.tmp / "CHEF-GLOSSARY.md")
        self.assertIn("## Crew", text)
        self.assertIn("The agents of a build.", text)
        self.assertTrue(text.startswith(chef_text.rstrip("\n")))


class Refused(Base):
    def assert_nothing_written(self, *argv):
        before = self.snapshot()
        self.refused("add-term", *argv)
        self.assertEqual(self.snapshot(), before)

    def test_ac_014_empty_term_refused(self):
        self.assert_nothing_written("", "A definition.")
        self.assert_nothing_written("   ", "A definition.")

    def test_ac_014_empty_definition_refused(self):
        self.assert_nothing_written("Chapter", "")
        self.assert_nothing_written("Chapter", "  ")

    def test_ac_014_line_break_refused(self):
        self.assert_nothing_written("Chap\nter", "A part.")
        self.assert_nothing_written("Chapter", "A part.\n## Fake")
        self.assert_nothing_written("Chapter", "A part.\r\nmore")
        self.assert_nothing_written("Chapter", "A part.", "--avoid", "a\nb")

    def test_ac_014_term_starting_with_hash_refused(self):
        self.assert_nothing_written("# Chapter", "A part.")
        self.assert_nothing_written("## Chapter", "A part.")

    def test_ac_014_refusal_leaves_existing_glossary_untouched(self):
        self.ok("add-term", "Chapter", "A part.")
        self.assert_nothing_written("# Bad", "A part.")


class Wiring(unittest.TestCase):
    def test_ac_014_add_term_in_help(self):
        code, out = run("--help")
        self.assertIn("add-term", out)

    def test_ac_014_explore_skill_runs_add_term_and_no_own_glossary(self):
        text = (KIT / "skills" / "explore" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("add-term", text)
        self.assertIn("PRODUCT-GLOSSARY.md", text)
        self.assertIn("GLOSSARY.md", text)


if __name__ == "__main__":
    unittest.main()
