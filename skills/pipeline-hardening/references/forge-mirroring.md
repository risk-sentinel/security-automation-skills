# Running the same pipeline on two forges

Two implementations of one pipeline will drift. The question is whether the
drift is visible.

## Decide the relationship first

- **One source, generated output** — best when the logic is substantial. One
  definition, a generator, and the forge-specific files are build artefacts
  nobody edits.
- **Two hand-maintained copies, one declared canonical** — acceptable when the
  logic is short. Say in both files which is canonical and that a change to one
  requires the other.
- **Two independent implementations** — the failure case. Neither is trusted,
  and the weaker one is the one someone relies on.

Whatever the choice, state it in the files themselves.

## Equivalences

| Concern | GitHub Actions | GitLab CI |
|---|---|---|
| Reusable unit | reusable workflow / composite action | `include:` with `spec: inputs:` |
| Parameters | `inputs:` | `spec: inputs:` interpolated as `$[[ inputs.x ]]` |
| Secrets | `secrets:` | masked CI/CD variables |
| Conditional run | `if:` on job or step | `rules:` |
| Artefacts | `actions/upload-artifact` | `artifacts: paths:` |
| Identity for cloud | OIDC to a role | OIDC / ID tokens |

## Traps specific to each

**GitHub**

- A schema error yields a run that failed in zero seconds with no jobs, no logs
  and no annotations. Lint workflow files as part of the change.
- Some contexts are not valid in every position — notably secrets inside a
  job-level conditional. Compute a boolean in an earlier step and branch on that;
  never lift a secret value into a condition.
- A public repository cannot call a reusable workflow that is not visible to it.
  The failure looks like the workflow silently not running.
- Reserved environment variables may be ignored when set through some
  mechanisms; set them at the level the runtime honours.

**GitLab**

- **A job-level `variables:` block overrides a global one of the same name.** A
  template that sets a variable at job level discards whatever the adopter set
  globally, with no error. Suffix template inputs and resolve them in script, so
  precedence is explicit: include input, then variable, then built-in default.
- A job gated so it does not run at all is invisible in the pipeline view. If a
  gate can skip, add something that always runs and states what was skipped —
  otherwise a green pipeline that assessed nothing looks identical to one that
  did the work.

## Verify the mirror

Run both and compare the artefacts, not the pipeline status. Two green
pipelines that emit different evidence are the problem this section exists to
catch.
