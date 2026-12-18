"""Bug fixes after F-010: old headings alone mark the old layout (AC-015, AC-016); a damaged items.json is never read as empty (F-005 AC-004)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_s2_layout import FEATURE, GUARD_MESSAGE, Base, write  # noqa: E402

ITEMS_FEATURE = FEATURE.replace("## Acceptance criteria", "## Items")


class HandEditedProduct(Base):
    """A new-looking product: no maps, no topics.md, new stage names, but old headings in files."""

    def setUp(self):
        super().setUp()
        self.new_product()

    def old_heading_feature(self):
        write(self.root / "features" / "F-009-old-heading.md", FEATURE.format(
            id="F-009", title="Old heading", criteria="### F-009.1 Thing\n\n- **AC-001** Given a, when b, then c."))

    def old_heading_plan(self):
        write(self.root / "build" / "F-001" / "plan.md",
              "# Build plan: F-001\n\n## Slices\n\n- S1 Thing - a thing\n\n## Risks\n\nNone.\n")


class TestOldHeadings(HandEditedProduct):
    def test_ac_015_acceptance_criteria_heading_is_old(self):
        self.old_heading_feature()
        code, out = self.cmd("status")
        self.assertEqual(code, 1, out)
        self.assertIn(GUARD_MESSAGE, out)

    def test_ac_015_slices_heading_in_a_plan_is_old(self):
        self.old_heading_plan()
        code, out = self.cmd("status")
        self.assertEqual(code, 1, out)
        self.assertIn(GUARD_MESSAGE, out)

    def test_ac_016_move_over_lists_the_acceptance_criteria_heading(self):
        self.old_heading_feature()
        code, out = self.cmd("move-over")
        self.assertEqual(code, 0, out)
        self.assertNotIn("nothing to move", out)
        self.assertIn("Acceptance criteria", out)

    def test_ac_016_move_over_lists_the_slices_heading(self):
        self.old_heading_plan()
        code, out = self.cmd("move-over")
        self.assertEqual(code, 0, out)
        self.assertNotIn("nothing to move", out)
        self.assertIn("Slices", out)

    def test_ac_015_a_mention_inside_a_sentence_is_not_old(self):
        write(self.root / "features" / "F-009-mention.md", ITEMS_FEATURE.format(
            id="F-009", title="Mention", criteria="### F-009.1 Thing\n\n- **AC-001** Given a, when b, then c.").replace(
            "Something useful.", "Old files used ## Acceptance criteria and ## Slices as headings."))
        code, out = self.cmd("move-over")
        self.assertIn("nothing to move", out)
        code, out = self.cmd("status")
        self.assertNotIn(GUARD_MESSAGE, out)


class TestDamagedItemsJson(HandEditedProduct):
    def damage(self, text):
        write(self.root / "build" / "F-001" / "items.json", text)

    def guard(self):
        return self.cmd("guard", "F-001", "--item", "S1")

    def test_f005_ac_004_invalid_json_fails_the_guard(self):
        self.damage("{ not json")
        code, out = self.guard()
        self.assertNotEqual(code, 0, out)
        self.assertIn("items.json", out)

    def test_f005_ac_004_json_that_is_not_an_object_fails_the_guard(self):
        self.damage("[1, 2]")
        code, out = self.guard()
        self.assertNotEqual(code, 0, out)
        self.assertIn("items.json", out)


if __name__ == "__main__":
    unittest.main()
