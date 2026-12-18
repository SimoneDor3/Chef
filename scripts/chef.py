#!/usr/bin/env python3
"""Chef: the tool behind a product folder, from first idea to a shipped product.

Usage: python chef.py [--dir PRODUCT_DIR] <command> [options]

Commands
  detect [--project DIR]        new, adopt or continue: what /chef:start should do here
  scan [--project DIR]          the stack visible from the project's manifest files
  init --name NAME [--keep]     create a product folder from Chef's templates
  adopt --reason ...            mark the MVP shipped: the existing code is the MVP
  reopen TARGET --reason ...    move a locked milestone or feature one stage back (settled, designed, shipped)
  log TEXT [--phase --agent ...] record what Chef and its agents are doing, for the live dashboard
  add-question ...              record a new open question on the MVP or a feature (prints its id);
                                while building it is blocking and goes on the checklist; --item S2 pauses that item
  add-decision ...              record a decision, proposed unless --accepted (prints its id)
  accept D-001                  accept a decision; questions it answers become decided
  add-feature ...               write a feature file; a later feature starts at stage idea
  add-term TERM DEFINITION      write a term of the product's own in its PRODUCT-GLOSSARY.md, with --avoid w1,w2
                                for the words it replaces; GLOSSARY-MAP.md points to it
  checklist TARGET              the checklist: write it if missing, show what is still open
  drop F-001 --reason ...       park a later idea for good (its file and id stay)
  stage TARGET [STAGE]          show its stage and checks, or move it one stage on
  plan TARGET [--approve]       write the build plan with its crew; --approve on the owner's yes
  task TARGET --item S1 --role R  one task for one fresh agent: write its handoff packet, log its start
  guard TARGET --item S1        fail if a test file changed since the item's builder task started
  cost TARGET                   the tokens its agents used, by role, item and agent
  retro TARGET                  at the end of a build: build/TARGET/retro.md with the facts from the log
  lesson TEXT --feature F-001 [--about chef]  add a lesson to lessons.md, read by every plan (or --milestone mvp)
  move-over [--yes]             list what moves an old product folder to today's layout; --yes applies it in one commit
  next                          the suggested next move
  status                        one-screen summary: stages, waiting on the owner, next move
  check                         validate every file, every link, and the Chef/product separation
  dashboard [--out F] [--open]  write the dashboard as a static snapshot, and open it
  serve [--port N] [--open]     the live dashboard on localhost, updated as files change
  deps [--project DIR]          check the bundled plugins and the tools Chef needs, and the fallbacks
  skills [--project DIR]        bundled skills, the catalogue by category, toolset.json names: installed or not
  settings [--project DIR]      merge Chef's settings into the project's .claude/settings.json

TARGET is a milestone (`mvp`, the only one) or a feature id (F-001). Standard library only, so it runs anywhere Python 3.9+
does. The product folder defaults to ./product; pass --dir to point elsewhere.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import shutil
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
STAGES = ["idea", "exploring", "shaping", "settled", "designing", "designed", "building", "shipped"]
# moves that start work (made by explore/shape/design/build); every other move needs /chef:approve
STARTED_BY = {"exploring": "/chef:explore", "shaping": "/chef:shape", "designing": "/chef:design", "building": "/chef:build"}
LABELS = ["MVP", "later"]
Q_STATUSES = ["open", "discussing", "decided", "dropped"]
D_STATUSES = ["proposed", "accepted", "superseded", "rejected"]
SIZES = ["small", "complex"]                    # a small feature needs no checklist
POINT_MARKS = {" ": "open", "x": "settled", "-": "out"}
# plain words for every stage: (label, what it means), shown on the dashboard
STAGE_WORDS = {
    "idea": ("Idea", "captured, not explored yet"),
    "exploring": ("Exploring", "working out what it should do"),
    "shaping": ("Shaping", "cutting it into items"),
    "settled": ("Settled", "what it does is agreed"),
    "designing": ("Designing", "screens being drawn"),
    "designed": ("Designed", "screens approved"),
    "building": ("Building", "tests, code and reviews"),
    "shipped": ("Shipped", "done and in use"),
}
REOPEN = {"settled": "shaping", "designed": "designing", "shipped": "building"}
PHASES = ["PLAN", "TESTS", "BUILD", "VERIFY", "REVIEW", "DONE"]
PHASE_WORDS = {"PLAN": "Plan", "TESTS": "Tests first", "BUILD": "Build", "VERIFY": "Verify", "REVIEW": "Review", "DONE": "Done"}
# each build step in plain words: (what happens, who does it)
PHASE_INFO = {
    "PLAN": ("Puts the items in order, splits one that is too big, and picks who does what. You approve the plan.", "Planner"),
    "TESTS": ("Writes tests that fail until the feature works, before any code.", "Tester"),
    "BUILD": ("Writes the code that makes those tests pass, one item at a time.", "Builder"),
    "VERIFY": ("Runs every test and tries the awkward cases; QA uses the product as its user would.", "Tester and QA"),
    "REVIEW": ("Independent reviewers check security, the code and the language. Problems go back to Build.", "Reviewers"),
    "DONE": ("A summary of what was built, for your sign-off, then a commit.", "You"),
}
# the build team: role -> (default agent, what it does)
ROLES = {
    "Planner": ("chef:planner", "orders the items and settles disagreements"),
    "Tester": ("chef:tester", "writes the tests from the acceptance criteria, never sees the code being built"),
    "Builder": ("chef:builder", "writes the code, never edits a test"),
    "QA": ("chef:qa", "uses the running product as its user would, never sees the code"),
    "Security reviewer": ("chef:security-reviewer", "checks every item for security problems"),
    "Code reviewer": ("ponytail-review", "checks the code stays simple"),
    "Language reviewer": ("chef:code-reviewer", "checks the code fits the language and framework"),
    "UI reviewer": ("chef:a11y-architect", "checks the built screens against the approved mockups, states and accessibility"),
}
UI_ROLE = "UI reviewer"                         # required only when there are screens
AGENT_STATUSES = ["working", "done", "waiting", "failed"]


def role_of(event, crew=None):
    """The build role behind an event: given, the agent's role in the plan's crew ({agent: role}),
    guessed from the agent's name the same way as the default crew, or from the step."""
    if event.get("role"):
        return event["role"]
    agent = str(event.get("agent", ""))
    if crew and agent in crew:
        return crew[agent]
    if agent.split(":")[-1] in ("pr-test-analyzer", "silent-failure-hunter", "database-reviewer"):
        return "Extra reviewer"
    for role, names in (("QA", ("chef:qa", "qa-only")), ("UI reviewer", ("a11y-architect", "ui-reviewer", "design-reviewer")),
                        ("Planner", ("planner", "architect")), ("Tester", ("tdd-guide", "e2e-runner", "tester")),
                        ("Security reviewer", ("security-reviewer",)), ("Code reviewer", ("ponytail-review",)),
                        ("Builder", ("builder", "build-error-resolver", "build-resolver"))):
        if any(agent == n or agent.endswith(n) for n in names):
            return role
    if agent.endswith("-reviewer"):
        return "Language reviewer"
    return {"PLAN": "Planner", "TESTS": "Tester", "BUILD": "Builder", "VERIFY": "Tester", "REVIEW": "Reviewer",
            "DONE": "Chef"}.get(event.get("phase"), "Chef")
# skills Chef uses from the bundled mattpocock-skills plugin: (name, used in)
# skills Chef uses from its bundled plugins: (name, plugin, used in)
BUNDLED_SKILLS = [
    ("wayfinder", "mattpocock-skills", "features too big for one session: a chart of the decisions (the owner starts it)"),
    ("grilling", "mattpocock-skills", "discovery: hard questions, one at a time"),
    ("domain-modeling", "mattpocock-skills", "discovery: the glossary and decision records"),
    ("research", "mattpocock-skills", "facts from outside the repository"),
    ("prototype", "mattpocock-skills", "a rough version to react to"),
    ("diagnosing-bugs", "mattpocock-skills", "/chef:bug"),
    ("to-tickets", "mattpocock-skills", "cutting a build plan into items (the owner starts it)"),
    ("ponytail-review", "ponytail", "the code reviewer in the build loop"),
    ("caveman", "caveman", "terse output for worker agents (on trial)"),
    ("ui-ux-pro-max", "ui-ux-pro-max", "the design system and screens: styles, palettes, type, UX rules"),
    ("hallmark", "hallmark", "the check that a design does not look generated"),
]
# what Chef does when a dependency is missing
FALLBACKS = {
    "plugin ponytail": "Chef's code-reviewer reviews instead of Ponytail",
    "plugin mattpocock-skills": "Chef asks its questions itself and plans large features as points on the checklist",
    "plugin caveman": "worker agents write plainly",
    "plugin ui-ux-pro-max": "Chef proposes the design system from the vision and the stack itself",
    "plugin hallmark": "the UI reviewer checks the look against the design system alone",
}
SKIP_DIRS = {".git", ".claude", ".agents", "node_modules", ".venv", "venv", "env", "dist", "build", "target",
             "__pycache__", ".next", ".idea", ".vscode", "vendor", "coverage"}
CODE_SUFFIXES = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".go", ".rs", ".java", ".kt", ".kts",
                 ".swift", ".rb", ".php", ".cs", ".cpp", ".cc", ".c", ".h", ".dart", ".scala", ".ex", ".exs", ".html", ".css"}
# manifest file -> (stack, {dependency text found in it: stack or test tool})
MANIFESTS = {
    "package.json": ("node", {"typescript": "typescript", "react": "react", "next": "nextjs", "vue": "vue",
                              "svelte": "svelte", "express": "express", "@nestjs/core": "nestjs", "vitest": "vitest",
                              "jest": "jest", "@playwright/test": "playwright"}),
    "pyproject.toml": ("python", {"django": "django", "fastapi": "fastapi", "flask": "flask", "pytest": "pytest"}),
    "requirements.txt": ("python", {"django": "django", "fastapi": "fastapi", "flask": "flask", "pytest": "pytest"}),
    "go.mod": ("go", {}),
    "Cargo.toml": ("rust", {}),
    "pom.xml": ("java", {"spring-boot": "springboot", "quarkus": "quarkus", "junit": "junit"}),
    "build.gradle": ("java", {"kotlin": "kotlin", "spring": "springboot", "junit": "junit"}),
    "build.gradle.kts": ("kotlin", {"spring": "springboot", "junit": "junit"}),
    "Gemfile": ("ruby", {"rails": "rails", "rspec": "rspec"}),
    "composer.json": ("php", {"laravel": "laravel", "phpunit": "phpunit"}),
    "pubspec.yaml": ("dart", {"flutter": "flutter"}),
    "Package.swift": ("swift", {}),
}
TEST_TOOLS = {"pytest", "vitest", "jest", "playwright", "junit", "rspec", "phpunit"}
# ECC, Ponytail and mattpocock-skills come with Chef: Chef's marketplace lists each one pinned to a
# reviewed release by commit, and plugin.json declares them as dependencies, so installing Chef
# installs them. To move to a newer release: read its changes, then update its entry in
# .claude-plugin/marketplace.json (ref, full 40-character sha, version).
BUNDLED_HINT = "it comes with Chef: update Chef (/plugin update chef@chef), then /reload-plugins"
# Chef used to declare Ponytail in the product's settings; that entry now loads it twice.
LEGACY_PONYTAIL = {"source": "github", "repo": "DietrichGebert/ponytail", "ref": "7801d061243d7b753bad0e0b3c057cd250b11755"}


# ------------------------------------------------------------------ files and parsing
def today():
    return dt.date.today().isoformat()


def slug(text, limit=48):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:limit].rstrip("-") or "item"


def fields(text):
    """The first markdown table of a file, read as {Field: Value}."""
    out, started = {}, False
    for line in text.splitlines():
        m = re.match(r"^\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*$", line)
        if m:
            started = True
            key = m.group(1)
            if key == "Field" or set(key) <= set("-: "):
                continue
            out[key] = m.group(2)
        elif started:
            break
    return out


def set_field(text, key, value):
    pattern = re.compile(r"^(\|\s*" + re.escape(key) + r"\s*\|\s*)([^|]*?)(\s*\|\s*)$", re.M)
    if not pattern.search(text):
        raise SystemExit(f"field {key!r} not found")
    return pattern.sub(lambda m: m.group(1) + value + m.group(3), text, count=1)


