# Contributing

## The bar

A skill here has to be **true of environments other than the one it came from**,
and it has to earn its length. Two rules do most of the work:

**Write the principle, then the example.** State the universal rule first, then
show a concrete instance. A skill that only shows one stack's syntax is a
snippet; a skill that states why leaves the reader able to adapt it.

**Prefer the failure to the happy path.** The valuable content is what goes
wrong and is not obvious — the check that passes while assessing nothing, the
setting whose absence looks like success. Anyone can write the happy path from
the vendor documentation.

## Portability

Because these are meant to be adopted, they must not carry their origin:

- no organization, repository, image or environment names
- no absolute paths, no agent-tool-specific install directories in the workflow
  content (fine in install instructions)
- no dated incidents, no person names — say *what* went wrong, not *when* or *to
  whom*
- no tool-specific mechanism names in the workflow body; describe the capability
- no account identifiers, ARNs, registry URIs, internal hostnames or resource ids
- no marketing adjectives

## Structure

```
skills/<skill-name>/
├── SKILL.md              # under 500 lines
└── references/           # loaded on demand
    └── <topic>.md
```

Frontmatter:

```yaml
---
name: skill-name          # matches the directory name
description: >-
  What it does. Use when <scenario>, <scenario>, or <scenario>.
  Also triggers on "<phrase>", "<phrase>".
compatibility: Tools or runtimes required, if any
license: Apache-2.0
metadata:
  type: workflow
---
```

The `description` is what decides whether the skill activates. Include both what
it does and when to reach for it, plus phrases a person would actually type.
Agents under-trigger, so be direct about the trigger conditions.

**Progressive disclosure:** content needed on every run stays in `SKILL.md`;
content needed only in specific conditions moves to `references/` behind a
"read this when…" pointer. **Gotchas always stay in `SKILL.md`** — they have to
be seen before the problem hits, not after.

## Cross-references

Refer to another skill by name, not by path. If two skills overlap, give each
one clear ownership and have the other defer — duplicated guidance drifts, and
the stale copy is the one someone will follow.

## Working on the board

