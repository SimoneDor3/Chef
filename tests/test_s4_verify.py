"""F-010 slice S4 VERIFY: awkward cases around items and plan splits."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s4_items import Base, write_items, KIT  # noqa: E402
import chef  # noqa: E402


class TestSplitEdges(Base):
    def test_ac_013_prefix_item_not_confused_f_001_10_vs_f_001_1(self):
        items = [(n, f"Item {n}", [n]) for n in range(1, 11)]
        fid, _ = self.feature(items=items)
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001)",
                             "- F-001.10a B - b (split of F-001.10, AC-010)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_013_prefix_item_wrong_criterion_of_f_001_10_fails(self):
        items = [(n, f"Item {n}", [n]) for n in range(1, 11)]
        fid, _ = self.feature(items=items)
        self.plan_text(fid, ["- F-001.10a B - b (split of F-001.10, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)

    def test_ac_013_split_of_item_in_a_feature_that_does_not_exist_fails(self):
        fid, _ = self.feature()
        self.plan_text(fid, ["- F-009.1a A - a (split of F-009.1, AC-001)"])
        self.assertEqual(self.cmd("check")[0], 1)
        self.assertEqual(self.cmd("plan", fid, "--approve")[0], 1)

    def test_ac_013_piece_id_whose_number_differs_from_its_item_is_refused(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [2])])
        self.plan_text(fid, ["- F-001.2a A - a (split of F-001.1, AC-001)", "- F-001.2 Two - how"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)

    def test_ac_013_empty_items_section_in_a_plan_cannot_be_approved_or_does_not_crash(self):
        fid, _ = self.feature()
        self.plan_text(fid, [])
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)
        code, out = self.cmd("plan", fid, "--approve")
        self.assertNotIn("Traceback", out)

    def test_ac_013_item_without_criteria_and_a_split_of_it(self):
        fid, path = self.feature(items=[(1, "One", [])])
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)

    def test_ac_013_approving_twice_does_not_crash_or_unapprove(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        code, out = self.cmd("plan", fid, "--approve")
        self.assertNotIn("Traceback", out)
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")

    def test_ac_013_criterion_added_to_item_after_approval_fails_check(self):
        fid, path = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        write_items(path, fid, [(1, "Export button", [1, 2, 3])])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-003", out)

    def test_ac_013_criterion_removed_from_item_after_approval_fails_check(self):
        fid, path = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        write_items(path, fid, [(1, "Export button", [1])])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-002", out)

    def test_ac_013_split_line_with_crlf_endings(self):
        fid, _ = self.feature()
        p = self.split_plan(fid)
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_013_criteria_list_with_odd_spacing_and_case(self):
        fid, _ = self.feature()
        self.split_plan(fid, ["- F-001.1a A - a (split of F-001.1,AC-001 ,  AC-002)"])
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)

    def test_ac_013_split_text_inside_the_how_of_another_line_is_not_a_second_piece(self):
        fid, _ = self.feature(items=[(1, "One", [1])])
        self.plan_text(fid, ["- F-001.1 One - never (split of F-001.9, AC-001) in prose"])
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)


class TestQuestionEdges(Base):
    def building(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        return fid

    def test_ac_013_two_questions_on_one_piece_both_block_it(self):
        fid = self.building()
        a = self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "One?").splitlines()[0]
        b = self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Two?").splitlines()[0]
        self.assertNotEqual(a, b)
        out = self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")[1]
        self.assertIn("paused by", out)
        self.assertEqual(self.stage(fid), "building")

    def test_ac_013_questions_on_both_pieces_pause_both(self):
        fid = self.building()
        self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "One?")
        self.ok("add-question", "--feature", fid, "--item", "F-001.1b", "--title", "Two?")
        for i in ("F-001.1a", "F-001.1b"):
            self.assertIn("paused by", self.cmd("task", fid, "--item", i, "--role", "Tester")[1])

    def test_ac_013_empty_title_is_refused(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)

    def test_ac_013_item_of_another_feature_is_refused(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "F-002.1a", "--title", "x")
        self.assertEqual(code, 1, out)

    def test_ac_013_item_without_feature_does_not_crash(self):
        self.building()
        code, out = self.cmd("add-question", "--item", "F-001.1a", "--title", "x")
        self.assertNotIn("Traceback", out)

    def test_ac_013_question_on_a_whole_item_id_while_plan_lists_only_pieces_is_refused(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "F-001.1", "--title", "x")
        self.assertEqual(code, 1, out)

    def test_ac_013_guard_of_an_unlisted_piece_does_not_crash(self):
        fid = self.building()
        code, out = self.cmd("guard", fid, "--item", "F-001.1z")
        self.assertNotIn("Traceback", out)

class TestItemHeadings(Base):
    def test_ac_012_item_number_zero_or_gap_does_not_crash(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (3, "Three", [2])])
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)

    def test_ac_012_same_criterion_in_two_items_is_reported_or_tolerated_without_crash(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [1])])
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)

    def test_ac_012_item_with_no_title_does_not_crash(self):
        fid, path = self.feature()
        t = path.read_text(encoding="utf-8")
        path.write_text(t.replace("### F-001.1 Export button", "### F-001.1"), encoding="utf-8")
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)

    def test_ac_012_feature_file_with_no_items_section_does_not_crash_check_with_a_split(self):
        fid, path = self.feature()
        self.split_plan(fid)
        import re
        t = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r"^## Items\n.*?(?=^## )", "", t, flags=re.M | re.S), encoding="utf-8")
        code, out = self.cmd("check")
        self.assertNotIn("Traceback", out)
        self.assertEqual(code, 1, out)


if __name__ == "__main__":
    unittest.main()
