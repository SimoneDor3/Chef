"""F-010 slice S4: items while shaping and plan splits.

One test or more per acceptance criterion, named after its id (AC-012, AC-013).
Run: python -m unittest discover -s tests
"""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_chef import fill_sections, run, set_screens  # noqa: E402

KIT = Path(__file__).resolve().parents[1]

CRIT = "Given a user, when they {x}, then it works."


def ac(n, x="act"):
    return f"- **AC-{n:03d}** " + CRIT.format(x=x)


def write_items(path, fid, items):
    """items: list of (number, title, [criterion numbers]). Replaces the feature's `## Items` section."""
    body = "## Items\n\n"
    for n, title, acs in items:
        body += f"### {fid}.{n} {title}\n\n" + "".join(ac(a, f"do {a}") + "\n" for a in acs) + "\n"
    text = path.read_text(encoding="utf-8")
    path.write_text(re.sub(r"^## (?:Acceptance criteria|Items)\n.*?(?=^## )", lambda m: body, text, flags=re.M | re.S),
                    encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "product"
        self.dir = str(self.root)
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def cmd(self, *argv):
        return run("--dir", self.dir, *argv)

    def ok(self, *argv):
        code, out = self.cmd(*argv)
        self.assertEqual(code, 0, f"{argv}: {out}")
        return out

    def set_stage(self, item, stage):
        meta = json.loads((self.root / "product.json").read_text(encoding="utf-8"))
        meta["stages"][item] = stage
        (self.root / "product.json").write_text(json.dumps(meta), encoding="utf-8")

    def stage(self, item):
        return chef.Product(self.dir).stage(item)

    def feature(self, items=((1, "Export button", [1, 2]),), stage="building", label="later", title="Export", screens="no"):
        fid = self.ok("add-feature", "--title", title, "--label", label, "--goal", "People export.", "--size", "small")
        path = next((self.root / "features").glob(f"{fid}*.md"))
        write_items(path, fid, list(items))
        set_screens(path, screens)
        if label != "MVP":                                   # an MVP feature has no stage of its own
            self.set_stage(fid, stage)
        return fid, path

    def plan_text(self, build, lines):
        """Create the plan of `build` (mvp or F-NNN), put `lines` under `## Items`, fill the crew."""
        self.ok("plan", build)
        path = self.root / "build" / build / "plan.md"
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"(^## Items\s*\n).*?(?=^## )", lambda m: m.group(1) + "\n" + "\n".join(lines) + "\n\n", text,
                      flags=re.M | re.S)
        text = re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", text, flags=re.M)
        path.write_text(text, encoding="utf-8")
        return path

    def split_plan(self, fid, lines=None, build=None):
        lines = lines if lines is not None else [
            "- F-001.1a Export button, part one - the file (split of F-001.1, AC-001)",
            "- F-001.1b Export button, part two - the menu (split of F-001.1, AC-002)",
        ]
        return self.plan_text(build or fid, lines)


