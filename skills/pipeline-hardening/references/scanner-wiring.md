# Wiring a scanner so its silence means something

Each scanner class has a characteristic way of reporting nothing while looking
healthy. Wire against that, not against the happy path.

## Prove the scanner works, every run

The strongest pattern available: commit a **detection fixture** — a deliberately
planted finding the scanner must detect — and assert it was found. If the
fixture is not detected, the scan is broken regardless of what else it reports.

Without this, "no findings" and "did not run" are the same artefact.

Keep the fixture obviously fake and clearly labelled so it is never mistaken for
a real credential, and scope any exclusion so it hides the fixture from the gate
without hiding anything else.

## Secret scanning

- A gate that answers "are there secrets" is not the same as a job that converts
  results into evidence. Keep them separate; the gate blocks, the emitter
  records.
- Verified-only gating cuts noise but means an unverifiable-but-real credential
  passes. State which mode is in force.
- Never run the emitter on untrusted pull requests from forks.

## Static analysis (external service)

- **A configuration file in the repository does not create the project.** If the
  project does not exist on the service, an API query can return an empty result
  that converts into a clean report. Verify the project resolves before
  fetching, and fail if it does not.
- **Check the HTTP status AND the body.** A service may answer 200 with an error
  payload for an unknown project; a status-only check passes it through.
- **Project keys are assigned at onboarding and do not follow repository
  renames.** A renamed repository keeps the old key, so the lookup silently
  points at nothing.
- **Indexed is not analysed.** Compare the number of files the service says it
  analysed, and the lines of code it counted, against the repository. A
  directory reporting near-zero lines for hundreds of files means the analyzer
  did not read them — so "no issues there" is not evidence of cleanliness. This
  is easy to miss because the summary looks healthy.
- A wide mechanical change (a comment sweep, a rename) can trip new-code
  duplication thresholds while introducing no issues at all. Scope duplication
  exclusions to generated directories rather than lowering the threshold.

## Code scanning / SAST built into the forge

- **Enabled is not the same as scanning.** A default setup can report as
  configured with an empty language list, which analyses nothing while
  presenting as on. Assert the language list is non-empty, and confirm analyses
  were actually produced.
- Language detection reads the **default branch only**. On a repository whose
  code has not landed there yet, no languages are detected, so the scanner
  cannot be enabled — and any required check for it will never report.

## Converting findings to a normalized format

- **A clean scan can convert to a document describing zero units**, which then
  renders as zero percent compliant or as an empty report — neither of which
  means "clean". Decide what a clean scan should say, and assert it says that.
- **Suppressions in the source format are frequently not carried across.**
  Findings dismissed upstream reappear after conversion unless reconciled
  explicitly. Reconcile after converting, and record who dismissed what and why.
- Severity vocabularies rarely map one-to-one. Write the mapping down and make
  it reviewable rather than leaving it implicit in code.

## Dependency and toolchain installs inside the pipeline

An unpinned install inside a gating check is an unreviewed dependency deciding
whether the gate passes. Pin the version, and prefer hashes — a version pin
still trusts the index to serve the same artefact under that version.

Verify a hashed install on the platform CI actually uses. A dry run on a
developer machine resolves different artefacts and proves nothing.
