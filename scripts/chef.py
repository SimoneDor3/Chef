#!/usr/bin/env python3
"""Chef: the tool behind a product folder, from first idea to a shipped product.

Usage: python chef.py [--dir PRODUCT_DIR] <command> [options]

Commands
  detect [--project DIR]        new, adopt or continue: what /chef:start should do here
  scan [--project DIR]          the stack visible from the project's manifest files
  init --name NAME [--keep]     create a product folder from Chef's templates
  adopt --reason ...            mark the MVP shipped: the existing code is the MVP
  reopen ITEM --reason ...      move a locked item one stage back (scoped, designed, shipped)
  log TEXT [--phase --agent ...] record what Chef and its agents are doing, for the live dashboard
  add-topic ...                 add a topic to topics.md, labelled MVP or later
  add-question ...              record a new open question (prints its id)
  add-decision ...              record a decision, proposed unless --accepted (prints its id)
  accept D-001                  accept a decision; questions it answers become decided
  add-feature ...               write a feature file; a later feature starts at stage idea
  topic ID STATUS               set a topic to open, in progress or covered
  drop F-001 --reason ...       park a later idea for good (its file and id stay)
  stage ITEM [STAGE]            show an item's stage and checks, or move it one stage on
  next                          the suggested next move
  status                        one-screen summary: stages, waiting on the owner, next move
  check                         validate every file, every link, and the Chef/product separation
  dashboard [--out F] [--open]  write the dashboard as a static snapshot, and open it
  serve [--port N] [--open]     the live dashboard on localhost, updated as files change
  deps [--project DIR]          check the bundled plugins and the tools Chef needs, and the fallbacks
  skills [--project DIR]        bundled and optional skills, toolset.json names: installed or not
  settings [--project DIR]      merge Chef's settings into the project's .claude/settings.json

ITEM is `mvp` or a feature id (F-001). Standard library only, so it runs anywhere Python 3.9+
does. The product folder defaults to ./product; pass --dir to point elsewhere.
"""
import argparse
import datetime as dt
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
STAGES = ["idea", "discovering", "scoped", "designing", "designed", "building", "shipped"]
# moves that start work (made by discover/design/build); every other move needs /chef:approve
STARTED_BY = {"discovering": "/chef:discover", "designing": "/chef:design", "building": "/chef:build"}
LABELS = ["MVP", "later"]
Q_STATUSES = ["open", "discussing", "decided", "dropped"]
D_STATUSES = ["proposed", "accepted", "superseded", "rejected"]
TOPIC_STATUSES = ["open", "in progress", "covered"]
# plain words for every stage: (label, what it means), shown on the dashboard
STAGE_WORDS = {
    "idea": ("Idea", "captured, not explored yet"),
    "discovering": ("Exploring", "working out what it should do"),
    "scoped": ("Scope locked", "what it does is agreed"),
    "designing": ("Designing", "screens being drawn"),
    "designed": ("Design locked", "screens approved"),
    "building": ("Building", "tests, code and reviews"),
    "shipped": ("Shipped", "done and in use"),
}
REOPEN = {"scoped": "discovering", "designed": "designing", "shipped": "building"}
PHASES = ["PLAN", "TESTS", "BUILD", "VERIFY", "REVIEW", "DONE"]
PHASE_WORDS = {"PLAN": "Plan", "TESTS": "Tests first", "BUILD": "Build", "VERIFY": "Verify", "REVIEW": "Review", "DONE": "Done"}
# each build step in plain words: (what happens, who does it)
PHASE_INFO = {
    "PLAN": ("Splits the work into small slices and picks who does what. You approve the plan.", "Planner"),
    "TESTS": ("Writes tests that fail until the feature works, before any code.", "Tester"),
    "BUILD": ("Writes the code that makes those tests pass, one slice at a time.", "Builder"),
    "VERIFY": ("Runs every test and tries the awkward cases.", "Tester"),
    "REVIEW": ("Independent reviewers check security, the code and the language. Problems go back to Build.", "Reviewers"),
    "DONE": ("A summary of what was built, for your sign-off, then a commit.", "You"),
}
# the build team: role -> (default agent, what it does)
ROLES = {
    "Planner": ("planner", "plans the slices and settles disagreements"),
    "Tester": ("tdd-guide", "writes and runs the tests"),
    "Builder": ("builder", "writes the code"),
    "Security reviewer": ("security-reviewer", "checks every slice for security problems"),
    "Code reviewer": ("ponytail-review", "checks the code stays simple"),
    "Language reviewer": ("the stack's reviewer", "checks the code fits the language and framework"),
}
AGENT_STATUSES = ["working", "done", "waiting", "failed"]


def role_of(event):
    """The build role behind an event: given, guessed from the agent's name, or from the step."""
    if event.get("role"):
        return event["role"]
    agent = str(event.get("agent", ""))
    for role, names in (("Planner", ("planner", "architect")), ("Tester", ("tdd-guide", "e2e-runner", "tester")),
                        ("Security reviewer", ("security-reviewer",)), ("Code reviewer", ("ponytail-review", "code-reviewer")),
                        ("Builder", ("builder", "build-error-resolver", "build-resolver"))):
        if any(agent == n or agent.endswith(n) for n in names):
            return role
    if agent.endswith("-reviewer"):
        return "Language reviewer"
    if agent in ("pr-test-analyzer", "silent-failure-hunter", "a11y-architect"):
        return "Extra reviewer"
    return {"PLAN": "Planner", "TESTS": "Tester", "BUILD": "Builder", "VERIFY": "Tester", "REVIEW": "Reviewer",
            "DONE": "Chef"}.get(event.get("phase"), "Chef")
