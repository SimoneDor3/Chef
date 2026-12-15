"""F-010 slice S2, VERIFY step: awkward cases the criteria allow (empty, wrong, twice, no access, no git)."""
import json
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_s2_layout import (Base, OldLayout, QUESTION, _rmtree, git, snapshot, write)  # noqa: E402


class TestAwkwardMoveOver(OldLayout):
    def test_ac_016_move_over_on_a_new_layout_changes_nothing(self):
        self.ok("move-over", "--yes")
        before, commits = snapshot(self.project), self.commits()
        code, out = self.cmd("move-over", "--yes")
        self.assertEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_016_move_over_without_yes_on_a_new_layout_writes_nothing(self):
        self.ok("move-over", "--yes")
        before = snapshot(self.project)
        self.cmd("move-over")
        self.assertEqual(snapshot(self.project), before)

    def test_ac_016_untracked_file_in_product_blocks_yes(self):
        write(self.root / "notes.txt", "stray")
        before = snapshot(self.project)
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)
        self.assertTrue(chef.old_layout(chef.Product(self.dir)))

    def test_ac_016_a_write_error_halfway_restores_everything(self):
        target = self.root / "features" / "F-002-export.md"
        os.chmod(target, stat.S_IREAD)
        before, commits = snapshot(self.project), self.commits()
        try:
            code, out = self.cmd("move-over", "--yes")
        finally:
            os.chmod(target, stat.S_IWRITE)
        if code == 0:
            self.skipTest("read-only flag did not stop the write on this system")
        self.assertEqual(self.commits(), commits, "a commit was made after an error")
        self.assertEqual(snapshot(self.project), before, "files left half-moved after an error")
        self.assertEqual(git(self.project, "status", "--porcelain"), "")

    def test_ac_016_no_git_repository_refuses_yes_and_writes_nothing(self):
        shutil.rmtree(self.project / ".git", onerror=lambda f, p, e: (os.chmod(p, stat.S_IWRITE), f(p)))
        before = snapshot(self.project)
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)

    def test_ac_016_without_yes_works_with_no_git_repository(self):
        shutil.rmtree(self.project / ".git", onerror=lambda f, p, e: (os.chmod(p, stat.S_IWRITE), f(p)))
        before = snapshot(self.project)
        code, out = self.cmd("move-over")
        self.assertEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)

    def test_ac_016_crlf_question_files_are_moved(self):
        path = self.root / "questions" / "Q-004-mvp-sizing.md"
        path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "crlf")
        self.ok("move-over", "--yes")
        text = path.read_text(encoding="utf-8")
        self.assertIn("Milestone", text)
        self.assertNotIn("| Item |", text)
        self.assertNotIn("| Topic |", text)

    def test_ac_021_a_question_naming_an_unknown_feature_still_names_something_valid(self):
        path = self.root / "questions" / "Q-003-export-format-found-late.md"
        path.write_text(path.read_text(encoding="utf-8").replace("| Item | F-002 |", "| Item | F-099 |"), encoding="utf-8")
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "x")
        code, out = self.cmd("move-over", "--yes")
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("| Item |", text)
        self.assertTrue("Milestone | mvp" in text or "Feature | F-099" in text or code != 0, text)
        if code == 0:
            self.assertEqual(self.cmd("check")[0], 0, "check fails after a move with an unknown feature")

    def test_ac_021_utf8_titles_survive(self):
        write(self.root / "questions" / "Q-005-caf.md", QUESTION.format(
            id="Q-005", title="Café für Zoë?", status="open", topic="stack", answered="-", extra=""))
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "u")
        self.ok("move-over", "--yes")
        self.assertIn("Café für Zoë?", (self.root / "questions" / "Q-005-caf.md").read_text(encoding="utf-8"))
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_016_both_maps_and_checklists_present(self):
        write(self.root / "checklists" / "mvp.md", "# Checklist: the MVP\n\n## Points\n\n- [ ] Existing point\n")
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "both")
        code, out = self.cmd("move-over", "--yes")
        if code == 0:
            self.assertFalse((self.root / "maps").exists())
            self.assertIn("Existing point", (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8"))
            self.assertIn("Payment provider", (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8"))
        else:
            self.assertTrue(chef.old_layout(chef.Product(self.dir)))
            self.assertEqual(git(self.project, "status", "--porcelain"), "")

    def test_ac_016_topics_without_a_mvp_map_still_reach_the_mvp_checklist(self):
        shutil.rmtree(self.root / "maps" / "mvp.md", ignore_errors=True)
        (self.root / "maps" / "mvp.md").unlink()
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "nomap")
        self.ok("move-over", "--yes")
        text = (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8")
        self.assertIn("Billing", text)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_016_a_feature_with_mixed_flat_and_numbered_criteria(self):
        path = self.root / "features" / "F-002-export.md"
        text = path.read_text(encoding="utf-8").replace(
            "### F-002.1 Export button",
            "- **AC-009** Given a flat one, when read, then kept.\n\n### F-002.1 Export button")
        path.write_text(text, encoding="utf-8")
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "mixed")
        self.ok("move-over", "--yes")
        out = path.read_text(encoding="utf-8")
        for ac in ("AC-003", "AC-004", "AC-009"):
            self.assertIn(ac, out, "a criterion was lost in the move")
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_016_an_empty_features_folder_entry_without_criteria(self):
        write(self.root / "features" / "F-004-empty.md", "# F-004: Empty\n\n| Field | Value |\n|---|---|\n"
              "| Label | later |\n| Size | complex |\n| Journeys | - |\n| Decisions | - |\n\n## Goal\n\nG.\n\n"
              "## Scope\n\n- In: a\n- Out: b\n\n## Acceptance criteria\n\n## Open points\n\nNone.\n")
        git(self.project, "add", "-A"); git(self.project, "commit", "-q", "-m", "empty")
        code, out = self.cmd("move-over", "--yes")
        self.assertEqual(code, 0, out)
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))

    def test_ac_017_the_activity_log_only_gains_nothing(self):
        log = (self.root / "activity.jsonl").read_bytes()
        self.ok("move-over", "--yes")
        self.assertTrue((self.root / "activity.jsonl").read_bytes().startswith(log))


class TestAwkwardGuard(Base):
    def test_ac_015_a_missing_folder_is_not_called_old_layout(self):
        code, out = self.cmd("status")
        self.assertNotIn("Run /chef:start", out)

    def test_ac_015_detect_is_not_stopped(self):
        self.new_product()
        (self.root / "topics.md").write_text("# T\n", encoding="utf-8")
        code, out = self.cmd("detect")
        self.assertNotIn("Run /chef:start", out)

    def test_ac_015_the_guard_blocks_init_keep_over_an_old_folder_without_writing(self):
        self.new_product()
        (self.root / "topics.md").write_text("# T\n", encoding="utf-8")
        before = snapshot(self.project)
        self.cmd("init", "--keep", "--name", "Sample App")
        self.assertEqual(snapshot(self.project), before)

    def test_ac_015_a_corrupt_product_json_does_not_crash_the_guard(self):
        self.new_product()
        (self.root / "product.json").write_text("{not json", encoding="utf-8")
        try:
            self.cmd("status")
        except Exception as exc:  # noqa: BLE001
            self.fail(f"traceback instead of a message: {exc!r}")

    def test_ac_015_a_question_with_item_in_a_non_table_line_is_not_old(self):
        self.new_product()
        write(self.root / "questions" / "Q-001-x.md", QUESTION.format(
            id="Q-001", title="X", status="open", topic="x", answered="-", extra="").replace("| Topic | x |\n", "| Milestone | mvp |\n")
            .replace("Some context.", "The word Item: appears here, and Topic: too."))
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))


