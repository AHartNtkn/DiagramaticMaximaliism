"""Independent checker boundary tests with hand-derived certificates.

These fixtures do not invoke or import the compiler or checker algorithms.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECKER = Path(__file__).with_name("checker.py")


def digest(source):
    return hashlib.sha256(json.dumps(source, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()


def fixture():
    source = {"schema": "q87.enforcement/1", "id": "checker-hand-fixture",
              "rewrites": [], "regions": [], "discrete": [], "ledgers": [], "pareto": []}
    cert = {"schema": "q87.certificate/1", "id": source["id"],
            "source_sha256": "", "rewrites": [], "regions": [], "discrete": [],
            "ledgers": [], "pareto": []}
    source["rewrites"] = [{"id": "idem", "alphabet": ["a"], "mode": "synthesize",
                           "basis": [{"lhs": "aa", "rhs": "a"}],
                           "monoid": {"table": [[0, 1], [1, 1]], "identity": 0,
                                      "generators": {"a": 1}}}]
    empty = {"indices": [], "terminating": True, "measure_failure": None,
             "sound": True, "unsound_rule": None, "critical_pairs": [],
             "confluent": True, "normal_forms": ["", "a"],
             "closure": [{"m": 0, "letter": "a", "start": "a", "target": "a", "path": [], "nf": "a"},
                         {"m": 1, "letter": "a", "start": "aa", "target": "a", "path": [], "nf": "aa"}],
             "complete": False, "accepted": False}
    good = copy.deepcopy(empty)
    good.update(indices=[0], complete=True, accepted=True)
    good["closure"][1].update(path=[{"rule": 0, "position": 0}], nf="a")
    for offset in (-1, 0, 1):
        good["critical_pairs"].append({"i": 0, "j": 0, "offset": offset,
            "word": "aa" if offset == 0 else "aaa", "left": "a" if offset == 0 else "aa",
            "right": "a" if offset == 0 else "aa",
            "left_path": [] if offset == 0 else [{"rule": 0, "position": 0}],
            "right_path": [] if offset == 0 else [{"rule": 0, "position": 0}],
            "left_nf": "a", "right_nf": "a"})
    cert["rewrites"] = [{"id": "idem", "mode": "synthesize", "selected": [0], "candidates": [empty, good]}]
    interval = {"id": "interval", "pieces": [{"bounds": [[0, 1]], "inequalities": []}],
                "queries": [{"id": m, "metric": m, "x": [2]} for m in ("l2sq", "l1", "linf")]}
    source["regions"].append(interval)
    region_out = {"id": "interval", "queries": []}
    for metric in ("l2sq", "l1", "linf"):
        branch = {"point": ["1"], "value": "1", "multipliers": ["2", "0"]}
        if metric != "l2sq":
            branch.update(points=[["1"]], lp_point=["1", "1"], multipliers=["1", "0", "0", "1", "0"])
        region_out["queries"].append({"id": metric, "metric": metric, "x": ["2"], "legal": False,
            "violations": [[0]], "branches": [branch], "value": "1", "points": [["1"]],
            "unique": True, "selected": ["1"]})
    cert["regions"].append(region_out)
    source["regions"].append({"id": "flat-l1", "pieces": [{"bounds": [[0, 1], [0, 1]],
        "inequalities": [{"a": [1, 1], "b": 1, "law": "upper"},
                         {"a": [-1, -1], "b": -1, "law": "lower"}]}],
        "queries": [{"id": "face", "x": [1, 1], "metric": "l1"}]})
    cert["regions"].append({"id": "flat-l1", "queries": [{"id": "face", "x": ["1", "1"],
        "metric": "l1", "legal": False, "violations": [[0]], "value": "1", "unique": False,
        "selected": ["0", "1"], "points": [["0", "1"], ["1", "0"]],
        "branches": [{"point": ["0", "1"], "value": "1", "points": [["0", "1"], ["1", "0"]],
                      "lp_point": ["0", "1", "1", "0"],
                      "multipliers": ["1", "0", "0", "0", "0", "0", "0", "1", "0", "1", "0", "0"]}]}]})
    source["regions"].append({"id": "flat-linf", "pieces": [{"bounds": [[0, 1], [0, 1]], "inequalities": []}],
        "queries": [{"id": "face", "x": [2, "1/2"], "metric": "linf"}]})
    cert["regions"].append({"id": "flat-linf", "queries": [{"id": "face", "x": ["2", "1/2"],
        "metric": "linf", "legal": False, "violations": [[0]], "value": "1", "unique": False,
        "selected": ["1", "0"], "points": [["1", "0"], ["1", "1"]],
        "branches": [{"point": ["1", "0"], "value": "1", "points": [["1", "0"], ["1", "1"]],
                      "lp_point": ["1", "0", "1"], "multipliers": ["1", "0", "0", "0", "0", "1", "0", "0", "0"]}]}]})
    source["discrete"] = [{"id": "hamming", "metric": "hamming",
        "states": [{"id": "00", "coordinates": [0, 0]}, {"id": "01", "coordinates": [0, 1]},
                   {"id": "10", "coordinates": [1, 0]}, {"id": "11", "coordinates": [1, 1]}],
        "edges": [["00", "01"], ["01", "11"], ["00", "10"], ["10", "11"]],
        "legal": ["01", "10"], "queries": ["00", "01"]}]
    cert["discrete"] = [{"id": "hamming", "queries": [
        {"id": "00", "legal": False, "distance": 1, "nearest": ["01", "10"], "unique": False, "path": None},
        {"id": "01", "legal": True, "distance": 0, "nearest": ["01"], "unique": True, "path": None}]}]
    source["ledgers"] = [{"id": "tiers", "states": [{"id": "b", "values": [2]},
        {"id": "a", "values": [1]}, {"id": "z", "values": [0]}],
        "laws": [{"id": "A", "a": [1], "b": 2}, {"id": "L", "a": [1], "b": 1},
                 {"id": "E", "a": [1], "b": 0}, {"id": "U", "a": [1], "b": -1}],
        "native": ["b"], "local": [{"from": "b", "to": "a"}], "external": [{"from": "b", "to": "z"}],
        "local_rewrite": {"rewrite_id": "idem", "words": {"a": "a", "b": "aa", "z": ""}}}]
    cert["ledgers"] = [{"id": "tiers", "laws": [
        {"id": "A", "tier": "A", "native_failures": [], "local_failures": [], "external_failures": []},
        {"id": "L", "tier": "L", "native_failures": ["b"], "local_failures": [], "external_failures": []},
        {"id": "E", "tier": "E", "native_failures": ["b"], "local_failures": ["a"], "external_failures": []},
        {"id": "U", "tier": "U", "native_failures": ["b"], "local_failures": ["a"], "external_failures": ["z"]}]}]
    source["pareto"] = [{"id": "three", "designs": [
        {"id": "A", "coverage": ["law"], "cost": [3, 0, 0, 1]},
        {"id": "L", "coverage": ["law"], "cost": [1, 1, 0, 1]},
        {"id": "E", "coverage": ["law"], "cost": [1, 0, 1, 1]},
        {"id": "bad", "coverage": [], "cost": [4, 2, 2, 0]}]}]
    cert["pareto"] = [{"id": "three", "frontier": ["A", "E", "L"],
                       "dominance": [{"better": s, "worse": "bad"} for s in ("A", "E", "L")]}]
    cert["source_sha256"] = digest(source)
    return source, cert


class CheckerTests(unittest.TestCase):
    def invoke(self, source, cert):
        return self.invoke_text(json.dumps(source), json.dumps(cert))

    def invoke_text(self, source_text, cert_text):
        with tempfile.TemporaryDirectory() as directory:
            source_path = Path(directory) / "source.json"
            cert_path = Path(directory) / "certificate.json"
            source_path.write_text(source_text)
            cert_path.write_text(cert_text)
            return subprocess.run([sys.executable, "-I", str(CHECKER), str(source_path), str(cert_path)],
                                  text=True, capture_output=True, timeout=30)

    def accepted(self, source, cert):
        result = self.invoke(source, cert)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def rejected(self, source, cert):
        result = self.invoke(source, cert)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_accepts_hand_derived_math_in_isolated_process(self):
        self.accepted(*fixture())

    def test_rejects_source_hash_mismatch(self):
        source, cert = fixture(); source["id"] = "changed"
        self.rejected(source, cert)

    def test_rejects_omitted_self_overlap(self):
        source, cert = fixture(); cert["rewrites"][0]["candidates"][1]["critical_pairs"].pop()
        self.rejected(source, cert)

    def test_rejects_skipped_minimality_candidate(self):
        source, cert = fixture(); cert["rewrites"][0]["candidates"].pop(0)
        self.rejected(source, cert)

    def test_rejects_invalid_rewrite_path(self):
        source, cert = fixture()
        cert["rewrites"][0]["candidates"][1]["critical_pairs"][0]["left_path"][0]["position"] = 1
        self.rejected(source, cert)

    def test_rejects_false_semantic_closure(self):
        source, cert = fixture(); cert["rewrites"][0]["candidates"][0]["complete"] = True
        self.rejected(source, cert)

    def test_rejects_nongenerated_monoid(self):
        source, cert = fixture(); source["rewrites"][0]["monoid"]["generators"]["a"] = 0
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_missing_kkt_normal(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["branches"][0]["multipliers"] = ["0", "0"]
        self.rejected(source, cert)

    def test_rejects_suboptimal_feasible_projection(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["branches"][0]["point"] = ["0"]
        self.rejected(source, cert)

    def test_rejects_omitted_l1_face_endpoint(self):
        source, cert = fixture(); query = cert["regions"][1]["queries"][0]
        query["branches"][0]["points"].pop(); query["points"].pop(); query["unique"] = True
        self.rejected(source, cert)

    def test_rejects_omitted_linf_face_endpoint(self):
        source, cert = fixture(); query = cert["regions"][2]["queries"][0]
        query["branches"][0]["points"].pop(); query["points"].pop(); query["unique"] = True
        self.rejected(source, cert)

    def test_accepts_noncanonical_valid_kkt_multipliers(self):
        source, cert = fixture(); dual = cert["regions"][1]["queries"][0]["branches"][0]["multipliers"]
        dual[0], dual[1] = "2", "1"
        self.accepted(source, cert)

    def test_accepts_lp_witness_in_optimal_face_interior(self):
        source, cert = fixture(); branch = cert["regions"][1]["queries"][0]["branches"][0]
        branch["point"] = ["1/2", "1/2"]; branch["lp_point"] = ["1/2"] * 4
        self.accepted(source, cert)

    def test_accepts_any_shortest_graph_path(self):
        source, cert = fixture(); graph = source["discrete"][0]
        graph.update(metric="graph", legal=["11"], queries=["00"])
        cert["discrete"][0]["queries"] = [{"id": "00", "legal": False, "distance": 2,
            "nearest": ["11"], "unique": True, "path": ["00", "10", "11"]}]
        cert["source_sha256"] = digest(source); self.accepted(source, cert)

    def test_accepts_unavailable_discrete_repair(self):
        source, cert = fixture(); source["discrete"][0].update(legal=[], queries=["00"])
        cert["discrete"][0]["queries"] = [{"id": "00", "legal": False, "distance": None,
            "nearest": [], "unique": False, "path": None}]
        cert["source_sha256"] = digest(source); self.accepted(source, cert)

    def test_rejects_fake_unique_discrete_repair(self):
        source, cert = fixture(); cert["discrete"][0]["queries"][0]["unique"] = True
        self.rejected(source, cert)

    def test_rejects_unsupported_local_classification(self):
        source, cert = fixture(); cert["ledgers"][0]["laws"][2]["tier"] = "L"
        self.rejected(source, cert)

    def test_rejects_lookup_promoted_to_local_without_binding(self):
        source, cert = fixture(); del source["ledgers"][0]["local_rewrite"]
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_false_local_rewrite_binding(self):
        source, cert = fixture(); source["ledgers"][0]["local_rewrite"]["words"]["a"] = "aaa"
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_fake_pareto_dominance(self):
        source, cert = fixture(); cert["pareto"][0]["dominance"].append({"better": "L", "worse": "A"})
        self.rejected(source, cert)

    def test_rejects_boolean_as_integer_and_integer_as_boolean(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["unique"] = 1
        self.rejected(source, cert)
        source, cert = fixture(); source["rewrites"][0]["monoid"]["identity"] = False
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_unknown_mathematical_fields(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["claimed_theorem"] = "continuous"
        self.rejected(source, cert)
        source, cert = fixture(); source["regions"][0]["pieces"][0]["ignored_constraint"] = 1
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_noncanonical_rational(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["value"] = "2/2"
        self.rejected(source, cert)

    def test_rejects_empty_piece_even_with_positive_witness(self):
        source, cert = fixture(); source["regions"][0]["pieces"][0]["bounds"] = [[1, 0]]
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def bound_pareto(self):
        source, cert = fixture()
        source["pareto"][0]["designs"] = [
            {"id": "A", "coverage": ["A", "L", "E"], "cost": [2, 0, 0, "1/2"],
             "ledger_id": "tiers", "anchors": [[0, 0], [1, 0], [1, 1]]},
            {"id": "L", "coverage": ["A", "L", "E"], "cost": [1, 1, 0, "1/4"],
             "ledger_id": "tiers", "anchors": [[0], [1], [2]], "rewrite_id": "idem"}]
        cert["pareto"][0] = {"id": "three", "frontier": ["A", "L"], "dominance": []}
        cert["source_sha256"] = digest(source)
        return source, cert

    def test_accepts_bound_pareto_coverage_dimensions_rewrite_and_margin(self):
        self.accepted(*self.bound_pareto())

    def test_accepts_alias_anchor_control_with_zero_margin(self):
        source, cert = self.bound_pareto()
        source["pareto"][0]["designs"] = [{"id": "A", "coverage": [], "cost": [1, 0, 0, 0],
                                            "anchors": [[0], [0], [1]]}]
        cert["pareto"][0] = {"id": "three", "frontier": ["A"], "dominance": []}
        cert["source_sha256"] = digest(source); self.accepted(source, cert)

    def test_rejects_bound_pareto_coverage_mismatch(self):
        source, cert = self.bound_pareto(); source["pareto"][0]["designs"][0]["coverage"].pop()
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_bound_pareto_dimension_mismatch(self):
        source, cert = self.bound_pareto(); source["pareto"][0]["designs"][0]["cost"][0] = 3
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_bound_pareto_margin_mismatch(self):
        source, cert = self.bound_pareto(); source["pareto"][0]["designs"][0]["cost"][3] = 1
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def test_rejects_bound_pareto_rewrite_count_mismatch(self):
        source, cert = self.bound_pareto(); source["pareto"][0]["designs"][1]["cost"][1] = 2
        cert["source_sha256"] = digest(source); self.rejected(source, cert)

    def small_document(self, section, source_record, cert_record):
        source, cert = fixture()
        for key in ("rewrites", "regions", "discrete", "ledgers", "pareto"):
            source[key], cert[key] = [], []
        source[section], cert[section] = [source_record], [cert_record]
        cert["source_sha256"] = digest(source)
        return source, cert

    def test_rejects_empty_alphabet_outside_declared_scope(self):
        source, cert = self.small_document("rewrites",
            {"id": "empty", "alphabet": [], "mode": "verify", "basis": []},
            {"id": "empty", "mode": "verify", "selected": [], "candidates": [
                {"indices": [], "terminating": True, "measure_failure": None, "sound": None,
                 "unsound_rule": None, "critical_pairs": [], "confluent": True,
                 "normal_forms": None, "closure": None, "complete": None, "accepted": True}]})
        self.rejected(source, cert)

    def test_rejects_zero_dimensional_region_outside_declared_scope(self):
        source, cert = self.small_document("regions",
            {"id": "zero", "pieces": [{"bounds": [], "inequalities": []}],
             "queries": [{"id": "q", "x": [], "metric": "l2sq"}]},
            {"id": "zero", "queries": [{"id": "q", "x": [], "metric": "l2sq", "legal": True,
                "violations": [[]], "branches": [{"point": [], "value": "0", "multipliers": []}],
                "value": "0", "points": [[]], "unique": True, "selected": []}]})
        self.rejected(source, cert)

    def test_rejects_empty_discrete_states_outside_declared_scope(self):
        source, cert = self.small_document("discrete",
            {"id": "empty", "states": [], "edges": [], "legal": [], "queries": [], "metric": "graph"},
            {"id": "empty", "queries": []})
        self.rejected(source, cert)

    def test_rejects_empty_discrete_coordinates_outside_declared_scope(self):
        source, cert = self.small_document("discrete",
            {"id": "zero", "states": [{"id": "a", "coordinates": []}], "edges": [],
             "legal": ["a"], "queries": ["a"], "metric": "hamming"},
            {"id": "zero", "queries": [{"id": "a", "legal": True, "distance": 0,
                                         "nearest": ["a"], "unique": True, "path": None}]})
        self.rejected(source, cert)

    def test_rejects_empty_ledger_value_vectors_outside_declared_scope(self):
        source, cert = self.small_document("ledgers",
            {"id": "zero", "states": [{"id": "a", "values": []}],
             "laws": [{"id": "law", "a": [], "b": 0}], "native": ["a"],
             "local": [{"from": "a", "to": "a"}], "external": [{"from": "a", "to": "a"}]},
            {"id": "zero", "laws": [{"id": "law", "tier": "A", "native_failures": [],
                                       "local_failures": [], "external_failures": []}]})
        self.rejected(source, cert)

    def test_rejects_each_negative_pareto_objective(self):
        for index in range(4):
            cost = [0, 0, 0, 0]; cost[index] = -1
            source, cert = self.small_document("pareto",
                {"id": "negative", "designs": [{"id": "a", "coverage": [], "cost": cost}]},
                {"id": "negative", "frontier": ["a"], "dominance": []})
            with self.subTest(objective=index):
                self.rejected(source, cert)

    def test_rejects_duplicate_json_keys_even_when_values_agree(self):
        source, cert = fixture()
        original = [json.dumps(source), json.dumps(cert)]
        for target in range(2):
            documents = list(original)
            documents[target] = documents[target].replace('"id": "checker-hand-fixture"',
                '"id": "checker-hand-fixture", "id": "checker-hand-fixture"', 1)
            with self.subTest(document=target):
                result = self.invoke_text(*documents)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("duplicate key", result.stderr)

    def test_rejects_float_and_nonfinite_json_numbers(self):
        for number in (2.0, float("nan"), float("inf"), -float("inf")):
            source, cert = fixture(); source["regions"][0]["queries"][0]["x"][0] = number
            cert["source_sha256"] = digest(source)
            with self.subTest(number=number):
                result = self.invoke(source, cert)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("JSON numbers are forbidden", result.stderr)

    def test_rejects_noncanonical_source_rational_spellings(self):
        for spelling in ("+1", " 1", "1 ", "1.0", "1e0", "01", "-0", "2/2", "1/0", "1/-2"):
            source, cert = fixture(); source["regions"][0]["queries"][0]["x"][0] = spelling
            cert["source_sha256"] = digest(source)
            with self.subTest(spelling=spelling):
                self.rejected(source, cert)

    def test_rejects_integer_certificate_rational_encoding(self):
        source, cert = fixture(); cert["regions"][0]["queries"][0]["branches"][0]["value"] = 1
        self.rejected(source, cert)


if __name__ == "__main__":
    unittest.main()
