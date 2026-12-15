"""F-010 slice S3, round 2: tests for findings 2 to 6 of product/build/F-010/reports/S3-findings-r1.md."""
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_s3_commands import Base, TestQuestionDuringBuild as _Q  # noqa: E402


class Building(Base):
    building = _Q.building


del _Q                                                       # keep the loader from running its tests twice


# Finding 2: a question raised at building without --item is a question found during the build
class TestQuestionWithoutItemDuringBuild(Building):
    def test_ac_009_a_question_without_item_at_building_is_blocking_and_on_the_checklist(self):
        fid = self.building()
        qid = self.ok("add-question", "--feature", fid, "--title", "Which columns?").splitlines()[0]
        q = next(i for i in chef.Product(self.dir).items("Q") if i["id"] == qid)
        self.assertEqual((q["Feature"], q["Blocking"], q["Status"]), (fid, "yes", "open"))
        self.assertIn(f"- [ ] Which columns? ({qid})", (self.root / "checklists" / f"{fid}.md").read_text(encoding="utf-8"))
        self.assertEqual(self.stage(fid), "building")
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_009_a_question_without_item_at_building_blocks_shipped_and_next_says_explore(self):
        fid = self.building()
        qid = self.ok("add-question", "--feature", fid, "--title", "Which columns?").splitlines()[0]
        code, out = self.cmd("stage", fid, "shipped")
        self.assertEqual(code, 1, out)
        self.assertIn(qid, out)                                  # the refusal names the open question
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], f"/chef:explore {fid}")

    def test_ac_009_a_question_without_item_before_building_stays_the_owners_plain_question(self):
        fid, _ = self.feature(stage="shaping")
        self.ok("add-question", "--feature", fid, "--title", "Which format?")
        q = chef.Product(self.dir).items("Q")[0]
        self.assertEqual(q["Blocking"], "no")


# Finding 3: a settled feature without screens, its building check failing, is not sent to design
class TestNoScreensNextMove(Base):
    def test_ac_006_a_settled_no_screens_feature_whose_building_check_fails_is_not_sent_to_design(self):
        self.set_stage("mvp", "building")                        # the MVP is not shipped: the check "the MVP is shipped" fails
        fid, _ = self.feature(screens="no", stage="settled")
        self.assertEqual(self.cmd("stage", fid, "building")[0], 1)
        state = chef.dashboard_state(chef.Product(self.dir))
        commands = [c["command"] for c in state["items"][fid]["checks"] if not c["ok"]]
        self.assertTrue(commands)
        for c in commands:
            self.assertNotIn("/chef:design", c)
            self.assertEqual(c, "/chef:build mvp")
        self.assertNotIn("/chef:design", chef.next_move(chef.Product(self.dir))[0])


# Finding 4: a complex feature needs its checklist file before shaping, as before settling
class TestShapingNeedsTheChecklist(Base):
    def test_ac_004_a_complex_feature_without_a_checklist_file_cannot_move_to_shaping(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.assertFalse((self.root / "checklists" / f"{fid}.md").exists())
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 1, out)
        self.assertIn(f"chef.py checklist {fid}", out)           # the refusal says what writes it
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_a_complex_feature_moves_to_shaping_once_the_checklist_is_written(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.ok("checklist", fid)
        self.checklist(fid, "- [x] Export format (D-001)")
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 0)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_004_a_small_feature_still_needs_no_checklist_file(self):
        fid, _ = self.feature(size="small", stage="exploring", screens=None, criteria=False)
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 0)


# Finding 5: add-question checks everything before it writes
class TestAddQuestionWritesNothingOnFailure(Building):
    def orphans(self):
        return list((self.root / "questions").glob("Q-*.md"))

    def test_ac_009_a_checklist_that_cannot_be_written_leaves_no_question(self):
        fid = self.building()
        path = self.root / "checklists" / f"{fid}.md"
        if path.exists():
            path.unlink()
        path.mkdir()                                              # a folder where the checklist file must go
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S1", "--title", "Which columns?")
        self.assertNotEqual(code, 0, out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.orphans(), [])

    def test_ac_009_an_unreadable_checklist_never_leaves_a_question_without_its_point(self):
        fid = self.building()
        self.ok("checklist", fid)
        path = self.root / "checklists" / f"{fid}.md"
        path.write_bytes(b"# Checklist\n\n## Points\n\n\xff\xfe\x80 not text\n")
        code, out = self.cmd("add-question", "--feature", fid, "--item", "S1", "--title", "Which columns?")
        self.assertNotIn("Traceback", out)
        for q in self.orphans():
            qid = re.match(r"Q-\d+", q.name).group(0)
            self.assertIn(qid, path.read_bytes().decode("utf-8", "replace"), f"{qid} has no checklist point")
        if code != 0:
            self.assertEqual(self.orphans(), [])

    def test_ac_009_a_refused_item_leaves_no_question_and_no_checklist_point(self):
        fid = self.building()
        self.ok("checklist", fid)
        path = self.root / "checklists" / f"{fid}.md"
        before = path.read_bytes()
        self.assertNotEqual(self.cmd("add-question", "--feature", fid, "--item", "S9", "--title", "Which columns?")[0], 0)
        self.assertEqual(self.orphans(), [])
        self.assertEqual(path.read_bytes(), before)

    def test_ac_009_every_question_has_its_checklist_point_after_a_refusal_and_a_success(self):
        fid = self.building()
        self.cmd("add-question", "--feature", fid, "--item", "S9", "--title", "Refused?")
        qid = self.ok("add-question", "--feature", fid, "--item", "S1", "--title", "Kept?").splitlines()[0]
        self.assertEqual([q.name[:5] for q in self.orphans()], [qid])
        self.assertIn(qid, (self.root / "checklists" / f"{fid}.md").read_text(encoding="utf-8"))


# Finding 6: checklist prints aligned labels, with the words stage uses
class TestChecklistLabels(Base):
    def lines(self, out):
        return [l for l in out.splitlines()[1:] if l.strip()]

    def test_ac_009_checklist_labels_are_aligned(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ] Open one (Q-001)", "- [ ] Open two (Q-002)", "- [x] Done one (D-001)")
        out = self.ok("checklist", fid)
        starts = set()
        for l in self.lines(out):
            m = re.match(r"(\S+\s+)\S", l)
            self.assertTrue(m, l)
            starts.add(len(m.group(1)))
        self.assertEqual(len(starts), 1, f"text starts in columns {sorted(starts)}:\n{out}")

    def test_ac_009_checklist_uses_the_words_stage_uses(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ] Open one (Q-001)")
        words = {l.split()[0] for l in self.lines(self.ok("checklist", fid))}
        refused = {l.split()[0] for l in self.cmd("stage", fid, "shaping")[1].splitlines()[1:]}
        self.assertIn("OPEN", words)
        self.assertIn("PASS", words)
        stage_words = refused | {"OPEN", "PASS"}
        self.assertLessEqual(words, stage_words, f"checklist words {words} not among stage words {stage_words}")

    def test_ac_009_checklist_with_every_point_settled_says_pass_and_no_open(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [-] Scheduling (later: F-002)")
        out = self.ok("checklist", fid)
        self.assertNotRegex(out, r"(?m)^OPEN")
        self.assertRegex(out, r"(?m)^PASS\s")


if __name__ == "__main__":
    unittest.main()
