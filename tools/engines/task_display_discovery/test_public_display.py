"""Check the public command, the certificate handoff, and the displayed operations."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
CLI = HERE.parents[1] / "dm.py"
EXAMPLES = HERE / "examples"


def invoke(*args):
    return subprocess.run([sys.executable, "-B", CLI, *map(str, args)], text=True, capture_output=True)


class PublicDisplayTests(unittest.TestCase):
    def test_task_envelopes_produce_replayable_certificates(self):
        cases = [
            ("finite_query_system", "design_bit_memory", "finite", ["budget"], "CHECKED"),
            ("finite_query_system", "design_bit_memory", "finite-impossible", ["budget"], "INFEASIBLE"),
            ("append_only_words", "design_monitor", "automaton", [], "INFEASIBLE"),
            ("finite_lattice", "design_chain_coordinates", "lattice-tables", [], "CHECKED"),
            ("finite_poset", "design_chain_coordinates", "lattice-poset", [], "CHECKED"),
            ("bit_sequence", "design_prefix_parity", "parity", ["budgets", "routing", "admissible_designs"], "CHECKED")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for kind, goal, filename, keys, status in cases:
                with self.subTest(kind=kind, filename=filename):
                    spec = json.loads((EXAMPLES / (filename + ".json")).read_text())
                    task = {"kind": goal, **{k: spec.pop(k) for k in keys}}
                    if kind == "bit_sequence":
                        for k in ("schema", "query", "edit"):
                            del spec[k]
                    if kind == "append_only_words":
                        task["state_budget"] = 3
                    brief = {"schema":"dm.design/1", "subject":{"kind":kind, **spec}, "task":task}
                    path = root / "input.json"
                    path.write_text(json.dumps(brief))
                    out = root / filename
                    run = invoke("design", path, "--out", out, "--json")
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertEqual(json.loads(run.stdout)["status"], status)
                    self.assertTrue((out / "diagram.html").is_file())
                    check = invoke("check", "task_display_discovery", path, out / "certificate.json")
                    self.assertEqual(check.returncode, 0, check.stderr)

    def test_bad_nested_budget_does_not_publish_a_design(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "brief.json"
            spec = json.loads((HERE.parents[1] / "examples" / "briefs" / "display-memory.json").read_text())
            spec["task"]["budget"]["additional_reads"] = 1
            source.write_text(json.dumps(spec))
            result = invoke("design", source, "--out", root / "bad")
            self.assertEqual(result.returncode, 2)
            self.assertFalse((root / "bad").exists())

    @unittest.skipUnless(shutil.which("chromium") and importlib.util.find_spec("playwright"), "browser test uses Chromium and Playwright")
    def test_interact_with_verified_routines_and_coordinates(self):
        from playwright.sync_api import sync_playwright

        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
            browser = p.chromium.launch(executable_path=shutil.which("chromium"), args=["--no-sandbox"])
            try:
                for case in ("finite", "finite-impossible", "parity", "automaton", "lattice-poset", "lattice-tables"):
                    with self.subTest(case=case):
                        out = Path(tmp) / case
                        run = invoke("run", "task_display_discovery", "examples/"+case+".json", "--out", out)
                        self.assertEqual(run.returncode, 0, run.stderr)
                        page = browser.new_page()
                        errors = []
                        page.on("pageerror", lambda e: errors.append(str(e)))
                        page.set_content((out / "diagram.html").read_text())
                        click = lambda name: page.get_by_role("button", name=name, exact=True).click()
                        if case == "finite":
                            page.get_by_label("Load source").select_option(label="10")
                            page.get_by_label("Routine").select_option(label="Query prefix2")
                            click("Run")
                            self.assertIn("Answer: 1", page.locator("#result").inner_text())
                            page.get_by_label("Routine").select_option(label="Edit flip1")
                            click("Run")
                            self.assertIn("Represented source: 00", page.locator("#result").inner_text())
                        elif case == "finite-impossible":
                            page.locator("#secondary-body button").first.click()
                            self.assertIn("0 reads", page.locator("#secondary-body").inner_text())
                        elif case == "parity":
                            click("Flip bit"); click("Read prefix")
                            self.assertIn("XOR = 1", page.locator("#result").inner_text())
                            self.assertGreater(page.locator(".tile.active").count(), 0)
                        elif case == "automaton":
                            for symbol in "aba":
                                page.get_by_role("button", name='Append "' + symbol + '"').click()
                            self.assertIn("no", page.locator("#scene").inner_text())
                        else:
                            click("d" if case == "lattice-poset" else "L6")
                            self.assertIn("Cuts:", page.locator("#result").inner_text())
                            self.assertGreater(page.locator("button[aria-pressed=true]").count(), 1)
                            if case == "lattice-tables":
                                self.assertIn("Source label:", page.locator("#result").inner_text())
                        self.assertEqual(errors, [])
                        page.close()
            finally:
                browser.close()