Work on this repository is tracked on a [beads](https://github.com/gastownhall/beads)
board (`bd`). The board is stored in this repository's `refs/dolt/data` ref,
alongside the code, so it travels with every clone and needs no server. Each card
holds the plan and decisions for one piece of work; the board's memories hold the
working agreements.

### Set up, once per clone

1. **Install `bd` 1.3.2** from the upstream
   [release](https://github.com/gastownhall/beads/releases/tag/v1.3.2), checking it
   against the release's `checksums.txt`. Use the same version as the rest of the
   team: the board is a database, and a different version can read or write it
   differently.

   ```sh
   cd "$(mktemp -d)"                                   # an empty directory
   v=1.3.2
   os=$(uname -s | tr '[:upper:]' '[:lower:]')        # darwin or linux
   arch=$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')
   f="beads_${v}_${os}_${arch}.tar.gz"
   base="https://github.com/gastownhall/beads/releases/download/v${v}"
   curl -fsSLO "$base/$f" && curl -fsSLO "$base/checksums.txt"
   grep " $f\$" checksums.txt | shasum -a 256 -c -    # must print "OK" (or: sha256sum -c -)
   tar -xzf "$f"
   mkdir -p ~/.local/bin && install -m 0755 bd ~/.local/bin/bd
   bd version                                          # bd version 1.3.2 ...
   ```

   `~/.local/bin` must be on your `PATH`.

2. **Fetch the board** from inside the clone: `bd bootstrap`. It finds the board in
   `refs/dolt/data` and sets the clone up to pull and push it. It never deletes
   existing data, and that cuts both ways: if the clone already has a local
   database, it reports "Database already exists … Nothing to do." and fetches
   nothing (see step 4).
3. **Set your role**: `git config beads.role maintainer` if you can push to this
   repository, or `git config beads.role contributor` if you work from a fork.
4. **Check it worked**: `bd list --all` lists cards, closed ones included. Use
   this rather than `bd ready`, which is empty on a healthy board whenever every
   open card is claimed or blocked. If `bd list --all` is empty, the clone has a
   local database that was never connected to the board. Move it aside and fetch
   again: `mv .beads/embeddeddolt .beads/embeddeddolt.aside && bd bootstrap`.

A coding agent picks the board up by itself: the session-start hook in
`.claude/settings.json` runs `bd prime`. If `bd` is not installed the hook does
nothing, silently, and the agent starts without the board, so install `bd` first.

### Reading the board

| To see | Run |
|---|---|
| What is ready to work on (open, nothing blocking it) | `bd ready` |
| Every open card | `bd list` |
| Closed cards too | `bd list --all` |
| One card in full: plan, notes, dependencies | `bd show <id>` |
| Cards matching some text | `bd search "<text>"` |
| An overview with counts | `bd status` |
| What blocks what | `bd graph --all`, or `bd graph <id>` for one card |
| A card's history | `bd history <id>` |
| The working agreements | `bd memories`, or `bd memories <keyword>` |
| The workflow and agreements in one page | `bd prime` |
| A short list of common commands | `bd human` |

There is no web view; the board is read with `bd`. To look at it in another tool,
`bd export` writes it to a JSONL file.

**A card made from a GitHub issue keeps the issue's URL in its `external_ref`
field, not in its text**, so `bd search "#12"` does not find it. Filter on the
field instead:

```sh
bd list --all --json | jq -r '.[] | select(.external_ref|tostring|endswith("/issues/12")) | .id + "  " + .title'
```

### Changing the board

- Run `bd dolt pull` before you claim, update or close a card, and `bd dolt push`
  after. Two people editing without pulling make the next push conflict.
- A GitHub issue does not become a card by itself. When you file one, create its
  card in the same step: `bd create --external-ref <issue URL> --validate`.
- A card's description needs these sections, or `--validate` refuses it (check a
  draft with `bd create --dry-run --validate ...`):

  | Type | Sections |
  |---|---|
  | task, feature | `## Acceptance Criteria`, `## Plan`, `## Test Plan` |
  | bug | `## Steps to Reproduce`, `## Acceptance Criteria`, `## Plan`, `## Test Plan` |
  | epic | `## Success Criteria` (or `## Acceptance Criteria`) |
  | story | `## Acceptance Criteria` |
  | decision | `## Decision`, `## Rationale`, `## Alternatives Considered` |
  | spike | `## Goal`, `## Findings` |
  | milestone, chore | none required |

  A longer plan, and the decisions made on it, go in the card's design field:
  `bd update <id> --design-file <file>`.
- Write every card except a chore from the template in the
  [`work-card`](skills/work-card) skill; it carries the sections above. When you
  claim one, also create its gate, a separate step:
  `bd gate create --type=human --blocks <id> --reason="AC verification required: independent review of every criterion before close"`.
  The gate blocks `bd close` until an independent review of the card's acceptance
  criteria passes and resolves it ([`acceptance-gate`](skills/acceptance-gate)).
  Chores get no gate.
- When the issue closes, and the card's gate is resolved, close its card:
  `bd close <id> --reason "<what was done>"`.
- Memories shared by every board are not edited here; see
  [`board-memories/README.md`](board-memories/README.md).

## Before opening a pull request

- `SKILL.md` is under 500 lines
- `name` matches the directory
- the description names at least two trigger scenarios
- nothing in the portability list above appears in the content
- every reference file is reachable from a pointer in `SKILL.md`
- the skill was actually used for the task it describes, or is derived from work
  that was

State in the pull request what the skill is based on. A skill derived from real
work is worth more than one derived from documentation, and reviewers should be
able to tell which they are reading.

## Corrections

If a skill asserts something untrue of your environment, open an issue with what
you observed. A confident wrong instruction is worse than a missing one — it
gets followed.
