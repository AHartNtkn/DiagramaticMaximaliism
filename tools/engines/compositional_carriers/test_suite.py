"""End-to-end mathematical and renaming tests for the Q106 package."""
import argparse
from copy import deepcopy
import importlib
import json
from pathlib import Path
import sys
from time import perf_counter_ns
import unittest

try:
    from . import probes
except ImportError:
    import probes


def package_module(name):
    if __package__:
        return importlib.import_module("." + name, __package__)
    return importlib.import_module(name)


def profiles(certificate, frontier=True):
    indices = certificate["frontier"] if frontier else range(len(certificate["candidates"]))
    return {(tuple(certificate["candidates"][i]["cost"]),
             tuple(certificate["candidates"][i]["grammar"])) for i in indices}


def geometries(certificate, joint):
    reports = {r["id"]: r for r in certificate["structure"]["sorts"]}
    factors = {(f["sort"], f["quotient"]): f for f in certificate["factors"]}
    result = []
    for selected in joint["sorts"]:
        report = reports[selected["id"]]
        decomposition = report["decompositions"][selected["decomposition"]]
        for q, c in zip(decomposition["quotients"], selected["carriers"]):
            carrier = factors[(selected["id"], q)]["candidates"][c]
            result.append((selected["id"], carrier["family"], carrier["dimension"],
                           report["congruences"][q]["quotient_size"]))
    return result


