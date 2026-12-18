#!/usr/bin/env python3
"""mnc: the small command behind Agent MNC.

It keeps the workspace memory and evidence folders, the event log, the phase
gates, the vendored tools per department, the lockfile and the ledger.
Standard library only. Python 3.9 or newer.

Everything stays on this machine. Nothing here sends data anywhere.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION = "0.1.0"


# ---------- paths ----------

def mnc_home() -> Path:
    return Path(os.environ.get("MNC_HOME", Path.home() / ".mnc")).expanduser()


def skill_dirs() -> list[Path]:
    env = os.environ.get("MNC_SKILL_DIRS")
    if env:
        return [Path(p).expanduser() for p in env.split(os.pathsep) if p]
    dirs = [Path.home() / ".agents" / "skills"]
    if (Path.home() / ".claude").is_dir():
        dirs.append(Path.home() / ".claude" / "skills")
    return dirs


def workspace_root() -> Path:
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return Path(out.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return Path.cwd()


def ws() -> Path:
    return workspace_root() / ".mnc"


def load_departments() -> dict:
    here = Path(__file__).resolve().parent
    for cand in (mnc_home() / "departments.json", here.parent / "departments.json", here / "departments.json"):
        if cand.is_file():
            return json.loads(cand.read_text(encoding="utf-8"))
    sys.exit("mnc: departments.json not found. Re-run the installer.")


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def append_jsonl(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def dept_ids(deps: dict) -> list[str]:
    return [d["id"] for d in deps["departments"]]


def check_dept(deps: dict, dept: str) -> None:
    if dept not in dept_ids(deps):
        sys.exit(f"mnc: unknown department '{dept}'. Known: {', '.join(dept_ids(deps))}")


# ---------- init, event, mode, gate ----------

MEMORY_FILES = {
    "do.md": "# Do\n\nThings that work in this repo. One line each, dated.\n",
    "dont.md": "# Don't\n\nThings that failed in this repo and why. One line each, dated.\n",
    "decisions.md": "# Decisions\n\nChoices made, who made them, and the date.\n",
    "user.md": "# How this user likes to work\n\nOnly stated or shown working preferences.\n\nexplain: normal\n",
}


def cmd_init(args) -> int:
    root = ws()
    made = []
    for sub in ("memory", "evidence"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    for name, text in MEMORY_FILES.items():
        p = root / "memory" / name
        if not p.exists():
            p.write_text(text, encoding="utf-8")
            made.append(str(p))
    for name, text in (("backlog.md", "# Backlog\n\nScope that came up but is not part of the current task.\n"),
                       ("mode", "fast\n")):
        p = root / name
        if not p.exists():
            p.write_text(text, encoding="utf-8")
            made.append(str(p))
    (root / "events.jsonl").touch()
    print(f"workspace: {root}")
    for m in made:
        print(f"  + {m}")
    if not made:
        print("  = already set up")
    return 0


def cmd_event(args) -> int:
    deps = load_departments()
    check_dept(deps, args.dept)
    if args.phase not in deps["phases"]:
        sys.exit(f"mnc: unknown phase '{args.phase}'. Known: {', '.join(deps['phases'])}")
    row = {"ts": now(), "dept": args.dept, "phase": args.phase, "msg": args.message,
           "agent": os.environ.get("MNC_AGENT", "unknown")}
    append_jsonl(ws() / "events.jsonl", row)
    print(f"event: {args.dept}/{args.phase}: {args.message}")
    return 0


def cmd_mode(args) -> int:
    deps = load_departments()
    p = ws() / "mode"
    if args.name:
        if args.name not in deps["modes"]:
            sys.exit(f"mnc: unknown mode '{args.name}'. Known: {', '.join(deps['modes'])}")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(args.name + "\n", encoding="utf-8")
        print(f"mode: {args.name}")
    else:
        print(p.read_text(encoding="utf-8").strip() if p.exists() else "fast (default, not set)")
    return 0


def current_mode() -> str:
    p = ws() / "mode"
    return p.read_text(encoding="utf-8").strip() if p.exists() else "fast"


def cmd_gate(args) -> int:
    deps = load_departments()
    mode = args.mode or current_mode()
    phases = deps["phases"] if args.all else [args.phase]
    failed = 0
    for ph in phases:
        if ph not in deps["phases"]:
            sys.exit(f"mnc: unknown phase '{ph}'")
        spec = deps["phases"][ph]
        if mode not in spec["modes"]:
            print(f"  - {ph}: not required in {mode} mode")
            continue
        missing = [e for e in spec["evidence"] if not (ws() / "evidence" / e).is_file()]
        if missing:
            failed += 1
            print(f"  x {ph}: missing {', '.join('.mnc/evidence/' + m for m in missing)}")
        else:
            print(f"  ok {ph}")
    return 1 if failed else 0


# ---------- ledger ----------

def ledger_path() -> Path:
    return mnc_home() / "ledger.jsonl"


def ledger_add(**fields) -> dict:
    row = {"ts": now(), "agent": os.environ.get("MNC_AGENT", "unknown"),
           "model": os.environ.get("MNC_MODEL", "unknown")}
    row.update({k: v for k, v in fields.items() if v is not None})
    append_jsonl(ledger_path(), row)
    return row


def cmd_ledger(args) -> int:
    if args.ledger_cmd == "add":
        deps = load_departments()
        check_dept(deps, args.dept)
        row = ledger_add(action=args.action, dept=args.dept, name=args.name, kind=args.kind,
                         source=args.source, commit=args.commit, result=args.result, note=args.note)
        print(json.dumps(row))
        return 0
    rows = read_jsonl(ledger_path())
    if args.json:
        print(json.dumps(rows[-args.limit:], indent=2))
        return 0
    if args.by == "department":
        lock = read_lock()
        table: dict[str, dict] = {}
        for r in rows:
            d = table.setdefault(r.get("dept", "?"), {"search": 0, "vet": 0, "install": 0, "use": 0, "remove": 0, "author": 0})
            a = r.get("action", "")
            if a in d:
                d[a] += 1
        installed: dict[str, list[str]] = {}
        for name, p in lock["packages"].items():
            installed.setdefault(p["dept"], []).append(name)
        print(f"{'department':<14} search vet install use remove author  installed now")
        for dept in sorted(set(table) | set(installed)):
            d = table.get(dept, {})
            print(f"{dept:<14} {d.get('search',0):>6} {d.get('vet',0):>3} {d.get('install',0):>7} "
                  f"{d.get('use',0):>3} {d.get('remove',0):>6} {d.get('author',0):>6}  {', '.join(sorted(installed.get(dept, []))) or '-'}")
        return 0
    if not rows:
        print("ledger is empty: " + str(ledger_path()))
        return 0
    for r in rows[-args.limit:]:
        bits = [r.get("ts", ""), r.get("action", ""), r.get("dept", ""), r.get("name", "")]
        if r.get("commit"):
            bits.append("@" + r["commit"][:12])
        if r.get("result"):
            bits.append("-> " + str(r["result"]))
        print("  ".join(b for b in bits if b))
    return 0


# ---------- vendor ----------

def lock_path() -> Path:
    return mnc_home() / "registry.lock.json"


def read_lock() -> dict:
    p = lock_path()
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"version": 1, "packages": {}}


def write_lock(lock: dict) -> None:
    p = lock_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(p)


def tree_hash(root: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(p for p in root.rglob("*") if p.is_file() and ".git" not in p.relative_to(root).parts):
        h.update(f.relative_to(root).as_posix().encode())
        h.update(b"\0")
        h.update(f.read_bytes())
        h.update(b"\0")
    return "sha256:" + h.hexdigest()


def load_scanner():
    here = Path(__file__).resolve().parent
    cands = [here.parent / "skills" / "mnc-vet" / "scripts" / "scan.py"]
    cands += [d / "mnc-vet" / "scripts" / "scan.py" for d in skill_dirs()]
    for c in cands:
        if c.is_file():
            spec = importlib.util.spec_from_file_location("mnc_scan", c)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)  # type: ignore[union-attr]
            return mod
    return None


def skill_name_from(path: Path) -> str | None:
    md = path / "SKILL.md"
    if not md.is_file():
        return None
    lines = md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip().strip("'\"")
    return None


def link_skill(name: str, target: Path) -> list[str]:
    done = []
    for d in skill_dirs():
        d.mkdir(parents=True, exist_ok=True)
        link = d / name
        if link.is_symlink() or link.exists():
            if link.is_symlink() and Path(os.readlink(link)) == target:
                done.append(str(link))
                continue
            print(f"  ! {link} already exists and is not ours; left it alone")
            continue
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            shutil.copytree(target, link)  # Windows without symlink rights
        done.append(str(link))
    return done


def unlink_skill(links: list[str], target: Path) -> None:
    for l in links:
        p = Path(l)
        if p.is_symlink():
            p.unlink()
        elif p.is_dir() and (p / "SKILL.md").is_file() and tree_hash(p) == tree_hash(target):
            shutil.rmtree(p)


def cmd_vendor(args) -> int:
    lock = read_lock()
    if args.vendor_cmd == "list":
        if not lock["packages"]:
            print("nothing vendored yet")
        for name, p in sorted(lock["packages"].items()):
            print(f"{p['dept']:<14} {name:<32} {p['kind']:<9} {p.get('ref', '')[:12]:<12} {p.get('source', '')}")
        return 0

    if args.vendor_cmd == "remove":
        p = lock["packages"].get(args.name)
        if not p:
            sys.exit(f"mnc: '{args.name}' is not in the lockfile")
        target = Path(p["path"])
        unlink_skill(p.get("links", []), target)
        if target.is_dir():
            shutil.rmtree(target)
        del lock["packages"][args.name]
        write_lock(lock)
        ledger_add(action="remove", dept=p["dept"], name=args.name, kind=p["kind"], source=p.get("source"), commit=p.get("ref"))
        print(f"removed {args.name} from {p['dept']}")
        return 0

    deps = load_departments()
    check_dept(deps, args.dept)

    if args.vendor_cmd == "link":
        target = mnc_home() / "vendor" / args.dept / args.name
        if skill_name_from(target) != args.name:
            sys.exit(f"mnc: {target}/SKILL.md must exist and its name must be '{args.name}'")
        links = link_skill(args.name, target)
        lock["packages"][args.name] = {"dept": args.dept, "kind": "authored", "source": "local", "ref": "",
                                       "hash": tree_hash(target), "path": str(target), "links": links,
                                       "installed_at": now()}
        write_lock(lock)
        ledger_add(action="author", dept=args.dept, name=args.name, kind="authored", result="linked")
        print(f"linked {args.name} under {args.dept}")
        return 0

    # vendor add
    if not args.approved:
        print("mnc: not installed. Show the user the vet report and ask for a yes to this package and commit,")
        print("     then run the same command with --approved.")
        return 2
    if len(args.ref) < 7:
        sys.exit("mnc: --ref must be a commit SHA (at least 7 characters), not a branch name")
    tmp = Path(tempfile.mkdtemp(prefix="mnc-vendor-"))
    try:
        subprocess.run(["git", "clone", "--quiet", args.url, str(tmp / "src")], check=True)
        subprocess.run(["git", "-C", str(tmp / "src"), "checkout", "--quiet", args.ref], check=True)
        head = subprocess.run(["git", "-C", str(tmp / "src"), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        if not head.startswith(args.ref):
            sys.exit(f"mnc: checked out {head}, which is not {args.ref}")
        src = tmp / "src" / (args.subdir or "")
        if not src.is_dir():
            sys.exit(f"mnc: {args.subdir} not found in the repo")
        name = args.name or (skill_name_from(src) if args.kind == "skill" else None) or src.name
        if args.kind == "skill" and not (src / "SKILL.md").is_file():
            sys.exit("mnc: --kind skill needs a SKILL.md in the folder")

        scan = load_scanner()
        counts = {"high": 0, "medium": 0, "low": 0}
        if scan:
            findings = scan.scan(src)
            for f in findings:
                counts[f["severity"]] += 1
            print(f"scan: {counts['high']} high, {counts['medium']} medium, {counts['low']} low")
            if counts["high"] and not args.allow_high:
                for f in findings:
                    if f["severity"] == "high":
                        print(f"  high  {f['file']}:{f['line']}  {f['rule']}")
                print("mnc: not installed. High findings need the user's explicit yes; re-run with --allow-high after they agree.")
                return 3
        else:
            print("scan: scanner not found, install continues without a re-scan")

        dest = mnc_home() / "vendor" / args.dept / name
        if dest.exists() or name in lock["packages"]:
            sys.exit(f"mnc: {name} is already vendored. Remove it first: mnc vendor remove {name}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest, ignore=shutil.ignore_patterns(".git"))
        digest = tree_hash(dest)
        links: list[str] = []
        if args.kind == "skill":
            links = link_skill(name, dest)
        lock["packages"][name] = {"dept": args.dept, "kind": args.kind, "source": args.url, "ref": head,
                                  "subdir": args.subdir or "", "hash": digest, "path": str(dest),
                                  "links": links, "scan": counts, "installed_at": now()}
        write_lock(lock)
        ledger_add(action="install", dept=args.dept, name=name, kind=args.kind, source=args.url, commit=head,
                   result=digest[:19], note="approved by user")
        print(f"installed {name} under {args.dept} at {head[:12]}")
        for l in links:
            print(f"  linked {l}")
        if args.kind == "mcp":
            print("next: show the user the server's config from its README and add it to the workspace MCP config")
            print("      only after their yes. The server loads in the agent's next session.")
        if args.kind == "extension":
            print(f"next: with the user's yes, run: gemini extensions install {args.url} --ref {head}")
            print("      Extensions load in the next Gemini CLI session.")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---------- doctor ----------

def cmd_doctor(args) -> int:
    print(f"mnc {VERSION}, Python {sys.version.split()[0]}")
    print(f"home: {mnc_home()} ({'ok' if mnc_home().is_dir() else 'missing: run the installer'})")
    deps = load_departments()
    print(f"departments: {len(deps['departments'])}, skills: {sum(len(d['skills']) for d in deps['departments'])}")
    for d in skill_dirs():
        n = len(list(d.glob("mnc-*"))) if d.is_dir() else 0
        print(f"skills in {d}: {n} mnc skills")
    for tool in ("git", "gemini", "opencode", "claude", "codex", "npx"):
        print(f"{tool:<9} {'found' if shutil.which(tool) else '-'}")
    print(f"ledger: {len(read_jsonl(ledger_path()))} lines; vendored: {len(read_lock()['packages'])}")
    print(f"workspace: {ws()} ({'ok' if ws().is_dir() else 'not set up: run mnc init'})")
    return 0


# ---------- main ----------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mnc", description="Agent MNC: memory, events, gates, vendored tools and the ledger.")
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", help="create .mnc/ in this workspace").set_defaults(fn=cmd_init)

    e = sub.add_parser("event", help="append one line to .mnc/events.jsonl")
    e.add_argument("dept"); e.add_argument("phase"); e.add_argument("message")
    e.set_defaults(fn=cmd_event)

    m = sub.add_parser("mode", help="show or set the working mode")
    m.add_argument("name", nargs="?")
    m.set_defaults(fn=cmd_mode)

    g = sub.add_parser("gate", help="check the evidence for a phase")
    g.add_argument("phase", nargs="?")
    g.add_argument("--all", action="store_true")
    g.add_argument("--mode")
    g.set_defaults(fn=cmd_gate)

    l = sub.add_parser("ledger", help="the record of searches, vets, installs, uses and removals")
    lsub = l.add_subparsers(dest="ledger_cmd")
    la = lsub.add_parser("add")
    la.add_argument("--action", required=True, choices=["search", "vet", "install", "use", "remove", "author", "decline"])
    la.add_argument("--dept", required=True); la.add_argument("--name", required=True)
    la.add_argument("--kind"); la.add_argument("--source"); la.add_argument("--commit")
    la.add_argument("--result"); la.add_argument("--note")
    l.add_argument("--limit", type=int, default=20)
    l.add_argument("--by", choices=["department"])
    l.add_argument("--json", action="store_true")
    l.set_defaults(fn=cmd_ledger, ledger_cmd=None)

    v = sub.add_parser("vendor", help="install, link, list or remove tools per department")
    vsub = v.add_subparsers(dest="vendor_cmd", required=True)
    va = vsub.add_parser("add", help="install a vetted package, pinned to a commit")
    va.add_argument("url"); va.add_argument("--ref", required=True); va.add_argument("--dept", required=True)
    va.add_argument("--kind", choices=["skill", "mcp", "extension", "cli"], default="skill")
    va.add_argument("--subdir"); va.add_argument("--name")
    va.add_argument("--approved", action="store_true", help="the user said yes to this package and commit")
    va.add_argument("--allow-high", action="store_true", help="the user accepted the high findings")
    vl = vsub.add_parser("link", help="register a skill written into ~/.mnc/vendor/<dept>/<name>")
    vl.add_argument("name"); vl.add_argument("--dept", required=True)
    vsub.add_parser("list")
    vr = vsub.add_parser("remove"); vr.add_argument("name")
    v.set_defaults(fn=cmd_vendor)

    sub.add_parser("doctor", help="check the install").set_defaults(fn=cmd_doctor)

    args = ap.parse_args(argv)
    if args.cmd == "gate" and not args.all and not args.phase:
        ap.error("gate needs a phase or --all")
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
