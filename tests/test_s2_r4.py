"""F-010 slice S2, round 4: edge cases beside the round 1 findings."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s2_layout import Base, OldLayout, git, snapshot, write  # noqa: E402


class Edge(OldLayout):
    def test_ac_016_move_over_twice_changes_nothing_the_second_time(self):
        self.ok("move-over", "--yes")
        before, commits = snapshot(self.project), self.commits()
        self.cmd("move-over", "--yes")
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_016_the_listing_writes_nothing_and_commits_nothing(self):
        before, commits = snapshot(self.project), self.commits()
        self.ok("move-over")
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_020_a_title_of_tabs_or_a_carriage_return_is_refused(self):
        for title in ("\t", "a\rb"):
            code, out = self.cmd("add-question", "--milestone", "mvp", "--title", title)
            self.assertNotEqual(code, 0, f"{title!r}: {out}")


if __name__ == "__main__":
    unittest.main()
