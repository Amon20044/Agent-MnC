#!/usr/bin/env python3
"""Compare widely adopted libraries before writing code from scratch.

Usage:
  libs.py search npm|crates "WHAT YOU NEED" [--limit 8] [--out FILE] [--json]
  libs.py info npm|pypi|crates|go NAME... [--out FILE] [--json]

search  asks the registry's own search (npm, crates.io) and sorts by adoption.
info    compares packages you already have in mind. PyPI and Go have no public
        search API, so find candidates in their docs or a web search, then run info.

Each row shows: latest version, date of the last release, adoption numbers the
registry gives (npm: monthly downloads and dependents, crates: all-time and recent
downloads, PyPI: last-month downloads from pypistats.org when reachable), license
and repository. Go's proxy gives version and date only.

What the numbers mean: downloads count every install, including installs pulled in
by other packages and CI, so a small helper can outrank the library you want.
Read them with the dependents, the last release date and the license.
Standard library only. Never installs anything.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request

UA = "agent-mnc-libs/0.1 (+https://github.com/Amon20044/Agent-MnC)"


def get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())
    except Exception:
        return None


def row(name, version="", released="", adoption="", license_="", repo="", note=""):
    return {"name": name, "version": version, "released": (released or "")[:10],
            "adoption": adoption, "license": license_ or "unknown", "repo": repo or "", "note": note}


def npm_rows(objs: list) -> list[dict]:
    out = []
    for o in objs:
        p = o.get("package", {})
        dl = (o.get("downloads") or {}).get("monthly")
        dep = o.get("dependents")
        adoption = f"{dl:,}/month" if isinstance(dl, int) else "unknown"
        if dep not in (None, ""):
            adoption += f", {dep} dependents"
        links = p.get("links") or {}
        out.append(row(p.get("name", "?"), p.get("version", ""), p.get("date", ""), adoption,
                       p.get("license", ""), links.get("repository") or links.get("homepage", "")))
        out[-1]["_dl"] = dl if isinstance(dl, int) else -1
    out.sort(key=lambda r: r["_dl"], reverse=True)
    return out


def crate_rows(crates: list, with_license: bool = True) -> list[dict]:
    out = []
    for c in crates:
        lic = ""
        ver = c.get("max_stable_version") or c.get("newest_version") or ""
        if with_license and ver:
            v = get_json(f"https://crates.io/api/v1/crates/{c['name']}/{ver}")
            lic = ((v or {}).get("version") or {}).get("license", "")
        out.append(row(c["name"], ver, c.get("updated_at", ""),
                       f"{c.get('downloads', 0):,} total, {c.get('recent_downloads') or 0:,} last 90 days",
                       lic, c.get("repository") or ""))
        out[-1]["_dl"] = c.get("recent_downloads") or 0
    out.sort(key=lambda r: r["_dl"], reverse=True)
    return out


def search(eco: str, text: str, limit: int) -> list[dict]:
    q = urllib.parse.quote(text)
    if eco == "npm":
        d = get_json(f"https://registry.npmjs.org/-/v1/search?text={q}&size={limit}")
        if d is None:
            sys.exit("libs: npm registry unreachable")
        return npm_rows(d.get("objects", []))
    if eco == "crates":
        d = get_json(f"https://crates.io/api/v1/crates?q={q}&per_page={limit}&sort=downloads")
        if d is None:
            sys.exit("libs: crates.io unreachable")
        return crate_rows(d.get("crates", []))
    sys.exit(f"libs: {eco} has no public search API. Find candidates in its docs, then run: libs.py info {eco} NAME...")


def info(eco: str, names: list[str]) -> list[dict]:
    out = []
    for n in names:
        if eco == "npm":
            d = get_json(f"https://registry.npmjs.org/-/v1/search?text={urllib.parse.quote(n)}&size=5")
            exact = [o for o in (d or {}).get("objects", []) if o.get("package", {}).get("name") == n]
            out += npm_rows(exact) if exact else [row(n, note="not found or registry unreachable")]
        elif eco == "crates":
            d = get_json(f"https://crates.io/api/v1/crates/{n}")
            out += crate_rows([d["crate"]]) if d and "crate" in d else [row(n, note="not found or unreachable")]
        elif eco == "pypi":
            d = get_json(f"https://pypi.org/pypi/{n}/json")
            if not d:
                out.append(row(n, note="not found or unreachable"))
                continue
            i = d["info"]
            files = d.get("urls") or []
            released = files[0].get("upload_time_iso_8601", "") if files else ""
            s = get_json(f"https://pypistats.org/api/packages/{n.lower()}/recent")
            dl = ((s or {}).get("data") or {}).get("last_month")
            lic = i.get("license_expression") or (i.get("license") or "")[:40]
            if not lic:
                lic = next((c.split("::")[-1].strip() for c in i.get("classifiers", []) if c.startswith("License ::")), "")
            urls = i.get("project_urls") or {}
            out.append(row(i["name"], i.get("version", ""), released,
                           f"{dl:,}/month" if isinstance(dl, int) else "unknown (pypistats.org unreachable)",
                           lic, urls.get("Source") or urls.get("Repository") or urls.get("Homepage", "")))
        elif eco == "go":
            d = get_json(f"https://proxy.golang.org/{n.lower()}/@latest")
            out.append(row(n, (d or {}).get("Version", ""), (d or {}).get("Time", ""),
                           "not published by the Go proxy", "", ((d or {}).get("Origin") or {}).get("URL", ""),
                           "" if d else "not found or unreachable"))
        else:
            sys.exit(f"libs: unknown ecosystem '{eco}'")
    return out


def table(eco: str, rows: list[dict], heading: str) -> str:
    lines = [f"## {heading}", "", f"Ecosystem: {eco}. Read live from the registry.", "",
             "| Package | Version | Last release | Adoption | License | Repository | Note |",
             "|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['name']} | {r['version']} | {r['released']} | {r['adoption']} | {r['license']} | {r['repo']} | {r['note']} |")
    lines += ["", "Downloads include installs pulled in by other packages and CI. Weigh them with dependents,",
              "the last release date, open issues and the license before you pick."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("eco"); s.add_argument("text"); s.add_argument("--limit", type=int, default=8)
    i = sub.add_parser("info"); i.add_argument("eco"); i.add_argument("names", nargs="+")
    for p in (s, i):
        p.add_argument("--out"); p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "search":
        rows, head = search(a.eco, a.text, a.limit), f"Candidates for: {a.text}"
    else:
        rows, head = info(a.eco, a.names), "Compared: " + ", ".join(a.names)
    for r in rows:
        r.pop("_dl", None)
    text = json.dumps(rows, indent=2) if a.json else table(a.eco, rows, head)
    if a.out:
        with open(a.out, "a", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"appended to {a.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
