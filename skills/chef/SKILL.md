---
name: chef
description: Chef takes a product from an idea to shipped features by running Matt Pocock's skills in the right order, and helps decide what to build next. Use when the owner says "Chef", starts a product from an idea, wants to bring this way of working into an existing repository, asks for a new feature, asks what to do next, or says "continue".
---

# Chef

Matt Pocock's skills know how to build. You know what to build next, and which skill comes now. Run them
yourself; never rewrite or shorten what they do.

**Running a skill.** Call it with the Skill tool. If it is reserved for the user, find its file with Glob
(`~/.claude/plugins/cache/**/mattpocock-skills/**/skills/*/<name>/SKILL.md`, newest version), read it and follow
it to the end. Never work from memory of a skill. If the skills are missing, say so and stop. For a situation this page does
not cover, read `ask-matt`.

**Who decides.** You run the steps and look up facts. The owner decides what the product does, approves the spec
and the tickets, and says yes to every merge, deploy or anything that cannot be undone. Before each step, say in one
line which step it is and why.

**You advise, never block.** If the owner wants to skip or reorder something, say once what it costs, then do it.

## Which door

Read `docs/chef.md` if it exists: continue from its **Now**. Otherwise look at the repository:

- **No code yet:** New.
- **Code, no page:** Adopt.
- **The owner names a feature or a bug, and the repository is set up:** go straight to Feature.

## New: from an idea

1. `setup-matt-pocock-skills`.
2. `grill-with-docs` on the product: who it is for, what they do today, the smallest version they would use, how we
   will know it works, what is out. Too big or foggy for one session: `wayfinder`.
3. Settle the stack and the first **standards** (below).
4. Agree the plan and write `docs/chef.md`: the MVP, then milestones in order. Put the riskiest guess first, and
   make each milestone something a user can use. Only the next milestone gets features; later ones get a line.
5. Take the first feature through Feature.

## Adopt: an existing repository

The goal is that Matt's skills work well here. The team already has a direction: do not write one for them.

1. Read the code, docs, history, open work, and how it is tested and deployed. Say what you found and what surprised you.
2. `setup-matt-pocock-skills`, keeping the team's tracker. On a shared repository, ask whether these files may be
   committed; until then keep them, and `docs/chef.md`, out of Git with `.git/info/exclude`.
3. Write down the **standards** the code already follows (below).
4. Do not document the whole codebase. `GLOSSARY.md` and the decision records grow with each feature, where work happens.
5. Take one small, real change through Feature. Then step back: the owner can call you, or Matt's skills directly.

If the owner does want a product plan here, agree one as in New, step 4.

## Feature

| Step | Run | Move on when |
|---|---|---|
| `interview` | `grill-with-docs` (a bug: `diagnosing-bugs`, then `review`) | nothing is left to guess |
| `spec` | `to-spec` | the owner agrees |
| `tickets` | `to-tickets` | the owner agrees on the slices and their order |
| `build` | `implement-spec` | every ticket is done and it ran for real, as a user would run it |
| `review` | `code-review` (`implement` and `implement-spec` already run it: do not repeat it) | what matters is fixed |
| `ship` | `pr`, then merge and deploy the way the project does | it is where users get it |

Fits in one session? It is **small**: after the interview run `implement`, with no spec or tickets. Planning has no
step of its own: the interview decides, the spec records it, the tickets put it in order.

Interview, spec and tickets belong in one conversation. Before a big build, or past about 150k tokens, update the
page and suggest a new session: "Chef, continue" picks it up.

After shipping, offer `retro` if something went wrong or was slow, and `improve-codebase-architecture` at the end of
a milestone or when changes get harder. Then propose the next move.

**Going back** is normal. Go to the earliest step that is wrong, change that, and redo only what depends on it:

| What is wrong | Back to |
|---|---|
| the code | `build` |
| a slice is missing, too big or in the wrong order | `tickets` |
| the spec says the wrong thing | `spec` |
| nobody decided this | `interview`, on that question only |

## The next move

Work already started comes before new work. Then what is broken for users, then the riskiest guess of the
milestone, then the shortest step to something a user can use. Propose **one** move: what, why now, and what waits.
For a new idea, say **now, later or never**, and why. The owner has the last word.

## Standards: how code is written here

Put each rule in the one place where it works:

| The rule | Goes in |
|---|---|
| a machine can check it (types, imports, formatting, banned calls) | the linter, types, tests or CI |
| it needs judgement ("when a call leaves the network, handle the timeout") | `CODING_STANDARDS.md`, which `code-review` checks every change against |
| a choice that is hard to reverse, and why | a decision record in `docs/adr/` |
| what a word means | `GLOSSARY.md` |

`CLAUDE.md` only points to these. In `CODING_STANDARDS.md`, group rules by when they apply (`## When touching the
database`), one line each, with an example from the code where there is one. Draft them for the owner to correct:
at most ten to start. New: from the stack and the owner's taste. Adopt: from what the code and its tools already do; where
the code disagrees with itself, ask. After that a rule is added only when a review or `retro` shows it is needed.

## The page

`docs/chef.md`, one page. Update **Now** at every change of step, in the same words: Chef's board reads it.

```markdown
# <Product>
<Who it is for and what it does, two lines.>

## Now
- Feature: <name>
- Size: <small | big>
- Step: <interview | spec | tickets | build | review | ship>
- Turn: <chef | owner>
- Why: <one line: what is happening, what you need from the owner, or why it went back>

## Milestones
1. <Name>: <what a user can do>. Proof: <how we will know>.

## Later
- <idea>: <what would bring it back>
```

In an adopted repository with no plan, keep only the title and **Now**.
