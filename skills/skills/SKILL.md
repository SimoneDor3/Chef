---
name: skills
description: Check the skills a Chef product needs - the bundled and optional ones, the stack's skills from toolset.json, and the ECC names it uses - and find missing ones on skills.sh. Proposes, never installs without the owner's yes. Use after the stack decision, when adopting a project, or when the owner asks for a skill for something.
argument-hint: "[what the skill should help with]"
---

# /chef:skills

Load the `chef` skill first. Need: $ARGUMENTS (default: the stack in `toolset.json`).

1. Run `chef.py skills`. It shows the skills that come with Chef (a MISSING one means the bundled
   plugin did not install: update Chef, then `/reload-plugins`), **Chef's catalogue by category**
   (which are installed, which are on trial), the catalogue entries `toolset.json` chose and their
   install commands, the extra skills, and any ECC name in `toolset.json` that does not exist.
   Fix an unknown ECC name by choosing the right one from the installed plugin.
2. **The catalogue first.** If a catalogue entry covers the need, offer it: what it does for this
   product, its licence, whether it is on trial, its install commands. On the owner's yes, give them
   the commands to run (plugins need `/plugin`), then add its name to `toolset.json` under
   `catalogue`. The full ECC is the usual first choice for a stack: it brings the language reviewer,
   pattern and test skills and the build fixer `toolset.json` names under `ecc`.
3. **Then find what is still missing** for the stack or the need, the way the `find-skills` skill does:
   - `npx skills find <keywords>` (the skills.sh registry), a few keyword sets from the stack;
   - keep only well-used skills (prefer 1,000+ installs, be wary under 100) from trusted sources
     (anthropics, vercel-labs, mattpocock, the framework's own organisation);
   - skip anything the bundle or the catalogue already covers.
4. Show at most five, one line each: name, source, installs, what it does for this product, and
   the install command. Recommend one or two.
5. **Install only on the owner's yes**, into this repository, never globally:
   `npx skills add <owner/repo@skill> -y`. Read the installed `SKILL.md` before using it; it is
   outside code. Record it in `toolset.json` under `extra_skills`:
   `{"name": "...", "source": "owner/repo@skill", "why": "..."}`.
6. No network or no `npx`: say so, give the commands for the owner to run, carry on without.
7. `chef.py skills` again to confirm, then commit `toolset.json` and the installed skill files.
