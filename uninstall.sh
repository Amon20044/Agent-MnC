#!/usr/bin/env bash
# Removes what install.sh added. Keeps your ledger, lockfile, vendored tools and
# backups unless you pass --purge. A skill you edited after install is kept.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
mnc_home="${MNC_HOME:-${HOME}/.mnc}"
codex_home="${CODEX_HOME:-${HOME}/.codex}"
begin="<!-- BEGIN agent-mnc -->"
end="<!-- END agent-mnc -->"
purge=0
[ "${1:-}" = "--purge" ] && purge=1

for root in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
  [ -d "$root" ] || continue
  for dir in "$here"/skills/*/; do
    name="$(basename "$dir")"
    dest="$root/$name"
    [ -e "$dest" ] || continue
    if diff -rq "$dir" "$dest" >/dev/null 2>&1; then
      rm -rf "$dest"; echo "  - $dest"
    else
      echo "  kept $dest (changed since install)"
    fi
  done
done

for file in "$HOME/.gemini/GEMINI.md" "$HOME/.config/opencode/AGENTS.md" "$HOME/.claude/CLAUDE.md" "$codex_home/AGENTS.md"; do
  [ -e "$file" ] || continue
  grep -qF "$begin" "$file" || continue
  tmp="$(mktemp)"
  awk -v BINMODE=3 -v b="$begin" -v e="$end" '{l=$0; sub(/\r$/,"",l)} l==b{skip=1;next} l==e{skip=0;next} !skip' "$file" > "$tmp"
  cat "$tmp" > "$file"; rm -f "$tmp"
  echo "  - rules block from $file"
done

if [ -L "$HOME/.local/bin/mnc" ] && [ "$(readlink "$HOME/.local/bin/mnc")" = "$mnc_home/bin/mnc" ]; then
  rm -f "$HOME/.local/bin/mnc"; echo "  - ~/.local/bin/mnc"
fi

if [ "$purge" = 1 ]; then
  # Remove links that point into the vendor folder, then the whole folder.
  for root in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    [ -d "$root" ] || continue
    for l in "$root"/*; do
      if [ -L "$l" ]; then
        case "$(readlink "$l")" in "$mnc_home"/vendor/*) rm -f "$l"; echo "  - $l" ;; esac
      fi
    done
  done
  rm -rf "$mnc_home"; echo "  - $mnc_home (purged: ledger, lockfile and vendored tools removed)"
else
  rm -rf "$mnc_home/bin" "$mnc_home/tools" "$mnc_home/departments.json"
  echo "  kept $mnc_home ledger, lockfile and vendored tools (use --purge to remove them)"
fi
echo "Done."
