"""Tests for scripts/chef.py. Run: python -m unittest discover -s tests"""
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402


def run(*argv):
    out = io.StringIO()
    code = 0
    with contextlib.redirect_stdout(out):
        try:
            chef.main(list(argv))
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
            if isinstance(exc.code, str):
                out.write(exc.code)
    return code, out.getvalue().strip()


def fill_sections(path):
    """Replace every TODO line of a template file with real text."""
    path.write_text("\n".join("Filled." if line.startswith("TODO") else line
                              for line in path.read_text().splitlines()) + "\n")


def set_criteria(path, fid, text="Given a user, when they sign in, then they see home."):
    """Give a feature file one item with one real criterion, whatever its template looks like (F-010 S2)."""
    body = path.read_text(encoding="utf-8")
    new = f"## Items\n\n### {fid}.1 Item\n\n- **AC-001** {text}\n\n"
    path.write_text(re.sub(r"^## (?:Acceptance criteria|Items)\n.*?(?=^## )", lambda m: new, body, flags=re.M | re.S),
                    encoding="utf-8")


def set_screens(path, value="no"):
    """Say in a feature file whether the feature has screens: a `| Screens | yes |` or `| Screens | no |` row (F-010 S3)."""
    body = re.sub(r"^\| Screens \|.*\n", "", path.read_text(encoding="utf-8"), flags=re.M)
    path.write_text(body.replace("| Decisions |", f"| Screens | {value} |\n| Decisions |", 1), encoding="utf-8")


