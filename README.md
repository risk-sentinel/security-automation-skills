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

## Where this is going

The through-line is **machine-readable compliance**: getting from a published
benchmark to attestable evidence without a human retyping anything.

```
XCCDF / benchmark  ->  executable profile  ->  results  ->  HDF  ->  OSCAL
     (the rule)         (InSpec / CINC)       (a run)    (normalized)  (evidence)
```

Planned additions, in roughly the order they pay off:

- **HDF and SAF command-line workflows** — converting, labelling, validating and
  aggregating results across tools, and what each converter silently gets wrong
- **Static-analysis service integration** — onboarding, quality gates, and
  distinguishing "clean" from "never analysed"
- **Containerized scanning workloads** — building, signing and pinning the image
  a pipeline runs, and verifying a pin bump changed nothing it should not
- **Benchmark ingestion** — turning a published benchmark into profile data
  rather than hand-written controls
- **OSCAL assembly** — carrying results and provenance into an evidence package

Contributions in any of these are welcome. So are corrections: if a skill states
something that is not true of your environment, that is a bug worth an issue.

## Standards

Skills follow the [Agent Skills specification](https://agentskills.io/specification).
See [CONTRIBUTING.md](CONTRIBUTING.md) for the authoring bar, which is stricter
than the spec in a few places that matter for portability.

## License

Apache-2.0. See [LICENSE](LICENSE).
