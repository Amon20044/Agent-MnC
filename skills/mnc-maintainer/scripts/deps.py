#!/usr/bin/env python3
"""Dependency maintainer check for Agent MNC (Security department).

Like a Dependabot pass you run before writing code: for each direct dependency it
finds the current, the newest your range allows, and the latest release, then
checks that the latest set fits together on paper:

  npm:    peerDependencies between the packages, engines.node, deprecated releases
  Python: Requires-Dist pins between the packages, Requires-Python

What it proves: the declared ranges are compatible. What it does not prove: that
the code runs. Only an install on a branch plus the test suite proves that.

Usage:
  deps.py check [--repo .] [--target latest|wanted] [--out FILE] [--json]
Reads package.json (+ package-lock.json) and requirements*.txt / pyproject.toml.
Talks only to registry.npmjs.org and pypi.org. Standard library only. Never installs.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

UA = {"User-Agent": "agent-mnc-maintainer/0.1"}


def get_json(url: str, accept: str = "application/json") -> dict | None:
    req = urllib.request.Request(url, headers={**UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:  # network errors are reported, not fatal
        print(f"  ! could not read {url}: {e}", file=sys.stderr)
        return None


# ---------------- versions ----------------

def parse_semver(v: str):
    m = re.match(r"^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:-([0-9A-Za-z.-]+))?", v.strip())
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0), m.group(4) or "")


def key(v):  # sort key; a prerelease sorts before its release
    return (v[0], v[1], v[2], 0 if v[3] else 1, v[3])


def _partial(s: str):
    s = s.strip().lstrip("=v")
    parts = s.split(".")
    nums = []
    for p in parts[:3]:
        if p in ("x", "X", "*", ""):
            break
        if not p.split("-")[0].isdigit():
            return None, 0
        nums.append(int(p.split("-")[0]))
    pre = s.split("-", 1)[1] if "-" in s and len(nums) == 3 else ""
    return (nums, pre), len(nums)


def comparators(rng: str) -> list[list[tuple[str, tuple]]] | None:
    """npm range -> list of AND-sets of (op, version). None when the range is not a semver range."""
    rng = rng.strip()
    if rng in ("", "*", "latest", "x"):
        return [[(">=", (0, 0, 0, ""))]]
    if re.match(r"^(file:|link:|git|github:|http|workspace:|npm:)", rng) or "/" in rng:
        return None
    out = []
    for part in rng.split("||"):
        part = re.sub(r"(>=|<=|>|<|=|\^|~)\s+", r"\1", part.strip())
        hy = re.match(r"^(\S+)\s+-\s+(\S+)$", part)
        sets = []
        if hy:
            (lo, _), n = _partial(hy.group(1))
            (hi, _), m = _partial(hy.group(2))
            sets.append((">=", tuple(lo + [0] * (3 - len(lo))) + ("",)))
            if m == 3:
                sets.append(("<=", tuple(hi) + ("",)))
            elif m > 0:
                up = hi[:]; up[-1] += 1
                sets.append(("<", tuple(up + [0] * (3 - len(up))) + ("",)))
            out.append(sets)
            continue
        for tok in part.split():
            op = re.match(r"^(>=|<=|>|<|=|\^|~)?(.*)$", tok)
            o, v = op.group(1) or "", op.group(2)
            parsed, n = _partial(v)
            if parsed is None:
                return None
            nums, pre = parsed
            full = tuple(nums + [0] * (3 - len(nums))) + (pre,)
            if o in (">", ">=", "<", "<="):
                if n < 3 and o in (">", "<="):  # >1.2 means >=1.3.0; <=1.2 means <1.3.0
                    up = nums[:] or [0]; up[-1] += 1
                    full = tuple(up + [0] * (3 - len(up))) + ("",)
                    o = ">=" if o == ">" else "<"
                sets.append((o, full))
            elif o == "^":
                sets.append((">=", full))
                if nums and nums[0] > 0 or n == 1:
                    sets.append(("<", (nums[0] + 1, 0, 0, "")))
                elif n >= 2 and nums[1] > 0 or n == 2:
                    sets.append(("<", (0, nums[1] + 1, 0, "")))
                else:
                    sets.append(("<", (0, 0, nums[2] + 1, "")))
            elif o == "~":
                sets.append((">=", full))
                sets.append(("<", (nums[0] + 1, 0, 0, "")) if n == 1 else ("<", (nums[0], nums[1] + 1, 0, "")))
            else:  # exact or x-range
                if n == 3:
                    sets.append(("=", full))
                elif n == 0:
                    sets.append((">=", (0, 0, 0, "")))
                else:
                    up = nums[:]; up[-1] += 1
                    sets.append((">=", full)); sets.append(("<", tuple(up + [0] * (3 - len(up))) + ("",)))
        out.append(sets or [(">=", (0, 0, 0, ""))])
    return out


def satisfies(version: str, rng: str) -> bool | None:
    v = parse_semver(version)
    cs = comparators(rng)
    if v is None or cs is None:
        return None
    for s in cs:
        ok = True
        for op, c in s:
            a, b = key(v), key(c)
            if not {"=": a == b, ">=": a >= b, ">": a > b, "<=": a <= b, "<": a < b}[op]:
                ok = False; break
        # npm rule: a prerelease only matches a comparator set that names the same major.minor.patch with a prerelease
        if ok and v[3] and not any(c[3] and c[:3] == v[:3] for _, c in s):
            ok = False
        if ok:
            return True
    return False


def max_satisfying(versions: list[str], rng: str) -> str | None:
    best = None
    for ver in versions:
        if satisfies(ver, rng) and (best is None or key(parse_semver(ver)) > key(parse_semver(best))):
            best = ver
    return best


# PEP 440, the common subset: release numbers and the usual operators.
def pyver(v: str):
    m = re.match(r"^\s*v?(\d+(?:\.\d+)*)((?:a|b|rc|\.dev|\.post)\d*)?", v)
    if not m:
        return None
    nums = tuple(int(x) for x in m.group(1).split("."))
    return nums + (0,) * (4 - len(nums)) if len(nums) < 4 else nums, bool(m.group(2) and not m.group(2).startswith(".post"))


def py_satisfies(version: str, spec: str) -> bool | None:
    pv = pyver(version)
    if pv is None:
        return None
    v = pv[0]
    for clause in [c.strip() for c in spec.split(",") if c.strip()]:
        m = re.match(r"^(~=|==|!=|>=|<=|>|<|===)\s*(.+)$", clause)
        if not m:
            return None
        op, target = m.groups()
        if target.endswith(".*"):
            pre = tuple(int(x) for x in target[:-2].split("."))
            match = v[:len(pre)] == pre
            if (op == "==" and not match) or (op == "!=" and match):
                return False
            continue
        tv = pyver(target)
        if tv is None:
            return None
        t = tv[0]
        if op == "~=":
            n = len(target.split("."))
            up = list(int(x) for x in target.split(".")[:n - 1]); up[-1] += 1
            upt = tuple(up) + (0,) * (4 - len(up))
            if not (v >= t and v < upt):
                return False
            continue
        if not {"==": v == t, "===": v == t, "!=": v != t, ">=": v >= t, "<=": v <= t, ">": v > t, "<": v < t}[op]:
            return False
    return True


# ---------------- npm ----------------

def npm_check(repo: Path, target: str) -> tuple[list[dict], list[dict]]:
    pkg = json.loads((repo / "package.json").read_text(encoding="utf-8"))
    lock = {}
    lp = repo / "package-lock.json"
    if lp.is_file():
        lock = json.loads(lp.read_text(encoding="utf-8")).get("packages", {})
    deps = {}
    for field in ("dependencies", "devDependencies", "optionalDependencies"):
        for name, rng in (pkg.get(field) or {}).items():
            deps[name] = (rng, field)
    rows, issues, meta = [], [], {}
    for name, (rng, field) in sorted(deps.items()):
        doc = get_json("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@"),
                       "application/vnd.npm.install-v1+json")
        if not doc:
            rows.append({"eco": "npm", "name": name, "range": rng, "error": "registry unreachable"}); continue
        versions = [v for v in doc.get("versions", {}) if parse_semver(v) and not parse_semver(v)[3]]
        current = (lock.get(f"node_modules/{name}") or {}).get("version")
        wanted = max_satisfying(versions, rng) if comparators(rng) else None
        latest = (doc.get("dist-tags") or {}).get("latest")
        pick = latest if target == "latest" else (wanted or latest)
        meta[name] = (doc["versions"].get(pick) or {}) if pick else {}
        rows.append({"eco": "npm", "name": name, "field": field, "range": rng, "current": current,
                     "wanted": wanted, "latest": latest, "target": pick,
                     "major_jump": bool(current and latest and parse_semver(current)[0] != parse_semver(latest)[0]),
                     "deprecated": meta[name].get("deprecated")})
    chosen = {r["name"]: r.get("target") for r in rows if r.get("target")}
    node = None
    if shutil.which("node"):
        node = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip().lstrip("v")
    project_engine = (pkg.get("engines") or {}).get("node")
    for name, m in meta.items():
        for peer, prng in (m.get("peerDependencies") or {}).items():
            optional = ((m.get("peerDependenciesMeta") or {}).get(peer) or {}).get("optional", False)
            have = chosen.get(peer) or (lock.get(f"node_modules/{peer}") or {}).get("version")
            if not have:
                if not optional:
                    issues.append({"severity": "medium", "eco": "npm", "what": f"{name}@{chosen[name]} needs peer {peer} {prng}, which is not a direct dependency"})
                continue
            ok = satisfies(have, prng)
            if ok is False:
                issues.append({"severity": "high", "eco": "npm", "what": f"{name}@{chosen[name]} wants {peer} {prng}, but the set has {peer}@{have}"})
            elif ok is None:
                issues.append({"severity": "low", "eco": "npm", "what": f"could not read the range '{prng}' that {name} sets for {peer}"})
        eng = (m.get("engines") or {}).get("node")
        if eng and node and satisfies(node, eng) is False:
            issues.append({"severity": "high", "eco": "npm", "what": f"{name}@{chosen[name]} needs Node {eng}; this machine has {node}"})
        if eng and project_engine:
            low = (comparators(project_engine) or [[]])[0]
            floor = next((c for op, c in low if op in (">=", "=")), None)
            if floor and satisfies("%d.%d.%d" % floor[:3], eng) is False:
                issues.append({"severity": "medium", "eco": "npm", "what": f"{name}@{chosen[name]} needs Node {eng}, but package.json allows Node {project_engine}"})
        if m.get("deprecated"):
            issues.append({"severity": "medium", "eco": "npm", "what": f"{name}@{chosen[name]} is deprecated: {str(m['deprecated'])[:120]}"})
    for r in rows:
        if r.get("major_jump"):
            issues.append({"severity": "low", "eco": "npm", "what": f"{r['name']} {r['current']} -> {r['latest']} is a major upgrade; read its changelog for breaking changes"})
    return rows, issues


# ---------------- Python ----------------

def py_requirements(repo: Path) -> dict[str, str]:
    reqs: dict[str, str] = {}
    def add(line: str):
        line = line.split("#")[0].split(";")[0].strip()
        if not line or line.startswith(("-", "git+", "http")):
            return
        m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)(\[[^\]]*\])?\s*(.*)$", line)
        if m:
            reqs[re.sub(r"[-_.]+", "-", m.group(1)).lower()] = m.group(3).strip()
    for f in sorted(repo.glob("requirements*.txt")):
        for line in f.read_text(encoding="utf-8").splitlines():
            add(line)
    pp = repo / "pyproject.toml"
    if pp.is_file():
        try:
            import tomllib
            data = tomllib.loads(pp.read_text(encoding="utf-8"))
            for line in (data.get("project") or {}).get("dependencies", []):
                add(line)
            for group in ((data.get("project") or {}).get("optional-dependencies") or {}).values():
                for line in group:
                    add(line)
        except ImportError:
            print("  ! Python 3.11+ is needed to read pyproject.toml", file=sys.stderr)
    return reqs


def py_check(repo: Path, target: str) -> tuple[list[dict], list[dict]]:
    reqs = py_requirements(repo)
    rows, issues, meta = [], [], {}
    for name, spec in sorted(reqs.items()):
        doc = get_json(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/json")
        if not doc:
            rows.append({"eco": "pypi", "name": name, "range": spec, "error": "registry unreachable"}); continue
        rels = [v for v, files in doc.get("releases", {}).items()
                if files and pyver(v) and not pyver(v)[1] and not all(f.get("yanked") for f in files)]
        rels.sort(key=lambda v: pyver(v)[0])
        wanted = next((v for v in reversed(rels) if not spec or py_satisfies(v, spec)), None)
        latest = doc["info"]["version"]
        pick = latest if target == "latest" else (wanted or latest)
        info = doc["info"] if pick == latest else (get_json(f"https://pypi.org/pypi/{urllib.parse.quote(name)}/{pick}/json") or {}).get("info", {})
        meta[name] = (pick, info)
        rows.append({"eco": "pypi", "name": name, "range": spec, "current": None, "wanted": wanted,
                     "latest": latest, "target": pick})
    chosen = {n: p for n, (p, _) in meta.items()}
    here = "%d.%d.%d" % sys.version_info[:3]
    for name, (pick, info) in meta.items():
        rp = info.get("requires_python")
        if rp and py_satisfies(here, rp) is False:
            issues.append({"severity": "high", "eco": "pypi", "what": f"{name}=={pick} needs Python {rp}; this machine has {here}"})
        for dep in info.get("requires_dist") or []:
            if "extra ==" in dep:
                continue
            m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*\(?([^;)]*)\)?", dep)
            if not m:
                continue
            dn = re.sub(r"[-_.]+", "-", m.group(1)).lower()
            spec = m.group(3).strip()
            if dn in chosen and spec:
                ok = py_satisfies(chosen[dn], spec)
                if ok is False:
                    issues.append({"severity": "high", "eco": "pypi", "what": f"{name}=={pick} needs {dn}{spec}, but the set has {dn}=={chosen[dn]}"})
    return rows, issues


# ---------------- report ----------------

NOTE = ("This check proves the declared version ranges fit together (peers, engines, Requires-Dist, "
        "Requires-Python). It does not prove the code runs: install the set on a branch, run "
        "`npm install` or `pip install` with the lockfile, then the full test suite. "
        "It reads only direct dependencies and the ranges their latest releases declare.")


def report(rows, issues, target) -> str:
    out = [f"# Dependency check (target: {target})", ""]
    out += ["| Package | Ecosystem | Range | Current | Allowed by range | Latest | Proposed |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        if r.get("error"):
            out.append(f"| {r['name']} | {r['eco']} | `{r['range']}` | - | - | - | {r['error']} |")
            continue
        out.append(f"| {r['name']} | {r['eco']} | `{r['range'] or '*'}` | {r.get('current') or '-'} | {r.get('wanted') or '-'} | {r.get('latest') or '-'} | {r.get('target') or '-'} |")
    out += ["", "## Compatibility", ""]
    order = {"high": 0, "medium": 1, "low": 2}
    if not issues:
        out.append("No conflicts found in the declared ranges.")
    for i in sorted(issues, key=lambda i: order[i["severity"]]):
        out.append(f"- **{i['severity']}** ({i['eco']}): {i['what']}")
    out += ["", "## What this proves", "", NOTE, ""]
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Latest versions and whether they fit together, before you write code.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--repo", default=".")
    c.add_argument("--target", choices=["latest", "wanted"], default="latest",
                   help="latest: newest release of each; wanted: newest your ranges allow")
    c.add_argument("--out", help="write the markdown report here too")
    c.add_argument("--json", action="store_true")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    rows, issues = [], []
    if (repo / "package.json").is_file():
        r, i = npm_check(repo, a.target); rows += r; issues += i
    if list(repo.glob("requirements*.txt")) or (repo / "pyproject.toml").is_file():
        r, i = py_check(repo, a.target); rows += r; issues += i
    if not rows:
        print("no package.json, requirements*.txt or pyproject.toml found")
        return 0
    if a.json:
        print(json.dumps({"packages": rows, "issues": issues, "note": NOTE}, indent=2))
    else:
        text = report(rows, issues, a.target)
        print(text)
        if a.out:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.out).write_text(text, encoding="utf-8")
    return 1 if any(i["severity"] == "high" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
