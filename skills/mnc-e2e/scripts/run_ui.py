#!/usr/bin/env python3
"""Run every ego lite journey script in a folder and write .mnc/evidence/ui.md.

Usage: run_ui.py [tests/ui] [--timeout 300] [--out .mnc/evidence/ui.md]
Each *.mjs is piped to `ego-browser nodejs`. A journey passes only if it prints
"MNC-UI PASS <name>"; FAIL, an error exit, a timeout or no result line all fail it.
Exit 0 when all pass, 1 when any fails, 2 when ego-browser is missing.
ego lite runs on macOS and Windows; there is no Linux build yet.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

LINE = re.compile(r"^MNC-UI (PASS|FAIL) (\S+)(?::\s*(.*))?$")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?", default="tests/ui")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", default=".mnc/evidence/ui.md")
    a = ap.parse_args()
    exe = shutil.which("ego-browser")
    if not exe:
        print("ego-browser not found. ego lite runs on macOS and Windows. With the user's yes:")
        print("  npx skills add citrolabs/ego-lite   (the first browser task walks through the app install)")
        return 2
    scripts = sorted(Path(a.folder).glob("*.mjs"))
    if not scripts:
        print(f"no .mjs journeys in {a.folder}")
        return 1
    results = []
    for f in scripts:
        print(f"running {f} ...", flush=True)
        try:
            with f.open("rb") as stdin:
                r = subprocess.run([exe, "nodejs"], stdin=stdin, capture_output=True, text=True, timeout=a.timeout)
            out, code = r.stdout + r.stderr, r.returncode
        except subprocess.TimeoutExpired:
            results.append((f.stem, "FAIL", f"timed out after {a.timeout} s")); continue
        hits = [LINE.match(l.strip()) for l in out.splitlines()]
        hits = [h for h in hits if h]
        if not hits:
            tail = " ".join(out.strip().splitlines()[-2:])[:200]
            results.append((f.stem, "FAIL", f"no MNC-UI result line (exit {code}) {tail}".strip()))
        else:
            for h in hits:
                status = h.group(1) if code == 0 or h.group(1) == "FAIL" else "FAIL"
                reason = h.group(3) or ("" if code == 0 else f"exit {code}")
                results.append((h.group(2), status, reason))
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        commit = ""
    failed = [r for r in results if r[1] == "FAIL"]
    lines = [f"# UI journeys (ego lite)", "", f"- Date: {dt.datetime.now().astimezone().isoformat(timespec='seconds')}",
             f"- Commit: {commit or 'unknown'}", f"- Result: {len(results) - len(failed)} passed, {len(failed)} failed", "",
             "| Journey | Result | Note |", "|---|---|---|"]
    lines += [f"| {n} | {s} | {why} |" for n, s, why in results]
    text = "\n".join(lines) + "\n"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text, encoding="utf-8")
    print(text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
