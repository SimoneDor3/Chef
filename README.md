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
- **Discovery finishes before code.** Chef lists every point that needs settling on a checklist, then works
  through them one question at a time, each with options and a recommendation, and records every
  decision. Nothing is built until what it does and how it looks are approved; a point found undecided during the
  build pauses that item until you settle it.
- **An orchestrated build with independent checks.** Chef hands every task to a fresh agent with a
  small handoff packet. A planner puts the items in order and proposes the crew, which you
  approve. A tester writes failing tests from the acceptance criteria without ever seeing the code,
  a builder makes them pass without ever touching a test, QA uses the running product as its user
  would, and independent reviewers check security, the code and the language. You sign off at the end.
- **A live dashboard on your machine.** An Inbox with only what waits on you, each with what you
  need to decide; the build, item by item; the MVP and every feature by stage; and the decisions with their why.
- **Pinned tools and a catalogue.** Chef's own agents, Ponytail, caveman, Matt Pocock's skills,
  ui-ux-pro-max and hallmark come with Chef, each pinned to a reviewed release. A catalogue of
  optional tools by category (the full ECC, gstack QA, a Codex second opinion, and more) is offered
  when it fits, and installed only on your yes.
- **Counts tokens and learns.** Every agent's tokens are logged, by role and item. Each build ends
  with a retro of facts (what each checker caught, the questions that reached build, rounds, tokens) and a few lessons that the
  next plan reads.

## Install

Chef needs Claude Code v2.1.324 or later and Python 3.9 or later. In your product's repository:

```text
/plugin marketplace add SimoneDor3/Chef
/plugin install chef@chef
```

Installing Chef also installs the plugins it bundles:

| Plugin | Release | What Chef uses it for |
|---|---|---|
| [Ponytail](https://github.com/DietrichGebert/ponytail) | v5.3.3 | the simplest solution that works, during the build |
| [mattpocock-skills](https://github.com/mattpocock/skills) | v1.3.2 | wayfinder, grilling, domain modelling, research, diagnosing bugs |
| [caveman](https://github.com/JuliusBrussee/caveman) | v5.1.0 | terse output for the worker agents (off for you), on trial |
| [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | v2.15.0 | styles, palettes, type and UX rules for the design |
| [hallmark](https://github.com/Nutlope/hallmark) | commit `04977e1` | the check that a design does not look generated |

Chef's build agents (planner, reviewers, build fixer) are copied from
[ECC](https://github.com/affaan-m/ECC) v2.2.3 (see [`NOTICE-ECC.md`](NOTICE-ECC.md)); the full ECC is
in the catalogue: `/plugin install ecc@chef`. `/chef:skills` lists the catalogue.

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

Then follow the next move Chef names. The only milestone is the MVP, `mvp`. The main commands:

| Command | Does |
|---|---|
| `/chef:start [new \| adopt \| continue]` | begins every session |
| `/chef:vision <brief>` | writes the product's vision with you |
| `/chef:explore <milestone \| feature>` | finds every problem and edge case, one question at a time |
| `/chef:shape <milestone \| feature>` | cuts it into items, each with its acceptance criteria |
| `/chef:approve <milestone \| feature>` | moves it to settled, designed or shipped, on your yes |
| `/chef:design <system \| milestone \| feature>` | the look first, then the screens, reviewed in the browser |
| `/chef:build <milestone \| feature>` | plan, tests, code, verify, review, sign-off |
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

A `product/` folder of plain markdown: `vision.md`, `mvp.md`, one file per question
(`questions/Q-001-...`), decision (`decisions/D-001-...`) and feature (`features/F-001-...`), the
design, the build plans and reports, and a few lines per session. Chef also merges a few settings
into `.claude/settings.json`, and never overwrites yours.

## How it works

Every build step goes to a fresh agent that sees only its handoff packet. The checkers never see
the builder's work, and the builder never edits a test.

```mermaid
flowchart LR
  P["Planner<br/>items in order, risks, crew"] --> A{{"You approve"}}
  A --> T["Tester<br/>failing tests from the criteria"]
  T --> B["Builder<br/>makes them pass"]
  B --> V["Tester and QA<br/>blind to the code"]
  V --> R["Reviewers, in parallel<br/>security, code, language, UI"]
  V -. problems .-> B
  R -. problems, up to 3 rounds .-> B
  R --> D["Summary and retro"]
  D --> S{{"You sign off"}}
```


[`DESIGN.md`](DESIGN.md) is the reference: the stages the MVP and every feature move through, the checks between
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
| `skills/` | the commands, `chef` (the shared rules they load), and two skills copied from ECC |
| `agents/` | the build agents: Chef's builder, tester and QA, and the ones copied from ECC |
| `catalogue.json` | the optional tools Chef offers, by category |
| `scripts/chef.py` | the product folder tool and the dashboard data |
| `scripts/dashboard/` | the dashboard page, with Preact and htm vendored (MIT, no build step) |
| `templates/` | the product folder skeleton and one template per file type |
| `tests/` | the test suite |
| `.claude-plugin/` | the plugin and the marketplace, with the bundled plugins' pins |

## Licence

[MIT](LICENSE). The bundled plugins are installed from their own repositories, under their own
licences (MIT, and Apache-2.0 for caveman, at the pinned releases). The parts copied from ECC keep
its MIT notice in [`NOTICE-ECC.md`](NOTICE-ECC.md).
