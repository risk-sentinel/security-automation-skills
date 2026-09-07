#!/usr/bin/env python3
"""Assert skills.sh.json and skills/ describe the same set.

The manifest is how installers see this repository. A skill missing from it is
invisible to anyone installing; an entry with no skill behind it installs
nothing and reports success, which is the worse of the two.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main() -> int:
    manifest_path = ROOT / "skills.sh.json"
    if not manifest_path.is_file():
        print("no skills.sh.json — nothing to check")
        return 0

    listed = {s["name"] for s in json.loads(manifest_path.read_text()).get("skills", [])}
    on_disk = {d.name for d in (ROOT / "skills").iterdir() if d.is_dir()}

    if not on_disk:
        print("ERROR: no skills on disk; refusing to report agreement")
        return 1

    problems = []
    if on_disk - listed:
        problems.append(f"on disk but absent from skills.sh.json: {sorted(on_disk - listed)}")
    if listed - on_disk:
        problems.append(f"in skills.sh.json but absent from disk: {sorted(listed - on_disk)}")
    for p in problems:
        print(f"ERROR: {p}")
    if problems:
        return 1

    print(f"manifest and disk agree on {len(on_disk)} skill(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
