"""F-010 slice S2, round 3: tests for the round 1 findings (product/build/F-010/reports/S2-findings-r1.md)."""
import os
import re
import stat
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_s2_layout import Base, OldLayout, git, snapshot, write  # noqa: E402
from test_chef import write_plan  # noqa: E402


def dirs(project):
    return sorted(p.relative_to(project).as_posix() for p in Path(project).rglob("*")
                  if p.is_dir() and ".git" not in p.relative_to(project).parts)


class Finding(OldLayout):
    def recommit(self, message="fixture change"):
        git(self.project, "add", "-A")
        git(self.project, "commit", "-q", "-m", message)

    def failing_hook(self, body):
        hook = self.project / ".git" / "hooks" / "pre-commit"
        hook.parent.mkdir(parents=True, exist_ok=True)
        hook.write_bytes(("#!/bin/sh\n" + body).encode())
        hook.chmod(hook.stat().st_mode | stat.S_IEXEC)

    def set_question_status(self, name, status):
        path = next((self.root / "questions").glob(f"{name}*.md"))
        path.write_text(path.read_text(encoding="utf-8").replace("| Status | open |", f"| Status | {status} |")
                        .replace("| Status | decided |", f"| Status | {status} |"), encoding="utf-8")


class TestUntrackedAndIgnored(Finding):
    """Finding 1: refuse, naming the files, before writing anything."""

    def test_ac_016_an_untracked_ignored_file_the_move_deletes_blocks_yes(self):
        git(self.project, "rm", "-q", "--cached", "product/topics.md")
        write(self.project / ".gitignore", "product/topics.md\n")
        self.recommit("ignore topics")
        before, commits = snapshot(self.project), self.commits()
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertIn("topics.md", out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_016_an_untracked_ignored_file_the_move_rewrites_blocks_yes(self):
        git(self.project, "rm", "-q", "--cached", "product/features/F-002-export.md")
        write(self.project / ".gitignore", "product/features/F-002-export.md\n")
        self.recommit("ignore a feature")
        before, commits = snapshot(self.project), self.commits()
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertIn("F-002-export.md", out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_016_a_file_the_move_writes_that_git_ignores_blocks_yes(self):
        write(self.project / ".gitignore", "product/checklists/\n")
        self.recommit("ignore checklists")
        before, commits = snapshot(self.project), self.commits()
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertIn("checklists", out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)


class TestRollback(Finding):
    """Findings 2 and 4: a failed commit restores everything, says so when it cannot, leaves no new folders."""

    def test_ac_016_a_failed_commit_leaves_no_empty_folder_behind(self):
        self.failing_hook("echo HOOK-REFUSED >&2\nexit 1\n")
        before, folders = snapshot(self.project), dirs(self.project)
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(dirs(self.project), folders, "a folder the move created is still there")
        self.assertEqual(git(self.project, "status", "--porcelain"), "")

    def test_ac_016_a_failed_restore_is_reported_as_failed_with_the_first_error(self):
        # the hook refuses the commit and leaves a lock, so the restore (git reset) cannot work either
        self.failing_hook('echo HOOK-REFUSED >&2\ntouch "$(git rev-parse --git-dir)/index.lock"\nexit 1\n')
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertIn("HOOK-REFUSED", out, "the first error's text is lost")
        self.assertRegex(out, r"(?is)(restor|reset|roll).{0,80}(fail|could not|cannot|unable|not )",
                         "the output does not say the restore failed")


class TestListedChangeNotMatching(Finding):
    """Finding 3: never skip a listed change in silence."""

    def test_ac_016_an_item_row_in_an_odd_shape_is_moved_or_named_never_skipped(self):
        path = self.root / "questions" / "Q-003-export-format-found-late.md"
        text = path.read_text(encoding="utf-8").replace("| Item | F-002 |", "|Item|F-002|").replace(
            "| Topic | stack |", "|Topic|stack|")
        path.write_text(text, encoding="utf-8")
        self.recommit("odd rows")
        before = snapshot(self.project)
        code, out = self.cmd("move-over", "--yes")
        if code == 0:
            after = path.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"^\|\s*(Item|Topic)\s*\|", after, re.M), after)
            self.assertFalse(chef.old_layout(chef.Product(self.dir)), "still old layout after a clean move")
        else:
            self.assertIn("Q-003", out)
            self.assertEqual(snapshot(self.project), before)

    def test_ac_016_a_feature_file_without_its_criteria_heading_is_moved_or_named(self):
        # the listed items change finds no heading: move it some other way or stop and name the file
        path = self.root / "features" / "F-001-sign-in.md"
        path.write_text(path.read_text(encoding="utf-8").replace("## Acceptance criteria", "## Criteria"),
                        encoding="utf-8")
        self.recommit("no criteria heading")
        before = snapshot(self.project)
        code, out = self.cmd("move-over", "--yes")
        if code == 0:
            self.assertFalse(chef.old_layout(chef.Product(self.dir)))
            self.assertEqual(self.cmd("check")[0], 0)
        else:
            self.assertIn("F-001-sign-in.md", out)
            self.assertEqual(snapshot(self.project), before)


