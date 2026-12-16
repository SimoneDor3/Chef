"""F-010 slice S6: the new words everywhere (AC-003 dashboard labels, AC-018 beside test_words.py) and the
points 5 to 12 of S6-note.md. Everything is tested through commands, the dashboard page and the files a
reader opens. Run: python -m unittest discover -s tests

Names this file expects (the builder reads them):
  * the dashboard state keeps `board` (label per stage), `inbox` (kind `ready`: `from`, `to`), `questions`
    (groups holding each question's `id`), `builds` with `trail`, `team` and `tokens.total`;
  * the build state of a running build names its plan items under `items` (was `slices`) and its place in
    the plan, `[2, 4]`, under `place` (was `slice`); test_flows.py reads both.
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
import test_s2_layout as s2  # noqa: E402
from test_chef import fill_sections, run, screen_text, set_criteria, write_plan  # noqa: E402
from test_words import glossary_words, find_words  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STAGE_LABELS = ["Idea", "Exploring", "Shaping", "Settled", "Designing", "Designed", "Building", "Shipped"]
NOW = "2026-12-16T09:00:00+01:00"


def text_of(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def avoided(text, kept=("GLOSSARY-MAP.md",)):
    """The avoided words of the glossary found in a text, as [(line number, word)]."""
    words = glossary_words()
    return [(n, w) for n, line in enumerate(text.splitlines(), 1) for w in find_words(line, words, kept)]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "repo"
        self.project.mkdir()
        self.root = self.project / "product"
        self.dir = str(self.root)

    def tearDown(self):
        s2._rmtree(self.tmp)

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

    def state(self):
        """The state the dashboard page holds, read from the page `dashboard --out` writes."""
        page = self.tmp / "dash.html"
        self.ok("dashboard", "--out", str(page))
        m = re.search(r'<script id="chef-state" type="application/json">(.*?)</script>', page.read_text(encoding="utf-8"), re.S)
        self.assertTrue(m, "the page holds no state")
        return json.loads(m.group(1))

    def events(self):
        return [json.loads(x) for x in (self.root / "activity.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

    def old_line(self, **fields):
        """A line of an older activity.jsonl: `item` is the MVP or a feature, `slice` the piece of the plan."""
        with (self.root / "activity.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": NOW, "kind": "build", **fields}) + "\n")

    def new_line(self, **fields):
        """A line of today's activity.jsonl: `feature` or `milestone` is the home, `item` the piece of the plan."""
        with (self.root / "activity.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": NOW, "kind": "build", **fields}) + "\n")

    def home_key(self, home):
        return {"milestone": "mvp"} if home == "mvp" else {"feature": home}

    def building(self, home="F-001", ids=("S1", "S2")):
        """The MVP (`mvp`) or a feature at building, its plan approved with items S1 and S2."""
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        if home != "mvp":
            self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
            set_criteria(next((self.root / "features").glob(f"{home}*.md")), home)
        self.set_stage(home, "building")
        if home != "mvp":
            self.set_stage("mvp", "shipped")
        write_plan(self.cmd, self.root, home, ids)
        return home

    def flag(self, home):
        return ("--milestone", "mvp") if home == "mvp" else ("--feature", home)


