# Deciding how a rule becomes assessable

Most rules in a benchmark reduce to a handful of shapes. Recognising the shape
is most of the work; once recognised, the rule is data.

## The shapes, cheapest first

**Enumerate and assert.** A collection resource lists the assets; a singular
resource answers a question about one. Expressible entirely as data: which
collection, which identifier column, which singular, which field, which
comparison.

This shape is also a **one-hop join** when the collection and the singular are
allowed to be different resources — the identifier from one is the argument to
the other. Many rules that look like they need a graph traversal collapse to
this, because what a source benchmark expresses as a relationship between two
declarations is often a single field on the deployed object.

**Account-level singleton.** One object, nothing to enumerate. Watch for readers
that raise rather than return nothing when the feature is off — guard, and
assert the guard separately, because "the feature is off" is usually itself the
finding.

**Declarative API description.** For resource types the resource pack does not
ship: name the client, the list call, the collection member, the identifier, and
the fields. Keep it data so it can be validated against the API model.

**Two-step (parent then child).** For list calls that require a parent
identifier. Cost: one call per parent per region. Make lost subtrees visible — a
child call that fails must be recorded and must keep the control applicable,
or one throttled call becomes a clean region.

**Two enumerations matched by key.** "Is every X covered by some Y". The trap is
that the two sides routinely speak different identifier spaces — an ARN on one
side, a bare id on the other. Declare how each side is keyed, and treat zero
intersection between two non-empty sides as a probable bug rather than a
hundred-percent finding.

**Document parsing.** Where the unit of judgement is a statement rather than a
field — a policy document, a configuration block. Never a field comparison: the
verdict depends on several attributes together.

## Adding a shape versus adding data

Adding a shape is expensive and permanent. Before doing it, check whether an
existing shape already covers the case — the enumerate-and-assert shape in
particular covers more than it first appears.

When a shape genuinely is missing, build the smallest version that makes the
failure posture correct, and refuse the cases it cannot handle **by name**, so a
data author is told what is missing rather than left with a mapping that quietly
does nothing.

## What not to map

Some rules should stay unimplemented, and saying so is the right outcome:

- **Vacuous when assessed on a deployed resource** — the field is one the
  platform always populates, so the control can never fail. A control that
  cannot fail is worse than no control: it reports compliance it never tested.
- **Evidence exists only in the source-of-truth declaration**, not on the
  deployed object. A deployment-time-only attribute is the declaring tool's job.
- **The source rule's own logic is broken** — it happens. If the rule can never
  fire as written, reproducing it faithfully reproduces the defect.

Record each with its reason, in a file that travels with the profile.

## Divergence is allowed, but must be stated

A deployed-asset check is sometimes *stronger* than the declaration-time rule it
came from — it sees resources created outside the pipeline. Sometimes it is
weaker — it cannot see a declaration that was never applied. Either is fine.
Silent divergence is not: say so in the control text, so a reader knows what a
pass means.
