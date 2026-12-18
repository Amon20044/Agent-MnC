#!/usr/bin/env python3
"""Search for candidate tools. It only lists; it never downloads or installs.

  search.py "<need>" --source mcp      official MCP Registry (registry.modelcontextprotocol.io)
  search.py "<need>" --source github   GitHub repos tagged as agent skills, MCP servers or Gemini CLI extensions
  search.py "<need>" --source all

For agent skills on skills.sh, run:  npx skills find <need>
Set GITHUB_TOKEN to raise GitHub's search rate limit.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "agent-mnc-scout", "Accept": "application/json"}


def get(url: str, headers: dict | None = None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def mcp(q: str, limit: int):
    url = "https://registry.modelcontextprotocol.io/v0/servers?" + urllib.parse.urlencode({"search": q, "limit": limit})
    data = get(url)
    rows = []
    for item in data.get("servers", []):
        s = item.get("server", item)
        meta = item.get("_meta", {}).get("io.modelcontextprotocol.registry/official", {})
        if meta.get("isLatest") is False:
            continue
        rows.append({
            "kind": "mcp",
            "name": s.get("name", ""),
            "about": (s.get("description") or "")[:100],
            "source": (s.get("repository") or {}).get("url") or s.get("websiteUrl", ""),
            "updated": (meta.get("updatedAt") or "")[:10],
            "remote_only": bool(s.get("remotes")) and not s.get("packages"),
        })
    return rows


def github(q: str, limit: int):
    headers = {}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    rows = []
    for topic in ("agent-skills", "mcp-server", "gemini-cli-extension", "claude-code-plugin"):
        query = f"{q} topic:{topic}"
        url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode(
            {"q": query, "sort": "stars", "order": "desc", "per_page": limit})
        try:
            data = get(url, headers)
        except Exception as e:  # rate limit, network, or a proxy: fall back to the gh CLI
            if not shutil.which("gh"):
                print(f"  github search for topic {topic} failed: {e}", file=sys.stderr)
                continue
            r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", f"q={query}",
                                "-f", "sort=stars", "-f", f"per_page={limit}"], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"  github search for topic {topic} failed: {r.stderr.strip()[:120]}", file=sys.stderr)
                continue
            data = json.loads(r.stdout)
        for r in data.get("items", []):
            rows.append({
                "kind": topic,
                "name": r["full_name"],
                "about": (r.get("description") or "")[:100],
                "source": r["html_url"],
                "updated": (r.get("pushed_at") or "")[:10],
                "stars": r.get("stargazers_count", 0),
                "license": (r.get("license") or {}).get("spdx_id") or "none",
                "archived": r.get("archived", False),
            })
    seen, out = set(), []
    for r in sorted(rows, key=lambda x: -x.get("stars", 0)):
        if r["name"] not in seen and not r.get("archived"):
            seen.add(r["name"]); out.append(r)
    return out[:limit * 2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("need")
    ap.add_argument("--source", choices=["mcp", "github", "all"], default="all")
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rows = []
    if a.source in ("mcp", "all"):
        try:
            rows += mcp(a.need, a.limit)
        except Exception as e:
            print(f"MCP Registry search failed: {e}", file=sys.stderr)
    if a.source in ("github", "all"):
        rows += github(a.need, a.limit)
    if a.json:
        print(json.dumps(rows, indent=2))
        return 0
    if not rows:
        print("no candidates found; try other words, or: npx skills find " + a.need)
        return 0
    for r in rows:
        extra = f"  stars {r['stars']}  license {r['license']}" if "stars" in r else ""
        print(f"[{r['kind']}] {r['name']}  (updated {r['updated'] or '?'}){extra}")
        if r["about"]:
            print(f"    {r['about']}")
        print(f"    {r['source']}")
    print("\nNext: pick one, then run mnc-vet on it. Nothing was installed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
