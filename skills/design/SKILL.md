---
name: design
description: Chef's design step - the shared design system first, then screens per journey for the MVP or a feature, reviewed and approved by the owner in the browser. Use when the owner wants to set the look of the product or design the screens of the MVP or a feature.
argument-hint: "<system | milestone | feature>"
---

# /chef:design

Load the `chef` skill first. Target: $ARGUMENTS. `<id>` below is `mvp` or the feature's id.

## `system`

Before any screen. Write `design/system.md` from Chef's `templates/design-system.md`: colours,
type, components, motion, from the vision's Experience section, the decisions and the stack. If the catalogue's
`frontend-design` is not installed, propose it once; hallmark too when the product is a website. Then propose a
style, a palette and a font pairing that fit the product; offer the owner two or three, with your
recommendation. Build a small mockup page (plain HTML in `design/`) showing it, run `/hallmark audit <page>`
on it if hallmark is installed, then review it with the owner in the browser. Set `Status` to `approved` only on their yes.

## A milestone (`mvp`) or a feature

A feature with `Screens: no` is not designed: `/chef:approve <feature>` moves it from settled to building. Stop here.

1. If `design/system.md` is not approved, do `system` first. If the MVP or the feature is `settled`, run
   `chef.py stage <id> designing` (if refused, say what is missing and stop). If it is already
   `designing`, resume: read its screens and their review notes.
2. List the journeys it needs (write any missing ones in `journeys/`), then the screens.
3. For each screen: a file from `templates/screen.md` with `Milestone: mvp` or `Feature: F-NNN` as its row, and a mockup
   next to it (plain HTML, from the design system). States: default, empty, loading, error. Plain
   words on every label and message; check contrast, focus order and labels for accessibility; then,
   if hallmark is installed, `/hallmark audit <mockup>` and fix what it flags before showing.
4. Review in the browser, one journey at a time (with ECC installed, `plan-canvas` lets the owner
   annotate the mockup). No browser (a cloud session):
   show screenshots of the mockups in the conversation and give their paths. Record feedback under Review
   notes; set `Status` to `approved` only on the owner's yes.
5. `check`, `dashboard`, session note, commit. When every screen is approved, next move:
   `/chef:approve <id>`.

No product code here. Mockups are throwaway files in `design/`.
