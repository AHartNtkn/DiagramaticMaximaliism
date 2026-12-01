"""The isolated verifier's own tests use a two-wire permutation fixture."""
import copy
import hashlib
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SOURCE = pathlib.Path(__file__).resolve().parents[1] / "checker.py"
MODULE = importlib.util.spec_from_file_location("standalone_q76_verifier", SOURCE)
v = importlib.util.module_from_spec(MODULE)
MODULE.loader.exec_module(v)

state = ["var", "s"]
wires = ["get", state, "w"]
inversion = ["gt", ["get", wires, 0], ["get", wires, 1]]
S = {
    "format": "q76-spec-v1", "id": "two-wire", "title": "Two wires",
    "pre": [{"id": "pair", "expr": ["eq", ["len", ["var", "i"]], 2]}],
    "initial": {"w": ["var", "i"]}, "derived": [["cross", inversion]],
    "choices": ["if", ["var", "cross"], ["list", 0], ["list"]],
    "guards": [{"id": "index", "expr": ["eq", ["var", "a"], 0]}],
    "ops": ["list", {"op": "swap", "field": "w", "i": 0, "j": 1}],
    "invariants": [{"id": "wires", "kind": "permutation", "field": "w", "reference": ["var", "i"]}],
    "potential": ["if", ["var", "cross"], 1, 0], "terminal": ["not", ["var", "cross"]],
    "certificate": wires,
    "post": [{"id": "sorted", "expr": ["eq", ["var", "c"], ["sort", ["var", "i"]]]}],
    "work": 1, "scene": {"width": 50, "height": 50, "nodes": ["list", {"tag": "text",
        "attrs": {"x": 1, "y": 2}, "text": ["str", ["get", wires, 0]]}]},
    "illegal": ["list", 1], "examples": [{"name": "one", "input": [2, 1], "policy": "first"}],
}


