"""F-010 slice S2: the new stored layout, the old-layout guard and the move-over.

One test or more per acceptance criterion, named after its id. Run: python -m unittest discover -s tests
"""
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_chef import fill_sections, run, write_plan  # noqa: E402

KIT = Path(__file__).resolve().parents[1]
GUARD_MESSAGE = "Run /chef:start"


def _rmtree(path):
    def retry(func, target, _exc):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    shutil.rmtree(path, onerror=retry)


def git(project, *argv):
    r = subprocess.run(["git", "-C", str(project), *argv], capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()


def snapshot(project):
    """Every file of the project but .git: {relative path: bytes}."""
    out = {}
    for path in sorted(Path(project).rglob("*")):
        rel = path.relative_to(project).as_posix()
        if path.is_file() and not rel.startswith(".git/"):
            out[rel] = path.read_bytes()
    return out


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sub_sections(text, heading="Items"):
    """{'F-001.1': body} for every ### section under the ## heading."""
    m = re.search(r"^## " + re.escape(heading) + r"\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    body = m.group(1) if m else ""
    parts = re.split(r"^### ", body, flags=re.M)[1:]
    return {part.split()[0]: part for part in parts}


FEATURE = """# {id}: {title}

| Field | Value |
|---|---|
| Label | later |
| Size | complex |
| Journeys | - |
| Decisions | - |

## Goal

Something useful.

## Scope

- In: a thing
- Out: another thing

## Acceptance criteria

{criteria}

## Open points

None.
"""

QUESTION = """# {id}: {title}

| Field | Value |
|---|---|
| Status | {status} |
| Topic | {topic} |
| Blocking | no |
| Raised | 2026-01-01 |
| Answered by | {answered} |
{extra}
## Context

Some context.

## Options

-

## Notes
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "repo"
        self.project.mkdir()
        self.root = self.project / "product"
        self.dir = str(self.root)

    def tearDown(self):
        _rmtree(self.tmp)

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

    def commit_all(self):
        git(self.project, "init", "-q")
        git(self.project, "config", "user.email", "t@example.com")
        git(self.project, "config", "user.name", "t")
        git(self.project, "config", "core.autocrlf", "false")
        git(self.project, "add", "-A")
        git(self.project, "commit", "-q", "-m", "fixture")

    def commits(self):
        return int(git(self.project, "rev-list", "--count", "HEAD"))

    def new_product(self):
        """A product made by `init`, with one later feature F-001 at idea."""
        self.ok("init", "--name", "Sample App")
        self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "People export.")
        return self.root


class OldLayout(Base):
    """A product folder in the old layout, built by hand, with a clean git repository around it."""

    def setUp(self):
        super().setUp()
        self.ok("init", "--name", "Sample App")
        root = self.root
        for name in ("checklists", "maps"):
            if (root / name).exists():
                shutil.rmtree(root / name)
        fill_sections(root / "vision.md")
        fill_sections(root / "mvp.md")
        meta = json.loads((root / "product.json").read_text(encoding="utf-8"))
        meta["stages"] = {"mvp": "discovering", "F-001": "scoped", "F-002": "building", "F-003": "idea"}
        (root / "product.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        write(root / "topics.md", "# Topics\n\n| id | Topic | Label | Status | Scope |\n|---|---|---|---|---|\n"
              "| stack | Tech stack | MVP | covered | Languages and hosting |\n"
              "| billing | Billing | later | open | How people pay |\n")
        write(root / "maps" / "mvp.md", "# Map: the MVP\n\n| Field | Value |\n|---|---|\n| Item | mvp |\n\n"
              "## Points\n\n- [ ] Payment provider (Q-002)\n- [x] Hosting (D-001)\n")
        write(root / "maps" / "F-002.md", "# Map: F-002\n\n| Field | Value |\n|---|---|\n| Item | F-002 |\n\n"
              "## Points\n\n- [x] Export format (D-001)\n")
        write(root / "features" / "F-001-sign-in.md", FEATURE.format(
            id="F-001", title="Sign in", criteria=(
                "- **AC-001** Given a user, when they sign in, then they see home.\n"
                "- **AC-002** Given a wrong password, when they sign in, then they see an error.")))
        write(root / "features" / "F-002-export.md", FEATURE.format(
            id="F-002", title="Export", criteria=(
                "### F-002.1 Export button\n\n- **AC-003** Given a report, when the owner clicks export, then a file downloads.\n\n"
                "### F-002.2 Export file\n\n- **AC-004** Given a download, when it is opened, then it holds the report.")))
        write(root / "features" / "F-003-share.md", FEATURE.format(
            id="F-003", title="Share", criteria="- **AC-005** Given ..., when ..., then ...."))
        write(root / "questions" / "Q-001-which-hosting.md", QUESTION.format(
            id="Q-001", title="Which hosting?", status="decided", topic="stack", answered="D-001", extra=""))
        write(root / "questions" / "Q-002-which-payment-provider.md", QUESTION.format(
            id="Q-002", title="Which payment provider?", status="open", topic="billing", answered="-", extra=""))
        write(root / "questions" / "Q-003-export-format-found-late.md", QUESTION.format(
            id="Q-003", title="Export format found late?", status="decided", topic="stack", answered="D-001",
            extra="| Item | F-002 |\n| Found in | build S1 |\n"))
        write(root / "questions" / "Q-004-mvp-sizing.md", QUESTION.format(
            id="Q-004", title="How big is the MVP?", status="open", topic="stack", answered="-",
            extra="| Item | mvp |\n"))
        write(root / "decisions" / "D-001-hosting.md",
              "# D-001: Hosting\n\n| Field | Value |\n|---|---|\n| Status | accepted |\n| Date | 2026-01-01 |\n"
              "| Answers | Q-001, Q-003 |\n| Supersedes | - |\n| Source | owner |\n\n## Decision\n\nHost it on a VPS.\n\n"
              "## Why\n\nCheap.\n\n## Consequences\n\nNone.\n")
        write(root / "sessions" / "2026-01-01-first.md", "# Session\n\nWe used topics.md, maps/mvp.md and Item: F-002.\n")
        with (root / "activity.jsonl").open("a", encoding="utf-8") as fh:
            fh.write('{"t": "2026-01-01T10:00:00+00:00", "kind": "gap", "text": "Q-003 found during build S1", "item": "F-002"}\n')
        write(root / "build" / "F-002" / "plan.md",
              "# Build plan: F-002\n\n## Slices\n\n- S1 Export button - a button\n- S2 Export file - a file\n\n"
              "## Risks\n\nNone.\n\n## Crew\n\n| Role | Agent | Model | Why |\n|---|---|---|---|\n"
              "| Planner | chef:planner | opus | plans |\n")
        write(root / "build" / "F-002" / "slices.json",
              json.dumps({"S1": {"base": None, "started": "2026-01-01"}}, indent=2) + "\n")
        write(root / "build" / "F-002" / "reports" / "S1-tester.md", "Result: pass\nA slice report.\n")
        write(root / "build" / "F-002" / "tasks" / "S1-tester.md", "# Task: Tester, slice S1\n")
        self.commit_all()

    def history(self):
        """Files the move-over must leave exactly as they are."""
        keep = {}
        for rel, data in snapshot(self.project).items():
            if rel.startswith(("product/sessions/", "product/build/F-002/reports/", "product/build/F-002/tasks/")) \
                    or rel == "product/activity.jsonl":
                keep[rel] = data
        return keep


# ====================================================================== AC-003: stored stage values
class TestStages(Base):
    def test_ac_003_stages_are_the_eight_words(self):
        self.assertEqual(chef.STAGES, ["idea", "exploring", "shaping", "settled", "designing", "designed",
                                       "building", "shipped"])

    def test_ac_003_a_stored_stage_of_the_new_words_is_shown(self):
        self.new_product()
        for stage in ("exploring", "shaping", "settled"):
            self.set_stage("F-001", stage)
            self.assertEqual(self.ok("stage", "F-001").splitlines()[0], f"F-001: {stage}")

    def test_ac_003_old_stage_names_are_not_stages(self):
        self.new_product()
        for old in ("discovering", "scoped"):
            self.assertNotIn(old, chef.STAGES)

    def test_ac_003_a_new_feature_and_the_mvp_start_at_idea(self):
        self.new_product()
        meta = json.loads((self.root / "product.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["stages"], {"mvp": "idea", "F-001": "idea"})


# ====================================================================== AC-011: product folder
class TestProductFolder(Base):
    def test_ac_011_init_makes_checklists_and_no_topics_or_maps(self):
        self.ok("init", "--name", "Sample App")
        self.assertTrue((self.root / "checklists").is_dir(), "checklists/ missing")
        self.assertFalse((self.root / "topics.md").exists(), "topics.md must not exist")
        self.assertFalse((self.root / "maps").exists(), "maps/ must not exist")

    def test_ac_011_a_fresh_product_passes_check_and_is_not_old_layout(self):
        self.ok("init", "--name", "Sample App")
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)

    def test_ac_011_init_keep_on_a_folder_with_notes_adds_checklists_too(self):
        self.root.mkdir()
        (self.root / "vision.md").write_text("old notes\n", encoding="utf-8")
        self.ok("init", "--name", "Sample App", "--keep")
        self.assertTrue((self.root / "checklists").is_dir())
        self.assertFalse((self.root / "topics.md").exists())

    def test_ac_011_the_topic_commands_are_gone(self):
        self.ok("init", "--name", "Sample App")
        for argv in (["add-topic", "--id", "x", "--name", "X", "--label", "MVP"], ["topic", "x", "covered"]):
            code, _ = self.cmd(*argv)
            self.assertNotEqual(code, 0, f"{argv[0]} still exists")
        self.assertFalse((self.root / "topics.md").exists())

    def test_ac_011_the_checklist_lives_in_checklists_not_maps(self):
        self.new_product()
        self.ok("checklist", "mvp")
        self.ok("checklist", "F-001")
        self.assertTrue((self.root / "checklists" / "mvp.md").exists())
        self.assertTrue((self.root / "checklists" / "F-001.md").exists())
        self.assertFalse((self.root / "maps").exists())


# ====================================================================== AC-020: Milestone / Feature
class TestMilestoneOrFeature(Base):
    def question(self, name="Q-001"):
        return chef.fields(next((self.root / "questions").glob(f"{name}*.md")).read_text(encoding="utf-8"))

    def test_ac_020_question_for_the_mvp_stores_milestone(self):
        self.new_product()
        self.ok("add-question", "--milestone", "mvp", "--title", "Which language?")
        f = self.question()
        self.assertEqual(f.get("Milestone"), "mvp")
        self.assertNotIn("Item", f)
        self.assertNotIn("Topic", f)
        self.assertNotIn("Feature", f)

    def test_ac_020_question_for_a_feature_stores_feature(self):
        self.new_product()
        self.ok("add-question", "--feature", "F-001", "--title", "Which format?")
        f = self.question()
        self.assertEqual(f.get("Feature"), "F-001")
        self.assertNotIn("Item", f)
        self.assertNotIn("Topic", f)
        self.assertNotIn("Milestone", f)

    def test_ac_020_a_question_names_exactly_one_of_milestone_and_feature(self):
        self.new_product()
        for argv in (["--title", "x"],
                     ["--milestone", "mvp", "--feature", "F-001", "--title", "x"],
                     ["--milestone", "later", "--title", "x"],
                     ["--feature", "F-099", "--title", "x"],
                     ["--topic", "stack", "--title", "x"]):
            code, _ = self.cmd("add-question", *argv)
            self.assertNotEqual(code, 0, argv)
        self.assertEqual(list((self.root / "questions").glob("Q-*.md")), [])

    def test_ac_020_the_question_template_has_no_item_or_topic(self):
        text = (KIT / "templates" / "question.md").read_text(encoding="utf-8")
        for row in ("| Item |", "| Topic |", "{{TOPIC}}"):
            self.assertNotIn(row, text)

    def test_ac_020_the_screen_template_stores_milestone_not_item(self):
        text = (KIT / "templates" / "screen.md").read_text(encoding="utf-8")
        self.assertNotIn("| Item |", text)
        self.assertRegex(text, r"\|\s*(Milestone|Feature)\s*\|")

    def test_ac_020_a_question_found_during_build_stores_feature(self):
        self.new_product()
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "building")
        write_plan(self.cmd, self.root, "F-001")
        out = self.ok("add-question", "--feature", "F-001", "--item", "S1", "--title", "Which format?")
        f = chef.fields(next((self.root / "questions").glob(f"{out.splitlines()[0]}*.md")).read_text(encoding="utf-8"))
        self.assertEqual(f.get("Feature"), "F-001")
        self.assertNotIn("Item", f)
        self.assertNotIn("Topic", f)

    def test_ac_020_a_plain_question_is_accepted_at_every_stage(self):
        self.new_product()
        for stage in ("idea", "exploring", "shaping"):
            self.set_stage("F-001", stage)
            self.assertEqual(self.cmd("add-question", "--feature", "F-001", "--title", f"Which format at {stage}?")[0], 0, stage)

    def test_ac_020_a_question_with_an_item_is_accepted_only_at_building_with_a_plan_that_lists_it(self):
        self.new_product()
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "settled")
        code, out = self.cmd("add-question", "--feature", "F-001", "--item", "S1", "--title", "Which format at settled?")
        self.assertNotEqual(code, 0, out)
        self.set_stage("F-001", "building")
        write_plan(self.cmd, self.root, "F-001")
        code, out = self.cmd("add-question", "--feature", "F-001", "--item", "S1", "--title", "Which format at building?")
        self.assertEqual(code, 0, out)

    def test_ac_020_a_question_found_during_build_stays_open_and_blocks(self):
        self.new_product()
        fill_sections(self.root / "vision.md")
        self.set_stage("mvp", "shipped")
        self.set_stage("F-001", "building")
        write_plan(self.cmd, self.root, "F-001")
        self.ok("add-question", "--feature", "F-001", "--item", "S1", "--title", "Which format?")
        code, out = self.cmd("next")
        self.assertEqual(code, 0, out)
        self.assertIn("Q-001", out)


# ====================================================================== items in feature files and builds
class TestItems(Base):
    def test_ac_016_criteria_are_read_under_items(self):
        text = FEATURE.format(id="F-001", title="X", criteria="").replace(
            "## Acceptance criteria\n\n", "## Items\n\n### F-001.1 First\n\n"
            "- **AC-001** Given a user, when they act, then it works.\n")
        self.assertTrue(chef.has_criteria(text))

    def test_ac_016_criteria_under_the_old_heading_do_not_count(self):
        text = FEATURE.format(id="F-001", title="X", criteria="- **AC-001** Given a user, when they act, then it works.")
        self.assertFalse(chef.has_criteria(text))

    def test_ac_016_placeholder_criteria_under_items_do_not_count(self):
        text = FEATURE.format(id="F-001", title="X", criteria="").replace(
            "## Acceptance criteria\n\n", "## Items\n\n### F-001.1 First\n\n- **AC-001** Given ..., when ..., then ....\n")
        self.assertFalse(chef.has_criteria(text))

    def test_ac_016_a_build_plan_has_an_items_section_not_slices(self):
        self.new_product()
        self.set_stage("F-001", "building")
        self.ok("plan", "F-001")
        text = (self.root / "build" / "F-001" / "plan.md").read_text(encoding="utf-8")
        self.assertIn("## Items", text)
        self.assertNotIn("## Slices", text)

    def test_ac_016_a_running_build_keeps_its_ids_and_writes_items_json(self):
        self.new_product()
        self.set_stage("F-001", "building")
        self.ok("plan", "F-001")
        path = self.root / "build" / "F-001" / "plan.md"
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"(^## Items\s*\n).*?(?=^## )", r"\1\n- S1 First - a thing\n- S2 Second - another\n\n", text,
                      flags=re.M | re.S)
        text = re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", text, flags=re.M)
        path.write_text(text, encoding="utf-8")
        self.ok("plan", "F-001", "--approve")
        self.ok("task", "F-001", "--item", "S1", "--role", "Tester")
        folder = self.root / "build" / "F-001"
        self.assertTrue((folder / "items.json").exists(), "items.json missing")
        self.assertFalse((folder / "slices.json").exists(), "slices.json written")
        self.assertIn("S1", json.loads((folder / "items.json").read_text(encoding="utf-8")))
        code, out = self.cmd("task", "F-001", "--item", "S9", "--role", "Tester")
        self.assertEqual(code, 1)
        self.assertIn("S1", out)


# ====================================================================== AC-015: the guard
class TestGuard(Base):
    TRIGGERS = {
        "maps_folder": lambda t: (t.root / "maps").mkdir(exist_ok=True),
        "topics_file": lambda t: write(t.root / "topics.md", "# Topics\n"),
        "old_stage_discovering": lambda t: t.set_stage("mvp", "discovering"),
        "old_stage_scoped": lambda t: t.set_stage("F-001", "scoped"),
        "question_with_item": lambda t: write(t.root / "questions" / "Q-001-x.md", QUESTION.format(
            id="Q-001", title="X", status="open", topic="x", answered="-", extra="| Item | mvp |\n").replace("| Topic | x |\n", "")),
        "question_with_topic": lambda t: write(t.root / "questions" / "Q-001-x.md", QUESTION.format(
            id="Q-001", title="X", status="open", topic="x", answered="-", extra="")),
        "build_with_slices_json": lambda t: write(t.root / "build" / "F-001" / "slices.json", "{}\n"),
    }
    COMMANDS = [["status"], ["check"], ["next"], ["dashboard"], ["stage", "mvp"], ["plan", "F-001"],
                ["add-question", "--milestone", "mvp", "--title", "x"], ["checklist", "mvp"],
                ["add-feature", "--title", "Y", "--label", "later"]]

    def test_ac_015_a_new_layout_is_not_old(self):
        self.new_product()
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))

    def each_mark(self):
        """Yield (name, a fresh new-layout product with that one old mark added)."""
        for name, make in self.TRIGGERS.items():
            self.project = self.tmp / name
            self.project.mkdir()
            self.root, self.dir = self.project / "product", str(self.project / "product")
            self.new_product()
            make(self)
            yield name

    def test_ac_015_each_old_layout_mark_is_found(self):
        for name in self.each_mark():
            with self.subTest(name):
                self.assertTrue(chef.old_layout(chef.Product(self.dir)))

    def test_ac_015_every_command_but_move_over_stops_with_run_start(self):
        self.new_product()
        self.TRIGGERS["topics_file"](self)
        before = snapshot(self.project)
        for argv in self.COMMANDS:
            code, out = self.cmd(*argv)
            self.assertEqual(code, 1, f"{argv}: {out}")
            self.assertIn(GUARD_MESSAGE, out, argv)
        self.assertEqual(snapshot(self.project), before, "a stopped command wrote something")

    def test_ac_015_the_stop_is_the_same_for_every_mark(self):
        for name in self.each_mark():
            with self.subTest(name):
                code, out = self.cmd("status")
                self.assertEqual(code, 1, out)
                self.assertIn(GUARD_MESSAGE, out)

    def test_ac_015_move_over_itself_is_not_stopped(self):
        self.new_product()
        self.TRIGGERS["topics_file"](self)
        code, out = self.cmd("move-over")
        self.assertEqual(code, 0, out)
        self.assertNotIn(GUARD_MESSAGE, out)

    def test_ac_015_a_new_layout_runs_every_command(self):
        self.new_product()
        for argv in (["status"], ["check"], ["next"], ["stage", "mvp"]):
            code, out = self.cmd(*argv)
            self.assertNotIn(GUARD_MESSAGE, out, argv)
            self.assertIn(code, (0, 1))


# ====================================================================== AC-016, AC-017, AC-021: the move-over
class TestMoveOver(OldLayout):
    def test_ac_016_the_fixture_is_an_old_layout(self):
        self.assertTrue(chef.old_layout(chef.Product(self.dir)))

    def test_ac_016_without_yes_it_lists_every_change_and_writes_nothing(self):
        before = snapshot(self.project)
        code, out = self.cmd("move-over")
        self.assertEqual(code, 0, out)
        for must in ("discovering", "exploring", "scoped", "settled",       # stage values
                     "maps/mvp.md", "checklists/mvp.md", "maps/F-002.md",    # maps to checklists
                     "topics.md",                                            # topics to points
                     "Q-001", "Q-003", "Milestone", "Feature",               # Item: lines
                     "F-001.1", "F-002.1", "F-002.2",                        # items
                     "slices.json", "items.json", "Slices", "Items"):        # the running build
            self.assertIn(must, out)
        self.assertEqual(snapshot(self.project), before, "move-over without --yes wrote something")
        self.assertEqual(git(self.project, "status", "--porcelain"), "")

    def test_ac_016_with_yes_it_applies_all_in_one_commit(self):
        before = self.commits()
        self.ok("move-over", "--yes")
        self.assertEqual(self.commits(), before + 1)
        self.assertEqual(git(self.project, "status", "--porcelain"), "", "the tree is not clean after the move")
        self.assertFalse(chef.old_layout(chef.Product(self.dir)))

    def test_ac_016_stage_values_are_moved(self):
        self.ok("move-over", "--yes")
        stages = json.loads((self.root / "product.json").read_text(encoding="utf-8"))["stages"]
        self.assertEqual(stages, {"mvp": "exploring", "F-001": "settled", "F-002": "building", "F-003": "idea"})

    def test_ac_016_maps_become_checklists(self):
        self.ok("move-over", "--yes")
        self.assertFalse((self.root / "maps").exists())
        self.assertIn("Payment provider (Q-002)", (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8"))
        self.assertIn("Export format (D-001)", (self.root / "checklists" / "F-002.md").read_text(encoding="utf-8"))

    def test_ac_016_topics_become_points_on_the_mvp_checklist(self):
        self.ok("move-over", "--yes")
        self.assertFalse((self.root / "topics.md").exists())
        lines = (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8").splitlines()
        covered = [x for x in lines if "Tech stack" in x]
        later = [x for x in lines if "Billing" in x]
        self.assertTrue(covered, "no point for the covered topic")
        self.assertTrue(later, "no point for the later topic")
        self.assertRegex(covered[0], r"^\s*- \[[xX]\]")
        self.assertIn("D-001", covered[0], "a covered topic names the decision that answered it")
        self.assertRegex(later[0], r"^\s*- \[ \]")

    def test_ac_016_item_lines_become_milestone_or_feature(self):
        self.ok("move-over", "--yes")
        for path in (self.root / "questions").glob("Q-*.md"):
            f = chef.fields(path.read_text(encoding="utf-8"))
            self.assertNotIn("Item", f, path.name)
            self.assertNotIn("Topic", f, path.name)
            self.assertTrue(("Milestone" in f) != ("Feature" in f), path.name)
        q = lambda n: chef.fields(next((self.root / "questions").glob(f"Q-00{n}*.md")).read_text(encoding="utf-8"))
        self.assertEqual(q(3).get("Feature"), "F-002")
        self.assertEqual(q(3).get("Found in"), "build S1")

    def test_ac_016_numbered_sections_are_kept_as_items(self):
        self.ok("move-over", "--yes")
        text = (self.root / "features" / "F-002-export.md").read_text(encoding="utf-8")
        self.assertNotIn("## Acceptance criteria", text)
        items = sub_sections(text)
        self.assertEqual(sorted(items), ["F-002.1", "F-002.2"])
        self.assertIn("AC-003", items["F-002.1"])
        self.assertNotIn("AC-004", items["F-002.1"])
        self.assertIn("AC-004", items["F-002.2"])

    def test_ac_016_a_flat_list_becomes_one_item(self):
        self.ok("move-over", "--yes")
        text = (self.root / "features" / "F-001-sign-in.md").read_text(encoding="utf-8")
        self.assertNotIn("## Acceptance criteria", text)
        items = sub_sections(text)
        self.assertEqual(list(items), ["F-001.1"])
        self.assertIn("AC-001", items["F-001.1"])
        self.assertIn("AC-002", items["F-001.1"])
        self.assertTrue(chef.has_criteria(text))

    def test_ac_016_a_running_build_is_renamed(self):
        original = json.loads((self.root / "build" / "F-002" / "slices.json").read_text(encoding="utf-8"))
        self.ok("move-over", "--yes")
        folder = self.root / "build" / "F-002"
        self.assertFalse((folder / "slices.json").exists())
        self.assertEqual(json.loads((folder / "items.json").read_text(encoding="utf-8")), original)
        plan = (folder / "plan.md").read_text(encoding="utf-8")
        self.assertIn("## Items", plan)
        self.assertNotIn("## Slices", plan)
        self.assertIn("- S1 Export button", plan)
        self.assertIn("- S2 Export file", plan)

    def test_ac_016_then_check_passes(self):
        self.ok("move-over", "--yes")
        code, out = self.cmd("check")
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines()[-1], "0 problem(s)")

    def test_ac_016_every_command_works_after_the_move(self):
        self.ok("move-over", "--yes")
        for argv in (["status"], ["next"], ["stage", "F-001"], ["dashboard"]):
            code, out = self.cmd(*argv)
            self.assertEqual(code, 0, f"{argv}: {out}")
            self.assertNotIn(GUARD_MESSAGE, out)

    def test_ac_016_nothing_changes_on_a_dirty_tree(self):
        write(self.project / "scratch.txt", "unsaved work\n")
        before, commits = snapshot(self.project), self.commits()
        code, out = self.cmd("move-over", "--yes")
        self.assertNotEqual(code, 0, out)
        self.assertEqual(snapshot(self.project), before)
        self.assertEqual(self.commits(), commits)

    def test_ac_016_a_second_yes_changes_nothing(self):
        self.ok("move-over", "--yes")
        after, commits = snapshot(self.project), self.commits()
        self.cmd("move-over", "--yes")
        self.assertEqual(self.commits(), commits)
        self.assertEqual(snapshot(self.project), after)

    def test_ac_017_history_is_unchanged(self):
        before = self.history()
        self.assertGreaterEqual(len(before), 4)
        self.ok("move-over", "--yes")
        self.assertEqual(self.history(), before)

    def test_ac_017_listing_the_changes_leaves_history_alone_too(self):
        before = self.history()
        self.ok("move-over")
        self.assertEqual(self.history(), before)

    def test_ac_021_every_question_names_a_feature_or_the_mvp(self):
        self.ok("move-over", "--yes")
        found = {}
        for path in (self.root / "questions").glob("Q-*.md"):
            f = chef.fields(path.read_text(encoding="utf-8"))
            found[path.name[:5]] = (f.get("Milestone"), f.get("Feature"))
        self.assertEqual(found, {"Q-001": ("mvp", None), "Q-002": ("mvp", None),
                                 "Q-003": (None, "F-002"), "Q-004": ("mvp", None)})

    def test_ac_021_stages_map_discovering_and_scoped_and_keep_the_rest(self):
        self.ok("move-over", "--yes")
        stages = json.loads((self.root / "product.json").read_text(encoding="utf-8"))["stages"]
        self.assertEqual(stages["mvp"], "exploring")
        self.assertEqual(stages["F-001"], "settled")
        self.assertEqual(stages["F-002"], "building")
        self.assertEqual(stages["F-003"], "idea")

    def test_ac_021_next_proposes_the_interview_that_sorts_the_moved_questions(self):
        self.ok("move-over", "--yes")
        code, out = self.cmd("next")
        self.assertEqual(code, 0, out)
        self.assertIn("mvp", out.lower())
        self.assertIn("sort", out.lower())
        self.assertEqual(chef.Product(self.dir).stage("mvp"), "exploring", "the MVP's stage must not change")

    def test_ac_021_next_does_not_propose_the_interview_when_no_question_is_on_the_mvp(self):
        self.ok("move-over", "--yes")
        for path in (self.root / "questions").glob("Q-*.md"):
            text = path.read_text(encoding="utf-8").replace("| Milestone | mvp |", "| Feature | F-001 |")
            path.write_text(text, encoding="utf-8")
        mvp = self.root / "checklists" / "mvp.md"      # the open later topic is still to sort (D-029): take it away too
        mvp.write_text("".join(x for x in mvp.read_text(encoding="utf-8").splitlines(True) if "(to sort)" not in x),
                       encoding="utf-8")
        code, out = self.cmd("next")
        self.assertEqual(code, 0, out)
        self.assertNotIn("sort", out.lower())


if __name__ == "__main__":
    unittest.main()
