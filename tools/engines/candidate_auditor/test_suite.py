#!/usr/bin/env python3
"""Behavior tests use literal outcomes; all production execution is isolated."""
import copy
import ast
import json
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def tiny():
    return {
        "schema": "q100.candidate/1", "id": "tiny", "contract": "two-values",
        "space": {"axes": [["0", "1"]], "ambient": True, "legal": True},
        "universe": [{"semantic": ["0"], "task": ["0"]}, {"semantic": ["1"], "task": ["1"]}],
        "semantic": [["x", 0]], "task": [["x", 0]],
        "laws": [{"id": "bounded", "test": ["le", ["x", 0], "1"]}],
        "local": None, "repair": None,
        "observation": [["x", 0]], "geometry": [["x", 0]], "base": ["0"],
        "grid": "1", "viewport": ["0", "1"], "modalities": [],
        "cues": [{"id": "high", "test": ["eq", ["x", 0], "1"], "meaning": ["eq", ["x", 0], "1"]}],
        "gestures": [{"id": "flip", "guard": True, "next": [["-", "1", ["x", 0]]]}],
        "views": [], "coupled": [], "symmetries": []
    }


def isolated(candidate, checker=True):
    with tempfile.TemporaryDirectory() as temp:
        inp, out = Path(temp)/"input.json", Path(temp)/"report.json"
        inp.write_text(json.dumps(candidate), encoding="utf-8")
        run = subprocess.run([sys.executable, "-I", str(ROOT/"engine.py"), str(inp), str(out)], capture_output=True, text=True, cwd=temp)
        if run.returncode:
            raise RuntimeError("engine failed: " + run.stderr + run.stdout)
        report = json.loads(out.read_text(encoding="utf-8"))
        if checker:
            checked = subprocess.run([sys.executable, "-I", "-O", str(ROOT/"checker.py"), str(inp), str(out)], capture_output=True, text=True, cwd=temp)
            if checked.returncode:
                raise RuntimeError("checker rejected: " + checked.stderr + checked.stdout)
        return report


