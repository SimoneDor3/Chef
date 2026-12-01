# Chef

Chef guides one person, working with Claude Code, from a product idea to a shipped and maintained
product. You prepare the base first (the MVP), then add features one at a time, at your own pace.
Chef proposes every next step; only you approve.

Read [`DESIGN.md`](DESIGN.md) first: it is the reference for how Chef works.

## Status

Roadmap steps 1 to 9 are built. Next: install Chef into the first product with `/chef:start adopt`.

| Path | What it is |
|---|---|
| `skills/` | the ten commands (`/chef:start`, `/chef:vision`, `/chef:discover`, `/chef:approve`, `/chef:design`, `/chef:build`, `/chef:idea`, `/chef:bug`, `/chef:status`, `/chef:skills`) and `chef`, the shared rules they load |
| `scripts/chef.py` | the product folder tool: detects new, adopt or continue, records questions, decisions and features, moves items between stages with checks, adopts existing code, logs activity, serves the live dashboard, checks dependencies and skills, writes project settings (Python 3.9+, no dependencies) |
| `templates/` | the product folder skeleton and one template per file type |
| `tests/` | `python -m unittest discover -s tests` |

## Using it

Start every session with `/chef:start`. It looks at the repository and recommends:

- `new`: no code yet; sets up the product folder and writes the vision with you;
- `adopt`: code already exists; Chef reads it, drafts the vision, stack and existing features, and
  records the code as the shipped MVP once you agree;
- `continue`: picks up where the last session stopped.

Watch progress in the live dashboard, on your machine:

```text
python <chef>/scripts/chef.py serve --open
```

## Installing in a product

Chef is a Claude Code plugin. In the product's repository:

```text
/plugin marketplace add <owner>/Chef
/plugin install chef@chef
```

That also installs the plugins that come with Chef: ECC, Ponytail and Matt Pocock's skills
(wayfinder included), each pinned to a reviewed release in `.claude-plugin/marketplace.json`. Needs
Claude Code v2.1.324 or later. Chef also needs the Graphify CLI; `/chef:start` checks everything and
says what Chef does without each piece.

## Rules for working on Chef

- Chef never mentions a specific product. `chef.py check`, run from a product, fails if any file
  here contains that product's name or its listed terms.
- Keep `scripts/chef.py` dependency-free and covered by tests.
- No licence has been chosen yet; decide before publishing.
