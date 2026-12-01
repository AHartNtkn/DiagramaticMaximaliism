"""Independent-certificate trust-boundary and isolated CLI tests."""

import copy
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
CHECKER = ROOT / "checker.py"


def digest(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def base_certificate(spec):
    return {"schema": "Q77/certificate/1", "input_sha256": digest(spec), "id": spec["id"],
            "status": "realized", "objects": {}, "arrows": {}, "equations": [],
            "exact_sequences": [], "adjunctions": [], "pullbacks": [], "dimensions": []}


def c2_identity():
    spec = {"schema": "Q77/1", "id": "independent-c2", "title": "Independent C2",
            "objects": {"A": {"kind": "abelian", "labels": ["e", "a"], "zero": 0,
                               "add": [[0, 1], [1, 0]], "moduli": [2]}},
            "arrows": {"f": {"source": "A", "target": "A", "map": [0, 1]}},
            "equations": [{"id": "identity", "source": "A", "left": ["f"], "right": []}]}
    cert = base_certificate(spec)
    cert["objects"] = {"A": {"kind": "abelian", "dimension": 1, "points": [[0], [1]], "moduli": [2]}}
    cert["arrows"] = {"f": {"source": "A", "target": "A", "kind": "modular", "matrix": [[1]], "offset": [0]}}
    cert["equations"] = [{"id": "identity", "valid": True, "scope": "full_native_domain",
                          "left_matrix": [[1]], "left_offset": [0], "right_matrix": [[1]], "right_offset": [0], "witness": None}]
    return spec, cert


def nonsplit_c4():
    def cyclic(n):
        return {"kind": "abelian", "labels": [str(x) for x in range(n)], "zero": 0,
                "add": [[(x+y) % n for y in range(n)] for x in range(n)], "moduli": [n]}
    spec = {"schema": "Q77/1", "id": "independent-c4", "title": "Nonsplit C4",
            "objects": {"K": cyclic(2), "G": cyclic(4), "Q": cyclic(2)},
            "arrows": {"i": {"source": "K", "target": "G", "map": [0, 2]},
                       "p": {"source": "G", "target": "Q", "map": [0, 1, 0, 1]}},
            "exact_sequences": [{"id": "extension", "kernel": "K", "middle": "G", "quotient": "Q", "inclusion": "i", "projection": "p"}]}
    cert = base_certificate(spec)
    cert["objects"] = {key: {"kind": "abelian", "dimension": 1, "points": [[i] for i in range(len(obj["labels"]))], "moduli": obj["moduli"]} for key, obj in spec["objects"].items()}
    cert["arrows"] = {"i": {"source": "K", "target": "G", "kind": "modular", "matrix": [[2]], "offset": [0]},
                      "p": {"source": "G", "target": "Q", "kind": "modular", "matrix": [[1]], "offset": [0]}}
    cert["exact_sequences"] = [{"id": "extension", "valid": True, "injective": True, "surjective": True,
                               "image": [0, 2], "kernel": [0, 2], "fibers": [[0, 2], [1, 3]],
                               "split": False, "section": None, "transversal": [0, 1],
                               "cocycle": [[0, 0], [0, 1]], "twist_verified": True}]
    return spec, cert


def chain_adjunction():
    spec = {"schema": "Q77/1", "id": "independent-adjunction", "title": "Chain adjunction",
            "objects": {"P": {"kind": "poset", "labels": ["0", "1"], "leq": [[True, True], [False, True]]},
                        "Q": {"kind": "poset", "labels": ["0", "1", "2"], "leq": [[True, True, True], [False, True, True], [False, False, True]]}},
            "arrows": {"L": {"source": "P", "target": "Q", "map": [0, 2]},
                       "R": {"source": "Q", "target": "P", "map": [0, 0, 1]}},
            "adjunctions": [{"id": "galois", "left": "L", "right": "R"}]}
    cert = base_certificate(spec)
    cert["objects"] = {"P": {"kind": "poset", "dimension": 1, "upsets": [[1]], "points": [[0], [1]]},
                       "Q": {"kind": "poset", "dimension": 2, "upsets": [[2], [1, 2]], "points": [[0, 0], [0, 1], [1, 1]]}}
    cert["arrows"] = {"L": {"source": "P", "target": "Q", "kind": "order", "matrix": [[1], [1]], "offset": [0, 0]},
                      "R": {"source": "Q", "target": "P", "kind": "order", "matrix": [[1, 0]], "offset": [0]}}
    cert["adjunctions"] = [{"id": "galois", "valid": True, "witness": None,
                           "closure": [0, 1], "interior": [0, 0, 2], "fixed_source": [0, 1],
                           "fixed_target": [0, 2], "image_right": [0, 1], "image_left": [0, 2]}]
    return spec, cert


def rational_pullback():
    """Fiber endpoints include 1/2; raw generators have redundant coordinates."""
    spec = {"schema": "Q77/1", "id": "independent-rational-pullback", "title": "Affine fiber interval",
            "objects": {"P": {"kind": "polytope", "vertices": [[7, 11], [9, 15]]},
                        "A": {"kind": "polytope", "vertices": [[2, 1], [4, 5]]},
                        "B": {"kind": "polytope", "vertices": [[1], [3]]},
                        "C": {"kind": "polytope", "vertices": [[0], [2]]}},
            "arrows": {"p": {"source": "P", "target": "A", "images": [[3, 3], [4, 5]]},
                       "q": {"source": "P", "target": "B", "images": [[1], [3]]},
                       "f": {"source": "A", "target": "C", "images": [[0], [2]]},
                       "g": {"source": "B", "target": "C", "images": [[1], [2]]}},
            "equations": [{"id": "square", "source": "P", "left": ["p", "f"], "right": ["q", "g"]}],
            "pullbacks": [{"id": "universal", "apex": "P", "left": "A", "right": "B", "base": "C",
                           "to_left": "p", "to_right": "q", "left_to_base": "f", "right_to_base": "g"}]}
    cert = base_certificate(spec)
    cert["objects"] = {name: {"kind": "polytope", "dimension": 1, "points": [[0], [1]]} for name in spec["objects"]}
    cert["arrows"] = {name: {"source": raw["source"], "target": raw["target"], "kind": "affine",
                             "matrix": [["1/2" if name in ("p", "g") else 1]],
                             "offset": ["1/2" if name in ("p", "g") else 0]} for name, raw in spec["arrows"].items()}
    cert["equations"] = [{"id": "square", "valid": True, "scope": "full_native_domain",
                          "left_matrix": [["1/2"]], "left_offset": ["1/2"], "right_matrix": [["1/2"]],
                          "right_offset": ["1/2"], "witness": None}]
    cert["pullbacks"] = [{"id": "universal", "valid": True, "commutes": True, "injective": True, "onto": True,
                         "fiber_generators": [["1/2", 0], [1, 1]], "comparison_rank": 1}]
    return spec, cert


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        module_spec = importlib.util.spec_from_file_location("q77_independent_checker", CHECKER)
        cls.checker = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(cls.checker)
        cls.examples = {}

    def example(self, name):
        if name not in self.examples:
            input_path = ROOT / "examples" / (name + ".json")
            with tempfile.TemporaryDirectory() as temporary:
                output = pathlib.Path(temporary) / "certificate.json"
                run = subprocess.run([sys.executable, "-I", str(ROOT / "synthesizer.py"), str(input_path), "--output", str(output)], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.examples[name] = (json.loads(input_path.read_text()), json.loads(output.read_text()))
        return copy.deepcopy(self.examples[name])

    def reject(self, spec, cert):
        with self.assertRaises(ValueError):
            self.checker.verify(spec, cert)

    def test_identity_and_observations(self):
        spec, cert = c2_identity()
        observed = self.checker.verify(spec, cert)
        self.assertEqual(observed["paths"][0]["results"], [
            {"index": 0, "left": [0], "right": [0], "equal": True},
            {"index": 1, "left": [1], "right": [1], "equal": True}])

    def test_unknown_keys_rejected_at_input_and_certificate_boundaries(self):
        for area in ("input", "object", "arrow", "equation"):
            with self.subTest(area=area):
                spec, cert = c2_identity()
                target = spec if area == "input" else cert[{"object": "objects", "arrow": "arrows", "equation": "equations"}[area]]
                if area == "object": target = target["A"]
                if area == "arrow": target = target["f"]
                if area == "equation": target = target[0]
                target["unverified_extra"] = True
                cert["input_sha256"] = digest(spec)
                self.reject(spec, cert)

    def test_bool_is_not_an_integer(self):
        spec, cert = c2_identity()
        cert["objects"]["A"]["points"][1][0] = True
        self.reject(spec, cert)
        spec, cert = c2_identity()
        spec["objects"]["A"]["zero"] = False
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)

    def test_certificate_is_bound_to_input(self):
        spec, cert = c2_identity()
        spec["title"] = "Different input"
        self.reject(spec, cert)

    def test_raw_algebra_and_morphism_are_checked(self):
        spec, cert = c2_identity()
        spec["objects"]["A"]["add"][1][1] = 1
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)
        spec, cert = c2_identity()
        spec["arrows"]["f"]["map"] = [1, 0]
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)

    def test_native_map_and_commutativity_cannot_be_forged(self):
        spec, cert = c2_identity()
        cert["arrows"]["f"]["matrix"] = [[0]]
        self.reject(spec, cert)
        spec, cert = c2_identity()
        cert["equations"][0]["valid"] = False
        cert["status"] = "obstructed"
        self.reject(spec, cert)

    def test_nonsplit_extension_and_false_splitting(self):
        spec, cert = nonsplit_c4()
        self.assertFalse(self.checker.verify(spec, cert)["exact_sequences"][0]["split"])
        forged = copy.deepcopy(cert)
        forged["exact_sequences"][0]["split"] = True
        forged["exact_sequences"][0]["section"] = {"map": [0, 1], "matrix": [[1]]}
        self.reject(spec, forged)

    def test_cocycle_and_fibers_are_recomputed(self):
        spec, cert = nonsplit_c4()
        cert["exact_sequences"][0]["cocycle"][1][1] = 0
        self.reject(spec, cert)
        spec, cert = nonsplit_c4()
        cert["exact_sequences"][0]["fibers"][1] = [1]
        self.reject(spec, cert)

    def test_adjunction_and_its_ambient_coordinates(self):
        spec, cert = chain_adjunction()
        self.assertTrue(self.checker.verify(spec, cert)["adjunctions"][0]["valid"])
        cert["arrows"]["R"]["matrix"] = [[0, 1]]
        self.reject(spec, cert)
        spec, cert = chain_adjunction()
        cert["adjunctions"][0]["interior"] = [0, 1, 2]
        self.reject(spec, cert)

    def test_all_advertised_examples(self):
        expected = {"world1": "realized", "world2_inflation": "realized", "world2_adjunction": "realized",
                    "world2_bad_adjunction": "obstructed", "world3": "realized", "world3_noncommuting": "obstructed",
                    "world3_false_pullback": "obstructed"}
        for name, status in expected.items():
            with self.subTest(name=name):
                spec, cert = self.example(name)
                self.assertEqual(self.checker.verify(spec, cert)["status"], status)

    def test_any_valid_section_is_accepted_but_false_nonsplitting_is_not(self):
        spec, cert = self.example("world1")
        split = next(item for item in cert["exact_sequences"] if item["id"] == "split")
        split["section"] = {"map": [0, 3], "matrix": [[p] for p in cert["objects"]["S"]["points"][3]]}
        self.assertTrue(self.checker.verify(spec, cert)["exact_sequences"][0]["split"])
        split["split"], split["section"] = False, None
        self.reject(spec, cert)

    def test_nonexact_sequence_is_a_valid_obstruction(self):
        spec, cert = nonsplit_c4()
        spec["arrows"]["i"]["map"] = [0, 0]
        cert["input_sha256"] = digest(spec)
        cert["arrows"]["i"]["matrix"] = [[0]]
        cert["status"] = "obstructed"
        sequence = cert["exact_sequences"][0]
        sequence.update(valid=False, injective=False, image=[0], split=None, section=None,
                        transversal=None, cocycle=None, twist_verified=False)
        self.assertEqual(self.checker.verify(spec, cert)["status"], "obstructed")
        sequence["valid"] = True
        self.reject(spec, cert)

    def test_ring_laws_and_unit_preservation(self):
        spec, cert = self.example("world1")
        spec["objects"]["R6"]["multiply"][2][3] = 1
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)
        spec, cert = self.example("world1")
        spec["arrows"]["mod2"]["map"] = [0] * 6
        cert["input_sha256"] = digest(spec)
        cert["arrows"]["mod2"]["matrix"] = [[0]]
        self.reject(spec, cert)

    def test_modular_congruence_and_coordinate_bijection(self):
        spec, cert = nonsplit_c4()
        cert["arrows"]["i"]["matrix"] = [[1]]
        self.reject(spec, cert)
        spec, cert = nonsplit_c4()
        cert["objects"]["G"]["points"][3] = [1]
        self.reject(spec, cert)

    def test_raw_order_and_its_entire_upset_list(self):
        spec, cert = chain_adjunction()
        spec["objects"]["Q"]["leq"][2][0] = True
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)
        spec, cert = chain_adjunction()
        cert["objects"]["Q"]["upsets"].reverse()
        self.reject(spec, cert)
        spec, cert = chain_adjunction()
        spec["objects"]["Q"]["leq"][0][0] = 1
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)

    def test_failed_adjunction_cannot_be_relabelled(self):
        spec, cert = self.example("world2_bad_adjunction")
        self.assertEqual(self.checker.verify(spec, cert)["status"], "obstructed")
        cert["adjunctions"][0]["valid"] = True
        cert["adjunctions"][0]["witness"] = None
        cert["status"] = "realized"
        self.reject(spec, cert)

    def test_rational_full_convex_pullback_in_redundant_raw_coordinates(self):
        spec, cert = rational_pullback()
        self.assertEqual(self.checker.verify(spec, cert)["status"], "realized")
        cert["pullbacks"][0]["fiber_generators"][0] = [0, 0]
        self.reject(spec, cert)

    def test_commuting_injective_cone_may_fail_onto(self):
        spec, cert = rational_pullback()
        spec["arrows"]["p"]["images"][0] = ["7/2", 4]
        spec["arrows"]["q"]["images"][0] = [2]
        cert["input_sha256"] = digest(spec)
        cert["arrows"]["p"].update(matrix=[["1/4"]], offset=["3/4"])
        cert["arrows"]["q"].update(matrix=[["1/2"]], offset=["1/2"])
        cert["equations"][0].update(left_matrix=[["1/4"]], right_matrix=[["1/4"]], left_offset=["3/4"], right_offset=["3/4"])
        cert["pullbacks"][0].update(valid=False, onto=False)
        cert["status"] = "obstructed"
        self.assertEqual(self.checker.verify(spec, cert)["status"], "obstructed")
        cert["pullbacks"][0].update(valid=True, onto=True)
        cert["status"] = "realized"
        self.reject(spec, cert)

    def test_commuting_surjective_cone_may_fail_injectivity(self):
        spec, cert = self.example("world3_false_pullback")
        pullback = cert["pullbacks"][0]
        self.assertTrue(pullback["commutes"] and pullback["onto"])
        self.assertFalse(pullback["injective"])
        pullback.update(injective=True, valid=True, comparison_rank=cert["objects"]["P"]["dimension"])
        cert["status"] = "realized"
        self.reject(spec, cert)

    def test_affine_dependencies_and_target_hulls_are_checked(self):
        spec, cert = self.example("world3")
        spec["arrows"]["p"]["images"][3] = [0, 0]
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)
        spec, cert = rational_pullback()
        spec["arrows"]["f"]["images"][1] = [4]
        cert["arrows"]["f"]["matrix"] = [[2]]
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)

    def test_numeric_tokens_are_exact_and_strict(self):
        for value in (True, 0.5, "2/4", "1/0", "1e2"):
            with self.subTest(value=value):
                spec, cert = rational_pullback()
                cert["arrows"]["p"]["matrix"][0][0] = value
                self.reject(spec, cert)
        spec, cert = rational_pullback()
        spec["objects"]["C"]["vertices"][1][0] = "2/1"
        cert["input_sha256"] = digest(spec)
        self.assertEqual(self.checker.verify(spec, cert)["status"], "realized")

    def test_dimension_bounds_and_threshold_pattern(self):
        spec, cert = self.example("world2_inflation")
        cert["dimensions"][0]["lower"] -= 1
        self.reject(spec, cert)
        spec, cert = self.example("world2_inflation")
        spec["dimension_claims"][0]["arrows"].reverse()
        cert["input_sha256"] = digest(spec)
        self.reject(spec, cert)
        spec, cert = self.example("world2_inflation")
        cert["dimensions"][1]["individual_max"] = True
        self.reject(spec, cert)

    def test_threshold_individual_bound_rejects_an_unrelated_nonchain(self):
        spec, cert = self.example("world2_inflation")
        spec["objects"]["diamond"] = {"kind": "poset", "labels": ["0", "a", "b", "1"],
            "leq": [[True, True, True, True], [False, True, False, True],
                    [False, False, True, True], [False, False, False, True]]}
        cert["objects"]["diamond"] = {"kind": "poset", "dimension": 4,
            "upsets": [[3], [1, 3], [2, 3], [1, 2, 3]],
            "points": [[0, 0, 0, 0], [0, 1, 0, 1], [0, 0, 1, 1], [1, 1, 1, 1]]}
        cert["input_sha256"] = digest(spec)
        cert["dimensions"][0].update(upper=4, optimal=False)
        self.reject(spec, cert)

    def test_exact_sequence_profile_excludes_ring_endpoints(self):
        spec, cert = c2_identity()
        spec["objects"]["A"].update(multiply=[[0, 0], [0, 1]], one=1)
        spec["exact_sequences"] = [{"id": "ring-sequence", "kernel": "A", "middle": "A", "quotient": "A", "inclusion": "f", "projection": "f"}]
        cert["input_sha256"] = digest(spec)
        cert["status"] = "obstructed"
        cert["exact_sequences"] = [{"id": "ring-sequence", "valid": False, "injective": True,
            "surjective": True, "image": [0, 1], "kernel": [0], "fibers": [[0], [1]],
            "split": None, "section": None, "transversal": None, "cocycle": None, "twist_verified": False}]
        self.reject(spec, cert)

    def test_noncommuting_witness_is_recomputed(self):
        spec, cert = self.example("world3_noncommuting")
        equation = next(item for item in cert["equations"] if not item["valid"])
        equation["witness"]["left"] = equation["witness"]["right"]
        self.reject(spec, cert)

    def test_isolated_and_optimized_cli(self):
        spec, cert = nonsplit_c4()
        with tempfile.TemporaryDirectory() as temporary:
            p = pathlib.Path(temporary)
            (p / "input.json").write_text(json.dumps(spec))
            (p / "certificate.json").write_text(json.dumps(cert))
            for flags in (["-I"], ["-I", "-O"]):
                command = [sys.executable, *flags, str(CHECKER), str(p / "input.json"), str(p / "certificate.json"), "--observations", str(p / "observations.json")]
                run = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertTrue(json.loads(run.stdout)["valid"])
                self.assertEqual(json.loads((p / "observations.json").read_text())["id"], spec["id"])
            cert["exact_sequences"][0]["split"] = True
            (p / "certificate.json").write_text(json.dumps(cert))
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertFalse(json.loads(run.stdout)["valid"])


if __name__ == "__main__":
    unittest.main()
