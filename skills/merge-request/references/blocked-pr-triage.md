# Triaging a PR that will not merge

A blocked PR has a small number of causes. Identify which one before changing
anything — the common mistake is loosening branch protection to fix a problem
protection did not cause.

## Ask the forge, in this order

**1. Is it authored by the person trying to merge it?**

No forge lets you approve your own pull request. This is not configurable. A
self-authored PR sits at "review required" with every check green, on every
repository, regardless of admin rights or bypass settings.

The route through is a bypass merge from the CLI, if the actor has bypass
rights, or a second reviewer.

**2. Is a required check failing, or has it never reported?**

These look identical in the UI and need opposite fixes.

```bash
# GitHub — the check runs on the head commit
gh api "repos/<org>/<repo>/commits/$(git rev-parse HEAD)/check-runs?per_page=50" \
  | jq -r '.check_runs[] | "\(.name)\t\(.status)\t\(.conclusion // "-")"'

# some tools report as a commit STATUS rather than a check run
gh api "repos/<org>/<repo>/commits/$(git rev-parse HEAD)/statuses" \
  | jq -r '.[] | "\(.context)\t\(.state)"'
```

A required check that never reports blocks every PR forever, silently. It shows
as "expected — waiting for status". Causes: the check name in the rule does not
match the name the tool reports, the tool is not configured for the repository
at all, or the workflow does not trigger on `pull_request`.

Never add a required check before confirming it has reported at least once.

**3. Is the branch out of date, where the rule demands strict?**

A strict required-status-check policy means the branch must be current with the
base before merging. Update the branch and let checks re-run.

**4. What does the forge say the actor may bypass?**

```bash
# GitHub rulesets expose this directly
gh api "repos/<org>/<repo>/rulesets/<id>" | jq '.current_user_can_bypass'
```

`always`, `pull_requests_only`, or `never`. If it says the actor can bypass and
the UI still refuses, prefer the CLI before concluding the ruleset is wrong.

## Reading the whole governance picture

Protection can live in more than one mechanism at once, and reading only one
gives a false answer — most often "this repository is unprotected" when it is
not. Ask for the rules **in effect**, which aggregates them:

```bash
gh api "repos/<org>/<repo>/rules/branches/<branch>"
```

Zero rules there means genuinely unprotected. A non-empty result names each
rule and which mechanism contributed it.

## What not to do

Do not widen bypass, delete a required check, or disable a rule to get a merge
through. Each turns a one-time blockage into a permanent hole, and the next
person reads the absence of protection as intentional. If a rule genuinely
cannot be satisfied, that is a decision for whoever owns the branch, recorded
where the next reader will find it.
