# The execution gate

Loading a profile proves it parses. Only executing it proves a control does what
its title claims. Everything expensive that has ever gone wrong in a profile
lives inside a control body.

## Running it

Execute against a real target and keep the machine-readable results. Scope by
region or subset for a fast defect-detection run, but say that is what it was —
a narrow run is not evidence of coverage.

## Reading the results

Look at these before the pass rate:

**Errors and exception-shaped results.** Search the messages for exception text,
not only for a status of error. A raise inside a describe block frequently
renders as *skipped*, and a skipped result under zero impact rolls up as Not
Applicable — so a broken control reports as one that does not apply. Match
broadly: undefined method, undefined local variable or method, uninitialized
constant, wrong number of arguments, nil-related errors, "must be provided".

**Controls that produced no verdict.** Count how many rendered N/A. For each
family, confirm the target genuinely lacks those resources by querying it
directly. This is the single highest-value check in the whole gate.

**Controls that could not have failed.** A control whose assets all passed may be
correct, or may be structurally unable to fail. Spot-check by asking what a
non-compliant instance would look like and whether this control would catch it.

## Diff against the previous run

The most useful signal is movement:

- **N/A → a real verdict** — a control that started working.
- **a real verdict → N/A** — treat as a regression until proven otherwise. This
  is how a change silently removes coverage.
- **pass → fail** — either a new finding or a fixed reader. Check which by
  querying the target directly rather than assuming.

## Controls that never execute

On any real target, a large share of controls will report N/A because the
account or host has none of those resources. Those controls have never had a
field resolved or an assertion evaluated. They are not verified in any sense
that survives contact with a real environment.

Two ways to close it, both legitimate:

- **Fixtures** — stand up the smallest instance of each resource type, run,
  tear down. Rank by how many controls each type exercises; the distribution is
  usually steep, with a few types covering a large share.
- **A wider target** — run against an environment that already has the breadth.

Where fixtures are cheap, create a **compliant and a non-compliant** instance.
A compliant-only fixture proves a control can pass; it cannot distinguish a
working control from one that is unable to fail, which is the defect that
matters.

## Before claiming the gate passed

- Every stage ran, and you have its own exit status.
- Zero exception-shaped results, checked by pattern and not only by status.
- Every N/A family confirmed absent on the target.
- The diff against the previous run contains no unexplained move into N/A.
