---
name: pipeline-hardening
description: >-
  Set up branch protection and a scanning pipeline that produces auditable
  evidence rather than a green tick: required checks that actually report,
  secret and dependency scanning, static analysis, and normalized findings
  emitted to an evidence store, run on a pinned and signature-verified
  container image. Use when adding CI scanning to a repository, standing up
  branch protection or rulesets, wiring a scanner into a pipeline, mirroring a
  pipeline between GitHub Actions and GitLab CI, or when a pipeline is green
  but you suspect it assessed nothing. Also triggers on "add scanning", "set up
  branch protection", "required status checks", "harden the pipeline",
  "the scan passed but found nothing", "pin the runner image".
compatibility: >-
  GitHub Actions or GitLab CI. The forge CLI (gh or glab) for protection
  settings. A container runtime if the pipeline runs scanners in an image.
  cosign only if verifying image signatures.
license: Apache-2.0
metadata:
  type: workflow
---

# Pipeline Hardening

A scanning pipeline has one failure mode that matters more than all the others:
**a step that assesses nothing while reporting not-red.** A crash gets fixed
within the hour. A scan that quietly read zero files is trusted for months, and
everything downstream — dashboards, evidence packages, risk decisions — inherits
the silence.

This skill is about building a pipeline whose green means something, and
protection rules that hold without blocking the work.

## The question to ask of every step

> If the thing this step checks were completely absent, would this step still
> report success?

If yes, the step is decoration. Fix it before adding another. Concretely, a step
should fail — loudly, with a message naming the cause — when:

- the tool produced no output at all
- the tool produced output describing zero units of work (zero files, zero
  controls, zero rules)
- the credential or configuration it needs is missing, rather than falling
  through to an empty result
- the target it was pointed at does not exist

A scanner that finds nothing because the code is clean, and a scanner that finds
nothing because it never ran, produce identical artefacts unless you make them
different. Assert the count, not just the exit code.

## Workflow

1. **Inventory what exists.** Read a comparable repository's pipeline and copy
   its shape rather than inventing one. Consistency across an estate is what
   makes an outlier visible.
2. **Land the code first, then add required checks.** See *Ordering* below —
   this is the trap that blocks every PR on a repository forever.
3. **Add scanners one at a time**, and after each, confirm it reported and what
   it actually measured.
4. **Pin the runner image by digest**, having verified its signature.
5. **Emit evidence** to the store, and verify what landed rather than that the
   step was green.
6. **Set protection** once the checks demonstrably report.
7. **Mirror to the other forge** if the estate uses both, from the same source
   of truth.

## Ordering: why protection comes last

A protection rule accepts any check name as a string. Requiring a check that
never reports blocks every pull request forever, and the block is invisible —
it shows as "expected, waiting for status".

This bites hardest on a repository whose default branch is empty or nearly so.
Language detection, code scanning and static analysis all key off the default
branch, so they report nothing until real code is there. Requiring them first
means the change that would fix it cannot merge.

**Add a check name only after observing it report at least once.** Read the
exact name from the forge, not from the workflow file — the reported name is
often the job name, or a name the external tool chooses.

## Pinning the runner image

Pin by **digest**, not tag. A tag can be re-cut onto a different image, and
every run after that assesses with something else while the diff shows nothing.

Verify the signature before pinning, not after:

```bash
cosign verify \
  --certificate-oidc-issuer=<issuer> \
  --certificate-identity-regexp="<expected build workflow>" \
  <registry>/<image>@sha256:<digest>
```

Then record what actually changed between the old pin and the new one. For a
scanning image the version string is not enough: check the tool versions, the
installed analyzer plugins, and — if profiles or rules run inside it — that the
same inputs still produce the same verdicts. A pin bump that changes results is
a finding, not a chore.

## Evidence emission

If the pipeline produces evidence rather than only a pass/fail, treat the
emitted artefact as the deliverable:

- **A clean scan must still emit.** "We scanned it and it was clean" is
  something the evidence has to be able to say. An absent artefact and a clean
  one must not look the same.
- **Assert the artefact is non-empty and well-formed** before uploading, and
  assert it describes a non-zero number of assessed units.
- **Verify the upload landed at the expected key**, and that what landed
  contains what you think. A green upload step proves a request succeeded, not
  that the content is right.
- **Stamp provenance** — commit, ref, run id, tool and version — at the time it
  is known, not reconstructed later.

## Gotchas

**A pipeline can fail with zero jobs and no logs.** A schema error in a workflow
file produces a run that failed instantly with nothing to read and no
annotations. Two common causes: referencing a context that is not valid in the
position used (notably secrets inside a job-level conditional), and a public
repository calling a reusable workflow it cannot see. Lint workflow files as
part of the change, not after someone notices.

**Lift a boolean, never a secret**, when a conditional needs to know whether a
credential exists. Compute it in an earlier step and branch on the boolean.

**In GitLab, a job-level `variables:` block overrides the global one** of the
same name. A template that sets a variable at job level silently discards
whatever an adopter configured globally, and nothing reports it.

**Duplicated pipelines across forges drift.** If both exist, treat one as the
source and make the difference reviewable, or they will diverge silently and the
weaker one will be the one someone relies on.

**A config file is not an onboarded project.** A scanner's configuration file
being present in the repository says nothing about whether the project exists on
the scanner's side. Verify the project resolves before trusting a clean result —
an unknown project can return an empty result that looks exactly like a pass.

**Never suppress a finding without the owner's approval.** Suppression is a
risk-acceptance decision, and the person suppressing is the one most motivated
to make the red thing go away. Fix first. If a rule genuinely cannot be
satisfied, demonstrate that — attempt the fix and show the failure — rather than
asserting it. Record the reason next to the code, not only in a commit message.

**Check exit status of the command you care about**, not of the last element of
a pipeline. `cmd | tail -3` followed by a status check reports on `tail`.

**Container platform mismatch is reported as an authentication error.** Running
an image built for a different architecture can produce a message about the
repository not existing or requiring login. Check the image's platform before
believing a credentials problem.

## Reference

Read [references/protected-branch-setup.md](references/protected-branch-setup.md)
for protection rules, bypass modes, and verifying what is actually in effect.

Read [references/scanner-wiring.md](references/scanner-wiring.md) when adding a
specific scanner class — secrets, SAST, dependency, or IaC — and for what each
one silently gets wrong.

Read [references/forge-mirroring.md](references/forge-mirroring.md) when the same
pipeline has to exist on both GitHub Actions and GitLab CI.

For diagnosing a pull request that will not merge, use the **merge-request**
skill.