# ====================================================================== AC-003: the dashboard says the stage's own word
class TestStageLabels(Base):
    def test_ac_003_the_board_labels_are_the_eight_stage_words(self):
        self.ok("init", "--name", "Sample App")
        labels = [b["label"] for b in self.state()["board"]]
        self.assertEqual(labels, STAGE_LABELS)

    def test_ac_003_each_label_is_the_stage_name_in_capitals(self):
        self.ok("init", "--name", "Sample App")
        for b in self.state()["board"]:
            self.assertEqual(b["label"].lower(), b["stage"], f"label {b['label']!r} is not the word of stage {b['stage']}")

    def test_ac_003_the_ready_card_names_both_stages_in_their_own_words(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        fill_sections(self.root / "mvp.md")
        self.set_stage("mvp", "designing")
        design = self.root / "design"
        design.mkdir(exist_ok=True)
        (design / "system.md").write_text((ROOT / "templates" / "design-system.md").read_text(encoding="utf-8").replace("draft", "approved"),
                                          encoding="utf-8")
        (design / "home.md").write_text(screen_text("mvp", "approved"), encoding="utf-8")
        ready = [c for c in self.state()["inbox"] if c["kind"] == "ready"]
        self.assertEqual([(c["from"], c["to"]) for c in ready], [("Designing", "Designed")])

    def test_ac_003_chef_py_has_no_design_locked_label(self):
        self.assertNotIn("Design locked", text_of("scripts/chef.py"))
        self.assertNotIn("Design locked", text_of("scripts/dashboard/app.js"))
        self.assertNotIn("Design locked", text_of("skills/chef/SKILL.md"))

    def test_ac_003_the_shared_rules_name_the_stages_as_the_dashboard_does(self):
        text = " ".join(text_of("skills/chef/SKILL.md").split())
        self.assertIn("Idea, Exploring, Shaping, Settled, Designing, Designed, Building, Shipped", text)


# ====================================================================== point 6: item, never slice, in what people read
class TestPackets(Base):
    def packet(self, home, role, item="S1", *extra):
        out = self.ok("task", home, "--item", item, "--role", role, *extra)
        name = re.search(r"([\w.-]+\.md)", out.splitlines()[0]).group(1)
        return (self.root / "build" / home / "tasks" / name).read_text(encoding="utf-8")

    def test_s6_the_packet_title_says_item(self):
        home = self.building()
        self.assertEqual(self.packet(home, "Tester").splitlines()[0], "# Task: Tester, item S1")

    def test_s6_the_packet_title_of_a_second_round_says_item(self):
        home = self.building()
        self.ok("task", home, "--item", "S1", "--role", "Builder", "--round", "2")
        text = (self.root / "build" / home / "tasks" / "S1-builder-r2.md").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "# Task: Builder, item S1, round 2")

    def test_s6_the_packet_rows_name_the_feature_and_the_item(self):
        home = self.building()
        text = self.packet(home, "Tester")
        self.assertIn("| Item | S1 |", text)
        self.assertIn("| Feature | F-001 |", text)
        self.assertNotIn("| Slice |", text)
        self.assertNotIn("| Item | F-001 |", text)

    def test_s6_the_packet_of_the_mvp_names_the_milestone(self):
        home = self.building("mvp")
        text = self.packet(home, "Tester")
        self.assertIn("| Milestone | mvp |", text)
        self.assertIn("| Item | S1 |", text)

    def test_s6_every_packet_is_free_of_avoided_words(self):
        home = self.building()
        bad = {}
        for role in ("Planner", "Tester", "Builder", "QA", "Security reviewer"):
            out = self.ok("task", home, *(["--item", "S1"] if role != "Planner" else []), "--role", role)
            for path in (self.root / "build" / home / "tasks").glob("*.md"):
                found = avoided(path.read_text(encoding="utf-8"))
                if found:
                    bad[f"{path.name} ({role})"] = found
            self.assertTrue(out)
        self.assertEqual(bad, {}, "avoided words in packets")

    def test_s6_the_report_line_offers_question_not_gap(self):
        home = self.building()
        text = self.packet(home, "Tester")
        self.assertIn("`Result: question`", text)
        self.assertNotIn("Result: gap", text)
        self.assertNotIn("`gap`", text)

    def test_s6_the_task_template_offers_question(self):
        text = text_of("templates/task.md")
        self.assertIn("Result: question", text)
        self.assertNotIn("Result: gap", text)

    def test_s6_the_tester_packet_says_this_item_works(self):
        home = self.building()
        text = self.packet(home, "Tester")
        self.assertIn("Write tests that fail until this item works", text)


