#!/usr/bin/env python3
"""Check that a from-scratch module could be lifted out into its own library.

Usage:
  isolation.py MODULE_DIR [--app-package NAME]... [--allow NAME]...

Fails (exit 1) when a file in MODULE_DIR:
  - imports a relative path that leaves MODULE_DIR (../ in JS/TS, beyond the top
    package in Python), or
  - imports one of the app's own packages (--app-package, repeat it), or
  - is missing its README.md, or the module has no test file.

Checks Python (.py: import and from-import, read with ast) and JS/TS
(.js .jsx .ts .tsx .mjs .cjs: import ... from, import(), require(), export ... from).
Other languages are listed as not checked. Third-party imports are allowed: list
them as dependencies in the module's README. Standard library only.
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

JS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
JS_IMPORT = re.compile(r"""(?:import\s[^'"]*?from\s*|import\s*\(\s*|require\s*\(\s*|export\s[^'"]*?from\s*|import\s+)['"]([^'"]+)['"]""")
SKIP = {"node_modules", "__pycache__", ".git", "dist", "build", ".venv"}


def files(root: Path):
    for p in sorted(root.rglob("*")):
        if p.is_file() and not (set(p.relative_to(root).parts) & SKIP):
            yield p


def py_imports(p: Path, root: Path) -> list[tuple[int, str, bool]]:
    """(line, module, escapes) for each import in a Python file."""
    try:
        tree = ast.parse(p.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError as e:
        return [(e.lineno or 0, f"<syntax error: {e.msg}>", False)]
    depth_in_module = len(p.parent.relative_to(root).parts)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out += [(n.lineno, a.name, False) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            if n.level:
                # level 1 is this folder; each extra level goes up one folder
                escapes = n.level - 1 > depth_in_module
                out.append((n.lineno, "." * n.level + (n.module or ""), escapes))
            else:
                out.append((n.lineno, n.module or "", False))
    return out


def js_imports(p: Path, root: Path) -> list[tuple[int, str, bool]]:
    out = []
    for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        for spec in JS_IMPORT.findall(line):
            escapes = False
            if spec.startswith("."):
                target = (p.parent / spec).resolve()
                escapes = root.resolve() not in (target, *target.parents)
            out.append((i, spec, escapes))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("module")
    ap.add_argument("--app-package", action="append", default=[], help="the app's own top-level package or path alias")
    ap.add_argument("--allow", action="append", default=[], help="an import that is fine even though it matches")
    a = ap.parse_args(argv)
    root = Path(a.module)
    if not root.is_dir():
        sys.exit(f"isolation: {root} is not a folder")
    problems, unchecked, has_test = [], [], False
    for p in files(root):
        rel = p.relative_to(root).as_posix()
        if re.search(r"(^|/)(tests?|__tests__)/|(_test|\.test|\.spec|test_)[^/]*$", rel):
            has_test = True
        if p.suffix == ".py":
            imps = py_imports(p, root)
        elif p.suffix in JS:
            imps = js_imports(p, root)
        else:
            if p.suffix in {".go", ".rs", ".java", ".kt", ".cs", ".swift", ".rb", ".php"}:
                unchecked.append(rel)
            continue
        for line, mod, escapes in imps:
            if mod in a.allow:
                continue
            if escapes:
                problems.append(f"{rel}:{line} imports '{mod}', which is outside the module")
            top = mod.lstrip("@").split("/")[0].split(".")[0] if not mod.startswith(".") else ""
            if top and any(mod == ap_ or mod.startswith(ap_ + ".") or mod.startswith(ap_ + "/") or top == ap_
                           for ap_ in a.app_package):
                problems.append(f"{rel}:{line} imports the app's own '{mod}'")
    if not (root / "README.md").is_file():
        problems.append("README.md is missing: say what the module does, its public API and its dependencies")
    if not has_test:
        problems.append("no test file found (tests/, __tests__/, *_test.*, *.test.*, *.spec.*, test_*)")
    for u in unchecked:
        print(f"  - not checked (language not supported): {u}")
    if problems:
        print(f"FAIL {root}: not ready to become a library")
        for pr in problems:
            print(f"  x {pr}")
        return 1
    print(f"PASS {root}: imports stay inside the module or go to declared packages; README and tests present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
