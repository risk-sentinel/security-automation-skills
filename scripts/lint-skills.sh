#!/usr/bin/env bash
# Validate every skill in skills/ against the spec and this repo's portability bar.
#
# The first assertion is that any skill was found at all. A linter that examines
# nothing and exits zero is the exact failure these skills are written about, and
# it would be embarrassing to ship it here.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

fail=0
checked=0
note() { printf '  %-8s %s\n' "$1" "$2"; }

# Content that must not appear in a skill's workflow text. Each entry is
# "pattern|why". Install instructions legitimately mention agent paths, so the
# README and CONTRIBUTING are not scanned.
PATTERNS=(
  '/Users/|absolute home path'
  '/home/[a-z]|absolute home path'
  'SKILL_DIR|SKILLS_HOME|environment variable for self-location'
  'On 20[0-9][0-9]-|dated incident'
  'comprehensive|marketing adjective'
  'robust|marketing adjective'
  'enterprise-grade|marketing adjective'
)

# nullglob, so an empty skills/ yields NO iterations rather than the literal
# pattern. Without it the loop runs once on a directory that does not exist and
# reports one skill checked -- which would defeat the zero-skills guard below,
# the one assertion this script exists to make.
shopt -s nullglob
for dir in skills/*/; do
  name="$(basename "$dir")"
  skill="$dir/SKILL.md"
  checked=$((checked + 1))
  echo "== $name"

  if [ ! -f "$skill" ]; then
    note FAIL "no SKILL.md"; fail=1; continue
  fi

  lines=$(wc -l < "$skill" | tr -d ' ')
  if [ "$lines" -ge 500 ]; then
    note FAIL "SKILL.md is $lines lines (limit 500) — move detail to references/"; fail=1
  else
    note ok "$lines lines"
  fi

  declared=$(awk -F': *' '/^name:/{print $2; exit}' "$skill")
  if [ "$declared" != "$name" ]; then
    note FAIL "frontmatter name '$declared' does not match directory '$name'"; fail=1
  else
    note ok "name matches directory"
  fi

  if ! grep -qi 'use when' "$skill"; then
    note FAIL "description has no 'Use when' trigger guidance"; fail=1
  else
    note ok "description names trigger scenarios"
  fi

  if ! grep -q '^license:' "$skill"; then
    note FAIL "no license field"; fail=1
  fi

  for entry in "${PATTERNS[@]}"; do
    pat="${entry%%|*}"; why="${entry#*|}"
    if grep -rqiE "$pat" "$dir"; then
      note FAIL "$why — matched /$pat/"
      grep -rniE "$pat" "$dir" | head -3 | sed 's/^/           /'
      fail=1
    fi
  done

  # Every reference file must be reachable from SKILL.md, or it is dead weight
  # nobody will ever be told to read.
  if [ -d "$dir/references" ]; then
    for ref in "$dir"references/*.md; do
      base="$(basename "$ref")"
      grep -q "$base" "$skill" || { note FAIL "references/$base is never pointed to from SKILL.md"; fail=1; }
    done
    note ok "reference files are all reachable"
  fi
done

echo
if [ "$checked" -eq 0 ]; then
  echo "ERROR: no skills found under skills/ — this lint asserted nothing."
  echo "A linter that examines nothing and passes is the failure mode this"
  echo "repository is about. Failing deliberately."
  exit 1
fi

if python3 scripts/check-manifest.py; then
  note ok "manifest matches skills/"
else
  note FAIL "skills.sh.json does not match skills/"; fail=1
fi

echo "skills checked: $checked"
[ "$fail" -eq 0 ] && echo "OK — every skill matches the spec and the portability bar." || echo "ERROR: see failures above."
exit "$fail"
