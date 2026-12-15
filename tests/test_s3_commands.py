"""F-010 slice S3: commands and stage rules.

One test or more per acceptance criterion, named after its id (AC-004 to AC-010, AC-019, AC-020 flags).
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
from test_chef import fill_sections, run, set_criteria, set_screens  # noqa: E402

KIT = Path(__file__).resolve().parents[1]
SKILLS = KIT / "skills"


def skill(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def head(text):
    return text.split("---")[1]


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

    def feature(self, size="small", stage="shaping", screens="no", criteria=True):
        """F-001 at `stage`, with goal, criteria and a Screens row as asked."""
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "People export.", "--size", size)
        path = next((self.root / "features").glob(f"{fid}*.md"))
        if criteria:
            set_criteria(path, fid)
        if screens:
            set_screens(path, screens)
        self.set_stage(fid, stage)
        return fid, path

    def checklist(self, item, *points):
        """Write checklists/<item>.md by hand, so a test of a stage rule does not depend on the `checklist` command."""
        key = "Milestone" if item == "mvp" else "Feature"
        path = self.root / "checklists" / f"{item}.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f"# Checklist: {item}\n\n| Field | Value |\n|---|---|\n| {key} | {item} |\n\n## Points\n\n"
                        + "\n".join(points) + "\n", encoding="utf-8")


# ====================================================================== AC-004: shaping refused with open points
class TestShapingRefused(Base):
    def test_ac_004_a_feature_with_open_points_cannot_move_to_shaping_and_they_are_listed(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ] Export format (Q-001)", "- [ ] Who may export", "- [x] Hosting (D-001)")
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 1, out)
        self.assertIn("Export format", out)
        self.assertIn("Who may export", out)
        self.assertNotIn("Hosting", out)                       # a settled point is not listed
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_004_the_mvp_with_an_open_point_cannot_move_to_shaping_and_it_is_listed(self):
        self.set_stage("mvp", "exploring")
        self.checklist("mvp", "- [ ] Payment provider (Q-001)")
        code, out = self.cmd("stage", "mvp", "shaping")
        self.assertEqual(code, 1, out)
        self.assertIn("Payment provider", out)
        self.assertEqual(self.stage("mvp"), "exploring")

    def test_ac_004_with_no_open_point_the_feature_moves_to_shaping(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [x] Export format (D-001)", "- [-] Scheduling (later: F-002)")
        code, out = self.cmd("stage", fid, "shaping")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_004_a_point_left_open_after_a_refusal_blocks_again_and_settling_it_unblocks(self):
        fid, _ = self.feature(size="complex", stage="exploring", screens=None, criteria=False)
        self.checklist(fid, "- [ ] Export format (Q-001)")
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 1)
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 1)       # twice: still refused, nothing changed
        path = self.root / "checklists" / f"{fid}.md"
        path.write_text(path.read_text(encoding="utf-8").replace("- [ ] Export format", "- [-] Export format"), encoding="utf-8")
        self.assertEqual(self.cmd("stage", fid, "shaping")[0], 0)

    def test_ac_004_the_shape_skill_is_refused_the_same_way_and_lists_open_points(self):
        text = skill("shape")
        self.assertIn("name: shape\n", head(text))
        self.assertRegex(text, r"chef\.py stage \S+ shaping")
        self.assertRegex(text, r"(?i)open point")
        self.assertIn("checklist", text)


# ====================================================================== AC-005: settling needs items with criteria and Screens
class TestSettling(Base):
    def test_ac_005_every_item_with_criteria_and_screens_settles(self):
        fid, _ = self.feature(screens="no")
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.stage(fid), "settled")

    def test_ac_005_an_item_without_criteria_refuses_settling(self):
        fid, path = self.feature(screens="no")
        path.write_text(path.read_text(encoding="utf-8").replace(
            "## Open points", "### F-001.2 Second item\n\nNothing written yet.\n\n## Open points"), encoding="utf-8")
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_005_an_item_with_only_placeholder_criteria_refuses_settling(self):
        fid, path = self.feature(screens="no")
        path.write_text(path.read_text(encoding="utf-8").replace(
            "## Open points", "### F-001.2 Second item\n\n- **AC-002** Given ..., when ..., then ....\n\n## Open points"),
            encoding="utf-8")
        self.assertEqual(self.cmd("stage", fid, "settled")[0], 1)
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_005_a_feature_that_does_not_say_whether_it_has_screens_is_refused(self):
        fid, _ = self.feature(screens=None)
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?i)screens")
        self.assertEqual(self.stage(fid), "shaping")

    def test_ac_005_screens_other_than_yes_or_no_is_refused(self):
        for value in ("maybe", "-", "", "TODO"):
            fid, path = self.feature(screens=value)
            self.assertEqual(self.cmd("stage", fid, "settled")[0], 1, repr(value))
            self.assertEqual(self.stage(fid), "shaping", repr(value))
            self.set_stage(fid, "idea")                          # next round starts clean: drop the feature
            self.ok("drop", fid, "--reason", "round")

    def test_ac_005_screens_yes_settles(self):
        fid, _ = self.feature(screens="yes")
        code, out = self.cmd("stage", fid, "settled")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.stage(fid), "settled")

    def test_ac_005_a_refused_settling_writes_nothing(self):
        fid, _ = self.feature(screens=None)
        before = (self.root / "product.json").read_text(encoding="utf-8")
        self.cmd("stage", fid, "settled")
        self.assertEqual((self.root / "product.json").read_text(encoding="utf-8"), before)

    def test_ac_005_the_approve_skill_names_the_screens_rule(self):
        text = skill("approve")
        self.assertRegex(text, r"Screens")
        self.assertRegex(text, r"(?i)acceptance criteria")


# ====================================================================== AC-006: no screens, no design
class TestNoScreens(Base):
    def test_ac_006_a_settled_feature_without_screens_moves_to_building(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(screens="no", stage="settled")
        code, out = self.cmd("stage", fid, "building")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.stage(fid), "building")

    def test_ac_006_a_settled_feature_with_screens_cannot_skip_design(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(screens="yes", stage="settled")
        code, out = self.cmd("stage", fid, "building")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(self.stage(fid), "settled")
        self.assertEqual(self.cmd("stage", fid, "designing")[0], 0)
        self.assertEqual(self.stage(fid), "designing")

    def test_ac_006_the_dashboard_shows_designing_and_designed_as_not_needed_only_without_screens(self):
        self.set_stage("mvp", "shipped")
        fid, path = self.feature(screens="yes", stage="settled")
        state = json.dumps(chef.dashboard_state(chef.Product(self.dir)))
        self.assertNotIn("not needed", state)
        set_screens(path, "no")
        state = json.dumps(chef.dashboard_state(chef.Product(self.dir)))
        self.assertIn("not needed", state)

    def test_ac_006_the_next_move_for_a_settled_feature_without_screens_is_not_design(self):
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(screens="no", stage="settled")
        command = chef.next_move(chef.Product(self.dir))[0]
        self.assertNotIn("/chef:design", command)
        self.assertIn(fid, command)

    def test_ac_006_the_approve_skill_goes_from_settled_to_building_without_screens(self):
        text = skill("approve")
        self.assertRegex(text, r"Screens: no")
        self.assertRegex(text, r"(?is)Screens: no.{0,300}building")


# ====================================================================== AC-007: /chef:explore
class TestExplore(Base):
    def test_ac_007_the_explore_skill_exists_and_moves_the_item_to_exploring(self):
        self.assertTrue((SKILLS / "explore" / "SKILL.md").exists(), "skills/explore/SKILL.md missing")
        text = skill("explore")
        self.assertIn("name: explore\n", head(text))
        self.assertIn("description: ", head(text))
        self.assertRegex(text, r"chef\.py stage \S+ exploring")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.assertEqual(self.cmd("stage", fid, "exploring")[0], 0)       # what the skill runs
        self.assertEqual(self.stage(fid), "exploring")

    def test_ac_007_the_explore_skill_runs_grilling_and_domain_modeling_in_the_same_conversation(self):
        text = skill("explore")
        self.assertIn("grilling", text)
        self.assertIn("domain-modeling", text)
        self.assertRegex(text, r"(?i)same conversation")

    def test_ac_007_the_explore_skill_takes_a_milestone_or_a_feature(self):
        self.assertIn("<milestone | feature>", head(skill("explore")))

    def test_ac_007_the_explore_skill_uses_the_new_commands_only(self):
        text = skill("explore")
        self.assertIn("chef.py checklist", text)
        for old in ("chef.py map", "chef.py gap", "add-topic", "/chef:discover"):
            self.assertNotIn(old, text)

    def test_ac_007_the_shape_skill_exists_and_takes_a_milestone_or_a_feature(self):
        self.assertTrue((SKILLS / "shape" / "SKILL.md").exists(), "skills/shape/SKILL.md missing")
        text = skill("shape")
        self.assertIn("<milestone | feature>", head(text))
        self.assertIn("Screens", text)
        self.assertRegex(text, r"(?i)acceptance criteria")
        for old in ("chef.py map", "chef.py gap", "/chef:discover"):
            self.assertNotIn(old, text)


# ====================================================================== AC-008: the /chef:discover signpost
class TestSignpost(Base):
    def test_ac_008_discover_says_it_is_now_explore_and_runs_it(self):
        text = skill("discover")
        self.assertIn("name: discover\n", head(text))
        self.assertIn("/chef:explore", text)
        self.assertRegex(text, r"(?i)\bnow\b[^.\n]*`?/chef:explore")
        self.assertIn("$ARGUMENTS", text)

    def test_ac_008_the_signpost_no_longer_holds_the_interview(self):
        text = skill("discover")
        self.assertLess(len(text.splitlines()), 30)
        for body in ("forcing questions", "chef.py map", "chef.py checklist", "grilling"):
            self.assertNotIn(body, text)

    def test_ac_008_no_other_skill_and_not_chef_py_names_discover_as_a_command(self):
        for path in SKILLS.glob("*/SKILL.md"):
            if path.parent.name == "discover":
                continue
            self.assertNotIn("/chef:discover", path.read_text(encoding="utf-8"), path.parent.name)
        self.assertNotIn("/chef:discover", (KIT / "scripts" / "chef.py").read_text(encoding="utf-8"))


# ====================================================================== AC-009: chef.py help
class TestHelp(Base):
    def commands(self):
        code, out = run("--help")
        self.assertEqual(code, 0)
        m = re.search(r"\{([a-z,-]+)\}", out)
        self.assertTrue(m, out)
        return m.group(1).split(",")

    def test_ac_009_checklist_replaces_map(self):
        names = self.commands()
        self.assertIn("checklist", names)
        self.assertNotIn("map", names)

    def test_ac_009_gap_is_gone_and_add_question_stays(self):
        names = self.commands()
        self.assertNotIn("gap", names)
        self.assertIn("add-question", names)
        code, out = run("add-question", "--help")
        self.assertEqual(code, 0)
        self.assertIn("--item", out)
        self.assertIn("--feature", out)

    def test_ac_009_the_topic_commands_are_gone(self):
        names = self.commands()
        for gone in ("topic", "add-topic"):
            self.assertNotIn(gone, names)

    def test_ac_009_the_old_commands_are_refused(self):
        self.ok("add-feature", "--title", "Export", "--label", "later")
        for argv in (["map", "mvp"], ["gap", "F-001", "Which?"]):
            code, _ = self.cmd(*argv)
            self.assertNotEqual(code, 0, argv)
        self.assertFalse((self.root / "maps").exists())

    def test_ac_009_checklist_writes_the_checklist_for_the_mvp_and_a_feature(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("checklist", "mvp")
        self.ok("checklist", fid)
        self.assertTrue((self.root / "checklists" / "mvp.md").exists())
        self.assertTrue((self.root / "checklists" / f"{fid}.md").exists())

    def test_ac_009_checklist_lists_the_open_points(self):
        self.checklist("mvp", "- [ ] Payment provider (Q-001)", "- [x] Hosting (D-001)")
        out = self.ok("checklist", "mvp")
        self.assertRegex(out, r"(?m)^OPEN\s+.*Payment provider")
        self.assertNotRegex(out, r"(?m)^OPEN\s+.*Hosting")

    def test_ac_009_checklist_refuses_what_is_not_the_mvp_or_a_feature(self):
        for item in ("later", "F-099", "mvp2"):
            code, out = self.cmd("checklist", item)
            self.assertNotEqual(code, 0, item)
        self.assertEqual([f.name for f in (self.root / "checklists").glob("*.md") if f.name != "README.md"], [])

    def test_ac_009_old_flags_are_refused(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        for argv in (["log", "x", "--slice", "S1"], ["task", fid, "--slice", "S1", "--role", "Tester"],
                     ["guard", fid, "--slice", "S1"]):
            code, _ = self.cmd(*argv)
            self.assertNotEqual(code, 0, argv)


# ====================================================================== AC-010: /chef:idea "explore now"
class TestIdea(Base):
    def test_ac_010_idea_offers_explore_now_and_starts_exploring_only_on_a_yes(self):
        text = skill("idea")
        self.assertIn("explore now", text)
        self.assertIn("/chef:explore", text)
        self.assertNotIn("/chef:discover", text)
        block = text[text.index("explore now"):][:500]
        self.assertRegex(block, r"(?i)\byes\b")
        self.assertRegex(block, r"(?i)\bidea\b")

    def test_ac_010_a_captured_idea_stays_at_idea(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.assertEqual(self.stage(fid), "idea")
        self.assertEqual(self.cmd("check")[0], 0)


# ====================================================================== AC-019: milestone or feature everywhere
class TestMilestoneOrFeature(Base):
    HINTS = {"explore": "<milestone | feature>", "shape": "<milestone | feature>", "approve": "<milestone | feature>",
             "build": "<milestone | feature>", "design": "<system | milestone | feature>"}

    def test_ac_019_the_skills_take_a_milestone_or_a_feature(self):
        for name, hint in self.HINTS.items():
            self.assertRegex(head(skill(name)), r"argument-hint: .*" + re.escape(hint), name)

    def test_ac_019_the_old_hint_is_gone(self):
        for name in self.HINTS:
            self.assertNotIn("<mvp | feature>", skill(name), name)

    def test_ac_019_chef_py_commands_name_a_milestone_or_a_feature(self):
        for argv in (["stage", "--help"], ["checklist", "--help"], ["reopen", "--help"], ["plan", "--help"]):
            code, out = run(*argv)
            self.assertEqual(code, 0, argv)
            self.assertRegex(out, r"milestone", argv)

    def test_ac_019_mvp_is_the_only_milestone(self):
        for argv in (["stage", "later"], ["stage", "milestone-2"], ["plan", "later"], ["checklist", "later"]):
            code, out = self.cmd(*argv)
            self.assertNotEqual(code, 0, argv)
        self.assertEqual(self.cmd("stage", "mvp")[0], 0)

    def test_ac_019_the_mvp_is_a_milestone_with_id_mvp_in_the_dashboard(self):
        state = chef.dashboard_state(chef.Product(self.dir))
        self.assertIn("mvp", state["items"])
        self.assertEqual(state["items"]["mvp"]["id"], "mvp")


# ====================================================================== a question raised during build (D-028)
class TestQuestionDuringBuild(Base):
    def building(self):
        """F-001 building with an approved plan of S1 and S2, the MVP shipped."""
        self.set_stage("mvp", "shipped")
        fid, _ = self.feature(stage="building")
        self.ok("plan", fid)
        path = self.root / "build" / fid / "plan.md"
        text = path.read_text(encoding="utf-8").replace("## Items\n", "## Items\n\n- S1 First - a thing\n- S2 Second - another\n", 1)
        text = re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", text, flags=re.M)
        path.write_text(text, encoding="utf-8")
        self.ok("plan", fid, "--approve")
        return fid

    def test_ac_009_a_question_with_an_item_is_blocking_and_pauses_only_that_item(self):
        fid = self.building()
        out = self.ok("add-question", "--feature", fid, "--item", "S2", "--title", "Which columns?")
        qid = out.splitlines()[0]
        q = chef.Product(self.dir).items("Q")[0]
        self.assertEqual((q["Feature"], q["Blocking"], q["Status"]), (fid, "yes", "open"))
        self.assertIn(f"- [ ] Which columns? ({qid})", (self.root / "checklists" / f"{fid}.md").read_text(encoding="utf-8"))
        self.assertIn("paused by", self.cmd("task", fid, "--item", "S2", "--role", "Tester")[1])
        code, out = self.cmd("task", fid, "--item", "S1", "--role", "Tester")
        self.assertEqual(code, 0, out)
        self.assertNotIn("paused by", out)
        self.assertEqual(self.stage(fid), "building")
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ac_009_the_feature_stays_at_building_and_next_says_explore(self):
        fid = self.building()
        self.ok("add-question", "--feature", fid, "--item", "S2", "--title", "Which columns?")
        p = chef.Product(self.dir)
        self.assertEqual(p.stage(fid), "building")
        self.assertEqual(chef.next_move(p)[0], f"/chef:explore {fid}")

    def test_ac_009_the_item_id_with_a_pipe_or_a_line_break_is_refused(self):
        fid = self.building()
        for bad in ("S|2", "S\n2", "S2\r\nX"):
            code, out = self.cmd("add-question", "--feature", fid, "--item", bad, "--title", "Which columns?")
            self.assertNotEqual(code, 0, repr(bad))
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_009_a_question_with_an_item_but_no_milestone_or_feature_is_refused(self):
        self.building()
        code, out = self.cmd("add-question", "--item", "S2", "--title", "Which columns?")
        self.assertNotEqual(code, 0, out)

    def test_ac_009_the_build_skill_raises_questions_with_add_question(self):
        text = skill("build")
        self.assertIn("add-question", text)
        self.assertIn("--item", text)
        for old in ("chef.py gap", "--slice", "/chef:discover"):
            self.assertNotIn(old, text)

    def test_ac_009_the_skills_name_no_old_command(self):
        for path in SKILLS.glob("*/SKILL.md"):
            text = path.read_text(encoding="utf-8")
            for old in ("chef.py map", "chef.py gap", "add-topic", "chef.py topic"):
                self.assertNotIn(old, text, f"{path.parent.name}: {old}")


# ====================================================================== flags follow the glossary
class TestFlags(Base):
    def test_ac_019_log_takes_feature_or_milestone_and_item(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("log", "Writing tests", "--kind", "build", "--feature", fid, "--phase", "TESTS", "--item", "S1")
        self.ok("log", "Writing tests", "--kind", "build", "--milestone", "mvp", "--phase", "TESTS", "--item", "S1")
        self.assertNotEqual(self.cmd("log", "x", "--feature", "F-099")[0], 0)
        self.assertNotEqual(self.cmd("log", "x", "--milestone", "later")[0], 0)

    def test_ac_019_lesson_takes_feature_or_milestone(self):
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("lesson", "Ask early.", "--milestone", "mvp")
        self.ok("lesson", "Ask earlier.", "--feature", fid)
        self.assertNotEqual(self.cmd("lesson", "x", "--feature", "F-099")[0], 0)
        text = (self.root / "lessons.md").read_text(encoding="utf-8")
        self.assertIn("mvp: Ask early.", text)
        self.assertIn(f"{fid}: Ask earlier.", text)


if __name__ == "__main__":
    unittest.main()
