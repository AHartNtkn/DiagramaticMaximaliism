"""Exercise public subject routing, bound replay and browser transactions."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
BRIEF = TOOLS / "examples/briefs/auxiliary-witnesses.json"


def dm(*args):
    return subprocess.run([sys.executable, "-B", TOOLS / "dm.py", *args], capture_output=True, text=True)


class PublicAuxiliaryTests(unittest.TestCase):
    def test_public_and_native_agree_and_recheck(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            brief = dm("design", BRIEF, "--out", base / "design", "--json")
            self.assertEqual(brief.returncode, 0, brief.stderr)
            self.assertEqual(json.loads(brief.stdout)["minimum_structural_records"], 4)
            native = dm("run", "auxiliary_objects", "examples/six-states.json", "--out", base / "native")
            self.assertEqual(native.returncode, 0, native.stderr)
            for fn in ("certificate.json", "decisions.json"):
                self.assertEqual(json.loads((base / "design" / fn).read_text()), json.loads((base / "native" / fn).read_text()))
            check = dm("check", "auxiliary_objects", BRIEF, base / "native")
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertEqual(json.loads(check.stdout)["readers"]["queries"], 252)
            path = base / "native/decisions.json"
            decision = json.loads(path.read_text())
            decision["designs"] = [d for d in decision["designs"] if d["id"] != "incidence_witness.1"]
            path.write_text(json.dumps(decision))
            self.assertNotEqual(dm("check", "auxiliary_objects", BRIEF, base / "native").returncode, 0)

    def test_scope_validation_and_structural_obstruction(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            path = base / "bad.json"
            invalid = json.loads(BRIEF.read_text())
            invalid["task"]["ignore_diagonal"] = True
            path.write_text(json.dumps(invalid))
            self.assertNotEqual(dm("design", path, "--out", base / "bad").returncode, 0)
            self.assertFalse((base / "bad").exists())
            actual = dm("design", HERE / "examples/cycle.json", "--out", base / "cycle", "--json")
            self.assertEqual(actual.returncode, 0, actual.stderr)
            result = json.loads(actual.stdout)
            self.assertEqual(result["status"], "CHECKED")
            self.assertIsNone(result["minimum_structural_records"])

    @unittest.skipUnless(shutil.which("chromium") and importlib.util.find_spec("playwright"), "requires Chromium and Playwright")
    def test_interactive_profiles_marks_and_guarded_updates(self):
        from playwright.sync_api import sync_playwright
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser = p.chromium.launch(executable_path=shutil.which("chromium"), args=["--no-sandbox"])
            try:
                for which in ("six-states", "resources", "ternary"):
                    with self.subTest(which=which):
                        out = Path(tmp) / which
                        generated = dm("run", "auxiliary_objects", "examples/"+which+".json", "--out", out)
                        self.assertEqual(generated.returncode, 0, generated.stderr)
                        page = browser.new_page()
                        errors = []
                        page.on("pageerror", lambda error: errors.append(str(error)))
                        page.set_content((out / "diagram.html").read_text())
                        page.get_by_label("Cost profile").select_option("auxiliary_evidence")
                        design = page.get_by_label("Inspect deployment")
                        if which == "six-states":
                            sources = [page.get_by_label("Role "+str(n)) for n in [1,2]]
                            sources[1].select_option("2")
                            for alternative in ("incidence_witness.0", "incidence_witness.1"):
                                design.select_option(alternative)
                                sources[1].select_option("2")
                                self.assertIn("True · Mark", page.locator("#answer").inner_text())
                                self.assertGreater(page.locator("#scene .match").count(), 0)
                                sources[1].select_option("0")
                                self.assertEqual(page.locator("#answer").inner_text(), "False")
                            page.get_by_label("Cost profile").select_option("one_inspection")
                            self.assertEqual(design.input_value(), "direct_dense")
                        elif which == "resources":
                            design.select_option("coordinate_probe.0")
                            page.get_by_role("button", name="Apply command").click()
                            self.assertIn("endpoint s04", page.locator("#answer").inner_text())
                            bits = page.locator("#tiles").inner_text()
                            page.get_by_role("button", name="Apply command").click()
                            self.assertIn("failed guard R", page.locator("#answer").inner_text())
                            self.assertEqual(page.locator("#tiles").inner_text(), bits)
                            self.assertEqual(page.locator("#trace li").count(), 2)
                        else:
                            design.select_option("incidence_witness.0")
                            self.assertIn("True · Mark", page.locator("#answer").inner_text())
                            page.get_by_label("Role 3").select_option("1")
                            self.assertEqual(page.locator("#answer").inner_text(), "False")
                        self.assertFalse(errors, errors)
                        page.close()
            finally:
                browser.close()
