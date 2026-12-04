"""Checks that every registered construction is reachable with its native interface."""

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import cad_catalog
import dm


class DesignCatalogTests(unittest.TestCase):
    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(dm.main(["cad", *args, "--json"]), 0)
        return json.loads(output.getvalue())

    def test_complete_coverage_and_live_interfaces(self):
        overview = self.invoke()
        records = cad_catalog.method_records(dm.REGISTRY, dm.TOOLS_DIR)
        self.assertEqual(overview["registered_methods"], len(dm.REGISTRY))
        primary = [name for _, members in cad_catalog.TASKS.values() for name in members]
        self.assertCountEqual(primary, list(dm.BY_NAME))
        self.assertEqual(set(records), set(primary))
        self.assertTrue(set(cad_catalog.ALSO).issubset(cad_catalog.TASKS))
        for names in cad_catalog.ALSO.values():
            self.assertTrue(set(names).issubset(primary))
        for entry in records.values():
            with self.subTest(method=entry["method"]):
                base = dm.TOOLS_DIR.parent
                guide = base / entry["guide"]
                self.assertTrue(guide.is_file(), guide)
                self.assertRegex(guide.read_text(), r"```(?:sh|bash|shell)\n")
                self.assertTrue(entry["evidence"])
                for path in entry["evidence"]:
                    self.assertTrue((base / path).is_file(), path)
                cwd = base / entry["native_working_directory"]
                self.assertTrue((cwd / entry["entrypoint"][0]).is_file())
                if entry["checker"]:
                    self.assertTrue((cwd / entry["checker"][0]).is_file())
        for path in overview["resources"].values():
            self.assertTrue((dm.TOOLS_DIR.parent / path).is_file(), path)

    def test_independent_lookup_paths_and_registered_argument_prefixes(self):
        self.assertIn("operation_probes", {entry["method"] for entry in self.invoke("represent")})
        self.assertIn("pinned_readings", {entry["method"] for entry in self.invoke("manipulate")})
        results = self.invoke("readings", "--search", "finite", "command")
        self.assertIn("action_views", {entry["method"] for entry in results})
        self.assertEqual(self.invoke("--search", "unmatchedneedle"), [])
        self.assertEqual(self.invoke("operation_probes")["checker"], ["producer.py", "check"])
        self.assertEqual(self.invoke("replacement_diagrams")["entrypoint"], ["engine.py", "produce"])
        nested = self.invoke("nonlinear_dynamics")
        self.assertNotEqual(Path(nested["guide"]).parent, Path(nested["native_working_directory"]))

    def test_direct_methods_launchers_and_design_vocabulary(self):
        for terms, expected in (
            ("wire alphabet", "unary_wires"), ("graphical language", "lattice_languages"),
            ("graphical calculus", "diagram_calculus"), ("diagram quality", "compare"),
            ("subject workspace", "subject"), ("grapheme boundaries", "grapheme_boundaries"),
            ("proof theory", "proof_nets"), ("measurements", "finite_measurements"),
            ("pin conflict", "boolean_pin_conflicts"),
        ):
            with self.subTest(terms=terms):
                results = self.invoke("--search", *terms.split())
                self.assertIn(expected, {r["method"] for r in results})
        self.assertEqual(self.invoke("unary_wires")["role"], "direct method")
        self.assertEqual(self.invoke("compare")["entrypoint"], ["python3", "tools/dm.py", "compare"])
        self.assertEqual(self.invoke("finite_task_view")["role"], "bundle checker")
        self.assertFalse(set(cad_catalog.DIRECT).intersection(dm.BY_NAME))
        for name in cad_catalog.DIRECT:
            entry = self.invoke(name)
            self.assertTrue(set(entry["tasks"]).issubset(cad_catalog.TASKS))
            path = entry["entrypoint"][1] if entry["entrypoint"][0] == "python3" else entry["entrypoint"][0]
            self.assertTrue((TOOLS.parent / path).is_file(), path)
            self.assertTrue((TOOLS.parent / entry["guide"].split("#")[0]).is_file(), entry["guide"])

    def test_worked_handoffs_and_transfer_scope(self):
        for members, page, role in (
            (["action_views", "raster_evidence"], "action-raster-readings.md", "reusable workflow"),
            (["operation_probes", "pinned_readings"], "response-witness.md", "worked program"),
        ):
            for name in members:
                work = self.invoke(name)["worked_workflows"]
                self.assertTrue(any(item["participants"] == members and item["guide"].endswith(page)
                                    and item["role"] == role for item in work))
        self.assertNotIn("worked_workflows", self.invoke("visible_symmetries"))


if __name__ == "__main__":
    unittest.main()
