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

- **"Chef, I want to build …"** in an empty repository: an interview, the first standards, the MVP and its milestones.
- **"Chef, adopt this project"** in an existing one: it prepares the repository for Matt's skills, then takes one small change through them.
- **"Chef, new feature: …"**: interview, spec, tickets, build, review, ship. A small one skips the spec and the tickets.
- **"Chef, continue"** or **"what's next?"**

The plan and the current step live in `docs/chef.md`, in your repository.

## The board

`/chef-board` opens a panel with the step you are at. It opens by itself when Chef starts. It follows the skills as they run
and reads `docs/chef.md`, so drawing it uses no tokens. Its buttons do: each one sends Chef a message.

## What is in here

| | |
|---|---|
| `skills/chef/SKILL.md` | everything Chef does, in one page |
| `hooks/flow.ts` | which skill belongs to which step, and how the page is read |
| `hooks/line.ts`, `hooks/register.tsx` | the board |

MIT.
