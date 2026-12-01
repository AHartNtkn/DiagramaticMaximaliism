"""Independent LP certificate verification and forged-certificate rejection."""
from fractions import Fraction
import copy
import importlib.util
import pathlib
import random
import unittest


_validator_path = pathlib.Path(__file__).with_name("lp_validator.py")
_validator_spec = importlib.util.spec_from_file_location("q73_standalone_lp_validator", _validator_path)
_validator = importlib.util.module_from_spec(_validator_spec)
_validator_spec.loader.exec_module(_validator)
LPCertificateError = _validator.LPValidationError
verify_lp_result = _validator.validate_lp_analysis
verify_lp_dependencies = _validator.validate_lp_dependencies


class IndependentLPCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = pathlib.Path(__file__).with_name("lp_backend.py")
        spec = importlib.util.spec_from_file_location("lp_independent_certificate_producer", path)
        cls.producer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.producer)

    def test_complete_faces_degenerate_and_unbounded(self):
        cases = [
            {"A": [], "b": [], "c": [0, 0]},
            {"A": [[1, 2]], "b": [3], "c": [1, 2]},
            {"A": [[1, 2], [-1, -2]], "b": [3, -1], "c": [0, 0]},
            {"A": [[1, 2], [-1, -2]], "b": [3, -3], "c": [0, 0]},
            {"A": [[1, 0], [0, 1], [-1, -1]], "b": [0, 0, 0], "c": [1, 1]},
            {"A": [[0, 0], [0, 0]], "b": [0, -1], "c": [0, 0]},
            {"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [0, 1]},
            {"A": [[1, 1], [-2, -2], [3, 3]], "b": [1, 0, 3], "c": [1, 1]},
        ]
        for model in cases:
            with self.subTest(model=model):
                self.assertTrue(verify_lp_result(model, self.producer.analyze(model)))

    def test_randomized_status_and_complete_face_certificates(self):
        rng = random.Random(730173)
        for trial in range(150):
            m = rng.randrange(9)
            model = {"A": [[str(Fraction(rng.randrange(-4, 5), rng.randrange(1, 4))) for _ in range(2)] for _ in range(m)], "b": [str(Fraction(rng.randrange(-5, 6), rng.randrange(1, 4))) for _ in range(m)], "c": [str(Fraction(rng.randrange(-3, 4), rng.randrange(1, 4))) for _ in range(2)]}
            with self.subTest(trial=trial, model=model):
                self.assertTrue(verify_lp_result(model, self.producer.analyze(model)))

    def test_universal_dependencies_and_every_strict_invariance_alternative(self):
        rng = random.Random(730273)
        cases = [
            {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]},
            {"A": [[1, 2], [-1, -2]], "b": [3, -3], "c": [0, 0]},
            {"A": [[1, 0], [0, 1], [-1, -1]], "b": [0, 0, 0], "c": [1, 1]},
            {"A": [[0, 0], [1, 0]], "b": [0, 1], "c": [1, 0]},
        ]
        for _ in range(25):
            A = [[1, 0], [-1, 0], [0, 1], [0, -1]] + [[rng.randrange(-3, 4), rng.randrange(-3, 4)] for _ in range(rng.randrange(4))]
            b = [2, 2, 2, 2] + [rng.randrange(4) for _ in range(len(A) - 4)]
            cases.append({"A": A, "b": b, "c": [rng.randrange(-2, 3), rng.randrange(-2, 3)]})
        for trial, model in enumerate(cases):
            index = trial % len(model["A"])
            with self.subTest(trial=trial):
                certificate = self.producer.dependencies(model, index)
                self.assertTrue(verify_lp_dependencies(model, index, certificate))

    def test_rejects_forged_status_face_and_dependency_certificates(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]}
        valid = self.producer.analyze(model)
        fake = copy.deepcopy(valid)
        fake["primal"]["optimal_face"]["generators"] = []
        with self.assertRaises(LPCertificateError):
            verify_lp_result(model, fake)
        fake = copy.deepcopy(valid)
        fake["dual"]["rays"] = []
        with self.assertRaises(LPCertificateError):
            verify_lp_result(model, fake)
        valid_dep = self.producer.dependencies(model, 0)
        fake = copy.deepcopy(valid_dep)
        fake["dependent"]["dual_coordinates"].remove(1)
        with self.assertRaises(LPCertificateError):
            verify_lp_dependencies(model, 0, fake)
        fake = copy.deepcopy(valid_dep)
        fake["critical_values"] = []
        with self.assertRaises(LPCertificateError):
            verify_lp_dependencies(model, 0, fake)
        fake = copy.deepcopy(valid_dep)
        entry = next(v for v in fake["invariance_certificates"].values() if v["kind"] == "strict_fourier_motzkin_alternatives" and v["tests"])
        entry["tests"][0]["certificate"]["multipliers"] = ["0"] * len(entry["tests"][0]["certificate"]["multipliers"])
        with self.assertRaises(LPCertificateError):
            verify_lp_dependencies(model, 0, fake)

    def test_no_base_and_arbitrary_supplied_optimal_pair(self):
        infeasible = {"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]}
        self.assertTrue(verify_lp_dependencies(infeasible, 0, self.producer.dependencies(infeasible, 0)))
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [0, 0, 1, 0], "c": [1, 0]}
        witness = {"x": [0, "1/3"], "y": [3, 2, 0, 0]}
        self.assertTrue(verify_lp_dependencies(model, 0, self.producer.dependencies(model, 0, witness)))

    def test_standalone_validator_rejects_extra_missing_noncanonical_fields(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]}
        analysis = self.producer.analyze(model)
        dependencies = [self.producer.dependencies(model, 0)]
        self.assertTrue(_validator.validate_lp_certificate(model, analysis, dependencies, [0]))
        self.assertTrue(_validator.validate_lp_certificate(model, analysis, {"0": dependencies[0]}, [0]))
        fake = copy.deepcopy(analysis)
        fake["dual"]["unproved_tag"] = "accepted"
        with self.assertRaises(LPCertificateError):
            verify_lp_result(model, fake)
        fake = copy.deepcopy(analysis)
        del fake["coupling"]["law"]
        with self.assertRaises(LPCertificateError):
            verify_lp_result(model, fake)
        fake = copy.deepcopy(analysis)
        fake["primal"]["value"] = "1/1"
        with self.assertRaises(LPCertificateError):
            verify_lp_result(model, fake)
        fake = copy.deepcopy(dependencies[0])
        fake["cells"][0]["trusted"] = True
        with self.assertRaises(LPCertificateError):
            verify_lp_dependencies(model, 0, fake)
        with self.assertRaises(LPCertificateError):
            _validator.validate_lp_certificate(model, analysis, dependencies, [])

    def test_independent_nearest_lift_kkt_certificates(self):
        self.assertTrue(hasattr(_validator, "validate_lp_lift"), "Independent Euclidean KKT validator is missing")
        rng = random.Random(730373)
        cases = [
            ({"A": [], "b": [], "c": [0, 0]}, {"x": ["1/3", "-2/5"], "y": []}),
            ({"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]}, {"x": [0, 0], "y": [1, 0]}),
            ({"A": [[1, 0], [1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 1, 0, 0, 0], "c": [1, 0]}, {"x": [0, 0], "y": [0, 0, 0, 0, 0]}),
        ]
        for _ in range(35):
            A = [[1, 0], [-1, 0], [0, 1], [0, -1]] + [[rng.randrange(-3, 4), rng.randrange(-3, 4)] for _ in range(rng.randrange(4))]
            model = {"A": A, "b": [2, 2, 2, 2] + [rng.randrange(4) for _ in range(len(A) - 4)], "c": [rng.randrange(-2, 3), rng.randrange(-2, 3)]}
            witness = {"x": [str(Fraction(rng.randrange(-4, 5), rng.randrange(1, 4))) for _ in range(2)], "y": [str(Fraction(rng.randrange(-3, 4), rng.randrange(1, 4))) for _ in A]}
            cases.append((model, witness))
        for model, witness in cases:
            claim = self.producer.lift(model, witness, {"metric": "euclidean"})
            self.assertTrue(_validator.validate_lp_lift(model, self.producer.analyze(model), witness, claim))

    def test_rejects_optimal_but_non_nearest_pair_and_forged_kkt(self):
        self.assertTrue(hasattr(_validator, "validate_lp_lift"), "Independent Euclidean KKT validator is missing")
        model = {"A": [[1, 1], [-1, 0], [0, -1]], "b": [1, 0, 0], "c": [1, 1]}
        witness = {"x": [0, 0], "y": [1, 0, 0]}
        analysis = self.producer.analyze(model)
        valid = self.producer.lift(model, witness, {"metric": "euclidean"})
        fake = copy.deepcopy(valid)
        fake["witness"]["x"] = ["1", "0"]
        fake["primal_kkt"]["point"] = ["1", "0"]
        fake["distance_squared"] = "1"
        fake["primal_kkt"]["distance_squared"] = "1"
        self.assertTrue(self.producer.membership(model, fake["witness"]["x"], fake["witness"]["y"])["valid"])
        with self.assertRaises(LPCertificateError):
            _validator.validate_lp_lift(model, analysis, witness, fake)
        fake = copy.deepcopy(valid)
        fake["primal_kkt"]["equality_multipliers"] = ["0"]
        with self.assertRaises(LPCertificateError):
            _validator.validate_lp_lift(model, analysis, witness, fake)
        fake = copy.deepcopy(valid)
        fake["classification"] = "unique_sync"
        with self.assertRaises(LPCertificateError):
            _validator.validate_lp_lift(model, analysis, witness, fake)

    def test_validator_uses_portable_rational_input_grammar(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]}
        for value in (9007199254740992, "1_000", "١", "１２", "\u00851\u0085", "1\u0085/2", "\ufeff1\ufeff", "\x1c1\x1c", "1\x1c/2"):
            fake = copy.deepcopy(model)
            fake["b"][0] = value
            with self.subTest(value=value), self.assertRaises(LPCertificateError):
                _validator._lpv_model_schema(fake)
        model["b"] = ["1/-2", 2, 1, 0]
        analysis = self.producer.analyze(model)
        self.assertTrue(verify_lp_result(model, analysis))


if __name__ == "__main__":
    unittest.main()
