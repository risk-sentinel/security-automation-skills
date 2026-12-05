# Board memories

Every Risk Sentinel repository tracks its work on its own beads board, and `bd prime`
loads the board's memories at the start of each session. This directory is the record
of the memories every board shares.

## The model

A board carries three kinds of memory:

| Kind | Where it is recorded | Which boards |
|---|---|---|
| Org rules | `org.tsv` | every board |
| Type layers | `layers/<layer>.tsv` | boards of that kind of repository, per `repos.tsv` |
| Repository memories | that board only | one board |

The layers are:

- `app`: applications (sparc, sparc-horizon);
- `infra`: the deployment Terraform (sparc-iac);
- `platform`: shared images, pipelines and skills;
- `profile`: the compliance profiles and the repository that manages them;
- `evidence-emit`: every repository that emits evidence.

Any key that is not in these files is a repository memory, and belongs to that board
alone.

Each file has one rule per line, as `<key><TAB><text>`.

## Changing a rule

1. Change the text here, in a pull request.
2. Once it merges, sync every board that carries the rule: each repository in
   `repos.tsv` for an org rule, or each repository with that layer for a layer rule.

Never edit an org or layer key on a single board: the next sync rewrites it, and until
then that board disagrees with the rest. A refinement that applies to one repository
only becomes a repository memory on its board, keyed `<key>-<repo>`, and the shared
text stays as it is.

A new repository gets a line in `repos.tsv` with its layers before its first sync.

## Syncing a board

```bash
python3 scripts/sync_board_memories.py <repo> <path to that repository's clone>          # dry run
python3 scripts/sync_board_memories.py <repo> <path to that repository's clone> --apply  # write and push
```

The script pulls the board, adds the keys it lacks, rewrites the keys whose text
differs, and pushes. It never removes a memory, and never touches a repository
memory. Retiring a shared rule is done by hand on each board with `bd forget <key>`,
after removing it here.