def section(text, name):
    m = re.search(r"^## " + re.escape(name) + r"\s*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def title(text):
    m = re.search(r"^# [A-Z]-\d+: (.+)$", text, re.M) or re.search(r"^# (.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def ids(value):
    return re.findall(r"\b[QDF]-\d{3}\b", value or "")


def unfilled(text):
    """Section names of a TODO-template file that are still empty or say TODO."""
    if not text.strip():
        return ["(file missing or empty)"]
    return [n for n in re.findall(r"^## (.+)$", text, re.M) if not section(text, n) or "TODO" in section(text, n)]


def has_criteria(text):
    """Every item (a ### heading under Items) has a real acceptance criterion; a list without headings is one item."""
    parts = re.split(r"^###(?:[ \t].*)?$", section(text, "Items"), flags=re.M)
    return all(re.search(r"^- \*\*AC-\d+\*\* (?!Given \.\.\.)", part, re.M) for part in parts[1:] or parts)


def home_of(record):
    """What a question or a screen belongs to: `mvp` or a feature id, from its Milestone or Feature field."""
    return record.get("Feature") or record.get("Milestone")


def built_with(p, home):
    """What is building when `home` is built: the MVP for a feature labelled MVP, else `home` itself."""
    return "mvp" if (p.feature(home) or {}).get("Label") == "MVP" else home


def feature_items(text):
    """The numbered items of a feature file, in order: [(id, its acceptance criteria)]."""
    parts = re.split(r"^###[ \t]+(F-\d{3}\.\d+)\b", section(text, "Items"), flags=re.M)
    return [(fid, re.findall(r"^- \*\*(AC-\d+)\*\*", body, re.M)) for fid, body in zip(parts[1::2], parts[2::2])]


class Product:
    def __init__(self, root):
        self.root = Path(root)
        meta = self.root / "product.json"
        if not meta.exists():
            raise SystemExit(f"{meta} not found: run `chef.py --dir {root} init --name ...` first")
        try:
            self.meta = json.loads(meta.read_text(encoding="utf-8-sig"))
        except ValueError as exc:
            raise SystemExit(f"{meta} is not valid JSON ({exc}); fix it first")
        if not isinstance(self.meta, dict) or not isinstance(self.meta.setdefault("stages", {}), dict):
            raise SystemExit(f"{meta} must be an object with a 'stages' object")
        self.meta.setdefault("name", self.root.name)

    def save(self):
        (self.root / "product.json").write_text(json.dumps(self.meta, indent=2) + "\n", encoding="utf-8")

    def read(self, name):
        path = self.root / name
        return path.read_text(encoding="utf-8") if path.exists() else ""

    def items(self, kind):
        folder = {"Q": "questions", "D": "decisions", "F": "features"}[kind]
        out = []
        for path in sorted((self.root / folder).glob(f"{kind}-[0-9][0-9][0-9]*.md")):
            text = path.read_text(encoding="utf-8")
            out.append({"id": path.name[:5], "path": path, "text": text, "title": title(text), **fields(text)})
        return out

    def feature(self, fid):
        return next((f for f in self.items("F") if f["id"] == fid), None)

    def next_id(self, kind):
        nums = [int(i["id"][2:]) for i in self.items(kind)]
        return f"{kind}-{(max(nums) if nums else 0) + 1:03d}"

    def screens(self):
        return [{"path": s, **fields(s.read_text(encoding="utf-8"))} for s in sorted((self.root / "design").glob("**/*.md"))
                if s.name not in ("README.md", "system.md")]

    def stage(self, home):
        return self.meta["stages"].get(home)

    def state(self, fid):
        """A feature's stage, or 'dropped', or 'with the MVP'."""
        return self.stage(fid) or ("dropped" if fid in self.meta.get("dropped", {}) else "with the MVP")

    def open_homes(self):
        """What has a stage of its own, in order: the MVP, then later features."""
        return ["mvp"] + [f["id"] for f in self.items("F") if f["id"] in self.meta["stages"]]


# ------------------------------------------------------------------ stages
def move_checks(p, home, target):
    """List of (passed, description) that must all pass before `home` (the MVP or a feature) moves to `target`."""
    out = []
    if target == "shaping" and needs_checklist(p, home) and not checklist_points(p, home):
        out.append((False, f"checklists/{home}.md has at least one point (chef.py checklist {home})"))
    elif target == "shaping":
        left = [pt["text"] for pt in checklist_points(p, home) if pt["state"] == "open"]
        out.append((not left, "no open point on the checklist" + (f" ({'; '.join(left)})" if left else "")))
    if home == "mvp":
        if target == "exploring":
            left = unfilled(p.read("vision.md"))
            out.append((not left, "vision filled in" + (f" (still empty: {', '.join(left)})" if left else "")))
        elif target == "settled":
            for name in ("vision.md", "mvp.md"):
                left = unfilled(p.read(name))
                out.append((not left, f"{name} filled in" + (f" (still empty: {', '.join(left)})" if left else "")))
            feats = [f for f in p.items("F") if f.get("Label") == "MVP"]
            no_ac = [f["id"] for f in feats if not has_criteria(f["text"])]
            out.append((bool(feats) and not no_ac, "every item of every MVP feature has acceptance criteria"
                        + (f" (missing: {', '.join(no_ac)})" if no_ac else "" if feats else " (no MVP feature yet)")))
            out.append(((p.root / "toolset.json").exists(), "toolset.json written from the stack decision"))
    else:
        f = p.feature(home)
        if target == "settled":
            out.append((not unfilled(f["text"]) and has_criteria(f["text"]), f"{home} has a goal, and every item has acceptance criteria"))
            out.append((f.get("Screens") in ("yes", "no"), f"{home} says whether it has screens (Screens: yes or no)"))
            live = {q["id"] for q in p.items("Q") if q.get("Status") in ("open", "discussing")}
            still = [q for q in ids(section(f["text"], "Open points")) if q in live]
            out.append((not still, f"no open point left in {home}" + (f" ({', '.join(still)})" if still else "")))
    if target == "settled" and needs_checklist(p, home):
        out += checklist_checks(p, home)
    if target == "settled":
        blocking = [q["id"] for q in p.items("Q") if q.get("Status") in ("open", "discussing") and q.get("Blocking") == "yes"]
        out.append((not blocking, "no blocking question open" + (f" ({', '.join(blocking)})" if blocking else "")))
        proposed = [d["id"] for d in p.items("D") if d.get("Status") == "proposed"]
        out.append((not proposed, "no decision waiting for the owner" + (f" ({', '.join(proposed)})" if proposed else "")))
    elif target == "designed" and home != "mvp" and f and f.get("Screens") == "no":
        pass  # no screens: nothing to design
    elif target == "designed":
        out.append((fields(p.read("design/system.md")).get("Status") == "approved", "design system approved"))
        mine = [s for s in p.screens() if home_of(s) == home]
        pending = [s["path"].stem for s in mine if s.get("Status") != "approved"]
        out.append((bool(mine) and not pending, f"every screen for {home} approved"
                    + (f" (pending: {', '.join(pending)})" if pending else "" if mine else " (no screen yet)")))
    elif target == "building" and home != "mvp":
        out.append((p.stage("mvp") == "shipped", "the MVP is shipped"))
    elif target == "shipped":
        out += plan_checks(p, home) + split_checks(p, home)
        out.append(((p.root / "build" / home / "summary.md").exists(), f"build/{home}/summary.md written"))
        out.append(((p.root / "build" / home / "retro.md").exists(), f"build/{home}/retro.md written (chef.py retro {home})"))
        questions = [q["id"] for q in open_in_build(p, home)]
        out.append((not questions, "no question found during build left open" + (f" ({', '.join(questions)})" if questions else "")))
    return out


# ------------------------------------------------------------------ the checklist
def checklist_path(p, home):
    return p.root / "checklists" / f"{home}.md"


def needs_checklist(p, home):
    """The MVP and every complex feature need a checklist before they are settled; a small feature does not."""
    if home == "mvp":
        return True
    f = p.feature(home)
    return not (f and f.get("Size") == "small")


def checklist_points(p, home):
    """The points of checklists/<mvp | F-NNN>.md: [{state: open|settled|out, text, refs}]."""
    try:
        text = p.read(f"checklists/{home}.md")
    except (OSError, UnicodeError):
        raise SystemExit(f"cannot read checklists/{home}.md: it is a folder, locked or not a text file; fix it first")
    out = []
    for line in text.splitlines():
        m = re.match(r"^\s*- \[([ xX-])\] (.+)$", line)
        if m:
            out.append({"state": POINT_MARKS[m.group(1).lower()], "text": m.group(2).strip(), "refs": ids(m.group(2))})
    return out


def checklist_checks(p, home):
    """(passed, description): the checklist exists, nothing on it is open, every settled point names its decision."""
    if not checklist_path(p, home).exists():
        return [(False, f"checklists/{home}.md written: every point that needs settling (chef.py checklist {home})")]
    points = checklist_points(p, home)
    accepted = {d["id"] for d in p.items("D") if d.get("Status") == "accepted"}
    left = [pt["text"] for pt in points if pt["state"] == "open"]
    loose = [pt["text"] for pt in points if pt["state"] == "settled" and not set(pt["refs"]) & accepted]
    return [(bool(points), f"checklists/{home}.md lists the points to settle" + ("" if points else " (none yet)")),
            (not left, "no open point on the checklist" + (f" ({'; '.join(left[:3])})" if left else "")),
            (not loose, "every settled point names an accepted decision" + (f" ({'; '.join(loose[:3])})" if loose else ""))]


def open_in_build(p, home):
    """Questions found during the build of `home` that nobody has decided yet."""
    return [q for q in found_in_build(p, home) if q.get("Status") in ("open", "discussing")]


def found_in_build(p, home):
    """Every question found during the build of `home`; the MVP's build counts those of its features."""
    return [q for q in p.items("Q") if q.get("Found in", "-") != "-" and built_with(p, home_of(q)) == home]


def home_key(home):
    return "Milestone" if home == "mvp" else "Feature"


def new_checklist(p, home):
    """The text of an empty checklists/<mvp | F-NNN>.md, from its template."""
    name = "the MVP" if home == "mvp" else f"{home}: {p.feature(home)['title']}"
    return fill("checklist.md", TARGET=home, NAME=name, KEY=home_key(home))


def cmd_checklist(args):
    p = Product(args.dir)
    check_home(p, args.home)
    path = checklist_path(p, args.home)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new_checklist(p, args.home), encoding="utf-8")
        print(f"wrote {path}")
    if not needs_checklist(p, args.home):
        print(f"{args.home} is small: its checklist is optional")
    points = checklist_points(p, args.home)
    counts = {s: sum(pt["state"] == s for pt in points) for s in POINT_MARKS.values()}
    print(f"{args.home}: {counts['open']} open, {counts['settled']} settled, {counts['out']} out")
    decided = {q["id"]: q.get("Answered by") for q in p.items("Q") if q.get("Status") == "decided"}
    for pt in points:
        if pt["state"] == "open":
            done = [f"{r} is decided by {decided[r]}" for r in pt["refs"] if r in decided]
            print(f"OPEN   {pt['text']}" + (f"  ({'; '.join(done)}: mark it [x] with the decision)" if done else ""))
    for ok, text in checklist_checks(p, args.home):
        print(("PASS   " if ok else "OPEN   ") + text)


def require_title(text, also=""):
    """A question's title is one line above the field table, so nothing in it may break that line or the table."""
    if not text.strip() or text.splitlines() != [text] or any(c in text for c in "|" + also):
        raise SystemExit("the question's title cannot be empty or contain "
                         + ", ".join(f"'{c}'" for c in "|" + also) + " or line breaks")


# ------------------------------------------------------------------ the build plan and its crew
def has_screens(p, home):
    return any(home_of(s) == home for s in p.screens())


def crew_roles(p, home):
    """The roles every build of `home` needs: the UI reviewer only when it has screens."""
    return [r for r in ROLES if r != UI_ROLE or has_screens(p, home)]


def stack_reviewer(p):
    """The language reviewer named in toolset.json, if any."""
    try:
        ecc = json.loads(p.read("toolset.json") or "{}").get("ecc")
    except (ValueError, AttributeError):
        return None
    return ecc.get("reviewer") if isinstance(ecc, dict) else None


def plan_path(p, home):
    return p.root / "build" / home / "plan.md"


def crew_of(p, home):
    """Each agent of the plan's crew and its role: {agent: role}; the first role wins."""
    out = {}
    for r in plan_crew(p, home):
        if r["agent"] not in ("", "-"):
            out.setdefault(r["agent"], r["role"])
    return out


def plan_crew(p, home):
    """The Crew table of build/<mvp | F-NNN>/plan.md: [{role, agent, model, why}]."""
    path = plan_path(p, home)
    rows = []
    for line in section(path.read_text(encoding="utf-8") if path.exists() else "", "Crew").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[0] != "Role" and not set(cells[0]) <= set("-: "):
            rows.append({"role": cells[0], "agent": cells[1], "model": cells[2], "why": cells[3] if len(cells) > 3 else ""})
    return rows


def crew_sig(rows):
    """A fingerprint of the crew, kept at approval: a later change to it needs a new yes."""
    return hashlib.sha1(json.dumps(rows, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def plan_checks(p, home):
    """(passed, description) for the plan gate: written, the crew complete, approved by the owner."""
    rows = plan_crew(p, home)
    filled = {r["role"] for r in rows if r["agent"] not in ("", "-") and r["model"] not in ("", "-")}
    missing = [r for r in crew_roles(p, home) if r not in filled]
    approved = p.meta.get("plans", {}).get(home)
    changed = [what for what, sig in (("crew", crew_sig(rows)), ("split", split_sig(p, home)))
               if approved and approved.get(what) != sig]
    return [(plan_path(p, home).exists(), f"build/{home}/plan.md written"),
            (bool(rows) and not missing, "the crew names an agent and a model for every role"
             + (f" (missing: {', '.join(missing)})" if missing else "" if rows else " (no Crew table yet)")),
            (bool(approved) and not changed, "plan and crew approved by the owner" + (f" (the {' and the '.join(changed)} changed since)" if changed else ""))]


def split_lines(p, home):
    """The plan's lines that split an item: [(id, the item, the criteria it names, its whole line)]."""
    out = []
    for sid, _, line in plan_lines(p, home):
        mark = re.search(r"\(split of (F-\d{3}\.\d+)\b([^)]*)\)", line, re.I)
        piece = PIECE_ID.fullmatch(sid)
        if mark or piece:
            out.append((sid, mark.group(1) if mark else piece.group(1), set(re.findall(r"AC-\d+", mark.group(2))) if mark else set(), line))
    return out


def split_sig(p, home):
    """A fingerprint of the splits, kept at approval like the crew's: the pieces and the criteria each one names, in
    any order. None when the plan splits nothing, as in an approval from before splits."""
    pieces = sorted((sid, sorted(named)) for sid, _, named, _ in split_lines(p, home))
    return crew_sig(pieces) if pieces else None


def split_problems(p, home):
    """What is wrong with the splits of build/<mvp | F-NNN>/plan.md, or None when it splits nothing. The pieces of an item,
    `- F-001.1a Title - how (split of F-001.1, AC-001)`, together name exactly the criteria of its feature file."""
    errs, seen, splits = [], set(), {}
    for sid, whole, named, line in split_lines(p, home):
        splits.setdefault(whole, set()).update(named)
        if not re.fullmatch(re.escape(whole) + "[a-z]", sid):
            errs.append(f"a piece of {whole} needs the id {whole} and one small letter, like {whole}a: {line[:60]}")
        elif sid in seen:
            errs.append(f"{sid} is listed twice")
        seen.add(sid)
    listed = {sid for sid, _, _ in plan_lines(p, home)} - seen
    for whole, named in splits.items():
        if whole in listed:
            errs.append(f"{whole} is listed whole and also split: its work would be done twice")
        f = p.feature(whole[:5])
        has = dict(feature_items(f["text"])).get(whole) if f and built_with(p, f["id"]) == home else None
        if has is None:
            errs.append(f"split of {whole}: {home} has no such item")
            continue
        if set(has) - named:
            errs.append(f"split of {whole}: no piece names {', '.join(sorted(set(has) - named))}")
        if named - set(has):
            errs.append(f"split of {whole}: {', '.join(sorted(named - set(has)))} not among its criteria")
    return errs if splits else None


def split_checks(p, home):
    """(passed, description) for the plan's splits; nothing when the plan has none."""
    errs = split_problems(p, home)
    return [] if errs is None else [(not errs, "every split keeps its item's criteria" + (f" ({'; '.join(errs)})" if errs else ""))]


def plan_waits(p, home):
    """The plan, its splits and its crew are complete and wait for the owner's yes."""
    written, complete, approved = (ok for ok, _ in plan_checks(p, home))
    return written and complete and not approved and all(ok for ok, _ in split_checks(p, home))


def crew_table(p, home):
    reviewer = stack_reviewer(p)
    rows = ["| Role | Agent | Model | Why |", "|---|---|---|---|"]
    for role in crew_roles(p, home):
        default, does = ROLES[role]
        rows.append(f"| {role} | {reviewer if role == 'Language reviewer' and reviewer else default} | - | {does} |")
    return "\n".join(rows)


def cmd_plan(args):
    p = Product(args.dir)
    check_home(p, args.home)
    if p.stage(args.home) != "building":
        raise SystemExit(f"{args.home} is {p.stage(args.home)}; its plan is written once it is building (/chef:build {args.home})")
    path = plan_path(p, args.home)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(fill("build-plan.md", TARGET=args.home, NAME="the MVP" if args.home == "mvp" else args.home,
                             CREW=crew_table(p, args.home)), encoding="utf-8")
        print(f"wrote {path}")
    elif not re.search(r"^## Crew\s*$", path.read_text(encoding="utf-8"), re.M):
        with path.open("a", encoding="utf-8") as fh:
            fh.write("\n## Crew\n\n" + crew_table(p, args.home) + "\n")
        print(f"added a Crew table to {path}")
    checks = plan_checks(p, args.home)
    splits = split_checks(p, args.home)
    if args.approve:
        failed = [t for ok, t in checks[:2] + splits if not ok]
        if failed:
            print(f"refused: the plan of {args.home} cannot be approved yet")
            for t in failed:
                print("MISSING", t)
            sys.exit(1)
        p.meta.setdefault("plans", {})[args.home] = {"date": today(), "crew": crew_sig(plan_crew(p, args.home)),
                                                     "split": split_sig(p, args.home)}
        p.save()
        log_event(p, "build", f"plan and crew of {args.home} approved by the owner", home=args.home)
        print(f"{args.home}: plan and crew approved")
        return
    for r in plan_crew(p, args.home):
        print(f"{r['role']}: {r['agent']} ({r['model']})")
    for ok, text in checks + splits:
        print(("PASS   " if ok else "OPEN   ") + text)


# ------------------------------------------------------------------ tasks and handoff packets
# the build step each role works in (a tester also verifies: --phase VERIFY)
ROLE_PHASE = {"Planner": "PLAN", "Tester": "TESTS", "Builder": "BUILD", "QA": "VERIFY"}
ROLE_WORK = {
    "Planner": ("Order the items of the feature file in the plan (`- F-NNN.n Title - how`, with the interface each one "
                "adds), and write the risks, and a model and a reason for every role of the Crew table. An item too big: "
                "propose a split, one line per piece (`- F-NNN.na Title - how (split of F-NNN.n, AC-001)`); the pieces "
                "together name exactly the item's criteria. Never change criteria: report `question`. Read the lessons first.",
                "everything in the product folder and the code"),
    "Tester": ("Write tests that fail until this item works, from the acceptance criteria and the screens only: "
               "at least one per criterion, named after its AC id, against the interface the plan names. Run them: "
               "each must fail for the right reason. Use the stack's test tools.",
               "the acceptance criteria, the screens, the plan, the existing tests and test helpers"),
    "Builder": ("Make this item's failing tests pass with the smallest change that works. Use the stack's pattern "
                "skills; if the build breaks, its build fixer.",
                "the item, its failing tests (read only), the code"),
    "QA": ("Run the product and check every acceptance criterion of this item as its user would, start to end. "
           "Screens: compare each state (default, empty, loading, error) with its approved mockup. For every "
           "criterion give the steps, what you saw, and evidence (a screenshot path or the output).",
           "the acceptance criteria, the approved screens and mockups, how to run the product"),
    "Reviewer": ("Review the changes of this item for defects in your field: what is wrong, where, why. Defects only, "
                 "not missing abstractions.", "the changes of this item, the acceptance criteria"),
}
ROLE_RULES = {
    "Tester": ["Write no product code.", "Test what the criteria say, not how it might be built."],
    "Builder": ["Never edit, add or delete a test file. A test you think is wrong: report `fail` and why.",
                "No feature beyond what the failing tests need."],
    "QA": ["Use the product only as its user would: no source code, no diff, no test code.",
           "Change nothing; report only."],
    "Reviewer": ["Change nothing; report only."],
}
ROLE_BLIND = {
    "Tester": "the builder's work: code written for this item, its diff, the builder's notes and reports",
    "QA": "the source code, the diff, the tests, and every note or report from the builder and the tester",
    "Reviewer": "the builder's notes and reports: judge the changes, not the story about them",
}


def work_kind(role):
    """The packet a role gets: its own, or the reviewer's for every reviewer."""
    return role if role in ROLE_WORK else "Reviewer"


def git(project, *argv, must=False, ok=(0,)):
    """A git command in the product's repository: its output, or '' when it fails; with `must`, a stop in git's own words."""
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(project), *argv], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=None if must else 20)       # a commit may run slow hooks
    except (OSError, subprocess.SubprocessError) as exc:
        if must:
            raise SystemExit(f"git {argv[0]} failed: {exc}")
        return ""
    if must and r.returncode not in ok:
        raise SystemExit(f"git {argv[0]} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip() if r.returncode in ok else ""


def items_meta(p, home):
    path = p.root / "build" / home / "items.json"
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise SystemExit(f"build/{home}/items.json is damaged: {e}; fix it or restore it from git")
    if not isinstance(data, dict):
        raise SystemExit(f"build/{home}/items.json is damaged: it is not an object; fix it or restore it from git")
    return data


def save_items_meta(p, home, data):
    path = p.root / "build" / home / "items.json"
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def item_line(p, home, sid):
    """The full line of an item in the plan, as the planner wrote it."""
    for line in section(plan_path(p, home).read_text(encoding="utf-8"), "Items").splitlines():
        if re.match(r"^\s*(?:[-*+]|\d+[.)]|#{3,}|\|)\s*[*`_]*" + re.escape(sid) + r"\b", line):
            return line.strip()
    return sid


def home_files(p, home):
    """The product files that say what the build must do: its feature files, or the MVP and its features."""
    rel = lambda path: str(path.relative_to(p.root.parent)) if p.root.parent in path.parents else str(path)
    if home == "mvp":
        docs = [p.root / "mvp.md"] + [f["path"] for f in p.items("F") if f.get("Label") == "MVP"]
    else:
        docs = [p.feature(home)["path"]]
    screens = [s["path"] for s in p.screens() if home_of(s) == home]
    return [rel(x) for x in docs], [rel(x) for x in screens], rel


def packet(p, home, sid, role, agent, model, phase, rnd, report, inputs):
    kind = work_kind(role)
    docs, screens, rel = home_files(p, home)
    plan = rel(plan_path(p, home))
    toolset = rel(p.root / "toolset.json")
    reads = {
        "Planner": [plan, rel(p.root / "lessons.md"), rel(p.root / "vision.md"), toolset] + docs + screens,
        "Tester": [plan + f" (item {sid})", toolset + " (the test tools)"] + docs + screens,
        "Builder": [plan + f" (item {sid})", toolset + " (pattern skills, build fixer)",
                    "the failing tests of this item (read only)"] + docs,
        "QA": [toolset + " (how to run the product)"] + docs + [s + " (and the mockup it links)" for s in screens],
        "Reviewer": [plan + f" (item {sid})"] + docs + screens,
    }[kind]
    base = items_meta(p, home).get(sid, {}).get("base")
    if kind == "Reviewer":
        reads.insert(0, f"the changes: `git diff {base}..HEAD`" if base else "the changes of this item (its commits)")
    if kind == "Tester" and phase == "VERIFY":
        work = ("Run every test. Then add tests for the awkward cases the acceptance criteria allow: empty, wrong, "
                "too much, twice, at once, without access. Report every failure.")
    else:
        work = ROLE_WORK[kind][0]
    reads += [f"{x} (input for this round)" for x in inputs]
    blind = ROLE_BLIND.get(kind)
    rules = ROLE_RULES.get(kind, []) + ["Write the report terse: facts, file paths, exact errors."]
    task = f"{role}, item {sid}" + (f", round {rnd}" if rnd > 1 else "")
    return fill("task.md", TASK=task, KEY=home_key(home), TARGET=home, ITEM=sid, ROLE=role, AGENT=agent, MODEL=model, PHASE=phase,
                ROUND=str(rnd), REPORT=report, ITEM_LINE=item_line(p, home, sid), DO=work,
                READ="\n".join(f"- {x}" for x in reads),
                NOT=f"- {blind}" if blind else "- nothing is off limits for this role",
                RULES="\n".join(f"- {x}" for x in rules))


TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures|__snapshots__|testdata)/|(^|/)test_[^/]*$|"
                       r"_test\.[a-z]+$|_spec\.[a-z]+$|\.(test|spec)\.[a-z]+$|(^|/)conftest\.py$")


