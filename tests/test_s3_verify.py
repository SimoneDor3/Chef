"""F-010 slice S3, VERIFY: awkward cases the criteria allow (empty, wrong, too much, twice, without access)."""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_chef import set_criteria, set_screens  # noqa: E402
from test_s3_commands import Base, TestQuestionDuringBuild  # noqa: E402


class Building(Base):
    building = TestQuestionDuringBuild.building


class TestQuestionItemEdges(Building):
    def test_ac_009_an_item_the_plan_does_not_have_is_refused(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S9", "--title", "Which columns?")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_009_an_empty_item_or_title_is_refused(self):
        fid = self.building()
        self.assertNotEqual(self.cmd("add-question", "--feature", fid, "--item", "", "--title", "x")[0], 0)
        self.assertNotEqual(self.cmd("add-question", "--feature", fid, "--title", "")[0], 0)
        self.assertNotEqual(self.cmd("add-question", "--feature", fid, "--title", "   ")[0], 0)

    def test_ac_009_an_unknown_feature_or_milestone_is_refused(self):
        self.assertNotEqual(self.cmd("add-question", "--feature", "F-099", "--title", "x")[0], 0)
        self.assertNotEqual(self.cmd("add-question", "--milestone", "later", "--title", "x")[0], 0)
        self.assertNotEqual(self.cmd("add-question", "--feature", "../mvp", "--title", "x")[0], 0)

    def test_ac_009_both_milestone_and_feature_is_refused(self):
        fid = self.building()
        self.assertNotEqual(self.cmd("add-question", "--feature", fid, "--milestone", "mvp", "--title", "x")[0], 0)

    def test_ac_009_the_same_question_twice_makes_two_questions_and_both_pause_the_item(self):
        fid = self.building()
        a = self.ok("add-question", "--feature", fid, "--item", "S2", "--title", "Which columns?").splitlines()[0]
        b = self.ok("add-question", "--feature", fid, "--item", "S2", "--title", "Which columns?").splitlines()[0]
        self.assertNotEqual(a, b)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_009_a_long_title_with_markup_is_kept_whole(self):
        fid = self.building()
        title = "Why " + "x" * 400 + " `y` # z?"
        qid = self.ok("add-question", "--feature", fid, "--title", title).splitlines()[0]
        text = next((self.root / "questions").glob(f"{qid}*.md")).read_text(encoding="utf-8")
        self.assertIn("x" * 400, text)
        self.assertEqual(self.cmd("check")[0], 0)


class TestStageEdges(Base):
    def test_ac_004_a_feature_without_a_checklist_file_is_not_blocked_by_missing_points(self):
        fid, _ = self.feature(size="small", stage="exploring", screens=None, criteria=False)
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 0, out)

    def test_ac_004_an_idea_cannot_jump_to_shaping(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.assertNotEqual(self.cmd("stage", fid, "shaping")[0], 0)
        self.assertEqual(self.stage(fid), "idea")

    def test_ac_004_an_unknown_stage_word_is_refused(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        for old in ("discovering", "scoped", "mapped", ""):
            self.assertNotEqual(self.cmd("stage", fid, old)[0], 0, repr(old))
        self.assertEqual(self.stage(fid), "idea")

    def test_ac_004_a_malformed_checklist_line_does_not_crash_the_refusal(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ]", "- [ ] ", "- [?] odd", "[ ] no dash", "- [ ] Real point (Q-001)")
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("Real point", out)

    def test_ac_005_a_feature_with_no_items_at_all_is_refused(self):
        fid, path = self.feature(screens="no", criteria=False)
        self.assertEqual(self.cmd("stage", fid, "settled")[0], 1)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_005_screens_case_and_spaces_do_not_crash(self):
        for value in ("No", " yes ", "YES"):
            fid, _ = self.feature(screens=value)
            code, out = self.cmd("stage", fid, "settled")
            self.assertIn(code, (0, 1), out)
            self.assertNotIn("Traceback", out)
            self.set_stage(fid, "shipped")

    def test_ac_005_settling_twice_is_refused_not_crashed(self):
        fid, _ = self.feature(screens="no")
        self.ok("stage", fid, "settled")
        code, out = self.cmd("stage", fid, "settled")
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.stage(fid), "settled")

    def test_ac_006_approving_a_settled_no_screens_feature_twice_stays_at_building(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(screens="no", stage="settled")
        self.ok("stage", fid, "building")
        code, out = self.cmd("stage", fid, "building")
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.stage(fid), "building")

    def test_ac_006_screens_changed_to_no_after_designing_started_keeps_the_stage(self):
        self.set_stage("mvp", "shipped")
        fid, path = self.feature(screens="yes", stage="designing")
        set_screens(path, "no")
        self.assertEqual(self.stage(fid), "designing")
        json.dumps(chef.dashboard_state(chef.Product(self.dir)))


class TestChecklistEdges(Base):
    def test_ac_009_checklist_twice_is_the_same(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("checklist", fid)
        b = self.ok("checklist", fid)
        c = self.ok("checklist", fid)
        self.assertEqual(b, c)

    def test_ac_009_checklist_for_a_dropped_or_unsafe_name_creates_no_file(self):
        for bad in ("../mvp", "mvp/..", "F-001/../x", "", "MVP", "F-1"):
            code, out = self.cmd("checklist", bad)
            self.assertNotEqual(code, 0, repr(bad))
        self.assertEqual([f.name for f in (self.root / "checklists").glob("*") if f.name != "README.md"], [])

    def test_ac_009_the_old_commands_and_flags_are_gone(self):
        for argv in (["map", "mvp"], ["gap", "x"], ["topic", "x"], ["add-topic", "x"], ["discover", "mvp"]):
            self.assertNotEqual(self.cmd(*argv)[0], 0, argv)

    def test_ac_009_a_hand_edited_checklist_with_crlf_lists_its_open_points(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.checklist(fid, "- [ ] Format (Q-001)")
        path = self.root / "checklists" / f"{fid}.md"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        out = self.ok("checklist", fid)
        self.assertRegex(out, r"(?m)^OPEN\s+.*Format")


class TestCommandsEdges(Base):
    def test_ac_019_mvp_is_the_only_milestone_in_stage(self):
        for bad in ("MVP", "release-1", "v1", "mvp "):
            self.assertNotEqual(self.cmd("stage", bad, "exploring")[0], 0, repr(bad))

    def test_ac_019_old_flags_are_refused_in_every_command_that_took_them(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        for argv in (["log", "x", "--item-id", "S1"], ["add-question", "--topic", "x", "--title", "t"],
                     ["add-question", "--title", "t", "--milestone", "mvp", "--topic", "x"]):
            self.assertNotEqual(self.cmd(*argv)[0], 0, argv)

    def test_ac_020_a_question_never_stores_item_or_topic_lines(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("add-question", "--feature", fid, "--title", "x")
        self.ok("add-question", "--milestone", "mvp", "--title", "y")
        for f in (self.root / "questions").glob("Q-*.md"):
            text = f.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?m)^\|\s*(Item|Topic)\s*\|", f.name)
            self.assertRegex(text, r"(?m)^\|\s*(Milestone|Feature)\s*\|")

    def test_ac_010_idea_skill_starts_exploring_only_on_a_yes(self):
        text = (Path(__file__).resolve().parents[1] / "skills" / "idea" / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?is)explore now.{0,400}\byes\b")
        self.assertNotIn("/chef:discover", text)

    def test_ac_008_the_discover_signpost_stays_a_few_lines(self):
        text = (Path(__file__).resolve().parents[1] / "skills" / "discover" / "SKILL.md").read_text(encoding="utf-8")
        self.assertLess(len(text.splitlines()), 40)
        self.assertIn("/chef:explore", text)


if __name__ == "__main__":
    unittest.main()
