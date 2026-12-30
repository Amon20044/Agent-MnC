"""The frontend templates that run in Node: state graphics, moodboard and design lint. Skipped when Node is missing."""
import json
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node is not installed")
class FrontendTemplates(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def node(self, *args, **kwargs):
        return subprocess.run([NODE, *map(str, args)], cwd=self.root, capture_output=True, text=True, encoding="utf-8", **kwargs)

    def draw(self, seed, out):
        run = self.node(SKILLS / "mnc-graphics/templates/state-graphic.mjs", "--seed", seed, "--out", out)
        self.assertEqual(run.returncode, 0, run.stderr)
        return {p.stem: p.read_text(encoding="utf-8") for p in (self.root / out).glob("*.svg")}

    def test_graphics_are_valid_small_and_repeatable(self):
        first, again, other = self.draw("invoices", "a"), self.draw("invoices", "b"), self.draw("team", "c")
        self.assertEqual(set(first), {"empty", "not-found", "no-results", "error", "offline", "no-access", "done"})
        self.assertEqual(first, again)
        self.assertNotEqual(first["empty"], other["empty"])
        for name, svg in first.items():
            ET.fromstring(svg)
            self.assertLess(len(svg), 6000, name)
            self.assertIn('aria-hidden="true"', svg)

    def test_moodboard_is_one_page_with_the_projects_tokens(self):
        script = SKILLS / "mnc-frontend-ui/templates/moodboard.mjs"
        board = json.loads(self.node(script, "--sample").stdout)
        board["feature"] = "<b>Orders</b>"
        (self.root / "board.json").write_text(json.dumps(board), encoding="utf-8")
        (self.root / "tokens.css").write_text(":root { --ink: #111; --bad: url(https://x.example/a.png); }\n.dark { --ink: #eee; }\n", encoding="utf-8")
        run = self.node(script, "board.json", "--tokens", "tokens.css", "--out", "out/board.html")
        self.assertEqual(run.returncode, 0, run.stderr)
        page = (self.root / "out/board.html").read_text(encoding="utf-8")
        self.assertIn(".board{--ink:#111}", page)
        self.assertIn(".board.dark{--ink:#eee}", page)
        self.assertNotIn("<b>Orders", page)
        for outside in ("url(", "src=", "@import", "<link"):
            self.assertNotIn(outside, page)

    def lint(self, name, text, *args, **kwargs):
        templates = SKILLS / "mnc-design-system/templates"
        for file in ("design.config.json", "design.rules.json"):
            shutil.copy(templates / file, self.root / file)
        page = self.root / "src" / name
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(text, encoding="utf-8")
        return self.node(templates / "design-lint.mjs", *args, **kwargs)

    def test_lint_finds_raw_values_and_learned_rules(self):
        run = self.lint("page.tsx", '<div onClick={go} className="p-[13px]" style={{ color: "#ff0000" }}>View details</div>\n')
        self.assertEqual(run.returncode, 1, run.stderr)
        for rule in ("raw-colour", "spacing", "click-on-box", "no-filler-links"):
            self.assertIn(rule, run.stdout)

    def test_lint_skips_a_retired_rule(self):
        page = '<b className="p-panel">View details</b>\n'
        self.assertIn("no-filler-links", self.lint("page.tsx", page).stdout)
        rules = json.loads((self.root / "design.rules.json").read_text(encoding="utf-8"))
        for rule in rules["rules"]:
            rule["retired"] = "2026-12-30"
        (self.root / "design.rules.json").write_text(json.dumps(rules), encoding="utf-8")
        run = self.node(SKILLS / "mnc-design-system/templates/design-lint.mjs")
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_lint_passes_clean_allowed_and_token_files(self):
        self.assertEqual(self.lint("page.tsx", '<b className="p-panel" />; // see #ff0000\n').returncode, 0)
        self.assertEqual(self.lint("logo.tsx", '<i style={{ color: "#4285f4" }} />; // design-allow: a sign-in logo\n').returncode, 0)
        self.assertEqual(self.lint("design/tokens.css", ":root { --a: #fff; }\n").returncode, 0)

    def test_lint_as_a_hook(self):
        edit = json.dumps({"tool_input": {"file_path": str(self.root / "src" / "page.tsx")}})
        run = self.lint("page.tsx", '<b className="p-[13px]" />\n', "--hook", input=edit)
        self.assertEqual(run.returncode, 2)
        self.assertIn("spacing", run.stderr)
        self.assertEqual(self.node(SKILLS / "mnc-design-system/templates/design-lint.mjs", "--hook", input="{}").returncode, 0)


if __name__ == "__main__":
    unittest.main()