def is_test_file(path, extra=()):
    path = path.replace("\\", "/")
    return bool(TEST_PATH.search(path)) or any(Path(path).match(g) for g in extra)


def test_globs(p):
    try:
        return [g for g in json.loads(p.read("toolset.json") or "{}").get("test_paths", []) if isinstance(g, str)]
    except (ValueError, AttributeError):
        return []


def changed_files(p, since):
    """Files changed since a commit (committed or not), and new files: paths from the repository root."""
    top = git(p.root, "rev-parse", "--show-toplevel")
    if not top or not since:
        return None
    files = set(git(top, "diff", "--name-only", since).splitlines())
    files |= set(git(top, "ls-files", "--others", "--exclude-standard").splitlines())
    product = str(p.root.resolve().relative_to(Path(top).resolve())).replace("\\", "/")
    return sorted(f for f in files if f and not (product != "." and f.startswith(product + "/")))


def guard_problems(p, home, sid):
    """Test files changed since the builder of this item started, or None when there is nothing to check."""
    lock = items_meta(p, home).get(sid, {}).get("tests_locked")
    if not lock:
        return None
    files = changed_files(p, lock)
    if files is None:
        return None
    return [f for f in files if is_test_file(f, test_globs(p))]


def guard_or_refuse(p, home, sid):
    """Before any step after BUILD: the builder left the tests alone. Remembered once it passes."""
    meta = items_meta(p, home)
    entry = meta.get(sid, {})
    if not entry.get("tests_locked") or entry.get("guarded"):
        return
    bad = guard_problems(p, home, sid)
    if bad:
        log_event(p, "build", f"guard: test files changed during the build of {sid}: {', '.join(bad[:5])}",
                  home=home, phase="BUILD", item=sid)
        raise SystemExit(f"refused: test files changed since the builder of {sid} started: {', '.join(bad)}\n"
                         "the builder never edits a test: revert them, or hand the change to the tester")
    entry["guarded"] = git(p.root, "rev-parse", "HEAD") or "yes"
    save_items_meta(p, home, meta)


def cmd_guard(args):
    p = Product(args.dir)
    check_home(p, args.home)
    bad = guard_problems(p, args.home, args.item)
    if bad is None:
        print(f"nothing to check: no builder task for {args.item} yet, or no git repository")
        return
    for f in bad:
        print(f"CHANGED {f}")
    if bad:
        print(f"FAIL   the builder of {args.item} changed {len(bad)} test file(s)")
        sys.exit(1)
    print(f"PASS   no test file changed since the builder of {args.item} started")


def token_totals(events, crew=None):
    """Tokens by role, item and agent, from the end events of agents that logged them."""
    out = {"total": 0, "role": {}, "item": {}, "agent": {}, "model": {}}
    for e in events:
        n = e.get("tokens")
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            continue
        out["total"] += n
        for key, value in (("role", role_of(e, crew)), ("item", str(e.get("item") or "-")), ("agent", e.get("agent", "?")),
                           ("model", e.get("model") or "?")):
            out[key][value] = out[key].get(value, 0) + n
    return out


def cmd_cost(args):
    p = Product(args.dir)
    check_home(p, args.home)
    t = token_totals([e for e in events(p, 100000) if event_home(e) == args.home], crew_of(p, args.home))
    if not t["total"]:
        print(f"{args.home}: no tokens logged yet (log each agent's end with --tokens)")
        return
    print(f"{args.home}: {t['total']:,} tokens")
    for key in ("role", "item", "agent", "model"):
        print(f"by {key}")
        for name, n in sorted(t[key].items(), key=lambda kv: -kv[1]):
            print(f"  {name:<28} {n:>12,}  {100 * n // t['total']:>3}%")


def trials(p):
    """What is on trial: caveman, and the catalogue entries on trial that toolset.json chose."""
    out = [("caveman", "terse output for worker agents")]
    try:
        chosen = set(json.loads(p.read("toolset.json") or "{}").get("catalogue", []))
    except (ValueError, AttributeError):
        chosen = set()
    for _, entries in catalogue():
        out += [(e["name"], e["why"].split(";")[0]) for e in entries if e.get("status") == "trial" and e["name"] in chosen]
    return out


