"""Behavioral tests for the independently implemented Q71 checker.

Fixtures use abstract constructors only; they are not a benchmark calculus.
Run: python3 -m unittest discover -s tests -p test_checker.py -v
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "checker.py"
if CHECKER.exists():
    _module_spec = importlib.util.spec_from_file_location("independent_checker", CHECKER)
    checker = importlib.util.module_from_spec(_module_spec)
    _module_spec.loader.exec_module(checker)
else:
    checker = None


def op(name, *args, **kwargs):
    return {"op": name, "args": list(args), **kwargs}


def rule(ident, lhs, rhs, *, guards=(), params=(), inverse=None,
         semantic="equivalence", search="invertible", handle=None):
    return {"id": ident, "lhs": lhs, "rhs": rhs, "params": list(params),
            "guards": list(guards), "handle": [] if handle is None else handle,
            "semantic": semantic, "search": search, "inverse": inverse}


def fixture():
    return {
        "format": "q71-calculus-v1", "id": "abstract-test-fixture",
        "name": "Abstract constructor tests", "root_sort": "T",
        "signature": {"n": {"result": "T", "args": ["$int"]},
                      "pair": {"result": "T", "args": ["T", "T"]},
                      "many": {"result": "T", "variadic": "T"}},
        "rules": [
            rule("up", ["n", "?x"], ["n", op("add", "?x", 1)],
                 guards=[op("ge", "?x", 0), op("lt", "?x", 2)], inverse="down"),
            rule("down", ["n", "?x"], ["n", op("sub", "?x", 1)],
                 guards=[op("gt", "?x", 0), op("le", "?x", 2)], inverse="up"),
        ],
        "problems": [{"id": "p", "name": "Independent test leaves",
                      "initial": ["pair", ["n", 0], ["n", 0]],
                      "goal": ["pair", ["n", 1], ["n", 1]],
                      "facts": [], "palette": [1, 2, 3, 4, 5, 6], "config": {}}],
    }


def choice_fixture():
    spec = fixture()
    spec["rules"] = [rule("choose", ["n", 0], ["n", "?value"],
                          params=[{"name": "?value", "values": "?palette"}],
                          semantic="refinement", search="choice")]
    spec["problems"][0]["initial"] = ["n", 0]
    spec["problems"][0]["goal"] = ["n", 1]
    return spec


def independent_canonical(value):
    """Test data below have only ASCII keys, so stdlib sorting suffices."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def independent_digest(value):
    return hashlib.sha256(independent_canonical(value).encode("utf-8")).hexdigest()


def certificate_for_one_up(spec):
    """Literal one-step certificate, with hashes computed without checker code."""
    initial = spec["problems"][0]["initial"]
    final = ["pair", ["n", 1], ["n", 0]]
    letter = {"key": '[[1],[["n",0],["n",1]],["up","down"]]',
              "sign": 1, "path": [1]}
    return {"format": "q71-history-v1", "spec_digest": independent_digest(spec),
            "problem": "p", "initial": initial,
            "steps": [{"handle": [1], "page": 0, "target": '["up",[1],{}]'}],
            "final": final, "goal_reached": False,
            "goal_key": independent_digest(final), "canonical": [letter],
            "derivation_key": independent_digest([letter])}


def graph_fixture(goal=2):
    spec = fixture()
    spec["problems"][0]["initial"] = ["n", 0]
    spec["problems"][0]["goal"] = ["n", goal]
    return spec


def obligation_fixture():
    spec = fixture()
    del spec["signature"]["many"]
    spec["signature"]["done"] = {"result": "T", "args": []}
    spec["analysis"] = {"mode": "obligations", "atom_tag": "n", "and_tag": "pair", "closed": ["done"]}
    spec["rules"] = [rule("axiom", ["n", 0], ["done"], semantic="refinement", search="forward"),
                     rule("split", ["n", 1], ["pair", ["n", 0], ["n", 0]], semantic="refinement", search="forward"),
                     rule("close-pair", ["pair", ["done"], ["done"]], ["done"], semantic="refinement")]
    spec["problems"][0]["initial"] = ["n", 1]
    spec["problems"][0]["goal"] = ["done"]
    return spec


def graph_report(spec, budget=3):
    """Hand-written BFS for the three-node up/down fixture."""
    if budget == 2:
        nodes = [["n", 0], ["n", 1]]
        edges = [[{"target": '["up",[],{}]', "children": [1]}],
                 [{"target": '["down",[],{}]', "children": [0]},
                  {"target": '["up",[],{}]', "children": [-1], "boundary": ["n", 2]}]]
        winning = [-1, -1]
        status = "unknown"
    else:
        nodes = [["n", 0], ["n", 1], ["n", 2]]
        edges = [[{"target": '["up",[],{}]', "children": [1]}],
                 [{"target": '["down",[],{}]', "children": [0]},
                  {"target": '["up",[],{}]', "children": [2]}],
                 [{"target": '["down",[],{}]', "children": [1]}]]
        winning = [2, 1, 0]
        status = "reachable"
    return {"format": "q71-analysis-v1", "spec_digest": independent_digest(spec),
            "problem": "p", "state": ["n", 0], "method": "graph", "budget": budget,
            "status": status, "nodes": nodes, "edges": edges, "roots": [0],
            "winning": winning, "truncated": budget == 2}