class TestLaterTopics(Finding):
    """Finding 5 (D-027): later topics become points to sort; MVP topics do not."""

    def test_ac_021_a_later_topic_is_marked_to_sort_and_an_mvp_topic_is_not(self):
        self.ok("move-over", "--yes")
        lines = (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8").splitlines()
        later = [x for x in lines if "Billing" in x]
        mvp = [x for x in lines if "Tech stack" in x]
        self.assertEqual(len(later), 1)
        self.assertEqual(len(mvp), 1)
        self.assertIn("(to sort)", later[0])
        self.assertNotIn("(to sort)", mvp[0])


class TestAddQuestionTitle(Base):
    """Finding 7: an empty title, a line break and a pipe are refused, as gap does."""

    def refused(self, title):
        self.new_product()
        code, out = self.cmd("add-question", "--milestone", "mvp", "--title", title)
        self.assertNotEqual(code, 0, f"{title!r}: {out}")
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [], title)

    def test_ac_020_a_title_of_spaces_is_refused(self):
        self.refused("   ")

    def test_ac_020_a_title_with_a_line_break_is_refused(self):
        self.refused("First line\nsecond line")

    def test_ac_020_a_title_with_a_pipe_is_refused(self):
        self.refused("A | B?")

    def test_ac_020_gap_refuses_the_same_titles(self):
        self.new_product()
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "building")
        write_plan(self.cmd, self.root, "F-001")                 # the item is real: the title is the only fault
        for title in ("", "a\nb", "a | b"):
            code, out = self.cmd("add-question", "--feature", "F-001", "--item", "S1", "--title", title)
            self.assertNotEqual(code, 0, f"{title!r}: {out}")


class TestLineEndings(Finding):
    """Finding 8: moved checklists keep their line endings."""

    def test_ac_016_crlf_checklists_stay_crlf(self):
        for name in ("mvp.md", "F-002.md"):
            path = self.root / "maps" / name
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.recommit("crlf maps")
        self.ok("move-over", "--yes")
        for name in ("mvp.md", "F-002.md"):
            data = (self.root / "checklists" / name).read_bytes()
            self.assertIn(b"\r\n", data, name)
            self.assertEqual(data.count(b"\n"), data.count(b"\r\n"), f"{name}: a bare LF among CRLF lines")
        self.assertIn(b"Billing", (self.root / "checklists" / "mvp.md").read_bytes())

    def test_ac_016_lf_checklists_stay_lf(self):
        for name in ("mvp.md", "F-002.md"):
            path = self.root / "maps" / name
            path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n"))
        self.recommit("lf maps")
        self.ok("move-over", "--yes")
        data = (self.root / "checklists" / "mvp.md").read_bytes()
        self.assertNotIn(b"\r", data)


class TestScreenWithItem(Finding):
    """Finding 9: a screen with an Item: row is the old layout."""

    def add_screen(self, item):
        write(self.root / "design" / "home.md",
              f"# Home\n\n| Field | Value |\n|---|---|\n| Status | approved |\n| Item | {item} |\n")
        self.recommit("screen")

    def test_ac_015_a_screen_with_an_item_row_is_old_layout(self):
        self.ok("move-over", "--yes")
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))
        self.add_screen("mvp")
        self.assertTrue(chef.old_layout(chef.Product(self.dir)))

    def test_ac_015_a_screen_with_an_item_row_stops_commands(self):
        self.ok("move-over", "--yes")
        self.add_screen("F-002")
        code, out = self.cmd("status")
        self.assertEqual(code, 1, out)
        self.assertIn("Run /chef:start", out)

    def test_ac_016_the_move_turns_a_screen_item_row_into_milestone_or_feature(self):
        self.add_screen("F-002")
        write(self.root / "design" / "list.md",
              "# List\n\n| Field | Value |\n|---|---|\n| Status | draft |\n| Item | mvp |\n")
        self.recommit("two screens")
        self.ok("move-over", "--yes")
        home = chef.fields((self.root / "design" / "home.md").read_text(encoding="utf-8"))
        lst = chef.fields((self.root / "design" / "list.md").read_text(encoding="utf-8"))
        self.assertNotIn("Item", home)
        self.assertEqual(home.get("Feature"), "F-002")
        self.assertNotIn("Item", lst)
        self.assertEqual(lst.get("Milestone"), "mvp")
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))


class TestSortingCountsOnlyWhatIsOpen(Finding):
    """Finding 10 (D-029): decided and dropped questions are history; nothing open means no interview."""

    def settle(self, q2="decided", q4="dropped", billing="covered"):
        self.set_question_status("Q-002", q2)
        self.set_question_status("Q-004", q4)
        topics = self.root / "topics.md"
        topics.write_text(topics.read_text(encoding="utf-8").replace("| open |", f"| {billing} |"), encoding="utf-8")
        self.recommit("settle")

    def next_out(self):
        code, out = self.cmd("next")
        self.assertEqual(code, 0, out)
        return out.lower()

    def test_ac_021_no_open_question_and_no_open_later_topic_means_no_interview(self):
        self.settle()
        self.ok("move-over", "--yes")
        self.assertNotIn("sort", self.next_out())

    def test_ac_021_decided_and_dropped_questions_on_the_mvp_are_kept_as_history(self):
        self.settle()
        self.ok("move-over", "--yes")
        for name, status in (("Q-001", "decided"), ("Q-002", "decided"), ("Q-004", "dropped")):
            f = chef.fields(next((self.root / "questions").glob(f"{name}*.md")).read_text(encoding="utf-8"))
            self.assertEqual(f.get("Milestone"), "mvp", name)
            self.assertEqual(f.get("Status"), status, name)

    def test_ac_021_one_open_question_still_means_an_interview(self):
        self.settle(q2="open")
        self.ok("move-over", "--yes")
        self.assertIn("sort", self.next_out())

    def test_ac_021_an_open_later_topic_still_means_an_interview(self):
        self.settle(billing="open")
        self.ok("move-over", "--yes")
        self.assertIn("sort", self.next_out())

    def test_ac_021_the_interview_ends_when_the_last_open_one_is_decided(self):
        self.settle(q2="open")
        self.ok("move-over", "--yes")
        self.set_question_status("Q-002", "decided")
        self.assertNotIn("sort", self.next_out())


if __name__ == "__main__":
    unittest.main()
