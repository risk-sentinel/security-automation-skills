#!/usr/bin/env python3
"""Bring one Risk Sentinel beads board up to the org rules and its type layers.

The rules of record live in board-memories/: org.tsv (every board), layers/<layer>.tsv
(by kind of repository) and repos.tsv (which layers each repository gets). Each row is
<key><TAB><text>.

For the given repository the script pulls the board, then adds every listed key the
board lacks and rewrites every listed key whose text differs. It never removes a
memory, and it never touches a key that is not in these files: those are the
repository's own memories.

Dry run by default: prints what would change. With --apply it writes the changes and
pushes the board.

Usage: sync_board_memories.py <repo> <board dir> [--apply]
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent / "board-memories"


def rows(path):
    out = []
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        key, sep, text = line.partition("\t")
        if not sep or not key or not text:
            sys.exit(f"{path.name}:{n}: expected <key><TAB><text>")
        out.append((key, text))
    return out


def layers_for(repo):
    for key, text in rows(ROOT / "repos.tsv"):
        if key == repo:
            return [layer for layer in text.split(",") if layer]
    sys.exit(f"{repo} is not listed in board-memories/repos.tsv")


class Board:
    """The beads board in one repository's clone."""

    def __init__(self, path):
        self.path = path

    def bd(self, *a):
        r = subprocess.run(["bd", *a], cwd=self.path, capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"bd {a[0]} failed: {r.stderr.strip()[:300]}")
        return r.stdout

    def memories(self):
        current = json.loads(self.bd("memories", "--json") or "{}")
        if isinstance(current, list):
            current = {m.get("key"): m.get("content") or m.get("value") for m in current}
        return current


def wanted_for(layers):
    wanted = rows(ROOT / "org.tsv")
    for layer in layers:
        wanted += rows(ROOT / "layers" / f"{layer}.tsv")
    keys = [k for k, _ in wanted]
    dupes = sorted({k for k in keys if keys.count(k) > 1})
    if dupes:
        sys.exit(f"keys listed more than once: {', '.join(dupes)}")
    return wanted


def changes_needed(wanted, current):
    return [(k, t, "add" if k not in current else "update")
            for k, t in wanted if current.get(k) != t]


def outcome(changes, apply):
    if not changes:
        return "in sync"
    if apply:
        return "applied and pushed"
    return "would change"


def main():
    args = [a for a in sys.argv[1:] if a != "--apply"]
    if len(args) != 2:
        sys.exit(__doc__)
    repo, path = args
    apply = "--apply" in sys.argv

    layers = layers_for(repo)
    wanted = wanted_for(layers)
    board = Board(path)
    board.bd("dolt", "pull")
    changes = changes_needed(wanted, board.memories())
    for k, _, what in changes:
        print(f"{what}: {k}")
    if apply and changes:
        for k, t, _ in changes:
            board.bd("remember", t, "--key", k)
        board.bd("dolt", "push")
    print(f"{repo} (org + {', '.join(layers) or 'no layers'}): {len(changes)} {outcome(changes, apply)}")


if __name__ == "__main__":
    main()
