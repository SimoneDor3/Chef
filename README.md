# Chef

A small [Claude Code](https://code.claude.com) plugin that takes a product from an idea to shipped features by running
[Matt Pocock's skills](https://github.com/mattpocock/skills) in the right order. His skills know how to build. Chef
helps you decide what to build next, picks the skill that comes now, and never blocks you.

## Use

```text
/plugin marketplace add SimoneDor3/Chef
/plugin install chef@chef
```

This also installs Matt's skills, at a pinned release. Then:

| | |
|---|---|
| `/chef:lets-cook` | says where things stand, proposes the next move and waits for your yes |
| `/chef:lets-cook continue` | picks up where you left off |
| `/chef:lets-cook new <project or feature>` | starts a new product, or a new feature in this one |
| `/chef:lets-cook status` | only says where things stand |

Or talk to it:

- **"Chef, I want to build …"** in an empty repository: an interview, the stack and first standards, how it gets built and released, the MVP and its milestones.
- **"Chef, adopt this project"** in an existing one: it prepares the repository for Matt's skills, then takes one small change through them.
- **"Chef, new feature: …"**: interview, spec, tickets, build, review, ship. A small one skips the spec and the tickets.
  When it is out, Chef proposes the next one and, on your yes, opens a new session for it, or gives you the line to paste in one.
- **"Chef, continue"** or **"what's next?"**

Chef also covers what comes before and after the code: one `check` command for everything a machine can verify, run
before every pull request and again in CI, the environments you need and no more, the deploy, and the way back.

The plan and the current step live in `docs/chef.md`, and how the product is released in `docs/delivery.md`, in your
repository.

## The board

A row above the prompt says the step you are at, whose turn it is, and what comes now, next and after. When a decision
waits for you, its question and buttons show there too. **Details**, or `/chef-board`, opens Matt's flow as a map in the
same place, with the way large and small work take, and under it the tickets to approve and the agents at work, each
with its task, time and tokens. It stays open or closed as you left it.

It follows the skills as they run, reads `docs/chef.md` and asks Claude Code which agents are running, so drawing it uses
no tokens. Answering a question from it does: the answer is sent to Chef as a message. It shows only the agents of the
session it is in.

## What is in here

| | |
|---|---|
| `skills/lets-cook/SKILL.md` | everything Chef does, in one page |
| `skills/lets-cook/delivery.md` | checks, CI, environments and releases; read only when they are set up or changed |
| `hooks/flow.ts` | which skill belongs to which step, and how the page is read |
| `hooks/crew.ts` | the agents at work |
| `hooks/map.ts`, `hooks/register.tsx` | the map, and the board above the prompt |

MIT.
