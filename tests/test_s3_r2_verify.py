"""F-010 slice S3, round 2 VERIFY: awkward cases around findings 1 to 7 of S3-findings-r1.md."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_s3_commands import Base, TestQuestionDuringBuild as _Q  # noqa: E402

KIT = Path(__file__).resolve().parents[1]


class Building(Base):
    building = _Q.building


del _Q


class TestItemIdEdges(Building):
    def orphans(self):
        return list((self.root / "questions").glob("Q-*.md"))

    def test_ac_009_item_ids_are_matched_exactly(self):
        fid = self.building()
        for bad in ("s2", "S02", "S3", "S1,S2", fid + ".1"):
            code, out = self.cmd("add-question", "--feature", fid, "--item", bad, "--title", "x")
            self.assertNotEqual(code, 0, repr(bad))
            self.assertNotIn("Traceback", out, repr(bad))
        self.assertEqual(self.orphans(), [])

    def test_ac_009_the_refusal_names_the_plans_items(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S9", "--title", "x")
        self.assertEqual(code, 1, out)
        self.assertIn("S1", out)
        self.assertIn("S2", out)

    def test_ac_009_item_before_a_plan_exists_is_refused(self):
        fid, _ = self.feature(stage="shaping")
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S1", "--title", "x")
        self.assertNotEqual(code, 0, out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.orphans(), [])

    def test_ac_009_design_md_example_uses_an_id_the_plan_accepts(self):
        text = (KIT / "DESIGN.md").read_text(encoding="utf-8")
        ids = re.findall(r"add-question --feature F-\d+ --item ([^\s`]+)", text)
        self.assertTrue(ids, "DESIGN.md has no add-question --item example")
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(stage="building")
        self.ok("plan", fid)
        path = self.root / "build" / fid / "plan.md"
        lines = "".join(f"- {i} Item - a thing\n" for i in ids)
        text = path.read_text(encoding="utf-8").replace("## Items\n", "## Items\n\n" + lines, 1)
        text = re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", text, flags=re.M)
        path.write_text(text, encoding="utf-8")
        self.ok("plan", fid, "--approve")
        for i in ids:
            code, out = self.cmd("add-question", "--feature", fid, "--item", i, "--title", "x")
            self.assertEqual(code, 0, f"{i}: {out}")

    def test_ac_009_skills_may_show_item_with_a_feature_item_id(self):
        """DESIGN.md allows `--item F-NNN.n` (a whole item or a split piece); the ids are the plan's (F-010 S4)."""
        for f in (KIT / "skills").glob("*/SKILL.md"):
            for i in re.findall(r"--item (F-\S+)", f.read_text(encoding="utf-8")):
                self.assertRegex(i, r"^F-(\d+|NNN)\.(\d+|n)[a-z]?\b", f"{f.name}: --item {i}")


class TestQuestionWithoutItemEdges(Building):
    def test_ac_009_two_questions_without_item_both_block_shipped_and_both_are_listed(self):
        fid = self.building()
        a = self.ok("add-question", "--feature", fid, "--title", "One?").splitlines()[0]
        b = self.ok("add-question", "--feature", fid, "--title", "Two?").splitlines()[0]
        self.assertNotEqual(a, b)
        code, out = self.cmd("stage", fid, "shipped")
        self.assertEqual(code, 1, out)
        self.assertIn(a, out)
        self.assertIn(b, out)
        text = (self.root / "checklists" / f"{fid}.md").read_text(encoding="utf-8")
        self.assertIn(f"({a})", text)
        self.assertIn(f"({b})", text)

    def test_ac_009_a_question_without_item_leaves_every_task_unpaused(self):
        fid = self.building()
        self.ok("add-question", "--feature", fid, "--title", "One?")
        for item in ("S1", "S2"):
            code, out = self.cmd("task", fid, "--item", item, "--role", "Tester")
            self.assertEqual(code, 0, out)
            self.assertNotIn("paused by", out)

    def test_ac_009_a_non_ascii_title_is_kept_in_question_and_checklist(self):
        fid = self.building()
        qid = self.ok("add-question", "--feature", fid, "--title", "Quelle échelle → 日本?").splitlines()[0]
        self.assertIn("échelle → 日本",
                      (self.root / "checklists" / f"{fid}.md").read_text(encoding="utf-8"))
        self.assertEqual(self.cmd("check")[0], 0)
        self.assertEqual(self.cmd("stage", fid, "shipped")[0], 1)
        self.assertTrue(qid)

    def test_ac_009_a_milestone_question_at_building_does_not_block_a_feature(self):
        fid = self.building()
        self.ok("add-question", "--milestone", "mvp", "--title", "Plain?")
        q = chef.Product(self.dir).items("Q")[0]
        self.assertEqual(q["Milestone"], "mvp")
        self.assertNotIn("Feature", q)


class TestShapingChecklistEdges(Base):
    def test_ac_004_an_empty_checklist_file_does_not_crash_and_blocks_shaping_like_a_missing_one(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid)
        code, out = self.cmd("stage", fid, "shaping")
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)
        self.assertIn(f"chef.py checklist {fid}", out)
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_a_checklist_file_that_is_a_folder_is_refused_without_a_traceback(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        (self.root / "checklists" / f"{fid}.md").mkdir()
        code, out = self.cmd("stage", fid, "shaping")
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_the_stage_refusal_is_the_same_twice(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.ok("checklist", fid)
        self.checklist(fid, "- [ ] Open (Q-001)")
        self.assertEqual(self.cmd("stage", fid, "shaping"), self.cmd("stage", fid, "shaping"))

    def test_ac_004_settling_a_complex_feature_without_a_checklist_file_is_refused(self):
        fid, _ = self.feature(size="complex", stage="shaping", screens="no")
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.stage(fid), "shaping")


class TestChecklistOutputEdges(Base):
    def test_ac_009_labels_stay_aligned_with_non_ascii_and_a_long_point(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ] " + "long " * 60 + "(Q-001)", "- [ ] été (Q-002)", "- [x] Done (D-001)")
        out = self.ok("checklist", fid)
        starts = {len(m.group(1)) for l in out.splitlines()[1:] if l.strip() for m in [re.match(r"(\S+\s+)\S", l)]}
        self.assertEqual(len(starts), 1, out)

    def test_ac_009_checklist_for_the_mvp_prints_the_same_labels(self):
        self.checklist("mvp", "- [ ] Open (Q-001)", "- [x] Done (D-001)")
        out = self.ok("checklist", "mvp")
        self.assertRegex(out, r"(?m)^OPEN\s")
        self.assertRegex(out, r"(?m)^PASS\s")
        self.assertNotRegex(out, r"(?m)^(DONE|SETTLED|TODO|\[)")


if __name__ == "__main__":
    unittest.main()
