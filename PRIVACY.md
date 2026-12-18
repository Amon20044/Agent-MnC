# Privacy

Agent MNC keeps everything on your machine.

## What it stores

| File | What is in it | Where |
|---|---|---|
| `~/.mnc/ledger.jsonl` | One line per search, vet, install, use, removal or authored skill: time, department, tool name, source URL, commit, result, and the agent and model names if you set `MNC_AGENT` and `MNC_MODEL` | your home folder |
| `~/.mnc/registry.lock.json` | The tools you installed per department, pinned to a commit, with a hash of their files | your home folder |
| `~/.mnc/vendor/` | The installed tools themselves | your home folder |
| `.mnc/` in each project | Memory notes, evidence files, the event log and the mode | that project; `.gitignore` it if you do not want it committed |

No code, prompts, file contents or secrets are written to the ledger.

## What leaves your machine

Nothing is sent anywhere by Agent MNC itself. There is no telemetry and no shared ledger in v0.1.

Some skill scripts read public registries when you or your agent run them, and only then:

- `mnc-scout` searches the MCP Registry (`registry.modelcontextprotocol.io`) and GitHub's public search with the words of your search.
- `mnc-maintainer` asks `registry.npmjs.org` and `pypi.org` about the names of your direct dependencies.
- `mnc vendor add` clones the repository you approved.

Your agent (Gemini CLI, OpenCode, Claude Code, Codex, Antigravity) sends your conversation to its model provider as it always does. That is between you and that provider.

## Sharing usage counts later

A shared count of which tools people install, per department, may come in a later version. If it does, it will be off by default, ask you before it is turned on, send only tool names and counts, and be described here before it ships.

## Removing it

`bash uninstall.sh --purge` (or `.\uninstall.ps1 -Purge`) deletes `~/.mnc`, including the ledger. Delete a project's `.mnc/` folder by hand.