# skills Chef uses from the bundled mattpocock-skills plugin: (name, used in)
BUNDLED_SKILLS = [
    ("wayfinder", "items too big for one session: a map of decisions (the owner starts it)"),
    ("grilling", "discovery: hard questions, one at a time"),
    ("domain-modeling", "discovery: the glossary and decision records"),
    ("research", "facts from outside the repository"),
    ("prototype", "a rough version to react to"),
    ("diagnosing-bugs", "/chef:bug"),
    ("to-tickets", "cutting a build plan into slices (the owner starts it)"),
]
# open skills Chef suggests on top: (name, source, used in)
OPTIONAL_SKILLS = [
    ("find-skills", "vercel-labs/skills", "finding skills for the stack"),
    ("git-guardrails-claude-code", "mattpocock/skills", "safety: blocks dangerous git commands"),
]
# what Chef does when a dependency is missing
FALLBACKS = {
    "plugin ecc": "the build roles run as general agents with the same instructions",
    "plugin ponytail": "ECC code-reviewer reviews instead of Ponytail",
    "plugin mattpocock-skills": "Chef asks its questions itself and plans large items as discovery topics",
    "uv": "only needed for Graphify",
    "Graphify CLI": "build agents search the code directly",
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
    return bool(re.search(r"^- \*\*AC-\d+\*\* (?!Given \.\.\.)", section(text, "Acceptance criteria"), re.M))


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

    def topics(self):
        rows = []
        for line in self.read("topics.md").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
            if len(cells) >= 5 and re.match(r"^[a-z0-9][a-z0-9-]*$", cells[0]) and cells[0] != "id":
                rows.append({"id": cells[0], "name": cells[1], "label": cells[2], "status": cells[3], "scope": cells[4]})
        return rows

    def screens(self):
        return [{"path": s, **fields(s.read_text(encoding="utf-8"))} for s in sorted((self.root / "design").glob("**/*.md"))
                if s.name not in ("README.md", "system.md")]

    def stage(self, item):
        return self.meta["stages"].get(item)

    def state(self, fid):
        """A feature's stage, or 'dropped', or 'with the MVP'."""
        return self.stage(fid) or ("dropped" if fid in self.meta.get("dropped", {}) else "with the MVP")

    def open_items(self):
        """Items with a stage of their own, in order: the MVP, then later features."""
        return ["mvp"] + [f["id"] for f in self.items("F") if f["id"] in self.meta["stages"]]


# ------------------------------------------------------------------ stages
def move_checks(p, item, target):
    """List of (passed, description) that must all pass before `item` moves to `target`."""
    out = []
    if item == "mvp":
        if target == "discovering":
            left = unfilled(p.read("vision.md"))
            out.append((not left, "vision filled in" + (f" (still empty: {', '.join(left)})" if left else "")))
        elif target == "scoped":
            for name in ("vision.md", "mvp.md"):
                left = unfilled(p.read(name))
                out.append((not left, f"{name} filled in" + (f" (still empty: {', '.join(left)})" if left else "")))
            mvp_topics = [t for t in p.topics() if t["label"] == "MVP"]
            left = [t["id"] for t in mvp_topics if t["status"] != "covered"]
            out.append((not left, f"all {len(mvp_topics)} MVP topics covered" + (f" (not yet: {', '.join(left)})" if left else "")))
            feats = [f for f in p.items("F") if f.get("Label") == "MVP"]
            no_ac = [f["id"] for f in feats if not has_criteria(f["text"])]
            out.append((bool(feats) and not no_ac, "every MVP feature has acceptance criteria"
                        + (f" (missing: {', '.join(no_ac)})" if no_ac else "" if feats else " (no MVP feature yet)")))
            out.append(((p.root / "toolset.json").exists(), "toolset.json written from the stack decision"))
    else:
        f = p.feature(item)
        if target == "scoped":
            out.append((not unfilled(f["text"]) and has_criteria(f["text"]), f"{item} has a goal and acceptance criteria"))
            live = {q["id"] for q in p.items("Q") if q.get("Status") in ("open", "discussing")}
            still = [q for q in ids(section(f["text"], "Open points")) if q in live]
            out.append((not still, f"no open point left in {item}" + (f" ({', '.join(still)})" if still else "")))
    if target == "scoped":
        blocking = [q["id"] for q in p.items("Q") if q.get("Status") in ("open", "discussing") and q.get("Blocking") == "yes"]
        out.append((not blocking, "no blocking question open" + (f" ({', '.join(blocking)})" if blocking else "")))
        proposed = [d["id"] for d in p.items("D") if d.get("Status") == "proposed"]
        out.append((not proposed, "no decision waiting for the owner" + (f" ({', '.join(proposed)})" if proposed else "")))
    elif target == "designed":
        out.append((fields(p.read("design/system.md")).get("Status") == "approved", "design system approved"))
        mine = [s for s in p.screens() if s.get("Item") == item]
        pending = [s["path"].stem for s in mine if s.get("Status") != "approved"]
        out.append((bool(mine) and not pending, f"every screen for {item} approved"
                    + (f" (pending: {', '.join(pending)})" if pending else "" if mine else " (no screen yet)")))
    elif target == "building" and item != "mvp":
        out.append((p.stage("mvp") == "shipped", "the MVP is shipped"))
    elif target == "shipped":
        out.append(((p.root / "build" / item / "summary.md").exists(), f"build/{item}/summary.md written"))
    return out


def next_stage(stage):
    return STAGES[STAGES.index(stage) + 1] if stage in STAGES[:-1] else None


def require_valid_stages(p):
    """Commands that reason about stages stop here, with a clear message, on a bad product.json."""
    bad = {i: s for i, s in p.meta["stages"].items() if s not in STAGES}
    if "mvp" not in p.meta["stages"]:
        raise SystemExit("product.json has no stage for mvp; run `chef.py check`")
    if bad:
        raise SystemExit(f"product.json has unknown stages {bad}; expected one of {STAGES}")


def check_item(p, item):
    require_valid_stages(p)
    if item != "mvp":
        f = p.feature(item)
        if not f:
            raise SystemExit(f"{item} not found")
        if f.get("Label") == "MVP":
            raise SystemExit(f"{item} is labelled MVP: it travels with the MVP (use `mvp`)")
    if not p.stage(item):
        raise SystemExit(f"{item} has no stage in product.json")


def cmd_stage(args):
    p = Product(args.dir)
    check_item(p, args.item)
    now = p.stage(args.item)
    nxt = next_stage(now)
    if not args.to:
        print(f"{args.item}: {now}")
        if nxt:
            for ok, text in move_checks(p, args.item, nxt):
                print(("PASS   " if ok else "OPEN   ") + text)
            print(f"next: {nxt} (" + (f"starts with {STARTED_BY[nxt]})" if nxt in STARTED_BY else "needs /chef:approve)"))
        return
    if args.to != nxt:
        raise SystemExit(f"{args.item} is {now}; it can only move to {nxt or 'nothing (shipped)'}, one stage at a time")
    failed = [t for ok, t in move_checks(p, args.item, nxt) if not ok]
    if failed:
        print(f"refused: {args.item} cannot move to {nxt} yet")
        for t in failed:
            print("MISSING", t)
        sys.exit(1)
    p.meta["stages"][args.item] = nxt
    p.save()
    log_event(p, "stage", f"{args.item}: {now} -> {nxt}", item=args.item)
    print(f"{args.item}: {now} -> {nxt}")


def focus(p):
    """The item to work on: the MVP until shipped, then the most advanced unfinished feature."""
    if p.stage("mvp") != "shipped":
        return "mvp"
    live = [i for i in p.open_items() if p.stage(i) != "shipped"]
    return max(live, key=lambda i: STAGES.index(p.stage(i)), default=None)


def next_move(p):
    """(command, why): the one move Chef suggests now."""
    require_valid_stages(p)
    left = unfilled(p.read("vision.md"))
    if left:
        return "/chef:vision", "finish the vision: " + ", ".join(left)
    item = focus(p)
    proposed = [d for d in p.items("D") if d.get("Status") == "proposed"]
    if proposed:
        d = proposed[0]
        topics = [q.get("Topic") for q in p.items("Q") if q["id"] in ids(d.get("Answers"))]
        return f"/chef:discover {topics[0] if topics else item or 'mvp'}", f"{d['id']} ({d['title']}) waits for your yes or no"
    if item is None:
        return "/chef:idea", "everything is shipped: capture the next idea"
    stage = p.stage(item)
    nxt = next_stage(stage)
    failed = [t for ok, t in move_checks(p, item, nxt) if not ok]
    if nxt in STARTED_BY:
        if nxt == "designing" and fields(p.read("design/system.md")).get("Status") != "approved":
            return "/chef:design system", "set the shared look before designing screens"
        return f"{STARTED_BY[nxt]} {item}", ("first: " + failed[0]) if failed else f"move {item} to {nxt}"
    if not failed:
        return f"/chef:approve {item}", f"{item} is ready to be {nxt}: say yes or no"
    if stage == "discovering" and item == "mvp":
        topics = sorted((t for t in p.topics() if t["label"] == "MVP" and t["status"] != "covered"),
                        key=lambda t: t["status"] != "in progress")
        if topics:
            return f"/chef:discover {topics[0]['id']}", f"settle the MVP topic '{topics[0]['name']}'"
    command = {"discovering": "/chef:discover", "designing": "/chef:design", "building": "/chef:build"}[stage]
    return f"{command} {item}", "still missing: " + failed[0]


def waiting_on_owner(p):
    out = [f"{d['id']}: {d['title']} (decision)" for d in p.items("D") if d.get("Status") == "proposed"]
    for item in p.open_items():
        nxt = next_stage(p.stage(item))
        if nxt and nxt not in STARTED_BY and all(ok for ok, _ in move_checks(p, item, nxt)):
            out.append(f"{item}: ready to be {nxt} (/chef:approve {item})")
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


def log_event(p, kind, text, **extra):
    """Append one line to activity.jsonl, which feeds the live dashboard. Never fails a command."""
    event = {"t": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "kind": kind, "text": text}
    event.update({k: v for k, v in extra.items() if v not in (None, "")})
    try:
        with (p.root / "activity.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event) + "\n")
    except OSError:
        pass


def cmd_log(args):
    p = Product(args.dir)
    if args.phase and not args.item:
        raise SystemExit("--phase needs --item (mvp or a feature id)")
    if (args.agent or args.role) and not args.phase:
        raise SystemExit("--agent and --role need --phase (the build step the agent works in)")
    log_event(p, args.kind, args.text, item=args.item, phase=args.phase, slice=args.slice,
              round=args.round, tests=args.tests, command=args.command, agent=args.agent, role=args.role,
              model=args.model, status=args.status if args.agent else None)
    print("logged")


def cmd_adopt(args):
    """The existing code is the MVP: mark it shipped without the build loop, after the owner's word."""
    p = Product(args.dir)
    require_valid_stages(p)
    if p.stage("mvp") not in ("idea", "discovering"):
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
    log_event(p, "stage", f"MVP adopted as shipped: {args.reason}", item="mvp")
    print(f"mvp: {before} -> shipped (adopted)")


def cmd_reopen(args):
    p = Product(args.dir)
    check_item(p, args.item)
    now = p.stage(args.item)
    if now not in REOPEN:
        raise SystemExit(f"{args.item} is {now}; only {', '.join(REOPEN)} can be reopened")
    back = REOPEN[now]
    p.meta["stages"][args.item] = back
    p.meta.setdefault("reopened", []).append({"item": args.item, "from": now, "to": back, "date": today(),
                                               "reason": args.reason})
    p.save()
    log_event(p, "stage", f"{args.item} reopened: {now} -> {back} ({args.reason})", item=args.item)
    print(f"{args.item}: {now} -> {back}")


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


def cmd_add_topic(args):
    p = Product(args.dir)
    if not re.match(r"^[a-z0-9][a-z0-9-]*$", args.id):
        raise SystemExit("topic id: lowercase letters, digits and dashes only")
    if args.id in {t["id"] for t in p.topics()}:
        raise SystemExit(f"topic {args.id!r} already exists")
    if any(c in (args.name + (args.scope or "")) for c in "|\n\r"):
        raise SystemExit("topic name and scope cannot contain '|' or line breaks")
    row = f"| {args.id} | {args.name} | {args.label} | open | {args.scope or '-'} |"
    (p.root / "topics.md").write_text(p.read("topics.md").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
    print(args.id)


def cmd_add_question(args):
    p = Product(args.dir)
    known = {t["id"] for t in p.topics()}
    if args.topic not in known:
        raise SystemExit(f"unknown topic {args.topic!r}; add it first with add-topic ({', '.join(sorted(known))})")
    qid = p.next_id("Q")
    body = fill("question.md", ID=qid, TITLE=args.title, TOPIC=args.topic, BLOCKING="yes" if args.blocking else "no",
                DATE=today(), CONTEXT=args.context or "", OPTIONS=args.options or "-")
    (p.root / "questions" / f"{qid}-{slug(args.title)}.md").write_text(body, encoding="utf-8")
    log_event(p, "question", f"{qid} raised: {args.title}")
    print(qid)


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
    body = fill("feature.md", ID=fid, TITLE=args.title, LABEL=args.label, GOAL=args.goal or "TODO")
    (p.root / "features" / f"{fid}-{slug(args.title)}.md").write_text(body, encoding="utf-8")
    if args.label == "later":
        p.meta["stages"][fid] = "idea"
        p.save()
    log_event(p, "feature", f"{fid} added ({args.label}): {args.title}", item=fid if args.label == "later" else "mvp")
    print(fid)


def cmd_topic(args):
    p = Product(args.dir)
    text = p.read("topics.md")
    pattern = re.compile(r"^(\|\s*" + re.escape(args.id) + r"\s*\|[^|]*\|[^|]*\|\s*)([^|]*?)(\s*\|)", re.M)
    if not pattern.search(text):
        raise SystemExit(f"unknown topic {args.id!r}")
    (p.root / "topics.md").write_text(pattern.sub(lambda m: m.group(1) + args.status + m.group(3), text, count=1),
                                      encoding="utf-8")
    log_event(p, "topic", f"topic {args.id}: {args.status}")
    print(f"{args.id}: {args.status}")


def cmd_drop(args):
    """Park a later feature for good. The file stays, so its id is never reused."""
    p = Product(args.dir)
    check_item(p, args.id)
    if p.stage(args.id) not in ("idea", "discovering"):
        raise SystemExit(f"{args.id} is {p.stage(args.id)}; only an idea or a feature in discovery can be dropped")
    del p.meta["stages"][args.id]
    p.meta.setdefault("dropped", {})[args.id] = f"{today()}: {args.reason}"
    p.save()
    log_event(p, "feature", f"{args.id} dropped: {args.reason}", item=args.id)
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
    topics = p.topics()
    for t in topics:
        if t["status"] not in TOPIC_STATUSES:
            errs.append(f"topics.md: {t['id']} has status {t['status']!r}, expected one of {TOPIC_STATUSES}")
        if t["label"] not in LABELS:
            errs.append(f"topics.md: {t['id']} has label {t['label']!r}, expected one of {LABELS}")
    known_topics = {t["id"] for t in topics}
    qs, ds, fs = p.items("Q"), p.items("D"), p.items("F")
    known = {i["id"] for i in qs + ds + fs}
    accepted = {d["id"] for d in ds if d.get("Status") == "accepted"}
    for q in qs:
        where = q["path"].name
        for key in ("Status", "Topic", "Blocking", "Raised", "Answered by"):
            if key not in q:
                errs.append(f"{where}: missing field {key}")
        if q.get("Status") not in Q_STATUSES:
            errs.append(f"{where}: status {q.get('Status')!r} not in {Q_STATUSES}")
        if q.get("Topic") not in known_topics:
            errs.append(f"{where}: topic {q.get('Topic')!r} is not in topics.md")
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
    for item in qs + ds + fs:
        for ref in ids(item["text"]):
            if ref not in known:
                errs.append(f"{item['path'].name}: refers to unknown {ref}")
    for item, stage in p.meta["stages"].items():
        if stage not in STAGES:
            errs.append(f"product.json: {item} has stage {stage!r}, expected one of {STAGES}")
        if item != "mvp" and item not in {f["id"] for f in fs}:
            errs.append(f"product.json: stage for unknown item {item}")
    if "mvp" not in p.meta["stages"]:
        errs.append("product.json: no stage for mvp")
    for name in ("vision.md", "mvp.md", "topics.md"):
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
    """The plugins Chef's marketplace bundles with Chef, each pinned by commit."""
    data = json.loads((KIT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return [p for p in data["plugins"] if p["name"] != "chef"]


def dep_checks(project):
    out = [(sys.version_info >= (3, 9), "Python 3.9+ for chef.py", "install Python 3.9 or newer")]
    for plugin in bundled():
        out.append((plugin_found(plugin["name"], project), f"plugin {plugin['name']}", BUNDLED_HINT))
    out.append((bool(shutil.which("uv")), "uv", "install uv: https://docs.astral.sh/uv/"))
    out.append((bool(shutil.which("graphify")), "Graphify CLI", "install Graphify with uv (needs Python 3.11+)"))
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
    print("Bundled with Chef (from mattpocock-skills)")
    for name, used in BUNDLED_SKILLS:
        ok = skill_installed(name, project, found)
        print(f"  {'OK     ' if ok else 'MISSING'} {name:<28} {used}" + ("" if ok else f"\n          {BUNDLED_HINT}"))
    print("Optional (install: copied into this repository, so updates never arrive unreviewed)")
    for name, source, used in OPTIONAL_SKILLS:
        ok = skill_installed(name, project, found)
        print(f"  {'OK     ' if ok else 'MISSING'} {name:<28} {used}"
              + ("" if ok else f"\n          npx skills add {source}@{name} -y"))
    path = Path(args.dir) / "toolset.json"
    if not path.exists():
        print("toolset.json: not written yet (the stack decision writes it)")
        return
    try:
        toolset = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise SystemExit(f"toolset.json is not valid JSON ({exc})")
    bad = 0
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
        print("ECC names in toolset.json: not verified (ECC plugin not found)")
        return
    for kind, names, test in (("agent", agents, lambda n: (ecc / "agents" / f"{n}.md").exists()),
                              ("skill", skills, lambda n: (ecc / "skills" / n / "SKILL.md").exists())):
        for n in names:
            if not test(n):
                print(f"UNKNOWN ECC {kind} {n!r} in toolset.json")
                bad += 1
    print(f"ECC names in toolset.json: {len(agents) + len(skills) - bad} of {len(agents) + len(skills)} found")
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
    if "PONYTAIL_DEFAULT_MODE" not in env:
        env["PONYTAIL_DEFAULT_MODE"] = "off"
        changed.append("Ponytail off by default")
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
    return para if len(para) <= limit else para[:limit].rsplit(" ", 1)[0] + "..."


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
            out.append(e)
    return out


def closer(item, target, text):
    """The command that closes an open check."""
    if text.startswith("design system"):
        return "/chef:design system"
    if text.startswith("the MVP is shipped"):
        return "/chef:build mvp"
    if item == "mvp" and target == "discovering":
        return "/chef:vision"
    m = re.search(r"MVP topics covered \(not yet: ([a-z0-9-]+)", text)
    if m:
        return f"/chef:discover {m.group(1)}"
    return {"scoped": "/chef:discover", "designed": "/chef:design", "shipped": "/chef:build"}.get(target, "") + f" {item}"


CSS = """
:root{--bg:oklch(97.4% .006 215);--panel:oklch(99.5% .002 215);--soft:oklch(94% .01 215);--ink:oklch(24% .02 240);--muted:oklch(46% .02 240);--line:oklch(89.5% .012 215);--accent:oklch(47% .09 200);--warm:oklch(48% .12 55);--bad:oklch(51% .16 30);--ok:oklch(49% .1 150)}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:oklch(18% .014 235);--panel:oklch(21.5% .016 235);--soft:oklch(26% .018 235);--ink:oklch(95% .008 215);--muted:oklch(75% .016 235);--line:oklch(32% .018 235);--accent:oklch(79% .09 200);--warm:oklch(81% .12 70);--bad:oklch(75% .14 30);--ok:oklch(79% .11 150)}}
:root[data-theme="dark"]{--bg:oklch(18% .014 235);--panel:oklch(21.5% .016 235);--soft:oklch(26% .018 235);--ink:oklch(95% .008 215);--muted:oklch(75% .016 235);--line:oklch(32% .018 235);--accent:oklch(79% .09 200);--warm:oklch(81% .12 70);--bad:oklch(75% .14 30);--ok:oklch(79% .11 150)}
:root{color-scheme:light dark}:root[data-theme="light"]{color-scheme:light}:root[data-theme="dark"]{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
::selection{background:color-mix(in oklab,var(--accent) 28%,transparent)}
main{max-width:1080px;margin:0 auto;padding:32px 20px 64px}
button{font:inherit;color:inherit}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
code{font:500 13px/1.4 ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere}
.id{color:var(--muted);margin-right:4px;white-space:nowrap}
h1{margin:0;font-size:26px;font-weight:700;letter-spacing:-.02em;line-height:1.2}
h2{font-size:19px;font-weight:650;letter-spacing:-.01em;line-height:1.3;margin:52px 0 14px}
h2 small{font-size:15px;font-weight:400;color:var(--muted);margin-left:4px}
h3{font-size:15px;font-weight:650;margin:24px 0 6px}
p{margin:0}h2,h3{text-wrap:balance}.sum,.why{text-wrap:pretty}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.muted,time{color:var(--muted)}time{font-size:13px;white-space:nowrap}
.bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.sum{margin:4px 0 24px;color:var(--muted)}
.tools{display:flex;gap:2px;align-items:center}
.tool{display:inline-flex;align-items:center;gap:8px;font-size:13px;color:var(--muted);background:none;border:0;border-radius:8px;padding:6px 10px}
button.tool{cursor:pointer}button.tool:hover{background:var(--soft);color:var(--ink)}
.dot{width:8px;height:8px;border-radius:50%;background:var(--muted);flex:none;display:inline-block}
.live .dot,.dot.on{background:var(--ok)}.dot.off{background:var(--muted)}.down .dot{background:var(--bad)}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px 24px}
.alert{background:color-mix(in oklab,var(--bad) 9%,var(--panel));border:1px solid color-mix(in oklab,var(--bad) 35%,var(--line));border-radius:12px;padding:12px 16px;margin:0 0 16px}
.next{border-color:color-mix(in oklab,var(--accent) 45%,var(--line))}
.next h2{margin:0 0 8px}
.cmdrow{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.cmdrow code{font-size:22px;font-weight:600;letter-spacing:-.01em}
.copy{font-size:13px;font-weight:600;border:1px solid var(--line);background:var(--panel);border-radius:8px;padding:4px 10px;cursor:pointer}
.copy:hover{border-color:var(--accent);color:var(--accent)}
.why{color:var(--muted);margin-top:4px;max-width:72ch}
.wait{list-style:none;margin:0;padding:0}
.wait li{display:flex;gap:10px;align-items:baseline;padding:4px 0}
.wait li:before{content:"";width:7px;height:7px;border-radius:50%;background:var(--warm);flex:none;transform:translateY(-1px)}
.rightnow{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-top:18px;padding-top:14px;border-top:1px solid var(--line)}
.rightnow .what{flex:1;min-width:0;overflow-wrap:anywhere}
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.steps li{display:flex;align-items:center;gap:6px;padding-top:10px;border-top:3px solid var(--line);font-size:14px;color:var(--muted);min-width:0}
.steps li.done{border-top-color:var(--ok);color:var(--ink)}
.steps li.now{border-top-color:var(--accent);color:var(--ink);font-weight:650}
.ic{width:15px;height:15px;flex:none;color:var(--ok)}
.stepnote{margin-top:14px;max-width:72ch}
.progress{display:flex;gap:8px 20px;flex-wrap:wrap;align-items:center;margin-top:12px;color:var(--muted);font-size:14px}
.bars{display:inline-flex;gap:3px;width:120px;vertical-align:middle;margin-left:8px}.bars i{flex:1;height:6px;border-radius:3px;background:var(--soft)}
.bars i.done{background:var(--ok)}.bars i.now{background:var(--accent)}
.tablewrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:14px}
th{text-align:left;font-size:13px;font-weight:500;color:var(--muted);padding:8px 10px;border-bottom:1px solid var(--line)}
td{padding:10px;border-bottom:1px solid var(--line);vertical-align:top}tr:last-child td{border-bottom:0}
td small{display:block;color:var(--muted);font-size:13px}
.team{margin-top:20px}.team tr.working td{background:color-mix(in oklab,var(--accent) 6%,transparent)}
.team .doing{max-width:32ch;overflow-wrap:anywhere}
.st{display:inline-flex;align-items:center;gap:6px;font-size:13px;white-space:nowrap;color:var(--muted)}
.st:before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.st.working{color:var(--accent)}.st.done{color:var(--ok)}.st.waiting{color:var(--warm)}.st.failed{color:var(--bad)}
.board{list-style:none;margin:0;padding:0 24px}
.stage{display:grid;grid-template-columns:190px minmax(0,1fr);gap:6px 24px;padding:14px 0;border-top:1px solid var(--line)}
.stage:first-child{border-top:0}
.stage b{display:block;font-weight:650}.stage .hint{font-size:13px;color:var(--muted)}
.stage.empty{padding:8px 0}.stage.empty b{font-weight:500;color:var(--muted)}
.items{display:flex;flex-wrap:wrap;gap:10px 32px;align-content:start}
.item{max-width:44ch;min-width:0}
.item small{display:block;color:var(--muted);font-size:13px}
.item.focus b{color:var(--accent)}
.checks{list-style:none;margin:6px 0 0;padding:0}
.checks li{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;padding:8px 0;border-top:1px solid var(--line)}
.checks li:first-child{border-top:0}.checks li > span:not(.ring){flex:1;min-width:16ch}
.checks li.ok{color:var(--muted)}.checks .ic{transform:translateY(2px)}
.ring{width:13px;height:13px;border:2px solid var(--warm);border-radius:50%;flex:none;transform:translateY(1px)}
.cols{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:40px}
.rows details{border-top:1px solid var(--line);padding:10px 0}
.rows details:last-child{border-bottom:1px solid var(--line)}
summary{cursor:pointer;overflow-wrap:anywhere}
details p{margin:8px 0 2px 18px;color:var(--muted);font-size:14px;max-width:70ch;overflow-wrap:anywhere}
.tag{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;margin-left:10px;white-space:nowrap}
.tag:before{content:"";width:7px;height:7px;border-radius:50%;background:currentColor}
.tag.blk{color:var(--bad)}.tag.disc{color:var(--warm)}
.fold{margin-top:16px}.fold > summary{font-weight:650}
.topics td:not(:first-child){white-space:nowrap}.topics td:last-child{color:var(--muted)}
.feed{list-style:none;margin:0;padding:0}
.feed li{display:grid;grid-template-columns:84px minmax(0,1fr) auto;gap:16px;padding:8px 0;border-top:1px solid var(--line);align-items:baseline}
.feed li:first-child{border-top:0}.feed .kind{font-size:13px;color:var(--muted)}
.empty{color:var(--muted)}
footer{margin-top:56px;color:var(--muted);font-size:13px}
.flash{animation:flash 1.2s cubic-bezier(.16,1,.3,1)}@keyframes flash{from{background:color-mix(in oklab,var(--accent) 10%,var(--panel))}}
@media (prefers-reduced-motion:reduce){.flash{animation:none}}
@media (max-width:860px){.cols{grid-template-columns:minmax(0,1fr);gap:0}.steps{grid-template-columns:repeat(3,minmax(0,1fr));row-gap:14px}.stage{grid-template-columns:minmax(0,1fr)}}
@media (max-width:560px){main{padding:24px 16px 48px}.copy,.tool{min-height:44px}.panel{padding:16px}.board{padding:0 16px}.cmdrow code{font-size:18px}
.team thead{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}.team,.team tbody{display:block}.team tr{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:2px 12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}
.team tr:last-child{border-bottom:0}.team td{border:0;padding:0;background:none!important}.team td:first-child,.team td.doing{grid-column:1/-1}.team td.doing:empty{display:none}
.feed li{grid-template-columns:minmax(0,1fr) auto}.feed .kind{display:none}}
"""

# a drawn check mark, one stroke weight, coloured by the text colour
CHECK = ('<svg class="ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" '
         'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# Theme: auto follows the system; the button cycles auto -> dark -> light and remembers the choice
# in this browser. Storage can be blocked for file:// pages, so every access is guarded.
THEME_EARLY_JS = ("try{var t=localStorage.getItem('chef-theme');"
                  "if(t==='dark'||t==='light')document.documentElement.dataset.theme=t}catch(e){}")
# Shared behaviour: theme, copy buttons, relative times, and (when served) the live connection.
PAGE_JS = """(function(){var r=document.documentElement,b=document.getElementById('theme'),order=['auto','dark','light'];
function show(t){b.textContent='Theme: '+t}show(r.dataset.theme||'auto');
b.addEventListener('click',function(){var t=order[(order.indexOf(r.dataset.theme||'auto')+1)%3];
if(t==='auto')delete r.dataset.theme;else r.dataset.theme=t;try{localStorage.setItem('chef-theme',t)}catch(e){}show(t);say('Theme: '+t)});
document.addEventListener('click',function(e){var c=e.target.closest('.copy');if(!c)return;var text=c.dataset.copy;
var label=c.getAttribute('aria-label');function done(){c.textContent='Copied';c.setAttribute('aria-label','Copied');say('Copied '+text);
setTimeout(function(){c.textContent='Copy';c.setAttribute('aria-label',label)},1400)}
function old(){var a=document.createElement('textarea');a.value=text;document.body.appendChild(a);a.select();try{document.execCommand('copy');done()}catch(x){}a.remove()}
if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(done,old)}else old()});
function say(m){var s=document.getElementById('say');if(s)s.textContent=m}
function ago(){var now=Date.now();document.querySelectorAll('time[datetime]').forEach(function(t){var s=Math.round((now-Date.parse(t.getAttribute('datetime')))/1000);
if(isNaN(s))return;t.textContent=s<45?'just now':s<3600?Math.round(s/60)+' min ago':s<86400?Math.round(s/3600)+' h ago':Math.round(s/86400)+' d ago'})}
ago();setInterval(ago,30000);
var live=document.getElementById('live');if(!live||!live.dataset.served||!window.EventSource)return;
function state(cls,text){live.className='tool '+cls;live.lastChild.textContent=text}
function refresh(){fetch('fragment',{cache:'no-store'}).then(function(x){if(!x.ok)throw 0;return x.text()}).then(function(h){
var app=document.getElementById('app'),open=[].map.call(app.querySelectorAll('details[open][id]'),function(d){return d.id});
function cmd(){var c=app.querySelector('.next .cmdrow code');return c?c.textContent:''}
var was=cmd(),f=document.activeElement,fd=f&&f.closest&&f.closest('details[id]'),fc=f&&f.dataset&&f.dataset.copy;
app.innerHTML=h;open.forEach(function(i){var d=document.getElementById(i);if(d)d.open=true});ago();
var back=fd?document.querySelector('#'+fd.id+' > summary'):fc?app.querySelector('[data-copy="'+CSS.escape(fc)+'"]'):null;if(back)back.focus();
var n=app.querySelector('.next');if(n&&cmd()!==was){n.classList.remove('flash');void n.offsetWidth;n.classList.add('flash');say('Next move: '+cmd())}
state('live','Live')}).catch(function(){state('down','Reconnecting')})}
var es=new EventSource('events');es.onopen=function(){state('live','Live')};es.onerror=function(){state('down','Reconnecting')};
es.addEventListener('change',refresh);es.addEventListener('ready',refresh)})();"""


def copy_button(command):
    return f'<button class="copy" type="button" data-copy="{esc(command)}" aria-label="Copy {esc(command)}">Copy</button>'


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def render_main(p, served=False):
    """The page content: everything inside #app, swapped in place by the live page."""
    require_valid_stages(p)
    qs, ds, feats, topics = p.items("Q"), p.items("D"), p.items("F"), p.topics()
    open_qs = [q for q in qs if q.get("Status") in ("open", "discussing")]
    blocking = [q for q in open_qs if q.get("Blocking") == "yes"]
    accepted = [d for d in ds if d.get("Status") == "accepted"]
    proposed = [d for d in ds if d.get("Status") == "proposed"]
    command, why = next_move(p)
    waiting = waiting_on_owner(p)
    errs = problems(p, separation=False)
    acts_long = events(p, 400)
    acts = acts_long[:40]
    items = p.open_items()
    shipped = sum(p.stage(i) == "shipped" for i in items)
    item = focus(p) or "mvp"

    def name(i):
        return "MVP" if i == "mvp" else f"{i} {p.feature(i)['title']}"

    # ---- summary line, problems, next move with what waits on the owner and what happens now
    summary = (f'<p class="sum">{shipped} of {len(items)} shipped &middot; {plural(len(open_qs), "open question")}'
               f'{f" ({len(blocking)} blocking)" if blocking else ""} &middot; {len(accepted)} decided</p>')
    more = f" and {plural(len(errs) - 1, 'more problem')}" if len(errs) > 1 else ""
    alert = (f'<div class="alert"><b>The product files need a fix:</b> {esc(errs[0])}{more}. '
             f'<code>chef.py check</code> lists them all.</div>') if errs else ""
    wait_html = (f'<h3>Waiting on you <span class="muted">{len(waiting)}</span></h3><ul class="wait" role="list">'
                 + "".join(f"<li>{esc(w)}</li>" for w in waiting) + "</ul>") if waiting else ""
    if acts:
        last = acts[0]
        cmd = f' <code>{esc(last["command"])}</code>' if last.get("command") else ""
        who = f' <span class="muted">&middot; {esc(last["agent"])}</span>' if last.get("agent") else ""
        now = (f'<p class="rightnow"><span class="dot {"on" if served else "off"}"></span><b>{"Right now" if served else "Last recorded"}</b>'
               f'<span class="what">{esc(last["text"])}{who}{cmd}</span><time datetime="{esc(last["t"])}">{esc(last["t"][:16])}</time></p>')
    else:
        now = ('<p class="rightnow"><span class="dot"></span><b>Right now</b>'
               '<span class="what muted">Nothing recorded yet. What Chef does appears here as it happens.</span></p>')
    hero = (f'<section class="panel next"><h2>Next move</h2><div class="cmdrow"><code>{esc(command)}</code>{copy_button(command)}</div>'
            f'<p class="why">{esc(why)}</p>{wait_html}{now}</section>')

    builds = "".join(render_build(p, i, acts_long) for i in items if p.stage(i) == "building")

    # ---- board: one row per stage, each item with its goal
    mvp_feats = [f for f in feats if f.get("Label") == "MVP"]
    adopted = p.meta.get("adopted")

    def card(i):
        if i == "mvp":
            head = "MVP"
            names = ", ".join(esc(f["title"]) for f in mvp_feats)
            note = f'the base: {plural(len(mvp_feats), "feature")}{", adopted" if adopted else ""}{f": {names}" if names else ""}'
        else:
            f = p.feature(i)
            head = f'<code class="id">{esc(i)}</code> {esc(f["title"])}'
            note = esc(first_para(section(f["text"], "Goal"), 140))
        return f'<div class="item{" focus" if i == item else ""}"><b>{head}</b> <small>{note}</small></div>'

    rows = []
    for s in STAGES:
        here = [i for i in items if p.stage(i) == s]
        label, hint = STAGE_WORDS[s]
        rows.append(f'<li class="stage{"" if here else " empty"}"><div><b>{label}</b><span class="hint">{hint}</span></div>'
                    f'<div class="items">{"".join(card(i) for i in here)}</div></li>')
    dropped = len(p.meta.get("dropped", {}))
    board = (f'<h2>Board <small>every item, by stage{f" &middot; {dropped} dropped idea(s) not shown" if dropped else ""}</small></h2>'
             f'<ol class="board panel" role="list">{"".join(rows)}</ol>')

    # ---- the item in focus: what is left before its next stage
    stage = p.stage(item)
    nxt = next_stage(stage)
    checks = "".join(
        f'<li class="ok">{CHECK}<span>{esc(t)}</span></li>' if ok else
        f'<li class="todo"><span class="ring"></span><span>{esc(t)}</span><code>{esc(closer(item, nxt, t))}</code>'
        f'{copy_button(closer(item, nxt, t))}</li>'
        for ok, t in (move_checks(p, item, nxt) if nxt else []))
    adopted_note = f", adopted {esc(adopted.get('date'))}" if item == "mvp" and isinstance(adopted, dict) else ""
    focus_html = (f'<h2>{esc(name(item))} <small>{STAGE_WORDS[stage][0]}: {STAGE_WORDS[stage][1]}{adopted_note}</small></h2>'
                  + (f'<p class="muted">Left before {STAGE_WORDS[nxt][0].lower()}:</p><ul class="checks" role="list">{checks}</ul>' if checks else ""))

    # ---- decisions, questions, topics
    def q_row(q):
        tags = '<span class="tag blk">blocking</span>' if q.get("Blocking") == "yes" else ""
        if q.get("Status") == "discussing":
            tags += '<span class="tag disc">has a proposal</span>'
        return (f'<details class="q" id="{q["id"]}"><summary><code class="id">{q["id"]}</code> {esc(q["title"])}{tags}</summary>'
                f'<p>{esc(first_para(section(q["text"], "Context")) or "No context written.")}</p></details>')

    def d_row(d):
        ans = ", ".join(ids(d.get("Answers")))
        return (f'<details class="d {esc(d.get("Status"))}" id="{d["id"]}"><summary><code class="id">{d["id"]}</code> {esc(d["title"])}'
                f'{f" <span class=muted>answers {esc(ans)}</span>" if ans else ""}</summary>'
                f'<p>{esc(first_para(section(d["text"], "Decision"), 420))}</p></details>')

    groups = []
    for t in topics:
        mine = sorted((q for q in open_qs if q.get("Topic") == t["id"]), key=lambda q: (q.get("Blocking") != "yes", q["id"]))
        if mine:
            groups.append(f'<h3>{esc(t["name"])} <span class="muted">{len(mine)}</span></h3><div class="rows">'
                          + "".join(q_row(q) for q in mine) + "</div>")
    waiting_ds = f'<div class="rows">{"".join(d_row(d) for d in proposed)}</div>' if proposed else '<p class="empty">Nothing waiting.</p>'
    earlier = f'<p class="empty">and {len(accepted) - 12} earlier.</p>' if len(accepted) > 12 else ""
    decided = (f'<details class="fold" id="decided"><summary>Decided <span class="muted">{len(accepted)}</span></summary>'
               f'<div class="rows">{"".join(d_row(d) for d in reversed(accepted[-12:]))}</div>{earlier}</details>') if accepted else ""

    def topic_row(t):
        mine = [q for q in qs if q.get("Topic") == t["id"]]
        left = sum(q.get("Status") in ("open", "discussing") for q in mine)
        later = ' <span class="muted">later</span>' if t["label"] != "MVP" else ""
        return (f'<tr><td><b>{esc(t["name"])}</b>{later} <small>{esc(t["scope"])}</small></td><td>{esc(t["status"])}</td>'
                f'<td>{f"{len(mine) - left} of {len(mine)} decided" if mine else "no questions yet"}</td></tr>')

    topic_html = ('<div class="tablewrap"><table class="topics"><thead><tr><th>Topic</th><th>Status</th><th>Questions</th></tr></thead>'
                  f'<tbody>{"".join(topic_row(t) for t in topics)}</tbody></table></div>') if topics else '<p class="empty">None yet.</p>'
    talk = (f'<div class="cols"><section><h2>Decisions waiting on you</h2>{waiting_ds}{decided}'
            f'<h2>Open questions</h2>{"".join(groups) or "<p class=empty>None open.</p>"}</section>'
            f'<section><h2>Topics</h2>{topic_html}</section></div>')

    feed = "".join(f'<li><span class="kind">{esc(e.get("kind"))}</span><span>{esc(e["text"])}</span>'
                   f'<time datetime="{esc(e.get("t"))}">{esc(str(e.get("t", ""))[:16])}</time></li>' for e in acts[:12])
    return (f'{summary}{alert}{hero}{builds}{board}{focus_html}{talk}'
            f'<h2>Recent activity</h2>{f"<ol class=feed role=list>{feed}</ol>" if feed else "<p class=empty>Nothing yet.</p>"}')


def render_build(p, item, acts):
    """The build of one item: the steps in plain words, then the team and what each agent is doing."""
    mine = [e for e in acts if e.get("item") == item and e.get("phase") in PHASES]
    title = "MVP" if item == "mvp" else f"{item} {p.feature(item)['title']}"
    head = f'<h2>Building {esc(title)} <small>how it is being made, step by step</small></h2>'
    if not mine:
        return (head + '<section class="panel"><p class="empty">The build has started; its steps appear here as '
                'the agents work.</p></section>')
    cur = mine[0]
    at = PHASES.index(cur["phase"])
    steps = "".join(
        f'<li class="{"done" if i < at else "now" if i == at else ""}"{" aria-current=step" if i == at else ""}>'
        f'{CHECK if i < at else ""}<span>{i + 1}. {PHASE_WORDS[ph]}</span></li>' for i, ph in enumerate(PHASES))
    what, who = PHASE_INFO[cur["phase"]]
    note = f'<p class="stepnote"><b>{PHASE_WORDS[cur["phase"]]}.</b> {what} <span class="muted">Who: {who}.</span></p>'

    progress = []
    m = re.match(r"^(\d+)\s*/\s*(\d+)$", str(cur.get("slice", "")))
    if m and 0 < int(m.group(2)) <= 40:
        done_n, total = int(m.group(1)), int(m.group(2))
        bars = "".join(f'<i class="{"done" if k < done_n - 1 else "now" if k == done_n - 1 else ""}"></i>' for k in range(total))
        progress.append(f'<span>Slice {done_n} of {total}<span class="bars" aria-hidden="true">{bars}</span></span>')
    if cur.get("round"):
        progress.append(f"<span>Review round {esc(cur['round'])} of 3</span>")
    if cur.get("tests"):
        progress.append(f"<span>Tests passing: {esc(cur['tests'])}</span>")

    # every agent's latest event, newest first
    latest = {}
    for e in mine:
        if e.get("agent") and e["agent"] not in latest:
            latest[e["agent"]] = e
    toolset = {}
    try:
        toolset = json.loads(p.read("toolset.json") or "{}")
    except ValueError:
        pass
    reviewer = (toolset.get("ecc") or {}).get("reviewer") if isinstance(toolset.get("ecc"), dict) else None
    by_role = {}
    for e in latest.values():
        by_role.setdefault(role_of(e), []).append(e)

    def row(role, does, agent, e):
        state = e.get("status", "working") if e else "not started"
        if e and state == "working" and e["phase"] != cur["phase"]:
            state = "done"
        cls = esc(state.replace(" ", "-"))
        doing = (f'{esc(e["text"])} <time datetime="{esc(e["t"])}">{esc(e["t"][:16])}</time>'
                 if e and state == "working" else "")
        return (f'<tr class="{cls}"><td><b>{esc(role)}</b> <small>{does}</small></td><td><code>{esc(agent)}</code></td>'
                f'<td>{esc(e.get("model", "")) if e else ""}</td><td><span class="st {cls}">{esc(state)}</span></td>'
                f'<td class="doing">{doing}</td></tr>')

    rows = []
    for role, (default, does) in ROLES.items():
        agents = by_role.get(role)
        if agents:
            rows += [row(role, does, e["agent"], e) for e in agents]
        else:
            rows.append(row(role, does, reviewer if role == "Language reviewer" and reviewer else default, None))
    for role, agents in by_role.items():
        if role not in ROLES and role not in ("Chef", "Reviewer"):
            rows += [row(role, "called in when needed", e["agent"], e) for e in agents]
    team = ('<div class="tablewrap"><table class="team"><thead><tr><th>Role</th><th>Agent</th><th>Model</th><th>Status</th>'
            f'<th>Doing now</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    progress = f'<p class="progress">{"".join(progress)}</p>' if progress else ""
    return f'{head}<section class="panel"><ol class="steps" role="list">{steps}</ol>{note}{progress}{team}</section>'


def safe_main(p, served=False):
    try:
        return render_main(p, served)
    except SystemExit as exc:
        return f'<div class="alert"><b>The product folder needs a fix.</b> {esc(exc.code)}</div>'


def render_dashboard(p, served=False):
    live = ('<span class="tool" id="live" data-served="1" role="status"><span class="dot"></span><span>Connecting</span></span>'
            if served else
            f'<span class="tool" id="live" title="Run chef.py serve for a live page"><span class="dot"></span>'
            f'<span>Snapshot {dt.datetime.now().strftime("%Y-%m-%d %H:%M")}</span></span>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(p.meta['name'])} &middot; Chef</title><style>{CSS}</style>
<script>{THEME_EARLY_JS}</script></head>
<body><main>
<div class="bar"><h1>{esc(p.meta['name'])}</h1>
<div class="tools">{live}<button class="tool" id="theme" type="button" title="Switch between auto, dark and light">Theme: auto</button></div></div>
<p id="say" class="sr" role="status"></p>
<div id="app">{safe_main(p, served)}</div>
<footer>Made by Chef from the product folder. Edit the files, not this page.</footer>
</main><script>{PAGE_JS}</script></body></html>"""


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
            except SystemExit as exc:
                return self.send(f"<p>{esc(exc.code)}</p>", code=500)
            if path == "/":
                return self.send(render_dashboard(p, served=True))
            if path == "/fragment":
                return self.send(safe_main(p, served=True))
            if path == "/state.json":
                try:
                    command, why = next_move(p)
                except SystemExit as exc:
                    command, why = "chef.py check", str(exc.code)
                state = {"name": p.meta["name"], "stages": p.meta["stages"], "next": {"command": command, "why": why},
                         "waiting": waiting_on_owner(p) if command != "chef.py check" else [], "activity": events(p, 20)}
                return self.send(json.dumps(state), "application/json")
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
    s.add_argument("item")
    s.add_argument("--reason", required=True)
    s = sub.add_parser("log")
    s.add_argument("text")
    s.add_argument("--kind", default="note", help="note, build, test, review, design, discovery, ...")
    s.add_argument("--item")
    s.add_argument("--phase", choices=PHASES)
    s.add_argument("--slice", help="e.g. 2/5")
    s.add_argument("--round", type=int, choices=[1, 2, 3])
    s.add_argument("--tests", help="e.g. 12/14")
    s.add_argument("--command", help="the /chef command running")
    s.add_argument("--agent", help="the agent doing this step, e.g. tdd-guide")
    s.add_argument("--role", help="its role, e.g. Tester (guessed from the agent if left out)")
    s.add_argument("--model", help="the model it runs on")
    s.add_argument("--status", choices=AGENT_STATUSES, default="working", help="the agent's state (default: working)")
    s = sub.add_parser("add-topic")
    s.add_argument("--id", required=True)
    s.add_argument("--name", required=True)
    s.add_argument("--label", choices=LABELS, required=True)
    s.add_argument("--scope")
    s = sub.add_parser("add-question")
    s.add_argument("--title", required=True)
    s.add_argument("--topic", required=True)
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
    s = sub.add_parser("topic")
    s.add_argument("id")
    s.add_argument("status", choices=TOPIC_STATUSES)
    s = sub.add_parser("drop")
    s.add_argument("id")
    s.add_argument("--reason", required=True)
    s = sub.add_parser("stage")
    s.add_argument("item")
    s.add_argument("to", nargs="?", choices=STAGES)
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
    {"init": cmd_init, "add-topic": cmd_add_topic, "add-question": cmd_add_question, "add-decision": cmd_add_decision,
     "accept": cmd_accept, "add-feature": cmd_add_feature, "topic": cmd_topic, "drop": cmd_drop, "stage": cmd_stage, "next": cmd_next, "status": cmd_status,
     "check": cmd_check, "dashboard": cmd_dashboard, "deps": cmd_deps, "settings": cmd_settings,
     "detect": cmd_detect, "scan": cmd_scan, "adopt": cmd_adopt, "reopen": cmd_reopen, "log": cmd_log,
     "serve": cmd_serve, "skills": cmd_skills}[args.cmd](args)


if __name__ == "__main__":
    main()
