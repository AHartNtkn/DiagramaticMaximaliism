import importlib.util
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from finite_task_view import check_bundle, check_quotient, design_transition_view, separating_steps, validate

TOOLS = Path(__file__).resolve().parent
EXAMPLE = TOOLS / "examples" / "briefs" / "transition-view.json"


def example():
    public = json.loads(EXAMPLE.read_text())
    return {k: v for k, v in public["subject"].items() if k != "kind"} | {"readings": public["task"]["readings"]}


def partition(result):
    return {frozenset(b["members"]) for b in result["classes"]}


class FiniteTaskViewTests(unittest.TestCase):
    def test_public_command_and_independent_recheck(self):
        with tempfile.TemporaryDirectory() as temporary:
            bundle = Path(temporary) / "view"
            cli = [sys.executable, "-B", TOOLS / "dm.py", "design", EXAMPLE, "--json", "--out", bundle]
            proc = subprocess.run(cli, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual((report["class_count"], report["distinguished_pair_count"]), (4, 6))
            self.assertIn("diagram.html", report["artifacts"])
            check = subprocess.run([sys.executable, "-B", TOOLS / "finite_task_view.py", "check", EXAMPLE, bundle],
                                   capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertEqual(json.loads(check.stdout)["distinct_pairs_checked"], 6)
            remaining = check_bundle(example(), bundle)
            self.assertTrue(remaining["linked_view"]["ok"])

    @unittest.skipUnless(shutil.which("chromium") and importlib.util.find_spec("playwright"),
                         "browser interaction test uses Chromium and Playwright")
    def test_two_step_experiment_drills_into_the_current_source(self):
        from playwright.sync_api import sync_playwright

        with tempfile.TemporaryDirectory() as temporary, sync_playwright() as playwright:
            root = Path(temporary)
            design_transition_view(example(), root)
            browser = playwright.chromium.launch(executable_path=shutil.which("chromium"), args=["--no-sandbox"])
            try:
                page = browser.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.set_content((root / "diagram.html").read_text())
                self.assertEqual(page.locator("#quotient-scene").get_attribute("data-layout"), "cycle")
                self.assertEqual(page.locator("[data-quotient-node]").count(), 4)
                self.assertEqual(page.locator("[data-quotient-edge]").count(), 4)
                page.locator("[data-quotient-node='Class 2']").click()
                self.assertIn("east", page.locator("#quotient-selection").inner_text())
                self.assertIn("Target Class 2", page.locator("#target-pane").inner_text())
                self.assertIn("No source is currently selected", page.locator("#selected-pane").inner_text())
                page.locator("#pair-left").select_option(label="east")
                page.locator("#pair-right").select_option(label="south")
                self.assertEqual(page.locator("#pair-sequence").inner_text(), "Distinguishing sequence: advance → advance")
                self.assertEqual(page.locator(".next-edge").count(), 2)
                page.locator("#pair-next").click()
                self.assertEqual(page.locator(".first-state").get_attribute("data-quotient-node"), "Class 3")
                page.locator("#pair-next").click()
                self.assertEqual(page.locator(".next-edge").count(), 0)
                self.assertIn("north (true)", page.locator("#pair-log").inner_text())
                self.assertTrue(page.locator("#pair-next").is_disabled())
                page.locator("#pair-inspect-right").click()
                self.assertIn("north", page.locator("#selected-pane").inner_text())
                page.locator("#pair-restart").click()
                self.assertEqual(page.locator("#pair-log").inner_text(), "")
                page.locator("#pair-left").select_option(label="south")
                self.assertIn("Every command sequence agrees", page.locator("#pair-answer").inner_text())
                self.assertEqual(errors, [])
            finally:
                browser.close()

    @unittest.skipUnless(shutil.which("chromium") and importlib.util.find_spec("playwright"),
                         "browser interaction test uses Chromium and Playwright")
    def test_scene_exposes_toggle_and_disabled_alternative(self):
        from playwright.sync_api import sync_playwright

        spec = example()
        spec["readings"] = ["alternating"]
        with tempfile.TemporaryDirectory() as temporary, sync_playwright() as playwright:
            root = Path(temporary)
            browser = playwright.chromium.launch(executable_path=shutil.which("chromium"), args=["--no-sandbox"])
            try:
                page = browser.new_page()
                design_transition_view(spec, root)
                page.set_content((root / "diagram.html").read_text())
                self.assertEqual(page.locator("#quotient-scene").get_attribute("data-layout"), "cycle")
                self.assertEqual(page.locator("[data-quotient-node]").count(), 2)
                self.assertEqual(page.locator("[data-quotient-edge='advance']").count(), 2)
                self.assertIn("true", page.locator("#quotient-scene").text_content())
                self.assertIn("false", page.locator("#quotient-scene").text_content())
                spec["edits"]["jump"] = {"east":"north"}
                other = root / "alternative"
                other.mkdir()
                design_transition_view(spec, other)
                page = browser.new_page()
                page.set_content((other / "diagram.html").read_text())
                self.assertEqual(page.locator("#quotient-scene").get_attribute("data-layout"), "neighborhood")
                page.locator("#quotient-command").select_option("jump")
                page.locator("#quotient-class").select_option(label="Class 1")
                self.assertIn("Disabled", page.locator("#quotient-scene").text_content())
                self.assertIn("north", page.locator("#quotient-selection").text_content())
                self.assertGreater(page.locator("[data-quotient-edge='jump']").count(), 0)
            finally:
                browser.close()

    def test_different_tasks_and_renaming(self):
        spec = example()
        spec["readings"] = ["alternating"]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            status, result = design_transition_view(spec, root)
            self.assertEqual(status, "CHECKED")
            expected = {frozenset(["north", "south"]), frozenset(["east", "west"])}
            self.assertEqual(partition(result), expected)
            names = dict(zip(spec["states"], ["r", "q", "z", "b"]))
            fresh = {"states": list(reversed(list(names.values()))),
                     "edits": {"go": {names[s]: names[t] for s, t in spec["edits"]["advance"].items()}},
                     "observations": {"p": {names[s]: v for s, v in spec["observations"]["alternating"].items()}},
                     "readings": ["p"]}
            new = root / "renamed"
            new.mkdir()
            _, renamed = design_transition_view(fresh, new)
            self.assertEqual(partition(renamed), {frozenset(names[s] for s in block) for block in expected})

    def test_partial_enabledness_and_extra_task_irrelevance(self):
        spec = {"states": ["start a", "start b", "middle", "end", "other end"],
                "edits": {"go": {"start a": "middle", "start b": "end"}, "finish": {"middle": "end"}},
                "observations": {"unused": {"start a": 0, "start b": 1, "middle": 2, "end": 3, "other end": 4}},
                "readings": []}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            _, result = design_transition_view(spec, root)
            self.assertIn(frozenset(["end", "other end"]), partition(result))
            certificate = json.loads((root / "quotient.json").read_text())
            steps = {tuple(step["pair"]): step for step in certificate["distinctions"]}
            self.assertEqual((steps[(0, 1)]["edit"], steps[(0, 1)]["length"]), ("go", 2))
            self.assertEqual((steps[(2, 3)]["kind"], steps[(2, 3)]["edit"]), ("enabledness", "finish"))
            certificate["classes"] = [{"name": "all", "members": spec["states"]}]
            with self.assertRaises(ValueError):
                check_quotient(spec, certificate)

    def test_reading_types_and_singleton(self):
        spec = {"states": ["one", "text", "true"], "edits": {},
                "observations": {"value": {"one": 1, "text": "1", "true": True}}, "readings": ["value"]}
        self.assertEqual(len(separating_steps(spec)), 3)
        with tempfile.TemporaryDirectory() as temporary:
            spec = {"states": ["<alone>"], "edits": {}, "observations": {}, "readings": []}
            _, result = design_transition_view(spec, Path(temporary))
            self.assertEqual(result["class_count"], 1)
            self.assertEqual(result["distinguished_pair_count"], 0)

    def test_rejects_ambiguous_or_partial_observations(self):
        for changes in ({"readings": ["unknown"]}, {"readings": ["at_origin", "at_origin"]},
                        {"observations": {"at_origin": {"north": False}}}, {"edits": {"go": {"north": "missing"}}},
                        {"states": ["a", "a"]}, {"observation_equivalence": "coarse"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate(example() | changes)

    def test_witness_length_agrees_with_shortest_observable_distinction(self):
        # Exhaust all nine partial unary actions on two states with either equal or different initial values.
        for destinations in itertools.product([None, "a", "b"], repeat=2):
            table = {s: t for s, t in zip(["a", "b"], destinations) if t is not None}
            for equal in (True, False):
                spec = {"states": ["a", "b"], "edits": {"next": table},
                        "observations": {"value": {"a": True, "b": equal}}, "readings": ["value"]}
                witnesses = separating_steps(spec)
                expected = 0 if not equal else 1 if len(table) == 1 else None
                self.assertEqual([w["length"] for w in witnesses], [] if expected is None else [expected])
