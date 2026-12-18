#!/usr/bin/env python3
"""A small, dependency-free code graph for Python and JS/TS repos.

  graph.py build <repo>             write <repo>/.mnc/graph.json
  graph.py impact <file> [--repo .] fan-in, fan-out, cycle, blast radius, decision
  graph.py cycles <repo>            list import cycles (strongly connected components)

Static parsing only: dynamic imports by computed string, reflection and DI
containers are not seen.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path

SKIP = {".git", "node_modules", ".venv", "venv", "env", "dist", "build", "out", ".next", "__pycache__",
        ".mnc", "coverage", "target", "vendor", ".tox"}
JS_EXT = [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"]
JS_RX = re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(\s*|require\s*\(\s*|export\s[^'"]*?from\s*|import\s+)['"]([^'"]+)['"]""")


def files(root: Path):
    for p in root.rglob("*"):
        if p.is_file() and not any(part in SKIP for part in p.relative_to(root).parts):
            if p.suffix == ".py" or p.suffix in JS_EXT:
                yield p


def py_module_index(root: Path, pyfiles):
    idx = {}
    for f in pyfiles:
        rel = f.relative_to(root).with_suffix("")
        parts = list(rel.parts)
        if parts[-1] == "__init__":
            parts = parts[:-1]
        for start in range(len(parts)):  # allow src/ layouts: index every suffix
            name = ".".join(parts[start:])
            if name:
                idx.setdefault(name, f)
    return idx


def py_imports(f: Path, root: Path, idx):
    try:
        tree = ast.parse(f.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return set()
    rel = f.relative_to(root).with_suffix("")
    pkg = list(rel.parts[:-1]) if rel.name != "__init__" else list(rel.parts[:-1])
    out = set()
    for node in ast.walk(tree):
        names = []
        if isinstance(node, ast.Import):
            names = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                up = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                base = ".".join(up + ([base] if base else []))
            names = [base] + [f"{base}.{a.name}" if base else a.name for a in node.names]
        for n in names:
            while n:
                if n in idx and idx[n] != f:
                    out.add(idx[n])
                    break
                n = n.rpartition(".")[0]
    return out


def js_resolve(f: Path, spec: str):
    if not spec.startswith("."):
        return None
    base = (f.parent / spec)
    cands = [base] + [base.with_name(base.name + e) for e in JS_EXT] + [base / ("index" + e) for e in JS_EXT]
    if base.suffix in (".js", ".jsx", ".mjs"):  # TS files imported with .js extension
        cands += [base.with_suffix(e) for e in (".ts", ".tsx", ".mts")]
    for c in cands:
        if c.is_file():
            return c.resolve()
    return None


def build(root: Path) -> dict:
    root = root.resolve()
    all_files = list(files(root))
    pyfiles = [f for f in all_files if f.suffix == ".py"]
    idx = py_module_index(root, pyfiles)
    edges = defaultdict(set)
    for f in all_files:
        if f.suffix == ".py":
            deps = py_imports(f, root, idx)
        else:
            text = f.read_text(encoding="utf-8", errors="replace")
            deps = {d for d in (js_resolve(f, m.group(1)) for m in JS_RX.finditer(text)) if d}
        for d in deps:
            edges[f.relative_to(root).as_posix()].add(Path(d).relative_to(root).as_posix())
    nodes = sorted(f.relative_to(root).as_posix() for f in all_files)
    return {"root": str(root), "nodes": nodes, "edges": {k: sorted(v) for k, v in sorted(edges.items())}}


def sccs(graph: dict):
    adj = {n: graph["edges"].get(n, []) for n in graph["nodes"]}
    index, low, on, stack, out, counter = {}, {}, set(), [], [], [0]
    for start in adj:
        if start in index:
            continue
        work = [(start, iter(adj[start]))]
        index[start] = low[start] = counter[0]; counter[0] += 1
        stack.append(start); on.add(start)
        while work:
            v, it = work[-1]
            nxt = next(it, None)
            if nxt is not None:
                if nxt not in index:
                    index[nxt] = low[nxt] = counter[0]; counter[0] += 1
                    stack.append(nxt); on.add(nxt)
                    work.append((nxt, iter(adj.get(nxt, []))))
                elif nxt in on:
                    low[v] = min(low[v], index[nxt])
                continue
            work.pop()
            if work:
                low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                comp = []
                while True:
                    w = stack.pop(); on.discard(w); comp.append(w)
                    if w == v:
                        break
                if len(comp) > 1 or v in adj.get(v, []):
                    out.append(sorted(comp))
    return out


def impact(graph: dict, target: str) -> dict:
    rev = defaultdict(set)
    for a, bs in graph["edges"].items():
        for b in bs:
            rev[b].add(a)
    if target not in graph["nodes"]:
        raise SystemExit(f"not in graph: {target} (paths are relative to {graph['root']}; run build first)")
    seen, q = set(), deque([target])
    while q:
        for p in rev[q.popleft()]:
            if p not in seen:
                seen.add(p); q.append(p)
    seen.discard(target)
    cyc = next((c for c in sccs(graph) if target in c), None)
    fan_in = len(rev[target])
    public = any(part in ("api", "public", "sdk") for part in Path(target).parts) or Path(target).stem in ("index", "__init__")
    if cyc:
        decision = "break the cycle first, or wrap with an adapter"
    elif fan_in >= 5 or public:
        decision = "add an adapter or extension point; keep the old interface"
    else:
        decision = "edit in place"
    return {"file": target, "fan_in": fan_in, "fan_out": len(graph["edges"].get(target, [])),
            "in_cycle": cyc or [], "maybe_public": public, "blast_radius": sorted(seen), "decision": decision}


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("repo", nargs="?", default=".")
    i = sub.add_parser("impact"); i.add_argument("file"); i.add_argument("--repo", default=".")
    c = sub.add_parser("cycles"); c.add_argument("repo", nargs="?", default=".")
    a = ap.parse_args()
    repo = Path(getattr(a, "repo", ".")).resolve()
    out = repo / ".mnc" / "graph.json"
    if a.cmd == "build":
        g = build(repo)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(g, indent=1), encoding="utf-8")
        print(f"graph: {len(g['nodes'])} files, {sum(len(v) for v in g['edges'].values())} links -> {out}")
        return 0
    g = json.loads(out.read_text(encoding="utf-8")) if out.is_file() else build(repo)
    if a.cmd == "cycles":
        cs = sccs(g)
        print(f"{len(cs)} cycle(s)")
        for comp in cs:
            print("  " + " <-> ".join(comp))
        return 0
    target = Path(a.file)
    rel = (target.resolve().relative_to(repo) if target.is_absolute() or target.exists() else target).as_posix()
    r = impact(g, rel)
    print(json.dumps(r, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
