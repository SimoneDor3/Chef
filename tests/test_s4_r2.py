"""F-010 slice S4 round 2: tests for the findings of the first check (findings 1 to 4)."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s4_items import Base  # noqa: E402


class Approved(Base):
    def approved(self, items=((1, "Export button", [1, 2]),), lines=None):
        self.set_stage("mvp", "shipped")
        fid, path = self.feature(items=list(items))
        plan = self.split_plan(fid, lines)
        self.ok("plan", fid, "--approve")
        return fid, plan

    def edit(self, plan, old, new):
        t = plan.read_text(encoding="utf-8")
        self.assertIn(old, t)
        plan.write_text(t.replace(old, new), encoding="utf-8")

    def assert_open(self, fid):
        out = self.ok("plan", fid)
        self.assertIn("split changed since", out)
        code, tout = self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")
        self.assertEqual(code, 1, tout)


# ---------------------------------------------------------------- finding 1: a changed split needs a new yes
class TestSplitChangedAfterYes(Approved):
    def test_ac_013_a_piece_added_after_the_yes_opens_the_approval(self):
        fid, plan = self.approved(items=[(1, "One", [1, 2]), (2, "Two", [3])],
                                  lines=["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)", "- F-001.2 Two - how"])
        self.edit(plan, "- F-001.2 Two - how", "- F-001.2a T1 - x (split of F-001.2, AC-003)")
        self.assert_open(fid)

    def test_ac_013_a_criterion_moved_between_pieces_opens_the_approval(self):
        fid, plan = self.approved(items=[(1, "One", [1, 2, 3])], lines=[
            "- F-001.1a A - a (split of F-001.1, AC-001, AC-002)", "- F-001.1b B - b (split of F-001.1, AC-003)"])
        self.edit(plan, "(split of F-001.1, AC-001, AC-002)", "(split of F-001.1, AC-001)")
        self.edit(plan, "(split of F-001.1, AC-003)", "(split of F-001.1, AC-002, AC-003)")
        self.assertEqual(self.cmd("check")[0], 0)
        self.assert_open(fid)

    def test_ac_013_a_piece_removed_after_the_yes_opens_the_approval(self):
        fid, plan = self.approved()
        self.edit(plan, "- F-001.1b Export button, part two - the menu (split of F-001.1, AC-002)\n", "")
        self.edit(plan, "(split of F-001.1, AC-001)", "(split of F-001.1, AC-001, AC-002)")
        self.assert_open(fid)

    def test_ac_013_a_piece_renamed_by_id_opens_the_approval(self):
        fid, plan = self.approved()
        self.edit(plan, "F-001.1b ", "F-001.1c ")
        self.assert_open(fid)

    def test_ac_013_a_whole_item_turned_into_a_split_opens_the_approval(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        plan = self.plan_text(fid, ["- F-001.1 Export button - how"])
        self.ok("plan", fid, "--approve")
        self.edit(plan, "- F-001.1 Export button - how", "- F-001.1a A - a (split of F-001.1, AC-001, AC-002)")
        self.assert_open(fid)

    def test_ac_013_approve_again_approves_the_new_split_and_tasks_run(self):
        fid, plan = self.approved()
        self.edit(plan, "F-001.1b ", "F-001.1c ")
        self.assert_open(fid)
        self.ok("plan", fid, "--approve")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")
        self.ok("task", fid, "--item", "F-001.1c", "--role", "Tester")

    def test_ac_013_guard_a_title_change_needs_no_new_yes(self):
        fid, plan = self.approved()
        self.edit(plan, "Export button, part one", "A better title")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")

    def test_ac_013_guard_a_how_text_change_needs_no_new_yes(self):
        fid, plan = self.approved()
        self.edit(plan, "- the file (split", "- another way (split")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")

    def test_ac_013_guard_an_order_change_needs_no_new_yes(self):
        fid, plan = self.approved()
        a = "- F-001.1a Export button, part one - the file (split of F-001.1, AC-001)"
        b = "- F-001.1b Export button, part two - the menu (split of F-001.1, AC-002)"
        self.edit(plan, a + "\n" + b, b + "\n" + a)
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1b", "--role", "Tester")

    def test_ac_013_guard_the_order_of_criteria_within_a_piece_needs_no_new_yes(self):
        fid, plan = self.approved(lines=["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)"])
        self.edit(plan, "AC-001, AC-002", "AC-002, AC-001")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")

    def test_ac_013_guard_a_plan_without_a_split_stays_approved(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        self.plan_text(fid, ["- S1 First - a", "- S2 Second - b"])
        self.ok("plan", fid, "--approve")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "S1", "--role", "Tester")

    def test_ac_013_guard_an_old_approval_record_with_only_date_and_crew_stays_approved(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        self.plan_text(fid, ["- F-001.1 Export button - how"])
        self.ok("plan", fid, "--approve")
        meta = json.loads((self.root / "product.json").read_text(encoding="utf-8"))
        rec = meta["plans"][fid]
        meta["plans"][fid] = {"date": rec["date"], "crew": rec["crew"]}
        (self.root / "product.json").write_text(json.dumps(meta), encoding="utf-8")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1", "--role", "Tester")

    def test_ac_013_guard_an_unchanged_split_stays_approved(self):
        fid, _ = self.approved()
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")


# ---------------------------------------------------------------- finding 2: a question on the item pauses its pieces
class TestQuestionOnTheItem(Base):
    """A question opened on F-001.1 while the plan lists it whole; the item is split afterwards."""
    def whole_then_split(self, items=((1, "Export button", [1, 2]),), whole=("- F-001.1 Export button - how",),
                         split=("- F-001.1a A - a (split of F-001.1, AC-001)", "- F-001.1b B - b (split of F-001.1, AC-002)")):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(items=list(items))
        plan = self.plan_text(fid, list(whole))
        self.ok("plan", fid, "--approve")
        qid = self.ok("add-question", "--feature", fid, "--item", "F-001.1", "--title", "Zip it?").splitlines()[0]
        self.plan_text_again(plan, whole, split)
        self.ok("plan", fid, "--approve")
        return fid, qid

    def plan_text_again(self, plan, whole, split):
        t = plan.read_text(encoding="utf-8")
        for w in whole:
            self.assertIn(w, t)
        t = t.replace("\n".join(whole), "\n".join(split))
        plan.write_text(t, encoding="utf-8")

    def test_ac_013_a_question_on_the_item_pauses_its_pieces_after_the_split(self):
        fid, qid = self.whole_then_split()
        for piece in ("F-001.1a", "F-001.1b"):
            out = self.cmd("task", fid, "--item", piece, "--role", "Tester")[1]
            self.assertIn("paused by", out)
            self.assertIn(qid, out)

    def test_ac_013_a_question_on_the_item_leaves_other_items_going(self):
        fid, qid = self.whole_then_split(
            items=[(1, "One", [1, 2]), (2, "Two", [3])],
            whole=("- F-001.1 One - how", "- F-001.2 Two - how"),
            split=("- F-001.1a A - a (split of F-001.1, AC-001)", "- F-001.1b B - b (split of F-001.1, AC-002)\n- F-001.2 Two - how"))
        code, out = self.cmd("task", fid, "--item", "F-001.2", "--role", "Tester")
        self.assertEqual(code, 0, out)
        self.assertNotIn("paused by", out)

    def test_ac_013_guard_a_question_on_one_piece_still_pauses_only_it(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Zip it?")
        self.assertNotIn("paused by", self.ok("task", fid, "--item", "F-001.1b", "--role", "Tester"))


# ---------------------------------------------------------------- finding 3: a capital piece letter is a wrong id
class TestCapitalPieceLetter(Base):
    def test_ac_013_a_capital_letter_piece_id_fails_check_as_a_wrong_piece_id(self):
        fid, _ = self.feature(items=[(1, "One", [1])])
        self.plan_text(fid, ["- F-001.1A Title - how (split of F-001.1, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1A", out)

    def test_ac_013_a_capital_letter_piece_without_a_split_note_fails_check_as_a_wrong_piece_id(self):
        fid, _ = self.feature(items=[(1, "One", [1])])
        self.plan_text(fid, ["- F-001.1A Title - how"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1A", out)

    def test_ac_013_a_capital_letter_piece_refuses_the_approval(self):
        fid, _ = self.feature(items=[(1, "One", [1])])
        self.plan_text(fid, ["- F-001.1A Title - how (split of F-001.1, AC-001)"])
        self.assertEqual(self.cmd("plan", fid, "--approve")[0], 1)

    def test_ac_013_guard_a_small_letter_piece_passes(self):
        fid, _ = self.feature(items=[(1, "One", [1])])
        self.plan_text(fid, ["- F-001.1a Title - how (split of F-001.1, AC-001)"])
        self.assertEqual(self.cmd("check")[0], 0)


# ---------------------------------------------------------------- finding 4: an item whole and split
class TestWholeAndSplit(Base):
    LINES = ["- F-001.1 Export button - whole", "- F-001.1a A - a (split of F-001.1, AC-001)",
             "- F-001.1b B - b (split of F-001.1, AC-002)"]

    def test_ac_013_an_item_listed_whole_and_split_fails_check_naming_the_item(self):
        fid, _ = self.feature()
        self.plan_text(fid, self.LINES)
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1", out)

    def test_ac_013_an_item_listed_whole_and_split_refuses_the_approval(self):
        fid, _ = self.feature()
        self.plan_text(fid, self.LINES)
        code, out = self.cmd("plan", fid, "--approve")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1", out)
        self.assertEqual(self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")[0], 1)

    def test_ac_013_the_whole_line_after_the_pieces_fails_too(self):
        fid, _ = self.feature()
        self.plan_text(fid, [self.LINES[1], self.LINES[2], self.LINES[0]])
        self.assertEqual(self.cmd("check")[0], 1)

    def test_ac_013_guard_one_item_whole_and_another_split_passes(self):
        fid, _ = self.feature(items=[(1, "One", [1, 2]), (2, "Two", [3])])
        self.plan_text(fid, [self.LINES[1].replace("AC-001", "AC-001, AC-002"), "- F-001.2 Two - how"])
        self.assertEqual(self.cmd("check")[0], 0)


# ---------------------------------------------------------------- round 2 verify: awkward cases
class TestR2Edges(Approved):
    def test_ac_013_a_change_put_back_closes_the_open_approval(self):
        fid, plan = self.approved()
        self.edit(plan, "F-001.1b ", "F-001.1c ")
        self.assertIn("split changed since", self.ok("plan", fid))
        self.edit(plan, "F-001.1c ", "F-001.1b ")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")

    def test_ac_013_approving_twice_keeps_the_approval(self):
        fid, plan = self.approved()
        self.edit(plan, "F-001.1b ", "F-001.1c ")
        self.ok("plan", fid, "--approve")
        self.ok("plan", fid, "--approve")
        self.assertNotIn("split changed since", self.ok("plan", fid))
        self.ok("task", fid, "--item", "F-001.1c", "--role", "Tester")

    def test_ac_013_a_changed_split_refuses_every_piece(self):
        fid, plan = self.approved()
        self.edit(plan, "F-001.1b ", "F-001.1c ")
        for piece in ("F-001.1a", "F-001.1c"):
            self.assertEqual(self.cmd("task", fid, "--item", piece, "--role", "Tester")[0], 1, piece)

    def test_ac_013_a_capital_letter_piece_fails_check_even_next_to_valid_pieces(self):
        fid, _ = self.feature(items=[(1, "One", [1, 2])])
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)", "- F-001.1B B - b"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1B", out)

    def test_ac_013_guard_a_piece_without_a_question_is_not_paused(self):
        fid, _ = self.approved()
        self.assertNotIn("paused by", self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester"))


if __name__ == "__main__":
    unittest.main()