class AuditTests(unittest.TestCase):
    def test_exact_task_radius_and_legal_drag(self):
        a = isolated(tiny(), checker=True)["audits"][0]
        self.assertEqual(a["conditioning"]["task_radius"]["value"], "1/2")
        self.assertEqual(a["conditioning"]["grid_margin"]["value"], "1/2")
        self.assertEqual(a["laws"]["partition"]["A"], ["bounded"])
        self.assertEqual(a["epistemic"]["invariant_atoms"], [[0, 1]])
        self.assertEqual(a["cues"][0]["refutations"][0]["word"], ["g:flip"])

    def test_hidden_invariant_is_not_observable(self):
        c = tiny()
        c["gestures"] = []
        c["observation"] = ["0"]
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["epistemic"]["invariant_atoms"], [[0], [1]])
        self.assertEqual(a["epistemic"]["observable_invariant_atoms"], [[0, 1]])
        self.assertEqual(a["modalities"][0]["bad_pairs"], [[0, 1]])

    def test_discriminative_predicate_is_not_an_unseen_visual_cue(self):
        c = tiny()
        c["gestures"] = []
        c["observation"] = ["0"]
        a = isolated(c)["audits"][0]
        cue = a["cues"][0]
        self.assertEqual(cue["classification"], [{"state": 1, "class": "Discriminative"}])
        self.assertFalse(cue["observable"])
        self.assertEqual(cue["observation_bad_pairs"], [[0, 1]])
        self.assertEqual(cue["raw_classification"], [{"state": 1, "class": "Unavailable"}])
        self.assertEqual(a["epistemic"]["raw_minimal_cue_certificates"], [{"state": 0, "certificates": []}, {"state": 1, "certificates": []}])
        self.assertFalse(a["quality"]["cue_access_sound"])

    def test_illegal_move_does_not_refute_cue(self):
        c = tiny()
        c["space"]["legal"] = ["eq", ["x", 0], "1"]
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["cues"][0]["refutations"], [])
        self.assertEqual(a["cues"][0]["unrefuted"], [1])
        self.assertEqual(len(a["epistemic"]["illegal_moves"]), 1)

    def test_boolean_coordinate_index_is_rejected(self):
        c = tiny()
        c["observation"] = [["x", True]]
        with self.assertRaises(RuntimeError):
            isolated(c, checker=True)

    def test_anchor_constraints_must_transport_on_whole_orbit(self):
        c = tiny()
        c["space"]["axes"] = [["0", "1", "2", "3"]]
        c["universe"] = [{"semantic": [str(i)], "task": [str(i)]} for i in range(4)]
        c["viewport"] = ["0", "3"]
        c["laws"] = []
        c["gestures"] = []
        c["cues"] = []
        c["views"] = [{"id": "quotient", "project": [["if", ["lt", ["x", 0], "2"], "0", "1"]], "repair": None}]
        c["coupled"] = [{"id": "put", "view": "quotient", "guard": True, "request": ["1"],
                         "lift": [["*", "2", ["t", 0]]],
                         "anchors": [["if", ["eq", ["x", 0], "3"], "1", "0"]]}]
        c["symmetries"] = [{"id": "swap", "next": [["lookup", [["x", 0]],
                              [[["0"], "1"], [["1"], "0"], [["2"], "3"], [["3"], "2"]], "0"]]}]
        a = isolated(c, checker=True)["audits"][0]
        e = a["coupling"]["edits"][0]
        self.assertEqual(e["legal_lifts"], [2])
        self.assertFalse(e["relation_equivariant"])
        self.assertEqual(e["orbit_admissible_fixed_lifts"], [])
        self.assertTrue(e["selector_obstruction"])

    def test_local_external_and_unsupported_tiers_are_distinct(self):
        c = tiny()
        c["space"] = {"axes": [["0", "1"], ["0", "1"]], "ambient": True,
                      "legal": ["eq", ["x", 0], ["x", 1]]}
        c["laws"] = [{"id": "diagonal", "test": ["eq", ["x", 0], ["x", 1]]}]
        c["gestures"] = []
        c["local"] = [["x", 0], ["x", 0]]
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["laws"]["partition"], {"A": [], "L": ["diagonal"], "E": [], "U": []})
        c["repair"], c["local"] = c["local"], None
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["laws"]["partition"]["E"], ["diagonal"])
        c["repair"] = None
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["laws"]["partition"]["U"], ["diagonal"])

    def test_grid_midpoint_ties_toward_positive_infinity(self):
        c = tiny()
        c["space"]["axes"] = [["-1/2", "1/2", "3/2"]]
        c["universe"] = [{"semantic": [v], "task": [v]} for v in c["space"]["axes"][0]]
        c["viewport"] = ["-1", "2"]
        c["gestures"] = []
        c["laws"] = []
        a = isolated(c, checker=True)["audits"][0]
        self.assertEqual(a["conditioning"]["grid_margin"]["value"], "0")
        self.assertEqual([r["value"] for r in a["conditioning"]["snapped"]], [["0"], ["1"], ["2"]])
        self.assertTrue(a["modalities"][1]["adequate"])

    def test_bad_nearest_selection_has_negative_signed_margin(self):
        c = tiny()
        c["space"]["axes"] = [["0", "1", "3"]]
        c["space"]["legal"] = ["not", ["eq", ["x", 0], "1"]]
        c["universe"] = [{"semantic": [v], "task": [v]} for v in ("0", "3")]
        c["repair"] = [["if", ["eq", ["x", 0], "0"], "0", "3"]]
        c["viewport"] = ["0", "3"]
        c["gestures"] = []
        c["laws"] = []
        a = isolated(c, checker=True)["audits"][0]
        self.assertTrue(a["repair"]["retraction"])
        self.assertEqual(a["conditioning"]["voronoi_margin"]["value"], "-1/2")
        self.assertEqual(a["conditioning"]["voronoi_margin"]["witness"], {"state": 1, "selected": 2, "competitor": 0})

    def test_empty_legal_domain_cannot_prove_laws_by_vacuity(self):
        c = tiny()
        c["space"]["legal"] = False
        a = isolated(c, checker=True)["audits"][0]
        self.assertFalse(a["coverage"]["sound"])
        self.assertEqual(a["laws"]["partition"]["U"], ["bounded"])
        self.assertIsNone(a["conditioning"]["task_radius"]["value"])

    def test_selected_lift_equivariance_is_checked(self):
        c = json.loads((ROOT/"probes"/"05_stabilizer_obstruction.json").read_text())
        a = isolated(c, checker=True)["audits"][0]
        failures = a["coupling"]["equivariance_failures"]
        self.assertEqual(len(failures), 3)
        self.assertEqual(failures[0]["left"], 0)
        self.assertEqual(failures[0]["right"], 2)

    def test_lawful_lens_can_choose_nonequivariantly(self):
        c = tiny()
        c["space"]["axes"] = [["0", "1"], ["0", "1", "2"]]
        c["semantic"] = [["x", 0], ["x", 1]]
        c["universe"] = [{"semantic": [str(a), str(b)], "task": [str(a)]} for a in range(2) for b in range(3)]
        c["geometry"] = [["x", 0], ["x", 1]]
        c["viewport"] = ["0", "2"]
        c["gestures"], c["cues"], c["laws"] = [], [], []
        c["views"] = [{"id": "first", "project": [["x", 0]], "repair": None}]
        c["symmetries"] = [{"id": "swap01", "next": [["x", 0], ["if", ["lt", ["x", 1], "2"], ["-", "1", ["x", 1]], "2"]]}]
        c["coupled"] = [{"id": "change", "view": "first", "guard": True, "request": [["-", "1", ["v", 0]]],
                         "lift": [["t", 0], ["if", ["eq", ["x", 0], ["t", 0]], ["x", 1],
                                   ["if", ["eq", ["x", 1], "0"], "0", ["-", "3", ["x", 1]]]]], "anchors": []}]
        a = isolated(c)["audits"][0]
        self.assertEqual(a["coupling"]["lens_failures"], [])
        self.assertTrue(all(e["selector_exists"] and e["relation_equivariant"] for e in a["coupling"]["edits"]))
        self.assertEqual(len(a["coupling"]["equivariance_failures"]), 6)
        self.assertFalse(a["coupling"]["sync_sound"])

    def test_all_successful_minimal_hierarchy_witnesses(self):
        c = tiny()
        c["space"]["axes"] = [["0", "1", "2"]]
        c["universe"] = [{"semantic": [str(i)], "task": [str(i)]} for i in range(3)]
        c["observation"] = [["if", ["eq", ["x", 0], "2"], "1", "0"]]
        c["viewport"] = ["0", "2"]
        c["laws"], c["cues"] = [], []
        c["gestures"] = [{"id": "a", "guard": True, "next": [["-", "2", ["x", 0]]]}]
        a = isolated(c)["audits"][0]
        self.assertEqual(a["epistemic"]["partitions"]["E0"], [[0, 1], [2]])
        self.assertEqual(a["epistemic"]["partitions"]["E1"], [[0], [1], [2]])
        self.assertEqual(a["epistemic"]["separators"]["E0_E1"]["path"]["word"], ["g:a"])
        c["gestures"][0]["next"] = [["if", ["lt", ["x", 0], "2"], ["+", ["x", 0], "1"], "0"]]
        a = isolated(c)["audits"][0]
        self.assertEqual(a["epistemic"]["partitions"]["E1"], [[0, 1], [2]])
        self.assertEqual(a["epistemic"]["partitions"]["E2"], [[0], [1], [2]])
        self.assertEqual(a["epistemic"]["separators"]["E1_E2"]["word"], ["g:a"])

    def test_strict_input_types_and_closed_fields(self):
        variants = []
        c = tiny(); c["grid"] = "2/2"; variants.append(c)
        c = tiny(); c["grid"] = "0"; variants.append(c)
        c = tiny(); c["unknown_field"] = True; variants.append(c)
        c = tiny(); c["space"]["ambient"] = ["eq", True, "1"]; variants.append(c)
        c = tiny(); c["observation"] = [["/", "1", "0"]]; variants.append(c)
        c = tiny(); c["space"]["axes"] = [["1", "0"]]; variants.append(c)
        c = tiny(); c["universe"].append(copy.deepcopy(c["universe"][0])); variants.append(c)
        for c in variants:
            with self.assertRaises(RuntimeError):
                isolated(c)

    def test_short_circuit_does_not_evaluate_dead_division(self):
        c = tiny()
        c["space"]["ambient"] = ["or", True, ["eq", ["/", "1", "0"], "0"]]
        c["observation"] = [["if", True, ["x", 0], ["/", "1", "0"]]]
        a = isolated(c)["audits"][0]
        self.assertTrue(a["coverage"]["sound"])

    def test_no_float_assert_or_nonstdlib_import_in_production(self):
        for filename in ("engine.py", "checker.py"):
            tree = ast.parse((ROOT/filename).read_text())
            for node in ast.walk(tree):
                self.assertFalse(isinstance(node, ast.Assert))
                self.assertFalse(isinstance(node, ast.Constant) and type(node.value) is float)
                if isinstance(node, ast.Import):
                    self.assertTrue(all(a.name.split(".")[0] in sys.stdlib_module_names for a in node.names))
                if isinstance(node, ast.ImportFrom):
                    self.assertEqual(node.level, 0)
                    self.assertIn(node.module.split(".")[0], sys.stdlib_module_names)

    def test_checker_runs_as_only_program_file(self):
        report = isolated(tiny())
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            shutil.copy2(ROOT/"checker.py", work/"checker.py")
            (work/"input.json").write_text(json.dumps(tiny()))
            (work/"report.json").write_text(json.dumps(report))
            p = subprocess.run([sys.executable, "-I", "-O", "checker.py", "input.json", "report.json"], cwd=temp, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)

    def test_renaming_candidates_does_not_change_diagnostics(self):
        c = tiny()
        left = isolated(c)["audits"][0]
        c["id"] = "unseen-opaque-7249"
        right = isolated(c)["audits"][0]
        left.pop("id"); right.pop("id")
        self.assertEqual(left, right)

    def test_public_literal_probe_expectations(self):
        p = subprocess.run([sys.executable, "-I", str(ROOT/"test_probes.py")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)

    def test_adversarial_certificates_are_rejected(self):
        p = subprocess.run([sys.executable, "-I", str(ROOT/"forgery_suite.py")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
