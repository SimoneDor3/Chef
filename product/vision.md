# Chef: vision

Draft from `DESIGN.md`, the README and the code, adopted 2026-12-09. `DESIGN.md` stays the approved
design; this file says why Chef exists and how we know it works.

## Problem

One person with an idea and Claude Code can build a lot, but without a method the work drifts:
scope is decided while coding, the same agent writes and checks its own work, nothing survives the
conversation, and nobody can see where things stand or what comes next.

## People

First: one owner, alone or nearly, building and maintaining a product with Claude Code, who wants
to decide the what and the why but not run a software factory by hand. Second: Chef itself, built
with Chef. Not for: teams that already run their own backlog and CI process and want only a coding
agent.

## Promise

Chef takes one person from an idea to a shipped and maintained product: the MVP first, then feature
by feature. Chef does the work, shows the result and proposes the next move; only the owner approves.

## Experience

A recipe book and a head cook: calm, guided, one question at a time with a recommendation. Plain
words, never jargon. Everything is visible on a live local dashboard and resumes from small files
with "continue".

## Non-goals

No autopilot: Chef never approves for the owner. Not a hosted service: nothing leaves the owner's
machine and repository. Not a team project-management tool. No product code before scope and
design are approved.

## Constraints

A Claude Code plugin. `scripts/chef.py` uses the Python 3.9+ standard library only. The dashboard
loads nothing from the network. Bundled tools are pinned by commit and come from MIT or Apache
sources. Chef never mentions a specific product.

## Success

For the owner: they always know what waits on them, what comes next and when. For the product:
each new feature costs fewer tokens and less time than the one before, as the retros and lessons
show. For Chef: Chef's own changes go through Chef, and its lessons come from real builds.
