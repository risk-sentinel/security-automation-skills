---
name: acceptance-gate
description: >-
  Close a beads card only on an independent review of its acceptance criteria:
  a gate placed when the card is claimed blocks bd close, a reviewer with no
  stake in closing checks every criterion against the diff, the design section
  and the test output, and only a PASS resolves the gate. Bounded so the review
  takes minutes, not an afternoon. Use when a card's work is written and you
  are about to propose a commit, before closing any card that is not a chore,
  when bd close refuses with "cannot close blocked issue", or when deciding how
  thorough an acceptance review should be. Also triggers on "verify the ACs",
  "AC review", "ready to close", "resolve the gate". To write the card and its
  criteria, use the work-card skill.
compatibility: >-
  The beads CLI (bd) with bd gate (bd 1.3; tested with bd 1.3.2), and git. A way to run a
  second agent helps but is not required.
license: Apache-2.0
metadata:
  type: workflow
---

# Acceptance Gate

The person who did the work is the worst-placed person to say it is done. They
check what they meant to write, not what they wrote. The gaps an independent
reader finds are the ones the author's own testing passed: a guard that rejects
valid input, a README sentence that claims a flag the command refuses, a test
made vacuous by a later "improvement".

This skill makes that independent read a condition of closing. A gate placed on
the card at claim blocks `bd close` mechanically. A review that passes is the
only thing that resolves it.

## When to use it

For every card except a chore, before it closes. Chores are exempt:
they get no gate and no review.

Run the review **as soon as the work is written**: before proposing a commit,
and before or alongside CI, never after it. A green pipeline and a passed review
answer different questions, and neither unblocks the other. A review run after
the commit is drafted means the next commit fixes what it finds, and a review
run after merge finds defects that are already on the default branch.

**Run it without asking.** The review is part of finishing a card, not an
optional extra to offer. A mandatory step surfaced as a question gets skipped
the first time someone answers "just commit it". What still needs a decision is
the commit that follows, and any finding whose fix is as large as the card or
reverses a recorded decision.

When handing a branch to someone else, name every card on it whose gate is
still open.

## The gate

Placed when the card is claimed (see the **work-card** skill):

```bash
bd gate create --type=human --blocks <id> \
  --reason="AC verification required: independent review of every criterion before close"
```

Find it again with `bd gate list <id>`, which lists the gates blocking that
card. In `bd dep list <id>` the gate is the dependency whose issue type is
`gate` (its dependency type is `blocks`). If a card in progress has no gate,
create one before reviewing.

While it is open, `bd close <id>` refuses with
`cannot close blocked issue: <id> is blocked by [<gate>]`. **Never pass
`--force`.** It closes the card and leaves no record that a gate was bypassed:
the card's history shows an ordinary close, and the gate stays open beside a
closed card. The only independent check the card had is gone, and nothing says
so.

## Running the review

1. **Gather the material, not your opinion of it**: the card's criteria and
   anti-patterns verbatim, the design section the card names (read it; do not
   paraphrase the card's summary of it), the project's definition of done for
   this kind of repository (wherever the project records it; on a board that
   keeps it as a memory, search with `bd memories <keyword>`), the branch diff,
   and each Test Plan command's output with its exit status. If the project
   records no definition of done, say so in the brief. Don't let the reviewer
   guess one.
2. **Hand it to a reviewer who did not do the work.** A separate agent session
   is best. Give it [references/review-brief.md](references/review-brief.md)
   and ask for the structured verdict defined there. Give it the code, not your
   conclusion. A reviewer handed your hypothesis tends to return it confirmed.
   Where no second agent is available, do the review yourself in a separate
   pass, from the brief, defaulting to FAIL on ambiguous evidence.
3. **Read the verdict.** Every criterion PASS and every list empty is a PASS.
   Anything else is a FAIL.

### Bound the review

The review answers one question: is each criterion met by this work? It is not
a search for every bug the code might have. Unbounded reviews drift into
exhaustive hardening that takes longer than the work and duplicates what
fuzzing and CI are for.

- **Mutations: at most five**, named up front, only on assertions that pin a
  criterion and only where a vacuous test is plausible: its subject is a
  constant, a count, an absence, or output it never produces. One or two
  mutants that show a fix's test is load-bearing beat a matrix.
- **No sweeps.** One decisive check beats a thousand-case harness that finds
  nothing.
- **Time-box it**, and put the box in the brief.
- **Out-of-scope worries become findings**, reported in one line, not chased.

## After the verdict

**PASS:** resolve the gate and record the evidence on the card.

```bash
bd gate resolve <gate-id> --reason "[AC-VERIFY PASS] <n>/<n> criteria; <design section>; diff <short-sha>"
bd update <id> --append-notes "AC-VERIFY PASS: <n>/<n> criteria by independent review against <design section>, diff <short-sha>"
```

Read the note back from the raw field (`bd show <id> --json`) before closing.

**FAIL:** leave the gate open, fix every finding at its root, and review again.

- **Several rounds are normal.** Each round tends to find something local
  testing passed. Plan for them when sizing the card. When the work takes
  longer than expected, record that the time went to review rounds, so later
  sizing is not skewed.
- **Never soften a criterion to fit what the code does.** Changing what the
  card asks for needs the same approval the card's plan had.
- **Surface every finding**, even when the remedy is trivial.
- If rounds are not converging, say so with the count. Don't stop quietly or
  ask whether to continue.

## Gotchas

**A closed card is not evidence that its fix landed.** A card can be closed
against work that was never committed to any reachable history. When it
matters, check behaviour (run the thing) and search all refs
(`git log --all -S "<distinctive string>"`), not one branch. A fix with no
test asserting it can vanish while the suite stays green.

**After a squash merge, ancestry checks lie.** No branch commit is an ancestor
of the default branch, so `git merge-base --is-ancestor` reports the work
missing. `git cherry` compares patches, not ancestry. It marks a one-commit
branch's work as present (`-`), but a branch of several commits as missing
(`+`), because no single commit matches the squash. Compare content between the
branch tip and the default branch instead.

**`bd gate list` on its own shows gate ids only.** Pass the card's id
(`bd gate list <id>`) to see the gates blocking that card, or read a gate's
description with `bd gate show <gate-id>`, which names the card it blocks.
