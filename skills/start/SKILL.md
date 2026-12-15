---
name: start
description: Start every Chef session - detect whether this is a new product, a project already under way, or a product to continue, recommend an option and run it. Use at the start of a session, or when the owner says "start", "continue", "resume", or wants to bring Chef into an existing project.
argument-hint: "[new | adopt | continue]"
---

# /chef:start

Load the `chef` skill first. Option: $ARGUMENTS (default: ask, with `chef.py detect`'s answer recommended).

1. Run `chef.py detect`. If no option was given, say what it found in one line and offer the three
   options, recommending its answer. If the owner's option contradicts it (`new` where a product
   exists), say so and stop: never overwrite a product folder.
   If it found a product, run `chef.py move-over` before any other command. When it lists changes,
   the folder was written by an earlier Chef: show the owner the whole list and ask one plain yes or
   no. Only on yes: `chef.py move-over --yes` (one commit; it refuses while the git tree has
   uncommitted changes), then `chef.py check`. On no, stop: no other command runs until it is moved.
2. Run the option below. Start the live dashboard early (`chef.py serve --open`, in the background).
   On a machine without a browser (a cloud session), say that it runs on the owner's machine and give
   the command.

## `new`

1. `chef.py deps`: show what is missing, how to install it, and the fallback. A warning, not a stop.
2. `chef.py settings`: say in one line what changed.
3. `chef.py skills`: the bundled skills should all be OK; offer the optional ones (`/chef:skills`).
4. Once per product, ask the owner to run `/mattpocock-skills:setup-matt-pocock-skills` (where issues
   live, used by wayfinder): recommend GitHub if the repository has a GitHub remote, else local markdown.
5. Agree the product name, `chef.py init --name "..."`, then run `/chef:vision`.

## `adopt` (a project already under way)

The existing code is the MVP, already shipped. Read first, draft, and let the owner correct.
`chef.py log "..." --kind adopt` at each step, so the dashboard shows progress.

1. `deps`, `settings`, `skills` and the one-time `setup-matt-pocock-skills`, as in `new`; then
   `chef.py init --name "..."` (add `--keep` if `product/` already holds older notes: Chef adds only
   what is missing).
2. **Map the code.** Chef's `codebase-onboarding` skill (or codegraph, if the owner installed it from the catalogue). `chef.py scan`
   lists the stack from the manifest files. Read the README and docs.
3. **Vision.** Draft each section of `vision.md` from what the code and docs show; the owner corrects
   each one. Anything you cannot tell from the code becomes a question, not a guess.
4. **Stack.** Write `toolset.json` from `scan` and the code, as `/chef:discover` describes, record the
   stack as an accepted decision on the owner's yes, and run `/chef:skills` for what is missing.
5. **What exists.** List what already works, grouped into features. On the owner's yes, record each
   with `add-feature --label MVP` and acceptance criteria that describe today's behaviour.
6. **Existing notes.** TODOs, issues, docs, older Chef notes: open points become questions, choices
   already made become proposed decisions, wishes become later ideas (`add-feature --label later`).
7. Show the recap, then on the owner's yes: `chef.py adopt --reason "existing code, adopted YYYY-MM-DD"`.
8. `check`, `dashboard`, session note, commit. Next move: `/chef:design system` (written from the
   look the product already has), then the first later idea.

## `continue`

1. `chef.py check`; fix what you can, show the rest.
2. Read the latest note in `sessions/` and `chef.py status`.
3. A recap in at most five lines: where the MVP and each feature stand, what changed last time,
   what waits on the owner, the next move.
4. Start the next move unless the owner picks something else.
