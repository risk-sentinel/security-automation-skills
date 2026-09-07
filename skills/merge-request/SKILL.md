---
name: merge-request
description: >-
  Run a change from tracked issue to merged pull/merge request under a governed
  workflow: branch naming, plan approval before code, verification gates, commit
  and PR text that survives review, and an owner-controlled merge. Use when
  asked to work an issue, open a PR or MR, land a change on a protected branch,
  or when a PR is blocked and you need to know why. Also triggers on "work this
  issue", "raise a PR", "open a merge request", "why is this PR blocked",
  "can't approve my own PR", "ready to merge". Forge-neutral — GitHub pull
  requests and GitLab merge requests.
compatibility: >-
  A git remote on GitHub or GitLab, plus that forge's CLI (gh or glab) for
  status queries. Nothing else.
license: Apache-2.0
metadata:
  type: workflow
---

# Merge Request

A change is not done when the code works. It is done when someone else can see
what changed, why, and what evidence says it is right — and when the person
accountable for the branch chose to merge it.

This skill is the path from a tracked issue to that state. It is deliberately
opinionated about two things most workflows leave implicit: **the plan is
approved before code is written**, and **the merge belongs to the branch owner,
not to whoever wrote the change.**

## When to use it

Working a tracked issue, landing anything on a protected branch, or diagnosing a
PR that will not merge. For a throwaway experiment on your own branch, skip it.

## Workflow

1. **Read the issue and its comments.** Not the title. Comments frequently
   contain the correction that changes the whole approach.
2. **Sync from the default branch** and cut a branch named for the issue —
   `feature/<n>_<slug>`, `bug/<n>_<slug>`, `docs/<slug>`. The number makes the
   branch self-describing in a list of thirty.
3. **Write the plan and get it approved before writing code.** State what you
   will change, what you will not, and how you will know it worked. If two
   readings of the issue lead to different work, ask rather than pick.
4. **Implement**, in commits that each do one thing.
5. **Verify** — see *Verification* below. Capture each stage's own exit status.
6. **Update whatever the project treats as live documentation** — a plan file, a
   status table, a coverage count. If the project says completing an issue
   requires updating those, that is part of the change, not an afterthought.
7. **Commit** with the issue referenced and the reasoning in the body.
8. **Open the PR/MR**, then let the owner merge.

## Verification: capture the status of every stage

Run each gate and record its own exit code. A stage that did not run is NOT RUN
— never infer it from a later stage passing.

The failure this prevents is subtle and common: a command pipeline whose exit
status reports the last element rather than the thing you care about.

```bash
# WRONG — $? is tail's status, so this reports success no matter what happened
some_check | tail -3
echo "rc=$?"

# RIGHT — capture the status of the command itself
some_check > /tmp/out 2>&1; rc=$?
tail -3 /tmp/out
echo "rc=$rc"
```

Before claiming a gate passed, ask what it would have done if the thing it
checks were absent. A check that cannot fail is not evidence.

## Commit and PR text

Explain **why**, not what — the diff already says what. A reader six months
later needs the reasoning, the alternative you rejected, and the evidence.

- Reference the issue in every commit.
- **`Refs #n` unless the PR genuinely completes the issue.** `Closes #n` on a
  partial fix marks the remainder done, and the remainder is then invisible.
- State what you verified and how, including what you could NOT verify.
- If a finding was suppressed rather than fixed, say so in the PR body as its
  own section — a suppression skimmed as noise is a risk accepted by accident.
- Keep environment-specific identifiers out of narrative text — account
  numbers, ARNs, registry URIs, resource ids, internal hostnames. Refer to them
  by role or by variable name. Git history and issue text are lower-trust than
  the code, and code that needs a literal value is a separate concern.

## Gotchas

**You cannot approve your own pull request.** No forge permits it — not for
admins, not with any protection setting. A PR you authored shows as blocked with
every check green. That is not a misconfiguration, and widening branch
protection will not fix it.

**The web UI may not offer a bypass the API grants.** Where an admin has
bypass rights, the merge button sometimes fails to render the bypass option when
the blocker is a missing review, while the CLI honours it. Check what the API
says the actor can do before concluding the protection is wrong.

**A merge command can be silent on success.** Verify by querying the PR state
afterwards rather than reading the absence of output as failure — or as success.

**Deleting a branch closes the PRs stacked on it.** Retarget children onto the
default branch first. A closed PR whose base branch is gone cannot be reopened
or retargeted; recovery means opening new ones.

**A closed PR reports an unknown merge state**, which reads as "ready". Query
state and merged status explicitly.

**Re-check the branch immediately before committing** if anything else might be
using the same working tree. Concurrent work can switch branches underneath you
and land your commit on the wrong one. Check in the same command as the commit.

**Verify PR state from the forge, not from memory of this conversation.**
Reasoning about a PR from what you recall doing to it produces confident wrong
answers about conflicts and merge readiness.

## Reference

Read [references/blocked-pr-triage.md](references/blocked-pr-triage.md) when a
PR will not merge and you need to distinguish a missing review from a failing
check, a stale branch, or a protection rule.

For setting up branch protection from scratch, or when a required check blocks
every PR because it never reports, use the **pipeline-hardening** skill — it
owns protection and scanning setup, and this skill assumes the result.