class CheckerTests(unittest.TestCase):
    def test_operators(self):
        e = lambda t: v.evaluate(t, {})
        self.assertFalse(e(["eq", False, 0]))
        self.assertFalse(e(["eq", {"k": ["list", True]}, {"k": ["list", 1]}]))
        self.assertEqual(e(["div", -7, 3]), -3)
        self.assertEqual(e(["mod", -7, 3]), 2)
        self.assertEqual(e(["div", 7, -3]), -3)
        self.assertEqual(e(["mod", 7, -3]), -2)
        self.assertEqual(e(["unique", ["list", 0, False, 0, False]]), [0, False])
        self.assertEqual(e(["if", True, 5, ["div", 1, 0]]), 5)
        self.assertEqual(e(["fold", "z", "k", ["range", 1, 5], 1,
                            ["mul", ["var", "z"], ["var", "k"]]]), 24)
        self.assertEqual(e(["let", [["x", 1], ["y", ["add", ["var", "x"], 3]]],
                            ["var", "y"]]), 4)
        for malformed in (["get", ["list", 0], False], ["get", ["list", 1], -1], ["add", True],
                          ["and", 1], ["range", 1.5], ["min", ["list"]], ["sort", ["list", 1, True]],
                          ["let", [["t", 0, 1]], 0], ["wat"]):
            with self.subTest(malformed=malformed), self.assertRaises(v.Rejected):
                e(malformed)

    def test_native_guard_and_membership(self):
        s = v.initial(S, [2, 1])
        self.assertEqual(s, {"w": [2, 1]})
        self.assertEqual(v.step(S, [2, 1], s, 0), {"w": [1, 2]})
        self.assertEqual(s, {"w": [2, 1]})
        self.assertEqual(v.attempt(S, [2, 1], s, False),
                         {"accepted": False, "witness": {"code": "guard", "id": "index"}})
        self.assertEqual(v.attempt(S, [1, 2], {"w": [1, 2]}, 0)["witness"],
                         {"code": "not_offered", "id": "membership"})

    def test_native_and_rank_forgery(self):
        cases = [
            (["list", {"op": "assign", "values": {"w": ["lit", [1, 2]]}}], "native"),
            (["list", {"op": "swap", "field": "w", "i": 0, "j": True}], "native"),
            (["list", {"op": "swap", "field": "w", "i": 0, "j": 0}], "potential"),
        ]
        for ops, reason in cases:
            spec = dict(S, ops=ops)
            self.assertEqual(v.attempt(spec, [2, 1], {"w": [2, 1]}, 0)["witness"]["code"], reason)

    def test_schema_and_assertion_rejections(self):
        bad_specs = [
            dict(S, invariants=[dict(S["invariants"][0], tier="A")]),
            dict(S, invariants=[dict(S["invariants"][0], kind="guess")]),
            dict(S, invariants=[dict(S["invariants"][0], reference=wires)]),
            dict(S, invariants=S["invariants"] + [dict(S["invariants"][0], id="again")]),
            dict(S, post=[{"id": "no", "expr": False}]),
            dict(S, terminal=True),
            dict(S, invariants=[{"id": "bad", "kind": "predicate", "expr": False}]),
            dict(S, potential=True),
            dict(S, illegal=["list", 0]),
            dict(S, scene={"width": 1, "height": 1, "nodes": ["list", {
                "tag": "rect", "attrs": {"onclick": "alert(1)"}}]}),
        ]
        for spec in bad_specs:
            with self.subTest(spec=spec), self.assertRaises(v.Rejected):
                v.execute(spec, [2, 1])
        with self.assertRaises(v.Rejected):
            v.execute(S, [2, 1], actions=[])
        with self.assertRaises(v.Rejected):
            v.execute(S, [2, 1], actions=[0, 0])

    def test_policy_and_output(self):
        for policy in ["first", "last", "min_work", "max_work"]:
            run = v.execute(S, [2, 1], policy)
            self.assertEqual(run["summary"], {"steps": 1, "work": 1, "initial_potential": 1,
                                                "final_potential": 0})
            self.assertEqual(run["certificate"], [1, 2])
            self.assertEqual(len(run["attempts"]), 2)
            self.assertEqual(run["snapshots"][0]["ledger"], [{"id": "wires", "tier": "A", "holds": True}])

    def test_choices_are_type_strict_and_distinct(self):
        pair = [0, False]
        indistinct = dict(S, choices=["lit", [pair, pair]])
        with self.assertRaises(v.Rejected) as rejected:
            v.initial(indistinct, [2, 1])
        self.assertEqual(rejected.exception.witness, {"code": "schema", "id": "format"})
        distinct = dict(S, choices=["lit", [0, False, {"i": 0}, {"i": False}]])
        self.assertEqual(len(v.snapshot(distinct, [2, 1], {"w": [2, 1]})["choices"]), 4)

    def test_ledger_faults_and_id_namespaces(self):
        for clause in (
                {"id":"off", "kind":"predicate", "expr": 0},
                {"id":"off", "kind":"predicate", "expr":["div", 1, 0]},
                {"id":"off", "kind":"permutation", "field":"w", "reference":["get", ["var", "i"], 19]}):
            with self.assertRaises(v.Rejected) as caught:
                v.initial(dict(S, invariants=[clause]), [2, 1])
            self.assertEqual(caught.exception.witness, {"code":"invariant", "id":"off"})
        spec = dict(S, pre=[{"id":"index", "expr":True}], post=[{"id":"index", "expr":True}],
                    invariants=[dict(S["invariants"][0], id="index")])
        self.assertEqual(v.execute(spec, [2, 1])["summary"]["steps"], 1)
        spec["pre"] = 2 * spec["pre"]
        with self.assertRaises(v.Rejected) as caught:
            v.initial(spec, [2, 1])
        self.assertEqual(caught.exception.witness, {"code":"schema", "id":"format"})

    def test_unimodular_basis_roles_and_determinant(self):
        vec, basis = ["get", state, "v"], ["get", state, "b"]
        swap = {"op": "unimodular", "field": "v", "basis": "b", "matrix": ["lit", [[0, 1], [1, -1]]]}
        spec = dict(S, initial={"v": ["var", "i"], "b": ["lit", [[1, 0], [0, 1]]]},
                    derived=[], guards=[], choices=["if", ["gt", ["get", vec, 0], 2], ["list", 1], ["list"]],
                    ops=["list", swap], potential=["get", vec, 0], terminal=["le", ["get", vec, 0], 2],
                    certificate=basis, illegal=["list"], post=[], scene={"width": 1, "height": 1, "nodes": ["list"]},
                    invariants=[{"id": "basis", "kind": "lattice", "field": "v", "basis": "b",
                                 "reference": ["var", "i"]}])
        s = v.initial(spec, [3, 2])
        self.assertEqual(v.step(spec, [3, 2], s, 1), {"v": [2, 1], "b": [[0, 1], [1, -1]]})
        for op in (dict(swap, matrix=["lit", [[0, 2], [1, -1]]]),
                   dict(swap, field="b", basis="v"), dict(swap, field="v", basis="v"),
                   {"op": "swap", "field": "v", "i": 0, "j": 1},
                   {"op": "assign", "values": {"b": ["lit", [[1, 0], [0, 1]]]}}):
            t = dict(spec, ops=["list", op])
            self.assertEqual(v.attempt(t, [3, 2], s, 1)["witness"], {"code": "native", "id": "operation"})
        bad_basis = {"v": [3, 2], "b": [[1, 0], [0, True]]}
        with self.assertRaises(v.Rejected) as result:
            v.snapshot(spec, [3, 2], bad_basis)
        self.assertEqual(result.exception.witness, {"code": "invariant", "id": "basis"})

    def test_signed_indexed_flow_and_distinct_edges(self):
        edges = [[0, 1, 7], [0, 1, 9], [2, 1, 8], [2, 3, 9], [1, 0, 10]]
        spec = dict(S, pre=[], initial={"f": ["lit", [0, 0, 0, 0, 0]]}, derived=[], guards=[],
                    terminal=["eq", ["get", ["get", state, "f"], 1], 1],
                    potential=["sub", 1, ["get", ["get", state, "f"], 1]],
                    certificate=["get", state, "f"], illegal=["list"], post=[],
                    scene={"width": 1, "height": 1, "nodes": ["list"]},
                    invariants=[{"id": "incidence", "kind": "boundary", "field": "f",
                                 "edges": ["var", "i"], "n": 4, "source": 0, "sink": 3}])
        spec["choices"] = ["if", spec["terminal"], ["list"], ["list", 0]]
        chain = {"op": "chain_add", "field": "f", "source": 0, "sink": 3,
                 "edges": ["var", "i"], "path": ["lit", [2, -3, 4]], "amount": 1}
        spec["ops"] = ["list", chain]
        s = v.initial(spec, edges)
        self.assertEqual(v.execute(spec, edges)["certificate"], [0, 1, -1, 1, 0])
        for op in (dict(chain, path=["lit", [2, 3, 4]]), dict(chain, path=["lit", [1, 5, 2, -3, 4]]),
                   dict(chain, path=["lit", [0, -3, 4]]), dict(chain, edges=["lit", list(reversed(edges))]),
                   dict(chain, sink=2), dict(chain, source=False), dict(chain, amount=True)):
            result = v.attempt(dict(spec, ops=["list", op]), edges, s, 0)
            self.assertEqual(result["witness"], {"code": "native", "id": "operation"})
        with self.assertRaises(v.Rejected) as result:
            v.snapshot(spec, edges, {"f": [0, 1, 0, 1, 0]})
        self.assertEqual(result.exception.witness, {"code": "invariant", "id": "incidence"})

    def test_unprotected_edit_cannot_write_through_an_alias(self):
        for op in ({"op": "swap", "field": "scratch", "i": 0, "j": 1},
                   {"op": "chain_add", "field": "scratch", "edges": ["lit", [[0, 1, 10], [1, 2, 10]]],
                    "source": 0, "sink": 2, "path": ["lit", [1, 2]], "amount": 1}):
            phase = ["get", state, "phase"]
            spec = dict(S, initial={"w": ["var", "i"], "scratch": ["var", "i"], "phase": 1},
                        choices=["if", ["eq", phase, 1], ["list", 0], ["list"]],
                        potential=phase, terminal=["eq", phase, 0], post=[],
                        ops=["list", op, {"op": "assign", "values": {"phase": 0}}])
            inp = [2, 1]
            s = v.initial(spec, inp)
            projected = v.step(spec, inp, s, 0)
            self.assertEqual(inp, [2, 1])
            self.assertEqual(s["w"], [2, 1])
            self.assertEqual(s["scratch"], [2, 1])
            self.assertEqual(projected["w"], [2, 1])
            self.assertNotEqual(projected["scratch"], [2, 1])

    def test_static_expression_closure(self):
        for spec in (dict(S, choices=["if", False, ["var", "a"], S["choices"]]),
                     dict(S, terminal=["if", True, S["terminal"], ["does-not-exist"]]),
                     dict(S, pre=[{"id":"pre", "expr":["var", "s"]}]),
                     dict(S, derived=[["s", 4]]),
                     dict(S, invariants=[dict(S["invariants"][0], reference=["var", "cross"])])):
            with self.subTest(spec=spec), self.assertRaises(v.Rejected) as rejection:
                v.execute(spec, [2, 1])
            self.assertEqual(rejection.exception.witness, {"code": "schema", "id": "format"})

    def test_cli_forged_records_and_exact_source_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            sp, trace = (pathlib.Path(d) / n for n in ("spec.json", "run.json"))
            sp.write_text(json.dumps(S))
            run = v.execute(S, [2, 1])
            run["spec_sha256"] = hashlib.sha256(sp.read_bytes()).hexdigest()
            def check(data, expected):
                trace.write_text(json.dumps(v.encode(data)))
                p = subprocess.run([sys.executable, "-I", str(SOURCE), "--spec", str(sp),
                                    "--run", str(trace)], capture_output=True, text=True)
                self.assertEqual(p.returncode == 0, expected, p.stdout + p.stderr)
                json.loads(p.stdout)
            check(run, True)
            for path, value in [
                (["certificate"], [1, 1]), (["actions", 0], False),
                (["snapshots", 1, "potential"], True), (["snapshots", 0, "choices"], []),
                (["snapshots", 1, "ledger", 0, "tier"], "E"), (["snapshots", 1, "extra"], 0),
                (["snapshots", 1, "scene", "width"], 51), (["summary", "work"], 2),
                (["attempts", 0, "result", "witness", "id"], "forged"), (["extra"], 0),
                (["spec_sha256"], "0"*64),
            ]:
                trial = copy.deepcopy(run)
                dest = trial
                for key in path[:-1]:
                    dest = dest[key]
                dest[path[-1]] = value
                check(trial, False)
            sp.write_text(sp.read_text() + "\n")
            check(run, False)

    def test_certificate_only_cli_checks_endpoint_without_replay(self):
        with tempfile.TemporaryDirectory() as d:
            sp, run_file = (pathlib.Path(d) / f for f in ("trusted.json", "case.json"))
            sp.write_text(json.dumps(S))
            case = v.execute(S, [2, 1])
            case["spec_sha256"] = hashlib.sha256(sp.read_bytes()).hexdigest()
            def invoke(run):
                run_file.write_text(json.dumps(v.encode(run)))
                result = subprocess.run([sys.executable, "-I", str(SOURCE), "--spec", str(sp),
                                         "--run", str(run_file), "--certificate-only"],
                                        capture_output=True, text=True)
                return result.returncode, json.loads(result.stdout)
            damaged = copy.deepcopy(case)
            damaged["actions"] = ["garbage", "discarded"]
            damaged["snapshots"][0] = {"broken": True}
            damaged["summary"] = "untrusted"
            rc, status = invoke(damaged)
            self.assertEqual(rc, 0)
            self.assertEqual(status["mode"], "certificate_only")
            for path, val in [
                    (["certificate"], [2, 1]), (["input"], [1]), (["spec_sha256"], "0"*64),
                    (["snapshots", -1, "state", "w"], [1, 1]),
                    (["snapshots", -1], case["snapshots"][0]), (["snapshots"], []),
                    (["snapshots", -1, "terminal"], False)]:
                altered = copy.deepcopy(case)
                sub = altered
                for key in path[:-1]:
                    sub = sub[key]
                sub[path[-1]] = val
                self.assertNotEqual(invoke(altered)[0], 0)

    def test_work_is_checked_after_action_validation(self):
        malformed = dict(S, work=-1)
        state0 = v.initial(malformed, [2, 1])
        self.assertTrue(v.attempt(malformed, [2, 1], state0, 0)["accepted"])
        for policy in ("first", "last", "min_work", "max_work"):
            with self.assertRaises(v.Rejected) as failure:
                v.execute(malformed, [2, 1], policy)
            self.assertEqual(failure.exception.witness, {"code":"schema", "id":"format"})
        with self.assertRaises(v.Rejected) as failure:
            v.execute(malformed, [2, 1], actions=[1])
        self.assertEqual(failure.exception.witness, {"code":"guard", "id":"index"})

    def test_real_world_broken_laws_and_certificates(self):
        specs_dir = SOURCE.parent / "specs"
        arithmetic, flow, order = (v.loads((specs_dir / f"{world}.json").read_bytes())
                                   for world in ("gcd", "maxflow", "sorting"))
        numbers, network, permutation = (s["examples"][0]["input"] for s in (arithmetic, flow, order))
        bad = v.initial(arithmetic, numbers)
        bad["B"][0] = [0, 0]
        with self.assertRaises(v.Rejected) as failure:
            v.snapshot(arithmetic, numbers, bad)
        self.assertEqual(failure.exception.witness, {"code": "invariant", "id": "integer_ideal_and_bezout_rows"})
        for vec, witness_id in (([1, 0, 0, 0, 0], "internal_incidence_balance"),
                                ([9, 0, 9, 0, 0], "edge_capacity_bounds")):
            with self.assertRaises(v.Rejected) as failure:
                v.snapshot(flow, network, {"f": vec})
            self.assertEqual(failure.exception.witness, {"code": "invariant", "id": witness_id})
        unsorted = v.initial(order, permutation)
        unsorted["p"] = [1, 1, 3, 4, 5]
        with self.assertRaises(v.Rejected) as failure:
            v.snapshot(order, permutation, unsorted)
        self.assertEqual(failure.exception.witness, {"code": "invariant", "id": "wire_bijection"})
        # A constant nonnegative rank cannot certify an actual adjacent inversion step.
        frozen = dict(order, potential=1)
        with self.assertRaises(v.Rejected) as failure:
            v.execute(frozen, permutation)
        self.assertEqual(failure.exception.witness, {"code": "potential", "id": "rank"})
        # Replacing a certificate producer cannot discharge an independently expressed postcondition.
        for spec, inp, change in (
                (arithmetic, numbers, {"coefficients": ["lit", [0, 0]]}),
                (flow, network, {"capacity": -1}),
                (order, permutation, {"proper_crossings": 1})):
            fake = dict(spec, certificate=["merge", spec["certificate"], change])
            with self.assertRaises(v.Rejected) as failure:
                v.execute(fake, inp)
            self.assertEqual(failure.exception.witness["code"], "postcondition")

    def test_codec(self):
        for token in ('{"$z":"-0"}', '{"$z":"+2"}', '{"$z":"01"}', '9007199254740992',
                      '1.0', 'NaN', '{"a":1,"a":2}', '{"$z":"2","x":0}'):
            with self.subTest(token=token), self.assertRaises((ValueError, v.Rejected)):
                v.loads(token)
        big = 10**100 + 1
        self.assertEqual(v.loads(json.dumps(v.encode(big))), big)
        self.assertIs(v.encode(True), True)


if __name__ == "__main__":
    unittest.main()