# ====================================================================== point 6 and 7: help and messages
class TestHelpAndMessages(Base):
    def all_help(self):
        out = {"chef.py": self.cmd("--help")[1]}
        names = sorted(set(re.findall(r"^  ([a-z][a-z-]+)\b", out["chef.py"], re.M)) |
                       set(re.findall(r"[{,]([a-z][a-z-]+)(?=[,}])", out["chef.py"])))
        for name in names:
            out[name] = self.cmd(name, "--help")[1]
        return out

    def test_ac_009_help_is_free_of_avoided_words(self):
        helps = self.all_help()
        self.assertGreater(len(helps), 25)
        bad = {name: avoided(text) for name, text in helps.items() if avoided(text)}
        self.assertEqual(bad, {}, "avoided words in help")

    def test_s6_help_shows_the_feature_id_not_item(self):
        helps = self.all_help()
        with_flag = {n: t for n, t in helps.items() if "--feature" in t}
        self.assertTrue(with_flag, "no command takes --feature")
        for name, text in with_flag.items():
            self.assertNotRegex(text, r"--feature\s+ITEM\b", f"{name}: --feature ITEM")
            self.assertRegex(text, r"--feature\s+F-NNN\b", f"{name}: --feature F-NNN not shown")

    def test_s6_help_names_the_item_flag(self):
        text = self.cmd("task", "--help")[1]
        self.assertRegex(text, r"--item\s+ITEM")

    def test_s6_messages_of_a_build_are_free_of_avoided_words(self):
        home = self.building()
        outputs = {}
        for argv in (("task", home, "--item", "S9", "--role", "Tester"),
                     ("task", home, "--item", "S1", "--role", "Juggler"),
                     ("task", home, "--item", "S1", "--role", "Tester"),
                     ("guard", home, "--item", "S1"),
                     ("guard", home, "--item", "S9"),
                     ("plan", home),
                     ("cost", home), ("next",), ("status",), ("check",), ("stage", home),
                     ("log", "x", "--phase", "PLAN"),
                     ("add-question", "--feature", home, "--item", "S2", "--title", "Which columns?"),
                     ("task", home, "--item", "S2", "--role", "Tester"),
                     ("checklist", home), ("lesson", "x", "--feature", "F-999"),
                     ("retro", "F-999"), ("cost", "F-999"), ("task", "mvp", "--role", "Tester", "--item", "S1")):
            outputs[" ".join(argv)] = self.cmd(*argv)[1]
        bad = {k: avoided(v) for k, v in outputs.items() if avoided(v)}
        self.assertEqual(bad, {}, "avoided words in messages")

    def test_s6_next_and_status_say_item(self):
        home = self.building()
        out = self.ok("next")
        self.assertIn("item S1: the tester writes its failing tests", out)

    def test_s6_a_refusal_for_a_paused_item_says_item(self):
        home = self.building()
        self.ok("add-question", "--feature", home, "--item", "S2", "--title", "Which columns?")
        self.assertIn("item S2 is paused by", self.cmd("task", home, "--item", "S2", "--role", "Tester")[1])

    def test_s6_an_unknown_item_is_named_an_item(self):
        home = self.building()
        code, out = self.cmd("task", home, "--item", "S9", "--role", "Tester")
        self.assertEqual(code, 1)
        self.assertIn("no item 'S9'", out)


# ====================================================================== point 7: the retro says question
class TestRetro(Base):
    def test_s6_the_retro_heading_says_questions_that_reached_build(self):
        home = self.building()
        self.ok("add-question", "--feature", home, "--item", "S1", "--title", "What happens to a duplicate name?")
        self.ok("retro", home)
        text = (self.root / "build" / home / "retro.md").read_text(encoding="utf-8")
        self.assertIn("## Questions that reached build", text)
        self.assertIn("What happens to a duplicate name? (build S1, open)", text)
        self.assertEqual(avoided(text), [])

    def test_s6_the_retro_template_has_the_new_heading(self):
        text = text_of("templates/retro.md")
        self.assertIn("## Questions that reached build", text)
        self.assertNotIn("Gaps that reached build", text)

    def test_s6_the_retro_counts_rounds_by_item(self):
        home = self.building()
        self.ok("log", "Fixed", "--kind", "build", *self.flag(home), "--item", "S1", "--phase", "BUILD",
                "--agent", "chef:builder", "--status", "done", "--round", "2")
        self.ok("retro", home)
        text = (self.root / "build" / home / "retro.md").read_text(encoding="utf-8")
        self.assertIn("- S1: 2", text)
        self.assertNotIn("No slice logged", text)


