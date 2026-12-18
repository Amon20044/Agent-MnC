#!/usr/bin/env python3
"""Render rules/core.md into AGENTS.md, GEMINI.md and CLAUDE.md, so every agent reads the same rules.
Run after editing rules/core.md. tests/check_skills.py fails if they drift."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = "<!-- Generated from rules/core.md by scripts/render_rules.py. Edit that file, not this one. -->\n\n"


def rendered() -> str:
    return HEADER + (ROOT / "rules" / "core.md").read_text(encoding="utf-8")


def main() -> None:
    text = rendered()
    for name in ("AGENTS.md", "GEMINI.md", "CLAUDE.md"):
        (ROOT / name).write_text(text, encoding="utf-8")
        print(f"wrote {name}")


if __name__ == "__main__":
    main()
