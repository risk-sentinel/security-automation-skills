# Security Automation Skills

Agent skills for building compliance automation that produces **evidence**, not
a green tick.

These capture working practice from running compliance pipelines at scale:
turning benchmarks into executable profiles, wiring scanners so their silence
means something, normalizing findings into machine-readable formats, and
landing the work through a governed review process.

They are written for [Agent Skills](https://agentskills.io) — the cross-tool
standard supported by Claude Code, Codex, Cursor, Copilot, Windsurf, Gemini and
Cline. They are **tool-agnostic and organization-agnostic**: no internal
repository names, no environment identifiers, no house-specific tooling.

## Why these exist

Compliance automation has a characteristic failure that ordinary software
testing does not: **a check that assesses nothing usually reports success.**

A scanner pointed at a project that does not exist returns an empty result that
converts into a clean report. A control whose mapping names a field the API
never returns reports "not applicable" — which every dashboard downstream treats
as indistinguishable from a pass. A required status check that never reports
blocks every pull request forever while showing as merely pending.

None of that is caught by the things people normally rely on. Loading a profile
proves it parses. A green pipeline proves a process exited zero. Neither is
evidence that anything was assessed.

Every skill here is organized around making that failure visible.

## The skills

| Skill | Use it when |
|---|---|
| [`inspec-profile-build`](skills/inspec-profile-build) | Building or reviewing a compliance profile at scale — controls generated from reviewable data, linting that makes silent failure loud, and an execution gate that proves controls can actually fail |
| [`pipeline-hardening`](skills/pipeline-hardening) | Standing up branch protection and scanning that emits auditable evidence — required checks that actually report, pinned and signature-verified runner images, forge-aware for GitHub Actions and GitLab CI |
| [`merge-request`](skills/merge-request) | Landing a change through a governed workflow — plan approval before code, verification gates, and an owner-controlled merge |
| [`work-card`](skills/work-card) | Writing a work card whose acceptance criteria can fail — one template for every card, scope stated both ways, and a definition of done taken from the kind of repository |
| [`acceptance-gate`](skills/acceptance-gate) | Closing a card only on an independent review — a gate that blocks close from the moment the card is claimed, a reviewer with no stake in closing, and a bound that keeps the review to minutes |

## Installing

```bash
npx skills add risk-sentinel/security-automation-skills
```

Or install one:

```bash
npx skills add risk-sentinel/security-automation-skills --skill inspec-profile-build
```

Skills can also be copied directly into your agent's skills directory — each is
a self-contained folder with a `SKILL.md` and its references.

## The schemas this works in

Four machine-readable schemas carry compliance work. They are **not a pipeline**
— they are the formats the work is expressed in, and conversion runs in several
directions depending on what you have and what you need.

| Schema | What it expresses |
|---|---|
| **XCCDF** | Guidance — benchmarks and rules, as published |
| **InSpec / CINC profile** | Executable checks — the rule made runnable |
| **HDF** | Results — findings from any tool, normalized to one shape |
| **OSCAL** | Controls and authorization — catalogs, profiles, component definitions, assessment plans and results, POA&Ms |

How they actually relate:

- **XCCDF is an input and an output.** A published benchmark seeds profile data;
  a profile's coverage can be expressed back as XCCDF.
- **HDF is the results lingua franca**, and most of what lands in it never came
  from an InSpec run at all — static analysis, secret scanning, dependency and
  container scanners all convert into it. That is the point of it.
- **OSCAL is not "the end of the line".** Its catalog and profile models decide
  which controls are in scope, which drives what a profile should assert and how
  it is tagged. Its component definitions carry implementation statements that
  reference the checks. Assessment results consume HDF; the rest of the model
  shapes the work before any check runs.
- **The interesting conversions are bidirectional**, and the useful skills are
  about crossing between schemas without losing meaning — a severity vocabulary,
  a control mapping, or a suppression that does not survive the trip is how
  evidence quietly becomes wrong.

### Target HDF v3

Work here targets **HDF v3** — the component-level shape — rather than v2.

Be explicit about the version in anything that emits or consumes HDF. The name
is overloaded: different tools in this space use "HDF" for different shapes, and
the current SAF CLI emits v2. A converter that does not state its output version
produces a document that a consumer may load, may reject, or may silently read
as having no results.

## Where this is going

The through-line is getting from published guidance to attestable evidence
without a human retyping anything between schemas.

Planned additions, in roughly the order they pay off:

- **HDF and SAF command-line workflows** — converting, labelling, validating and
  aggregating results across tools; what each converter silently gets wrong; and
  handling the v2/v3 distinction deliberately rather than by accident
- **Static-analysis service integration** — onboarding, quality gates, and
  distinguishing "clean" from "never analysed"
- **Containerized scanning workloads** — building, signing and pinning the image
  a pipeline runs, and verifying a pin bump changed nothing it should not
- **Benchmark ingestion** — turning published XCCDF into profile data rather
  than hand-written controls
- **OSCAL assembly** — carrying results and provenance into an evidence package,
  and using catalog and profile models to scope the checks in the first place

Contributions in any of these are welcome. So are corrections: if a skill states
something that is not true of your environment, that is a bug worth an issue.

## Standards

Skills follow the [Agent Skills specification](https://agentskills.io/specification).
See [CONTRIBUTING.md](CONTRIBUTING.md) for the authoring bar, which is stricter
than the spec in a few places that matter for portability.

## License

Apache-2.0. See [LICENSE](LICENSE).
