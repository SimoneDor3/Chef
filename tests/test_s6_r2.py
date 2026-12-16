"""F-010 slice S6, round 2: tests for the findings of the first check (S6-findings-r1.md).

Finding 1: the next move at shaping (next, status, the dashboard), for the MVP and for a feature.
Finding 2: `move-over --yes` outside a git repository says it plainly and changes nothing.
Finding 3: the crew sentence of the rendered plan reads well for the MVP and for a feature.
Finding 5: a plan written as a table, listed through the dashboard; the heading row is skipped, an item is not.
Run: python -m unittest discover -s tests
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import test_s2_layout as s2  # noqa: E402
import test_s6_words as w  # noqa: E402
from test_chef import fill_sections, run, set_criteria  # noqa: E402


def tree(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(Path(root).rglob("*")) if p.is_file()}


# ====================================================================== finding 1: /chef:shape fills mvp.md and the items
class TestShapingLeadsToShape(w.Base):
    def shaping_mvp(self):
        """The MVP at shaping, the vision filled in, mvp.md not."""
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        self.set_stage("mvp", "shaping")

    def three_screens(self):
        """What `next`, `status` and the dashboard each suggest, as three commands."""
        nxt = self.ok("next").splitlines()[0]
        status = re.search(r"^next: (\S+ ?\S*)", self.ok("status"), flags=re.M).group(1).strip()
        dash = self.state()["next"]["command"]
        return nxt, status, dash

    def test_s6_r2_f1_the_mvp_at_shaping_with_an_empty_mvp_md_leads_to_shape(self):
        self.shaping_mvp()
        self.assertEqual(self.three_screens(), ("/chef:shape mvp",) * 3)

    def test_s6_r2_f1_next_says_what_is_missing_in_mvp_md(self):
        self.shaping_mvp()
        out = self.ok("next")
        self.assertTrue(out.startswith("/chef:shape mvp"), out)
        self.assertIn("mvp.md", out)

    def test_s6_r2_f1_the_mvp_with_a_half_filled_mvp_md_still_leads_to_shape(self):
        self.shaping_mvp()
        (self.root / "mvp.md").write_text(
            (self.root / "mvp.md").read_text(encoding="utf-8").replace("## Goal\n", "## Goal\n\nA way to export data.\n", 1),
            encoding="utf-8")
        self.assertEqual(self.three_screens(), ("/chef:shape mvp",) * 3)

    def test_s6_r2_f1_an_open_checklist_point_still_leads_to_explore(self):
        self.shaping_mvp()
        self.ok("checklist", "mvp")
        path = self.root / "checklists" / "mvp.md"
        path.write_text(path.read_text(encoding="utf-8") + "- [ ] Payment provider (Q-001)\n", encoding="utf-8")
        self.assertEqual(self.three_screens(), ("/chef:explore mvp",) * 3)

    def test_s6_r2_f1_an_open_blocking_question_still_leads_to_explore(self):
        self.shaping_mvp()
        self.ok("add-question", "--title", "Which host?", "--milestone", "mvp", "--blocking")
        self.assertEqual(self.three_screens(), ("/chef:explore mvp",) * 3)

    def test_s6_r2_f1_a_feature_without_a_goal_leads_to_shape(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        fill_sections(self.root / "mvp.md")
        self.ok("add-feature", "--title", "Export", "--label", "later")
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "shaping")
        self.assertEqual(self.three_screens(), ("/chef:shape F-001",) * 3)

    def test_s6_r2_f1_a_feature_with_a_goal_and_no_criteria_leads_to_shape(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        fill_sections(self.root / "mvp.md")
        self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "shaping")
        self.assertEqual(self.three_screens(), ("/chef:shape F-001",) * 3)

    def test_s6_r2_f1_a_feature_with_criteria_and_no_screens_answer_leads_to_shape(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        fill_sections(self.root / "mvp.md")
        self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        set_criteria(next((self.root / "features").glob("F-001*.md")), "F-001")
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "shaping")
        self.assertEqual(self.three_screens(), ("/chef:shape F-001",) * 3)

    def test_s6_r2_f1_a_feature_without_a_goal_and_an_open_checklist_point_leads_to_explore(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        fill_sections(self.root / "mvp.md")
        self.ok("add-feature", "--title", "Export", "--label", "later")
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "shaping")
        self.ok("checklist", "F-001")
        path = self.root / "checklists" / "F-001.md"
        path.write_text(path.read_text(encoding="utf-8") + "- [ ] Payment provider (Q-001)\n", encoding="utf-8")
        self.assertEqual(self.three_screens(), ("/chef:explore F-001",) * 3)


# ====================================================================== finding 2: move-over outside a git repository
class TestMoveOverWithoutGit(s2.OldLayout):
    def setUp(self):
        super().setUp()
        self.copy_root = Path(tempfile.mkdtemp())
        shutil.copytree(self.root, self.copy_root / "product")

    def tearDown(self):
        s2._rmtree(self.copy_root)
        super().tearDown()

    def test_s6_r2_f2_move_over_outside_git_says_so_plainly(self):
        code, out = run("--dir", str(self.copy_root / "product"), "move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertNotIn("fatal", out.lower())
        self.assertNotIn("git status failed", out)
        self.assertRegex(out, r"(?i)git repository")
        self.assertRegex(out, r"(?i)undo|undone")

    def test_s6_r2_f2_move_over_outside_git_changes_nothing(self):
        before = tree(self.copy_root)
        for argv in (("move-over", "--yes"), ("move-over",)):
            run("--dir", str(self.copy_root / "product"), *argv)
        self.assertEqual(tree(self.copy_root), before)


# ====================================================================== finding 3: "Who builds ..." reads well
class TestPlanCrewSentence(w.Base):
    def plan_text(self, home):
        self.building(home)
        return (self.root / "build" / home / "plan.md").read_text(encoding="utf-8")

    def test_s6_r2_f3_the_plan_of_the_mvp_reads_well(self):
        text = self.plan_text("mvp")
        self.assertNotIn("Who builds mvp", text)
        self.assertRegex(text, r"Who builds the MVP\b")

    def test_s6_r2_f3_the_plan_of_a_feature_reads_well(self):
        text = self.plan_text("F-001")
        self.assertRegex(text, r"Who builds F-001\b")

    def test_s6_r2_f3_the_plan_of_the_mvp_names_no_bare_lowercase_mvp_as_a_name(self):
        text = self.plan_text("mvp")
        crew = text.split("## Crew", 1)[1].split("\n|", 1)[0]
        self.assertNotRegex(crew, r"\bmvp\b")


# ====================================================================== finding 5: a plan written as a table
class TestPlanTable(w.Base):
    def table_plan(self, heading, rows, home="F-001"):
        """The plan's Items section as a table with `heading` as its first row; the items it lists on the dashboard."""
        self.building(home, ids=("S1",))
        path = self.root / "build" / home / "plan.md"
        text = path.read_text(encoding="utf-8")
        table = f"{heading}\n|---|---|\n" + "".join(f"{r}\n" for r in rows) + "\n"
        text = re.sub(r"(## Items\n\n).*?(\n## )", lambda m: m.group(1) + table + m.group(2).lstrip("\n"), text, count=1, flags=re.S)
        path.write_text(text, encoding="utf-8")
        self.ok("log", "Tests", "--kind", "build", *self.flag(home), "--phase", "TESTS", "--item", "S1")
        return [(x["id"], x["title"]) for x in self.state()["builds"][0]["items"]]

    def test_s6_r2_f5_a_table_heading_row_with_item_is_skipped(self):
        got = self.table_plan("| Item | What |", ["| S1 | Export button |", "| S2 | Export file |"])
        self.assertEqual([i for i, _ in got], ["S1", "S2"])

    def test_s6_r2_f5_a_table_heading_row_with_id_is_skipped(self):
        got = self.table_plan("| Id | What |", ["| S1 | Export button |", "| S2 | Export file |"])
        self.assertEqual([i for i, _ in got], ["S1", "S2"])

    def test_s6_r2_f5_a_table_heading_row_with_slice_is_skipped(self):
        got = self.table_plan("| Slice | What |", ["| S1 | Export button |", "| S2 | Export file |"])
        self.assertEqual([i for i, _ in got], ["S1", "S2"])

    def test_s6_r2_f5_the_heading_row_is_skipped_in_any_capitals(self):
        for heading in ("| ITEM | What |", "| id | What |", "| sLiCe | What |"):
            with self.subTest(heading=heading):
                s2._rmtree(self.tmp)       # a fresh folder for each heading; tearDown removes the last
                self.setUp()
                got = self.table_plan(heading, ["| S1 | Export button |"])
                self.assertEqual([i for i, _ in got], ["S1"])

    def test_s6_r2_f5_only_those_three_heading_words_are_skipped(self):
        got = self.table_plan("| Title | What |", ["| S1 | Export button |"])
        self.assertEqual(len(got), 2, got)          # a heading row of another word is an item, as before S6

    def test_s6_r2_f5_an_item_whose_title_starts_with_one_of_those_words_is_not_skipped(self):
        rows = ["| Item list | a list of items |", "| Id card | an id card |", "| Slicer | a slicer |",
                "| Itemize | itemize it |", "| Identity | who |"]
        got = self.table_plan("| What | How |", rows)
        titles = [t for _, t in got]
        for start in ("Item list", "Id card", "Slicer", "Itemize", "Identity"):
            self.assertTrue(any(t.startswith(start) for t in titles), f"{start!r} was skipped: {got}")

    def test_s6_r2_f5_a_list_item_whose_title_starts_with_one_of_those_words_is_not_skipped(self):
        self.building("F-001", ids=("S1",))
        path = self.root / "build" / "F-001" / "plan.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("- S1 Item S1 - a thing\n", "- Item list view - a list\n- Id card - a card\n- Slice of it - a part\n", 1),
                        encoding="utf-8")
        self.ok("log", "Tests", "--kind", "build", "--feature", "F-001", "--phase", "TESTS", "--item", "S1")
        titles = [x["title"] for x in self.state()["builds"][0]["items"]]
        self.assertEqual(titles, ["Item list view", "Id card", "Slice of it"])

    def test_s6_r2_f5_a_table_plan_works_for_the_mvp_too(self):
        got = self.table_plan("| Item | What |", ["| S1 | Export button |", "| S2 | Export file |"], home="mvp")
        self.assertEqual([i for i, _ in got], ["S1", "S2"])


if __name__ == "__main__":
    unittest.main()
