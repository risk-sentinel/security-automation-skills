# Setting up branch protection that does not backfire

## Establish the baseline first

Copy an existing protected repository rather than inventing settings, so the
estate stays consistent and a reviewer can diff one against another.

```bash
# read a known-good repository's rules and reuse the shape
gh api "repos/<org>/<known-good-repo>/rulesets" | jq -r '.[0].id'
gh api "repos/<org>/<known-good-repo>/rulesets/<id>"
```

## The ordering trap

**Do not require a status check that cannot yet report.** A rule accepts any
check name as a string. Requiring one that never arrives blocks every pull
request forever, on a check nobody can make appear.

This bites hardest on a repository whose default branch is still empty or
nearly so: language detection, code scanning and static-analysis tooling all
key off the default branch, so they report nothing until real code lands there.
Requiring them first means the very change that would fix it cannot merge.

Order that works:

1. Land the code on the default branch.
2. Let each scanner run once and observe the exact name it reports.
3. Add those names as required checks.

Add a check name only after seeing it report.

## Bypass: choose deliberately

Two modes, and the difference matters:

- **always** — the actor bypasses everywhere, including pushing directly to the
  protected branch.
- **pull request only** — the actor may bypass rules when merging a pull
  request, but a direct push is refused.

If the requirement is "nobody commits directly to the default branch", the
second is the only one that delivers it. It still allows an owner to merge their
own pull request, which matters where one person authors most changes and
self-approval is impossible.

The cost is that some web UIs will not render the bypass-merge button under that
mode; the CLI honours it. That is a UI limitation, not a reason to widen the
bypass.

## Verify what is in effect, not what you set

```bash
gh api "repos/<org>/<repo>/rules/branches/<default-branch>"
```

Then open a pull request and confirm it is blocked for the reason you expect.
A protection rule nobody has tested is a claim.
