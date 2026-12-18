#!/usr/bin/env bash
# Installs Agent MNC: 54 skills, the mnc command and the rules block.
# Safe to run twice: a second run changes nothing. Anything that differs is
# backed up first, and the rules go in one marked block that is replaced on
# re-run. No sudo. Nothing is sent anywhere.
#
#   ./install.sh                         ask which agents to set up (or use the ones found)
#   ./install.sh --target gemini,claude  skip the question
#   ./install.sh --dry-run               only print what would change
#
# The backup and marked-block approach is adapted from 101-percent-of-astra-6.3 (MIT).
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
mnc_home="${MNC_HOME:-${HOME}/.mnc}"
codex_home="${CODEX_HOME:-${HOME}/.codex}"
stamp="$(date +%Y%m%d-%H%M%S)-$$"
begin="<!-- BEGIN agent-mnc -->"
end="<!-- END agent-mnc -->"
targets=""
dry=0

while [ $# -gt 0 ]; do
  case "$1" in
    --target) targets="$2"; shift 2 ;;
    --target=*) targets="${1#*=}"; shift ;;
    --dry-run) dry=1; shift ;;
    -h|--help) sed -n '2,11p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

run() { if [ "$dry" = 1 ]; then echo "  (dry run) $*"; else "$@"; fi; }

detect() {
  found=""
  { command -v gemini >/dev/null 2>&1 || [ -d "$HOME/.gemini" ]; } && found="$found,gemini"
  { command -v opencode >/dev/null 2>&1 || [ -d "$HOME/.config/opencode" ]; } && found="$found,opencode"
  { command -v claude >/dev/null 2>&1 || [ -d "$HOME/.claude" ]; } && found="$found,claude"
  { command -v codex >/dev/null 2>&1 || [ -d "$codex_home" ]; } && found="$found,codex"
  [ -d "$HOME/.gemini/antigravity" ] && found="$found,antigravity"
  echo "${found#,}"
}

if [ -z "$targets" ]; then
  found="$(detect)"
  if [ -t 0 ] && [ "$dry" = 0 ]; then
    echo "Agents found: ${found:-none}"
    printf "Set up which agents? [%s] (comma list of gemini,opencode,claude,codex,antigravity): " "${found:-gemini}"
    read -r answer || answer=""
    targets="${answer:-${found:-gemini}}"
  else
    targets="${found:-gemini}"
  fi
fi
echo "Targets: $targets"
has() { case ",$targets," in *",$1,"*) return 0 ;; *) return 1 ;; esac; }

copy_skills() {
  local dest_root="$1"
  echo "Skills -> $dest_root"
  run mkdir -p "$dest_root"
  for dir in "$here"/skills/*/; do
    name="$(basename "$dir")"
    dest="$dest_root/$name"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      if diff -rq "$dir" "$dest" >/dev/null 2>&1; then
        echo "  = $name"
        continue
      fi
      # Backups go outside the skills folder, so no agent loads two skills with one name.
      bk="$(dirname "$dest_root")/skills-backup/$stamp"
      run mkdir -p "$bk"
      run mv "$dest" "$bk/$name"
      echo "  backed up old $name -> $bk/$name"
    fi
    run cp -R "$dir" "$dest"
    echo "  + $name"
  done
}

write_block() {
  local file="$1"
  echo "Rules -> $file"
  run mkdir -p "$(dirname "$file")"
  local tmp
  tmp="$(mktemp)"
  if [ -e "$file" ]; then
    # Drop an old block from a previous run, keep everything else.
    awk -v BINMODE=3 -v b="$begin" -v e="$end" '{l=$0; sub(/\r$/,"",l)} l==b{skip=1;next} l==e{skip=0;next} !skip' "$file" > "$tmp"
    awk -v BINMODE=3 '{ l = $0; sub(/\r$/, "", l); eol = ($0 ~ /\r$/) ? "\r\n" : "\n" }
      l ~ /^[ \t]*$/ { buf = buf $0 "\n"; next }
      { printf "%s%s\n", buf, $0; buf = ""; last = eol; any = 1 }
      END { if (any) printf "%s", last }' "$tmp" > "$tmp.trim"
    cat "$tmp.trim" > "$tmp"
    rm -f "$tmp.trim"
    [ -s "$tmp" ] && echo >> "$tmp"
  fi
  { echo "$begin"; cat "$here/rules/core.md"; echo "$end"; } >> "$tmp"
  if [ -e "$file" ] && cmp -s "$tmp" "$file"; then
    echo "  = already up to date"
  else
    if [ -e "$file" ]; then
      run cp "$file" "$file.bak-agent-mnc-$stamp"
      echo "  backed up your file -> $file.bak-agent-mnc-$stamp"
    fi
    if [ "$dry" = 0 ]; then cat "$tmp" > "$file"; fi  # write through, so a symlink stays a symlink
    echo "  rules block written (your own lines are kept)"
  fi
  rm -f "$tmp"
}

# 1. Skills. ~/.agents/skills is read by Gemini CLI, OpenCode, Codex and Antigravity.
copy_skills "$HOME/.agents/skills"
if has claude; then copy_skills "$HOME/.claude/skills"; fi

# 2. The mnc command, departments, tool guide. Your ledger, lockfile and vendored tools are never touched.
echo "mnc -> $mnc_home"
run mkdir -p "$mnc_home/bin" "$mnc_home/vendor" "$mnc_home/tools"
run cp "$here/bin/mnc.py" "$mnc_home/bin/mnc.py"
run cp "$here/departments.json" "$mnc_home/departments.json"
run cp "$here/tools/guide.md" "$here/tools/versions.json" "$mnc_home/tools/"
if [ "$dry" = 0 ]; then
  printf '#!/usr/bin/env sh\nexec python3 "%s/bin/mnc.py" "$@"\n' "$mnc_home" > "$mnc_home/bin/mnc"
  chmod +x "$mnc_home/bin/mnc" "$mnc_home/bin/mnc.py"
fi
run mkdir -p "$HOME/.local/bin"
if [ ! -e "$HOME/.local/bin/mnc" ] || [ -L "$HOME/.local/bin/mnc" ]; then
  run ln -sfn "$mnc_home/bin/mnc" "$HOME/.local/bin/mnc"
  echo "  + ~/.local/bin/mnc"
else
  echo "  ! ~/.local/bin/mnc exists and is not ours; use $mnc_home/bin/mnc"
fi
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "  note: add ~/.local/bin to your PATH to type 'mnc'" ;; esac

# 3. Rules block in each agent's context file.
if has gemini; then write_block "$HOME/.gemini/GEMINI.md"; fi
if has opencode; then write_block "$HOME/.config/opencode/AGENTS.md"; fi
if has claude; then write_block "$HOME/.claude/CLAUDE.md"; fi
if has codex; then write_block "$codex_home/AGENTS.md"; fi
if has antigravity; then echo "Antigravity: skills installed in ~/.agents/skills. Add the rules from rules/core.md to your Antigravity rules if you want routing."; fi

command -v python3 >/dev/null 2>&1 || echo "Warning: python3 not found. The mnc command and skill scripts need Python 3.9+."

echo
echo "Done. Start your agent in a project and say: run this task as MNC"
echo "Check the install with: mnc doctor"
