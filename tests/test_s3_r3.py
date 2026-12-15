"""F-010 slice S3, round 3: tests for findings 1 to 7 of product/build/F-010/reports/S3-findings-r2.md."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_chef import write_plan  # noqa: E402
from test_s3_commands import Base, TestQuestionDuringBuild as _Q  # noqa: E402


class Building(Base):
    building = _Q.building

    def questions(self):
        return list((self.root / "questions").glob("Q-*.md"))


del _Q


# Finding 1: a question on an MVP-labelled feature counts for the MVP's build while the MVP is at building
class TestMvpFeatureQuestionCountsForTheMvpBuild(Base):
    def setup_mvp(self, stage="building", plan=True):
        """The MVP at `stage`; F-001 labelled MVP with no stage of its own."""
        self.set_stage("mvp", stage)
        if plan:
            write_plan(self.cmd, self.root, "mvp")
        return self.ok("add-feature", "--title", "Export", "--label", "MVP", "--goal", "People export.", "--size", "small")

    def question(self, qid):
        return next(i for i in chef.Product(self.dir).items("Q") if i["id"] == qid)

    def test_ac_009_a_question_on_an_mvp_feature_while_the_mvp_builds_is_blocking_and_found_during_build(self):
        fid = self.setup_mvp(plan=False)
        qid = self.ok("add-question", "--feature", fid, "--title", "Which format?").splitlines()[0]
        q = self.question(qid)
        self.assertEqual((q["Feature"], q["Blocking"], q["Status"]), (fid, "yes", "open"))
        self.assertIn("Found in", q)

    def test_ac_009_such_a_question_is_a_point_on_the_mvp_checklist(self):
        fid = self.setup_mvp(plan=False)
        qid = self.ok("add-question", "--feature", fid, "--title", "Which format?").splitlines()[0]
        path = self.root / "checklists" / "mvp.md"
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        self.assertIn(f"- [ ] Which format? ({qid})", text)

    def test_ac_009_such_a_question_blocks_the_mvp_from_shipping_until_it_is_decided(self):
        fid = self.setup_mvp(plan=False)
        qid = self.ok("add-question", "--feature", fid, "--title", "Which format?").splitlines()[0]
        code, out = self.cmd("stage", "mvp", "shipped")
        self.assertEqual(code, 1, out)
        self.assertIn(qid, out)

    def test_ac_009_such_a_question_with_an_item_the_plan_lists_pauses_that_item_of_the_mvp_build(self):
        fid = self.setup_mvp()
        qid = self.ok("add-question", "--feature", fid, "--item", "S1", "--title", "Which format?").splitlines()[0]
        q = self.question(qid)
        self.assertEqual((q["Feature"], q["Blocking"]), (fid, "yes"))
        self.assertIn("paused by", self.cmd("task", "mvp", "--item", "S1", "--role", "Tester")[1])
        code, out = self.cmd("task", "mvp", "--item", "S2", "--role", "Tester")
        self.assertEqual(code, 0, out)
        self.assertNotIn("paused by", out)
        self.assertIn(f"({qid})", (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8"))

    def test_ac_009_such_a_question_with_an_item_the_plan_does_not_list_is_refused(self):
        fid = self.setup_mvp()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S9", "--title", "Which format?")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def plain_at(self, stage):
        fid = self.setup_mvp(stage=stage, plan=False)
        qid = self.ok("add-question", "--feature", fid, "--title", f"Which format at {stage}?").splitlines()[0]
        q = self.question(qid)
        self.assertEqual(q["Blocking"], "no")
        self.assertNotIn("Found in", q)
        path = self.root / "checklists" / "mvp.md"
        self.assertNotIn(qid, path.read_text(encoding="utf-8") if path.exists() else "")

    def test_ac_009_while_the_mvp_is_exploring_the_question_stays_plain(self):
        self.plain_at("exploring")

    def test_ac_009_while_the_mvp_is_shaping_the_question_stays_plain(self):
        self.plain_at("shaping")

    def test_ac_009_once_the_mvp_is_shipped_the_question_stays_plain(self):
        self.plain_at("shipped")

    def test_ac_009_while_the_mvp_is_not_at_building_an_item_is_refused(self):
        fid = self.setup_mvp(stage="shaping", plan=False)
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S1", "--title", "Which format?")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)



# Finding 2: --item is only for a running build
class TestItemOnlyForARunningBuild(Building):
    def refused(self, *argv):
        code, out = self.cmd("add-question", *argv)
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertRegex(out, r"(?i)plan|building", "the refusal says why")
        self.assertEqual(self.questions(), [])
        return out

    def test_ac_009_a_feature_at_settled_refuses_an_item(self):
        fid, _ = self.feature(stage="settled")
        self.refused("--feature", fid, "--item", "S1", "--title", "Which columns?")

    def test_ac_009_a_feature_at_building_without_a_plan_refuses_an_item(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(stage="building")
        self.refused("--feature", fid, "--item", "S1", "--title", "Which columns?")

    def test_ac_009_a_feature_at_building_refuses_an_item_its_plan_does_not_list(self):
        fid = self.building()
        self.refused("--feature", fid, "--item", "S7", "--title", "Which columns?")

    def test_ac_009_a_shipped_feature_refuses_an_item_its_plan_lists(self):
        fid = self.building()
        self.set_stage(fid, "shipped")
        self.refused("--feature", fid, "--item", "S1", "--title", "Which columns?")

    def test_ac_009_the_mvp_at_building_without_a_plan_refuses_an_item(self):
        self.set_stage("mvp", "building")
        self.refused("--milestone", "mvp", "--item", "S1", "--title", "Which columns?")

    def test_ac_009_the_mvp_not_at_building_refuses_an_item_even_with_a_plan(self):
        self.set_stage("mvp", "building")
        write_plan(self.cmd, self.root, "mvp")
        self.set_stage("mvp", "shipped")
        self.refused("--milestone", "mvp", "--item", "S1", "--title", "Which columns?")

    def test_ac_009_the_mvp_at_building_takes_an_item_its_plan_lists(self):
        self.set_stage("mvp", "building")
        write_plan(self.cmd, self.root, "mvp")
        out = self.ok("add-question", "--milestone", "mvp", "--item", "S2", "--title", "Which columns?")
        q = chef.Product(self.dir).items("Q")[0]
        self.assertEqual((q["Milestone"], q["Blocking"]), ("mvp", "yes"))
        self.assertTrue(out)

    def test_ac_009_the_mvp_at_building_refuses_an_item_its_plan_does_not_list(self):
        self.set_stage("mvp", "building")
        write_plan(self.cmd, self.root, "mvp")
        self.assertEqual(self.cmd("add-question", "--milestone", "mvp", "--item", "S9", "--title", "x")[0], 1)
        self.assertEqual(self.questions(), [])

    def test_ac_009_a_refused_item_leaves_the_checklist_unwritten(self):
        fid, _ = self.feature(stage="settled")
        self.refused("--feature", fid, "--item", "S1", "--title", "Which columns?")
        self.assertFalse((self.root / "checklists" / f"{fid}.md").exists())


# Finding 3: a complex feature whose checklist lists no points cannot move to shaping
class TestEmptyChecklistBlocksShaping(Base):
    def complex(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        return fid

    def test_ac_004_an_empty_checklist_is_refused_like_a_missing_file(self):
        fid = self.complex()
        missing_code, missing = self.cmd("stage", fid, "shaping")
        self.checklist(fid)
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual((code, missing_code), (1, 1), out)
        self.assertIn(f"chef.py checklist {fid}", out)
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_a_checklist_written_by_the_command_but_not_filled_is_refused(self):
        fid = self.complex()
        self.ok("checklist", fid)
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_stage_view_shows_the_empty_checklist_as_open_with_what_writes_it(self):
        fid = self.complex()
        self.checklist(fid)
        out = self.ok("stage", fid)
        self.assertRegex(out, rf"(?m)^(OPEN|MISSING)\s.*chef\.py checklist {fid}")
        self.assertIn("exploring", out.splitlines()[0])

    def test_ac_004_next_sends_an_empty_checklist_to_explore(self):
        self.set_stage("mvp", "shipped")
        fid = self.complex()
        self.checklist(fid)
        move, why = chef.next_move(chef.Product(self.dir))
        self.assertEqual(move, f"/chef:explore {fid}")
        self.assertRegex(why, rf"checklists/{fid}\.md|chef\.py checklist {fid}")

    def test_ac_004_next_and_stage_name_the_same_missing_thing_for_an_empty_and_a_missing_file(self):
        self.set_stage("mvp", "shipped")
        fid = self.complex()
        absent = chef.next_move(chef.Product(self.dir))
        self.checklist(fid)
        self.assertEqual(chef.next_move(chef.Product(self.dir)), absent)

    def test_ac_004_one_point_is_enough_to_move_on(self):
        fid = self.complex()
        self.checklist(fid, "- [x] Export format (D-001)")
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 0)

    def test_ac_004_a_checklist_of_only_blank_lines_and_comments_counts_as_no_points(self):
        fid = self.complex()
        self.checklist(fid, "", "   ", "Some prose, not a point.")
        code, out = self.cmd("stage", fid, "shaping")
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)

    def test_ac_004_a_small_feature_is_still_not_asked_for_points(self):
        fid, _ = self.feature(size="small", stage="exploring", screens=None, criteria=False)
        self.checklist(fid)
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 0)


# Finding 4: an unreadable checklist path gives a plain message
class TestUnreadableChecklist(Base):
    def test_ac_004_a_folder_in_place_of_the_checklist_is_refused_by_stage_and_next_and_checklist(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        (self.root / "checklists" / f"{fid}.md").mkdir()
        for argv in (("stage", fid, "shaping"), ("stage", fid), ("checklist", fid), ("next",), ("check",)):
            code, out = self.cmd(*argv)
            self.assertNotIn("Traceback", out, argv)
            self.assertNotIn("IsADirectoryError", out, argv)
            self.assertNotIn("PermissionError", out, argv)

    def test_ac_004_the_mvp_checklist_as_a_folder_is_refused_without_a_traceback(self):
        self.set_stage("mvp", "exploring")
        (self.root / "checklists").mkdir(exist_ok=True)
        (self.root / "checklists" / "mvp.md").mkdir()
        for argv in (("stage", "mvp", "shaping"), ("checklist", "mvp")):
            code, out = self.cmd(*argv)
            self.assertNotIn("Traceback", out, argv)
            self.assertNotEqual(code, 0, argv)
        self.assertEqual(self.stage("mvp"), "exploring")


# Finding 5: --item takes the plan's ids, never a feature or the MVP
class TestItemIsNotAnItemId(Building):
    def test_ac_019_log_refuses_a_feature_or_mvp_as_item_and_says_what_to_use(self):
        fid = self.building()
        for bad, use in ((fid, "--feature"), ("mvp", "--milestone"), ("F-010", "--feature")):
            code, out = self.cmd("log", "x", "--kind", "build", "--feature", fid, "--item", bad)
            self.assertEqual(code, 1, f"{bad}: {out}")
            self.assertNotIn("Traceback", out)
            self.assertIn("--feature", out, bad)
            self.assertIn("--milestone", out, bad)

    def test_ac_019_task_refuses_a_feature_or_mvp_as_item_and_says_what_to_use(self):
        fid = self.building()
        for bad in (fid, "mvp", "F-010"):
            code, out = self.cmd("task", fid, "--item", bad, "--role", "Tester")
            self.assertEqual(code, 1, f"{bad}: {out}")
            self.assertNotIn("Traceback", out)
            self.assertIn("--feature", out, bad)
            self.assertIn("--milestone", out, bad)

    def test_ac_019_task_for_the_mvp_refuses_an_item_that_names_the_mvp_or_a_feature(self):
        self.set_stage("mvp", "building")
        write_plan(self.cmd, self.root, "mvp")
        for bad in ("mvp", "F-001"):
            code, out = self.cmd("task", "mvp", "--item", bad, "--role", "Tester")
            self.assertEqual(code, 1, f"{bad}: {out}")
            self.assertIn("--milestone", out, bad)

    def test_ac_019_lesson_has_no_item_and_refuses_one(self):
        fid = self.building()
        for bad in (fid, "mvp"):
            code, out = self.cmd("lesson", "Ask early.", "--feature", fid, "--item", bad)
            self.assertNotEqual(code, 0, f"{bad}: {out}")
            self.assertNotIn("Traceback", out)             # argparse's own message goes to stderr: only the exit is seen

    def test_ac_019_log_item_of_the_plan_still_works_and_writes_no_event_when_refused(self):
        fid = self.building()
        self.ok("log", "Tests", "--kind", "build", "--feature", fid, "--phase", "TESTS", "--item", "S1")
        before = (self.root / "log.jsonl").read_bytes() if (self.root / "log.jsonl").exists() else b""
        self.cmd("log", "x", "--kind", "build", "--feature", fid, "--item", "mvp")
        after = (self.root / "log.jsonl").read_bytes() if (self.root / "log.jsonl").exists() else b""
        self.assertEqual(before, after)


# Finding 6: a bare ### line never swallows the next line
class TestBareHeading(unittest.TestCase):
    def text(self, items):
        return f"# F\n\n| Field | Value |\n|---|---|\n| Goal | g |\n\n## Items\n\n{items}\n\n## Decisions\n\nnone\n"

    REAL = "- **AC-001** Given a user, when they act, then it works."
    OTHER = "- **AC-002** Given a user, when they leave, then it ends."

    def test_ac_016_a_bare_heading_followed_by_a_criterion_keeps_the_criterion(self):
        self.assertTrue(chef.has_criteria(self.text(f"###\n{self.REAL}")))

    def test_ac_016_a_bare_heading_between_two_items_keeps_its_criterion(self):
        self.assertTrue(chef.has_criteria(self.text(f"### F-001.1 A\n{self.REAL}\n###\n{self.OTHER}")))

    def test_ac_016_a_bare_heading_with_no_criterion_is_an_item_without_criteria(self):
        self.assertFalse(chef.has_criteria(self.text(f"### F-001.1 A\n{self.REAL}\n###\n\n")))

    def test_ac_016_a_bare_heading_with_trailing_spaces_keeps_the_next_line(self):
        self.assertTrue(chef.has_criteria(self.text(f"###   \n{self.REAL}")))

    def test_ac_016_a_bare_heading_before_a_placeholder_criterion_is_still_not_real(self):
        self.assertFalse(chef.has_criteria(self.text("###\n- **AC-001** Given ..., when ..., then ....")))

    def test_ac_016_a_titled_heading_still_splits_items(self):
        self.assertFalse(chef.has_criteria(self.text(f"### F-001.1 A\n{self.REAL}\n### F-001.2 B\nno criterion here")))
        self.assertTrue(chef.has_criteria(self.text(f"### F-001.1 A\n{self.REAL}\n### F-001.2 B\n{self.OTHER}")))


# Finding 7: checklist prints OPEN and PASS spaced as stage prints them
class TestChecklistSpacing(Base):
    def feature_with_points(self, *points):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, *points)
        return fid

    @staticmethod
    def text_column(line):
        m = re.match(r"(\S+\s+)\S", line)
        return len(m.group(1)) if m else None

    def test_ac_009_checklist_spaces_labels_as_stage_does(self):
        fid = self.feature_with_points("- [ ] Open one (Q-001)", "- [x] Done one (D-001)")
        stage_cols = {self.text_column(l) for l in self.ok("stage", fid).splitlines()[1:] if re.match(r"(OPEN|PASS)\s", l)}
        out = self.ok("checklist", fid)
        check_cols = {self.text_column(l) for l in out.splitlines()[1:] if l.strip()}
        self.assertEqual(len(stage_cols), 1, stage_cols)
        self.assertEqual(check_cols, stage_cols, out)

    def test_ac_009_checklist_labels_are_exactly_open_or_pass_with_three_spaces(self):
        fid = self.feature_with_points("- [ ] Open one (Q-001)", "- [x] Done one (D-001)")
        for l in self.ok("checklist", fid).splitlines()[1:]:
            if l.strip():
                self.assertRegex(l, r"^(OPEN|PASS) {3}\S", l)

    def test_ac_009_an_empty_checklist_says_open_not_missing(self):
        fid = self.feature_with_points()
        out = self.ok("checklist", fid)
        self.assertNotIn("MISSING", out)
        self.assertRegex(out, r"(?m)^OPEN {3}\S.*none yet")

    def test_ac_009_the_mvp_checklist_uses_the_same_spacing(self):
        self.checklist("mvp", "- [ ] Open (Q-001)", "- [x] Done (D-001)")
        for l in self.ok("checklist", "mvp").splitlines()[1:]:
            if l.strip():
                self.assertRegex(l, r"^(OPEN|PASS) {3}\S", l)


if __name__ == "__main__":
    unittest.main()
