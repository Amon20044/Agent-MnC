#!/usr/bin/env bash
# Tests install.sh and uninstall.sh in a throwaway home.
# Usage: bash tests/test_install.sh [REPO_ROOT]
# Checks: every skill lands, the mnc command runs, the rules block is written once and the
# user's own lines stay, a different pre-existing skill is backed up, a second run changes
# nothing, and uninstall removes what install added but keeps the ledger.
set -u
REPO=$(cd "${1:-$(dirname "$0")/..}" && pwd)
T=$(mktemp -d 2>/dev/null || mktemp -d -t mnc)
trap 'rm -rf "$T"' EXIT
pass=0; fail=0
ok()  { echo "PASS  $1"; pass=$((pass+1)); }
bad() { echo "FAIL  $1"; fail=$((fail+1)); }
check() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }
snap() { (cd "$1" && find . -path ./work -prune -o -type f -print | LC_ALL=C sort | while read -r f; do
  printf '%s %s\n' "$f" "$(cksum < "$f")"; done); }

H="$T/home"; mkdir -p "$H/.gemini" "$H/.config/opencode" "$H/.claude/skills/mnc-scout"
printf 'my own gemini line\n' > "$H/.gemini/GEMINI.md"
printf 'old copy\n' > "$H/.claude/skills/mnc-scout/SKILL.md"
n=$(ls -d "$REPO"/skills/*/ | wc -l | tr -d ' ')

HOME="$H" bash "$REPO/install.sh" --target gemini,opencode,claude > "$T/out1" 2>&1
check "install exits 0" '[ $? -eq 0 ] || { cat "$T/out1"; false; }'
check "$n skills in ~/.agents/skills" '[ "$(ls -d "$H"/.agents/skills/mnc-*/ | wc -l | tr -d " ")" = "$n" ]'
check "$n skills in ~/.claude/skills" '[ "$(ls -d "$H"/.claude/skills/mnc-*/ | wc -l | tr -d " ")" = "$n" ]'
check "old mnc-scout backed up" 'ls "$H"/.claude/skills-backup/*/mnc-scout/SKILL.md >/dev/null 2>&1'
check "user line kept in GEMINI.md" 'grep -qx "my own gemini line" "$H/.gemini/GEMINI.md"'
for f in "$H/.gemini/GEMINI.md" "$H/.config/opencode/AGENTS.md" "$H/.claude/CLAUDE.md"; do
  check "one rules block in ${f#$H/}" '[ "$(grep -c "BEGIN agent-mnc" "$f")" = 1 ]'
done
check "mnc doctor runs" 'HOME="$H" "$H/.mnc/bin/mnc" doctor > /dev/null'

before=$(snap "$H")
HOME="$H" bash "$REPO/install.sh" --target gemini,opencode,claude > "$T/out2" 2>&1
check "second install exits 0" '[ $? -eq 0 ]'
check "second install changes nothing" '[ "$before" = "$(snap "$H")" ] || { diff <(echo "$before") <(snap "$H") | head; false; }'

HOME="$H" bash "$REPO/install.sh" --dry-run --target gemini > /dev/null 2>&1
check "dry run changes nothing" '[ "$before" = "$(snap "$H")" ]'

printf '{"action":"use"}\n' > "$H/.mnc/ledger.jsonl"
HOME="$H" bash "$REPO/uninstall.sh" > "$T/out3" 2>&1
check "uninstall exits 0" '[ $? -eq 0 ]'
check "skills removed" '! ls -d "$H"/.agents/skills/mnc-*/ >/dev/null 2>&1'
check "rules block removed" '! grep -q "agent-mnc" "$H/.gemini/GEMINI.md"'
check "user line still there" 'grep -qx "my own gemini line" "$H/.gemini/GEMINI.md"'
check "ledger kept without --purge" '[ -f "$H/.mnc/ledger.jsonl" ]'
HOME="$H" bash "$REPO/uninstall.sh" --purge > /dev/null 2>&1
check "purge removes ~/.mnc" '[ ! -e "$H/.mnc" ]'

echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
