#!/usr/bin/env python3
"""Run every repo check in one go: skill format, rules render, unit tests, shell syntax.
Run from anywhere: python3 scripts/validate.py"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
steps = [
    ("skills and rules", [sys.executable, str(ROOT / "tests" / "check_skills.py")]),
    ("unit tests", [sys.executable, "-m", "unittest", "discover", "-s", str(ROOT / "tests")]),
]
if shutil.which("bash") and sys.platform != "win32":
    for f in ("install.sh", "uninstall.sh", "tests/test_install.sh"):
        steps.append((f"bash -n {f}", ["bash", "-n", str(ROOT / f)]))
if shutil.which("node"):
    for f in sorted(ROOT.glob("skills/*/templates/**/*.js")) + sorted(ROOT.glob("skills/*/templates/**/*.mjs")):
        steps.append((f"node --check {f.relative_to(ROOT)}", ["node", "--check", str(f)]))

failed = 0
for label, cmd in steps:
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    ok = r.returncode == 0
    print(("PASS " if ok else "FAIL ") + label)
    if not ok:
        failed += 1
        print((r.stdout + r.stderr).strip()[-2000:])
sys.exit(1 if failed else 0)