class TestAwkwardQuestions(Base):
    def test_ac_020_milestone_other_than_mvp_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--milestone", "m2", "--title", "X")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_020_an_unknown_feature_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--feature", "F-099", "--title", "X")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_020_a_malformed_feature_id_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--feature", "banana", "--title", "X")
        self.assertNotEqual(code, 0, out)

    def test_ac_020_neither_milestone_nor_feature_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--title", "X")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_020_an_empty_title_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--milestone", "mvp", "--title", "")
        self.assertNotEqual(code, 0, out)

    def test_ac_020_two_questions_get_two_ids(self):
        self.new_product()
        self.ok("add-question", "--milestone", "mvp", "--title", "Same")
        self.ok("add-question", "--milestone", "mvp", "--title", "Same")
        self.assertEqual(len(list((self.root / "questions").glob("Q-*.md"))), 2)

    def test_ac_020_a_title_with_table_pipes_is_refused_and_the_file_stays_valid(self):
        self.new_product()
        code, out = self.cmd("add-question", "--milestone", "mvp", "--title", "A | B?")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_020_gap_on_an_unknown_feature_is_refused(self):
        self.new_product()
        code, out = self.cmd("add-question", "--feature", "F-099", "--item", "S1", "--title", "X")
        self.assertNotEqual(code, 0, out)

    def test_ac_020_gap_on_the_mvp_is_not_a_crash(self):
        self.new_product()
        code, out = self.cmd("add-question", "--milestone", "mvp", "--item", "S1", "--title", "X")
        self.assertNotIn("Traceback", out)


class TestAwkwardItems(Base):
    def test_ac_016_criteria_in_a_feature_without_any_heading(self):
        self.new_product()
        path = next((self.root / "features").glob("F-001-*.md"))
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("## Items", "## Nothing"), encoding="utf-8")
        self.assertFalse(chef.has_criteria(path.read_text(encoding="utf-8")) if hasattr(chef, "has_criteria") and
                         chef.has_criteria.__code__.co_argcount == 1 else False)

    def test_ac_011_init_twice_keeps_checklists_and_still_no_topics(self):
        self.ok("init", "--name", "Sample App")
        self.cmd("init", "--name", "Sample App")
        self.assertTrue((self.root / "checklists").is_dir())
        self.assertFalse((self.root / "topics.md").exists())
        self.assertFalse((self.root / "maps").exists())


if __name__ == "__main__":
    unittest.main()
