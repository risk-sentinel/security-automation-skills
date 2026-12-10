---
name: work-card
description: >-
  Write a beads work card that an independent reviewer can check: one template
  for every card (Files, Plan, First failing test, acceptance criteria that can
  fail, Test Plan, Decision points, Anti-patterns, NOT in scope, Before
  closing), a gate at claim, and a definition of done taken from the kind of
  repository the card belongs to. Use when creating a card with bd create,
  turning an issue into a card, fixing a card that does not follow the
  template, or claiming a card. Also triggers on "create a card", "write the
  acceptance criteria", "card this up", "fix this card". Whether a card is done
  or ready to close is the acceptance-gate skill.
compatibility: >-
  The beads CLI (bd) with a board in the repository. bd create --validate and
  bd gate exist in bd 1.3; tested with bd 1.3.2.
license: Apache-2.0
metadata:
  type: workflow
---

# Work Card

A card is the contract a reviewer holds the work to. If its acceptance criteria
cannot fail, the review that closes it cannot fail either, and the card closes
on the author's word. Everything in this template exists to stop that.

It makes two points that informal cards leave implicit. **Each criterion names
evidence**, not an intention. **The card says what the work is not**, so scope
added halfway through is visible instead of quietly absorbed.

## When to use it

Before every `bd create` of any card except a chore, and when a card that
predates the template is picked up. A chore (a dependency bump, a rename, a
retired rule) needs only a description and a check, and gets no gate.

## The template

The full template, with epic and chore variants, is in
[references/card-template.md](references/card-template.md). Its sections, in
order:

| Section | What it holds |
|---|---|
| Phase 0 | The same short reminder on every card: correctness over speed, evidence for every criterion, a gate that blocks close |
| Title | `<Verb> <what> — <context>` |
| Description | Two or three sentences, and the design section it implements |
| Files | Create, Modify, Test: repository-relative paths, `none` where empty |
| Plan | The steps, or a pointer to the design field when the plan is long |
| First failing test | The exact test to write first, or the evidence that replaces one |
| Acceptance criteria | Checkboxes a reviewer can verify from the diff or a command's output |
| Test Plan | The exact commands that prove the criteria, and what each must show |
| Decision points | Where to stop and ask rather than choose |
| Anti-patterns | The shortcuts already considered and rejected |
| NOT in scope | Adjacent work that belongs on another card |
| Before closing | The close checklist, ending in a passed independent review |

Count the sections before running `bd create`. If one is missing, add it, with
`none` and a reason if that is the honest answer.

## Writing criteria that can fail

A criterion is only useful if the reviewer could mark it FAIL. Test each one by
asking what the diff or the command output would look like if the work were not
done.

- **Name the observable.** "The exporter writes one report per baseline" can be
  checked. "Exporter handles baselines" cannot.
- **Name the format.** If the card says XLSX, a TSV does not meet it. Write the
  format into the criterion so a substitute fails visibly.
- **Include a criterion that proves the check can fail.** A guard, a lint or a
  validation added by the card should be shown to go red on a bad input. A
  check that has only ever passed is not evidence.
- **Avoid criteria met by existence.** "The file exists" or "the job runs" pass
  on a file or job that does nothing. Ask for the content or the outcome.
- **Keep the definition of done.** The template's last criterion points to the
  definition of done for this kind of repository: what "live tested" means for
  an application, a profile, infrastructure or a shared library. Read it from
  wherever the project records it (on a board that keeps it as a memory,
  `bd memories <keyword>`) rather than inventing one per card. If the project
  has none, write the card's own and say so.

## Creating the card

Write the filled template to a file and pass it with `--body-file`, which reads
the file as it is. Never paste the text inline in a double-quoted
`--description "..."`. The shell runs every backticked command in it and puts
the output in the card, replaces unset `$NAME` references with nothing, and
prints any failure to stderr only. `bd create` still exits 0, so the card is
created and looks fine at a glance.

```bash
bd create --type=task --title="<Verb> <what> — <context>" \
  --body-file card.md --validate --parent=<epic-id>
```

`--validate` refuses a card missing the sections the board requires for its
type. Run it as `bd create --dry-run --validate ...` to check a draft. A
board's own required sections (`lint.sections.<type>`) are added to bd's
built-in ones, never instead of them.

A long plan, and the decisions made on it, go in the design field:
`bd update <id> --design-file plan.md`.

## Claiming the card

Claim the card with `bd update <id> --claim`, and create its gate at once:
bd does not add it for you. The gate blocks `bd close` until an independent
review passes. The **acceptance-gate** skill owns the gate: the command that
creates it, how to find it again, and the review that resolves it. A chore gets
no gate.

## Fixing a card that predates the template

Read the card with `bd show <id>`, list the missing sections, and rewrite the
description in full with `bd update <id> --body-file card.md`. Keep every
criterion the card already had. A card is not made compliant by deleting the
criteria that were inconvenient.

A card imported from an issue often has the issue text and no sections at all.
Fix it when it is picked up, not in a bulk rewrite of cards nobody is working.

## Gotchas

**`--validate` checks for words, not sections.** It passes if a section's name
appears anywhere in the text. A draft with no Test Plan section still passes
when a Before-closing checkbox mentions "Test Plan". It catches a card that
never mentions a section, nothing more. Count the sections yourself.

**`bd show` wraps text to a column.** A grep for a phrase in a card's notes can
miss a phrase that is there, because the phrase straddles a line break. Check
the raw field: `bd show <id> --json`, then test the `notes` string.

**A note write can fail quietly.** After a note that something downstream
depends on, such as review evidence, read it back from the raw field before
relying on it.

**Updating Files mid-work is legitimate.** When reality differs from the card,
change the Files list and say why in the notes. Don't bend the code to
match a list that was a guess.
