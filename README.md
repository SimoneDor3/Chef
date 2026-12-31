<p align="center">
  <img src="assets/hero.gif" width="880" alt="Chef. Your agent can cook. Now give it a chef. Six order tickets on a kitchen rail are ticked off one by one, from interview to ship.">
</p>

<p align="center">
  <a href="https://code.claude.com"><img src="https://img.shields.io/badge/Claude_Code-plugin-1b4a3e?style=flat-square" alt="Claude Code plugin"></a>
  <a href="https://github.com/mattpocock/skills"><img src="https://img.shields.io/badge/runs-Matt_Pocock's_skills-1b4a3e?style=flat-square" alt="Runs Matt Pocock's skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1b4a3e?style=flat-square" alt="MIT license"></a>
</p>

[Matt Pocock's skills](https://github.com/mattpocock/skills) know how to build software with an agent. Chef knows which
one comes now, and helps you decide what to build next. It runs the steps; you make the decisions.

```text
/plugin marketplace add SimoneDor3/Chef
/plugin install chef@chef
/chef:lets-cook
```

Matt's skills are installed with it, at a pinned release.

## See it work

One feature, from the first question to users. The board sits above the prompt and follows along.

<p align="center">
  <img src="assets/board.gif" width="880" alt="Chef's board following a feature: the interview, a spec and four tickets that wait for approval, three agents building, two reviewing, a second round of fixes, and the question before the deploy.">
</p>

<p align="center"><sub>An example, not a recording. The map is drawn by the board's own code.</sub></p>

## Three ways in

```mermaid
flowchart LR
    idea["An idea,<br>no code yet"] --> new["<b>New</b><br>interview, stack,<br>MVP and milestones"]
    repo["A repository<br>that exists"] --> adopt["<b>Adopt</b><br>read the code, write down<br>how it already works"]
    want["A feature<br>or a bug"] --> feature
    new --> feature["<b>Feature</b><br>interview to ship"]
    adopt --> feature
    feature --> next{"What next?"}
    next -- "one proposal,<br>you decide" --> feature
```

Say it in your own words, or use the command:

| Say | Or type | What happens |
|---|---|---|
| "Chef, I want to build …" | `/chef:lets-cook new <project>` | from an idea to a plan, then the first feature |
| "Chef, adopt this project" | `/chef:lets-cook` | prepares the repository, then takes one small change all the way |
| "Chef, new feature: …" | `/chef:lets-cook new <feature>` | one feature, from interview to ship |
| "Chef, continue" | `/chef:lets-cook continue` | picks up where you left off |
| "Chef, what's next?" | `/chef:lets-cook` | says where things stand, proposes one move, waits for your yes |
| "Chef, where are we?" | `/chef:lets-cook status` | only says where things stand |

## How a feature gets out

```mermaid
%%{init: {"flowchart": {"rankSpacing": 28, "nodeSpacing": 24, "padding": 8}, "themeVariables": {"fontSize": "28px"}}}%%
flowchart LR
    interview["Interview"] -- large --> spec["Spec"]
    spec -- "your yes" --> tickets["Tickets"]
    tickets -- "your yes" --> build["Build"]
    interview -- small --> build
    build --> review["Review"]
    review -- "your yes" --> ship["Ship"]
    review -. fix .-> build
```

- **Small work stays small.** If it fits in one session, it skips the spec and the tickets.
- **Going back is normal.** Chef returns to the earliest step that is wrong and redoes only what depends on it.
- **You are asked when it matters.** The spec, the tickets, and every merge, deploy or thing that cannot be undone.
- **Chef advises, never blocks.** Want to skip a step? It says once what that costs, then does it.
- **Shipped means users have it.** One `check` command runs before every pull request and again in CI. Chef also helps
  set up the environments you need and no more, the deploy, and the way back.

Then it proposes the next move and, on your yes, opens a new session for it.

## The board

One row above the prompt: the step, whose turn it is, what runs now, what comes next. When a decision waits for you, its
question and buttons are there too. **Details**, or `/chef-board`, opens the map, the tickets to approve and the agents
at work, each with its task, time and tokens. A terminal shows the steps as text in place of the map.

Drawing it uses no tokens. Pressing an answer does: it is sent to Chef as a message.

## Standing on

Chef is thin on purpose. The hard part was done by others.

### [Matt Pocock's skills](https://github.com/mattpocock/skills)

This is the engine: every step below is Matt's work, run as written. Chef never copies or rewrites a skill. If Chef
is useful to you, [star the repository](https://github.com/mattpocock/skills) first, and read
[AI Hero](https://aihero.dev/skills).

| When | Matt's skill | What it does |
|---|---|---|
| Set up | [`setup-matt-pocock-skills`][setup] | prepares the repository: tracker, labels, docs |
| Interview | [`grill-with-docs`][grill] | asks until the plan is sharp, and writes down words and decisions |
| | [`wayfinder`][wayfinder] | maps an idea too big for one session |
| | [`diagnosing-bugs`][bugs] | finds the cause of a hard bug |
| Spec | [`to-spec`][spec] | turns the conversation into a spec |
| Tickets | [`to-tickets`][tickets] | cuts it into thin slices that know what they wait for |
| Build | [`implement-spec`][implement-spec], [`implement`][implement] | builds the tickets, or one small change |
| Review | [`code-review`][review] | checks the standards and the spec, side by side |
| Ship | [`pr`][pr] | writes the pull request |
| After | [`retro`][retro], [`improve-codebase-architecture`][architecture] | learns from the session, keeps the code easy to change |

### [Ponytail](https://github.com/DietrichGebert/ponytail), optional

By Dietrich Gebert: the laziest senior developer in the room, who writes the least code that fully solves the task. If it
is installed, Chef switches it on for the build, and tells every agent that builds to use it too.

```text
/plugin install ponytail@chef
```

### [Claude Code](https://code.claude.com)

The skills, the agents and the space above the prompt where the board lives.

## What it leaves in your repository

| | |
|---|---|
| `docs/chef.md` | the plan, the current step and the mistakes to learn from, on one page. Any session can pick it up |
| `docs/delivery.md` | how the product is checked, released and rolled back |
| `CODING_STANDARDS.md` | the rules that need judgement; machines check the rest |

Plain Markdown. Stop using Chef and it all still reads well.

## Inside

Chef is one skill and a small board.

| | |
|---|---|
| [`skills/lets-cook/SKILL.md`](skills/lets-cook/SKILL.md) | everything Chef does |
| [`skills/lets-cook/delivery.md`](skills/lets-cook/delivery.md) | checks, CI, environments and releases; read only when needed |
| [`hooks/flow.ts`](hooks/flow.ts) | which skill belongs to which step, and how the page is read |
| [`hooks/crew.ts`](hooks/crew.ts) | the agents at work |
| [`hooks/map.ts`](hooks/map.ts), [`hooks/register.tsx`](hooks/register.tsx) | the map, and the board above the prompt |

[MIT](LICENSE).

[setup]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/setup-matt-pocock-skills/SKILL.md
[grill]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/grill-with-docs/SKILL.md
[wayfinder]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/wayfinder/SKILL.md
[bugs]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/diagnosing-bugs/SKILL.md
[spec]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/to-spec/SKILL.md
[tickets]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/to-tickets/SKILL.md
[implement-spec]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/implement-spec/SKILL.md
[implement]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/implement/SKILL.md
[review]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/code-review/SKILL.md
[pr]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/pr/SKILL.md
[retro]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/retro/SKILL.md
[architecture]: https://github.com/mattpocock/skills/blob/v1.3.2/skills/engineering/improve-codebase-architecture/SKILL.md
