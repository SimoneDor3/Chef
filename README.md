# Chef

A small [Claude Code](https://code.claude.com) plugin that takes a product from an idea to shipped features by running
[Matt Pocock's skills](https://github.com/mattpocock/skills) in the right order. His skills know how to build. Chef
helps you decide what to build next, picks the skill that comes now, and never blocks you.

## Use

```text
/plugin marketplace add SimoneDor3/Chef
/plugin install chef@chef
```

This also installs Matt's skills, at a pinned release. Then talk to it:

- **"Chef, I want to build …"** in an empty repository: an interview, the stack and first standards, how it gets built and released, the MVP and its milestones.
- **"Chef, adopt this project"** in an existing one: it prepares the repository for Matt's skills, then takes one small change through them.
- **"Chef, new feature: …"**: interview, spec, tickets, build, review, ship. A small one skips the spec and the tickets.
- **"Chef, continue"** or **"what's next?"**

Chef also covers what comes before and after the code: one `check` command for everything a machine can verify, run
before every pull request and again in CI, the environments you need and no more, the deploy, and the way back.

The plan and the current step live in `docs/chef.md`, and how the product is released in `docs/delivery.md`, in your
repository.

## The board

`/chef-board` opens a panel with the step you are at, the decision that waits for you, and the tickets in the order they
can be built. It opens by itself when Chef starts. It follows the skills as they run and reads `docs/chef.md`, so drawing it
uses no tokens. Answering a question from it does: the answer is sent to Chef as a message.

## What is in here

| | |
|---|---|
| `skills/chef/SKILL.md` | everything Chef does, in one page |
| `skills/chef/delivery.md` | checks, CI, environments and releases; read only when they are set up or changed |
| `hooks/flow.ts` | which skill belongs to which step, and how the page is read |
| `hooks/line.ts`, `hooks/register.tsx` | the board |

MIT.
