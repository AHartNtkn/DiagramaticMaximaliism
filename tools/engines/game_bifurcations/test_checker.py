"""Independent checker acceptance and adversarial tests.

The producer is a fixture generator only.  The checker itself is also executed
from a directory containing exactly checker.py and one certificate under -I.
"""
import copy
import importlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def checker():
    try:
        return importlib.import_module("checker")
    except ModuleNotFoundError:
        raise AssertionError("standalone checker implementation is missing") from None


def normal(A, B):
    return {"kind": "normal", "id": "opaque-fixture", "players": ["opaque-A", "opaque-B"],
            "strategies": [["a" + str(i) for i in range(len(A))],
                           ["b" + str(j) for j in range(len(A[0]))]],
            "A": [[str(x) for x in row] for row in A],
            "B": [[str(x) for x in row] for row in B]}


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from synth import synthesize
        from parameters import analyze_family
        cls.fixed = {}
        cls.families = {}
        for path in sorted((HERE / "controls").glob("*.json")):
            raw = json.loads(path.read_text())
            if raw["kind"] == "family":
                cls.families[path.stem] = analyze_family(raw)
            elif raw["kind"] in ("normal", "tree") and len(raw["players"]) == 2:
                cls.fixed[path.stem] = synthesize(raw)
        cls.chicken = synthesize(normal([[3, 1], [4, 0]], [[3, 4], [1, 0]]))
        cls.zero = synthesize(normal([[0, 0], [0, 0]], [[0, 0], [0, 0]]))
        cls.dominated = synthesize(normal([[3, 0], [0, 3], [1, 1]],
                                         [[0, 0], [0, 0], [0, 0]]))
        cls.rps = synthesize(normal([[0, -1, 1], [1, 0, -1], [-1, 1, 0]],
                                   [[0, 1, -1], [-1, 0, 1], [1, -1, 0]]))

    def accept(self, document):
        self.assertTrue(checker().check(document)["accepted"])

    def reject(self, document):
        with self.assertRaises((ValueError, TypeError)):
            checker().check(document)

    def test_all_raw_control_certificates(self):
        for name, doc in self.fixed.items():
            with self.subTest(control=name):
                self.accept(doc)

    def test_all_parameter_reports(self):
        for name, doc in self.families.items():
            with self.subTest(control=name):
                self.accept(doc)

    def test_three_by_three_complete_ce(self):
        self.accept(self.rps)
        self.assertEqual(self.rps["ce"]["vertices"], [["1/9"] * 9])

    def test_zero_game_continuum_is_not_finitely_many_equilibria(self):
        self.accept(self.zero)
        forged = copy.deepcopy(self.zero)
        forged["nash"]["cardinality"] = 4
        self.reject(forged)

    def test_forged_nash_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["nash"]["isolated"][0]["x"] = ["1/2", "1/2"]
        self.reject(forged)

    def test_deleted_support_cell_rejected(self):
        forged = copy.deepcopy(self.zero)
        forged["nash"]["cells"].pop()
        self.reject(forged)

    def test_omitted_ce_vertex_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["ce"]["vertices"].pop()
        self.reject(forged)

    def test_changed_ce_halfspace_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["ce"]["inequalities"][-1][0] = "100"
        self.reject(forged)

    def test_false_positive_and_nonoptimal_domination_rejected(self):
        forged = copy.deepcopy(self.zero)
        forged["domination"] = [{"player": 0, "strategy": 1,
            "weights": ["1", "0"], "margin": "1"}]
        self.reject(forged)
        forged = copy.deepcopy(self.dominated)
        forged["domination"][0]["margin"] = "1/4"
        self.reject(forged)
        forged = copy.deepcopy(self.dominated)
        forged["domination"] = []
        self.reject(forged)

    def test_wrong_welfare_and_envelope_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["welfare"]["gap"] = "0"
        self.reject(forged)
        forged = copy.deepcopy(self.dominated)
        forged["envelopes"]["row"][2]["vertices"] = [["1", "0"]]
        self.reject(forged)

    def test_altered_input_with_stale_derived_views_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["input"]["A"][0][0] = "17"
        self.reject(forged)

    def test_missing_or_extra_semantic_fields_rejected(self):
        forged = copy.deepcopy(self.chicken)
        forged["nash"]["unverified"] = True
        self.reject(forged)
        forged = copy.deepcopy(self.chicken)
        del forged["welfare"]["witness"]
        self.reject(forged)

    def test_floats_booleans_and_noncanonical_probabilities_rejected(self):
        for value in (0.5, True, "2/4"):
            forged = copy.deepcopy(self.chicken)
            forged["ce"]["vertices"][0][0] = value
            self.reject(forged)
        forged = copy.deepcopy(self.chicken)
        forged["nash"]["cells"][0]["dimension"] = False
        self.reject(forged)

    def test_omitted_subgame_and_changed_information_merge_rejected(self):
        forged = copy.deepcopy(self.fixed["information_separate"])
        forged["spe"]["subgames"].pop()
        self.reject(forged)
        forged = copy.deepcopy(self.fixed["information_separate"])
        forged["input"]["nodes"][2]["info"] = "i1"
        self.reject(forged)

    def test_spe_certification_flag_does_not_claim_inequality(self):
        separate = self.fixed["information_separate"]
        merged = self.fixed["information_merged"]
        self.assertIs(separate["spe"]["all_nash_certified_spe"], False)
        self.assertIs(merged["spe"]["all_nash_certified_spe"], True)
        self.accept(separate)
        self.accept(merged)

    def test_invalid_tree_and_imperfect_recall_rejected(self):
        forged = copy.deepcopy(self.fixed["information_separate"])
        forged["input"]["nodes"][0]["edges"][0]["to"] = "n0"
        self.reject(forged)
        forged = copy.deepcopy(self.fixed["information_merged"])
        forged["input"]["nodes"][0]["player"] = 1
        self.reject(forged)

    def test_terminal_only_tree_and_zero_probability_chance(self):
        from synth import synthesize
        raw = {"kind": "tree", "id": "terminal-only", "players": ["p", "q"],
               "root": "z", "nodes": [{"id": "z", "payoffs": ["1", "2"]}]}
        self.accept(synthesize(raw))
        raw = {"kind": "tree", "id": "zero-chance", "players": ["p", "q"],
               "root": "r", "nodes": [
                   {"id": "r", "chance": [{"prob": "0", "to": "a"}, {"prob": "1", "to": "b"}]},
                   {"id": "a", "payoffs": ["1", "-1"]}, {"id": "b", "payoffs": ["4", "2"]}]}
        certificate = synthesize(raw)
        self.accept(certificate)
        certificate["input"]["nodes"][0]["chance"][0]["prob"] = False
        self.reject(certificate)

    def test_algebraic_threshold_requires_generator_encoding(self):
        forged = copy.deepcopy(self.families["irrational_drag"])
        middle = next(p for p in forged["points"] if isinstance(p["t"], dict))
        middle["t"] = {"field": {"polynomial": ["-8", "0", "1"],
                                 "interval": ["14/5", "3"]},
                       "coefficients": ["0", "1/2"]}
        self.reject(forged)

    def test_duplicate_root_in_another_field_cannot_stall_cli(self):
        forged = copy.deepcopy(self.families["irrational_drag"])
        original = next(p for p in forged["points"] if isinstance(p["t"], dict))
        duplicate = copy.deepcopy(original)
        duplicate["t"] = {"field": {"polynomial": ["-8", "0", "1"],
                                   "interval": ["14/5", "3"]},
                         "coefficients": ["0", "1/2"]}
        forged["points"].insert(2, duplicate)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "forged.json"
            path.write_text(json.dumps(forged))
            run = subprocess.run([sys.executable, "-I", str(HERE / "checker.py"), str(path)],
                                 capture_output=True, text=True, timeout=3)
            self.assertNotEqual(run.returncode, 0)

    def test_overlapping_isolators_distinguish_opposite_roots(self):
        negative = checker().scalar({"field": {"polynomial": ["-2", "0", "1"],
                                              "interval": ["-2", "1"]},
                                     "coefficients": ["0", "1"]})
        positive = checker().scalar({"field": {"polynomial": ["-2", "0", "1"],
                                              "interval": ["-1", "2"]},
                                     "coefficients": ["0", "1"]})
        self.assertNotEqual(negative, positive)
        self.assertLess(negative, positive)

    def test_fake_bifurcation_and_deleted_projection_rejected(self):
        forged = copy.deepcopy(self.families["atlas"])
        forged["sigma"].append("1")
        self.reject(forged)
        forged = copy.deepcopy(self.families["irrational_drag"])
        forged["projection"][0]["polynomials"].pop(0)
        self.reject(forged)

    def test_invalid_root_isolator_and_omitted_root_rejected(self):
        forged = copy.deepcopy(self.families["irrational_drag"])
        for point in forged["points"]:
            if isinstance(point["t"], dict):
                point["t"]["field"]["interval"] = ["-2", "2"]
        self.reject(forged)
        forged = copy.deepcopy(self.families["irrational_drag"])
        forged["points"] = [x for x in forged["points"] if isinstance(x["t"], str)]
        self.reject(forged)

    def test_opaque_renaming_preserves_acceptance(self):
        from synth import synthesize
        raw = copy.deepcopy(self.fixed["information_separate"]["input"])
        raw["id"] = "matching-pennies? no semantic dispatch"
        raw["players"] = ["null", "<script>opaque</script>"]
        mapping = {node["id"]: "opaque-node-" + str(i)
                   for i, node in enumerate(raw["nodes"])}
        raw["root"] = mapping[raw["root"]]
        for node in raw["nodes"]:
            node["id"] = mapping[node["id"]]
            if "info" in node:
                node["info"] = "opaque-" + node["info"]
            for edge in node.get("edges", []):
                edge["action"] = "opaque-" + edge["action"]
                edge["to"] = mapping[edge["to"]]
        self.accept(synthesize(raw))

    def test_isolated_cli_accepts_without_siblings(self):
        self.assertTrue((HERE / "checker.py").is_file(), "standalone checker is missing")
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory)
            shutil.copy2(HERE / "checker.py", dest / "checker.py")
            (dest / "certificate.json").write_text(json.dumps(self.chicken))
            run = subprocess.run([sys.executable, "-I", "checker.py", "certificate.json"],
                                 cwd=dest, text=True, capture_output=True, timeout=60)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue(json.loads(run.stdout)["accepted"])
            (dest / "certificate.json").write_text(json.dumps(self.families["irrational_drag"]))
            run = subprocess.run([sys.executable, "-I", "checker.py", "certificate.json"],
                                 cwd=dest, text=True, capture_output=True, timeout=90)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue(json.loads(run.stdout)["accepted"])

    def test_raw_integers_and_noncanonical_rationals_are_normalized(self):
        from synth import synthesize
        raw = copy.deepcopy(self.chicken["input"])
        raw["A"][0][0] = 3
        raw["B"][0][0] = "3/1"
        certificate = synthesize(raw)
        self.accept(certificate)
        certificate["normal"]["A"][0][0] = "3/1"
        self.reject(certificate)

    def test_integer_chance_and_terminal_values_are_normalized(self):
        from synth import synthesize
        raw = {"kind": "tree", "id": "integer-chance", "players": ["p", "q"],
               "root": "r", "nodes": [
                   {"id": "r", "chance": [{"prob": 0, "to": "a"}, {"prob": 1, "to": "b"}]},
                   {"id": "a", "payoffs": [1, "-1/1"]}, {"id": "b", "payoffs": [4, 2]}]}
        self.accept(synthesize(raw))

    def test_empty_labels_and_duplicate_player_annotations(self):
        from synth import synthesize
        raw = copy.deepcopy(self.chicken["input"])
        raw["id"] = ""
        raw["players"] = ["", ""]
        raw["strategies"] = [["", "r"], ["", "c"]]
        self.accept(synthesize(raw))

    def test_action_order_at_an_information_set_is_not_semantic(self):
        from synth import synthesize
        raw = copy.deepcopy(self.fixed["information_merged"]["input"])
        raw["nodes"][2]["edges"].reverse()
        self.accept(synthesize(raw))

    def test_uninterpreted_metadata_on_nodes_and_edges_is_preserved(self):
        from synth import synthesize
        raw = copy.deepcopy(self.fixed["information_merged"]["input"])
        raw["nodes"][0]["annotation"] = {"x": 0.25, "visible": True}
        raw["nodes"][0]["edges"][0]["caption"] = {"stroke": 1.5}
        raw["nodes"][-1]["note"] = "terminal metadata"
        self.accept(synthesize(raw))

    def test_conflicting_node_kind_keys_are_rejected_as_kinds(self):
        forged = copy.deepcopy(self.fixed["information_merged"])
        forged["input"]["nodes"][0]["chance"] = []
        with self.assertRaisesRegex(ValueError, "kind"):
            checker().check(forged)

    def test_raw_family_endpoint_and_coefficient_normalization(self):
        from parameters import analyze_family
        raw = copy.deepcopy(self.families["atlas"]["input"])
        raw["id"] = ""
        raw["players"] = ["display", "display"]
        raw["segments"][0]["lo"] = 0
        raw["segments"][0]["hi"] = 1
        raw["segments"][0]["A"][0][0][0] = 3
        raw["segments"][0]["B"][0][1][0] = "5/1"
        raw["annotation"] = {"line_width": 1.5}
        self.accept(analyze_family(raw))


if __name__ == "__main__":
    unittest.main()
