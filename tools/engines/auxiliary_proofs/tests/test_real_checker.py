"""Independent source binding, sign guards, and isolated real-proof replay."""

import copy
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from check_real_part import verify_real
from real import discover


def real_claim(left, right, variables=None, relation="ge"):
    return {"kind": "real", "variables": variables or {"a": "nonnegative", "b": "nonnegative"},
            "hypotheses": [], "conclusion": {"rel": relation, "left": left, "right": right}}


def weighted_claim(weight=None, reverse=False):
    if weight is None:
        alpha, beta = "w", ["add", 1, ["mul", -1, "w"]]
        variables = {"a": "nonnegative", "b": "nonnegative", "w": ["interval", 0, 1]}
    else:
        alpha, beta = str(weight), str(1 - weight)
        variables = {"a": "nonnegative", "b": "nonnegative"}
    mean = ["add", ["mul", alpha, "a"], ["mul", beta, "b"]]
    root = ["sqrt", ["add", ["mul", alpha, ["pow", "a", 2]], ["mul", beta, ["pow", "b", 2]]]]
    return real_claim(mean if reverse else root, root if reverse else mean, variables)


def source_fixtures():
    am = real_claim(["mul", "1/2", ["add", "a", "b"]], ["sqrt", ["mul", "a", "b"]])
    rms = real_claim(["sqrt", ["mul", "1/2", ["add", ["pow", "a", 2], ["pow", "b", 2]]]],
                     ["mul", "1/2", ["add", "a", "b"]])
    xs, ys = ["x0", "x1", "x2"], ["y0", "y1", "y2"]
    norm_x, norm_y = ["add"] + [["pow", name, 2] for name in xs], ["add"] + [["pow", name, 2] for name in ys]
    dot = ["add"] + [["mul", x, y] for x, y in zip(xs, ys)]
    cauchy = real_claim(["mul", norm_x, norm_y], ["pow", dot, 2], {name: "real" for name in xs + ys})
    young = real_claim(["add", ["mul", "1/3", ["pow", "a", 3]], ["mul", "2/3", ["pow", "b", "3/2"]]], ["mul", "a", "b"])
    geometric = real_claim(["add", ["mul", "1/3", "a"], ["mul", "2/3", "b"]],
                           ["mul", ["pow", "a", "1/3"], ["pow", "b", "2/3"]])
    false = real_claim(["mul", "a", "b"], ["mul", "1/2", ["add", ["pow", "a", 2], ["pow", "b", 2]]])
    return {"am": am, "rms": rms, "weighted": weighted_claim(),
            "fixed": weighted_claim(Fraction(1, 3)), "cauchy": cauchy,
            "young": young, "geometric": geometric, "false": false,
            "false_root": weighted_claim(Fraction(1, 5), reverse=True)}


def renamed(value, replacements):
    if isinstance(value, str):
        return replacements.get(value, value)
    if isinstance(value, list):
        return [renamed(item, replacements) for item in value]
    if isinstance(value, dict):
        return {replacements.get(key, key): renamed(item, replacements) for key, item in value.items()}
    return value


class IndependentRealCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.claims = source_fixtures()
        cls.results = {key: discover(claim) for key, claim in cls.claims.items()}

    def test_nine_generated_constructions_and_refutations(self):
        self.assertEqual(len(self.claims), 9)
        for key, claim in self.claims.items():
            with self.subTest(case=key):
                result = self.results[key]
                self.assertEqual(result["status"], "counterexample" if key.startswith("false") else "proved")
                verify_real(claim, result["certificate"], result["status"])

    def test_all_nine_replay_with_python_isolation_and_no_generator(self):
        source = (ROOT / "check_real_part.py").read_text()
        source += '\nif __name__ == "__main__":\n import json,sys\n data=json.load(open(sys.argv[1]))\n verify_real(data["claim"],data["certificate"],data["status"])\n print("verified")\n'
        with tempfile.TemporaryDirectory(prefix="q62-real-check-") as directory:
            path = Path(directory)
            (path / "checker.py").write_text(source)
            for key, claim in self.claims.items():
                with self.subTest(case=key):
                    (path / "proof.json").write_text(json.dumps({"claim": claim, **self.results[key]}))
                    result = subprocess.run([sys.executable, "-I", "checker.py", "proof.json"], cwd=path,
                                            text=True, capture_output=True, timeout=20)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), "verified")

    def test_twenty_one_source_geometry_and_power_binding_mutations(self):
        mutations = [
            ("am", lambda c, r: r["certificate"]["geometry"].__setitem__("root_radicand", ["add", 1, r["certificate"]["geometry"]["root_radicand"]])),
            ("am", lambda c, r: r["certificate"]["geometry"].__setitem__("family", "hyperbola")),
            ("am", lambda c, r: r["certificate"]["geometry"].__setitem__("sheared", True)),
            ("am", lambda c, r: r["certificate"]["geometry"]["inverse_map"].__setitem__(0, 0)),
            ("am", lambda c, r: r["certificate"]["geometry"].__setitem__("transformed", 0)),
            ("am", lambda c, r: r["certificate"].__setitem__("residual", 0)),
            ("am", lambda c, r: r["certificate"]["geometry"]["pythagorean"].__setitem__("long_squared", 0)),
            ("am", lambda c, r: c["variables"].__setitem__("a", "real")),
            ("am", lambda c, r: r.__setitem__("status", "counterexample")),
            ("young", lambda c, r: r["certificate"].__setitem__("coordinate_exponents", [-1, 1])),
            ("young", lambda c, r: r["certificate"].__setitem__("p", 2)),
            ("young", lambda c, r: r["certificate"]["lift"].__setitem__("quotient", 0)),
            ("young", lambda c, r: r["certificate"]["lift"].__setitem__("residual", 0)),
            ("young", lambda c, r: r["certificate"]["geometry"]["areas"].__setitem__(0, 0)),
            ("young", lambda c, r: r["certificate"]["geometry"].__setitem__("curve_exponent", 99)),
            ("false", lambda c, r: r["certificate"].__setitem__("left", 999)),
            ("false", lambda c, r: r["certificate"]["geometry"]["left"][1].__setitem__(0, 999)),
            ("false", lambda c, r: c["hypotheses"].append({"rel": "eq", "left": "a", "right": "b"})),
            ("false", lambda c, r: r["certificate"]["point"].__setitem__("a", True)),
            ("weighted", lambda c, r: c["variables"].__setitem__("w", ["interval", -1, 2])),
            ("geometric", lambda c, r: r["certificate"]["geometry"]["rectangle"].__setitem__(0, "a")),
        ]
        self.assertEqual(len(mutations), 21)
        for index, (key, mutate) in enumerate(mutations):
            with self.subTest(mutation=index, case=key):
                claim, result = copy.deepcopy((self.claims[key], self.results[key]))
                mutate(claim, result)
                with self.assertRaises(ValueError):
                    verify_real(claim, result["certificate"], result["status"])

    def test_symbolic_weight_proof_includes_both_degenerate_endpoints(self):
        for endpoint in (0, 1):
            claim = copy.deepcopy(self.claims["weighted"])
            claim["variables"]["w"] = ["interval", endpoint, endpoint]
            verify_real(claim, self.results["weighted"]["certificate"], "proved")

    def test_power_partition_requires_both_exact_complementary_predicates(self):
        for partition in [None, {}, {"below": "y<=x^(p-1)"},
                          {"below": "y>=x^(p-1)", "above": "y<=x^(p-1)"},
                          {"below": "y<=x^(p-1)", "above": "y>=x^(p-1)", "extra": "unbound"}]:
            with self.subTest(partition=partition):
                certificate = copy.deepcopy(self.results["young"]["certificate"])
                if partition is None:
                    certificate["geometry"].pop("partition")
                else:
                    certificate["geometry"]["partition"] = partition
                with self.assertRaises(ValueError):
                    verify_real(self.claims["young"], certificate, "proved")

    def test_meaningful_variable_renaming_changes_no_mathematical_contract(self):
        replacements = {"a": "length_left", "b": "length_right", "w": "mix_fraction",
                        "x0": "velocity_x", "x1": "velocity_y", "x2": "velocity_z",
                        "y0": "force_x", "y1": "force_y", "y2": "force_z"}
        for key in ("am", "weighted", "cauchy", "young", "geometric", "false_root"):
            with self.subTest(case=key):
                claim = renamed(self.claims[key], replacements)
                result = discover(claim)
                self.assertEqual(result["status"], self.results[key]["status"])
                verify_real(claim, result["certificate"], result["status"])

    def test_negative_unsquared_values_cannot_justify_square_inference(self):
        for left, right, lifting in [(-2, -1, "square"), (-1, -2, "direct")]:
            residual = left * left - right * right if lifting == "square" else left - right
            pieces = [{"weight": residual, "length": 1}]
            certificate = {"type": "real_sos", "lifting": lifting, "residual": residual, "pieces": pieces,
                           "geometry": {"kind": "pythagorean", "long_squared": left * left if lifting == "square" else left,
                                        "leg_squared": right * right if lifting == "square" else right,
                                        "altitude_squared": residual, "legs": pieces}}
            with self.assertRaises(ValueError):
                verify_real(real_claim(left, right, {"x": "real"}), certificate, "proved")

    def test_even_numerator_fractional_power_interval_minimum_is_zero(self):
        residual = ["add", ["pow", "x", "2/3"], -1]
        pieces = [{"weight": residual, "length": 1}]
        claim = real_claim(["pow", "x", "2/3"], 1, {"x": ["interval", -1, 1]})
        certificate = {"type": "real_sos", "lifting": "direct", "residual": residual, "pieces": pieces,
                       "geometry": {"kind": "pythagorean", "long_squared": ["pow", "x", "2/3"],
                                    "leg_squared": 1, "altitude_squared": residual, "legs": pieces}}
        with self.assertRaises(ValueError):
            verify_real(claim, certificate, "proved")

    def test_one_sided_residual_cannot_prove_a_false_equality(self):
        pieces = [{"weight": 1, "length": 1}]
        certificate = {"type": "real_sos", "lifting": "direct", "residual": 1, "pieces": pieces,
                       "geometry": {"kind": "pythagorean", "long_squared": 2, "leg_squared": 1,
                                    "altitude_squared": 1, "legs": pieces}}
        with self.assertRaises(ValueError):
            verify_real(real_claim(2, 1, {"x": "real"}, relation="eq"), certificate, "proved")

    def test_squared_counterexample_requires_real_nonnegative_source_sides(self):
        mutations = [lambda c, r: r["certificate"].__setitem__("left_squared", 1),
                     lambda c, r: r["certificate"]["geometry"].__setitem__("right_squared", 1),
                     lambda c, r: c["conclusion"].__setitem__("right", ["sqrt", -1]),
                     lambda c, r: c["conclusion"].__setitem__("left", -1)]
        self.assertEqual(self.results["false_root"]["certificate"]["type"], "real_square_counterexample")
        for mutate in mutations:
            claim, result = copy.deepcopy((self.claims["false_root"], self.results["false_root"]))
            mutate(claim, result)
            with self.assertRaises(ValueError):
                verify_real(claim, result["certificate"], "counterexample")

    def test_malformed_ast_domains_and_scalars_are_rejected(self):
        for mutate in [lambda c, r: c["conclusion"].__setitem__("left", ["pow", "a"]),
                       lambda c, r: c["variables"].__setitem__("a", ["interval", 1, 0]),
                       lambda c, r: c["variables"].__setitem__("@m", "real"),
                       lambda c, r: r["certificate"].__setitem__("p", 1.5),
                       lambda c, r: r["certificate"].__setitem__("p", "٣"),
                       lambda c, r: r["certificate"].__setitem__("p", "3/-2"),
                       lambda c, r: r["certificate"]["lift"].__setitem__("powers", [True, 2])]:
            claim, result = copy.deepcopy((self.claims["young"], self.results["young"]))
            mutate(claim, result)
            with self.assertRaises(ValueError):
                verify_real(claim, result["certificate"], "proved")


if __name__ == "__main__":
    unittest.main()