def canonical_certificate(spec, letters, final, reached=False):
    return {"format": "q71-canonical-v1", "spec_digest": independent_digest(spec),
            "problem": "p", "initial": copy.deepcopy(spec["problems"][0]["initial"]),
            "canonical": letters, "final": final, "goal_reached": reached,
            "goal_key": independent_digest(final), "derivation_key": independent_digest(letters)}


class CheckerTest(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(checker, "The independent standalone checker must exist")

    def rejected(self, fn, *args, **kwargs):
        with self.assertRaises(ValueError):
            fn(*args, **kwargs)

    def test_canonical_unicode_and_digest_match_utf16_order(self):
        expected = '{"a":2,"z":1,"𐀀":"é","":0}'
        value = {"z": 1, "": 0, "𐀀": "é", "a": 2}
        self.assertEqual(checker.canonical(value), expected)
        self.assertEqual(checker.digest(value), hashlib.sha256(expected.encode()).hexdigest())
        self.assertEqual(checker.canonical([True, False, None, -5]), '[true,false,null,-5]')
        self.assertEqual(checker.canonical({"2": "b", "10": "a"}), '{"10":"a","2":"b"}')

    def test_canonical_rejects_non_json_and_unsafe_values(self):
        for value in [1.0, float("nan"), 2**53, {1: "bad"}, (1,), "\ud800"]:
            with self.subTest(value=repr(value)):
                self.rejected(checker.canonical, value)

    def test_native_recursion_exhaustion_is_an_explicit_resource_failure(self):
        term = ["n", 0]
        for _ in range(sys.getrecursionlimit() + 50):
            term = ["many", term]
        with self.assertRaisesRegex(checker.ResourceLimit, "resource limit"):
            checker.validate_term(fixture(), term)

    def test_native_json_recursion_exhaustion_is_an_explicit_resource_failure(self):
        term = ["n", 0]
        for _ in range(sys.getrecursionlimit() + 50):
            term = ["many", term]
        with self.assertRaisesRegex(checker.ResourceLimit, "resource limit"):
            checker.canonical(term)

    def test_sequence_operations_observe_exact_bounds_and_values(self):
        cases = [
            (op("get", [10, 20], 1), 20), (op("len", [10, 20]), 2),
            (op("slice", [1, 2, 3], 1), [2, 3]),
            (op("slice", [1, 2, 3], 1, 2), [2]),
            (op("concat", [1], [2, 3]), [1, 2, 3]),
            (op("append", [1], 2), [1, 2]),
            (op("set", [1, 2], 1, 9), [1, 9]),
            (op("removeAt", [1, 2, 3], 1), [1, 3]),
            (op("indexOf", [True, 1], 1), 1),
            (op("indexOf", [1, 2], 3), -1),
            (op("range", 3), [0, 1, 2]),
            (op("sort", [2, 10, 1]), [1, 10, 2]),
            (op("unique", [2, 10, 2, 1]), [1, 10, 2]),
            (op("flatten", [[1, 2], [], [3]]), [1, 2, 3]),
            (op("contains", [True], 1), False),
        ]
        for expr, expected in cases:
            with self.subTest(op=expr["op"]):
                self.assertEqual(checker.evaluate(expr, {}), expected)

    def test_lazy_boolean_operations_and_type_sensitive_equality(self):
        undefined = op("qdiv", ["q", "1", "1"], ["q", "0", "1"])
        self.assertIs(checker.evaluate(op("and", False, undefined), {}), False)
        self.assertIs(checker.evaluate(op("or", True, undefined), {}), True)
        self.assertEqual(checker.evaluate(op("if", True, 7, undefined), {}), 7)
        self.assertIs(checker.evaluate(op("eq", True, 1), {}), False)
        self.assertIs(checker.evaluate(op("ne", [1], [True]), {}), True)
        self.assertIs(checker.evaluate(op("not", False), {}), True)
        self.assertIs(checker.evaluate(op("and"), {}), True)
        self.assertIs(checker.evaluate(op("or"), {}), False)

    def test_integer_arithmetic_rejects_unsafe_intermediates(self):
        cases = [("add", [3, 4], 7), ("sub", [3, 4], -1),
                 ("mul", [-3, 4], -12), ("neg", [-3], 3),
                 ("lt", [3, 4], True), ("le", [3, 3], True),
                 ("gt", [4, 3], True), ("ge", [3, 3], True),
                 ("min", [3, -2, 7], -2), ("max", [3, -2, 7], 7),
                 ("sum", [[2, 3, -1]], 4), ("strcat", ["a", "é"], "aé")]
        for name, args, expected in cases:
            self.assertEqual(checker.evaluate(op(name, *args), {}), expected)
        for expr in [op("add", 2**53 - 1, 1), op("mul", 2**52, 3),
                     op("sum", [2**53 - 1, 1, -1]), op("lt", True, 1)]:
            self.rejected(checker.evaluate, expr, {})

    def test_rational_arithmetic_is_exact_and_normalized(self):
        q13, q16 = ["q", "1", "3"], ["q", "1", "6"]
        cases = [("qadd", ["q", "1", "2"]), ("qsub", ["q", "1", "6"]),
                 ("qmul", ["q", "1", "18"]), ("qdiv", ["q", "2", "1"]),
                 ("qcmp", 1)]
        for name, expected in cases:
            self.assertEqual(checker.evaluate(op(name, q13, q16), {}), expected)
        big = "123456789012345678901234567890123456789"
        self.assertEqual(checker.evaluate(op("qmul", ["q", big, "1"], ["q", "2", "1"]), {}),
                         ["q", "246913578024691357802469135780246913578", "1"])
        self.assertIs(checker.evaluate(op("isq", ["q", "2", "4"]), {}), False)
        for bad in [["q", "-0", "1"], ["q", "1", "0"], ["q", "01", "2"],
                    ["q", "1", "-2"], ["q", "0", "2"]]:
            self.rejected(checker.evaluate, op("qadd", bad, q13), {})
        self.rejected(checker.evaluate, op("qdiv", q13, ["q", "0", "1"]), {})

    def test_rational_strings_exceeding_python_default_digit_limit_are_exact(self):
        numerator = "1" + "0" * 5000 + "1"
        rational = ["q", numerator, "1"]
        spec = fixture()
        spec["signature"]["q"] = {"result": "T", "args": ["$z", "$z"]}
        self.assertTrue(checker.validate_term(spec, rational))
        self.assertEqual(checker.evaluate(op("qadd", rational, ["q", "0", "1"]), {}), rational)

    def test_binders_walk_and_lexical_environment(self):
        env = {"?x": 99}
        self.assertEqual(checker.evaluate(op("map", [1, 2], bind="?x", body=op("mul", "?x", 2)), env), [2, 4])
        self.assertEqual(env, {"?x": 99})
        self.assertEqual(checker.evaluate(op("filter", [1, 2, 3], bind="?v", body=op("gt", "?v", 1)), {}), [2, 3])
        self.assertIs(checker.evaluate(op("all", [1, 2], bind="?v", body=op("gt", "?v", 0)), {}), True)
        self.assertIs(checker.evaluate(op("any", [1, 2], bind="?v", body=op("eq", "?v", 2)), {}), True)
        term = ["pair", ["n", 1], ["n", 2]]
        self.assertEqual(checker.evaluate(op("walk", term), {}), [term, ["n", 1], ["n", 2]])
        self.assertEqual(checker.evaluate(op("walk", [[1], ["n", 0]]), {}), [["n", 0]])
        self.assertEqual(checker.evaluate(op("tag", []), {}), "")
        self.assertEqual(checker.evaluate(op("tag", term), {}), "pair")

    def test_evaluator_rejects_bad_arities_types_names_and_bounds(self):
        expressions = [op("missing"), op("get", [1], -1), op("get", [1], 1),
                       op("get", {"op": "tag", "args": [[]]}, 0),
                       op("slice", [1], 0, 2), op("slice", [1, 2], 2, 1),
                       op("slice", [1], -1), op("len", "abc"), op("range", True),
                       op("range", -1), op("and", 1), op("if", 1, 2, 3),
                       op("min"), op("add", 1), op("add", 1, 2, 3),
                       op("flatten", [[1], 2]), op("strcat", "a", 2),
                       op("all", [1], bind="?x", body=1),
                       {"op": "len", "args": [[]], "extra": 1},
                       {"op": "map", "args": [[1]], "bind": "x", "body": 1},
                       {"literal": 1}, "?unbound"]
        for expr in expressions:
            with self.subTest(expr=expr):
                self.rejected(checker.evaluate, expr, {})

    def test_range_resource_limit_aborts_compilation_instead_of_dropping_rules(self):
        allowed = checker.evaluate(op("range", 10000), {})
        self.assertEqual((len(allowed), allowed[0], allowed[-1]), (10000, 0, 9999))
        with self.assertRaisesRegex(ValueError, "resource limit"):
            checker.evaluate(op("range", 10001), {})
        spec = choice_fixture()
        spec["rules"][0]["params"][0]["values"] = op("range", 10001)
        with self.assertRaisesRegex(ValueError, "resource limit"):
            checker.compile_targets(spec, "p", ["n", 0], [])

    def test_term_grammar_rejects_wrong_sorts_and_malformed_rationals(self):
        spec = fixture()
        self.assertTrue(checker.validate_term(spec, ["pair", ["n", 1], ["many"]]))
        for term in [["unknown"], ["n", True], ["n", 2**53], ["n"],
                     ["pair", ["n", 0], 1], [], {"n": 1}, ["n", "?x"]]:
            self.assertFalse(checker.validate_term(spec, term))
        rational_spec = copy.deepcopy(spec)
        rational_spec["signature"]["q"] = {"result": "T", "args": ["$z", "$z"]}
        self.assertTrue(checker.validate_term(rational_spec, ["q", "-2", "3"]))
        for term in [["q", "2", "4"], ["q", "0", "2"], ["q", "1", "0"]]:
            self.assertFalse(checker.validate_term(rational_spec, term))

    def test_candidates_are_complete_and_local_and_have_verified_inverses(self):
        spec = fixture()
        state = spec["problems"][0]["initial"]
        result = checker.candidates(spec, "p", state)
        self.assertEqual([t["id"] for t in result], ['["up",[1],{}]', '["up",[2],{}]'])
        self.assertEqual(result[0]["state"], ["pair", ["n", 1], ["n", 0]])
        self.assertEqual(result[0]["handle"], [1])
        self.assertEqual(result[0]["params"], {})
        self.assertEqual(result[0]["evidence"], [])
        self.assertTrue(all(t["bidirectional"] for t in result))
        self.assertEqual(state, ["pair", ["n", 0], ["n", 0]])

    def test_guarded_reverse_must_actually_be_available(self):
        spec = fixture()
        spec["rules"][1]["guards"] = [False]
        targets = checker.candidates(spec, "p", spec["problems"][0]["initial"])
        self.assertEqual(len(targets), 2)
        self.assertFalse(any(t["bidirectional"] for t in targets))

    def test_reverse_lookup_does_not_evaluate_unrelated_successor_rules(self):
        spec = graph_fixture(goal=1)
        spec["rules"].append(rule("unrelated", ["n", 1], ["n", "?k"],
                                  params=[{"name": "?k", "values": op("range", 10001)}],
                                  semantic="refinement", search="choice"))
        targets = checker.candidates(spec, "p", ["n", 0])
        self.assertEqual([target["id"] for target in targets], ['["up",[],{}]'])
        self.assertIs(targets[0]["bidirectional"], True)
        with self.assertRaises(checker.ResourceLimit):
            checker.candidates(spec, "p", ["n", 1])

    def test_repeated_variables_and_unmatched_context_are_not_accessible(self):
        spec = fixture()
        spec["rules"] = [rule("same", ["pair", "?x", "?x"], "?x")]
        initial = spec["problems"][0]["initial"]
        self.assertEqual(len(checker.candidates(spec, "p", initial)), 1)
        self.assertEqual(checker.candidates(spec, "p", ["pair", ["n", 0], ["n", 1]]), [])
        spec["rules"][0]["guards"] = [op("eq", "?state", initial)]
        self.assertEqual(checker.candidates(spec, "p", initial), [])

    def test_invalid_rhs_handles_guards_and_identity_exclude_instances(self):
        spec = fixture()
        for changes in [{"rhs": ["n", True]}, {"handle": [0]}, {"guards": [1]},
                        {"rhs": ["n", "?x"]}, {"rhs": op("get", [], 0)}]:
            altered = copy.deepcopy(spec)
            altered["rules"][0].update(changes)
            self.assertEqual(checker.candidates(altered, "p", altered["problems"][0]["initial"]), [])

    def test_parameters_are_ordered_dependent_and_duplicate_instances_reject(self):
        spec = choice_fixture()
        spec["rules"][0]["params"] = [
            {"name": "?a", "values": [1, 2]},
            {"name": "?value", "values": op("range", "?a")},
        ]
        targets = checker.candidates(spec, "p", ["n", 0])
        self.assertEqual([t["params"] for t in targets], [{"?a": 2, "?value": 1}])
        spec = choice_fixture()
        spec["problems"][0]["palette"] = [1, 1]
        self.rejected(checker.candidates, spec, "p", ["n", 0])

    def test_four_target_pages_preserve_all_candidates_and_geometry(self):
        spec = choice_fixture()
        first = checker.compile_targets(spec, "p", ["n", 0], [])
        second = checker.compile_targets(spec, "p", ["n", 0], [], 1)
        self.assertEqual((first["total"], first["pages"]), (6, 2))
        self.assertEqual([t["point"] for t in first["targets"]], [[140, 490], [410, 490], [680, 490], [950, 490]])
        self.assertEqual([t["slot"] for t in second["targets"]], [0, 1])
        self.assertEqual([t["params"]["?value"] for t in first["targets"] + second["targets"]], [1, 2, 3, 4, 5, 6])
        self.assertEqual(first["navigation"], {"previous": False, "next": True})
        self.assertEqual(second["navigation"], {"previous": True, "next": False})
        self.assertEqual(first["radius"], 36)
        self.rejected(checker.compile_targets, spec, "p", ["n", 0], [], 2)
        self.rejected(checker.compile_targets, spec, "p", ["n", 0], [1])
        self.rejected(checker.compile_targets, spec, "p", ["n", 0], [], True)

    def test_zero_target_page_is_explicit(self):
        spec = choice_fixture()
        packet = checker.compile_targets(spec, "p", ["n", 99], [])
        self.assertEqual((packet["total"], packet["pages"], packet["targets"]), (0, 1, []))

    def test_full_packet_equality_rejects_omission_geometry_and_forgery(self):
        spec = choice_fixture()
        packet = checker.compile_targets(spec, "p", ["n", 0], [])
        self.assertEqual(checker.check_targets(spec, "p", packet)["status"], "ok")
        mutations = []
        for key, value in [("total", 5), ("radius", 37), ("extra", None), ("spec_digest", "0" * 64)]:
            altered = copy.deepcopy(packet)
            altered[key] = value
            mutations.append(altered)
        altered = copy.deepcopy(packet)
        altered["targets"].pop()
        mutations.append(altered)
        altered = copy.deepcopy(packet)
        altered["targets"][0]["point"] = [141, 490]
        mutations.append(altered)
        altered = copy.deepcopy(packet)
        altered["targets"][0]["state"] = ["n", 999]
        mutations.append(altered)
        altered = copy.deepcopy(packet)
        altered["targets"][0]["bidirectional"] = True
        mutations.append(altered)
        for altered in mutations:
            self.rejected(checker.check_targets, spec, "p", altered)

    def test_independent_steps_commute_and_inverse_detours_reduce(self):
        spec = fixture()
        up1 = {"path": [1], "before": ["n", 0], "after": ["n", 1], "rule": "up", "bidirectional": True}
        up2 = {**up1, "path": [2]}
        down1 = {"path": [1], "before": ["n", 1], "after": ["n", 0], "rule": "down", "bidirectional": True}
        want1 = {"key": '[[1],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [1]}
        want2 = {"key": '[[2],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [2]}
        self.assertEqual(checker.canonical_derivation(spec, [up2, up1]), [want1, want2])
        self.assertEqual(checker.canonical_derivation(spec, [up1, up2, down1]), [want2])
        self.assertEqual(checker.canonical_derivation(spec, [up1, down1]), [])

    def test_ancestor_dependence_blocks_cancellation_and_one_way_steps_remain(self):
        spec = fixture()
        up = {"path": [1], "before": ["n", 0], "after": ["n", 1], "rule": "up", "bidirectional": True}
        down = {"path": [1], "before": ["n", 1], "after": ["n", 0], "rule": "down", "bidirectional": True}
        ancestor = {"path": [], "before": ["n", 0], "after": ["n", 1], "rule": "up", "bidirectional": False}
        result = checker.canonical_derivation(spec, [up, ancestor, down])
        self.assertEqual([v["path"] for v in result], [[1], [], [1]])
        oneway = checker.canonical_derivation(spec, [{**up, "bidirectional": False}, {**down, "bidirectional": False}])
        self.assertEqual(len(oneway), 2)
        self.assertEqual([v["sign"] for v in oneway], [0, 0])

    def test_oriented_inverse_pair_keeps_distinct_directed_rule_germs(self):
        spec = fixture()
        before, after = ["n", 0], ["n", 1]
        first = {"path": [], "before": before, "after": after, "rule": "up", "bidirectional": True}
        second = {**first, "rule": "down"}
        first_normal = checker.canonical_derivation(spec, [first])
        second_normal = checker.canonical_derivation(spec, [second])
        self.assertNotEqual(first_normal, second_normal)
        self.assertEqual(first_normal[0]["key"], '[[],[["n",0],["n",1]],["up","down"]]')
        self.assertEqual(second_normal[0]["key"], '[[],[["n",0],["n",1]],["down","up"]]')
        reverse = {**second, "before": after, "after": before}
        self.assertEqual(checker.canonical_derivation(spec, [first, reverse]), [])

    def test_trusted_problem_cannot_be_replaced_by_certificate_data(self):
        spec = fixture()
        substituted = copy.deepcopy(spec["problems"][0])
        substituted["facts"] = [["invented", "assumption"]]
        self.rejected(checker.candidates, spec, substituted, substituted["initial"])

    def test_node_packets_histories_and_unicode_hashes_match_independently(self):
        spec, choices = fixture(), choice_fixture()
        script = """
const fs = require('node:fs');
const Q = require(process.argv[1]);
const x = JSON.parse(fs.readFileSync(0, 'utf8'));
const p = x.spec.problems[0];
const c = x.choices.problems[0];
const result = {
  packet: Q.compile(x.spec, p, p.initial, [1], 0),
  lastPage: Q.compile(x.choices, c, c.initial, [], 1),
  history: Q.makeHistory(x.spec, p, [{handle:[1], page:0, target:'["up",[1],{}]'}]),
  canonical: Q.makeCanonical(x.spec, p, [{handle:[1], page:0, target:'["up",[1],{}]'}]),
  bytes: Q.stable(x.unicode),
  hash: Q.digest(x.unicode),
};
process.stdout.write(JSON.stringify(result));
"""
        value = {"z": 1, "": 0, "𐀀": "é", "a": 2, "2": "two", "10": "ten"}
        result = subprocess.run(["node", "-e", script, str(ROOT / "engine.js")],
                                input=json.dumps({"spec": spec, "choices": choices, "unicode": value}),
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(checker.check_targets(spec, "p", output["packet"])["status"], "ok")
        self.assertEqual(checker.check_targets(choices, "p", output["lastPage"])["status"], "ok")
        self.assertEqual(checker.check_history(spec, "p", output["history"])["status"], "ok")
        self.assertEqual(checker.check_canonical(spec, "p", output["canonical"])["status"], "ok")
        self.assertEqual(output["bytes"], '{"10":"ten","2":"two","a":2,"z":1,"𐀀":"é","":0}')
        self.assertEqual(output["bytes"], checker.canonical(value))
        self.assertEqual(output["hash"], checker.digest(value))

    def test_history_replays_independent_literal_certificate(self):
        spec = fixture()
        cert = certificate_for_one_up(spec)
        result = checker.check_history(spec, "p", cert)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["kind"], "history")
        self.rejected(checker.check_history, spec, "p", cert, require_goal=True)

    def test_canonical_only_certificate_replays_without_raw_drag_steps(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        cert = certificate_for_one_up(spec)
        del cert["steps"]
        cert["format"] = "q71-canonical-v1"
        result = checker.check_canonical(spec, "p", cert)
        self.assertEqual((result["status"], result["kind"], result["letters"]), ("ok", "canonical", 1))
        self.assertFalse(result["goal_reached"])
        self.rejected(checker.check_canonical, spec, "p", cert, require_goal=True)
        with_steps = {**cert, "steps": []}
        self.rejected(checker.check_canonical, spec, "p", with_steps)

    def test_canonical_independent_normal_form_accepts_and_unsorted_word_rejects(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        letters = [{"key": '[[1],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [1]},
                   {"key": '[[2],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [2]}]
        final = ["pair", ["n", 1], ["n", 1]]
        cert = canonical_certificate(spec, letters, final, reached=True)
        self.assertEqual(checker.check_canonical(spec, "p", cert, require_goal=True)["status"], "ok")
        reversed_word = canonical_certificate(spec, list(reversed(letters)), final, reached=True)
        self.rejected(checker.check_canonical, spec, "p", reversed_word)

    def test_canonical_identity_accepts_but_reducible_inverse_word_rejects(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        initial = spec["problems"][0]["initial"]
        identity = canonical_certificate(spec, [], initial)
        self.assertEqual(checker.check_canonical(spec, "p", identity)["letters"], 0)
        positive = {"key": '[[1],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [1]}
        negative = {**positive, "sign": -1}
        detour = canonical_certificate(spec, [positive, negative], initial)
        self.rejected(checker.check_canonical, spec, "p", detour)

    def test_canonical_dependent_letters_must_replay_in_legal_order(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        letters = [{"key": '[[1],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [1]},
                   {"key": '[[1],[["n",1],["n",2]],["up","down"]]', "sign": 1, "path": [1]}]
        final = ["pair", ["n", 2], ["n", 0]]
        cert = canonical_certificate(spec, letters, final)
        self.assertEqual(checker.check_canonical(spec, "p", cert)["status"], "ok")
        illegal_order = canonical_certificate(spec, list(reversed(letters)), final)
        self.rejected(checker.check_canonical, spec, "p", illegal_order)

    def test_canonical_replay_checks_guards_endpoints_and_all_fingerprints(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        bad_letter = {"key": '[[1],[["n",0],["n",999]],["up","down"]]', "sign": 1, "path": [1]}
        forged = canonical_certificate(spec, [bad_letter], ["pair", ["n", 999], ["n", 0]])
        self.rejected(checker.check_canonical, spec, "p", forged)
        cert = certificate_for_one_up(spec)
        cert.pop("steps")
        cert["format"] = "q71-canonical-v1"
        for field, value in [("spec_digest", "0" * 64), ("initial", ["n", 0]),
                             ("final", ["n", 1]), ("goal_reached", True),
                             ("goal_key", "0" * 64), ("derivation_key", "0" * 64)]:
            self.rejected(checker.check_canonical, spec, "p", {**cert, field: value})

    def test_canonical_same_letter_parameter_instances_are_unambiguous_in_effect(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = choice_fixture()
        spec["rules"][0]["rhs"] = ["n", 1]
        letter = {"key": '[[],["n",0],["n",1],"choose"]', "sign": 0, "path": []}
        cert = canonical_certificate(spec, [letter], ["n", 1], reached=True)
        self.assertEqual(checker.check_canonical(spec, "p", cert, require_goal=True)["letters"], 1)

    def test_canonical_isolated_cli_accepts_goal_normal_form(self):
        self.assertTrue(callable(getattr(checker, "check_canonical", None)), "Canonical-only certificates need legal replay")
        spec = fixture()
        letters = [{"key": '[[1],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [1]},
                   {"key": '[[2],[["n",0],["n",1]],["up","down"]]', "sign": 1, "path": [2]}]
        cert = canonical_certificate(spec, letters, ["pair", ["n", 1], ["n", 1]], reached=True)
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "spec.json"
            certificate = Path(folder) / "canonical.json"
            source.write_text(json.dumps(spec), encoding="utf-8")
            certificate.write_text(json.dumps(cert), encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(CHECKER), "--spec", str(source),
                                     "--problem", "p", "--canonical", str(certificate), "--require-goal"],
                                    text=True, capture_output=True, cwd=folder)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout)["kind"], "canonical")

    def test_history_rejects_forged_steps_initial_final_flags_and_hashes(self):
        spec = fixture()
        cert = certificate_for_one_up(spec)
        for field, value in [("initial", ["n", 0]), ("final", ["n", 1]),
                             ("goal_reached", True), ("goal_key", "0" * 64),
                             ("canonical", []), ("derivation_key", "0" * 64),
                             ("spec_digest", "0" * 64), ("extra", 1)]:
            changed = copy.deepcopy(cert)
            changed[field] = value
            self.rejected(checker.check_history, spec, "p", changed)
        for step in [{"handle": [2], "page": 0, "target": '["up",[1],{}]'},
                     {"handle": [1], "page": 1, "target": '["up",[1],{}]'},
                     {"handle": [1], "page": 0, "target": '["down",[1],{}]'},
                     {"handle": [1], "page": 0, "target": '["up",[1],{}]', "extra": 0}]:
            changed = copy.deepcopy(cert)
            changed["steps"] = [step]
            self.rejected(checker.check_history, spec, "p", changed)

    def test_goal_test_is_evaluated_on_final_state(self):
        spec = fixture()
        del spec["problems"][0]["goal"]
        spec["problems"][0]["goal_test"] = op("eq", op("get", "?state", 1), ["n", 1])
        cert = certificate_for_one_up(spec)
        cert["goal_reached"] = True
        self.assertEqual(checker.check_history(spec, "p", cert, require_goal=True)["status"], "ok")

    def test_undefined_or_nonboolean_goal_predicates_fail_explicitly(self):
        for expression in (op("get", [], 0), 1):
            spec = fixture()
            del spec["problems"][0]["goal"]
            spec["problems"][0]["goal_test"] = expression
            cert = certificate_for_one_up(spec)
            self.rejected(checker.check_history, spec, "p", cert)

    def test_schema_rejects_reserved_binding_bad_inverse_and_unknown_sorts(self):
        for mutation in ("reserved", "inverse", "sort", "duplicate_rule", "bad_op"):
            spec = fixture()
            if mutation == "reserved":
                spec["rules"][0]["lhs"] = ["n", "?facts"]
            elif mutation == "inverse":
                spec["rules"][1]["inverse"] = None
            elif mutation == "sort":
                spec["signature"]["n"]["args"] = ["absent"]
            elif mutation == "duplicate_rule":
                spec["rules"].append(copy.deepcopy(spec["rules"][0]))
            else:
                spec["rules"][0]["guards"] = [op("missing")]
            self.rejected(checker.validate_spec, spec)

    def test_analysis_graph_recomputes_exact_edges_and_shortest_goal_ranks(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = graph_fixture()
        report = graph_report(spec)
        result = checker.check_analysis(spec, "p", report)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["kind"], "analysis")
        self.assertEqual(result["analysis_status"], "reachable")
        for key, value in [("winning", [1, 1, 0]), ("roots", [1]), ("status", "dead"),
                           ("truncated", True), ("budget", True), ("extra", 0)]:
            forged = copy.deepcopy(report)
            forged[key] = value
            self.rejected(checker.check_analysis, spec, "p", forged)
        forged = copy.deepcopy(report)
        forged["edges"][1].pop()
        self.rejected(checker.check_analysis, spec, "p", forged)
        forged = copy.deepcopy(report)
        forged["nodes"][1], forged["nodes"][2] = forged["nodes"][2], forged["nodes"][1]
        self.rejected(checker.check_analysis, spec, "p", forged)

    def test_analysis_distinguishes_exhaustive_dead_from_budget_unknown(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = graph_fixture()
        report = graph_report(spec, budget=2)
        self.assertEqual(checker.check_analysis(spec, "p", report)["analysis_status"], "unknown")
        forged = copy.deepcopy(report)
        forged["status"] = "dead"
        self.rejected(checker.check_analysis, spec, "p", forged)
        forged = copy.deepcopy(report)
        forged["edges"][1][1]["boundary"] = ["n", 99]
        self.rejected(checker.check_analysis, spec, "p", forged)
        dead_spec = graph_fixture(goal=99)
        dead = graph_report(dead_spec)
        dead["winning"] = [-1, -1, -1]
        dead["status"] = "dead"
        self.assertEqual(checker.check_analysis(dead_spec, "p", dead)["analysis_status"], "dead")

    def test_analysis_reachable_can_be_certified_with_unexplored_boundary(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = graph_fixture(goal=1)
        report = graph_report(spec, budget=2)
        report["winning"] = [1, 0]
        report["status"] = "reachable"
        self.assertEqual(checker.check_analysis(spec, "p", report)["analysis_status"], "reachable")

    def test_analysis_obligation_and_edges_have_least_fixed_point_ranks(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = obligation_fixture()
        report = {"format": "q71-analysis-v1", "spec_digest": independent_digest(spec),
                  "problem": "p", "state": ["n", 1], "method": "obligations", "budget": 2,
                  "status": "reachable", "nodes": [["n", 1], ["n", 0]],
                  "edges": [[{"target": '["split",[],{}]', "children": [1, 1]}],
                            [{"target": '["axiom",[],{}]', "children": []}]],
                  "roots": [0], "winning": [2, 1], "truncated": False}
        self.assertEqual(checker.check_analysis(spec, "p", report)["analysis_status"], "reachable")
        forged = copy.deepcopy(report)
        forged["edges"][0][0]["children"] = [1]
        self.rejected(checker.check_analysis, spec, "p", forged)
        truncated = copy.deepcopy(report)
        truncated.update(budget=1, status="unknown", nodes=[["n", 1]], winning=[-1], truncated=True)
        truncated["edges"] = [[{"target": '["split",[],{}]', "children": [-1, -1], "boundary": [["n", 0], ["n", 0]]}]]
        self.assertEqual(checker.check_analysis(spec, "p", truncated)["analysis_status"], "unknown")

    def test_obligation_analysis_rejects_missing_structural_closure(self):
        spec = obligation_fixture()
        spec["rules"] = [item for item in spec["rules"] if item["id"] != "close-pair"]
        forged = {"format": "q71-analysis-v1", "spec_digest": independent_digest(spec),
                  "problem": "p", "state": ["n", 1], "method": "obligations", "budget": 2,
                  "status": "reachable", "nodes": [["n", 1], ["n", 0]],
                  "edges": [[{"target": '["split",[],{}]', "children": [1, 1]}],
                            [{"target": '["axiom",[],{}]', "children": []}]],
                  "roots": [0], "winning": [2, 1], "truncated": False}
        with self.assertRaisesRegex(ValueError, "close"):
            checker.check_analysis(spec, "p", forged)

    def test_obligation_structure_is_validated_before_any_reachability_claim(self):
        mutations = ("mode", "extra_root_sort", "nested_root_sort", "any_argument",
                     "any_variadic", "nonbinary_and", "close_guard", "close_parameter",
                     "close_handle", "close_semantic", "close_partial_evidence", "bad_swap",
                     "wildcard_lhs", "nonnullary_closed")
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                spec = obligation_fixture()
                closer = spec["rules"][-1]
                if mutation == "mode":
                    spec["analysis"]["mode"] = "graph"
                elif mutation == "extra_root_sort":
                    spec["signature"]["extra"] = {"result": "T", "args": []}
                elif mutation == "nested_root_sort":
                    spec["signature"]["holder"] = {"result": "U", "args": ["T"]}
                elif mutation == "any_argument":
                    spec["signature"]["holder"] = {"result": "U", "args": ["$any"]}
                elif mutation == "any_variadic":
                    spec["signature"]["holder"] = {"result": "U", "variadic": "$any"}
                elif mutation == "nonbinary_and":
                    spec["signature"]["pair"] = {"result": "T", "variadic": "T"}
                elif mutation == "close_guard":
                    closer["guards"] = [True]
                elif mutation == "close_parameter":
                    closer["params"] = [{"name": "?x", "values": [1]}]
                elif mutation == "close_handle":
                    closer["handle"] = [1]
                elif mutation == "close_semantic":
                    closer["semantic"] = "equivalence"
                elif mutation == "close_partial_evidence":
                    closer["evidence"] = op("get", [], 0)
                elif mutation == "bad_swap":
                    spec["rules"].append(rule("swap", ["pair", "?x", "?x"], ["pair", "?x", "?x"], inverse="swap"))
                elif mutation == "wildcard_lhs":
                    spec["rules"].append(rule("wildcard", "?whole", ["done"], semantic="refinement"))
                else:
                    spec["signature"]["done"]["args"] = ["$int"]
                    spec["analysis"]["closed"] = ["done", 0]
                    spec["problems"][0]["goal"] = ["done", 0]
                report = {"format": "q71-analysis-v1", "spec_digest": independent_digest(spec),
                          "problem": "p", "state": spec["analysis"]["closed"], "method": "obligations",
                          "budget": 1, "status": "reachable", "nodes": [], "edges": [], "roots": [],
                          "winning": [], "truncated": False}
                self.rejected(checker.check_analysis, spec, "p", report)

    def test_analysis_obligation_roots_closed_state_and_nonroot_moves(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = obligation_fixture()
        empty = {"format": "q71-analysis-v1", "spec_digest": independent_digest(spec),
                 "problem": "p", "state": ["done"], "method": "obligations", "budget": 1,
                 "status": "reachable", "nodes": [], "edges": [], "roots": [], "winning": [], "truncated": False}
        self.assertEqual(checker.check_analysis(spec, "p", empty)["analysis_status"], "reachable")
        duplicate = copy.deepcopy(empty)
        duplicate.update(state=["pair", ["n", 0], ["n", 0]], nodes=[["n", 0]], roots=[0, 0],
                         edges=[[{"target": '["axiom",[],{}]', "children": []}]], winning=[1])
        self.assertEqual(checker.check_analysis(spec, "p", duplicate)["analysis_status"], "reachable")
        too_small = copy.deepcopy(empty)
        too_small["state"] = ["pair", ["n", 0], ["n", 1]]
        with self.assertRaisesRegex(ValueError, "budget"):
            checker.check_analysis(spec, "p", too_small)
        wrong_goal = copy.deepcopy(spec)
        wrong_goal["problems"][0]["goal"] = ["n", 0]
        wrong_goal_report = {**empty, "spec_digest": independent_digest(wrong_goal)}
        with self.assertRaisesRegex(ValueError, "exact problem goal"):
            checker.check_analysis(wrong_goal, "p", wrong_goal_report)
        spec["signature"]["n"]["args"] = ["$any"]
        bad = copy.deepcopy(empty)
        bad.update(spec_digest=independent_digest(spec), state=["n", ["n", 0]])
        self.rejected(checker.check_analysis, spec, "p", bad)

    def test_analysis_isolated_cli_and_node_reports_agree(self):
        self.assertTrue(callable(getattr(checker, "check_analysis", None)), "Completion analysis must be independently verified")
        spec = graph_fixture()
        script = """
const fs = require('node:fs');
const A = require(process.argv[1]);
const spec = JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(A.analyze(spec, spec.problems[0], spec.problems[0].initial, 2, 'graph')));
"""
        generated = subprocess.run(["node", "-e", script, str(ROOT / "analyzer.js")],
                                   input=json.dumps(spec), text=True, capture_output=True)
        self.assertEqual(generated.returncode, 0, generated.stderr)
        report = json.loads(generated.stdout)
        self.assertEqual(checker.check_analysis(spec, "p", report)["analysis_status"], "unknown")
        with tempfile.TemporaryDirectory() as folder:
            spec_path = Path(folder) / "spec.json"
            report_path = Path(folder) / "analysis.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            report_path.write_text(json.dumps(report), encoding="utf-8")
            run = subprocess.run([sys.executable, "-I", str(CHECKER), "--spec", str(spec_path),
                                  "--problem", "p", "--analysis", str(report_path)],
                                 capture_output=True, text=True, cwd=folder)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(json.loads(run.stdout)["kind"], "analysis")

    def test_isolated_cli_accepts_and_rejects_strict_json(self):
        spec = fixture()
        cert = certificate_for_one_up(spec)
        with tempfile.TemporaryDirectory() as folder:
            spec_path = Path(folder) / "spec.json"
            cert_path = Path(folder) / "cert.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            cert_path.write_text(json.dumps(cert), encoding="utf-8")
            cmd = [sys.executable, "-I", str(CHECKER), "--spec", str(spec_path), "--problem", "p", "--history", str(cert_path)]
            run = subprocess.run(cmd, capture_output=True, text=True, cwd=folder)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertEqual(json.loads(run.stdout)["status"], "ok")
            for bad_json in ['{"x":1,"x":2}', '{"x":NaN}', '{"x":1.0}', '{"x":9007199254740992}', '{"x":"\\ud800"}']:
                cert_path.write_text(bad_json, encoding="utf-8")
                run = subprocess.run(cmd, capture_output=True, text=True, cwd=folder)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(json.loads(run.stdout)["status"], "error")


if __name__ == "__main__":
    unittest.main()
