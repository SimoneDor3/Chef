"""New commands, the live dashboard, and end-to-end journeys: new, adopt, continue."""
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import chef  # noqa: E402
from test_chef import fill_sections, run, screen_text, set_criteria, set_screens  # noqa: E402


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.project = self.tmp / "repo"
        self.project.mkdir()
        self.root = self.project / "product"
        self.dir = str(self.root)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def cmd(self, *argv):
        return run("--dir", self.dir, *argv)

    def ok(self, *argv):
        code, out = self.cmd(*argv)
        self.assertEqual(code, 0, f"{argv}: {out}")
        return out

    def approve_plan(self, item):
        """The planner writes the plan, fills a model for every role, and the owner says yes."""
        self.assertEqual(self.cmd("plan", item)[0], 0)
        path = self.root / "build" / item / "plan.md"
        path.write_text(re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", path.read_text(), flags=re.M))
        self.assertEqual(self.cmd("plan", item, "--approve")[0], 0)

    def detect(self):
        return self.cmd("detect", "--project", str(self.project))[1].splitlines()[0]

    def set_stage(self, item, stage):
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][item] = stage
        (self.root / "product.json").write_text(json.dumps(meta))

    def events(self):
        return [json.loads(x) for x in (self.root / "activity.jsonl").read_text().splitlines()]

    def criteria(self, fid, text="Given a user, when they act, then it works."):
        set_criteria(next((self.root / "features").glob(f"{fid}*.md")), fid, text)

    # -------------------------------------------------------------- detect and scan
    def test_detect_new_adopt_continue(self):
        (self.project / "README.md").write_text("# hello\n")
        self.assertEqual(self.detect(), "new")
        (self.project / "src").mkdir()
        (self.project / "src" / "app.py").write_text("print(1)\n")
        self.assertEqual(self.detect(), "adopt")
        self.ok("init", "--name", "Sample App")
        self.assertEqual(self.detect(), "continue")

    def test_detect_ignores_generated_folders(self):
        (self.project / "node_modules" / "x").mkdir(parents=True)
        (self.project / "node_modules" / "x" / "index.js").write_text("")
        self.assertEqual(self.detect(), "new")

    def test_scan_reads_manifests(self):
        (self.project / "package.json").write_text(json.dumps(
            {"dependencies": {"react": "18", "next": "14"}, "devDependencies": {"vitest": "1", "typescript": "5"}}))
        (self.project / "api").mkdir()
        (self.project / "api" / "pyproject.toml").write_text('dependencies = ["fastapi>=0.1", "pytest"]\n')
        found = json.loads(self.cmd("scan", "--project", str(self.project))[1])
        self.assertEqual(found["stack"], ["node", "typescript", "react", "nextjs", "python", "fastapi"])
        self.assertEqual(found["tests"], ["vitest", "pytest"])
        self.assertEqual(found["manifests"], ["package.json", "api/pyproject.toml"])

    # -------------------------------------------------------------- init --keep, adopt, reopen
    def test_init_keep_adds_only_missing_files(self):
        self.root.mkdir()
        (self.root / "vision.md").write_text("old notes\n")
        self.assertIn("--keep", self.cmd("init", "--name", "Sample App")[1])
        self.ok("init", "--name", "Sample App", "--keep")
        self.assertEqual((self.root / "vision.md").read_text(), "old notes\n")
        self.assertTrue((self.root / "mvp.md").exists())

    def test_adopt_needs_vision_toolset_and_a_feature(self):
        self.ok("init", "--name", "Sample App")
        code, out = self.cmd("adopt", "--reason", "existing code")
        self.assertEqual(code, 1)
        for missing in ("vision filled in", "toolset.json", "MVP feature"):
            self.assertIn(missing, out)
        self.assertEqual(chef.Product(self.dir).stage("mvp"), "idea")

    def test_reopen_goes_one_step_back_with_a_reason(self):
        self.ok("init", "--name", "Sample App")
        self.assertEqual(self.cmd("reopen", "mvp", "--reason", "x")[0], 1)     # idea cannot be reopened
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"]["mvp"] = "designed"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.assertIn("designed -> designing", self.ok("reopen", "mvp", "--reason", "new screen"))
        meta = json.loads((self.root / "product.json").read_text())
        self.assertEqual(meta["reopened"][0]["reason"], "new screen")

    # -------------------------------------------------------------- activity log
    def test_commands_log_activity(self):
        self.ok("init", "--name", "Sample App")
        self.ok("add-feature", "--title", "Export", "--label", "later")
        self.ok("log", "Writing failing tests", "--kind", "build", "--feature", "F-001", "--phase", "TESTS",
                "--item", "1/3", "--tests", "0/4")
        kinds = [e["kind"] for e in self.events()]
        self.assertEqual(kinds, ["start", "feature", "build"])
        self.assertEqual(self.events()[-1]["phase"], "TESTS")
        self.assertNotIn("round", self.events()[-1])
        self.assertEqual(self.cmd("log", "x", "--phase", "PLAN")[0], 1)       # a phase needs an item

    def test_bad_activity_lines_are_skipped(self):
        self.ok("init", "--name", "Sample App")
        with (self.root / "activity.jsonl").open("a") as fh:
            fh.write("not json\n[1]\n")
        self.ok("log", "still fine")
        self.assertEqual([e["text"] for e in chef.events(chef.Product(self.dir))][0], "still fine")
        self.ok("dashboard")

    # -------------------------------------------------------------- skills and deps
    def test_skills_reports_curated_and_unknown_ecc_names(self):
        self.ok("init", "--name", "Sample App")
        home = self.tmp / "home"
        ecc = home / ".claude" / "plugins" / "market" / "ecc"
        (ecc / ".claude-plugin").mkdir(parents=True)
        (ecc / "agents").mkdir()
        (ecc / "agents" / "python-reviewer.md").write_text("")
        (ecc / "skills" / "python-patterns").mkdir(parents=True)
        (ecc / "skills" / "python-patterns" / "SKILL.md").write_text("")
        wayfinder = home / ".claude" / "plugins" / "cache" / "chef" / "mattpocock-skills" / "skills" / "engineering" / "wayfinder"
        wayfinder.mkdir(parents=True)
        (wayfinder / "SKILL.md").write_text("")
        (self.project / ".claude" / "skills" / "find-skills").mkdir(parents=True)
        (self.project / ".claude" / "skills" / "find-skills" / "SKILL.md").write_text("")
        (self.root / "toolset.json").write_text(json.dumps(
            {"ecc": {"reviewer": "python-reviewer", "build_fix": "no-such-agent", "skills": ["python-patterns"]},
             "catalogue": ["ecc", "codex", "no-such-tool"]}))
        with mock.patch.dict(os.environ, {"HOME": str(home)}):
            code, out = run("--dir", self.dir, "skills", "--project", str(self.project))
        self.assertEqual(code, 1)
        self.assertIn("OK      wayfinder", out)
        self.assertIn("OK      find-skills", out)
        self.assertIn("MISSING grilling", out)
        self.assertIn("it comes with Chef", out)
        self.assertIn("OK      ecc ", out)                                            # the catalogue, by category
        self.assertIn("-       gstack ", out)
        self.assertIn("(on trial)", out)
        self.assertIn("MISSING codex\n          /plugin marketplace add openai/codex-plugin-cc", out)
        self.assertIn("UNKNOWN no-such-tool: not in Chef's catalogue", out)
        self.assertIn("UNKNOWN ECC agent 'no-such-agent'", out)
        self.assertIn("2 of 3 found", out)

    def test_deps_names_the_fallback(self):
        home = self.tmp / "home"
        (home / ".claude").mkdir(parents=True)
        with mock.patch.dict(os.environ, {"HOME": str(home), "PATH": ""}):
            out = run("deps", "--project", str(self.project))[1]
        self.assertIn("MISSING plugin caveman: it comes with Chef", out)
        self.assertIn("until then worker agents write plainly", out)

    # -------------------------------------------------------------- dashboard
    def test_dashboard_shows_board_build_phase_and_plain_words(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export <b>", "--label", "later")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][fid] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.approve_plan(fid)
        self.ok("log", "Reviewing slice 2", "--kind", "build", "--feature", fid, "--phase", "REVIEW",
                "--item", "2/4", "--round", "2", "--tests", "9/9")
        s = chef.dashboard_state(chef.Product(self.dir))
        self.assertFalse(s["served"])
        self.assertEqual([st["stage"] for st in s["board"]], chef.STAGES)
        self.assertEqual(s["board"][0]["hint"], "captured, not explored yet")
        self.assertEqual(s["activity"][0]["text"], "Reviewing slice 2")
        build = s["builds"][0]
        self.assertEqual([st["state"] for st in build["steps"]], ["done"] * 4 + ["now", "next"])
        self.assertIn("Independent reviewers check", build["steps"][4]["info"])
        self.assertEqual((build["slice"], build["round"], build["tests"]), ([2, 4], 2, "9/9"))
        self.assertEqual(s["next"]["command"], "/chef:vision")
        self.assertEqual(s["items"]["mvp"]["checks"][0]["command"], "/chef:vision")
        page = chef.render_dashboard(chef.Product(self.dir))
        self.assertIn("Export \\u003cb\\u003e", page)                  # inside the state, a tag cannot open
        self.assertNotIn("Export <b>", page)
        self.assertIn("<noscript>", page)
        self.assertEqual([u for u in re.findall(r"https?://[^\s\"'<>)]+", page) if not u.startswith("http://www.w3.org/")], [])

    def test_dashboard_names_slices_and_titles_ids(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][fid] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.approve_plan(fid)
        plan = self.root / "build" / fid / "plan.md"
        slices = "1. **S0.1 Skeleton** - repo and CI\n2. S0.2: Login form\n   - nested note\n- `S0.3` Session cookie\n\n"
        plan.write_text(re.sub(r"## Items\n.*?(?=## Risks)", lambda m: "## Items\n\n" + slices, plan.read_text(), flags=re.S))
        self.ok("log", "Building S0.2", "--kind", "build", "--feature", fid, "--phase", "BUILD", "--item", "S0.2")
        s = chef.dashboard_state(chef.Product(self.dir))
        build = s["builds"][0]
        self.assertEqual([(x["id"], x["title"], x["state"]) for x in build["slices"]],
                         [("S0.1", "Skeleton", "done"), ("S0.2", "Login form", "now"), ("S0.3", "Session cookie", "next")])
        self.assertEqual(build["slice"], [2, 3])
        self.assertEqual(s["titles"][fid], "Export")
        self.assertTrue(s["items"][fid]["moved"] == "")                  # moved by hand here, so no stage event

    def test_dashboard_inbox_holds_only_the_owners_moves(self):
        self.ok("init", "--name", "Sample App")
        q = self.ok("add-question", "--milestone", "mvp", "--title", "Which language?", "--blocking",
                    "--options", "- Python\n- Go")
        self.ok("add-question", "--milestone", "mvp", "--title", "Which host?")           # Chef's work, not the owner's
        d = self.ok("add-decision", "--title", "Python", "--decision", "Python.", "--why", "We know it.", "--answers", q)
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][fid] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.approve_plan(fid)
        b = ("--kind", "build", "--feature", fid, "--phase", "BUILD")
        self.ok("log", "Test fails", *b, "--agent", "tdd-guide", "--status", "failed")
        self.ok("log", "Fixed the test", *b, "--agent", "silent-failure-hunter", "--status", "done")
        s = chef.dashboard_state(chef.Product(self.dir))
        decisions = [c for c in s["inbox"] if c["kind"] == "decision"]
        self.assertEqual([c["id"] for c in decisions], [d])                  # one card; the open question is not one
        card = decisions[0]
        self.assertEqual((card["why"], card["command"]), ("We know it.", "/chef:explore mvp"))
        self.assertEqual(card["questions"][0]["options"], ["Python", "Go"])  # the options sit with the proposal
        problem = s["builds"][0]["problems"][0]
        self.assertEqual(problem["fixed"], "Fixed the test")                 # a fixed failure is no longer an alarm
        self.assertNotIn("failed", [m["state"] for m in s["builds"][0]["team"]])

    def test_dashboard_shows_which_agent_works_on_each_step(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][fid] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        (self.root / "toolset.json").write_text('{"ecc": {"reviewer": "python-reviewer"}}')
        b = ("--kind", "build", "--feature", fid)
        self.ok("log", "Plan ready", *b, "--phase", "PLAN", "--agent", "planner", "--model", "opus", "--status", "done",
                "--tokens", "1200")
        self.approve_plan(fid)
        self.ok("log", "Writing tests", *b, "--phase", "TESTS", "--agent", "tdd-guide", "--model", "sonnet")
        self.ok("log", "Second opinion", *b, "--phase", "TESTS", "--agent", "silent-failure-hunter")
        self.assertEqual(self.cmd("log", "x", *b, "--agent", "planner")[0], 1)     # an agent needs a step
        build = chef.dashboard_state(chef.Product(self.dir))["builds"][0]
        team = {m["agent"]: m for m in build["team"]}
        steps = {st["key"]: st for st in build["steps"]}
        self.assertTrue(steps["PLAN"]["start"] <= steps["TESTS"]["start"])       # when each step began, for durations
        self.assertEqual(steps["VERIFY"]["start"], "")
        self.assertEqual(team["planner"]["last"], "Plan ready")                  # done agents keep their last word
        self.assertTrue(team["tdd-guide"]["since"])                              # how long it has been working
        self.assertEqual([e["text"] for e in build["trail"]], ["Second opinion", "Writing tests", "Plan ready"])
        self.assertEqual((team["planner"]["model"], team["planner"]["state"], team["planner"]["doing"]), ("opus", "done", ""))
        self.assertEqual((team["tdd-guide"]["model"], team["tdd-guide"]["state"]), ("sonnet", "working"))
        self.assertEqual(team["tdd-guide"]["doing"], "Writing tests")             # what it is doing now
        self.assertEqual((team["planner"]["phase"], team["planner"]["tokens"]), ("PLAN", 1200))   # the live map
        self.assertTrue(team["planner"]["end"])                                   # ended: when
        self.assertEqual((team["tdd-guide"]["phase"], team["tdd-guide"]["end"]), ("TESTS", ""))
        self.assertEqual(team["silent-failure-hunter"]["doing"], "Second opinion")
        self.assertEqual(team["silent-failure-hunter"]["role"], "Extra reviewer")
        self.assertIn("python-reviewer", team)                                    # from toolset.json
        self.assertEqual((team["chef:builder"]["state"], team["chef:builder"]["model"]), ("not started", "sonnet"))  # from the crew
        self.assertEqual(chef.role_of({"agent": "go-reviewer"}), "Language reviewer")
        self.assertEqual(chef.role_of({"agent": "go-build-resolver"}), "Builder")
        self.assertEqual(chef.role_of({"phase": "VERIFY"}), "Tester")
        self.assertEqual(chef.role_of({"agent": "chef:code-reviewer"}), "Language reviewer")   # as in the default crew
        self.assertEqual(chef.role_of({"agent": "ponytail-review"}), "Code reviewer")
        self.assertEqual(chef.role_of({"agent": "my-checker"}, {"my-checker": "Code reviewer"}), "Code reviewer")  # the crew wins
        self.assertEqual(chef.role_of({"agent": "my-checker", "role": "QA"}, {"my-checker": "Code reviewer"}), "QA")

    def test_dashboard_names_reviewers_by_their_role_in_the_crew(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"][fid] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.approve_plan(fid)
        path = self.root / "build" / fid / "plan.md"         # the planner puts a reviewer of its own in the crew
        path.write_text(path.read_text().replace("| Code reviewer | ponytail-review |", "| Code reviewer | simple-checker |"))
        self.ok("plan", fid, "--approve")
        b = ("--kind", "build", "--feature", fid, "--phase", "REVIEW")
        self.ok("log", "Checks the code stays simple", *b, "--agent", "simple-checker", "--tokens", "10")
        self.ok("log", "Checks the language", *b, "--agent", "chef:code-reviewer", "--tokens", "20")
        build = chef.dashboard_state(chef.Product(self.dir))["builds"][0]
        roles = {m["agent"]: m["role"] for m in build["team"]}
        self.assertEqual(roles["simple-checker"], "Code reviewer")
        self.assertEqual(roles["chef:code-reviewer"], "Language reviewer")
        self.assertEqual(dict(build["tokens"]["roles"]), {"Language reviewer": 20, "Code reviewer": 10})

    def test_dashboard_shows_a_fix_message_for_a_broken_product(self):
        self.ok("init", "--name", "Sample App")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"]["mvp"] = "bogus"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.assertIn("unknown stages", chef.dashboard_state(chef.Product(self.dir))["fatal"])
        self.assertIn("unknown stages", chef.render_dashboard(chef.Product(self.dir)))

    def test_live_server_pushes_changes(self):
        self.ok("init", "--name", "Sample App")
        server = chef.make_server(self.dir, port=0, interval=0.05)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"
        try:
            page = urllib.request.urlopen(base + "/").read().decode()
            self.assertIn('"served": true', page)
            self.assertIn("EventSource", page)
            state = json.loads(urllib.request.urlopen(base + "/state.json").read())
            self.assertEqual(state["next"]["command"], "/chef:vision")
            self.assertTrue(state["served"])                                # live, unlike a snapshot
            stream = urllib.request.urlopen(base + "/events", timeout=5)
            self.assertEqual(stream.readline().strip(), b"retry: 1500")
            self.assertEqual(stream.readline().strip(), b"event: ready")
            stream.readline(), stream.readline()
            time.sleep(0.2)
            self.ok("log", "something happened")
            self.assertEqual(stream.readline().strip(), b"event: change")
            stream.close()
            self.assertEqual(urllib.request.urlopen(base + "/").status, 200)
            evil = urllib.request.Request(base + "/state.json", headers={"Host": "evil.example:80"})
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(evil)
        finally:
            server.stopping = True
            server.shutdown()
            server.server_close()

    # -------------------------------------------------------------- journeys
    def test_journey_new_product_to_shipped_mvp_and_a_feature(self):
        self.assertEqual(self.detect(), "new")
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], "/chef:explore mvp")
        self.ok("stage", "mvp", "exploring")
        self.set_stage("mvp", "shaping")
        fill_sections(self.root / "mvp.md")
        q = self.ok("add-question", "--milestone", "mvp", "--title", "Which language?", "--blocking")
        d = self.ok("add-decision", "--title", "Python", "--decision", "Python.", "--answers", q, "--accepted")
        self.criteria(self.ok("add-feature", "--title", "Sign in", "--label", "MVP", "--goal", "Get in."))
        (self.root / "toolset.json").write_text('{"stack": ["python"]}')
        self.assertNotEqual(chef.next_move(chef.Product(self.dir))[0], "/chef:approve mvp")   # no checklist yet
        self.ok("checklist", "mvp")
        with (self.root / "checklists" / "mvp.md").open("a") as fh:
            fh.write(f"- [x] Language ({d})\n- [-] Offline mode (later)\n")
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], "/chef:approve mvp")
        self.ok("stage", "mvp", "settled")
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], "/chef:design system")
        system = self.root / "design" / "system.md"
        system.write_text("# Design system\n\n| Field | Value |\n|---|---|\n| Status | approved |\n")
        self.ok("stage", "mvp", "designing")
        (self.root / "design" / "home.md").write_text(screen_text("mvp"))
        self.ok("stage", "mvp", "designed")
        self.ok("stage", "mvp", "building")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)            # no build summary yet
        (self.root / "build" / "mvp").mkdir(parents=True)
        (self.root / "build" / "mvp" / "summary.md").write_text("# Build summary\n")
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)            # the crew is not approved yet
        self.approve_plan("mvp")
        self.assertIn("UI reviewer", (self.root / "build" / "mvp" / "plan.md").read_text())  # the MVP has a screen
        self.ok("retro", "mvp")
        self.ok("stage", "mvp", "shipped")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], f"/chef:explore {fid}")
        self.assertEqual(self.cmd("check")[0], 0)
        self.assertEqual(self.detect(), "continue")
        self.ok("dashboard")

    def test_crew_is_decided_in_the_plan_and_approved_by_the_owner(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"].update({"mvp": "shipped", fid: "building"})
        (self.root / "product.json").write_text(json.dumps(meta))
        fill_sections(self.root / "vision.md")
        b = ("--kind", "build", "--feature", fid)
        self.ok("log", "Planning", *b, "--phase", "PLAN", "--agent", "planner")             # PLAN runs before the yes
        self.assertEqual(self.cmd("log", "Tests", *b, "--phase", "TESTS", "--agent", "tdd-guide")[0], 1)
        self.ok("plan", fid)
        path = self.root / "build" / fid / "plan.md"
        self.assertNotIn("UI reviewer", path.read_text())                                   # no screens, no UI reviewer
        path.unlink()
        (self.root / "design").mkdir(exist_ok=True)
        (self.root / "design" / "export.md").write_text(screen_text(fid, name="Export"))
        self.ok("plan", fid)
        self.assertIn("| UI reviewer | chef:a11y-architect | - |", path.read_text())            # the item has screens
        self.assertEqual(self.cmd("plan", fid, "--approve")[0], 1)                          # no model chosen yet
        path.write_text(re.sub(r"^(\| [^|]+ \| [^|]+ \| )- \|", r"\1sonnet |", path.read_text(), flags=re.M))
        p = chef.Product(self.dir)
        self.assertEqual(chef.next_move(p), (f"/chef:approve {fid}", f"the plan and crew of {fid} wait for your yes"))
        self.assertIn(f"{fid}: plan and crew to approve (/chef:approve {fid})", chef.waiting_on_owner(p))
        build = chef.dashboard_state(p)["builds"][0]
        self.assertTrue(build["plan"]["waits"])
        self.assertIn("UI reviewer", [m["role"] for m in build["team"]])
        self.ok("plan", fid, "--approve")
        self.ok("log", "Tests", *b, "--phase", "TESTS", "--agent", "tdd-guide")             # now the build runs
        path.write_text(path.read_text().replace("| Builder | chef:builder | sonnet |", "| Builder | chef:builder | haiku |"))
        self.assertEqual(self.cmd("log", "Code", *b, "--phase", "BUILD", "--agent", "chef:builder")[0], 1)  # crew changed
        self.assertIn("the crew changed since", self.ok("plan", fid))
        self.assertEqual(chef.role_of({"agent": "a11y-architect"}), "UI reviewer")

    def test_each_task_gets_a_packet_for_one_fresh_agent(self):
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"].update({"mvp": "shipped", fid: "building"})
        (self.root / "product.json").write_text(json.dumps(meta))
        self.ok("plan", fid)
        plan = self.root / "build" / fid / "plan.md"
        plan.write_text(plan.read_text().replace("## Items\n", "## Items\n\n- S1 Export button - adds export()\n- S2 CSV file - the file\n", 1))
        self.assertIn("not approved yet", self.cmd("task", fid, "--item", "S1", "--role", "Tester")[1])
        self.ok("task", fid, "--role", "Planner")                                   # the planner works before the yes
        self.approve_plan(fid)
        self.assertEqual(self.cmd("task", fid, "--item", "S9", "--role", "Tester")[0], 1)    # no such slice
        self.assertEqual(self.cmd("task", fid, "--item", "S1", "--role", "Juggler")[0], 1)   # no such role
        out = self.ok("task", fid, "--item", "S1", "--role", "tester")
        packet = self.root / "build" / fid / "tasks" / "S1-tester.md"
        self.assertIn(f"prompt: Read product/build/{fid}/tasks/S1-tester.md", out)
        text = packet.read_text()
        self.assertIn("- S1 Export button - adds export()", text)
        self.assertIn(f"product/features/{fid}-export.md", text)
        self.assertIn("the builder's work", text)                                     # blind to the builder
        self.assertIn(f"Write `product/build/{fid}/reports/S1-tester.md`", text)
        e = self.events()[-1]
        self.assertEqual((e["phase"], e["role"], e["agent"], e["status"], e["slice"]), ("TESTS", "Tester", "chef:tester", "working", "S1"))
        self.assertIn("S1", json.loads((self.root / "build" / fid / "items.json").read_text()))
        self.assertFalse((self.root / "build" / fid / "slices.json").exists())
        self.ok("task", fid, "--item", "S1", "--role", "Builder", "--round", "2", "--input", "product/build/x.md")
        text = (self.root / "build" / fid / "tasks" / "S1-builder-r2.md").read_text()
        self.assertIn("Never edit, add or delete a test file", text)
        self.assertIn("product/build/x.md (input for this round)", text)
        self.ok("add-question", "--feature", fid, "--item", "S2", "--title", "Which columns?")
        self.assertIn("paused by", self.cmd("task", fid, "--item", "S2", "--role", "Tester")[1])
        self.assertEqual(self.cmd("check")[0], 0)

    def test_the_builder_never_edits_a_test(self):
        import subprocess
        def git(*argv):
            subprocess.run(["git", "-C", str(self.project), *argv], check=True, capture_output=True)
        git("init", "-q")
        git("config", "user.email", "t@example.com")
        git("config", "user.name", "T")
        self.ok("init", "--name", "Sample App")
        fid = self.ok("add-feature", "--title", "Export", "--label", "later", "--goal", "Get data out.")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"].update({"mvp": "shipped", fid: "building"})
        (self.root / "product.json").write_text(json.dumps(meta))
        self.ok("plan", fid)
        plan = self.root / "build" / fid / "plan.md"
        plan.write_text(plan.read_text().replace("## Items\n", "## Items\n\n- S1 Export - adds export()\n", 1))
        self.approve_plan(fid)
        self.assertIn("| QA | chef:qa |", plan.read_text())                              # QA is in every crew
        self.ok("task", fid, "--item", "S1", "--role", "Tester")
        (self.project / "tests").mkdir()
        (self.project / "tests" / "test_export.py").write_text("def test_export(): assert False\n")
        self.assertIn("commit the tests first", self.cmd("task", fid, "--item", "S1", "--role", "Builder")[1])
        git("add", "-A")
        git("commit", "-qm", "S1 tests")
        self.ok("task", fid, "--item", "S1", "--role", "Builder")
        (self.project / "export.py").write_text("def export(): return 1\n")
        self.assertIn("PASS", self.ok("guard", fid, "--item", "S1"))
        (self.project / "tests" / "test_export.py").write_text("def test_export(): assert True\n")    # cheating
        code, out = self.cmd("guard", fid, "--item", "S1")
        self.assertEqual(code, 1)
        self.assertIn("CHANGED tests/test_export.py", out)
        code, out = self.cmd("task", fid, "--item", "S1", "--role", "Tester", "--phase", "VERIFY")
        self.assertIn("refused: test files changed", out)
        git("checkout", "--", "tests/test_export.py")
        out = self.ok("task", fid, "--item", "S1", "--role", "QA")
        packet = (self.root / "build" / fid / "tasks" / "S1-qa.md").read_text()
        self.assertIn("the source code, the diff, the tests", packet)                    # QA is blind
        self.assertIn("step: VERIFY", out)
        (self.project / "tests" / "test_edge.py").write_text("def test_empty(): pass\n")   # the tester's edge cases
        self.ok("task", fid, "--item", "S1", "--role", "Security reviewer")              # guard passed once: kept
        self.assertTrue(chef.is_test_file("src/__tests__/a.ts") and chef.is_test_file("web/a.spec.tsx"))
        self.assertFalse(chef.is_test_file("src/latest.py"))
        self.assertEqual(chef.role_of({"agent": "chef:qa"}), "QA")

    def test_tokens_are_counted_by_role_and_slice(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"]["mvp"] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.assertIn("no tokens logged yet", self.ok("cost", "mvp"))
        b = ("--kind", "build", "--milestone", "mvp")
        self.ok("log", "Plan done", *b, "--phase", "PLAN", "--agent", "chef:planner", "--status", "done", "--tokens", "30000")
        self.assertEqual(self.cmd("log", "x", *b, "--tokens", "5")[0], 1)                     # tokens belong to an agent
        self.assertEqual(self.cmd("log", "x", *b, "--phase", "PLAN", "--agent", "a", "--tokens", "-1")[0], 1)
        self.approve_plan("mvp")
        self.ok("log", "Tests", *b, "--phase", "TESTS", "--agent", "chef:tester", "--status", "done", "--item", "S1", "--tokens", "10000")
        out = self.ok("cost", "mvp")
        self.assertIn("mvp: 40,000 tokens", out)
        self.assertRegex(out, r"Planner\s+30,000\s+75%")
        self.assertRegex(out, r"S1\s+10,000")
        tokens = json.loads(json.dumps(chef.dashboard_state(chef.Product(self.dir))["builds"][0]["tokens"]))
        self.assertEqual(tokens, {"total": 40000, "roles": [["Planner", 30000], ["Tester", 10000]]})

    def test_a_retro_holds_the_facts_and_lessons_feed_the_next_plan(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"]["mvp"] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))
        self.approve_plan("mvp")
        b = ("--kind", "build", "--milestone", "mvp", "--item", "S1")
        self.ok("log", "Tests written", *b, "--phase", "TESTS", "--agent", "chef:tester", "--status", "done", "--tokens", "9000")
        self.ok("log", "Empty name accepted", *b, "--phase", "VERIFY", "--agent", "chef:qa", "--status", "failed", "--tokens", "4000")
        self.ok("log", "Fixed", *b, "--phase", "BUILD", "--agent", "chef:builder", "--status", "done", "--round", "2")
        self.ok("log", "Clean", *b, "--phase", "REVIEW", "--agent", "chef:security-reviewer", "--status", "done")
        plan = self.root / "build" / "mvp" / "plan.md"            # --item is for a running build: the plan lists S1
        plan.write_text(plan.read_text().replace("## Items\n", "## Items\n\n- S1 Sign in - a link\n", 1))
        self.ok("add-question", "--milestone", "mvp", "--item", "S1", "--title", "What happens to a duplicate name?")
        self.ok("retro", "mvp")
        retro = (self.root / "build" / "mvp" / "retro.md").read_text()
        self.assertIn("- QA: 1 problem\n  - S1: Empty name accepted", retro)
        self.assertIn("- Security reviewer: 0 problems", retro)
        self.assertIn("What happens to a duplicate name? (build S1, open)", retro)
        self.assertIn("- S1: 2", retro)
        self.assertIn("Total 13,000.", retro)
        self.assertIn("- caveman (", retro)
        self.assertEqual(self.cmd("retro", "mvp")[0], 1)                         # written once
        self.assertEqual(self.cmd("stage", "mvp", "shipped")[0], 1)               # the gap is still open
        self.ok("lesson", "Ask about duplicates in discovery.", "--milestone", "mvp")
        self.ok("lesson", "The map template should list duplicates.", "--milestone", "mvp", "--about", "chef")
        lessons = (self.root / "lessons.md").read_text()
        product, chef_part = lessons.split("## For Chef")
        self.assertIn("mvp: Ask about duplicates in discovery.", product)
        self.assertIn("mvp: The map template should list duplicates.", chef_part)
        self.assertEqual(self.cmd("lesson", "x", "--feature", "F-999")[0], 1)
        self.assertEqual(self.cmd("check")[0], 0)

    def test_the_next_move_follows_the_build(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        meta = json.loads((self.root / "product.json").read_text())
        meta["stages"]["mvp"] = "building"
        (self.root / "product.json").write_text(json.dumps(meta))

        def move():
            p = chef.Product(self.dir)
            s = chef.dashboard_state(p)
            return chef.next_move_full(p)[1:], [c["kind"] for c in s["inbox"]]

        self.assertEqual(move(), (("the planner writes the plan and picks the crew", True), []))
        self.approve_plan("mvp")
        plan = self.root / "build" / "mvp" / "plan.md"
        plan.write_text(plan.read_text().replace("## Items\n", "## Items\n\n- S1 Sign in - a link\n- S2 List - items\n", 1))
        self.assertEqual(move()[0], ("start slice S1: the tester writes its failing tests", True))
        b = ("--kind", "build", "--milestone", "mvp", "--item", "S1")
        self.ok("log", "Tests", *b, "--phase", "TESTS", "--agent", "chef:tester", "--status", "working")
        self.assertEqual(move()[0], ("Tester at work on slice S1 (Tests first); nothing waits on you", False))
        self.ok("log", "Tests", *b, "--phase", "TESTS", "--agent", "chef:tester", "--status", "done")
        self.assertEqual(move()[0], ("slice S1: the builder makes its tests pass", True))
        self.ok("log", "Bad", *b, "--phase", "VERIFY", "--agent", "chef:qa", "--status", "failed")
        self.assertEqual(move()[0], ("slice S1: the builder fixes what QA found (round 2)", True))
        self.ok("log", "Clean", *b, "--phase", "REVIEW", "--agent", "chef:security-reviewer", "--status", "done")
        self.assertEqual(move()[0], ("slice S2: the tester writes its failing tests", True))
        for r in ("1", "2", "3"):
            self.ok("log", "Still bad", "--kind", "build", "--milestone", "mvp", "--item", "S2", "--phase", "VERIFY",
                    "--agent", "chef:qa", "--status", "failed", "--round", r)
        why, kinds = move()
        self.assertIn("slice S2 failed its checks 3 times", why[0])
        self.assertEqual(kinds, ["stuck"])
        self.ok("add-question", "--milestone", "mvp", "--item", "S2", "--title", "May two items share a name?")
        kinds = move()[1]
        self.assertEqual((len(kinds), "stuck" in kinds), (2, True))
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], "/chef:explore mvp")

    def test_journey_adopt_existing_code_then_build_a_feature(self):
        (self.project / "package.json").write_text('{"dependencies": {"express": "4"}, "devDependencies": {"jest": "29"}}')
        (self.project / "server.js").write_text("// existing app\n")
        self.assertEqual(self.detect(), "adopt")
        self.ok("init", "--name", "Sample App")
        found = json.loads(self.cmd("scan", "--project", str(self.project))[1])
        self.assertEqual((found["stack"], found["tests"]), (["node", "express"], ["jest"]))
        fill_sections(self.root / "vision.md")
        (self.root / "toolset.json").write_text(json.dumps({"stack": found["stack"], "tests": found["tests"]}))
        self.criteria(self.ok("add-feature", "--title", "List orders", "--label", "MVP", "--goal", "See orders."))
        fid = self.ok("add-feature", "--title", "Refunds", "--label", "later", "--goal", "Give money back.",
                      "--size", "small")                                     # small: no discovery map
        self.assertIn("idea -> shipped (adopted)", self.ok("adopt", "--reason", "existing code"))
        p = chef.Product(self.dir)
        self.assertEqual(p.meta["adopted"]["reason"], "existing code")
        self.assertEqual(chef.next_move(p)[0], f"/chef:explore {fid}")
        self.assertEqual(self.cmd("adopt", "--reason", "again")[0], 1)          # only once
        self.ok("stage", fid, "exploring")
        self.set_stage(fid, "shaping")
        self.criteria(fid)
        set_screens(next((self.root / "features").glob(f"{fid}*.md")), "no")
        self.ok("stage", fid, "settled")
        self.assertEqual(chef.next_move(chef.Product(self.dir))[0], f"/chef:approve {fid}")   # AC-006: no design for Screens: no
        self.assertEqual(self.cmd("check")[0], 0)
        self.assertIn("adopted", chef.render_dashboard(chef.Product(self.dir)))

    def test_journey_continue_names_the_next_move(self):
        self.ok("init", "--name", "Sample App")
        fill_sections(self.root / "vision.md")
        self.ok("stage", "mvp", "exploring")
        q = self.ok("add-question", "--milestone", "mvp", "--title", "Which language?")
        self.ok("add-decision", "--title", "Python", "--decision", "Python.", "--answers", q)
        self.assertEqual(self.detect(), "continue")
        out = self.ok("status")
        self.assertIn("waiting on you: D-001", out)
        self.assertIn("next: /chef:explore mvp", out)


if __name__ == "__main__":
    unittest.main()
