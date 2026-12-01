"""Independent literal fixtures and adversarial tests for the standalone verifier."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "checker.py"


def envelope(source, result):
    document = {
        "schema": "q78-certificate-v1",
        "source": {"schema": "q78-input-v1", "systems": [source]},
        "source_sha256": "",
        "results": [result],
    }
    # A parsed JSON certificate has distinct list/dict records; do not let a
    # fixture's Python aliases turn a result-only mutation into a source edit.
    document = json.loads(json.dumps(document))
    rehash(document)
    return document


def rehash(document):
    encoded = json.dumps(document["source"], sort_keys=True,
                         separators=(",", ":"), ensure_ascii=False).encode()
    document["source_sha256"] = hashlib.sha256(encoded).hexdigest()


def transport_fixture(non_monge=False, weak=False):
    diag = [["1/2", "0"], ["0", "1/2"]]
    cross = [["0", "1/2"], ["1/2", "0"]]
    crossing = {"i": 0, "k": 1, "j": 0, "l": 1}
    cost = [["0", "1"], ["1", "0"]]
    if non_monge:
        cost = [["1", "0"], ["0", "1"]]
    if weak:
        cost = [["0", "0"], ["0", "0"]]
    plan = cross if non_monge or weak else diag
    source = {
        "id": "transport", "kind": "transport", "x": ["0", "1"],
        "y": ["0", "1"], "mu": ["1/2", "1/2"],
        "nu": ["1/2", "1/2"], "cost": cost,
    }
    result = {
        "id": "transport", "kind": "transport", "plan": plan,
        "phi": ["0", "0"], "psi": ["0", "0"], "slack": cost,
        "primal": "0", "dual": "0",
        "monge_deltas": [dict(crossing, delta="0" if weak else "-2" if non_monge else "2")],
        "strict_monge": not (weak or non_monge), "weak_monge": not non_monge,
        "crossings": [crossing] if non_monge or weak else [],
        "monotone": diag, "monotone_cost": "1" if non_monge else "0",
        "unique": None if weak else True,
        "uniqueness_basis": None if weak else "tight_forest" if non_monge else "strict_monge",
        "candidate": None,
    }
    if not (weak or non_monge):
        source["candidate"] = cross
        result["candidate"] = {
            "plan": cross, "cost": "1", "crossings": [crossing],
            "uncrossing": dict(crossing, epsilon="1/2", improvement="1", after=diag),
        }
    return envelope(source, result)


def markov_fixture(cyclic=False):
    if cyclic:
        source = {"id": "markov", "kind": "markov", "transition": [
            ["0", "1", "0"], ["0", "0", "1"], ["1", "0", "0"]],
            "stationary": ["1/3", "1/3", "1/3"]}
        result = {"id": "markov", "kind": "markov", "flux": [
            ["0", "1/3", "0"], ["0", "0", "1/3"], ["1/3", "0", "0"]],
            "stationary_next": ["1/3", "1/3", "1/3"], "stationary": True,
            "reversible": False, "currents": [
                ["0", "1/3", "-1/3"], ["-1/3", "0", "1/3"], ["1/3", "-1/3", "0"]],
            "witness": {"i": 0, "j": 1, "current": "1/3"}}
    else:
        source = {"id": "markov", "kind": "markov",
                  "transition": [["1/2", "1/2"], ["1/4", "3/4"]],
                  "stationary": ["1/3", "2/3"]}
        result = {"id": "markov", "kind": "markov",
                  "flux": [["1/6", "1/6"], ["1/6", "1/2"]],
                  "stationary_next": ["1/3", "2/3"], "stationary": True,
                  "reversible": True, "currents": [["0", "0"], ["0", "0"]],
                  "witness": None}
    return envelope(source, result)


def table_fixture(dag=False):
    source = {"id": "table", "kind": "table", "joint": [
        [["1/4"], ["1/4"]], [["1/4"], ["1/4"]]]}
    view = {"matrix": [["1/4", "1/4"], ["1/4", "1/4"]], "mass": "1",
            "row_sums": ["1/2", "1/2"], "col_sums": ["1/2", "1/2"],
            "independent": True, "minors": ["0"], "null": False,
            "rectangles": [
                {"row": 0, "col": 0, "x": "0", "y": "0", "width": "1/2", "height": "1/2", "area": "1/4"},
                {"row": 0, "col": 1, "x": "0", "y": "1/2", "width": "1/2", "height": "1/2", "area": "1/4"},
                {"row": 1, "col": 0, "x": "1/2", "y": "0", "width": "1/2", "height": "1/2", "area": "1/4"},
                {"row": 1, "col": 1, "x": "1/2", "y": "1/2", "width": "1/2", "height": "1/2", "area": "1/4"}]}
    ci = [
        {"a": "X", "b": "Y", "given": [], "independent": True,
         "strata": [{"given_values": [], "mass": "1", "minors": ["0"]}]},
        {"a": "X", "b": "Y", "given": ["Z"], "independent": True,
         "strata": [{"given_values": [0], "mass": "1", "minors": ["0"]}]},
        {"a": "X", "b": "Z", "given": [], "independent": True,
         "strata": [{"given_values": [], "mass": "1", "minors": []}]},
        {"a": "X", "b": "Z", "given": ["Y"], "independent": True,
         "strata": [{"given_values": [0], "mass": "1/2", "minors": []},
                    {"given_values": [1], "mass": "1/2", "minors": []}]},
        {"a": "Y", "b": "Z", "given": [], "independent": True,
         "strata": [{"given_values": [], "mass": "1", "minors": []}]},
        {"a": "Y", "b": "Z", "given": ["X"], "independent": True,
         "strata": [{"given_values": [0], "mass": "1/2", "minors": []},
                    {"given_values": [1], "mass": "1/2", "minors": []}]},
    ]
    result = {"id": "table", "kind": "table",
              "views": [dict(copy.deepcopy(view), z=z, orientation=o)
                        for z in [None, 0] for o in ["xy", "yx"]],
              "independences": ci, "dag": None,
              "simpson": {"defined": True, "marginal_odds_ratio": "1",
                          "conditional_odds_ratios": ["1"], "reversal": False, "direction": 0}}
    if dag:
        source["dag"] = [["X", "Z"], ["Y", "Z"]]
        separated = [True, False, False, False, False, False]
        result["dag"] = {"factorizes": True, "d_separation": [
            {"a": entry["a"], "b": entry["b"], "given": entry["given"],
             "separated": sep, "independent": True} for entry, sep in zip(ci, separated)]}
    return envelope(source, result)


def tree_fixture():
    source = {"id": "tree", "kind": "martingale", "nodes": [
        {"id": "b", "parent": "r", "prob": "1/2", "value": "1"},
        {"id": "r", "parent": None, "prob": "1", "value": "0"},
        {"id": "a", "parent": "r", "prob": "1/2", "value": "-1"}]}
    level0 = {"cut": [{"id": "r", "mass": "1", "value": "0", "moment": "0"}],
              "mass": "1", "mean": "0", "initial": "0", "balanced": True}
    level1 = {"cut": [{"id": "a", "mass": "1/2", "value": "-1", "moment": "-1/2"},
                       {"id": "b", "mass": "1/2", "value": "1", "moment": "1/2"}],
              "mass": "1", "mean": "0", "initial": "0", "balanced": True}
    result = {"id": "tree", "kind": "martingale", "nodes": [
        {"id": "a", "parent": "r", "prob": "1/2", "value": "-1", "mass": "1/2", "depth": 1, "children": []},
        {"id": "b", "parent": "r", "prob": "1/2", "value": "1", "mass": "1/2", "depth": 1, "children": []},
        {"id": "r", "parent": None, "prob": "1", "value": "0", "mass": "1", "depth": 0, "children": ["a", "b"]}],
        "forks": [{"id": "r", "child_mass": "1", "child_moment": "0", "parent_moment": "0"}],
        "levels": [level0, level1], "cut_count": "2", "tail": None}
    return envelope(source, result)


def tail_fixture():
    source = {"id": "tail", "kind": "martingale", "tail": {
        "survival": "1/2", "initial": "1", "horizon": 2}, "nodes": [
        {"id": "alive_0", "parent": None, "prob": "1", "value": "1"},
        {"id": "alive_1", "parent": "alive_0", "prob": "1/2", "value": "2"},
        {"id": "alive_2", "parent": "alive_1", "prob": "1/2", "value": "4"},
        {"id": "dead_1", "parent": "alive_0", "prob": "1/2", "value": "0"},
        {"id": "dead_2", "parent": "alive_1", "prob": "1/2", "value": "0"}]}
    result = {"id": "tail", "kind": "martingale", "nodes": [
        dict(source["nodes"][0], mass="1", depth=0, children=["alive_1", "dead_1"]),
        dict(source["nodes"][1], mass="1/2", depth=1, children=["alive_2", "dead_2"]),
        dict(source["nodes"][2], mass="1/4", depth=2, children=[]),
        dict(source["nodes"][3], mass="1/2", depth=1, children=[]),
        dict(source["nodes"][4], mass="1/4", depth=2, children=[])],
        "forks": [{"id": "alive_0", "child_mass": "1", "child_moment": "1", "parent_moment": "1"},
                  {"id": "alive_1", "child_mass": "1/2", "child_moment": "1", "parent_moment": "1"}],
        "levels": [
            {"cut": [{"id": "alive_0", "mass": "1", "value": "1", "moment": "1"}],
             "mass": "1", "mean": "1", "initial": "1", "balanced": True},
            {"cut": [{"id": "alive_1", "mass": "1/2", "value": "2", "moment": "1"},
                     {"id": "dead_1", "mass": "1/2", "value": "0", "moment": "0"}],
             "mass": "1", "mean": "1", "initial": "1", "balanced": True},
            {"cut": [{"id": "alive_2", "mass": "1/4", "value": "4", "moment": "1"},
                     {"id": "dead_1", "mass": "1/2", "value": "0", "moment": "0"},
                     {"id": "dead_2", "mass": "1/4", "value": "0", "moment": "0"}],
             "mass": "1", "mean": "1", "initial": "1", "balanced": True}],
        "cut_count": "3", "tail": [
            {"n": 0, "tail_mass": "1", "tail_value": "1", "tail_moment": "1", "stopped_mass": "0", "stopped_value": "0", "truncated_mean": "1", "limit_mean": "0", "defect": "1"},
            {"n": 1, "tail_mass": "1/2", "tail_value": "2", "tail_moment": "1", "stopped_mass": "1/2", "stopped_value": "0", "truncated_mean": "1", "limit_mean": "0", "defect": "1"},
            {"n": 2, "tail_mass": "1/4", "tail_value": "4", "tail_moment": "1", "stopped_mass": "3/4", "stopped_value": "0", "truncated_mean": "1", "limit_mean": "0", "defect": "1"}]}
    return envelope(source, result)


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checker = None
        if CHECKER.exists():
            spec = importlib.util.spec_from_file_location("independent_q78_checker", CHECKER)
            cls.checker = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.checker)

    def verifier(self):
        self.assertIsNotNone(self.checker, "the standalone exact checker has not been implemented")
        return self.checker

    def test_valid_literal_certificates_all_four_kinds(self):
        verifier = self.verifier()
        for factory in [table_fixture, transport_fixture, markov_fixture, tree_fixture, tail_fixture]:
            with self.subTest(factory=factory.__name__):
                document = factory()
                answer = verifier.validate(document, document["source"])
                self.assertTrue(answer["ok"])

    def test_every_derived_field_is_verified(self):
        verifier = self.verifier()
        for fixture in [table_fixture(True), transport_fixture(), markov_fixture(True), tree_fixture()]:
            leaves = []
            def collect(value, path):
                if isinstance(value, dict):
                    for key, child in value.items():
                        collect(child, path + [key])
                elif isinstance(value, list):
                    for index, child in enumerate(value):
                        collect(child, path + [index])
                else:
                    leaves.append((path, value))
            collect(fixture["results"][0], [])
            for path, value in leaves:
                forged = copy.deepcopy(fixture)
                cursor = forged["results"][0]
                for part in path[:-1]:
                    cursor = cursor[part]
                cursor[path[-1]] = not value if type(value) is bool else 97 if value is None else value + 7 if type(value) is int else "forged"
                with self.subTest(kind=fixture["results"][0]["kind"], path=path):
                    with self.assertRaises(ValueError):
                        verifier.validate(forged)

    def test_missing_extra_and_wrong_type_result_data_rejected(self):
        verifier = self.verifier()
        for mutate in [
            lambda r: r.update(unauthorized=True),
            lambda r: r.pop("reversible"),
            lambda r: r.update(stationary=1),
            lambda r: r["stationary_next"].append("0"),
            lambda r: r.update(witness={}),
        ]:
            document = markov_fixture()
            mutate(document["results"][0])
            with self.assertRaises(ValueError):
                verifier.validate(document)

    def test_noncanonical_input_rationals_and_source_extensions_rejected(self):
        verifier = self.verifier()
        for value in [0.5, 1, True, "2/4", "01/2", "+1/2", "1/0", "NaN", "-0", "1/2 "]:
            document = markov_fixture()
            document["source"]["systems"][0]["transition"][0][0] = value
            rehash(document)
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    verifier.validate(document)
        document = markov_fixture()
        document["source"]["systems"][0]["unchecked_claim"] = True
        rehash(document)
        with self.assertRaises(ValueError):
            verifier.validate(document)

    def test_hash_and_external_source_binding_rejected(self):
        verifier = self.verifier()
        document = markov_fixture()
        document["source_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            verifier.validate(document)
        document = markov_fixture()
        other = copy.deepcopy(document["source"])
        other["systems"][0]["title"] = "Different input"
        with self.assertRaises(ValueError):
            verifier.validate(document, other)

    def test_corrected_source_hash_does_not_bypass_external_input_binding(self):
        verifier = self.verifier()
        document = transport_fixture()
        expected_source = copy.deepcopy(document["source"])
        # Costs are supplied independently of coordinates, so this remains a
        # valid certificate for a different source after updating its hash.
        document["source"]["systems"][0]["x"][1] = "2"
        rehash(document)
        self.assertTrue(verifier.validate(document)["ok"])
        with self.assertRaisesRegex(ValueError, "source/input"):
            verifier.validate(document, expected_source)

    def test_canonical_numeric_certificate_forgeries_are_rejected(self):
        verifier = self.verifier()
        cases = [
            (transport_fixture, ["plan", 0, 0], "1/3", "marginal"),
            (transport_fixture, ["phi", 0], "1", "dual feasibility"),
            (transport_fixture, ["psi", 1], "1", "dual feasibility"),
            (transport_fixture, ["slack", 0, 0], "1", r"\.slack"),
            (transport_fixture, ["plan"], [["0", "1/2"], ["1/2", "0"]], "complementary slackness"),
            (transport_fixture, ["phi"], ["-1", "-1"], "complementary slackness"),
            (transport_fixture, ["primal"], "1", r"\.primal"),
            (transport_fixture, ["dual"], "1", r"\.dual"),
            (transport_fixture, ["candidate", "cost"], "0", r"\.candidate.cost"),
            (transport_fixture, ["candidate", "uncrossing", "epsilon"], "1/3", r"\.epsilon"),
            (transport_fixture, ["candidate", "uncrossing", "improvement"], "1/2", r"\.improvement"),
            (transport_fixture, ["candidate", "uncrossing", "after"],
             [["1/3", "1/6"], ["1/6", "1/3"]], r"\.after"),
            (table_fixture, ["views", 0, "rectangles", 0, "area"], "1/3", r"\.area"),
            (table_fixture, ["views", 0, "rectangles", 0, "width"], "1/3", r"\.width"),
            (table_fixture, ["views", 0, "rectangles", 0, "height"], "1/3", r"\.height"),
            (table_fixture, ["views", 0, "rectangles", 0, "x"], "1/3", r"\.x"),
            (table_fixture, ["independences", 0, "strata", 0, "minors", 0], "1", r"\.minors"),
            (tree_fixture, ["forks", 0, "child_moment"], "1", r"\.child_moment"),
            (tree_fixture, ["levels", 1, "mean"], "1", r"\.mean"),
            (tail_fixture, ["tail", 2, "tail_moment"], "0", r"\.tail_moment"),
        ]
        for factory, path, value, reason in cases:
            document = factory()
            cursor = document["results"][0]
            for key in path[:-1]:
                cursor = cursor[key]
            cursor[path[-1]] = value
            with self.subTest(kind=document["results"][0]["kind"], path=path):
                with self.assertRaisesRegex(ValueError, reason):
                    verifier.validate(document)

    def test_empty_system_list_and_empty_identifiers_are_rejected(self):
        verifier = self.verifier()
        document = {"schema": "q78-certificate-v1",
                    "source": {"schema": "q78-input-v1", "systems": []},
                    "source_sha256": "", "results": []}
        rehash(document)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            verifier.validate(document)
        document = markov_fixture()
        document["source"]["systems"][0]["id"] = ""
        document["results"][0]["id"] = ""
        rehash(document)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            verifier.validate(document)
        document = tree_fixture()
        document["source"]["systems"][0]["nodes"][1]["id"] = ""
        document["source"]["systems"][0]["nodes"][0]["parent"] = ""
        document["source"]["systems"][0]["nodes"][2]["parent"] = ""
        rehash(document)
        with self.assertRaisesRegex(ValueError, "nonempty"):
            verifier.validate(document)

    def test_integer_queries_are_bounded_for_exact_cross_runtime_agreement(self):
        verifier = self.verifier()
        query = {"kind": "markov", "system": "markov", "steps": 2**53}
        # A deterministic cycle makes exponentiation small even at this input.
        with self.assertRaisesRegex(ValueError, "range"):
            verifier.state(markov_fixture(True), query)
        query["steps"] = 2**53 - 1
        answer = verifier.state(markov_fixture(True), query)
        self.assertEqual(answer, {"distribution": ["1/3"] * 3, "mass": "1", "stationary": True})

    def test_stationary_state_at_largest_step_avoids_unneeded_huge_rationals(self):
        self.verifier()
        code = ("import importlib.util,json,sys; "
                f"s=importlib.util.spec_from_file_location('checker',{str(CHECKER)!r}); "
                "c=importlib.util.module_from_spec(s); s.loader.exec_module(c); "
                "print(json.dumps(c.state(json.load(sys.stdin), "
                "{'kind':'markov','system':'markov','steps':2**53-1})))")
        try:
            result = subprocess.run([sys.executable, "-I", "-B", "-c", code],
                input=json.dumps(markov_fixture()), capture_output=True, text=True, timeout=2)
        except subprocess.TimeoutExpired:
            self.fail("stationary distribution should be returned without expanding huge matrix powers")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "distribution": ["1/3", "2/3"], "mass": "1", "stationary": True})

    def test_impossible_huge_tail_horizon_is_rejected_without_enumerating_it(self):
        self.verifier()
        document = tail_fixture()
        document["source"]["systems"][0]["tail"]["horizon"] = 2**53 - 1
        rehash(document)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "certificate.json"
            path.write_text(json.dumps(document))
            try:
                result = subprocess.run([sys.executable, "-I", "-B", str(CHECKER), str(path)],
                                        capture_output=True, text=True, timeout=2)
            except subprocess.TimeoutExpired:
                self.fail("a five-node tree cannot realize this horizon; reject using node count")
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(json.loads(result.stdout)["ok"])

    def test_nonmonge_crossing_and_weak_monge_nonuniqueness_boundary(self):
        verifier = self.verifier()
        verifier.validate(transport_fixture(non_monge=True))
        weak = transport_fixture(weak=True)
        verifier.validate(weak)
        weak["results"][0]["unique"] = True
        weak["results"][0]["uniqueness_basis"] = "tight_forest"
        with self.assertRaises(ValueError):
            verifier.validate(weak)

    def test_uncrossing_state_uses_cost_and_preserves_marginals(self):
        answer = self.verifier().state(transport_fixture(), {
            "kind": "transport", "system": "transport", "plan": "candidate", "steps": 1})
        self.assertEqual(answer, {"plan": [["1/2", "0"], ["0", "1/2"]], "cost": "0",
            "row_sums": ["1/2", "1/2"], "col_sums": ["1/2", "1/2"],
            "crossings": [], "dual_gap": "0", "improvements": ["1"]})

    def test_d_connection_does_not_assert_dependence(self):
        document = table_fixture(dag=True)
        self.assertTrue(self.verifier().validate(document)["ok"])
        document["results"][0]["dag"]["d_separation"][1]["independent"] = False
        with self.assertRaises(ValueError):
            self.verifier().validate(document)

    def test_markov_state_is_exact_and_stationary_label_is_specific(self):
        answer = self.verifier().state(markov_fixture(), {
            "kind": "markov", "system": "markov", "steps": 2, "distribution": ["1", "0"]})
        self.assertEqual(answer, {"distribution": ["3/8", "5/8"], "mass": "1", "stationary": False})
        self.assertEqual(self.verifier().state(markov_fixture(True), {
            "kind": "markov", "system": "markov", "steps": 101}),
            {"distribution": ["1/3", "1/3", "1/3"], "mass": "1", "stationary": True})

    def test_tree_parent_order_and_complete_cuts(self):
        verifier = self.verifier()
        document = tree_fixture()
        for stops, level in [(["r"], 0), ([], 1)]:
            answer = verifier.state(document, {"kind": "martingale", "system": "tree", "stops": stops})
            self.assertEqual(answer, document["results"][0]["levels"][level])
        for stops in [["a"], ["r", "r"], ["unknown"]]:
            with self.assertRaises(ValueError):
                verifier.state(document, {"kind": "martingale", "system": "tree", "stops": stops})

    def test_query_types_bounds_and_unknown_fields_rejected(self):
        verifier = self.verifier()
        for query in [
            {"kind": "markov", "system": "markov", "steps": True},
            {"kind": "markov", "system": "markov", "steps": -1},
            {"kind": "markov", "system": "missing", "steps": 0},
            {"kind": "table", "system": "markov", "z": None, "orientation": "xy"},
            {"kind": "markov", "system": "markov", "steps": 0, "distribution": ["0", "0"]},
            {"kind": "markov", "system": "markov", "steps": 0, "extra": False},
        ]:
            with self.assertRaises(ValueError):
                verifier.state(markov_fixture(), query)
        for steps in [True, -1, 10001, "1"]:
            with self.assertRaises(ValueError):
                verifier.state(transport_fixture(), {"kind": "transport", "system": "transport",
                                                     "plan": "optimal", "steps": steps})

    def test_tail_family_is_bound_to_exact_finite_tree(self):
        verifier = self.verifier()
        document = tail_fixture()
        self.assertTrue(verifier.validate(document)["ok"])
        answer = verifier.state(document, {"kind": "martingale", "system": "tail",
                                          "stops": ["alive_1", "alive_0"]})
        self.assertEqual(answer, document["results"][0]["levels"][0])
        for key, value in [("horizon", 3), ("survival", "1/3"), ("initial", "2")]:
            forged = copy.deepcopy(document)
            forged["source"]["systems"][0]["tail"][key] = value
            rehash(forged)
            with self.assertRaises(ValueError):
                verifier.validate(forged)

    def test_zero_mass_conditioning_is_undefined_and_ci_ignores_it(self):
        verifier = self.verifier()
        document = table_fixture()
        for row in document["source"]["systems"][0]["joint"]:
            for cell in row:
                cell.append("0")
        rehash(document)
        result = document["results"][0]
        empty = {"matrix": [["0", "0"], ["0", "0"]], "mass": "0",
                 "row_sums": ["0", "0"], "col_sums": ["0", "0"],
                 "independent": None, "minors": [], "rectangles": [], "null": True}
        result["views"].extend(dict(empty, z=1, orientation=o) for o in ["xy", "yx"])
        result["independences"][1]["strata"].append({"given_values": [1], "mass": "0", "minors": ["0"]})
        for entry in result["independences"][2:]:
            for stratum in entry["strata"]:
                stratum["minors"] = ["0"]
        result["simpson"]["conditional_odds_ratios"].append(None)
        self.assertTrue(verifier.validate(document)["ok"])
        self.assertEqual(verifier.state(document, {"kind": "table", "system": "table",
                                                   "z": 1, "orientation": "yx"}), empty)

    def test_invalid_graph_tree_and_stationary_inputs_rejected_before_certificate(self):
        verifier = self.verifier()
        cases = [
            (table_fixture(), "dag", [["X", "Y"], ["Y", "X"]], "cycle"),
            (table_fixture(), "dag", [["X", "Y"], ["X", "Y"]], "duplicate"),
            (table_fixture(), "joint", [[["1"]], [["0"], ["0"]]], "entries"),
            (markov_fixture(), "stationary", ["1/2", "1/2"], "not stationary"),
            (transport_fixture(), "x", ["1", "0"], "strictly increasing"),
            (transport_fixture(), "candidate", [["1", "0"], ["0", "0"]], "marginal"),
        ]
        for document, key, value, message in cases:
            document["source"]["systems"][0][key] = value
            rehash(document)
            with self.subTest(key=key, value=value):
                with self.assertRaisesRegex(ValueError, message):
                    verifier.validate(document)
        for changes, message in [
            ({"value": "2"}, "martingale conditional expectation"),
            ({"prob": "0"}, "strictly positive"),
            ({"parent": "unknown"}, "unknown parent"),
            ({"parent": "b"}, "child probabilities|disconnected|cycle"),
        ]:
            document = tree_fixture()
            document["source"]["systems"][0]["nodes"][0].update(changes)
            rehash(document)
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    verifier.validate(document)

    def test_zero_marginal_transport_and_all_tight_edges_for_uniqueness(self):
        verifier = self.verifier()
        document = transport_fixture(weak=True)
        source, result = document["source"]["systems"][0], document["results"][0]
        source["mu"] = source["nu"] = ["1", "0"]
        result["plan"] = result["monotone"] = [["1", "0"], ["0", "0"]]
        result["crossings"] = []
        rehash(document)
        self.assertTrue(verifier.validate(document)["ok"])
        answer = verifier.state(document, {"kind": "transport", "system": "transport",
                                           "plan": "optimal", "steps": 0})
        self.assertEqual(answer["row_sums"], ["1", "0"])
        self.assertIsNone(result["unique"])

    def test_cli_argument_errors_are_machine_readable(self):
        self.verifier()
        result = subprocess.run([sys.executable, "-I", str(CHECKER), "--unknown-option"],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stdout.startswith('{"ok":false'), result.stdout + result.stderr)
        self.assertFalse(json.loads(result.stdout)["ok"])

    def test_cli_works_in_isolation_and_rejects_duplicate_json_keys(self):
        self.verifier()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            shutil.copyfile(CHECKER, folder / "checker.py")
            document = transport_fixture()
            (folder / "certificate.json").write_text(json.dumps(document))
            (folder / "source.json").write_text(json.dumps(document["source"]))
            (folder / "queries.json").write_text(json.dumps([
                {"kind": "transport", "system": "transport", "plan": "candidate", "steps": 1}]))
            command = [sys.executable, "-I", str(folder / "checker.py"), str(folder / "certificate.json"),
                       "--input", str(folder / "source.json"), "--states", str(folder / "queries.json")]
            result = subprocess.run(command, capture_output=True, text=True, cwd=folder)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["states"][0]["cost"], "0")
            duplicate = json.dumps(document).replace('"schema": "q78-certificate-v1"',
                '"schema": "forged", "schema": "q78-certificate-v1"', 1)
            (folder / "certificate.json").write_text(duplicate)
            result = subprocess.run(command, capture_output=True, text=True, cwd=folder)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(json.loads(result.stdout)["ok"])


if __name__ == "__main__":
    unittest.main()
