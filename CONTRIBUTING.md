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