# ====================================================================== point 9: the new lines, and old and new together
class TestLogLines(Base):
    def test_s6_a_line_of_a_feature_stores_feature_and_item(self):
        home = self.building()
        self.ok("log", "Writing tests", "--kind", "build", "--feature", home, "--phase", "TESTS", "--item", "S1")
        e = self.events()[-1]
        self.assertEqual((e["feature"], e["item"]), ("F-001", "S1"))
        self.assertNotIn("slice", e)
        self.assertNotIn("milestone", e)

    def test_s6_a_line_of_the_mvp_stores_milestone_and_item(self):
        home = self.building("mvp")
        self.ok("log", "Writing tests", "--kind", "build", "--milestone", "mvp", "--phase", "TESTS", "--item", "S1")
        e = self.events()[-1]
        self.assertEqual((e["milestone"], e["item"]), ("mvp", "S1"))
        self.assertNotIn("slice", e)
        self.assertNotIn("feature", e)

    def test_s6_a_line_without_an_item_stores_only_its_home(self):
        home = self.building()
        self.ok("log", "Plan ready", "--kind", "build", "--feature", home, "--phase", "PLAN")
        e = self.events()[-1]
        self.assertEqual(e["feature"], "F-001")
        self.assertNotIn("item", e)

    def test_s6_no_command_writes_the_old_keys(self):
        home = self.building()
        self.ok("task", home, "--role", "Planner")
        self.ok("task", home, "--item", "S1", "--role", "Tester")
        self.ok("log", "Tests", "--kind", "build", "--feature", home, "--phase", "TESTS", "--item", "S1",
                "--agent", "chef:tester", "--status", "done", "--tokens", "100")
        self.ok("lesson", "Ask early.", "--feature", home)
        self.ok("retro", home)
        self.ok("stage", home)
        bad = []
        for e in self.events():
            if "slice" in e:
                bad.append(("slice key", e["text"]))
            if e.get("item") == "mvp" or re.fullmatch(r"F-\d{3}", str(e.get("item", ""))):
                bad.append(("item holds a home", e["text"]))
            if e["kind"] != "start" and not ({"feature", "milestone"} & set(e)):
                bad.append(("no home", e["text"]))
        self.assertEqual(bad, [])

    def test_s6_a_stage_move_stores_its_home_as_feature(self):
        self.ok("init", "--name", "Sample App")
        self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        fill_sections(self.root / "vision.md")
        self.ok("stage", "mvp", "exploring")
        e = [x for x in self.events() if x["kind"] == "stage"][-1]
        self.assertEqual(e["milestone"], "mvp")
        self.assertNotIn("item", e)

    def test_s6_cost_counts_old_and_new_lines_together_by_item(self):
        for home in ("F-001", "mvp"):
            with self.subTest(home=home):
                s2._rmtree(self.tmp)       # a fresh folder for each home; tearDown removes the last
                self.setUp()
                self.building(home)
                self.old_line(item=home, phase="TESTS", slice="S1", agent="chef:tester", role="Tester", model="sonnet",
                              status="done", tokens=10000, text="Tests")
                self.new_line(**self.home_key(home), item="S1", phase="BUILD", agent="chef:builder", role="Builder",
                              model="opus", status="done", tokens=5000, text="Built")
                out = self.ok("cost", home)
                self.assertIn(f"{home}: 15,000 tokens", out)
                self.assertRegex(out, r"S1\s+15,000")
                self.assertIn("by item", out)
                self.assertNotIn("by slice", out)
                self.assertRegex(out, r"Tester\s+10,000")
                self.assertRegex(out, r"Builder\s+5,000")

    def test_s6_the_retro_counts_old_and_new_lines_together(self):
        home = self.building()
        self.old_line(item=home, phase="VERIFY", slice="S1", agent="chef:qa", role="QA", model="sonnet",
                      status="failed", tokens=4000, text="Empty name accepted")
        self.new_line(feature=home, item="S1", phase="BUILD", agent="chef:builder", role="Builder", model="opus",
                      status="done", round=2, tokens=1000, text="Fixed")
        self.ok("retro", home)
        text = (self.root / "build" / home / "retro.md").read_text(encoding="utf-8")
        self.assertIn("- QA: 1 problem\n  - S1: Empty name accepted", text)
        self.assertIn("- S1: 2", text)
        self.assertIn("Total 5,000.", text)

    def test_s6_next_follows_old_and_new_lines_together(self):
        home = self.building()
        self.old_line(item=home, phase="TESTS", slice="S1", agent="chef:tester", role="Tester", model="sonnet",
                      status="working", text="Tests")
        self.assertIn("Tester at work on item S1 (Tests first); nothing waits on you", self.ok("next"))
        self.new_line(feature=home, item="S1", phase="TESTS", agent="chef:tester", role="Tester", model="sonnet",
                      status="done", text="Tests")
        self.assertIn("item S1: the builder makes its tests pass", self.ok("next"))
        self.old_line(item=home, phase="VERIFY", slice="S1", agent="chef:qa", role="QA", model="sonnet",
                      status="failed", text="Bad")
        self.assertIn("item S1: the builder fixes what QA found (round 2)", self.ok("next"))

    def test_s6_the_dashboard_counts_old_and_new_lines_together(self):
        for home in ("F-001", "mvp"):
            with self.subTest(home=home):
                s2._rmtree(self.tmp)       # a fresh folder for each home; tearDown removes the last
                self.setUp()
                self.building(home)
                self.old_line(item=home, phase="TESTS", slice="S1", agent="chef:tester", role="Tester", model="sonnet",
                              status="done", tokens=10000, text="Old tests")
                self.new_line(**self.home_key(home), item="S1", phase="BUILD", agent="chef:builder", role="Builder",
                              model="opus", status="working", text="New build")
                build = self.state()["builds"][0]
                self.assertEqual([e["text"] for e in build["trail"]], ["New build", "Old tests"])
                self.assertEqual(build["tokens"]["total"], 10000)
                agents = {m["agent"] for m in build["team"]}
                self.assertLessEqual({"chef:tester", "chef:builder"}, agents)

    def test_s6_the_dashboard_build_names_its_plan_items_and_place(self):
        home = self.building()
        self.new_line(feature=home, item="S2", phase="BUILD", agent="chef:builder", role="Builder", model="opus",
                      status="working", text="Building")
        build = self.state()["builds"][0]
        self.assertEqual([(x["id"], x["state"]) for x in build["items"]], [("S1", "done"), ("S2", "now")])
        self.assertEqual(build["place"], [2, 2])

    def test_s6_the_dashboard_state_holds_no_slice_key(self):
        home = self.building()
        self.ok("log", "Tests", "--kind", "build", "--feature", home, "--phase", "TESTS", "--item", "S1")
        build = self.state()["builds"][0]
        self.assertNotIn("slices", build)
        self.assertNotIn("slice", build)
        self.assertEqual(build["place"], [1, 2])

    def test_s6_old_lines_are_never_rewritten(self):
        home = self.building()
        self.old_line(item=home, phase="TESTS", slice="S1", agent="chef:tester", role="Tester", status="done",
                      tokens=10, text="Old")
        before = (self.root / "activity.jsonl").read_bytes()
        for argv in (("cost", home), ("next",), ("status",), ("check",)):
            self.cmd(*argv)
        self.state()
        after = (self.root / "activity.jsonl").read_bytes()
        self.assertTrue(after.startswith(before), "an old line was changed")

    def test_s6_cost_of_chefs_own_build_counts_both_kinds(self):
        """F-010's own log holds old lines (`item` F-010, `slice` S1..) and new ones (`feature` F-010, `item` S1..)."""
        product = ROOT / "product"
        if not (product / "activity.jsonl").is_file():
            self.skipTest("Chef's own product folder is not here")
        total = 0
        for line in (product / "activity.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            mine = e.get("feature") == "F-010" or (e.get("item") == "F-010" and "feature" not in e)
            n = e.get("tokens")
            if mine and isinstance(n, int) and not isinstance(n, bool) and n >= 0:
                total += n
        code, out = run("--dir", str(product), "cost", "F-010")
        self.assertEqual(code, 0, out)
        self.assertIn(f"F-010: {total:,} tokens", out)
        self.assertNotIn("by slice", out)


# ====================================================================== point 8: map becomes checklist
class TestChecklistWords(Base):
    def test_s6_the_checklist_template_is_called_checklist(self):
        self.assertTrue((ROOT / "templates" / "checklist.md").is_file(), "templates/checklist.md is missing")
        self.assertFalse((ROOT / "templates" / "map.md").exists(), "templates/map.md is still there")

    def test_s6_the_checklist_template_has_a_checklist_title(self):
        self.assertTrue(text_of("templates/checklist.md").startswith("# Checklist"))

    def test_s6_a_new_checklist_is_titled_checklist(self):
        self.ok("init", "--name", "Sample App")
        self.ok("checklist", "mvp")
        self.assertTrue((self.root / "checklists" / "mvp.md").read_text(encoding="utf-8").startswith("# Checklist"))

    def test_s6_the_readme_says_checklist(self):
        text = text_of("README.md")
        self.assertRegex(text, r"(?i)\bchecklists?\b")
        self.assertEqual(avoided(text), [])

    def test_s6_the_session_template_and_its_readme_use_subject(self):
        for rel in ("templates/session.md", "templates/product/sessions/README.md"):
            self.assertEqual(avoided(text_of(rel)), [], rel)

    def test_s6_the_product_checklists_readme_says_checklist(self):
        text = text_of("templates/product/checklists/README.md")
        self.assertRegex(text, r"(?i)checklist")
        self.assertEqual(avoided(text), [])


class TestMoveOverTitle(s2.OldLayout):
    def test_s6_a_moved_checklist_gets_the_new_title(self):
        self.ok("move-over", "--yes")
        for name in ("mvp.md", "F-002.md"):
            first = (self.root / "checklists" / name).read_text(encoding="utf-8").splitlines()[0]
            self.assertTrue(first.startswith("# Checklist"), f"checklists/{name}: {first!r}")
        self.assertIn("# Checklist: the MVP", (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8"))
        self.assertIn("# Checklist: F-002", (self.root / "checklists" / "F-002.md").read_text(encoding="utf-8"))

    def test_s6_a_moved_checklist_keeps_its_points(self):
        self.ok("move-over", "--yes")
        text = (self.root / "checklists" / "mvp.md").read_text(encoding="utf-8")
        self.assertIn("- [ ] Payment provider (Q-002)", text)
        self.assertIn("- [x] Hosting (D-001)", text)

    def test_s6_the_listing_names_the_new_title(self):
        out = self.ok("move-over")
        self.assertRegex(out, r"(?i)checklist")

    def test_s6_a_checklist_with_its_own_title_keeps_it(self):
        (self.root / "maps" / "mvp.md").write_text(
            "# Our plan\n\n| Field | Value |\n|---|---|\n| Item | mvp |\n\n## Points\n\n- [ ] A (Q-002)\n", encoding="utf-8")
        s2.git(self.project, "add", "-A")
        s2.git(self.project, "commit", "-q", "-m", "own title")
        self.ok("move-over", "--yes")
        self.assertEqual((self.root / "checklists" / "mvp.md").read_text(encoding="utf-8").splitlines()[0], "# Our plan")

    def test_s6_session_notes_and_old_reports_stay_as_written(self):
        before = self.history()
        self.ok("move-over", "--yes")
        self.assertEqual(self.history(), before)


# ====================================================================== point 11: skills and agents
class TestSkillsAndAgents(Base):
    def test_s6_the_build_skill_has_the_planner_write_numbered_items(self):
        text = text_of("skills/build/SKILL.md")
        self.assertIn("- F-NNN.n Title", text)
        self.assertNotIn("- S1 Title", text)

    def test_s6_a_changed_split_needs_a_new_yes_like_a_changed_crew(self):
        text = text_of("skills/build/SKILL.md")
        self.assertRegex(text, r"(?is)(split[^.]{0,200}new yes|new yes[^.]{0,200}split)")
        self.assertRegex(text, r"(?i)crew change[^.]*new yes")

    def test_s6_the_build_skill_reads_the_result_question(self):
        text = text_of("skills/build/SKILL.md")
        self.assertIn("Result: pass | fail | question", text)

    def test_s6_every_agent_that_gives_the_results_gives_question(self):
        bad = []
        for path in sorted((ROOT / "agents").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            if "`Result: pass`" not in text:
                continue
            if "Result: gap" in text or not re.search(r"`Result: pass`, `fail` or `question`|`Result: question`", text):
                bad.append(path.name)
        self.assertEqual(bad, [], "agents that do not offer question in place of gap")

    def test_s6_no_command_line_takes_item_for_a_feature(self):
        bad = []
        for path in sorted((ROOT / "skills").rglob("*.md")) + sorted((ROOT / "agents").glob("*.md")) + [ROOT / "README.md"]:
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if re.search(r"chef\.py\s+[a-z-]+\s+<item>", line):
                    bad.append(f"{path.relative_to(ROOT).as_posix()}:{n}")
        self.assertEqual(bad, [], "chef.py <command> <item>: it takes <milestone | feature>")

    def test_s6_skills_and_agents_say_the_stages_by_their_words(self):
        for rel in ("skills/chef/SKILL.md", "skills/status/SKILL.md", "README.md", "DESIGN.md"):
            text = text_of(rel)
            self.assertNotRegex(text, r"(?i)\bdesign locked\b|\bscope locked\b|\bscoped\b|\bdiscovering\b", rel)

    def test_s6_the_skill_of_a_question_in_build_says_open_question(self):
        text = text_of("skills/build/SKILL.md")
        self.assertRegex(text, r"(?i)open question|reports `question`")


# ====================================================================== point 12: no valid home is shown
class TestNoHome(Base):
    def question_with(self, row):
        self.ok("init", "--name", "Sample App")
        qid = self.ok("add-question", "--milestone", "mvp", "--title", "Where does this belong?")
        path = next((self.root / "questions").glob(f"{qid}*.md"))
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"^\| Milestone \| mvp \|\n", row, text, flags=re.M)
        path.write_text(text, encoding="utf-8")
        return qid

    def shown(self, qid):
        state = self.state()
        self.assertNotIn("fatal", state, state.get("fatal"))
        ids = [i["id"] for group in state["questions"] for i in group["items"]]
        return qid in ids

    def test_s6_a_question_of_an_unknown_feature_is_shown(self):
        qid = self.question_with("| Feature | F-099 |\n")
        self.assertTrue(self.shown(qid), "the open question is only counted, not shown")

    def test_s6_a_question_with_no_home_row_is_shown(self):
        qid = self.question_with("")
        self.assertTrue(self.shown(qid), "the open question is only counted, not shown")

    def test_s6_a_question_with_a_home_is_still_shown_once(self):
        self.ok("init", "--name", "Sample App")
        qid = self.ok("add-question", "--milestone", "mvp", "--title", "Which host?")
        ids = [i["id"] for g in self.state()["questions"] for i in g["items"]]
        self.assertEqual(ids.count(qid), 1)

    def test_s6_a_closed_question_with_no_home_is_not_shown(self):
        qid = self.question_with("| Feature | F-099 |\n")
        path = next((self.root / "questions").glob(f"{qid}*.md"))
        path.write_text(path.read_text(encoding="utf-8").replace("| Status | open |", "| Status | dropped |"), encoding="utf-8")
        self.assertFalse(self.shown(qid))


if __name__ == "__main__":
    unittest.main()
