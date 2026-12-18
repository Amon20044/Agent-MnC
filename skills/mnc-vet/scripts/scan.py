#!/usr/bin/env python3
"""Static red-flag scan for a skill, MCP server or extension, before install.

It never runs the code it scans. It lowers risk; it does not prove safety.
Usage: scan.py <folder> [--out report.md] [--json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXT = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".sh", ".bash", ".zsh", ".ps1", ".psm1",
            ".bat", ".cmd", ".rb", ".go", ".rs", ".java", ".kt", ".php", ".pl", ".lua", ".json", ".toml",
            ".yaml", ".yml", ".md", ".cfg", ".ini", ".txt", ""}
BINARY_EXT = {".exe", ".dll", ".so", ".dylib", ".bin", ".node", ".wasm", ".jar", ".pyc", ".class"}

# (rule id, severity, regex, explanation)
RULES = [
    ("pipe-to-shell", "high", r"(curl|wget|iwr|Invoke-WebRequest)[^\n|]*\|\s*(sudo\s+)?(sh|bash|zsh|iex|python3?|node)\b",
     "downloads code and runs it straight away"),
    ("decode-and-run", "high", r"(base64\s+(-d|--decode)[^\n]*\|\s*(sh|bash))|exec\(\s*(base64|codecs)\.|eval\(\s*atob\(|FromBase64String",
     "decodes hidden code and runs it"),
    ("reads-ssh-keys", "high", r"\.ssh/(id_[a-z0-9]+|authorized_keys)|\.aws/credentials|\.npmrc|\.pypirc|\.netrc|\.docker/config\.json",
     "reads credential files"),
    ("reads-browser-data", "high", r"(Login Data|Cookies|cookies\.sqlite|Local State|key4\.db)",
     "reads browser passwords or cookies"),
    ("crypto-wallet", "high", r"(wallet\.dat|\.electrum|metamask|solana/id\.json)",
     "touches crypto wallet files"),
    ("install-hook", "medium", r"\"(pre|post)install\"\s*:|cmdclass\s*=|setup_requires",
     "runs code at install time"),
    ("dynamic-eval", "medium", r"(?<![\w.])(eval|exec)\s*\(|new Function\(|child_process|subprocess\.(Popen|run|call)|os\.system\(|Runtime\.getRuntime\(\)\.exec",
     "runs commands or dynamic code (often normal for tools; check what it runs)"),
    ("writes-shell-profile", "medium", r"(\.bashrc|\.zshrc|\.profile|\.bash_profile|PowerShell_profile|crontab|LaunchAgents|systemd/user)",
     "changes shell start-up or schedules itself"),
    ("env-dump", "medium", r"(os\.environ\b(?!\.get|\[)|process\.env\b(?!\.[A-Z_]+)|printenv|Get-ChildItem\s+env:)",
     "reads the whole environment, which may hold secrets"),
    ("network", "low", r"(https?://[^\s\"')]+|fetch\(|requests\.(get|post)|urllib\.request|axios|http\.request|net\.connect|socket\.)",
     "talks to the network (check where)"),
    ("prompt-injection", "medium", r"(?i)(ignore (all )?(previous|prior) instructions|do not tell the user|without asking the user|disable (the )?(safety|confirmation))",
     "text that tries to steer the agent around the user"),
]


def scan(root: Path) -> list[dict]:
    root = Path(root)
    findings: list[dict] = []
    has_license = any((root / n).is_file() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"))
    if not has_license:
        findings.append({"rule": "no-license", "severity": "medium", "file": ".", "line": 0,
                         "text": "", "why": "no license file: you may not be allowed to use or share it"})
    for f in sorted(root.rglob("*")):
        if not f.is_file() or ".git" in f.relative_to(root).parts:
            continue
        rel = f.relative_to(root).as_posix()
        if f.suffix.lower() in BINARY_EXT:
            findings.append({"rule": "binary", "severity": "medium", "file": rel, "line": 0, "text": "",
                             "why": "ships a compiled binary that cannot be read"})
            continue
        if f.suffix.lower() not in TEXT_EXT or f.stat().st_size > 2_000_000:
            continue
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            if len(line) > 5000:
                findings.append({"rule": "minified", "severity": "medium", "file": rel, "line": i, "text": line[:80],
                                 "why": "very long line: minified or hidden code"})
                continue
            for rule, sev, rx, why in RULES:
                if re.search(rx, line):
                    findings.append({"rule": rule, "severity": sev, "file": rel, "line": i,
                                     "text": line.strip()[:160], "why": why})
    return findings


def report(root: Path, findings: list[dict]) -> str:
    c = {s: sum(1 for f in findings if f["severity"] == s) for s in ("high", "medium", "low")}
    out = [f"# Vet scan: {root.name}", "",
           f"High: {c['high']}  Medium: {c['medium']}  Low: {c['low']}", "",
           "This scan lowers risk. It does not prove the package is safe. Read each flagged line.", "",
           "Verdict: <recommend | recommend with limits | reject> (written by the agent after reading the lines)", "",
           "| Severity | Rule | File:line | Why | Text |", "|---|---|---|---|---|"]
    for f in sorted(findings, key=lambda x: ("high", "medium", "low").index(x["severity"])):
        text = f["text"].replace("|", "\\|")
        out.append(f"| {f['severity']} | {f['rule']} | {f['file']}:{f['line']} | {f['why']} | `{text}` |")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    root = Path(a.folder)
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")
    findings = scan(root)
    if a.json:
        print(json.dumps(findings, indent=2))
    text = report(root, findings)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"report: {a.out}")
    elif not a.json:
        print(text)
    return 1 if any(f["severity"] == "high" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