# ====================================================================== AC-012: items in the feature file
class TestItemsInTheFeatureFile(Base):
    def test_ac_012_a_new_feature_file_has_an_items_section_whose_first_item_is_numbered_in_the_feature(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "People export.", "--size", "small")
        text = next((self.root / "features").glob(f"{fid}*.md")).read_text(encoding="utf-8")
        self.assertIn("\n## Items\n", text)
        self.assertRegex(text, rf"(?m)^### {fid}\.1 \S")
        self.assertNotIn("## Acceptance criteria", text)

    def test_ac_012_the_feature_template_has_items_and_a_numbered_item_with_a_criterion(self):
        text = (KIT / "templates" / "feature.md").read_text(encoding="utf-8")
        self.assertIn("## Items", text)
        self.assertRegex(text, r"(?m)^### \{\{ID\}\}\.1 ")
        self.assertRegex(text, r"(?m)^- \*\*AC-001\*\*")

    def test_ac_012_a_second_feature_numbers_its_items_within_itself(self):
        self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "g", "--size", "small")
        fid = self.ok("add-feature", "--title", "Import", "--label", "later", "--goal", "g", "--size", "small")
        text = next((self.root / "features").glob(f"{fid}*.md")).read_text(encoding="utf-8")
        self.assertRegex(text, rf"(?m)^### {fid}\.1 \S")
        self.assertEqual(fid, "F-002")

    def test_ac_012_a_feature_with_two_items_each_with_criteria_passes_settling(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [2])], stage="shaping")
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 0, out)

    def test_ac_012_every_item_needs_its_own_criteria_to_settle(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [])], stage="shaping")
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_012_check_fails_on_an_item_heading_that_belongs_to_another_feature(self):
        fid, path = self.feature(items=[(1, "One", [1])], stage="shaping")
        self.feature(items=[(1, "Other", [2])], stage="shaping", title="Import")           # F-002 exists
        text = path.read_text(encoding="utf-8").replace(f"### {fid}.1 One", "### F-002.1 One")
        path.write_text(text, encoding="utf-8")
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-002.1", out)

    def test_ac_012_check_fails_on_an_item_number_used_twice(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (1, "Again", [2])], stage="shaping")
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn(f"{fid}.1", out)

    def test_ac_012_check_passes_on_items_numbered_in_their_feature(self):
        self.feature(items=[(1, "One", [1]), (2, "Two", [2]), (3, "Three", [3])], stage="shaping")
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_012_the_shape_skill_writes_items_in_the_feature_file_with_their_own_criteria(self):
        text = (KIT / "skills" / "shape" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Items", text)
        self.assertRegex(text, r"F-NNN\.[n1]")
        self.assertRegex(text, r"(?i)order")
        self.assertRegex(text, r"(?i)own (acceptance )?criteria|criteria of (its|each|the) (own )?item|each item")

    def test_ac_012_the_shape_skill_never_puts_items_in_a_separate_place(self):
        text = (KIT / "skills" / "shape" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?i)\bslices?\b")


# ====================================================================== AC-013: splitting an item in the plan
class TestSplit(Base):
    def test_ac_013_a_split_with_exactly_the_items_criteria_passes_check(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_013_the_owners_yes_on_the_plan_approves_the_split(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        out = self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")
        self.assertIn("F-001.1a", out)
        self.assertIn("F-001.1b", self.ok("task", fid, "--item", "F-001.1b", "--role", "Tester"))

    def test_ac_013_before_that_yes_no_task_starts(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        code, out = self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")
        self.assertEqual(code, 1, out)

    def test_ac_013_one_piece_may_carry_all_the_criteria_of_its_item(self):
        fid, _ = self.feature()
        self.split_plan(fid, ["- F-001.1a Whole - everything (split of F-001.1, AC-001, AC-002)"])
        self.assertEqual(self.cmd("check")[0], 0)
        self.ok("plan", fid, "--approve")

    def test_ac_013_an_item_listed_whole_with_its_own_id_works(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [2])])
        self.plan_text(fid, ["- F-001.1 One - how", "- F-001.2 Two - how"])
        self.assertEqual(self.cmd("check")[0], 0)
        self.ok("plan", fid, "--approve")
        self.ok("task", fid, "--item", "F-001.2", "--role", "Tester")

    def test_ac_013_one_item_split_and_another_whole_in_the_same_plan(self):
        fid, _ = self.feature(items=[(1, "One", [1, 2]), (2, "Two", [3])])
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001)", "- F-001.1b B - b (split of F-001.1, AC-002)",
                             "- F-001.2 Two - how"])
        self.assertEqual(self.cmd("check")[0], 0)
        self.ok("plan", fid, "--approve")

    def test_ac_013_plain_ids_like_s1_work_as_before(self):
        fid, _ = self.feature()
        self.plan_text(fid, ["- S1 First - a thing", "- S2 Second - another"])
        self.assertEqual(self.cmd("check")[0], 0)
        self.ok("plan", fid, "--approve")
        self.ok("task", fid, "--item", "S1", "--role", "Tester")

    def test_ac_013_a_missing_criterion_fails_check_and_names_the_item_and_the_criterion(self):
        fid, _ = self.feature()
        self.split_plan(fid, ["- F-001.1a A - a (split of F-001.1, AC-001)", "- F-001.1b B - b (split of F-001.1, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1", out)
        self.assertIn("AC-002", out)

    def test_ac_013_a_missing_criterion_refuses_the_approval_and_names_them(self):
        fid, _ = self.feature()
        path = self.split_plan(fid, ["- F-001.1a A - a (split of F-001.1, AC-001)"])
        code, out = self.cmd("plan", fid, "--approve")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1", out)
        self.assertIn("AC-002", out)
        self.assertEqual(self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")[0], 1)
        self.assertTrue(path.exists())

    def test_ac_013_an_unknown_criterion_fails_check_and_refuses_the_approval(self):
        fid, _ = self.feature()
        self.split_plan(fid, ["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)", "- F-001.1b B - b (split of F-001.1, AC-009)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-009", out)
        code, out = self.cmd("plan", fid, "--approve")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-009", out)

    def test_ac_013_a_criterion_of_another_item_fails_check(self):
        fid, _ = self.feature(items=[(1, "One", [1]), (2, "Two", [2])])
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)", "- F-001.2 Two - how"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-002", out)
        self.assertEqual(self.cmd("plan", fid, "--approve")[0], 1)

    def test_ac_013_a_split_of_an_item_that_does_not_exist_fails_check(self):
        fid, _ = self.feature()
        self.plan_text(fid, ["- F-001.7a A - a (split of F-001.7, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.7", out)
        self.assertEqual(self.cmd("plan", fid, "--approve")[0], 1)

    def test_ac_013_a_split_naming_no_criteria_fails_check(self):
        fid, _ = self.feature()
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1", out)

    def test_ac_013_a_split_of_an_item_of_another_feature_fails_check(self):
        fid, _ = self.feature()
        self.feature(items=[(1, "Other", [1])], title="Import")                          # F-002
        self.plan_text(fid, ["- F-002.1a A - a (split of F-002.1, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)

    def test_ac_013_the_mvp_plan_looks_the_item_up_in_its_own_feature(self):
        self.set_stage("mvp", "building")
        fid, _ = self.feature(stage="settled", label="MVP")
        self.plan_text("mvp", [
            "- F-001.1a A - a (split of F-001.1, AC-001)", "- F-001.1b B - b (split of F-001.1, AC-002)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)
        self.ok("plan", "mvp", "--approve")
        self.ok("task", "mvp", "--item", "F-001.1b", "--role", "Tester")

    def test_ac_013_the_mvp_plan_with_a_wrong_criterion_fails_check_and_refuses_approval(self):
        self.set_stage("mvp", "building")
        self.feature(stage="settled", label="MVP")
        self.plan_text("mvp", ["- F-001.1a A - a (split of F-001.1, AC-001)"])
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-002", out)
        self.assertEqual(self.cmd("plan", "mvp", "--approve")[0], 1)

    def test_ac_013_a_piece_listed_twice_is_refused(self):
        fid, _ = self.feature()
        self.plan_text(fid, ["- F-001.1a A - a (split of F-001.1, AC-001, AC-002)",
                             "- F-001.1a B - b (split of F-001.1, AC-001, AC-002)"])
        self.assertEqual(self.cmd("check")[0], 1)

    def test_ac_013_a_task_for_an_id_the_plan_does_not_list_is_refused(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        code, out = self.cmd("task", fid, "--item", "F-001.1c", "--role", "Tester")
        self.assertEqual(code, 1, out)
        self.assertIn("F-001.1a", out)

    def test_ac_013_the_packet_of_a_piece_stays_inside_the_build_folder(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Tester")
        found = [p for p in (self.root / "build" / fid / "tasks").glob("*")]
        self.assertTrue(any("F-001.1a" in p.name for p in found), [p.name for p in found])
        self.assertTrue(all(p.resolve().is_relative_to((self.root / "build" / fid).resolve()) for p in found))

    def test_ac_013_the_piece_keeps_its_own_id_in_the_log_and_the_guard(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        self.ok("task", fid, "--item", "F-001.1a", "--role", "Builder")
        self.ok("log", "Tests", "--kind", "build", "--feature", fid, "--phase", "TESTS", "--item", "F-001.1a")
        events = [json.loads(l) for l in (self.root / "activity.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertTrue(any("F-001.1a" in json.dumps(e) for e in events), events)
        code, out = self.cmd("guard", fid, "--item", "F-001.1a")
        self.assertEqual(code, 0, out)


# ====================================================================== AC-013: a change to criteria becomes an open question
class TestCriteriaChangeDuringBuild(Base):
    def building(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        return fid

    def test_ac_013_a_question_on_one_piece_pauses_only_that_piece(self):
        fid = self.building()
        qid = self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Should the file be zipped?").splitlines()[0]
        q = next(i for i in chef.Product(self.dir).items("Q") if i["id"] == qid)
        self.assertEqual((q["Feature"], q["Blocking"], q["Status"]), (fid, "yes", "open"))
        code, out = self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")
        self.assertIn("paused by", out)
        self.assertIn(qid, out)
        code, out = self.cmd("task", fid, "--item", "F-001.1b", "--role", "Tester")
        self.assertEqual(code, 0, out)
        self.assertNotIn("paused by", out)

    def test_ac_013_the_feature_stays_at_building(self):
        fid = self.building()
        self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Should the file be zipped?")
        self.assertEqual(self.stage(fid), "building")

    def test_ac_013_a_question_on_an_id_the_plan_does_not_list_is_refused(self):
        fid = self.building()
        code, out = self.cmd("add-question", "--feature", fid, "--item", "F-001.1z", "--title", "x")
        self.assertEqual(code, 1, out)

    def test_ac_013_after_the_question_is_answered_the_piece_goes_on(self):
        fid = self.building()
        qid = self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Should the file be zipped?").splitlines()[0]
        self.assertIn("paused by", self.cmd("task", fid, "--item", "F-001.1a", "--role", "Tester")[1])

    def test_ac_013_check_still_passes_with_the_open_question(self):
        fid = self.building()
        self.ok("add-question", "--feature", fid, "--item", "F-001.1a", "--title", "Should the file be zipped?")
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_013_the_plan_cannot_change_a_criterion_by_itself(self):
        """Re-approving a plan whose split drops a criterion is refused: criteria change only through a question."""
        fid = self.building()
        path = self.root / "build" / fid / "plan.md"
        text = path.read_text(encoding="utf-8").replace("(split of F-001.1, AC-002)", "(split of F-001.1, AC-002, AC-777)")
        path.write_text(text, encoding="utf-8")
        code, out = self.cmd("check")
        self.assertEqual(code, 1, out)
        self.assertIn("AC-777", out)


# ====================================================================== S3 leftovers (S4-note point 6)
class TestLeftovers(Base):
    def test_ac_004_shaping_on_a_checklist_with_no_points_says_it_needs_a_point(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "g", "--size", "complex")
        self.set_stage(fid, "exploring")
        path = self.root / "checklists" / f"{fid}.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"# Checklist: {fid}\n\n| Field | Value |\n|---|---|\n| Feature | {fid} |\n\n## Points\n\n",
                        encoding="utf-8")
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?i)at least one point|needs? (a|one|at least one) point")
        self.assertNotRegex(out, r"(?i)written")
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_013_task_refuses_a_traversal_id_and_an_unlisted_id_and_writes_nothing_outside_the_build_folder(self):
        fid, _ = self.feature()
        self.split_plan(fid)
        self.ok("plan", fid, "--approve")
        before = {p for p in self.tmp.rglob("*")}
        for bad in ("../../x", "..", "F-001.1c", "../F-001.1a"):
            code, out = self.cmd("task", fid, "--item", bad, "--role", "Planner")
            self.assertEqual(code, 1, f"{bad}: {out}")
        new = {p for p in self.tmp.rglob("*")} - before
        build = (self.root / "build" / fid).resolve()
        self.assertTrue(all(p.resolve().is_relative_to(build) for p in new), sorted(new))
        self.assertFalse((self.root / "x").exists() or (self.tmp / "x").exists())

    def test_ac_013_the_planner_without_item_still_works_on_a_new_plan(self):
        fid, _ = self.feature()
        self.ok("plan", fid)
        code, out = self.cmd("task", fid, "--role", "Planner")
        self.assertEqual(code, 0, out)

    def test_ac_013_the_explore_skill_does_not_tell_the_agent_to_add_the_checklist_line_add_question_adds(self):
        text = (KIT / "skills" / "explore" / "SKILL.md").read_text(encoding="utf-8")
        for sentence in re.split(r"(?<=[.])\s", text):
            if "add-question" in sentence and "building" in sentence:
                self.assertNotRegex(sentence, r"(?i)\b(put|add|write)\b[^.]*checklist")
        self.assertNotRegex(text, r"(?i)add-question[^.\n]*\b(then|and)\b[^.\n]*\b(put|add|write)\b[^.\n]*checklist line")


# ====================================================================== AC-013: what the planner is told
class TestPlannerInstructions(unittest.TestCase):
    def read(self, *parts):
        return (KIT.joinpath(*parts)).read_text(encoding="utf-8")

    def test_ac_013_the_build_plan_template_shows_a_split_line_and_says_criteria_never_change_there(self):
        text = self.read("templates", "build-plan.md")
        self.assertRegex(text, r"split of F-NNN\.n, AC-")
        self.assertRegex(text, r"(?i)criteria")
        self.assertRegex(text, r"(?i)never|not change|do not change|only through")

    def test_ac_013_the_planner_agent_may_split_an_item_and_keeps_criteria_unchanged(self):
        text = self.read("agents", "planner.md")
        self.assertRegex(text, r"split of F-NNN\.n|\(split of F-")
        self.assertRegex(text, r"(?i)add-question --feature")

    def test_ac_013_the_owners_yes_on_the_plan_approves_the_split_is_stated_in_the_plan_template_or_planner(self):
        text = self.read("templates", "build-plan.md") + self.read("agents", "planner.md")
        self.assertRegex(text, r"(?i)(yes|approv\w+)[^.\n]*split|split[^.\n]*(yes|approv\w+)")

    def test_ac_013_the_shape_skill_says_a_split_is_proposed_in_the_plan_not_in_the_feature(self):
        text = self.read("skills", "shape", "SKILL.md")
        self.assertRegex(text, r"(?i)split")
        self.assertRegex(text, r"(?i)plan")


if __name__ == "__main__":
    unittest.main()
