# Delivery: from code to users

Read this when a product starts, when you adopt one, or when the way it is checked, hosted or released changes.

The owner may never have set up a pipeline, however well they program. Explain each choice in a line, recommend one, and
propose the least that is safe for this product. The owner decides, above all what costs money. Tools, prices and plan
limits change: check the current documentation before you recommend one.

## 1. One command: `check`

One command that runs everything a machine can verify: formatting, linter, types, tests, build. The owner, you and CI
all run the same one. Name it as the project's tools expect (`npm run check`, `make check`).

- Start from the linter's recommended rules. Add only the two or three limits that hold the architecture together, such as
  "the UI never imports the database".
- A rule is an error or it is off: nobody reads warnings. An exception covers one line and says why.
- Prove each rule you add: break it on purpose, see `check` fail, undo.
- Never weaken a rule or a test to make `check` pass. If a rule is wrong, say so and let the owner decide.
- It must stay fast enough to run often. Move what is slow to its own command, and say when that one runs.

**Old code with many errors: freeze them.** Record today's errors in a file in the repository, so that `check` passes on
those and fails on any new one. Use what the tool offers (ESLint: `--suppress-all`). The list may only get shorter: clean
up the files a feature touches anyway. Never reformat or fix the whole repository without the team's yes.

## 2. Where `check` runs

| When | Why |
|---|---|
| at the end of the build, and after the review's fixes | a fix can break something |
| before the pull request, on top of the latest main branch | people review only what a machine cannot |
| in CI, on every pull request and on main | a clean machine, and it holds for people who do not use Chef |

CI is what stops a bad merge: make it a required check where the hosting plan allows it. Set up CI from the first day.

Do not run `check` on a timer: the same code gives the same answer. A timer is for what changes by itself: known
vulnerabilities in dependencies, slow tests, a trial restore of the backup.

## 3. What this product needs

Look up what the repository already answers. Ask the rest, one question at a time:

1. Who uses it, and what happens if it is down for an hour?
2. Where does it run, and what may it cost a month?
3. Does it hold real or personal data?
4. Must somebody approve a version before users get it?
5. Who may release, and does every merge go out by itself?

| Environment | Have it when |
|---|---|
| local | always |
| test | always; usually it lives only as long as the CI run |
| production | the product runs online. A library or an app has a published release instead |
| a preview for each pull request | there is something to look at and the host offers it |
| staging | an integration or a migration cannot be tried anywhere else |
| UAT | a customer or a department must sign off |

Each extra environment is one more thing to pay for and keep alike: say so when you propose it. Never copy real personal
data into the others.

## 4. The way out, and the way back

Agree these before the first real user:

- **Deploy:** one automatic path, the same every time. What was tested is what goes out.
- **Secrets:** never in the repository, different in each environment. For what only the owner can do (accounts, keys,
  billing, DNS), run `wizard`. Never ask for a secret in the chat.
- **Way back:** how to return to the last version, tried once. A database change must work with the old code too: add
  first, remove in a later release.
- **Backups:** if there is data, a backup, and a restore that was tried.
- **Knowing it broke:** errors reach the owner before a user reports them.
- **After each deploy:** check that the product answers and the changed part works.

**New:** the first piece of work is an almost empty product that goes through all of it, up to where users will get it.
**Adopt:** describe what is there. Propose what is missing, the riskiest gap first, and never replace a pipeline that works.

## 5. Write it down

`docs/delivery.md`, one page: the `check` command, the environments and their addresses, how to release, how to go back,
who to ask. No secrets. A choice that is hard to reverse, such as the host or the database, also gets a decision record in
`docs/adr/`.
