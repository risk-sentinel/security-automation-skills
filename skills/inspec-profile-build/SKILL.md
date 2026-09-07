---
name: inspec-profile-build
description: >-
  Build and verify a compliance profile at scale, where controls are GENERATED
  from reviewable data files rather than hand-written, with linting that makes
  silent failure loud and a live-execution gate that proves controls can
  actually fail. Use when starting a new InSpec or CINC profile, adding many
  controls from a benchmark or rule catalogue, deciding how to map a rule onto
  a deployed resource, reviewing a profile that reports Not Applicable more
  than seems right, or setting up the verification gate for profile work. Also
  triggers on "new inspec profile", "generate controls", "map this benchmark",
  "why is this control not applicable", "profile lint", "exec validate the
  profile". For writing or reviewing a SINGLE control, use the
  profile-development-rubric skill instead.
compatibility: >-
  InSpec or CINC Auditor, ideally in a pinned container image. A scripting
  language for the generator and linters. Credentials for a real target to run
  the execution gate.
license: Apache-2.0
metadata:
  type: workflow
---

# InSpec Profile Build

A profile of five hundred controls is not five hundred pieces of work. It is a
handful of shapes repeated, plus a long tail of exceptions — and if the controls
are hand-written, every fix to a shape has to be applied five hundred times, and
will not be.

So the controls are **generated from data**, and the reviewable artefact is the
data plus the generator. This skill covers that architecture, the linting that
makes its failures visible, and the gate that decides when a control is done.

For the question *"is this individual control written well"* — resource
selection, describe framing, N/A versus N/R — use the **profile-development-rubric**
skill. This skill is about the profile as a system.

## The failure this architecture exists to prevent

In a compliance profile, the dangerous bug is not a crash. It is a control that
**assesses nothing and reports Not Applicable**, because in every report built
on top of the results, that is indistinguishable from a pass.

A mapping that names a field the API does not return does not error. The reader
returns no rows, the control's guard fires, and the result is "this rule does
not apply here". Nobody investigates a rule that does not apply.

Everything below follows from taking that seriously.

## Architecture

```
rule catalogue (pinned, derived from the source benchmark)
        +
mapping data — how each rule becomes something assessable
        +
metadata — severity, compliance anchors, rationale
        |
        v  generator
   controls/ (generated, never hand-edited)
```

Principles that matter:

- **Controls are output.** A hand-edit is correct and stale at the same time —
  the next generation drops it. Enforce this with a lint that regenerates and
  diffs.
- **Keep reviewed and derived data in separate files.** A mapping a person
  checked and one a tool or an agent proposed carry different weight, and
  merging them destroys the only signal a reader has. Tag each control with
  which it came from.
- **Name the shapes.** Most rules fall into a few reader shapes — enumerate a
  collection and assert a field, read one account-level object, join two
  enumerations, parse a document. Adding a shape is expensive; adding data for
  an existing shape is cheap. Prefer expressing a new rule as data.
- **Record what you could not map, and why.** A rule nobody could map is a
  finding about the catalogue. Losing the reason means rediscovering it.

## Parallel drafting without silent loss

When several people or processes draft mappings at once, they all edit the same
data files. Merging two changes to one mapping file is last-writer-wins: an
entry disappears with no conflict to notice and no diff to read.

Give each contributor **one staging file they exclusively own**, and merge with
a tool that refuses anything ambiguous:

- two staging files claiming the same rule — name both sides, write nothing
- a staging file redefining an already-live rule — refuse; a live entry may have
  been corrected after real execution, and a draft must not silently reinstate it
- a mapping with no metadata, or a verb the generator does not implement —
  refuse, rather than failing mid-generation with output half-written

## The verification gate

Run in order, capturing each stage's own exit status. A stage that did not run
is NOT RUN — never inferred from a later stage passing.

1. **Syntax** on every generated control and library
2. **Lints** (see below)
3. **Regenerate and diff** — proves the committed controls match the data
4. **Profile load** (`check`)
5. **Serialize** (`json`) — catches load-time errors the loader misses
6. **Execute against a real target**

**Stages 4 and 5 never evaluate a control body.** They prove the profile parses
and loads. Every serious defect in this class of profile lives inside a control
body and is invisible until step 6.

**A green gate is not evidence a control works.** It is evidence the profile is
well-formed.

## Linting: make the silent failures loud

Static checks are the only thing that catches a mistake in a rule family the
test target does not have. Worth building:

- **Catalogue drift** — every control names a rule the pinned catalogue defines,
  and coverage is printed every run so "we cover the benchmark" is never
  claimable without a number.
- **Mapping validity** — every enumerated collection and asserted field exists in
  the resource pack or the API model. Resolve declared paths against the real
  model shipped in the image; this catches the wrong-field-name class before it
  becomes a Not Applicable.
- **Metadata completeness** — every control carries its compliance anchors and
  severity, once each, as literal values.
- **Generated-file freshness** — regenerating produces no diff.
- **Anything baked from data** — if a data file is compiled into a form the
  runtime reads, assert the compiled form is current. Otherwise the linters
  check one file and the runtime executes another.

## Gotchas

**Not Applicable and Pass are the same thing to a reader.** When a control
reports N/A, confirm the reason is true — query the target directly and check
the resources really are absent. "N/A because none exist" and "N/A because the
reader broke" are indistinguishable in the results.

**A value the API returned as `false` is a value, not a missing field.** Code
that treats them alike removes exactly the population that should fail. This is
worth checking everywhere a field is read, because it presents as a clean pass.

**A roll-up over an empty or wrongly-named collection passes vacuously.** Add a
guard asserting at least one asset actually exposed the field.

**A guard suppressed by the control's own skip condition is not a guard.** If
the enumeration failed, the control must stay applicable so the failure is
reported — otherwise the breakage renders as N/A.

**Verify a finding before reporting it.** A control that fails everything is
more often wrong than the estate is. Check one failure against the target by
hand; a predicate that ignores a stronger condition will fail correct
configurations every time.

**A tag value must be a literal.** Where the tooling walks the syntax tree
before evaluation, a constant or method call in a tag either crashes the load or
emits an empty value while appearing present.

**Prefer the pinned image's model over memory.** If the runtime ships the API
models, resolve field paths against them. A field confirmed from recollection is
not confirmed.

## Reference

Read [references/mapping-shapes.md](references/mapping-shapes.md) when deciding
how a rule becomes assessable, or when tempted to add a new shape.

Read [references/exec-gate.md](references/exec-gate.md) for running the
execution gate, interpreting the results, and what to do about controls that
never execute because the target lacks those resources.