def write_plan(cmd, root, item, ids=("S1", "S2")):
    """The planner's plan for `item` (mvp or F-NNN, at building) lists items `ids`, and the owner approves it (F-010 S3 round 3)."""
    code, out = cmd("plan", item)
    assert code == 0, out
    path = Path(root) / "build" / item / "plan.md"
    text = path.read_text(encoding="utf-8").replace("## Items\n", "## Items\n\n" + "".join(f"- {i} Item {i} - a thing\n" for i in ids), 1)
    path.write_text(re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", text, flags=re.M), encoding="utf-8")
    cmd("plan", item, "--approve")                       # best effort: the plan lists the items either way


def screen_text(item, status="approved", name="Home"):
    """A screen file for the MVP (`mvp`) or a feature (`F-001`), stored as Milestone: or Feature: (AC-020)."""
    key = "Milestone" if item == "mvp" else "Feature"
    return f"# {name}\n\n| Field | Value |\n|---|---|\n| Status | {status} |\n| {key} | {item} |\n"


class ChefTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "product"
        self.dir = str(self.root)
        self.assertEqual(run("--dir", self.dir, "init", "--name", "Sample App")[0], 0)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def approve_plan(self, item):
        """The planner writes the plan, fills a model for every role, and the owner says yes."""
        self.assertEqual(self.cmd("plan", item)[0], 0)
        path = self.root / "build" / item / "plan.md"
        path.write_text(re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", path.read_text(), flags=re.M))
        self.assertEqual(self.cmd("plan", item, "--approve")[0], 0)

    def cmd(self, *argv):
        return run("--dir", self.dir, *argv)

    def q(self, *extra):
        return self.cmd("add-question", "--milestone", "mvp", "--title", "Which language?", *extra)[1]

    def stage(self, item="mvp"):
        return chef.Product(self.dir).stage(item)

    def set_stage(self, item, stage):
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][item] = stage
        (self.root / "product.json").write_text(json.dumps(meta))

    def feature_with_criteria(self, label):
        fid = self.cmd("add-feature", "--title", "Sign in", "--label", label, "--goal", "People get in.")[1]
        set_criteria(next((self.root / "features").glob(f"{fid}*.md")), fid)
        return fid

    def make_scope_ready(self):
        """Everything /chef:approve mvp needs, once the MVP is shaping."""
        fill_sections(self.root / "mvp.md")
        self.feature_with_criteria("MVP")
        (self.root / "toolset.json").write_text('{"stack": ["python"]}')
        self.write_map("mvp", "- [x] Language (" + self.accepted_decision() + ")")

    def accepted_decision(self):
        return self.cmd("add-decision", "--title", "Python", "--decision", "Python.", "--accepted")[1]

    def write_map(self, item, *points):
        self.assertEqual(self.cmd("checklist", item)[0], 0)
        path = self.root / "checklists" / f"{item}.md"
        path.write_text(path.read_text() + "\n".join(points) + "\n")

    def start_discovery(self):
        fill_sections(self.root / "vision.md")
        self.assertEqual(self.cmd("stage", "mvp", "exploring")[0], 0)

    def start_shaping(self):
        self.start_discovery()
        self.set_stage("mvp", "shaping")

    # -------------------------------------------------------------- records
    def test_init_creates_skeleton(self):
        meta = json.loads((self.root / "product.json").read_text())
        self.assertEqual(meta["stages"], {"mvp": "idea"})
        self.assertIn("Sample App", (self.root / "mvp.md").read_text())
        self.assertFalse((self.root / "gates.md").exists())
        self.assertEqual(self.cmd("check")[0], 0)

    def test_ids_increase(self):
        self.assertEqual(self.q(), "Q-001")
        self.assertEqual(self.q(), "Q-002")

    def test_proposed_then_accepted(self):
        qid = self.q("--blocking")
        did = self.cmd("add-decision", "--title", "Use Python", "--decision", "Python.", "--answers", qid)[1]
        p = chef.Product(self.dir)
        self.assertEqual(p.items("Q")[0]["Status"], "discussing")
        self.assertEqual(p.items("D")[0]["Status"], "proposed")
        self.cmd("accept", did)
        p = chef.Product(self.dir)
        self.assertEqual(p.items("Q")[0]["Status"], "decided")
        self.assertEqual(p.items("Q")[0]["Answered by"], did)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_later_feature_gets_a_stage_mvp_feature_does_not(self):
        later = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        mvp = self.cmd("add-feature", "--title", "Home", "--label", "MVP")[1]
        self.assertEqual(self.stage(later), "idea")
        self.assertIsNone(self.stage(mvp))
        self.assertNotEqual(self.cmd("stage", mvp)[0], 0)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_drop_keeps_the_file_and_the_id(self):
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        self.assertEqual(self.cmd("drop", fid, "--reason", "not worth it")[0], 0)
        p = chef.Product(self.dir)
        self.assertIsNone(p.stage(fid))
        self.assertEqual(p.state(fid), "dropped")
        self.assertIn("not worth it", p.meta["dropped"][fid])
        self.assertEqual(self.cmd("add-feature", "--title", "Import", "--label", "later")[1], "F-002")
        self.assertEqual(self.cmd("check")[0], 0)
        self.assertIn("dropped", self.cmd("status")[1])

    def test_drop_refused_once_settled(self):
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        self.set_stage(fid, "settled")
        self.assertNotEqual(self.cmd("drop", fid, "--reason", "x")[0], 0)

    def test_missing_vision_or_mvp_never_passes(self):
        (self.root / "vision.md").unlink()
        code, out = self.cmd("stage", "mvp", "exploring")
        self.assertEqual(code, 1)
        self.assertIn("file missing", out)
        self.assertEqual(self.next()[0], "/chef:vision")
        self.assertIn("vision.md is missing", self.cmd("check")[1])

    def test_bad_product_json_gives_a_clear_message(self):
        meta = self.root / "product.json"
        meta.write_text("{bad")
        code, out = self.cmd("status")
        self.assertEqual(code, 1)
        self.assertIn("not valid JSON", out)
        meta.write_text('\ufeff{"name": "Sample App", "stages": {"mvp": "cooking"}}', encoding="utf-8")
        for argv in (("status",), ("next",), ("dashboard",), ("stage", "mvp")):
            code, out = self.cmd(*argv)
            self.assertEqual(code, 1, argv)
            self.assertIn("unknown stages", out, argv)
        self.assertIn("cooking", self.cmd("check")[1])

    def test_accept_writes_nothing_if_a_question_is_broken(self):
        qid = self.q()
        path = next((self.root / "questions").glob("Q-001*.md"))
        path.write_text(path.read_text().replace("| Answered by | - |\n", ""))
        did = self.cmd("add-decision", "--title", "Use Python", "--decision", "Python.", "--answers", qid)[1]
        self.assertNotEqual(self.cmd("accept", did)[0], 0)
        self.assertEqual(chef.Product(self.dir).items("D")[0]["Status"], "proposed")

    def test_init_refuses_a_folder_with_files(self):
        other = self.tmp / "notes"
        other.mkdir()
        (other / "README.md").write_text("mine")
        self.assertNotEqual(run("--dir", str(other), "init", "--name", "X")[0], 0)
        self.assertEqual((other / "README.md").read_text(), "mine")

    def test_product_folder_ignores_dashboard(self):
        self.assertEqual((self.root / ".gitignore").read_text().split(), ["dashboard.html", "activity.jsonl"])

    def test_check_catches_decided_without_decision(self):
        self.q()
        path = next((self.root / "questions").glob("Q-001*.md"))
        path.write_text(chef.set_field(path.read_text(), "Status", "decided"))
        code, out = self.cmd("check")
        self.assertNotEqual(code, 0)
        self.assertIn("no accepted decision", out)

    def test_check_catches_unknown_reference(self):
        self.q("--context", "Depends on Q-099.")
        code, out = self.cmd("check")
        self.assertNotEqual(code, 0)
        self.assertIn("Q-099", out)

    def test_check_catches_bad_stage_and_label(self):
        self.set_stage("mvp", "cooking")
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        path = next((self.root / "features").glob(f"{fid}*.md"))
        path.write_text(path.read_text().replace("| Label | later |", "| Label | soon |"))
        code, out = self.cmd("check")
        self.assertNotEqual(code, 0)
        self.assertIn("cooking", out)
        self.assertIn("soon", out)

    # -------------------------------------------------------------- stages
    def test_moves_one_stage_at_a_time(self):
        fill_sections(self.root / "vision.md")
        code, out = self.cmd("stage", "mvp", "settled")
        self.assertNotEqual(code, 0)
        self.assertIn("one stage at a time", out)
        self.assertEqual(self.stage(), "idea")

    def test_discovery_needs_a_vision(self):
        code, out = self.cmd("stage", "mvp", "exploring")
        self.assertEqual(code, 1)
        self.assertIn("MISSING vision filled in", out)
        self.start_discovery()
        self.assertEqual(self.stage(), "exploring")

    def test_scope_refused_says_what_is_missing(self):
        self.start_shaping()
        self.q("--blocking")
        code, out = self.cmd("stage", "mvp", "settled")
        self.assertEqual(code, 1)
        for missing in ("mvp.md filled in", "no MVP feature yet", "toolset.json", "Q-001"):
            self.assertIn(missing, out)
        self.assertEqual(self.stage(), "shaping")

    def test_settling_passes_when_ready(self):
        self.start_shaping()
        self.make_scope_ready()
        self.assertEqual(self.cmd("stage", "mvp", "settled")[0], 0)
        self.assertEqual(self.stage(), "settled")

    # -------------------------------------------------------------- the checklist and gaps
    def test_settling_needs_a_checklist_with_nothing_open(self):
        self.start_shaping()
        self.make_scope_ready()
        path = self.root / "checklists" / "mvp.md"
        path.write_text(path.read_text() + "- [ ] Payments (" + self.q() + ")\n")
        code, out = self.cmd("stage", "mvp", "settled")
        self.assertEqual(code, 1)
        self.assertRegex(out, r"no open point on the \w+ \(Payments")
        did = self.cmd("add-decision", "--title", "Card", "--decision", "Cards.", "--answers", "Q-001", "--accepted")[1]
        self.assertIn(f"Q-001 is decided by {did}: mark it [x]", self.cmd("checklist", "mvp")[1])
        path.write_text(path.read_text().replace("- [ ] Payments (Q-001)", "- [x] Payments (Q-001)"))
        code, out = self.cmd("stage", "mvp", "settled")                        # settled, but no decision named
        self.assertIn("every settled point names an accepted decision (Payments", out)
        path.write_text(path.read_text().replace("Payments (Q-001)", f"Payments ({did})"))
        self.assertEqual(self.cmd("stage", "mvp", "settled")[0], 0)
        path.unlink()
        self.set_stage("mvp", "shaping")
        code, out = self.cmd("stage", "mvp", "settled")
        self.assertEqual(code, 1)
        self.assertIn("checklists/mvp.md", out)

    def test_a_small_feature_needs_no_checklist_a_complex_one_does(self):
        self.set_stage("mvp", "shipped")
        small = self.cmd("add-feature", "--title", "Blue button", "--label", "later", "--goal", "Bluer.", "--size", "small")[1]
        big = self.cmd("add-feature", "--title", "Payments", "--label", "later", "--goal", "Pay.")[1]
        for fid in (small, big):
            path = next((self.root / "features").glob(f"{fid}*.md"))
            set_criteria(path, fid, "Given a, when b, then c.")
            set_screens(path, "no")
            self.set_stage(fid, "shaping")
        self.assertEqual(self.cmd("stage", small, "settled")[0], 0)
        code, out = self.cmd("stage", big, "settled")
        self.assertEqual(code, 1)
        self.assertIn(f"checklists/{big}.md written", out)
        self.write_map(big, f"- [x] Provider ({self.accepted_decision()})")
        self.assertEqual(self.cmd("stage", big, "settled")[0], 0)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_a_question_found_during_build_pauses_the_item_until_settled(self):
        fill_sections(self.root / "vision.md")
        self.set_stage("mvp", "building")
        write_plan(self.cmd, self.root, "mvp")                   # a plan that lists S1 and S2: --item is for a running build
        self.assertNotEqual(self.cmd("add-question", "--milestone", "mvp", "--item", "S2", "--title", "a|b")[0], 0)
        code, out = self.cmd("add-question", "--milestone", "mvp", "--item", "S2", "--title", "What happens on a refund?")
        self.assertEqual(code, 0, out)
        qid = out.splitlines()[0]
        p = chef.Product(self.dir)
        q = p.items("Q")[0]
        self.assertEqual((q["id"], q["Milestone"], q["Found in"], q["Blocking"]), (qid, "mvp", "build S2", "yes"))
        self.assertNotIn("Item", q)
        self.assertIn(f"- [ ] What happens on a refund? ({qid})", (self.root / "checklists" / "mvp.md").read_text())
        self.assertEqual(chef.next_move(p)[0], "/chef:explore mvp")
        self.assertTrue(any(qid in w for w in chef.waiting_on_owner(p)))
        self.assertIn(qid, self.cmd("stage", "mvp")[1])
        self.cmd("add-decision", "--title", "Refunds", "--decision", "Full refund.", "--answers", qid, "--accepted")
        self.assertNotIn(qid, self.cmd("stage", "mvp")[1])
        self.assertEqual(self.cmd("check")[0], 0)

    def test_design_needs_approved_system_and_screens(self):
        self.set_stage("mvp", "designing")
        code, out = self.cmd("stage", "mvp", "designed")
        self.assertEqual(code, 1)
        self.assertIn("design system approved", out)
        design = self.root / "design"
        (design / "system.md").write_text((chef.KIT / "templates" / "design-system.md").read_text().replace("draft", "approved"))
        (design / "home.md").write_text(screen_text("mvp", "draft"))
        self.assertIn("pending: home", self.cmd("stage", "mvp", "designed")[1])
        (design / "home.md").write_text(screen_text("mvp", "approved"))
        self.assertEqual(self.cmd("stage", "mvp", "designed")[0], 0)

    def test_a_feature_with_screens_no_needs_neither_screens_nor_design_system(self):
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        path = next((self.root / "features").glob(f"{fid}*.md"))
        path.write_text(path.read_text().replace("| Decisions | - |", "| Decisions | - |\n| Screens | no |"))
        self.set_stage(fid, "designing")
        code, out = self.cmd("stage", fid, "designed")
        self.assertEqual(code, 0, out)

    def test_feature_build_waits_for_mvp(self):
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        self.set_stage(fid, "designed")
        code, out = self.cmd("stage", fid, "building")
        self.assertEqual(code, 1)
        self.assertIn("the MVP is shipped", out)
        self.set_stage("mvp", "shipped")
        self.assertEqual(self.cmd("stage", fid, "building")[0], 0)

    def test_ship_needs_summary(self):
        self.set_stage("mvp", "building")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)
        (self.root / "build" / "mvp").mkdir(parents=True)
        (self.root / "build" / "mvp" / "summary.md").write_text("# Build summary: mvp\n")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)            # the plan and crew are not approved
        self.approve_plan("mvp")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)            # no retro yet
        self.cmd("retro", "mvp")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 0)

    # -------------------------------------------------------------- next move
    def next(self):
        return chef.next_move(chef.Product(self.dir))

    def test_next_move_follows_the_flow(self):
        self.assertEqual(self.next()[0], "/chef:vision")
        fill_sections(self.root / "vision.md")
        self.assertEqual(self.next()[0], "/chef:explore mvp")
        self.cmd("stage", "mvp", "exploring")
        self.set_stage("mvp", "shaping")
        self.make_scope_ready()
        self.assertEqual(self.next()[0], "/chef:approve mvp")
        self.assertIn("mvp: ready to be settled (/chef:approve mvp)", chef.waiting_on_owner(chef.Product(self.dir)))
        self.cmd("stage", "mvp", "settled")
        self.assertEqual(self.next()[0], "/chef:design system")

    def test_next_move_after_mvp_ships(self):
        fill_sections(self.root / "vision.md")
        self.set_stage("mvp", "shipped")
        self.assertEqual(self.next()[0], "/chef:idea")
        fid = self.cmd("add-feature", "--title", "Export", "--label", "later")[1]
        self.assertEqual(self.next()[0], f"/chef:explore {fid}")

    def test_next_move_puts_waiting_decision_first(self):
        fill_sections(self.root / "vision.md")
        self.cmd("add-decision", "--title", "Use Python", "--decision", "Python.", "--answers", self.q())
        self.assertEqual(self.next(), ("/chef:explore mvp", "D-001 (Use Python) waits for your yes or no"))

    # -------------------------------------------------------------- dashboard
    def test_dashboard_escapes_and_shows_next_move(self):
        self.cmd("add-question", "--milestone", "mvp", "--title", "<script>alert(1)</script>")
        self.assertEqual(self.cmd("dashboard")[0], 0)
        page = (self.root / "dashboard.html").read_text()
        self.assertNotIn("<script>alert", page)
        self.assertIn("\\u003cscript\\u003ealert", page)     # in the state, escaped for a <script> element
        self.assertIn("Next move", page)                    # the no-JavaScript fallback
        self.assertIn("/chef:vision", page)
        urls = [u for u in re.findall(r"https?://[^\s\"'<>)]+", page) if not u.startswith("http://www.w3.org/")]
        self.assertEqual(urls, [])                          # offline: nothing loaded from anywhere
        self.assertNotIn(">---<", page)                     # table separators are not topics

    def test_dashboard_has_a_theme_switch(self):
        self.cmd("dashboard")
        page = (self.root / "dashboard.html").read_text()
        self.assertIn("toggleTheme", page)
        self.assertIn(':root[data-theme="light"]', page)                   # dark by default, light on request
        self.assertIn("localStorage.getItem('chef-theme')==='light'", page)  # restored before the first paint
        self.assertNotIn("data-accent", page)                               # only light and dark
        css = (chef.DASH / "app.css").read_text()
        dark = re.search(r":root\{color-scheme:dark;([^}]*)\}", css).group(1)
        light = re.search(r':root\[data-theme="light"\]\{color-scheme:light;([^}]*)\}', css).group(1)
        names = lambda block: sorted(re.findall(r"(--[a-z-]+):", block))
        self.assertEqual(names(dark), names(light))                         # every colour defined in both themes

    # -------------------------------------------------------------- deps and settings
    def test_deps_reports_missing(self):
        home = self.tmp / "home"
        (home / ".claude").mkdir(parents=True)
        (home / ".claude" / "settings.json").write_text(json.dumps({"enabledPlugins": {"caveman@chef": True}}))
        with mock.patch.dict(os.environ, {"HOME": str(home), "PATH": ""}):
            code, out = run("deps", "--project", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("OK      plugin caveman", out)
        self.assertIn("MISSING plugin ponytail: it comes with Chef", out)
        self.assertIn("MISSING plugin mattpocock-skills", out)
        self.assertNotIn("plugin ecc", out)                                      # ECC is in the catalogue
        self.assertNotIn("Graphify", out)

    def test_settings_merge_keeps_owner_choices(self):
        (self.tmp / ".claude").mkdir()
        (self.tmp / ".claude" / "settings.json").write_text(json.dumps(
            {"env": {"PONYTAIL_DEFAULT_MODE": "lite", "GATEGUARD_EXEMPT_GLOBS": "docs/**"}, "model": "x"}))
        self.assertEqual(self.cmd("settings", "--project", str(self.tmp))[0], 0)
        data = json.loads((self.tmp / ".claude" / "settings.json").read_text())
        self.assertEqual(data["env"]["PONYTAIL_DEFAULT_MODE"], "lite")
        self.assertEqual(data["env"]["GATEGUARD_EXEMPT_GLOBS"], "docs/**,product/**")
        self.assertEqual(data["model"], "x")
        self.assertNotIn("enabledPlugins", data)                # Ponytail comes with Chef now
        self.assertIn("already in place", self.cmd("settings", "--project", str(self.tmp))[1])

    def test_settings_refuses_bad_json_and_whole_repo_exemption(self):
        (self.tmp / ".claude").mkdir()
        (self.tmp / ".claude" / "settings.json").write_text("{ // comment")
        code, out = self.cmd("settings", "--project", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("not valid JSON", out)
        (self.tmp / ".claude" / "settings.json").write_text("{}")
        code, out = run("--dir", str(self.tmp), "settings", "--project", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertEqual(json.loads((self.tmp / ".claude" / "settings.json").read_text()), {})

    def test_settings_removes_only_the_ponytail_entry_an_earlier_chef_wrote(self):
        settings = self.tmp / ".claude" / "settings.json"
        settings.parent.mkdir()

        def run_with(markets, plugins):
            settings.write_text(json.dumps({"extraKnownMarketplaces": markets, "enabledPlugins": plugins}))
            out = self.cmd("settings", "--project", str(self.tmp))[1]
            return out, json.loads(settings.read_text())

        for source in (chef.LEGACY_PONYTAIL, {"source": "github", "repo": "DietrichGebert/ponytail"}):
            out, data = run_with({"ponytail": {"source": source}, "other": {"source": "x"}},
                                 {"ponytail@ponytail": True, "x@other": True})
            self.assertIn("now comes with Chef", out)
            self.assertEqual(data["extraKnownMarketplaces"], {"other": {"source": "x"}})
            self.assertEqual(data["enabledPlugins"], {"x@other": True})
        # an owner's own pin, another source type, or an odd shape is left alone, with a note
        for entry in ({"source": {"source": "github", "repo": "DietrichGebert/ponytail", "ref": "v9"}},
                      {"source": {"source": "git", "repo": "DietrichGebert/ponytail"}}, {"source": "./local"}, "odd"):
            out, data = run_with({"ponytail": entry}, {"ponytail@ponytail": True})
            self.assertEqual(data["extraKnownMarketplaces"]["ponytail"], entry)
            self.assertIn("disable one", out)

    def test_marketplace_bundles_pinned_plugins_as_dependencies(self):
        plugin = json.loads((chef.KIT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((chef.KIT / ".claude-plugin" / "marketplace.json").read_text())
        names = [p["name"] for p in chef.bundled()]
        self.assertEqual(names, ["ponytail", "mattpocock-skills", "caveman"])
        self.assertEqual(sorted(plugin["dependencies"]), sorted(names))
        self.assertEqual(market["plugins"][0]["version"], plugin["version"])
        for p in market["plugins"][1:]:                       # every plugin but Chef: pinned by commit
            self.assertEqual(p["source"]["source"], "github")
            self.assertRegex(p["source"]["sha"], r"^[0-9a-f]{40}$")
            self.assertIn(p["source"]["ref"], ("v" + p["version"], p["source"]["sha"]))  # a release, or the commit
        self.assertNotIn("ecc", plugin["dependencies"])
        optional = [e["name"] for _, entries in chef.catalogue() for e in entries]
        for name in ("ecc", "frontend-design", "hallmark"):
            self.assertIn(name, optional)
            self.assertNotIn(name, plugin["dependencies"])

    def test_the_catalogue_is_complete(self):
        for category, entries in chef.catalogue():
            for e in entries:
                self.assertEqual(set(e) >= {"name", "kind", "detect", "source", "licence", "status", "install", "why"}, True, e)
                self.assertIn(e["kind"], ("plugin", "skill", "tool"))
                self.assertIn(e["status"], ("optional", "trial"))
                self.assertTrue(e["install"])

    def test_copied_ecc_parts_carry_the_notice(self):
        notice = (chef.KIT / "NOTICE-ECC.md").read_text()
        self.assertIn("c05b2d6614f62f6db0047669aa4eefb223d478f9", notice)
        for agent in ("planner", "architect", "security-reviewer", "code-reviewer", "a11y-architect", "build-error-resolver",
                      "pr-test-analyzer", "silent-failure-hunter", "database-reviewer"):
            text = (chef.KIT / "agents" / f"{agent}.md").read_text()
            self.assertIn(f"agents/{agent}.md", notice)
            self.assertIn(f"name: {agent}\n", text)
            self.assertIn("Write", re.search(r"^tools: (.*)$", text, re.M).group(1))      # it writes its report
            self.assertNotIn("PROACTIVELY", text.split("---")[1])

    def test_settings_refuses_a_comma_in_the_product_path(self):
        odd = self.tmp / "a,b"
        self.assertEqual(run("--dir", str(odd), "init", "--name", "Odd")[0], 0)
        code, out = run("--dir", str(odd), "settings", "--project", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("comma", out)
        self.assertFalse((self.tmp / ".claude" / "settings.json").exists())

    def test_repo_settings_enable_the_bundled_plugins_once(self):
        repo = json.loads((chef.KIT / ".claude" / "settings.json").read_text())
        self.assertEqual(sorted(repo["enabledPlugins"]), sorted(f"{p['name']}@chef" for p in chef.bundled()))
        self.assertEqual(list(repo["extraKnownMarketplaces"]), ["chef"])

    def test_settings_on_a_new_project(self):
        self.cmd("settings", "--project", str(self.tmp))
        data = json.loads((self.tmp / ".claude" / "settings.json").read_text())
        self.assertEqual(data["env"]["PONYTAIL_DEFAULT_MODE"], "off")
        self.assertEqual(data["env"]["GATEGUARD_EXEMPT_GLOBS"], "product/**")
        self.assertEqual((data["env"]["CAVEMAN_DEFAULT_MODE"], data["env"]["ECC_HOOKS_ENABLED"]), ("off", "false"))

    # -------------------------------------------------------------- separation
    def test_separation_flags_product_name_in_kit(self):
        p = chef.Product(self.dir)
        p.meta["name"] = "Zebrafinch"
        probe = chef.KIT / "_probe_zebrafinch.md"
        probe.write_text("mentions zebrafinch")
        try:
            self.assertTrue(any("zebrafinch" in e for e in chef.separation_problems(p)))
        finally:
            probe.unlink()


class SkillsTest(unittest.TestCase):
    def test_ten_commands_plus_the_shared_rules_skill(self):
        skills = sorted(d.name for d in (chef.KIT / "skills").iterdir() if (d / "SKILL.md").exists())
        self.assertEqual(skills, ["approve", "browser-qa", "bug", "build", "chef", "codebase-onboarding", "design",
                                  "discover", "explore", "idea", "shape", "skills", "start", "status", "vision"])
        for name in skills:
            head = (chef.KIT / "skills" / name / "SKILL.md").read_text().split("---")[1]
            self.assertIn(f"name: {name}\n", head)
            self.assertIn("description: ", head)

    def test_every_chef_py_command_named_in_skills_and_design_exists(self):
        import re
        texts = [(chef.KIT / "DESIGN.md").read_text(encoding="utf-8")] + [f.read_text(encoding="utf-8") for f in (chef.KIT / "skills").glob("*/SKILL.md")]
        named = {m for t in texts for m in re.findall(r"chef\.py ([a-z][a-z-]+)", t)} - {"commands"}  # prose
        self.assertTrue(named)
        # the design comes first: a command named in a roadmap step not yet done may not exist yet
        planned = {m for line in texts[0].splitlines() if re.match(r"\d+\. ", line) and "(done)" not in line
                   for m in re.findall(r"chef\.py ([a-z][a-z-]+)", line)}
        for name in named - planned:
            with contextlib.redirect_stderr(io.StringIO()):
                code, out = run(name, "--help")
            self.assertEqual(code, 0, f"chef.py {name} is named in the docs but does not exist")


if __name__ == "__main__":
    unittest.main()
