#!/usr/bin/env python3
"""Fetch live llms.txt files for the languages, frameworks and libraries a repo uses.

llms.txt (https://llmstxt.org) is a markdown file a docs site serves at /llms.txt:
an H1 title, a short summary and lists of links to pages written for models.
Some sites also serve /llms-full.txt with the whole docs in one file.

Usage:
  llms.py detect [--repo .]                  list direct dependencies as targets
  llms.py fetch TARGET... [--full] [--repo .] fetch and cache, update the index
  llms.py list [--repo .]                    show what is cached
  llms.py find SLUG WORD [--repo .]           print the links in a cached file that match WORD

TARGET is a docs URL (https://nodejs.org), npm:PKG, pypi:PKG or crates:NAME.
A package target is resolved to its homepage or documentation URL first.

Saved under .mnc/docs/<slug>/ with .mnc/docs/index.md (URL, UTC time, bytes, sha256).
Not every project publishes llms.txt. When none is found the script says so and
you fall back to the versioned docs (mnc-docs-version). It never invents a file.
Standard library only. Talks to the docs sites you name and to the npm, PyPI and
crates.io registries when you pass a package target.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = "agent-mnc-llms/0.1 (+https://github.com/Amon20044/Agent-MnC)"
MAX_BYTES = 4_000_000
TIMEOUT = 15


def get(url: str, accept: str = "*/*") -> tuple[int, str, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = r.read(MAX_BYTES + 1)
            return r.status, r.headers.get("Content-Type", ""), body
    except urllib.error.HTTPError as e:
        return e.code, "", b""
    except Exception as e:  # network refused, DNS, TLS, timeout
        return 0, str(e), b""


def looks_like_llms(ctype: str, body: bytes) -> bool:
    """llms.txt is markdown that starts with an H1. HTML (a soft 404) is rejected."""
    if not body or len(body) > MAX_BYTES:
        return False
    if "html" in ctype.lower():
        return False
    text = body.decode("utf-8", "replace").lstrip("\ufeff")
    first = next((l for l in text.splitlines() if l.strip()), "")
    return first.startswith("# ") and "<html" not in text[:500].lower()


def candidates(base: str, full: bool) -> list[str]:
    u = urllib.parse.urlsplit(base if "://" in base else "https://" + base)
    origin = f"{u.scheme}://{u.netloc}"
    path = u.path.rstrip("/")
    names = ["llms-full.txt"] if full else ["llms.txt"]
    out = []
    for n in names:
        if path:
            out.append(f"{origin}{path}/{n}")
        out += [f"{origin}/{n}", f"{origin}/docs/{n}"]
    seen, uniq = set(), []
    for c in out:
        if c not in seen:
            seen.add(c)
            uniq.append(c)
    return uniq


def resolve(target: str) -> tuple[str, list[str]]:
    """Return (slug, list of base URLs to try)."""
    if target.startswith(("http://", "https://")):
        host = urllib.parse.urlsplit(target).netloc
        return slugify(host + urllib.parse.urlsplit(target).path), [target]
    eco, _, name = target.partition(":")
    bases: list[str] = []
    if eco == "npm":
        st, _, b = get(f"https://registry.npmjs.org/{urllib.parse.quote(name, safe='@')}/latest", "application/json")
        if st == 200:
            meta = json.loads(b)
            bases = [meta.get("homepage") or ""]
    elif eco == "pypi":
        st, _, b = get(f"https://pypi.org/pypi/{name}/json", "application/json")
        if st == 200:
            info = json.loads(b)["info"]
            urls = info.get("project_urls") or {}
            for k in ("Documentation", "documentation", "Docs", "Homepage", "homepage", "Home"):
                if urls.get(k):
                    bases.append(urls[k])
            bases.append(info.get("home_page") or "")
    elif eco == "crates":
        st, _, b = get(f"https://crates.io/api/v1/crates/{name}", "application/json")
        if st == 200:
            c = json.loads(b)["crate"]
            bases = [c.get("documentation") or "", c.get("homepage") or ""]
    else:
        sys.exit(f"llms: unknown target '{target}'. Use a URL, npm:PKG, pypi:PKG or crates:NAME")
    bases = [b.split("#")[0] for b in bases if b and not b.startswith("git")]
    # a GitHub repo page has no llms.txt of its own: try the repo's raw file instead
    out = []
    for b in bases:
        m = re.match(r"https?://github\.com/([^/]+)/([^/#?]+)", b)
        out.append(f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2).removesuffix('.git')}/HEAD" if m else b)
    return slugify(f"{eco}-{name}"), out


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:80] or "docs"


def docs_dir(repo: str) -> Path:
    return Path(repo) / ".mnc" / "docs"


def write_index(root: Path, row: dict) -> None:
    idx = root / "index.json"
    rows = json.loads(idx.read_text()) if idx.is_file() else []
    rows = [r for r in rows if not (r["slug"] == row["slug"] and r["file"] == row["file"])] + [row]
    idx.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    md = ["# Cached llms.txt files", "", "Fetched live. Re-fetch before relying on anything older than a week.", "",
          "| Slug | File | Source | Fetched (UTC) | Bytes | sha256 |", "|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: r["slug"]):
        md.append(f"| {r['slug']} | {r['file']} | {r['url']} | {r['fetched']} | {r['bytes']} | `{r['sha256'][:16]}` |")
    (root / "index.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def cmd_fetch(a) -> int:
    root = docs_dir(a.repo)
    missing = 0
    for t in a.targets:
        slug, bases = resolve(t)
        if not bases:
            print(f"MISS {t}: no homepage or docs URL in the registry")
            missing += 1
            continue
        hit = None
        tried = []
        for b in bases:
            for url in candidates(b, a.full):
                st, ctype, body = get(url, "text/plain, text/markdown;q=0.9, */*;q=0.1")
                tried.append(f"{url} ({st if st else 'unreachable'})")
                if st == 200 and looks_like_llms(ctype, body):
                    hit = (url, body)
                    break
            if hit:
                break
        if not hit:
            print(f"MISS {t}: no llms file at {', '.join(tried)}")
            missing += 1
            continue
        url, body = hit
        d = root / slug
        d.mkdir(parents=True, exist_ok=True)
        name = "llms-full.txt" if a.full else "llms.txt"
        (d / name).write_bytes(body)
        row = {"slug": slug, "file": name, "url": url, "bytes": len(body),
               "fetched": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
               "sha256": hashlib.sha256(body).hexdigest(), "target": t}
        write_index(root, row)
        print(f"OK   {t}: {url} ({len(body)} bytes) -> .mnc/docs/{slug}/{name}")
    return 1 if missing and missing == len(a.targets) else 0


def cmd_detect(a) -> int:
    repo = Path(a.repo)
    out: list[str] = []
    pj = repo / "package.json"
    if pj.is_file():
        d = json.loads(pj.read_text(encoding="utf-8"))
        for k in ("dependencies", "devDependencies", "peerDependencies"):
            out += [f"npm:{n}" for n in (d.get(k) or {})]
    for req in sorted(repo.glob("requirements*.txt")):
        for line in req.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", line)
            if m and not line.strip().startswith(("#", "-")):
                out.append(f"pypi:{m.group(1).lower()}")
    pp = repo / "pyproject.toml"
    if pp.is_file():
        txt = pp.read_text(encoding="utf-8")
        blk = re.search(r"(?ms)^dependencies\s*=\s*\[(.*?)\]", txt)
        if blk:
            out += [f"pypi:{m.lower()}" for m in re.findall(r"[\"']([A-Za-z0-9][A-Za-z0-9._-]*)", blk.group(1))]
    ct = repo / "Cargo.toml"
    if ct.is_file():
        blk = re.search(r"(?ms)^\[dependencies\](.*?)(^\[|\Z)", ct.read_text(encoding="utf-8"))
        if blk:
            out += [f"crates:{m}" for m in re.findall(r"(?m)^([A-Za-z0-9_-]+)\s*=", blk.group(1))]
    gm = repo / "go.mod"
    if gm.is_file():
        print("note: Go modules have no registry docs URL; pass the module's docs site as a URL", file=sys.stderr)
    seen = []
    for t in out:
        if t not in seen:
            seen.append(t)
    print("\n".join(seen) if seen else "no dependency manifests found")
    return 0


def cmd_list(a) -> int:
    idx = docs_dir(a.repo) / "index.md"
    print(idx.read_text() if idx.is_file() else "nothing cached yet; run llms.py fetch")
    return 0


def cmd_find(a) -> int:
    d = docs_dir(a.repo) / a.slug
    files = [p for p in (d / "llms.txt", d / "llms-full.txt") if p.is_file()]
    if not files:
        sys.exit(f"llms: nothing cached for '{a.slug}'")
    word = a.word.lower()
    hits = 0
    for p in files:
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if word in line.lower() and ("](" in line or line.startswith("#")):
                print(line.strip())
                hits += 1
    if not hits:
        print(f"no lines mention '{a.word}'")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("detect"); p.add_argument("--repo", default="."); p.set_defaults(fn=cmd_detect)
    p = sub.add_parser("fetch"); p.add_argument("targets", nargs="+"); p.add_argument("--full", action="store_true")
    p.add_argument("--repo", default="."); p.set_defaults(fn=cmd_fetch)
    p = sub.add_parser("list"); p.add_argument("--repo", default="."); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("find"); p.add_argument("slug"); p.add_argument("word"); p.add_argument("--repo", default=".")
    p.set_defaults(fn=cmd_find)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
