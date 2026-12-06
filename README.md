# Chef

Chef is a [Claude Code](https://code.claude.com) plugin that guides one person from a product idea
to a shipped and maintained product, without having to learn how a software factory works.

You build the base first (the MVP), then add features one at a time, at your own pace. Chef does the
work, shows you the result and proposes the next move. **Only you approve.** Everything is written to
small markdown files in your repository, so any session can pick up where the last one stopped, and
a live dashboard shows where things stand and which agent is working on what.

![The Chef dashboard during a build](docs/dashboard.png)

## What it does

- **Starts new products or adopts ones already under way.** On an existing codebase, Chef reads
  the code, drafts the vision, the stack and the features that already work, and records the code
  as the shipped MVP once you agree.
- **Discovery before code.** Chef works through one question at a time, each with options and a
  recommendation, and records every decision. Nothing is built until scope and design are approved.
- **A build loop with separate roles.** A planner splits the work into slices and proposes the crew
  (agent and model per role, a UI reviewer when there are screens), which you approve. A tester writes
  failing tests first, a builder makes them pass, and independent reviewers check security, the code
  and the language. You sign off at the end.
- **A live dashboard on your machine.** An Inbox with only what waits on you, each with what you
  need to decide; the build, slice by slice; every item by stage; and the decisions with their why.
- **Pinned tools.** ECC, Ponytail and Matt Pocock's skills (wayfinder included) come with Chef, each
  pinned to a reviewed release.

## Install

Chef needs Claude Code v2.1.324 or later and Python 3.9 or later. In your product's repository:

```text
/plugin marketplace add SimoneDor3/Chef
/plugin install chef@chef
```

Installing Chef also installs the plugins it bundles:

| Plugin | Release | What Chef uses it for |
|---|---|---|
| [ECC](https://github.com/affaan-m/ECC) | v2.2.3 | the agents and skills for planning, tests, reviews and build fixes |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | v5.3.3 | the simplest solution that works, during the build |
| [mattpocock-skills](https://github.com/mattpocock/skills) | v1.3.2 | wayfinder, grilling, domain modelling, research, diagnosing bugs |

Optional: the Graphify CLI for mapping code (Python 3.11+, `uv`).
Chef works without it.

## Use

Start every session with:

```text
/chef:start
```

Chef looks at the repository and recommends one of three options:

| Option | When | What happens |
|---|---|---|
| `new` | no code yet | sets up the product folder, then writes the vision with you |
| `adopt` | code already exists | reads the code and drafts what it finds; you correct it |
| `continue` | Chef is already set up | a short recap, then the next move |

Then follow the next move Chef names. The main commands:

| Command | Does |
|---|---|
| `/chef:start [new \| adopt \| continue]` | begins every session |
| `/chef:vision <brief>` | writes the product's vision with you |
| `/chef:discover <mvp \| feature \| topic>` | settles what to build, one question at a time |
| `/chef:approve <mvp \| feature>` | locks scope, design or a finished build, on your yes |
| `/chef:design <system \| mvp \| feature>` | the look first, then the screens, reviewed in the browser |
| `/chef:build <mvp \| feature>` | plan, tests, code, verify, review, sign-off |
| `/chef:idea <text>` | captures a new idea and helps decide if it is worth doing |
| `/chef:bug <text>` | from a bug report to a tested fix |
| `/chef:status` | where things stand, and the dashboard |
| `/chef:skills` | checks the skills the product needs and finds missing ones |

### The dashboard

```text
python <path-to-chef>/scripts/chef.py serve --open
```

Four screens: **Inbox**, **Build**, **Product** and **Decisions**; all activity is linked from the footer.
`/chef:status` opens it for you. It runs on `127.0.0.1` only, updates as soon as anything changes,
and is never published. `chef.py dashboard` writes the same page as a static file.

### What Chef writes in your repository

A `product/` folder of plain markdown: `vision.md`, `mvp.md`, `topics.md`, one file per question
(`questions/Q-001-...`), decision (`decisions/D-001-...`) and feature (`features/F-001-...`), the
design, the build plans and reports, and a few lines per session. Chef also merges a few settings
into `.claude/settings.json`, and never overwrites yours.

## How it works

[`DESIGN.md`](DESIGN.md) is the reference: the stages every item moves through, the checks between
them, the build roles and the dashboard.

## Contributing

Issues and pull requests are welcome.

- Read [`DESIGN.md`](DESIGN.md) first, and change it before changing behaviour.
- `scripts/chef.py` uses only the Python standard library.
- Run the tests before every commit: `python -m unittest discover -s tests`.
- Chef never mentions a specific product. Run from a product, `chef.py check` fails if any Chef
  file contains that product's name.
- Keep docs plain and short.

| Path | What it is |
|---|---|
| `skills/` | the commands, and `chef`, the shared rules they load |
| `scripts/chef.py` | the product folder tool and the dashboard data |
| `scripts/dashboard/` | the dashboard page, with Preact and htm vendored (MIT, no build step) |
| `templates/` | the product folder skeleton and one template per file type |
| `tests/` | the test suite |
| `.claude-plugin/` | the plugin and the marketplace, with the bundled plugins' pins |

## Licence

[MIT](LICENSE). The bundled plugins are installed from their own repositories, under their own
licences (all MIT at the pinned releases).
