#!/usr/bin/env python3
"""Checks every skill folder, departments.json and the rendered rules files."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_NAME, MAX_DESC = 64, 1024
errors = []


def frontmatter(md: Path) -> dict:
    lines = md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "---":
        errors.append(f"{md}: no frontmatter"); return {}
    out = {}
    for line in lines[1:]:
        if line == "---":
            return out
        k, _, v = line.partition(":")
        v = v.strip()
        if v.startswith("'") and v.endswith("'"):
            v = v[1:-1].replace("''", "'")
        out[k.strip()] = v
    errors.append(f"{md}: frontmatter not closed"); return out


deps = json.loads((ROOT / "departments.json").read_text(encoding="utf-8"))
listed = [s for d in deps["departments"] for s in d["skills"]]
if len(listed) != len(set(listed)):
    errors.append("departments.json lists a skill twice")
folders = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
if sorted(listed) != folders:
    errors.append(f"skills folders and departments.json differ: {sorted(set(folders) ^ set(listed))}")

for name in folders:
    d = ROOT / "skills" / name
    md = d / "SKILL.md"
    if not md.is_file():
        errors.append(f"{name}: missing SKILL.md"); continue
    fm = frontmatter(md)
    if fm.get("name") != name:
        errors.append(f"{name}: frontmatter name '{fm.get('name')}' must match the folder")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > MAX_NAME:
        errors.append(f"{name}: name must be lowercase-hyphen and at most {MAX_NAME} characters")
    desc = fm.get("description", "")
    if not desc or len(desc) > MAX_DESC:
        errors.append(f"{name}: description must be 1..{MAX_DESC} characters (is {len(desc)})")
    if "Use " not in desc and "use " not in desc:
        errors.append(f"{name}: description should say when to use it")
    if not (d / "agents" / "openai.yaml").is_file():
        errors.append(f"{name}: missing agents/openai.yaml")
    body = md.read_text(encoding="utf-8")
    if "mnc event" not in body:
        errors.append(f"{name}: no 'mnc event' line, so its work never reaches the event log")
    if len(body.splitlines()) > 200:
        errors.append(f"{name}: over 200 lines; weaker models follow short skills better")
    for ref in re.findall(r"`(mnc-[a-z0-9-]+)`", body):
        if ref not in folders:
            errors.append(f"{name}: mentions unknown skill {ref}")
    if not (ROOT / "assets" / "skills" / f"{name}.png").is_file():
        errors.append(f"{name}: missing icon assets/skills/{name}.png")

sys.path.insert(0, str(ROOT / "scripts"))
import render_rules  # noqa: E402
want = render_rules.rendered()
for f in ("AGENTS.md", "GEMINI.md", "CLAUDE.md"):
    if (ROOT / f).read_text(encoding="utf-8") != want:
        errors.append(f"{f} is out of date: run scripts/render_rules.py")
for ref in re.findall(r"`(mnc-[a-z0-9-]+)`", want):
    if ref not in folders:
        errors.append(f"rules/core.md mentions unknown skill {ref}")

if errors:
    print("\n".join("FAIL " + e for e in errors)); sys.exit(1)
print(f"ok: {len(folders)} skills in {len(deps['departments'])} departments")