def cmd_retro(args):
    """The facts of a finished build, from the activity log: what the checkers caught, the questions, rounds, tokens."""
    p = Product(args.dir)
    check_home(p, args.home)
    path = p.root / "build" / args.home / "retro.md"
    if path.exists():
        raise SystemExit(f"{path} is already written; edit its lessons, or delete it to write the facts again")
    if p.stage(args.home) != "building":
        raise SystemExit(f"{args.home} is {p.stage(args.home)}: a retro is written at the end of its build")
    mine = [e for e in reversed(events(p, 100000)) if event_home(e) == args.home]
    ends = [e for e in mine if e.get("agent") and e.get("status") in ("done", "failed")]
    crew = crew_of(p, args.home)
    caught = {}
    for e in ends:
        if e["status"] == "failed":
            caught.setdefault(role_of(e, crew), []).append(f"{e.get('item') or '-'}: {e['text']}")
    checkers = sorted({role_of(e, crew) for e in ends} - {"Planner", "Builder", "Chef"})
    lines = []
    for role in checkers:
        found = caught.get(role, [])
        lines.append(f"- {role}: {len(found)} " + ("problem" if len(found) == 1 else "problems")
                     + "".join(f"\n  - {x}" for x in found))
    questions = found_in_build(p, args.home)
    rounds = {}
    for e in mine:
        if e.get("item"):
            rounds[e["item"]] = max(rounds.get(e["item"], 1), e.get("round") or 1)
    t = token_totals(mine, crew)
    body = fill("retro.md", TARGET=args.home, DATE=today(),
                CAUGHT="\n".join(lines) or "No checker logged an end.",
                QUESTIONS="\n".join(f"- {q['id']} {q['title']} ({q.get('Found in')}, {q.get('Status')})" for q in questions) or "None.",
                ROUNDS="\n".join(f"- {s}: {n}" for s, n in sorted(rounds.items())) or "No item logged.",
                TOKENS=(f"Total {t['total']:,}.\n" + "\n".join(f"- {r}: {n:,} ({100 * n // t['total']}%)"
                        for r, n in sorted(t["role"].items(), key=lambda kv: -kv[1]))) if t["total"] else "None logged.",
                TRIALS="\n".join(f"- {name} ({why}): keep | drop, because ..." for name, why in trials(p)),
                FLAG=f"--{home_key(args.home).lower()} {args.home}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    log_event(p, "build", f"retro of {args.home} written", home=args.home, phase="DONE")
    print(f"wrote {path}")


LESSON_SECTIONS = {"product": "For the product", "chef": "For Chef"}


def cmd_lesson(args):
    """One lesson in lessons.md: about the product, or a proposal about Chef itself."""
    p = Product(args.dir)
    check_home(p, args.home)
    text = " ".join(args.text.split())
    if not text:
        raise SystemExit("the lesson is empty")
    path = p.root / "lessons.md"
    if not path.exists():
        path.write_text(fill("product/lessons.md", PRODUCT=p.meta.get("name", "")), encoding="utf-8")
    lines = path.read_text(encoding="utf-8").splitlines()
    head = "## " + LESSON_SECTIONS[args.about]
    if head not in lines:
        lines += ["", head, ""]
    start = lines.index(head)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    while end > start + 1 and not lines[end - 1].strip():
        end -= 1
    entry = f"- {today()} {args.home}: {text}"
    lines[end:end] = ([entry] if lines[end - 1].startswith("- ") else ["", entry]) + ([""] if end < len(lines) and lines[end].strip() else [])
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
    log_event(p, "note", f"lesson ({args.about}): {text}", home=args.home)
    print(f"added to {path.name} ({LESSON_SECTIONS[args.about]})")


def cmd_task(args):
    """One task for one fresh agent: write its handoff packet and log its start."""
    p = Product(args.dir)
    check_home(p, args.home)
    if p.stage(args.home) != "building":
        raise SystemExit(f"{args.home} is {p.stage(args.home)}: tasks run once it is building (/chef:build {args.home})")
    crew = plan_crew(p, args.home)
    roles = {r["role"].lower(): r["role"] for r in crew} | {"planner": "Planner"}
    role = roles.get(args.role.lower())
    if not role:
        raise SystemExit(f"no role {args.role!r} in the crew of {args.home}; roles: {', '.join(sorted(set(roles.values())))}")
    if role != "Planner" and not all(ok for ok, _ in plan_checks(p, args.home)):
        raise SystemExit(f"refused: the plan and crew of {args.home} are not approved yet (/chef:approve {args.home})")
    items = [x["id"] for x in plan_items(p, args.home)]
    if (role != "Planner" or args.item is not None) and args.item not in items:
        raise SystemExit(f"no item {args.item!r} in build/{args.home}/plan.md; items: {', '.join(items) or 'none yet'}")
    rows = [r for r in crew if r["role"] == role and (not args.agent or r["agent"] == args.agent)]
    agent, model = (rows[0]["agent"], rows[0]["model"]) if rows else (ROLES["Planner"][0], "the strongest")
    phase = args.phase or ROLE_PHASE.get(role, "REVIEW")
    piece = PIECE_ID.fullmatch(args.item or "")
    paused = {f"build {i}" for i in (args.item, piece and piece.group(1)) if i}     # a question on an item pauses its pieces
    questions = [q["id"] for q in open_in_build(p, args.home) if q.get("Found in") in paused]
    if questions:
        raise SystemExit(f"refused: item {args.item} is paused by {', '.join(questions)} (/chef:explore {args.home})")
    meta = items_meta(p, args.home)
    if role != "Planner" and args.item not in meta:
        meta[args.item] = {"base": git(p.root, "rev-parse", "HEAD") or None, "started": today()}
        save_items_meta(p, args.home, meta)
    if phase == "BUILD":
        top = git(p.root, "rev-parse", "--show-toplevel")
        dirty = [line[3:] for line in git(top, "status", "--porcelain").splitlines()] if top else []
        dirty = [f for f in dirty if is_test_file(f, test_globs(p))]
        if dirty:
            raise SystemExit(f"refused: commit the tests first, so the builder starts from them: {', '.join(dirty)}")
        meta[args.item].update(tests_locked=git(p.root, "rev-parse", "HEAD") or None, guarded=None)
        save_items_meta(p, args.home, meta)
    elif PHASES.index(phase) > PHASES.index("BUILD") and phase != "DONE":
        guard_or_refuse(p, args.home, args.item)
    name = f"{args.item or 'plan'}-{slug(role)}" + (f"-{slug(agent.split(':')[-1])}" if len(rows) > 1 or args.agent else "") \
        + (f"-r{args.round}" if args.round > 1 else "")
    folder = p.root / "build" / args.home
    report = folder / "reports" / f"{name}.md"
    rel = lambda path: str(path.relative_to(p.root.parent))
    path = folder / "tasks" / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    (folder / "reports").mkdir(exist_ok=True)
    path.write_text(packet(p, args.home, args.item or "-", role, agent, model, phase, args.round, rel(report),
                           args.input or []), encoding="utf-8")
    log_event(p, "build", f"{role}: {args.item or 'the plan'}" + (f", round {args.round}" if args.round > 1 else ""),
              home=args.home, phase=phase, item=args.item, round=args.round if args.round > 1 else None,
              agent=agent, role=role, model=model, status="working")
    print(rel(path))
    print(f"agent: {agent}  model: {model}  step: {phase}")
    print(f"prompt: Read {rel(path)} and do the task it describes.")


def no_screens(p, home):
    """The feature's file says `Screens: no`: it goes from settled to building, with no design."""
    return home != "mvp" and p.feature(home).get("Screens") == "no"


def next_stage(p, home):
    stage = p.stage(home)
    if stage == "settled" and no_screens(p, home):
        return "building"
    return STAGES[STAGES.index(stage) + 1] if stage in STAGES[:-1] else None


def starter(p, home):
    """The command that makes the next move by starting work, or None when the move needs /chef:approve."""
    return None if p.stage(home) == "settled" and no_screens(p, home) else STARTED_BY.get(next_stage(p, home))


def require_valid_stages(p):
    """Commands that reason about stages stop here, with a clear message, on a bad product.json."""
    bad = {i: s for i, s in p.meta["stages"].items() if s not in STAGES}
    if "mvp" not in p.meta["stages"]:
        raise SystemExit("product.json has no stage for mvp; run `chef.py check`")
    if bad:
        raise SystemExit(f"product.json has unknown stages {bad}; expected one of {STAGES}")


def check_home(p, home):
    require_valid_stages(p)
    if home != "mvp":
        f = p.feature(home)
        if not f:
            raise SystemExit(f"{home} not found")
        if f.get("Label") == "MVP":
            raise SystemExit(f"{home} is labelled MVP: it travels with the MVP (use `mvp`)")
    if not p.stage(home):
        raise SystemExit(f"{home} has no stage in product.json")


def cmd_stage(args):
    p = Product(args.dir)
    check_home(p, args.home)
    now = p.stage(args.home)
    nxt = next_stage(p, args.home)
    if not args.to:
        print(f"{args.home}: {now}")
        if nxt:
            for ok, text in move_checks(p, args.home, nxt):
                print(("PASS   " if ok else "OPEN   ") + text)
            print(f"next: {nxt} (" + (f"starts with {starter(p, args.home)})" if starter(p, args.home) else "needs /chef:approve)"))
        return
    if args.to != nxt:
        raise SystemExit(f"{args.home} is {now}; it can only move to {nxt or 'nothing (shipped)'}, one stage at a time")
    failed = [t for ok, t in move_checks(p, args.home, nxt) if not ok]
    if failed:
        print(f"refused: {args.home} cannot move to {nxt} yet")
        for t in failed:
            print("MISSING", t)
        sys.exit(1)
    p.meta["stages"][args.home] = nxt
    p.save()
    log_event(p, "stage", f"{args.home}: {now} -> {nxt}", home=args.home)
    print(f"{args.home}: {now} -> {nxt}")


def focus(p):
    """What to work on: the MVP until shipped, then the most advanced unfinished feature."""
    if p.stage("mvp") != "shipped":
        return "mvp"
    live = [i for i in p.open_homes() if p.stage(i) != "shipped"]
    return max(live, key=lambda i: STAGES.index(p.stage(i)), default=None)


def stuck_items(p, home):
    """Items whose latest check failed in round 3: the owner decides what happens next."""
    latest = {}
    for e in events(p, 100000):                     # newest first
        if event_home(e) == home and e.get("item") and e.get("phase") in PHASES and e.get("agent"):
            latest.setdefault(str(e["item"]), e)
    return [{"item": sid, "text": e["text"], "agent": e["agent"], "t": e.get("t", "")}
            for sid, e in latest.items() if e.get("status") == "failed" and (e.get("round") or 1) >= 3]


NEXT_IN_ITEM = {"TESTS": "the builder makes its tests pass", "BUILD": "the tester and QA verify it",
                 "VERIFY": "the reviewers check it"}


def build_move(p, home, failed):
    """(command, why, yours) inside a build: what the plan and the agents' log say comes next.
    yours is False only while an agent is at work: then nothing waits on the owner."""
    cmd = f"/chef:build {home}"
    if not plan_checks(p, home)[-1][0]:
        if plan_waits(p, home):
            return f"/chef:approve {home}", f"the plan and crew of {home} wait for your yes", True
        return cmd, "the planner writes the plan and picks the crew", True
    stuck = stuck_items(p, home)
    if stuck:
        return cmd, f"item {stuck[0]['item']} failed its checks 3 times: you decide (another round, a smaller item, or accept it)", True
    mine = [e for e in events(p, 100000) if event_home(e) == home and e.get("phase") in PHASES]
    latest = {}
    for e in mine:
        if e.get("agent"):
            latest.setdefault(e["agent"], e)
    busy = [e for e in latest.values() if e.get("status") == "working"]
    if busy:
        e = busy[0]
        where = f"item {e['item']}" if e.get("item") else "the plan"
        return cmd, f"{role_of(e, crew_of(p, home))} at work on {where} ({PHASE_WORDS[e['phase']]}); nothing waits on you", False
    items = [x["id"] for x in plan_items(p, home)]
    last = next((e for e in mine if e.get("item") and e.get("agent")), None)
    if last is None:
        first = f"item {items[0]}" if items else "the first item"
        return cmd, f"start {first}: the tester writes its failing tests", True
    sid, phase = str(last["item"]), last["phase"]
    if last.get("status") == "failed":
        who = role_of(last, crew_of(p, home))
        who = who if who == "QA" else "the " + who.lower()
        return cmd, f"item {sid}: the builder fixes what {who} found (round {(last.get('round') or 1) + 1})", True
    if phase in NEXT_IN_ITEM:
        return cmd, f"item {sid}: {NEXT_IN_ITEM[phase]}", True
    later = items[items.index(sid) + 1:] if sid in items else []
    if phase != "DONE" and later:
        return cmd, f"item {later[0]}: the tester writes its failing tests", True
    return cmd, "every item is reviewed; still missing: " + plain(failed[0]) if failed else "every item is reviewed", True


def next_move(p):
    """(command, why): the one move Chef suggests now."""
    return next_move_full(p)[:2]


TO_SORT = "(to sort)"                           # ends the checklist point of a later row of topics.md filed under the MVP


def to_sort(p):
    """Open questions and checklist points the move-over filed under the MVP, until the owner sorts them: the `Moved from` row
    or the "(to sort)" mark goes when one stays."""
    return ([q for q in p.items("Q") if "Moved from" in q and home_of(q) == "mvp" and q.get("Status") in ("open", "discussing")]
            + [pt for pt in checklist_points(p, "mvp") if pt["state"] == "open" and TO_SORT in pt["text"]])


def settle_command(p, d):
    """The command that brings a proposed decision back to the owner: on what its question belongs to."""
    homes = [home_of(q) for q in p.items("Q") if q["id"] in ids(d.get("Answers"))]
    return f"/chef:explore {(homes[0] if homes else focus(p)) or 'mvp'}"


def next_move_full(p):
    """(command, why, yours): the one move Chef suggests now, and whether it is the owner's to make."""
    require_valid_stages(p)
    left = unfilled(p.read("vision.md"))
    if left:
        return "/chef:vision", "finish the vision: " + ", ".join(left), True
    moved = to_sort(p)
    if moved:
        return "/chef:explore mvp", (f"sort the {len(moved)} open question(s) and point(s) moved to the MVP: each one stays, "
                                      "goes to a feature, or is dropped"), True
    home = focus(p)
    proposed = [d for d in p.items("D") if d.get("Status") == "proposed"]
    if proposed:
        d = proposed[0]
        return settle_command(p, d), f"{d['id']} ({d['title']}) waits for your yes or no", True
    for i in p.open_homes():
        questions = open_in_build(p, i)
        if questions:
            return f"/chef:explore {i}", f"{questions[0]['id']} ({questions[0]['title']}) was found during the build: settle it", True
    if home is None:
        return "/chef:idea", "everything is shipped: capture the next idea", True
    stage = p.stage(home)
    nxt = next_stage(p, home)
    failed = [t for ok, t in move_checks(p, home, nxt) if not ok]
    if stage == "exploring" and failed:
        return f"/chef:explore {home}", "still missing: " + failed[0], True
    if starter(p, home):
        if nxt == "designing" and fields(p.read("design/system.md")).get("Status") != "approved":
            return "/chef:design system", "set the shared look before designing screens", True
        return f"{STARTED_BY[nxt]} {home}", ("first: " + failed[0]) if failed else f"move {home} to {nxt}", True
    if stage == "building" and (failed or plan_waits(p, home)):
        return build_move(p, home, failed)
    if not failed:
        return f"/chef:approve {home}", f"{home} is ready to {'start building' if nxt == 'building' else 'be ' + nxt}: say yes or no", True
    # /chef:shape is refused while a point is open, so what /chef:explore settles comes first
    first = next((t for t in failed if t.startswith(("no open point", "no blocking question"))), failed[0])
    return closer(home, nxt, first), "still missing: " + first, True


def waiting_on_owner(p):
    out = [f"{d['id']}: {d['title']} (decision)" for d in p.items("D") if d.get("Status") == "proposed"]
    for home in p.open_homes():
        out += [f"{q['id']}: {q['title']} (found during the build of {home}: /chef:explore {home})" for q in open_in_build(p, home)]
        if p.stage(home) == "building" and plan_waits(p, home):
            out.append(f"{home}: plan and crew to approve (/chef:approve {home})")
        if p.stage(home) == "building":
            out += [f"{home}: item {x['item']} failed 3 rounds, you decide (/chef:build {home})" for x in stuck_items(p, home)]
        nxt = next_stage(p, home)
        if nxt and not starter(p, home) and all(ok for ok, _ in move_checks(p, home, nxt)):
            out.append(f"{home}: ready to {'start building' if nxt == 'building' else 'be ' + nxt} (/chef:approve {home})")
    return out


def cmd_next(args):
    command, why = next_move(Product(args.dir))
    print(f"{command}\n{why}")


# ------------------------------------------------------------------ records
def cmd_init(args):
    root = Path(args.dir)
    if (root / "product.json").exists():
        raise SystemExit(f"{root} already holds a product")
    if root.exists() and any(root.iterdir()) and not args.keep:
        raise SystemExit(f"{root} is not empty; pick an empty folder, or pass --keep to add only the missing files")
    src = KIT / "templates" / "product"
    added = []
    for path in sorted(src.rglob("*")):
        dest = root / path.relative_to(src)
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        elif not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            text = path.read_text(encoding="utf-8")
            dest.write_text(text.replace("{{PRODUCT}}", args.name) if path.suffix == ".md" else text, encoding="utf-8")
            added.append(dest)
    meta = {"name": args.name, "created": today(), "chef_version": kit_version(),
            "stages": {"mvp": "idea"}, "separation_terms": []}
    (root / "product.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    kept = args.keep and len(added) < sum(1 for x in src.rglob("*") if x.is_file())
    print(f"created {root} for {args.name}" + (" (existing files kept)" if kept else ""))
    log_event(Product(root), "start", f"product folder created for {args.name}")


def log_event(p, kind, text, home=None, **extra):
    """Append one line to activity.jsonl, which feeds the live dashboard. Never fails a command.
    `home` is stored as `milestone` (mvp) or `feature` (F-001), an item of its plan as `item` (S1, F-001.1)."""
    event = {"t": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "kind": kind, "text": text}
    if home:
        event[home_key(home).lower()] = home
    event.update({k: v for k, v in extra.items() if v not in (None, "")})
    try:
        with (p.root / "activity.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event) + "\n")
    except OSError:
        pass


def cmd_log(args):
    p = Product(args.dir)
    if args.home:
        require_home(p, args.home)
    if args.phase and not args.home:
        raise SystemExit("--phase needs --feature F-001 or --milestone mvp")
    if (args.agent or args.role) and not args.phase:
        raise SystemExit("--agent and --role need --phase (the build step the agent works in)")
    if args.phase and args.phase != "PLAN" and p.stage(args.home) == "building" and not all(ok for ok, _ in plan_checks(p, args.home)):
        raise SystemExit(f"refused: the plan and crew of {args.home} are not approved yet; nothing runs after PLAN until "
                         f"the owner says yes (/chef:approve {args.home})")
    if args.tokens is not None and (args.tokens < 0 or not args.agent):
        raise SystemExit("--tokens is what one agent used: a count of 0 or more, with --agent")
    log_event(p, args.kind, args.text, home=args.home, phase=args.phase, item=args.item,
              round=args.round, tests=args.tests, command=args.command, agent=args.agent, role=args.role,
              model=args.model, status=args.status if args.agent else None, tokens=args.tokens)
    print("logged")


def cmd_adopt(args):
    """The existing code is the MVP: mark it shipped without the build loop, after the owner's word."""
    p = Product(args.dir)
    require_valid_stages(p)
    if p.stage("mvp") not in ("idea", "exploring"):
        raise SystemExit(f"the MVP is {p.stage('mvp')}; adopt is only for a product folder just created")
    missing = []
    left = unfilled(p.read("vision.md"))
    if left:
        missing.append("vision filled in (still empty: " + ", ".join(left) + ")")
    if not (p.root / "toolset.json").exists():
        missing.append("toolset.json written from the stack the code uses")
    if not any(f.get("Label") == "MVP" for f in p.items("F")):
        missing.append("at least one MVP feature recording what already works")
    if missing:
        print("refused: the MVP cannot be adopted yet")
        for m in missing:
            print("MISSING", m)
        sys.exit(1)
    before = p.stage("mvp")
    p.meta["stages"]["mvp"] = "shipped"
    p.meta["adopted"] = {"date": today(), "reason": args.reason}
    p.save()
    log_event(p, "stage", f"MVP adopted as shipped: {args.reason}", home="mvp")
    print(f"mvp: {before} -> shipped (adopted)")


def cmd_reopen(args):
    p = Product(args.dir)
    check_home(p, args.home)
    now = p.stage(args.home)
    if now not in REOPEN:
        raise SystemExit(f"{args.home} is {now}; only {', '.join(REOPEN)} can be reopened")
    back = REOPEN[now]
    p.meta["stages"][args.home] = back
    p.meta.setdefault("reopened", []).append({"item": args.home, "from": now, "to": back, "date": today(),
                                               "reason": args.reason})
    p.save()
    log_event(p, "stage", f"{args.home} reopened: {now} -> {back} ({args.reason})", home=args.home)
    print(f"{args.home}: {now} -> {back}")


# ------------------------------------------------------------------ detect and scan
def project_files(project, product_dir, limit=4000):
    """Files of the project outside the product folder and the usual generated folders."""
    product = Path(product_dir).resolve()
    out = []
    for dirpath, dirnames, filenames in os.walk(project):
        here = Path(dirpath)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and (here / d).resolve() != product)
        for name in sorted(filenames):
            out.append(here / name)
            if len(out) >= limit:
                return out
    return out


def detect(project, product_dir):
    """(mode, why): what /chef:start should do in this project."""
    if (Path(product_dir) / "product.json").exists():
        return "continue", f"{product_dir} holds a product"
    code = [f for f in project_files(project, product_dir) if f.suffix in CODE_SUFFIXES or f.name in MANIFESTS]
    if code:
        sample = ", ".join(sorted({c.relative_to(project).as_posix() for c in code})[:3])
        return "adopt", f"code found ({len(code)} file(s), e.g. {sample}) but no product folder"
    return "new", "no product folder and no code yet"


def cmd_detect(args):
    mode, why = detect(Path(args.project), args.dir)
    print(f"{mode}\n{why}")


def scan(project, product_dir):
    stack, tests, found = [], [], []
    for f in project_files(project, product_dir):
        if f.name not in MANIFESTS and f.suffix != ".csproj":
            continue
        found.append(f.relative_to(project).as_posix())
        base, deps = MANIFESTS.get(f.name, ("csharp", {}))
        text = f.read_text(encoding="utf-8", errors="ignore").lower()
        for name in [base] + [v for k, v in deps.items() if re.search(r"[\"'\s/=]" + re.escape(k) + r"[\"'\s=<>~^@:\[]", text)]:
            bucket = tests if name in TEST_TOOLS else stack
            if name not in bucket:
                bucket.append(name)
    return {"stack": stack, "tests": tests, "manifests": found}


def cmd_scan(args):
    print(json.dumps(scan(Path(args.project), args.dir), indent=2))


def fill(template, **values):
    text = (KIT / "templates" / template).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def require_home(p, home):
    if home != "mvp" and not p.feature(home):
        raise SystemExit(f"{home} not found")


def cmd_add_question(args):
    """A new open question. Raised while its feature or the MVP is building, it was found during that build: blocking
    and on the checklist; --item also pauses that item of the plan."""
    p = Product(args.dir)
    home, part = args.home, args.item
    require_home(p, home)
    build = built_with(p, home)
    if part is not None:
        check_home(p, build)
        if p.stage(build) != "building":
            raise SystemExit(f"{build} is {p.stage(build)}, not building: leave out --item")
        part = part.strip()
        planned = [x["id"] for x in plan_items(p, build)]
        if part not in planned:
            raise SystemExit(f"no item {part!r} in build/{build}/plan.md; items: {', '.join(planned) or 'none yet'}")
    found = f"build {part}" if part else "building" if p.stage(build) == "building" else None
    require_title(args.title, also="[]" if found else "")            # it also becomes a line of the checklist
    qid = p.next_id("Q")
    body = fill("question.md", ID=qid, TITLE=args.title, KEY=home_key(home), TARGET=home,
                BLOCKING="yes" if args.blocking or found else "no", DATE=today(), CONTEXT=args.context or "", OPTIONS=args.options or "-")
    path = p.root / "questions" / f"{qid}-{slug(args.title)}.md"
    if found:
        body = body.replace("| Answered by | - |", f"| Answered by | - |\n| Found in | {found} |", 1)
        checklist = checklist_path(p, build)
        try:
            points = checklist.read_text(encoding="utf-8") if checklist.exists() else new_checklist(p, build)
            path.write_text(body, encoding="utf-8")
            checklist.parent.mkdir(parents=True, exist_ok=True)
            checklist.write_text(points.rstrip("\n") + f"\n- [ ] {args.title} ({qid})\n", encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            path.unlink(missing_ok=True)                             # never a question without its checklist point
            raise SystemExit(f"question not recorded: it must also go on {checklist}, and that failed ({exc})")
        log_event(p, "question", f"{qid} found during {found}: {args.title}", home=build, item=part)
    else:
        path.write_text(body, encoding="utf-8")
        log_event(p, "question", f"{qid} raised: {args.title}")
    print(qid)
    if found:
        print(f"{part} is paused" if part else f"{build} cannot be shipped", f"until it is settled: /chef:explore {build}")


def cmd_add_decision(args):
    p = Product(args.dir)
    answers = ids(args.answers)
    missing = [a for a in answers if a not in {q["id"] for q in p.items("Q")}]
    if missing:
        raise SystemExit(f"unknown questions: {', '.join(missing)}")
    did = p.next_id("D")
    if args.accepted:
        answered_texts(p, did, answers)                     # fails before the decision is written
    body = fill("decision.md", ID=did, TITLE=args.title, STATUS="accepted" if args.accepted else "proposed",
                DATE=today(), ANSWERS=", ".join(answers) or "-", SOURCE=args.source or "-",
                DECISION=args.decision, WHY=args.why or "", CONSEQUENCES=args.consequences or "")
    (p.root / "decisions" / f"{did}-{slug(args.title)}.md").write_text(body, encoding="utf-8")
    if args.accepted:
        mark_answered(p, did, answers)
    else:
        for q in p.items("Q"):
            if q["id"] in answers and q.get("Status") == "open":
                q["path"].write_text(set_field(q["text"], "Status", "discussing"), encoding="utf-8")
    log_event(p, "decision", f"{did} {'accepted' if args.accepted else 'proposed'}: {args.title}")
    print(did)


def answered_texts(p, did, answers):
    """New text for each question a decision answers; raises before anything is written."""
    return [(q["path"], set_field(set_field(q["text"], "Status", "decided"), "Answered by", did))
            for q in p.items("Q") if q["id"] in answers]


def mark_answered(p, did, answers):
    for path, text in answered_texts(p, did, answers):
        path.write_text(text, encoding="utf-8")


def cmd_accept(args):
    p = Product(args.dir)
    for d in p.items("D"):
        if d["id"] == args.id:
            if d.get("Status") == "accepted":
                print(f"{args.id} is already accepted")
                return
            questions = answered_texts(p, args.id, ids(d.get("Answers")))     # fails before any write
            d["path"].write_text(set_field(set_field(d["text"], "Status", "accepted"), "Date", today()), encoding="utf-8")
            for path, text in questions:
                path.write_text(text, encoding="utf-8")
            log_event(p, "decision", f"{args.id} accepted: {d['title']}")
            print(f"accepted {args.id}")
            return
    raise SystemExit(f"{args.id} not found")


def cmd_add_feature(args):
    p = Product(args.dir)
    fid = p.next_id("F")
    body = fill("feature.md", ID=fid, TITLE=args.title, LABEL=args.label, SIZE=args.size, GOAL=args.goal or "TODO")
    (p.root / "features" / f"{fid}-{slug(args.title)}.md").write_text(body, encoding="utf-8")
    if args.label == "later":
        p.meta["stages"][fid] = "idea"
        p.save()
    log_event(p, "feature", f"{fid} added ({args.label}): {args.title}", home=fid if args.label == "later" else "mvp")
    print(fid)


# ------------------------------------------------------------------ the product's own glossary
def read_owned(path):
    """A file of the owner's as text, its line endings untouched; '' when it does not exist."""
    try:
        return path.read_bytes().decode("utf-8") if path.exists() else ""
    except (OSError, UnicodeError):
        raise SystemExit(f"{path} cannot be read: it is a folder, locked or not a UTF-8 text file; nothing was written")


def write_owned(path, text):
    """Replace the file in one step, so a failure leaves it as it was, never half-written."""
    path = path.resolve()                                           # through a link, to the file itself
    part = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        if path.exists() and not os.access(path, os.W_OK):
            raise PermissionError("the file is read-only")
        part.write_bytes(text.encode("utf-8"))
        if path.exists():
            shutil.copymode(path, part)
        os.replace(part, path)
    except (OSError, UnicodeError) as exc:
        part.unlink(missing_ok=True)
        raise SystemExit(f"{path} could not be written, it stays as it was: {exc}")


def points_to(text, name):
    """GLOSSARY-MAP.md links to this file, beside it."""
    return re.search(r"\]\((?:\./)?" + re.escape(name) + r"[)#\s]", text) is not None


# a closed code fence or HTML comment, from its opening line to its closing one; the one that opens first holds the other
HIDDEN = re.compile(r"^\ufeff?[ \t]*(?:(`{3,}(?=[^`\n]*$)|~{3,}(?!~))[^\n]*\n(?:[^\n]*\n)*?[ \t]*\1[`~]*[ \t]*\r?$"
                    r"|<!(?=--)[\s\S]*?-->[^\n]*)", re.M)
# a line that is not running text: avoided words, list, quote, table, HTML, heading, code fence, rule; a table without
# outer pipes shows in its second line
BLOCK = re.compile(r"[ \t]*(?:_Avoid_:|[-*+]\s|\d+[.)]\s|[>|<#]|```|~~~|[-*_]{3,}[ \t]*\r?$)"
                   r"|[^\n]*\|[^\n]*\n[:| \t]*-[-:| \t]*\r?$", re.M)


def put_term(text, term, definition, avoid):
    """The glossary with the term added at the end, or updated where it is; `avoid` None keeps its avoided words."""
    eol = "\r\n" if "\r\n" in text else "\n"
    avoid_row = " ".join(["_Avoid_:"] + ([", ".join(avoid)] if avoid else [])) + eol
    rows = [r for r in re.split(r"(?<=\n)", text) if r]
    # the same rows with every fenced or commented line as a bare fence, so nothing inside one is read as a heading or avoided words
    seen = re.split(r"(?<=\n)", HIDDEN.sub(lambda m: re.sub(r"[^\n]+", "```", m.group()), text))[:len(rows)]
    heads = [re.match(r"\ufeff?## +(.*\S)", r) for r in seen]
    at = next((i for i, m in enumerate(heads) if m and m.group(1).casefold() == term.casefold()), None)
    if at is None:
        space = "" if text.endswith("\n") else eol
        space += eol if rows[-1].strip() else ""
        return text + space + f"## {term}{eol}{eol}{definition}{eol}{eol}{avoid_row}"
    end = next((i for i in range(at + 1, len(rows)) if re.match(r"##?\s", seen[i])), len(rows))
    body, seen = rows[at + 1:end], seen[at + 1:end]
    if not rows[end - 1].endswith("\n"):                            # the file's last line
        (body or rows)[-1] += eol
    old = next((i for i, r in enumerate(seen) if r.startswith("_Avoid_:")), None)
    if old is not None and avoid is not None:
        body[old] = avoid_row
    # the definition is the running text the section starts with; anything after it but the _Avoid_ line is the owner's
    first = next((i for i, r in enumerate(body) if r.strip()), len(body))
    stop = first
    while stop < len(body) and body[stop].strip() and not BLOCK.match("".join(seen[stop:stop + 2])):
        stop += 1
    body[first:stop] = [definition + eol] + ([eol] if stop < len(body) and body[stop].strip() else [])
    if old is None:
        last = max(i for i, r in enumerate(body) if r.strip())
        body[last + 1:last + 1] = [eol, avoid_row]
    return "".join(rows[:at + 1] + body + rows[end:])


def cmd_add_term(args):
    """Write a term the owner agreed in the product's glossary, and point GLOSSARY-MAP.md to it."""
    p = Product(args.dir)
    for what, value in (("term", args.term), ("definition", args.definition), ("list of avoided words", args.avoid or "-")):
        if not value.strip() or value.splitlines() != [value]:
            raise SystemExit(f"the {what} cannot be empty or contain line breaks")
    term, definition = args.term.strip(), args.definition.strip()
    if term.startswith("#") or "," in term:
        raise SystemExit("the term cannot start with '#' or contain a comma; add one term at a time")
    if BLOCK.match(definition):
        raise SystemExit("the definition must be plain text: it cannot start with '#', '_Avoid_:' or the mark of a list, "
                         "quote, table, HTML or code block")
    avoid = None if args.avoid is None else [w.strip() for w in args.avoid.split(",") if w.strip()]
    root, name = p.root.resolve().parent, " ".join(str(p.meta["name"]).split())
    index_path = root / "GLOSSARY-MAP.md"
    index_text = read_owned(index_path)
    path = root / ("CHEF-GLOSSARY.md" if points_to(index_text, "CHEF-GLOSSARY.md") else "PRODUCT-GLOSSARY.md")
    text = read_owned(path)
    new = put_term(text if text.strip() else f"# {name}: glossary\n", term, definition, avoid)
    if new != text:
        write_owned(path, new)
        log_event(p, "discovery", f"glossary: {term}")
    if not points_to(index_text, path.name):
        eol = "\r\n" if "\r\n" in index_text else "\n"
        rows = index_text.splitlines() or ["# Glossaries"]
        space = "" if index_text.endswith("\n") or not index_text else eol
        space += "" if rows[-1].startswith("- ") or not rows[-1].strip() else eol
        line = f"- [{name}](./{path.name}): the product's own words{eol}"
        try:
            write_owned(index_path, (index_text or rows[0] + eol) + space + line)
        except SystemExit as exc:
            raise SystemExit(f"the term is in {path}, but GLOSSARY-MAP.md does not point to it yet: {exc}\nfix that, then run it again")
    print(f"written in {path}" if new != text else f"already in {path}")


def cmd_drop(args):
    """Park a later feature for good. The file stays, so its id is never reused."""
    p = Product(args.dir)
    check_home(p, args.id)
    if p.stage(args.id) not in ("idea", "exploring"):
        raise SystemExit(f"{args.id} is {p.stage(args.id)}; only an idea or a feature being explored can be dropped")
    del p.meta["stages"][args.id]
    p.meta.setdefault("dropped", {})[args.id] = f"{today()}: {args.reason}"
    p.save()
    log_event(p, "feature", f"{args.id} dropped: {args.reason}", home=args.id)
    print(f"dropped {args.id}")


# ------------------------------------------------------------------ checks
def separation_problems(p):
    """Chef must never mention a product, so it stays reusable."""
    errs = []
    if KIT.resolve() in p.root.resolve().parents or KIT.resolve() == p.root.resolve():
        return errs                                             # a product inside Chef (tests)
    name = p.meta.get("name", "")
    tokens = {name.lower(), slug(name), name.lower().replace(" ", "")} | {t.lower() for t in p.meta.get("separation_terms", [])}
    tokens = {t for t in tokens if len(t) > 3}
    for path in KIT.rglob("*"):
        if {"tests", ".git"} & set(path.relative_to(KIT).parts):
            continue                                            # test fixtures use sample names
        if path.is_file() and path.suffix in (".md", ".py", ".json", ".html", ".txt", ".css", ".js"):
            text = path.read_text(encoding="utf-8", errors="ignore").lower()
            for tok in sorted(tokens):
                if tok in text:
                    errs.append(f"separation: {path.relative_to(KIT.parent)} mentions {tok!r}")
    return errs


def problems(p, separation=True):
    errs = []
    qs, ds, fs = p.items("Q"), p.items("D"), p.items("F")
    known = {i["id"] for i in qs + ds + fs}
    homes = {"mvp"} | {f["id"] for f in fs}
    accepted = {d["id"] for d in ds if d.get("Status") == "accepted"}
    for q in qs:
        where = q["path"].name
        for key in ("Status", "Blocking", "Raised", "Answered by"):
            if key not in q:
                errs.append(f"{where}: missing field {key}")
        if q.get("Status") not in Q_STATUSES:
            errs.append(f"{where}: status {q.get('Status')!r} not in {Q_STATUSES}")
        if ("Milestone" in q) == ("Feature" in q):
            errs.append(f"{where}: needs a Milestone or a Feature field, and only one")
        elif home_of(q) not in homes or ("Milestone" in q) != (home_of(q) == "mvp"):
            errs.append(f"{where}: {'Milestone' if 'Milestone' in q else 'Feature'} {home_of(q)!r} is not the MVP or a feature")
        if q.get("Status") == "decided" and not (set(ids(q.get("Answered by"))) & accepted):
            errs.append(f"{where}: decided, but no accepted decision answers it")
    for d in ds:
        where = d["path"].name
        if d.get("Status") not in D_STATUSES:
            errs.append(f"{where}: status {d.get('Status')!r} not in {D_STATUSES}")
        if not section(d["text"], "Decision"):
            errs.append(f"{where}: empty Decision section")
    for f in fs:
        if f.get("Label") not in LABELS:
            errs.append(f"{f['path'].name}: label {f.get('Label')!r} not in {LABELS}")
        elif f.get("Label") == "MVP" and f["id"] in p.meta["stages"]:
            errs.append(f"product.json: {f['id']} is labelled MVP, so it has no stage of its own")
        elif f.get("Label") == "later" and f["id"] not in p.meta["stages"] and f["id"] not in p.meta.get("dropped", {}):
            errs.append(f"product.json: {f['id']} is labelled later but has no stage")
        if f.get("Size", "complex") not in SIZES:
            errs.append(f"{f['path'].name}: size {f.get('Size')!r} not in {SIZES}")
        numbers = [i for i, _ in feature_items(f["text"])]
        for i in dict.fromkeys(numbers):
            if i[:5] != f["id"]:
                errs.append(f"{f['path'].name}: item {i} is numbered in another feature")
            if numbers.count(i) > 1:
                errs.append(f"{f['path'].name}: item number {i} is used {numbers.count(i)} times")
    for path in sorted((p.root / "build").glob("*/plan.md")):
        try:
            errs += [f"build/{path.parent.name}/plan.md: {e}" for e in split_problems(p, path.parent.name) or []]
        except (OSError, UnicodeError):
            errs.append(f"build/{path.parent.name}/plan.md: cannot be read: it is a folder, locked or not a text file")
    for path in sorted((p.root / "checklists").glob("*.md")):
        if path.stem != "README" and path.stem not in homes:
            errs.append(f"checklists/{path.name}: no MVP or feature called {path.stem}")
        elif path.stem != "README":
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                errs.append(f"checklists/{path.name}: cannot be read: it is a folder, locked or not a text file")
                continue
            for ref in ids(text):
                if ref not in known:
                    errs.append(f"checklists/{path.name}: refers to unknown {ref}")
    for record in qs + ds + fs:
        for ref in ids(record["text"]):
            if ref not in known:
                errs.append(f"{record['path'].name}: refers to unknown {ref}")
    for home, stage in p.meta["stages"].items():
        if stage not in STAGES:
            errs.append(f"product.json: {home} has stage {stage!r}, expected one of {STAGES}")
        if home != "mvp" and home not in {f["id"] for f in fs}:
            errs.append(f"product.json: stage for unknown feature {home}")
    if "mvp" not in p.meta["stages"]:
        errs.append("product.json: no stage for mvp")
    for name in ("vision.md", "mvp.md"):
        if not (p.root / name).exists():
            errs.append(f"{name} is missing")
    toolset = p.root / "toolset.json"
    if toolset.exists():
        try:
            json.loads(toolset.read_text(encoding="utf-8"))
        except ValueError as exc:
            errs.append(f"toolset.json: not valid JSON ({exc})")
    return errs + (separation_problems(p) if separation else [])


def cmd_check(args):
    errs = problems(Product(args.dir))
    for e in errs:
        print("ERROR", e)
    print(f"{len(errs)} problem(s)")
    sys.exit(1 if errs else 0)


def cmd_status(args):
    p = Product(args.dir)
    require_valid_stages(p)
    qs, ds = p.items("Q"), p.items("D")
    live = [q for q in qs if q.get("Status") in ("open", "discussing")]
    print(f"{p.meta['name']}: MVP {p.stage('mvp')}")
    for f in p.items("F"):
        print(f"  {f['id']} {f['title']:<40} {p.state(f['id'])}")
    print(f"questions: {len(live)} open of {len(qs)} ({sum(q.get('Blocking') == 'yes' for q in live)} blocking)")
    print(f"decisions: {sum(d.get('Status') == 'accepted' for d in ds)} accepted, "
          f"{sum(d.get('Status') == 'proposed' for d in ds)} waiting for the owner")
    for w in waiting_on_owner(p):
        print(f"waiting on you: {w}")
    command, why = next_move(p)
    print(f"next: {command}  ({why})")


# ------------------------------------------------------------------ moving an old product folder over
OLD_STAGES = {"discovering": "exploring", "scoped": "settled"}


def old_layout(p):
    """True when the product folder was written by an earlier Chef and has not been moved over."""
    return ((p.root / "maps").exists() or (p.root / "topics.md").exists()
            or any(stage in OLD_STAGES for stage in p.meta["stages"].values())
            or any("Item" in q or "Topic" in q for q in p.items("Q"))
            or any("Item" in s for s in p.screens())
            or any((p.root / "build").glob("*/slices.json"))
            or any(re.search(r"^## Acceptance criteria[ \t]*$", f["text"], re.M) for f in p.items("F"))       # as rename_heading matches
            or any(re.search(r"^## Slices[ \t]*$", f.read_text(encoding="utf-8", errors="replace"), re.M)
                   for f in (p.root / "build").glob("*/plan.md")))


def row_pattern(key):
    return re.compile(r"^\|[ \t]*" + re.escape(key) + r"[ \t]*\|[^|\n]*\|[ \t]*(?:\n|\Z)", re.M)


def swap_row(text, key, new, where):
    """The text with the field row of `key` replaced by `new`; a row that cannot be matched stops the move, never skipped."""
    text = row_pattern(key).sub(lambda m: new, text, count=1)
    if key in fields(text):
        raise SystemExit(f"{where}: cannot replace the row '{key}': fix it by hand (one row, | {key} | value |), "
                         "then run move-over again")
    return text


def old_home(value):
    """The new row for an old `Item` value: a feature keeps its id, anything else is the MVP's."""
    return f"| Feature | {value} |" if re.fullmatch(r"F-\d{3}", value or "") else "| Milestone | mvp |"


def rename_heading(text, old, new, where):
    """`## old` becomes `## new`. Both in one file would hide one of them: the owner merges them first."""
    pattern = re.compile(r"^## " + re.escape(old) + r"[ \t]*$", re.M)
    if not pattern.search(text):
        return text
    if re.search(r"^## " + re.escape(new) + r"[ \t]*$", text, re.M):
        raise SystemExit(f"{where} has both '## {old}' and '## {new}': merge them by hand, then run move-over again")
    return pattern.sub(f"## {new}", text, count=1)


def old_rows(p):
    """The rows of topics.md; a row that cannot be read stops the move, so nothing is lost."""
    rows = []
    for line in p.read("topics.md").splitlines():
        if not line.startswith("|") or re.match(r"^\|[\s|:-]*$", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "id":
            continue
        if len(cells) != 5 or not cells[0]:
            raise SystemExit(f"topics.md: cannot read the row {line!r}: fix it by hand (id, name, label, status, scope), "
                             "then run move-over again")
        rows.append(dict(zip(("id", "name", "label", "status", "scope"), cells)))
    return rows


def row_point(p, row):
    """One line of the MVP's checklist for a row of topics.md: settled with its decisions when it was covered, else open;
    an open one labelled later is marked to sort."""
    mine = [q for q in p.items("Q") if q.get("Topic") == row["id"]]
    accepted = {d["id"] for d in p.items("D") if d.get("Status") == "accepted"}
    covered = row["status"] == "covered"
    if covered:
        refs = {r for q in mine for r in ids(q.get("Answered by")) if r in accepted}
    else:
        refs = {q["id"] for q in mine if q.get("Status") in ("open", "discussing")}
    scope = "" if row["scope"] in ("", "-") else f": {row['scope']}"
    return (f"- [{'x' if covered else ' '}] {row['name']}{scope}" + (f" ({', '.join(sorted(refs))})" if refs else "")
            + (f" {TO_SORT}" if row["label"] == "later" and not covered else ""))


def move_over_plan(p):
    """Everything the move-over does, worked out before anything is written:
    (the lines to show the owner, {path: new bytes, or None to delete})."""
    lines, files, came_from = [], {}, {}
    rel = lambda path: path.relative_to(p.root).as_posix()

    stages = {i: OLD_STAGES.get(s, s) for i, s in p.meta["stages"].items()}
    if stages != p.meta["stages"]:
        lines += [f"product.json: {i} {s} -> {stages[i]}" for i, s in p.meta["stages"].items() if s != stages[i]]
        files[p.root / "product.json"] = json.dumps({**p.meta, "stages": stages}, indent=2) + "\n"

    old_folder, checklists = p.root / "maps", p.root / "checklists"
    if not (checklists / "README.md").exists():
        files[checklists / "README.md"] = fill("product/checklists/README.md")
        lines.append("checklists/README.md: added")
    for path in sorted(x for x in old_folder.rglob("*") if x.is_file()):
        files[path] = None
        if path == old_folder / "README.md":
            lines.append("maps/README.md: deleted, checklists/README.md replaces it")
            continue
        new = checklists / path.relative_to(old_folder)
        if new.exists():
            raise SystemExit(f"{rel(path)} and {rel(new)} both exist: merge them by hand, then run move-over again")
        files[new], came_from[new], retitled = path.read_bytes(), path, 0
        if path.suffix == ".md":
            text = path.read_text(encoding="utf-8")
            home = fields(text).get("Item")
            text = text if home is None else swap_row(text, "Item", old_home(home or path.stem) + "\n", rel(path))
            files[new], retitled = re.subn(r"\A(\ufeff?\s*)# Map:", r"\1# Checklist:", text)     # a title of the owner's own stays
        lines.append(f"{rel(path)} -> {rel(new)}" + (", titled Checklist" if retitled else ""))
    if old_folder.exists():
        lines.append("maps/: removed")

    if (p.root / "topics.md").exists():
        points = [row_point(p, t) for t in old_rows(p)]
        target = checklists / "mvp.md"
        if points:
            text = files.get(target) or p.read("checklists/mvp.md") or fill("checklist.md", TARGET="mvp", NAME="the MVP", KEY="Milestone")
            files[target] = text.rstrip("\n") + ("\n" if re.match(r"\s*- \[", text.rstrip("\n").rsplit("\n", 1)[-1]) else "\n\n") \
                + "\n".join(points) + "\n"
        files[p.root / "topics.md"] = None
        lines += [f"topics.md -> checklists/mvp.md: {point}" for point in points] + ["topics.md: deleted"]

    features = {f["id"] for f in p.items("F")}
    for q in p.items("Q"):
        old = [k for k in ("Topic", "Item") if k in q]
        if not old:
            continue
        new = ""
        if not ("Milestone" in q or "Feature" in q):
            new = old_home(q.get("Item") if q.get("Item") in features else "mvp") + "\n"
            if "Milestone" in new and q.get("Item") != "mvp" and q.get("Status") in ("open", "discussing"):
                new += "| Moved from | topics.md: " + (q.get("Topic") or "-") + " |\n"     # next proposes to sort these
        text = swap_row(q["text"], old[0], new, rel(q["path"]))
        files[q["path"]] = swap_row(text, old[1], "", rel(q["path"])) if old[1:] else text
        was = ", ".join(f"{k}: {q[k]}" for k in old)
        now = ", ".join(f"{k}: {v}" for k, v in fields(files[q["path"]]).items() if k in ("Milestone", "Feature"))
        lines.append(f"{rel(q['path'])}: {was} -> {now}" + (f" {TO_SORT}" if "Moved from" in new else ""))

    for s in p.screens():
        if "Item" in s:
            files[s["path"]] = swap_row(s["path"].read_text(encoding="utf-8"), "Item", old_home(s["Item"]) + "\n", rel(s["path"]))
            lines.append(f"{rel(s['path'])}: Item: {s['Item']} -> {old_home(s['Item']).strip('| ').replace(' | ', ': ')}")

    for f in p.items("F"):
        text = rename_heading(f["text"], "Acceptance criteria", "Items", rel(f["path"]))
        if text == f["text"]:
            continue
        numbered = r"^### (" + re.escape(f["id"]) + r"\.\d+)\b"
        kept = re.findall(numbered, section(text, "Items"), re.M)
        if not kept and section(text, "Items"):
            text = re.sub(r"^## Items[ \t]*\n\s*", lambda m: f"## Items\n\n### {f['id']}.1 {f['title']}\n\n", text, count=1, flags=re.M)
        lines.append(f"{rel(f['path'])}: Acceptance criteria -> Items, " + (
            f"keeps {', '.join(kept)}" if kept else f"one item {f['id']}.1 holding them all" if section(text, "Items") else "empty"))
        files[f["path"]] = text

    for path in sorted((p.root / "build").glob("*/plan.md")):
        text = path.read_text(encoding="utf-8")
        new = rename_heading(text, "Slices", "Items", rel(path))
        if new != text:
            files[path] = new
            lines.append(f"{rel(path)}: ## Slices -> ## Items")
    for path in sorted((p.root / "build").glob("*/slices.json")):
        new = path.with_name("items.json")
        if new.exists():
            raise SystemExit(f"{rel(path)} and {rel(new)} both exist: merge them by hand, then run move-over again")
        files[path], files[new] = None, path.read_bytes()
        lines.append(f"{rel(path)} -> {rel(new)}")

    outside = [rel(x) for x in files if p.root.resolve() not in x.resolve().parents]
    if outside:
        raise SystemExit(f"{', '.join(outside)} leads outside the product folder: nothing was moved")
    for path, new in files.items():
        if isinstance(new, str):
            old = came_from.get(path, path)
            crlf = old.exists() and b"\r\n" in old.read_bytes()               # keep the file's own line endings
            files[path] = new.encode("utf-8").replace(b"\n", b"\r\n" if crlf else b"\n")
    return lines, files


def apply_move_over(p, files):
    """Write every change and commit them together; on any error put every file back as it was."""
    before = {path: path.read_bytes() if path.exists() else None for path in files}
    made = {folder for path in files for folder in path.parents if not folder.exists()}
    try:
        for path, new in files.items():
            if new is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(new)
        if (p.root / "maps").exists():
            for folder in sorted((x for x in (p.root / "maps").rglob("*") if x.is_dir()), reverse=True):
                folder.rmdir()
            (p.root / "maps").rmdir()
        if old_layout(Product(p.root)):
            raise SystemExit("the folder would still be in the old layout")
        git(p.root, "add", "-A", "--", ".", must=True)
        if git(p.root, "status", "--porcelain", must=True):         # nothing to commit when only ignored or empty paths moved
            git(p.root, "commit", "-q", "-m", "Chef: product folder moved to the new layout", must=True)
    except BaseException as exc:
        stuck = []
        for path, data in before.items():
            try:
                if data is None:
                    path.unlink(missing_ok=True)
                elif not path.exists() or path.read_bytes() != data:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(data)
            except OSError as err:
                stuck.append(f"{path}: {err}")
        for folder in sorted(made, reverse=True):                   # the inner ones first
            try:
                if folder.exists():
                    folder.rmdir()
            except OSError as err:
                stuck.append(f"{folder}: {err}")
        try:
            git(p.root, "reset", "-q", must=True)                   # the index was clean before
        except SystemExit as err:
            stuck.append(str(err))
        why = str(exc) if isinstance(exc, SystemExit) else f"{type(exc).__name__}: {exc}"
        if stuck:
            raise SystemExit(f"move-over failed: {why}\nthe restore failed too:\n" + "\n".join(stuck)
                             + f"\nfix that, then run: git -C \"{p.root}\" reset -q, and: git -C \"{p.root}\" checkout HEAD -- .") from exc
        raise SystemExit(f"move-over failed, every file is back as it was: {why}") from exc


def require_way_back(p, files):
    """Stop, before anything is written, on a file git could not bring back or would leave out of the commit."""
    rel = lambda path: path.relative_to(p.root).as_posix()
    root = p.root.resolve()
    if not any((d / ".git").exists() for d in (root, *root.parents)):
        raise SystemExit("refused: the product is not in a git repository. The move needs one, so that it can be undone; "
                         "nothing was changed")
    if git(p.root, "status", "--porcelain", "--untracked-files=normal", must=True):
        raise SystemExit("refused: the git tree has uncommitted changes; commit them first, so the move is one commit of its own")
    tracked = set(git(p.root, "ls-files", "-z", must=True).split("\0"))
    lost = [rel(path) for path in files if path.exists() and rel(path) not in tracked]
    if lost:
        raise SystemExit("refused: git does not track these files, so the move could not be undone: " + ", ".join(lost))
    new = [rel(path) for path in files if not path.exists()]
    ignored = git(p.root, "check-ignore", "--", *new, must=True, ok=(0, 1)) if new else ""       # 1: none is ignored
    if ignored:
        raise SystemExit("refused: git ignores these files, so the move could not commit them: " + ", ".join(ignored.splitlines()))


def cmd_move_over(args):
    """Bring a product folder written by an earlier Chef to today's layout: list the changes, or apply them."""
    p = Product(args.dir)
    if not old_layout(p):
        print("already in the new layout: nothing to move")
        return
    lines, files = move_over_plan(p)
    if args.yes:
        require_way_back(p, files)
        apply_move_over(p, files)
    print("\n".join(lines))
    print(f"{len(lines)} change(s) " + ("applied; now run check" if args.yes else
          "to make, nothing written. Only on the owner's yes: chef.py move-over --yes"))


# ------------------------------------------------------------------ dependencies and settings
def enabled_plugins(project):
    out = {}
    for path in (Path.home() / ".claude" / "settings.json", project / ".claude" / "settings.json",
                 project / ".claude" / "settings.local.json"):
        try:
            out.update(json.loads(path.read_text(encoding="utf-8-sig")).get("enabledPlugins", {}))
        except (OSError, ValueError, AttributeError, TypeError):
            pass
    return out


def plugin_found(name, project):
    if any(k.split("@")[0] == name and v for k, v in enabled_plugins(project).items()):
        return True
    root = Path.home() / ".claude" / "plugins"
    return any(root.glob(f"*/{name}/.claude-plugin")) or any(root.glob(f"*/*/{name}/.claude-plugin"))


def bundled():
    """The plugins installed with Chef: its dependencies, each pinned by commit in Chef's marketplace."""
    data = json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    deps = set(json.loads((KIT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("dependencies", []))
    return [p for p in data["plugins"] if p["name"] in deps]


def catalogue():
    """Chef's catalogue of optional tools: [(category, [entry])]."""
    data = json.loads((KIT / "catalogue.json").read_text(encoding="utf-8"))
    return [(c["name"], c["entries"]) for c in data["categories"]]


def entry_installed(e, project, plugin_skills):
    if e["kind"] == "plugin":
        return plugin_found(e["detect"], project)
    if e["kind"] == "tool":
        return bool(shutil.which(e["detect"]))
    return skill_installed(e["detect"], project, plugin_skills)


def dep_checks(project):
    out = [(sys.version_info >= (3, 9), "Python 3.9+ for chef.py", "install Python 3.9 or newer")]
    for plugin in bundled():
        out.append((plugin_found(plugin["name"], project), f"plugin {plugin['name']}", BUNDLED_HINT))
    return out


def cmd_deps(args):
    missing = 0
    for ok, name, hint in dep_checks(Path(args.project)):
        fallback = f"; until then {FALLBACKS[name]}" if name in FALLBACKS else ""
        print(f"OK      {name}" if ok else f"MISSING {name}: {hint}{fallback}")
        missing += not ok
    sys.exit(1 if missing else 0)


def plugin_dir(name):
    root = Path.home() / ".claude" / "plugins"
    for pattern in (f"*/{name}/.claude-plugin", f"*/*/{name}/.claude-plugin", f"*/*/*/{name}/.claude-plugin"):
        hit = sorted(root.glob(pattern))
        if hit:
            return hit[0].parent
    return None


def skill_installed(name, project, plugin_skills=None):
    homes = [project / ".claude" / "skills", project / ".agents" / "skills", Path.home() / ".claude" / "skills"]
    if any((h / name / "SKILL.md").exists() for h in homes):
        return True
    if plugin_skills is None:
        plugin_skills = installed_plugin_skills()
    return name in plugin_skills


def installed_plugin_skills():
    """Names of every skill inside an installed plugin (skills/<name>/ or skills/<group>/<name>/)."""
    names = set()
    for dirpath, dirnames, filenames in os.walk(Path.home() / ".claude" / "plugins"):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        if "SKILL.md" in filenames and "skills" in Path(dirpath).parts:
            names.add(Path(dirpath).name)
    return names


def ecc_names(toolset):
    ecc = toolset.get("ecc", {}) if isinstance(toolset.get("ecc"), dict) else {}
    agents = [ecc[k] for k in ("reviewer", "build_fix") if isinstance(ecc.get(k), str)]
    return agents, [s for s in ecc.get("skills", []) if isinstance(s, str)]


def cmd_skills(args):
    project = Path(args.project)
    found = installed_plugin_skills()
    print("Bundled with Chef")
    for name, plugin, used in BUNDLED_SKILLS:
        ok = skill_installed(name, project, found)
        print(f"  {'OK     ' if ok else 'MISSING'} {name:<28} {used}" + ("" if ok else f"\n          {BUNDLED_HINT}"))
    print("The catalogue: optional, installed only on the owner's yes (skills are copied into this repository)")
    known = {}
    for category, entries in catalogue():
        print(f"  {category}")
        for e in entries:
            known[e["name"]] = e
            ok = entry_installed(e, project, found)
            trial = " (on trial)" if e.get("status") == "trial" else ""
            print(f"    {'OK     ' if ok else '-      '} {e['name']:<26} {e['why'].split(';')[0]}{trial}")
    path = Path(args.dir) / "toolset.json"
    if not path.exists():
        print("toolset.json: not written yet (the stack decision writes it)")
        return
    try:
        toolset = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise SystemExit(f"toolset.json is not valid JSON ({exc})")
    bad = 0
    chosen = [c for c in toolset.get("catalogue", []) if isinstance(c, str)]
    if chosen:
        print("Chosen from the catalogue in toolset.json")
        for name in chosen:
            e = known.get(name)
            if not e:
                print(f"  UNKNOWN {name}: not in Chef's catalogue")
                bad += 1
            elif entry_installed(e, project, found):
                print(f"  OK      {name}")
            else:
                print(f"  MISSING {name}\n          " + "\n          ".join(e["install"]))
    extra = toolset.get("extra_skills", [])
    if extra:
        print("Extra skills in toolset.json")
        for s in extra:
            name = s.get("name", "?") if isinstance(s, dict) else str(s)
            ok = skill_installed(name, project, found)
            print(f"  {'OK     ' if ok else 'MISSING'} {name}" + ("" if ok or not isinstance(s, dict) or not s.get("source")
                                                              else f"\n          npx skills add {s['source']} -y"))
    agents, skills = ecc_names(toolset)
    ecc = plugin_dir("ecc")
    if not ecc:
        print("ECC names in toolset.json: not verified (ECC plugin not found)" if agents or skills else "")
        sys.exit(1 if bad else 0)
    unknown = 0
    for kind, names, test in (("agent", agents, lambda n: (ecc / "agents" / f"{n}.md").exists()),
                              ("skill", skills, lambda n: (ecc / "skills" / n / "SKILL.md").exists())):
        for n in names:
            if not test(n):
                print(f"UNKNOWN ECC {kind} {n!r} in toolset.json")
                unknown += 1
    bad += unknown
    print(f"ECC names in toolset.json: {len(agents) + len(skills) - unknown} of {len(agents) + len(skills)} found")
    sys.exit(1 if bad else 0)


def merge_settings(project, product_dir):
    """Add Chef's project settings without overwriting anything the owner set. Returns what changed."""
    path = project / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}
    except ValueError as exc:
        raise SystemExit(f"{path} is not valid JSON ({exc}); fix it first")
    if not isinstance(data, dict) or any(not isinstance(data.get(k, {}), dict)
                                         for k in ("env", "extraKnownMarketplaces", "enabledPlugins")):
        raise SystemExit(f"{path}: env, extraKnownMarketplaces and enabledPlugins must be objects; fix it first")
    try:
        rel = Path(os.path.relpath(Path(product_dir).resolve(), project.resolve())).as_posix()
    except ValueError:                                      # another drive on Windows
        rel = ".."
    if "," in rel:                                          # GATEGUARD_EXEMPT_GLOBS is comma-separated
        raise SystemExit(f"the product folder path cannot contain a comma (got {rel})")
    if rel == "." or rel.startswith(".."):                  # never exempt the whole repo, or outside it
        raise SystemExit(f"the product folder must be inside the project, below its root (got {rel})")
    changed = []
    env = data.setdefault("env", {})
    for key, value, what in (("PONYTAIL_DEFAULT_MODE", "off", "Ponytail off by default (on during Build)"),
                             ("CAVEMAN_DEFAULT_MODE", "off", "caveman off for the session (worker agents load it)"),
                             ("ECC_HOOKS_ENABLED", "false", "ECC's hooks off, if ECC is installed")):
        if key not in env:
            env[key] = value
            changed.append(what)
    glob = f"{rel}/**"
    globs = [g.strip() for g in env.get("GATEGUARD_EXEMPT_GLOBS", "").split(",") if g.strip()]
    if glob not in globs:
        env["GATEGUARD_EXEMPT_GLOBS"] = ",".join(globs + [glob])
        changed.append(f"GateGuard skips {glob}")
    markets = data.get("extraKnownMarketplaces", {})
    entry = markets.get("ponytail")
    source = entry.get("source") if isinstance(entry, dict) else None
    if isinstance(source, dict) and source.get("repo") == LEGACY_PONYTAIL["repo"] and source.get("ref") in (None, LEGACY_PONYTAIL["ref"]) \
            and source.get("source") == "github":                   # what an earlier Chef wrote, nothing else
        del markets["ponytail"]
        if not markets:
            del data["extraKnownMarketplaces"]
        if data.get("enabledPlugins", {}).pop("ponytail@ponytail", None) is not None and not data["enabledPlugins"]:
            del data["enabledPlugins"]
        changed.append("separate Ponytail declaration removed: Ponytail now comes with Chef")
    elif data.get("enabledPlugins", {}).get("ponytail@ponytail"):
        changed.append("note: ponytail@ponytail is enabled here and Ponytail also comes with Chef; disable one")
    if any(not c.startswith("note:") for c in changed):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return changed


def cmd_settings(args):
    changed = merge_settings(Path(args.project), args.dir)
    print("\n".join(changed) if changed else "settings already in place")


# ------------------------------------------------------------------ dashboard
def cmd_dashboard(args):
    p = Product(args.dir)
    require_valid_stages(p)
    out = Path(args.out) if args.out else p.root / "dashboard.html"
    out.write_text(render_dashboard(p), encoding="utf-8")
    print(f"wrote {out}")
    if args.open:
        webbrowser.open(out.resolve().as_uri())


def esc(s):
    return html.escape(str(s or ""))


def first_para(text, limit=280):
    para = re.split(r"\n\s*\n", text.strip())[0] if text.strip() else ""
    para = re.sub(r"\s+", " ", para)
    return para if len(para) <= limit else para[:limit].rsplit(" ", 1)[0] + "\u2026"


def events(p, n=40):
    """The last n activity events, newest first."""
    try:
        lines = (p.root / "activity.jsonl").read_text(encoding="utf-8").splitlines()[-n:]
    except OSError:
        return []
    out = []
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict) and isinstance(e.get("text"), str):
            out.append(todays_keys(e))
    return out


def todays_keys(e):
    """An activity line with today's keys. An earlier Chef stored the MVP or the feature as `item`, and the item of the
    plan under another key: such a line is read here and never rewritten."""
    home = e.get("item")
    if "slice" not in e and not re.fullmatch(r"mvp|F-\d{3}", str(home)):
        return e
    out = {k: v for k, v in e.items() if k not in ("item", "slice")}
    if home:
        out[home_key(home).lower()] = home
    if e.get("slice"):
        out["item"] = e["slice"]
    return out


def event_home(e):
    """What an activity line belongs to: `mvp`, a feature id, or None."""
    return e.get("feature") or e.get("milestone")


def closer(home, target, text):
    """The command that closes an open check."""
    if text.startswith("design system"):
        return "/chef:design system"
    if text.startswith("the MVP is shipped"):
        return "/chef:build mvp"
    if text.startswith("plan and crew approved"):
        return f"/chef:approve {home}"
    if home == "mvp" and target == "exploring":
        return "/chef:vision"
    if target == "settled" and text.startswith(("mvp.md filled in", "every item of", f"{home} has", f"{home} says")):
        return f"/chef:shape {home}"
    if target in ("shaping", "settled") or text.startswith("no question found during build"):
        return f"/chef:explore {home}"
    return {"designed": "/chef:design", "shipped": "/chef:build"}.get(target, "") + f" {home}"


DASH = KIT / "scripts" / "dashboard"
VENDOR = ("preact.umd.js", "hooks.umd.js", "htm.umd.js")
# Dark by default; light when the owner chose it, set before the first paint so it never flashes.
# Storage can be blocked for file:// pages, so the access is guarded.
THEME_EARLY_JS = ("try{if(localStorage.getItem('chef-theme')==='light')"
                  "document.documentElement.dataset.theme='light'}catch(e){}")


PLAIN_CHECKS = [(r"^build/[^/]+/plan\.md written$", "build plan written"),
                (r"^build/[^/]+/summary\.md written$", "build summary written"),
                (r"^the crew names an agent and a model for every role", "crew chosen for every role")]


def plain(text):
    """A gate check in the owner's words rather than file names."""
    for pat, words in PLAIN_CHECKS:
        if re.match(pat, text):
            return re.sub(pat, words, text)
    return text


def bullets(text):
    """The list items of a markdown section, without markers and template placeholders."""
    out = [re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", l).strip() for l in text.splitlines() if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", l)]
    return [re.sub(r"\*\*|`", "", x) for x in out if x and x != "-" and "..." not in x and not x.upper().startswith("TODO")]


def home_state(p, i, feats, adopted):
    """The MVP or a feature on the board: what it is, its stage, and what is left before the next stage."""
    stage = p.stage(i)
    nxt = next_stage(p, i)
    checks = [{"ok": ok, "text": plain(t), "command": "" if ok else closer(i, nxt, t)} for ok, t in (move_checks(p, i, nxt) if nxt else [])]
    out = {"id": i, "stage": stage, "label": STAGE_WORDS[stage][0], "hint": STAGE_WORDS[stage][1],
           "next": STAGE_WORDS[nxt][0] if nxt else None, "checks": checks}
    if i == "mvp":
        mvp = [f for f in feats if f.get("Label") == "MVP"]
        mvp_text = p.read("mvp.md")
        goal = first_para(section(mvp_text, "Goal"), 200)
        out.update(scope=bullets(section(mvp_text, "In")), criteria=bullets(section(mvp_text, "How we know it works")), refs=[])
        out.update(title="MVP", goal="" if goal.upper().startswith("TODO") else goal, features=[{"id": f["id"], "title": f["title"]} for f in mvp],
                   adopted=adopted.get("date") if isinstance(adopted, dict) else bool(adopted))
    else:
        f = p.feature(i)
        goal = first_para(section(f["text"], "Goal"), 200)
        out.update(title=f["title"], goal="" if goal.upper().startswith("TODO") else goal,   # never show a template's TODO
                   scope=bullets(section(f["text"], "Scope")), criteria=bullets(section(f["text"], "Items")),
                   refs=ids(section(f["text"], "Open points") + " " + (f.get("Decisions") or "")))
        if no_screens(p, i):
            out["skipped"] = {"designing": "not needed", "designed": "not needed"}
    return out


PIECE_ID = re.compile(r"(F-\d{3}\.\d+)[^\W\d]\w*")    # any letters, so that a wrong one (F-001.1A) is seen and reported
ITEM_ID = re.compile(r"^(F-\d{3}\.\d+[^\W\d]\w*|[A-Za-z]{0,3}-?\d+(?:\.\d+)*)\b[\s:.)|*`\-\u2013\u2014]*(.*)$")


def plan_lines(p, home):
    """The items of build/<mvp | F-NNN>/plan.md, in order: [(id, title, its whole line)]. One per top-level list item,
    ### heading or table row; the id is its leading code (S1, S0.3, F-001.1a, 2) or else its position."""
    path = plan_path(p, home)
    out = []
    for line in section(path.read_text(encoding="utf-8") if path.exists() else "", "Items").splitlines():
        if not re.match(r"^(?:[-*+]|\d+[.)]|#{3,}|\|)\s", line) or re.match(r"^\|[\s|:-]*$", line):
            continue
        text = re.sub(r"[*`_]", "", re.sub(r"^(?:[-*+]|\d+[.)]|#{3,}|\|)\s*", "", line)).strip(" |")
        if not text or text.lower().startswith(("slice" + " |", "item |", "id |", "todo")):      # a table's heading row, or a TODO
            continue
        m = ITEM_ID.match(text)
        sid, rest = (m.group(1), m.group(2)) if m and m.group(2) else (str(len(out) + 1), text)
        rest = re.split(r"\s+[\u2013\u2014]\s+|\s+-\s+|\s*\|\s*|:\s", rest.strip(), maxsplit=1)[0].strip()
        out.append((sid, rest[:90] or sid, text))
    return out


def plan_items(p, home):
    return [{"id": sid, "title": name} for sid, name, _ in plan_lines(p, home)]


def item_index(e, items):
    """Which item of the plan an event names (by id, or as n/m), or -1."""
    v = str(e.get("item", ""))
    m = re.match(r"^(\d+)\s*/\s*\d+$", v)
    if m:
        return int(m.group(1)) - 1
    return next((k for k, x in enumerate(items) if v and x["id"].lower() == v.lower()), -1)


def build_state(p, home, acts):
    """The build of the MVP or a feature: its plan and crew, the six steps, progress, and every role with its agent."""
    mine = [e for e in acts if event_home(e) == home and e.get("phase") in PHASES]
    out = {"home": home, "title": "MVP" if home == "mvp" else f"{home} {p.feature(home)['title']}", "started": bool(mine)}
    items = [{**x, "state": "next"} for x in plan_items(p, home)]
    out["items"] = items
    checks = plan_checks(p, home)
    out["plan"] = {"approved": all(ok for ok, _ in checks), "waits": plan_waits(p, home),
                   "checks": [{"ok": ok, "text": t, "command": "" if ok else closer(home, "shipped", t)}
                              for ok, t in checks + split_checks(p, home)]}
    cur = mine[0] if mine else None
    if cur:
        at = PHASES.index(cur["phase"])
        start = {}                                  # each step's first event (mine is newest first)
        for e in mine:
            start[e["phase"]] = e.get("t", "")
        out["steps"] = [{"key": ph, "name": PHASE_WORDS[ph], "info": PHASE_INFO[ph][0], "who": PHASE_INFO[ph][1],
                         "state": "done" if i < at else "now" if i == at else "next", "start": start.get(ph, "")}
                        for i, ph in enumerate(PHASES)]
        logged = next((str(e["item"]) for e in mine if e.get("item")), "")   # the newest item an agent named
        m = re.match(r"^(\d+)\s*/\s*(\d+)$", logged)
        out["place"] = [int(m.group(1)), int(m.group(2))] if m and 0 < int(m.group(2)) <= 40 else None
        if items:
            at = next((k for k, x in enumerate(items) if x["id"].lower() == logged.lower()),
                      out["place"][0] - 1 if out["place"] else -1)
            if cur["phase"] == "DONE":
                at = len(items)
            for k, x in enumerate(items):
                x["state"] = "done" if k < at else "now" if k == at else "next"
            if 0 <= at < len(items):
                out["place"] = [at + 1, len(items)]
            for k, x in enumerate(items):                  # each item's own step and time, from its events
                ev = [e for e in mine if item_index(e, items) == k]
                x.update(phase=PHASE_WORDS[ev[0]["phase"]] if ev else "", start=ev[-1].get("t", "") if ev else "",
                         end=ev[0].get("t", "") if ev else "")
        out["round"], out["tests"] = cur.get("round"), cur.get("tests")
    fixed = {}                                      # a failure -> the later event in the same item that moved past it
    for n, e in enumerate(mine):
        if e.get("status") == "failed":
            after = [x for x in mine[:n] if x.get("item", "") == e.get("item", "") and x.get("status") != "failed"]
            if after:
                fixed[id(e)] = after[-1]
    out["problems"] = [{"text": e["text"], "agent": e.get("agent", ""), "t": e.get("t", ""),
                        "fixed": fixed[id(e)]["text"] if id(e) in fixed else "", "fixed_t": fixed[id(e)].get("t", "") if id(e) in fixed else ""}
                       for e in mine if e.get("status") == "failed"][:8]
    latest = {}                                     # every agent's latest event, newest first
    for e in mine:
        if e.get("agent") and e["agent"] not in latest:
            latest[e["agent"]] = e
    reviewer = stack_reviewer(p)
    planned = {}                                    # role -> its rows in the plan's crew
    for r in plan_crew(p, home):
        planned.setdefault(r["role"], []).append(r)
    crew = crew_of(p, home)
    by_role = {}
    for e in latest.values():
        by_role.setdefault(role_of(e, crew), []).append(e)

    def member(role, does, agent, e, model=""):
        state = e.get("status", "working") if e else "not started"
        if e and (state == "working" and e["phase"] != cur["phase"] or state == "failed" and id(e) in fixed):
            state = "done"
        since = min((x.get("t", "") for x in mine if e and x.get("agent") == agent and x.get("phase") == e["phase"]), default="")
        return {"role": role, "does": does, "agent": agent, "model": (e or {}).get("model") or model, "state": state,
                "doing": e["text"] if e and state == "working" else "", "t": e["t"] if e and state == "working" else "",
                "last": e["text"] if e else "", "since": since, "at": (e or {}).get("t", ""),
                # for the live view of the crew: where the agent's latest event was, and how it ended
                "phase": (e or {}).get("phase", ""), "item": str((e or {}).get("item", "")),
                "end": e["t"] if e and e.get("status") in ("done", "failed") else "",
                "tokens": (e or {}).get("tokens") or 0}

    def clean(v):
        return "" if v in ("", "-") else v

    team = []
    roles = crew_roles(p, home) + [r for r in planned if r not in ROLES]
    for role in roles:
        default, does = ROLES.get(role, ("", "called in by the planner"))
        rows = planned.get(role) or [{"agent": reviewer if role == "Language reviewer" and reviewer else default, "model": ""}]
        logged = by_role.get(role, [])
        names = {e["agent"] for e in logged}
        team += [member(role, does, e["agent"], e, next((clean(r["model"]) for r in rows if r["agent"] == e["agent"]), ""))
                 for e in logged]
        team += [member(role, does, r["agent"], None, clean(r["model"])) for r in rows
                 if clean(r["agent"]) and r["agent"] not in names and (not logged or role in planned)]
    for role, agents in by_role.items():
        if role not in roles and role not in ("Chef", "Reviewer"):
            team += [member(role, "called in when needed", e["agent"], e) for e in agents]
    out["team"] = team
    out["trail"] = [{k: e.get(k, "") for k in ("t", "phase", "agent", "status", "text")} for e in mine[:60]]
    t = token_totals([e for e in events(p, 100000) if event_home(e) == home], crew)     # the whole log, not the last page
    out["tokens"] = {"total": t["total"], "roles": sorted(t["role"].items(), key=lambda kv: -kv[1])[:6]}
    return out


def dashboard_state(p, served=False):
    """Everything the dashboard shows, as plain data. The page renders it; nothing here is HTML."""
    base = {"name": p.meta.get("name", "Product"), "served": served, "at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "stages": p.meta.get("stages", {})}
    try:
        require_valid_stages(p)
        command, why, yours = next_move_full(p)
    except SystemExit as exc:
        return {**base, "fatal": str(exc.code)}
    qs, ds, feats = p.items("Q"), p.items("D"), p.items("F")
    open_qs = [q for q in qs if q.get("Status") in ("open", "discussing")]
    accepted = [d for d in ds if d.get("Status") == "accepted"]
    waiting = waiting_on_owner(p)
    acts = events(p, 400)
    homes = p.open_homes()
    adopted = p.meta.get("adopted")

    def todo(text):
        m = re.search(r"\((/chef:[^)]+)\)", text)
        return {"text": re.sub(r"\s*\(/chef:[^)]+\)", "", text), "command": m.group(1) if m else ""}

    def decision(d):
        return {"id": d["id"], "title": d["title"], "text": first_para(section(d["text"], "Decision"), 420),
                "why": first_para(section(d["text"], "Why"), 420), "answers": ids(d.get("Answers"))}

    def question(q):
        return {"id": q["id"], "title": q["title"], "context": first_para(section(q["text"], "Context")),
                "options": bullets(section(q["text"], "Options")) or [x for x in [first_para(section(q["text"], "Options"))] if x not in ("", "-")],
                "blocking": q.get("Blocking") == "yes", "proposal": q.get("Status") == "discussing",
                "proposed": next((d["id"] for d in ds if d.get("Status") == "proposed" and q["id"] in ids(d.get("Answers"))), "")}

    inbox = [{"kind": "decision", "key": d["id"], "command": settle_command(p, d), **decision(d),
              "questions": [question(q) for q in qs if q["id"] in ids(d.get("Answers"))]}
             for d in ds if d.get("Status") == "proposed"]
    for i in homes:
        for q in open_in_build(p, i):
            inbox.append({"kind": "question", "key": q["id"], "home": i, "command": f"/chef:explore {i}",
                          "found": q.get("Found in", ""), **question(q)})
        if p.stage(i) == "building":
            titles = {x["id"]: x["title"] for x in plan_items(p, i)}
            inbox += [{"kind": "stuck", "key": f"stuck-{i}-{x['item']}", "home": i, "command": f"/chef:build {i}",
                       "item": x["item"], "title": titles.get(x["item"], x["item"]), "text": x["text"], "agent": x["agent"]}
                      for x in stuck_items(p, i)]
        if p.stage(i) == "building" and plan_waits(p, i):
            plan = plan_path(p, i).read_text(encoding="utf-8")
            inbox.append({"kind": "plan", "key": "plan-" + i, "home": i, "command": f"/chef:approve {i}",
                          "items": plan_items(p, i), "risks": bullets(section(plan, "Risks")) or
                          [x for x in [first_para(section(plan, "Risks"))] if x and not x.upper().startswith("TODO")],
                          "crew": plan_crew(p, i)})
        nxt = next_stage(p, i)
        if nxt and not starter(p, i) and all(ok for ok, _ in move_checks(p, i, nxt)):
            inbox.append({"kind": "ready", "key": "ready-" + i, "home": i, "command": f"/chef:approve {i}",
                          "from": STAGE_WORDS[p.stage(i)][0], "to": STAGE_WORDS[nxt][0]})

    questions = []
    names = {"mvp": "MVP", **{f["id"]: f["title"] for f in feats}, "": "No milestone or feature"}     # the last: `check` says what to fix
    for home, name in names.items():
        mine = sorted((q for q in open_qs if (home_of(q) if home_of(q) in names else "") == home), key=lambda q: (q.get("Blocking") != "yes", q["id"]))
        if mine:
            questions.append({"home": home, "title": name, "items": [question(q) for q in mine]})
    moved = {}                                      # when the MVP and each feature last changed stage
    for e in acts:
        if e.get("kind") == "stage" and event_home(e) and event_home(e) not in moved:
            moved[event_home(e)] = e.get("t", "")
    states = {i: home_state(p, i, feats, adopted) for i in homes}
    for i, st in states.items():
        st["moved"] = moved.get(i, "")
    vision = p.read("vision.md")
    promise = first_para(section(vision, "Promise"), 360) or first_para(section(vision, "Problem"), 360)
    return {**base,
            "inbox": inbox,
            "vision": "" if promise.upper().startswith("TODO") else promise,
            "titles": {x["id"]: x["title"] for x in qs + ds + feats},
            "summary": {"shipped": sum(p.stage(i) == "shipped" for i in homes), "items": len(homes),
                        "open": len(open_qs), "blocking": sum(q.get("Blocking") == "yes" for q in open_qs),
                        "decided": len(accepted)},
            "problems": problems(p, separation=False),
            "next": {"command": command, "why": why, "yours": yours},
            "waiting": waiting,
            "todo": [todo(w) for w in waiting],
            "activity": acts[:150],
            "builds": [build_state(p, i, acts) for i in homes if p.stage(i) == "building"],
            "focus": focus(p) or "mvp",
            "items": states,
            "board": [{"stage": s, "label": STAGE_WORDS[s][0], "hint": STAGE_WORDS[s][1],
                       "items": [i for i in homes if p.stage(i) == s]} for s in STAGES],
            "dropped": len(p.meta.get("dropped", {})),
            "proposed": [decision(d) for d in ds if d.get("Status") == "proposed"],
            "accepted": [decision(d) for d in reversed(accepted[-12:])],
            "accepted_total": len(accepted),
            "questions": questions}


def script_json(data):
    """JSON that is safe inside a <script> element: no tag can close it early."""
    return json.dumps(data).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def render_dashboard(p, served=False):
    """The whole page: the state, the vendored Preact and htm, and the app, all inline."""
    state = dashboard_state(p, served)
    read = lambda name: (DASH / name).read_text(encoding="utf-8")
    vendor = "\n".join(read(f"vendor/{v}") for v in VENDOR)
    nxt = state.get("next") or {}
    fallback = (f'<p>Next move: <code>{esc(nxt.get("command"))}</code>, {esc(nxt.get("why"))}.</p>'
                if nxt else f"<p>{esc(state.get('fatal'))}</p>")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(state['name'])} &middot; Chef</title>
<style>{read("app.css")}</style><script>{THEME_EARLY_JS}</script></head>
<body><div id="root"><noscript><h1>{esc(state['name'])}</h1>{fallback}<p>The dashboard needs JavaScript.</p></noscript></div>
<script id="chef-state" type="application/json">{script_json(state)}</script>
<script>{vendor}</script>
<script>{read("app.js")}</script></body></html>"""


# ------------------------------------------------------------------ live server
def signature(root):
    """Changes whenever a file in the product folder changes (the dashboard file itself excluded)."""
    sig = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            if name == "dashboard.html":
                continue
            try:
                st = os.stat(os.path.join(dirpath, name))
            except OSError:
                continue
            sig.append((dirpath, name, st.st_mtime_ns, st.st_size))
    return hash(tuple(sig))


def make_server(product_dir, port=8765, interval=0.5):
    root = Path(product_dir)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, body, kind="text/html; charset=utf-8", code=200):
            data = body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            path = self.path.split("?")[0]
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
            if host not in ("127.0.0.1", "localhost"):          # no DNS rebinding: local pages only
                return self.send("<p>forbidden</p>", code=403)
            try:
                p = Product(root)
                if path == "/":
                    return self.send(render_dashboard(p, served=True))
                if path == "/state.json":
                    return self.send(json.dumps(dashboard_state(p, served=True)), "application/json")
            except SystemExit as exc:
                return self.send(f"<p>{esc(exc.code)}</p>", code=500)
            if path == "/events":
                return self.stream()
            return self.send("<p>not found</p>", code=404)

        def stream(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            last, beat = signature(root), time.monotonic()
            try:
                self.wfile.write(b"retry: 1500\nevent: ready\ndata: ok\n\n")
                self.wfile.flush()
                while not self.server.stopping:
                    time.sleep(interval)
                    now = signature(root)
                    if now != last:
                        last = now
                        self.wfile.write(b"event: change\ndata: files\n\n")
                        self.wfile.flush()
                    elif time.monotonic() - beat > 15:
                        self.wfile.write(b": keep-alive\n\n")
                        self.wfile.flush()
                        beat = time.monotonic()
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    server.daemon_threads = True
    server.stopping = False
    return server


def cmd_serve(args):
    Product(args.dir)                                       # fails early on a missing product folder
    try:
        server = make_server(args.dir, args.port)
    except OSError as exc:
        raise SystemExit(f"cannot listen on port {args.port} ({exc}); pass --port with another number")
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"live dashboard: {url}  (this machine only; Ctrl+C stops it)", flush=True)
    if args.open:
        threading.Timer(0.3, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.stopping = True
        server.server_close()


# ------------------------------------------------------------------ entry point
def kit_version():
    try:
        return json.loads((KIT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    except (OSError, KeyError, ValueError):
        return "unknown"


def feature_id(value):
    if not re.fullmatch(r"F-\d{3}", value):
        raise argparse.ArgumentTypeError(f"{value!r} is not a feature id, e.g. F-001")
    return value


def add_target(s):
    s.add_argument("home", metavar="milestone|feature", help="mvp, the only milestone, or a feature id, e.g. F-001")


def add_home(s, required=False):
    home = s.add_mutually_exclusive_group(required=required)
    home.add_argument("--milestone", dest="home", choices=["mvp"])
    home.add_argument("--feature", dest="home", metavar="F-NNN", type=feature_id, help="a feature id, e.g. F-001")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dir", default="product", help="product folder (default: ./product)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init")
    s.add_argument("--name", required=True)
    s.add_argument("--keep", action="store_true", help="the folder holds older notes: add only the missing files")
    for name in ("detect", "scan", "skills"):
        s = sub.add_parser(name)
        s.add_argument("--project", default=".", help="the product's repository (default: .)")
    s = sub.add_parser("adopt")
    s.add_argument("--reason", required=True)
    s = sub.add_parser("reopen")
    add_target(s)
    s.add_argument("--reason", required=True)
    s = sub.add_parser("log")
    s.add_argument("text")
    s.add_argument("--kind", default="note", help="note, build, test, review, design, discovery, ...")
    add_home(s)
    s.add_argument("--phase", choices=PHASES)
    s.add_argument("--item", metavar="ITEM", help="the item of the build plan, e.g. S2 or 2/5")
    s.add_argument("--round", type=int, choices=[1, 2, 3])
    s.add_argument("--tests", help="e.g. 12/14")
    s.add_argument("--command", help="the /chef command running")
    s.add_argument("--agent", help="the agent doing this step, e.g. chef:tester")
    s.add_argument("--role", help="its role, e.g. Tester (guessed from the agent if left out)")
    s.add_argument("--model", help="the model it runs on")
    s.add_argument("--status", choices=AGENT_STATUSES, default="working", help="the agent's state (default: working)")
    s.add_argument("--tokens", type=int, help="the tokens the agent used, from its result, when it ends")
    s = sub.add_parser("add-question")
    s.add_argument("--title", required=True)
    add_home(s, required=True)
    s.add_argument("--item", metavar="ITEM",
                   help="found while building this item of the plan, e.g. S2: the question is blocking and pauses it")
    s.add_argument("--blocking", action="store_true")
    s.add_argument("--context")
    s.add_argument("--options")
    s = sub.add_parser("add-decision")
    s.add_argument("--title", required=True)
    s.add_argument("--decision", required=True)
    s.add_argument("--why")
    s.add_argument("--consequences")
    s.add_argument("--answers", default="")
    s.add_argument("--source")
    s.add_argument("--accepted", action="store_true", help="only on the owner's explicit word")
    s = sub.add_parser("accept")
    s.add_argument("id")
    s = sub.add_parser("add-feature")
    s.add_argument("--title", required=True)
    s.add_argument("--label", choices=LABELS, required=True)
    s.add_argument("--goal")
    s.add_argument("--size", choices=SIZES, default="complex",
                   help="small: no new screen, data change or outside service, one item (no checklist)")
    s = sub.add_parser("add-term")
    s.add_argument("term")
    s.add_argument("definition")
    s.add_argument("--avoid", metavar="W1,W2", help="the words it replaces; left out, a term already there keeps its own")
    s = sub.add_parser("checklist")
    add_target(s)
    s = sub.add_parser("drop")
    s.add_argument("id")
    s.add_argument("--reason", required=True)
    s = sub.add_parser("stage")
    add_target(s)
    s.add_argument("to", nargs="?", choices=STAGES)
    s = sub.add_parser("task")
    add_target(s)
    s.add_argument("--item", metavar="ITEM", help="the item's id from the plan, e.g. S1")
    s.add_argument("--role", required=True, help="a role of the crew, e.g. Tester, Builder, QA, Security reviewer")
    s.add_argument("--agent", help="which agent, when the crew has more than one for the role")
    s.add_argument("--phase", choices=PHASES, help="the build step (default: the role's own, a tester's is TESTS)")
    s.add_argument("--round", type=int, default=1, choices=[1, 2, 3])
    s.add_argument("--input", action="append", help="a file this agent must read, e.g. the report it fixes")
    s = sub.add_parser("cost")
    add_target(s)
    s = sub.add_parser("retro")
    add_target(s)
    s = sub.add_parser("lesson")
    s.add_argument("text")
    add_home(s, required=True)
    s.add_argument("--about", choices=list(LESSON_SECTIONS), default="product", help="chef: a proposal for Chef itself")
    s = sub.add_parser("guard")
    add_target(s)
    s.add_argument("--item", metavar="ITEM", required=True, help="the item's id from the plan, e.g. S1")
    s = sub.add_parser("plan")
    add_target(s)
    s.add_argument("--approve", action="store_true", help="only on the owner's explicit yes to the plan and its crew")
    s = sub.add_parser("move-over")
    s.add_argument("--yes", action="store_true", help="only on the owner's explicit yes to the listed changes")
    for name in ("next", "status", "check"):
        sub.add_parser(name)
    s = sub.add_parser("dashboard")
    s.add_argument("--out")
    s.add_argument("--open", action="store_true", help="open it in the local browser")
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--open", action="store_true", help="open it in the local browser")
    for name in ("deps", "settings"):
        s = sub.add_parser(name)
        s.add_argument("--project", default=".", help="the product's repository (default: .)")
    args = ap.parse_args(argv)
    if re.fullmatch(r"mvp|F-\d{3}", getattr(args, "item", None) or ""):
        raise SystemExit(f"--item is an item of the build plan, not {args.item}: use --feature F-NNN for a feature, "
                         "--milestone mvp for the MVP")
    # /chef:start runs detect, then move-over; everything else waits until the folder is moved
    if args.cmd not in ("detect", "move-over") and (Path(args.dir) / "product.json").exists() and old_layout(Product(args.dir)):
        raise SystemExit(f"{args.dir} is in the layout of an earlier Chef. Run /chef:start: it shows what will change and "
                         "moves it over on your yes")
    {"init": cmd_init, "add-question": cmd_add_question, "add-decision": cmd_add_decision,
     "accept": cmd_accept, "add-feature": cmd_add_feature, "add-term": cmd_add_term, "checklist": cmd_checklist, "drop": cmd_drop, "stage": cmd_stage, "plan": cmd_plan, "task": cmd_task, "guard": cmd_guard, "cost": cmd_cost, "retro": cmd_retro, "lesson": cmd_lesson, "next": cmd_next, "status": cmd_status,
     "check": cmd_check, "dashboard": cmd_dashboard, "deps": cmd_deps, "settings": cmd_settings,
     "detect": cmd_detect, "scan": cmd_scan, "adopt": cmd_adopt, "reopen": cmd_reopen, "log": cmd_log,
     "serve": cmd_serve, "move-over": cmd_move_over, "skills": cmd_skills}[args.cmd](args)


if __name__ == "__main__":
    main()