def assert_no_floats(test, value):
    test.assertNotIsInstance(value, float)
    if isinstance(value, dict):
        for child in value.values():
            assert_no_floats(test, child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            assert_no_floats(test, child)


class EndToEndTests(unittest.TestCase):
    specs = None
    certificates = None
    observations = None

    @classmethod
    def setUpClass(cls):
        cls.engine = package_module("engine")
        cls.checker = package_module("checker")
        cls.specs = probes.all_probes()
        cls.certificates = {}
        cls.observations = {}
        for name, spec in cls.specs.items():
            start = perf_counter_ns()
            certificate = cls.engine.compile_spec(spec)
            compile_ns = perf_counter_ns() - start
            start = perf_counter_ns()
            if cls.checker.check(spec, certificate) is not True:
                raise AssertionError("checker must return True for " + name)
            check_ns = perf_counter_ns() - start
            cls.certificates[name] = certificate
            cls.observations[name] = {"compile_ns": compile_ns, "check_ns": check_ns,
                                      "total_elements": sum(len(s["elements"]) for s in spec["sorts"]),
                                      "joint_candidates": len(certificate["candidates"]),
                                      "frontier_witnesses": len(certificate["frontier"]),
                                      "frontier_profiles": len(profiles(certificate))}

    def test_every_probe_has_checked_candidates_and_exact_arithmetic(self):
        for name, certificate in self.certificates.items():
            with self.subTest(probe=name):
                self.assertTrue(certificate["candidates"])
                self.assertTrue(certificate["frontier"])
                assert_no_floats(self, self.specs[name])
                assert_no_floats(self, certificate)

    def test_product_factors_succeed_where_identity_catalogue_fails(self):
        for name, m in (("heterogeneous_product12", 1), ("heterogeneous_product48", 3)):
            certificate = self.certificates[name]
            report = certificate["structure"]["sorts"][0]
            n = 6 * (1 << m)
            identity = next(i for i, q in enumerate(report["congruences"])
                            if q["quotient_size"] == n)
            factor = next(f for f in certificate["factors"] if f["quotient"] == identity)
            self.assertEqual(factor["candidates"], [])
            self.assertEqual(len(report["congruences"]), 3 * (1 << m))
            self.assertTrue(any(d["direct"] and len(d["quotients"]) == 2 and
                                sorted(report["congruences"][q]["quotient_size"]
                                       for q in d["quotients"]) == sorted([1 << m, 6])
                                for d in report["decompositions"]))
            joint = [c for c in certificate["candidates"]
                     if c["cost"][0] == m + 3 and c["cost"][1] == -6]
            self.assertTrue(joint)
            self.assertTrue(any("permutation" in {g[1] for g in geometries(certificate, c)} and
                                {g[1] for g in geometries(certificate, c)} &
                                {"boolean", "birkhoff", "chain"} for c in joint))

    def test_symmetry_action_is_absorbed_by_permutation_coordinates(self):
        certificate = self.certificates["symmetry_on_boolean"]
        self.assertEqual(max(-c["cost"][2] for c in certificate["candidates"]), 1)
        native = [c for c in certificate["candidates"] if c["cost"][2] == -1]
        self.assertTrue(any(c["cost"][0] == 6 for c in native))
        self.assertTrue(any(any(component["kind"] == "permute"
                                    for law in c["cross"] if law["plan"] is not None
                                    for component in law["plan"]["components"])
                            for c in native))

    def test_greedy_conflict_is_the_exact_four_versus_five_profile(self):
        spec = self.specs["greedy_cycle"]
        certificate = self.certificates["greedy_cycle"]
        action = next(op for op in spec["operations"] if len(set(op["inputs"] + [op["output"]])) > 1)
        target = action["output"]
        scalar, lifted = [], []
        for candidate in certificate["candidates"]:
            dim = sum(g[2] for g in geometries(certificate, candidate) if g[0] == target)
            if dim == 1:
                scalar.append(candidate)
                self.assertEqual(candidate["cost"][2], 0)
            if dim == 2 and candidate["cost"][2] == -1:
                lifted.append(candidate)
        self.assertTrue(scalar)
        self.assertTrue(lifted)
        frontier = [certificate["candidates"][i] for i in certificate["frontier"]]
        self.assertTrue(any(c["cost"][0] == 4 and c["cost"][2] == 0 for c in frontier))
        self.assertTrue(any(c["cost"][0] == 5 and c["cost"][2] == -1 for c in frontier))

    def test_relational_lifting_rejects_the_middle_chain_value(self):
        certificate = self.certificates["relational_failure"]
        report = certificate["structure"]["sorts"][0]
        qs = report["congruences"]
        indices = [next(i for i, q in enumerate(qs) if q["partition"] == p)
                   for p in ([0, 0, 1], [0, 1, 1])]
        decomposition = next(d for d in report["decompositions"]
                             if d["quotients"] == sorted(indices))
        self.assertFalse(decomposition["direct"])
        self.assertFalse(decomposition["relations"][0]["lifts"])
        self.assertEqual(decomposition["relations"][0]["witness"], [1])
        self.assertTrue(all(qs[i]["si"] for i in indices))
        self.assertTrue(any(d["relations"][0]["lifts"] for d in report["decompositions"]))

    def test_fano_incidence_and_native_collineations(self):
        certificate = self.certificates["fano_incidence"]
        report = certificate["structure"]["sorts"][0]
        self.assertEqual(len(report["congruences"]), 2)
        self.assertTrue(any(c["cost"][0] == 3 and c["cost"][1] == -3
                            for c in certificate["candidates"]))
        self.assertTrue(any(g[1] == "projective"
                            for c in certificate["candidates"] for g in geometries(certificate, c)))

    def test_affine_field_positive_and_nonaffine_control(self):
        spec = self.specs["affine_field_control"]
        certificate = self.certificates["affine_field_control"]
        cross = [op for op in spec["operations"]
                 if any(s != op["output"] for s in op["inputs"])]
        square = next(op for op in cross if len(set(op["table"])) < 3)
        self.assertEqual(max(-c["cost"][2] for c in certificate["candidates"]), 1)
        for candidate in certificate["candidates"]:
            law = next(c for c in candidate["cross"] if c["id"] == square["id"])
            self.assertIsNone(law["plan"])
        self.assertTrue(any(not d["descends"] for d in certificate["structure"]["cross_descent"]))

    def test_singleton_and_empty_relation_remain_exact(self):
        certificate = self.certificates["singleton_control"]
        self.assertTrue(all(c["cost"][0] == 0 for c in certificate["candidates"]))
        report = certificate["structure"]["sorts"][0]
        self.assertEqual(len(report["congruences"]), 1)
        self.assertFalse(report["congruences"][0]["si"])
        self.assertTrue(report["decompositions"][0]["relations"][0]["lifts"])

    def test_frontier_is_exact_under_the_declared_partial_order(self):
        for name, certificate in self.certificates.items():
            candidates = certificate["candidates"]

            def dominates(a, b):
                ga, gb = set(a["grammar"]), set(b["grammar"])
                return (ga <= gb and all(x <= y for x, y in zip(a["cost"], b["cost"]))
                        and (ga < gb or a["cost"] != b["cost"]))

            expected = {i for i, c in enumerate(candidates)
                        if not any(dominates(other, c) for other in candidates)}
            self.assertEqual(set(certificate["frontier"]), expected, name)

    def test_randomized_full_reindexing_and_symbol_reordering(self):
        for index, (name, spec) in enumerate(self.specs.items()):
            with self.subTest(probe=name):
                renamed = probes.rename_spec(spec, 93061 + index)
                certificate = self.engine.compile_spec(renamed)
                self.assertIs(self.checker.check(renamed, certificate), True)
                self.assertEqual(profiles(certificate), profiles(self.certificates[name]))
                self.assertEqual(profiles(certificate, False), profiles(self.certificates[name], False))

    def test_additional_small_renaming_properties(self):
        for seed in (17, 281, 1907):
            for name in ("greedy_cycle", "relational_failure", "affine_field_control"):
                renamed = probes.rename_spec(self.specs[name], seed)
                certificate = self.engine.compile_spec(renamed)
                self.assertIs(self.checker.check(renamed, certificate), True)
                self.assertEqual(profiles(certificate), profiles(self.certificates[name]))

    def test_checker_rejects_a_false_affine_equation(self):
        name = "affine_field_control"
        certificate = deepcopy(self.certificates[name])
        component = next(component for c in certificate["candidates"]
                         for law in c["cross"] if law["plan"] is not None
                         for component in law["plan"]["components"]
                         if component["kind"] == "affine")
        component["offset"][0] = (component["offset"][0] + 1) % 3
        with self.assertRaises(ValueError):
            self.checker.check(self.specs[name], certificate)

    def test_checker_rejects_noninjective_labels(self):
        name = "affine_field_control"
        certificate = deepcopy(self.certificates[name])
        carrier = next(c for f in certificate["factors"] for c in f["candidates"]
                       if len(c["coordinates"]) > 1)
        carrier["coordinates"][1] = deepcopy(carrier["coordinates"][0])
        with self.assertRaises(ValueError):
            self.checker.check(self.specs[name], certificate)

    def test_checker_rejects_an_omitted_pareto_frontier(self):
        name = "greedy_cycle"
        certificate = deepcopy(self.certificates[name])
        certificate["frontier"] = []
        with self.assertRaises(ValueError):
            self.checker.check(self.specs[name], certificate)

    def test_malformed_table_is_rejected_before_discovery(self):
        spec = deepcopy(self.specs["relational_failure"])
        spec["operations"][0]["table"].pop()
        with self.assertRaises(ValueError):
            self.engine.compile_spec(spec)


def write_checked_probes(directory, result):
    destination = Path(directory)
    destination.mkdir(parents=True, exist_ok=True)
    for name, spec in EndToEndTests.specs.items():
        for suffix, value in ((".json", spec),
                              (".certificate.json", EndToEndTests.certificates[name])):
            (destination / (name + suffix)).write_text(
                json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    verification = {
        "schema": "q106.verification/1", "tests_run": result.testsRun,
        "failures": len(result.failures), "errors": len(result.errors),
        "checked": result.wasSuccessful(),
        "renaming_cases": len(EndToEndTests.specs) + 9,
        "timing_unit": "integer_nanoseconds",
        "timing_scope": "Observed once during this run; no performance threshold is asserted.",
        "probes": EndToEndTests.observations,
        "frontier_profiles": {
            name: [{"cost": list(cost), "grammar": list(grammar)}
                   for cost, grammar in sorted(profiles(certificate))]
            for name, certificate in EndToEndTests.certificates.items()},
    }
    (destination / "VERIFICATION.json").write_text(
        json.dumps(verification, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-probes", metavar="DIRECTORY",
                        help="write raw probes, checked certificates and VERIFICATION.json after passing tests")
    parser.add_argument("--integration-only", action="store_true",
                        help="run this module without the smaller independent unit-test modules")
    args = parser.parse_args(argv)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    if not args.integration_only:
        for module_path in sorted(Path(__file__).parent.glob("test_*.py")):
            if module_path.stem != "test_suite":
                suite.addTests(loader.loadTestsFromModule(package_module(module_path.stem)))
    suite.addTests(loader.loadTestsFromTestCase(EndToEndTests))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        return 1
    if args.write_probes:
        write_checked_probes(args.write_probes, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
