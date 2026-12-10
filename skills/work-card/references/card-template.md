# Card template

Copy everything inside the fence into a file and fill it in. Keep every heading.
Where a section does not apply, write `none` and say why. An omitted section
reads the same as a forgotten one.

```markdown
## Phase 0 — read before working this card

Correctness is the only priority. Card-close speed is not a metric. No
shortcuts and no workarounds: if an acceptance criterion needs research, do the
research; if it names a format, deliver that format, not a substitute. Read the
design section referenced below before writing code. Every criterion gets
evidence before close, and an independent review checks it: the gate on this
card blocks `bd close` until that review passes.

---

Title: <Verb> <what> — <context>

Description:
<What this card delivers and why it matters, in two or three sentences.>
Design doc: <path §section, issue link, or none>

Files:
- Create: <repository-relative paths, or none>
- Modify: <repository-relative paths, or none>
- Test: <repository-relative paths, or none>

Plan:
<The steps, in order. A long plan and the decisions made on it go in the
card's design field; then write: see the design field.>

First failing test:
<The exact test to write first. For an epic: see child cards. For a change no
test can reach (a decision record, vendored data): none, and what evidence
replaces it.>

Acceptance criteria:
- [ ] <Specific condition a reviewer can check against the diff or a command's output>
- [ ] <Specific condition>
- [ ] <Specific condition, including one that proves the check can fail>
- [ ] All work via test-first, where code is involved
- [ ] No regressions on existing tests
- [ ] The project's definition of done for this kind of repository holds,
      with its evidence pasted in the card notes

Test Plan:
<The exact command(s) that prove the criteria, runnable from the repository
root, and what each must show>

Decision points:
- <Where to stop and ask instead of choosing. At least one, or none and why.>

Anti-patterns:
- Do NOT optimize for card-close speed.
- Do NOT close this card with any acceptance criterion unchecked: no deferrals,
  no "lower priority" exceptions.
- Do NOT add a linter or scanner disable to get past a warning: fix the cause.
- <The shortcut that was considered for this card and why it is wrong>

NOT in scope:
- <Adjacent work that belongs on its own card>

Before closing:
- [ ] Every acceptance criterion checked, each with evidence
- [ ] Anti-patterns re-read; none violated
- [ ] Test Plan commands run; output pasted in the card notes
- [ ] Definition-of-done evidence pasted in the card notes
- [ ] The gate resolved by an independent review that passed (never `--force`)
- [ ] The diff touches only the files listed in Files, or Files was updated
      and the change explained
- [ ] No new linter or scanner disables in the diff
```

The headings are written as `Label:` lines, not `##` headings. `bd create
--validate` accepts both forms, ignoring case. Keep the labels spelled as
above, because the board's validation looks for them by name.

## Bugs

A bug adds one section after Description, and `--validate` requires it:

```markdown
Steps to Reproduce:
1. <From a clean state: the exact commands or actions>
2. <What happens, quoted from the output>
3. <What should happen instead>
```

Its first failing test is the reproduction itself, written as a test.

## Epics

An epic uses the same template with these differences:

- **Acceptance criteria** becomes **Success criteria**: the outcomes the
  children add up to. `--validate` accepts either heading on an epic and
  refuses one with neither. Use Success criteria, so the epic's criteria
  read as outcomes, not as checks on its own diff.
- **First failing test** is `see child cards`.
- The description gives the child-card count.
- An epic has no parent.

## Stories, decisions, spikes and milestones

Every card except a chore uses the template and gets a gate. Four types differ:

- **Story:** the template as it is.
- **Decision** (a recorded choice, such as an ADR): add these, which
  `--validate` requires, after Description:

  ```markdown
  Decision:
  <What was decided, in one or two sentences>

  Rationale:
  <Why this option>

  Alternatives Considered:
  - <Option, and why it was rejected>
  ```

  Its acceptance criteria are about the record: the alternatives include doing
  nothing, each rejection gives a reason, and the owner approved it.
- **Spike** (a time-boxed question): add `Goal:` (the question it answers)
  after Description, and `Findings:` (filled in at the end) before Before
  closing. `--validate` requires both. Its acceptance criteria are that the
  question is answered with evidence, or the spike shows why it cannot be.
- **Milestone:** as for an epic. `--validate` requires no section for it, so
  the template is what holds it to Success criteria.

## Chores

A chore (a dependency bump, a rename, a retired rule) needs only a description
of what changes and how it will be checked. It gets no gate and no
independent review.
