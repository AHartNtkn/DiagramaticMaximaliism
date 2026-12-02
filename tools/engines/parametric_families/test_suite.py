"""Run with python3 -m unittest -v test_suite from this directory."""

import ast
import json
import operator
import random
import unittest
from fractions import Fraction
from pathlib import Path

from checker import verify
from engine import solve


PROBES = Path(__file__).resolve().parent / "probes"
ORDER = {
    "eq": operator.eq, "ne": operator.ne, "lt": operator.lt,
    "le": operator.le, "gt": operator.gt, "ge": operator.ge,
}


def exact(expression, **variables):
    """Evaluate a single point directly with Fraction, without polynomial normalization."""
    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return Fraction(node.value)
        if isinstance(node, ast.Name):
            return Fraction(variables[node.id])
        if isinstance(node, ast.UnaryOp):
            sign = {ast.UAdd: operator.pos, ast.USub: operator.neg}[type(node.op)]
            return sign(visit(node.operand))
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow):
                assert right.denominator == 1 and right >= 0
                return left ** int(right)
            op = {ast.Add: operator.add, ast.Sub: operator.sub,
                  ast.Mult: operator.mul, ast.Div: operator.truediv}[type(node.op)]
            return op(left, right)
        raise AssertionError(f"unsupported test expression node {node!r}")
    return visit(ast.parse(str(expression), mode="eval").body)


def scalar(expression, n):
    if not isinstance(expression, dict):
        return exact(expression, n=n)
    if "exp" in expression:
        return expression["exp"] ** n
    if "ceil_div" in expression:
        dividend, divisor = expression["ceil_div"]
        return -(-scalar(dividend, n) // divisor)
    base, argument = expression["ceil_log"]
    target = scalar(argument, n)
    h, capacity = 0, 1
    while capacity < target:
        h, capacity = h + 1, capacity * base
    return h


def specification(claims, *, start=1, comparisons=()):
    return {"version": 1, "start": start, "claims": claims, "comparisons": list(comparisons)}


def read_probe(filename):
    return json.loads((PROBES / filename).read_text())


def relation(cid, lhs, op, rhs):
    return dict(id=cid, kind="relation", lhs=lhs, op=op, rhs=rhs)


def compress(*rows):
    return [dict(lo=lo, hi=hi, value=value) for lo, hi, value in rows]


class ParametricTests(unittest.TestCase):
    def test_nonpolynomial_maps_and_native_operations_are_invalid(self):
        inverse = dict(id="inverse", kind="left_inverse", forward=["1/x0"], inverse=["y0"])
        algebra = dict(id="algebra", kind="local_algebra", alphabet=2,
                       operations={"reciprocal": dict(arity=1, expr="1/x0")}, laws=[])
        for claim in (inverse, algebra):
            with self.subTest(kind=claim["kind"]):
                with self.assertRaises(ValueError):
                    solve(specification([claim]))

    def test_residue_asymptotic_scope_depends_on_feasibility_tail(self):
        spec = specification([
            dict(id="finite", kind="residue_code", count="n", slots=4),
            dict(id="all", kind="residue_code", count="3", slots=4)])
        records = self.claims(spec)
        self.assertEqual(records["finite"]["growth_scope"], "nominal_formulas_only")
        self.assertEqual(records["all"]["growth_scope"], "eventually_faithful_scheme")

    def test_typed_claim_arrays(self):
        cases = [dict(id="map", kind="left_inverse", forward="1", inverse=[]),
                 dict(id="kind", kind=123),
                 dict(id="law", kind="local_algebra", alphabet=2, operations={},
                      laws=[dict(id="identity", variables="x", lhs="x", rhs="x")])]
        for claim in cases:
            with self.subTest(claim=claim["id"]):
                with self.assertRaises(ValueError):
                    solve(specification([claim]))

    def certify(self, spec):
        cert = solve(spec)
        self.assertIs(verify(spec, cert), True)
        self.assertEqual([c["id"] for c in cert["claims"]], [c["id"] for c in spec["claims"]])
        return cert

    def claims(self, spec):
        return {c["id"]: c["result"] for c in self.certify(spec)["claims"]}

    def test_deception(self):
        answers = self.claims(read_probe("01_deception.json"))
        residue = answers["four_slots"]
        self.assertEqual(residue["status"], "refuted")
        self.assertEqual(residue["profile_scope"], "faithful_indices")
        self.assertEqual(residue["witness"], {"n": 5, "i": 0, "j": 4, "image": 0})
        self.assertEqual(residue["least_failure"], 5)
        for claim in [residue["faithful"], answers["vanishing_prefix"]]:
            self.assertEqual(claim["status"], "refuted")
            self.assertEqual(claim["intervals"], compress((1, 4, True), (5, None, False)))
            self.assertEqual((claim["least_failure"], claim["eventual_from"]), (5, 5))

    def test_prefix_of_other_lengths_and_shifted_start(self):
        for slots, start in [(1, 1), (6, 3), (9, 11)]:
            with self.subTest(slots=slots, start=start):
                claim = dict(id="r", kind="residue_code", count="n", slots=slots)
                answer = self.claims(specification([claim], start=start))["r"]
                index = max(start, slots+1)
                self.assertEqual(answer["least_failure"], index)
                self.assertEqual(answer["witness"], dict(n=index, i=0, j=slots, image=0))

    def test_word_scaling_and_capacity(self):
        answers = self.claims(read_probe("02_growth.json"))
        for n in [1, 2, 3, 4, 7, 8, 15, 16, 31, 32, 63]:
            lengths = {"one": 1, "logarithmic": n.bit_length(), "linear": n,
                       "quadratic": n*n, "exponential": 2**n}
            for cid, length in lengths.items():
                with self.subTest(n=n, claim=cid):
                    result = answers[cid]
                    self.assertTrue(result["faithful"])
                    self.assertEqual(result["law_status"], "not_requested")
                    expected = dict(d=length, cost=length, B=0, C_P=(length+2)//3,
                                    margin=Fraction(1, 2), viewport_min=1)
                    self.assertEqual({k: scalar(v, n) for k, v in result["profile"].items()}, expected)
                    self.assertEqual(scalar(result["lower_bounds"]["dimension"], n), length)
                    self.assertEqual(scalar(result["lower_bounds"]["rounds"], n), (length+2)//3)
        for cid, expected in [
            ("one", {"kind": "power", "degree": 0}), ("logarithmic", {"kind": "log"}),
            ("linear", {"kind": "power", "degree": 1}), ("quadratic", {"kind": "power", "degree": 2}),
            ("exponential", {"kind": "exp", "base": 2}),
        ]:
            for field in ["d", "cost", "C_P"]:
                self.assertEqual(answers[cid]["growth"][field], expected)

    def test_frontier_and_crossover(self):
        cert = self.certify(read_probe("03_crossover.json"))
        for item in cert["claims"]:
            result = item["result"]
            for n in [1, 2, 3, 10, 221]:
                cells = n*(n+1) if item["id"] == "flat" else 2*n+1
                self.assertEqual(scalar(result["profile"]["d"], n), cells)
                self.assertEqual(scalar(result["profile"]["cost"], n), cells)
                self.assertEqual(scalar(result["lower_bounds"]["format_dimension"], n), cells)
                self.assertEqual(scalar(result["profile"]["C_P"], n), 1)
        out = cert["comparisons"][0]["result"]
        self.assertEqual(out["intervals"], [
            dict(lo=1, hi=1, frontier=["flat"]), dict(lo=2, hi=None, frontier=["split"])])
        self.assertEqual((out["eventual_from"], out["eventual_frontier"]), (2, ["split"]))
        self.assertEqual(out["crossover"]["index"], 2)

    def test_frontier_tie_and_start(self):
        spec = read_probe("03_crossover.json")
        spec["start"] = 2
        for c in spec["claims"]:
            c["right"] = "n"
        out = self.certify(spec)["comparisons"][0]["result"]
        self.assertEqual([(i["lo"], i["hi"], set(i["frontier"])) for i in out["intervals"]],
                         [(2, 2, {"flat", "split"}), (3, None, {"split"})])
        self.assertIsNone(out["crossover"])

    def test_frontier_with_two_ties_and_three_strict_intervals(self):
        spec = read_probe("03_crossover.json")
        for scheme in spec["claims"]:
            scheme.update(left="(n-3)**2+1", right="2")
        result = self.certify(spec)["comparisons"][0]["result"]
        self.assertEqual([(r["lo"], r["hi"], set(r["frontier"])) for r in result["intervals"]],
                         [(1, 1, {"split"}), (2, 2, {"flat", "split"}), (3, 3, {"flat"}),
                          (4, 4, {"flat", "split"}), (5, None, {"split"})])
        self.assertEqual(result["eventual_from"], 5)
        self.assertIsNone(result["crossover"])

    def test_affine_rank(self):
        result = self.claims(read_probe("04_affine_threshold.json"))["mixtures"]
        self.assertEqual(result["status"], "refuted")
        self.assertEqual(result["least_failure"], 5)
        self.assertEqual(result["feasible"]["intervals"], compress((1, 4, True), (5, None, False)))
        self.assertEqual(result["obstruction"], dict(n=5, required=5, available=4))
        for n in [1, 3, 4, 5, 12]:
            self.assertEqual(scalar(result["minimum_dimension"], n), n)

    def test_clearance_and_zoom(self):
        answers = self.claims(read_probe("05_interaction.json"))
        for name, intervals in [("growing", compress((1, None, True))),
                                ("fixed", compress((1, 1, True), (2, None, False)))]:
            result = answers[name]
            self.assertEqual(result["clearance"]["intervals"], intervals)
            self.assertEqual(result["viewport_bound_kind"], "strict_infimum")
            for n in [1, 2, 3, 4, 7, 16, 64]:
                delta = Fraction(n if name == "growing" else 1, n)
                self.assertEqual(scalar(result["count"], n), (n+1)**2)
                self.assertEqual(scalar(result["delta"], n), delta)
                self.assertEqual(scalar(result["task_radius"], n), delta/2)
                self.assertEqual(scalar(result["grid_margin"], n), delta/2 - Fraction(1, 4))
                self.assertEqual(scalar(result["profile"]["viewport_min"], n), Fraction(n, 2))
                self.assertEqual(scalar(result["profile"]["cost"], n), 2*(n+1)**2)
        self.assertIsNone(answers["growing"]["packing_witness"])
        witness = answers["fixed"]["packing_witness"]
        self.assertEqual(witness["n"], 2)
        self.assertEqual(exact(witness["error"]), Fraction(1, 4))
        for key, expected in [("first", [0, 0]), ("second", [Fraction(1, 2), 0]),
                              ("midpoint", [Fraction(1, 4), 0])]:
            self.assertEqual([exact(v) for v in witness[key]], expected)
        pages = answers["pages"]
        for n in [1, 2, 3, 4, 7, 8, 15, 16, 127, 128]:
            h = scalar(pages["depth"], n)
            self.assertEqual(h, n.bit_length())
            self.assertEqual(scalar(pages["lower_bound"], n), h)
            self.assertLess(4**(h-1), (n+1)**2)
            self.assertGreaterEqual(4**h, (n+1)**2)

    def test_reversal(self):
        result = self.claims(read_probe("06_wiring.json"))["wires"]
        self.assertEqual(result["zero_crossings"]["intervals"],
                         compress((1, 1, True), (2, None, False)))
        for n in [1, 2, 7, 33]:
            sequence = list(reversed(range(n)))
            inversions = sum(x > y for i, x in enumerate(sequence) for y in sequence[i+1:])
            self.assertEqual(scalar(result["crossings"], n), inversions)
            self.assertEqual(scalar(result["lower_bound"], n), inversions)

    def test_laws_recurrence_and_polynomial_inverses(self):
        spec = read_probe("07_induction.json")
        cert = self.certify(spec)
        records = {c["id"]: c for c in cert["claims"]}
        algebra = records["bits"]
        self.assertTrue(algebra["result"]["closed"])
        self.assertTrue(algebra["result"]["induction"]["all_dimensions"])
        law_ids = {"absorption", "distributive", "involution"}
        self.assertEqual({x["id"] for x in algebra["result"]["laws"] if x["holds"]}, law_ids)
        self.assertEqual(set(records["coordinate_words"]["result"]["absorbed_laws"]), law_ids)
        self.assertEqual(records["coordinate_words"]["result"]["law_status"], "proved")
        tables = algebra["proof"]["operation_values"]
        self.assertEqual([exact(x) for x in tables["meet"]], [0, 0, 0, 1])
        self.assertEqual([exact(x) for x in tables["join"]], [0, 1, 1, 1])
        self.assertEqual([exact(x) for x in tables["complement"]], [1, 0])
        recurrence = records["sum"]["result"]
        self.assertEqual(recurrence["status"], "proved")
        self.assertEqual(recurrence["step"]["intervals"], compress((1, None, True)))
        self.assertIs(records["shear"]["result"]["faithful"], True)
        rejected = records["prefix_inverse"]["result"]
        self.assertEqual((rejected["status"], rejected["least_failure"]), ("refuted", 5))
        self.assertIsNone(rejected["faithful"])
        w = rejected["witness"]
        self.assertEqual((w["n"], w["coordinate"]), (5, 0))
        n, (x,) = w["n"], w["x"]
        residual = (n-1)*(n-2)*(n-3)*(n-4)*x
        self.assertNotEqual(residual, 0)
        self.assertEqual(exact(w["residual"]), residual)

    def test_local_false_law_and_nonclosure(self):
        spec = read_probe("07_induction.json")
        algebra = spec["claims"][0]
        algebra["laws"] = [dict(id="wrong", variables=["a", "b"], lhs="meet(a,b)", rhs="join(a,b)")]
        result = self.claims(specification([algebra]))["bits"]
        self.assertTrue(result["closed"])
        self.assertFalse(result["laws"][0]["holds"])
        self.assertFalse(result["induction"]["all_dimensions"])
        algebra["operations"]["join"]["expr"] = "x0+x1"
        result = self.claims(specification([algebra]))["bits"]
        self.assertEqual((result["status"], result["closed"]), ("refuted", False))

    def test_word_uses_only_proved_local_laws(self):
        spec = read_probe("07_induction.json")
        algebra, word = spec["claims"][:2]
        algebra["laws"] = [algebra["laws"][0],
                           dict(id="wrong", variables=["a"], lhs="complement(a)", rhs="a")]
        results = self.claims(specification([algebra, word]))
        self.assertEqual(results["bits"]["status"], "refuted")
        self.assertTrue(results["bits"]["closed"])
        self.assertEqual(results["coordinate_words"]["absorbed_laws"], ["absorption"])
        self.assertEqual(results["coordinate_words"]["rejected_laws"],
                         [dict(id="wrong", least_failure=1, constant_letters={"a": 0})])
        self.assertEqual(results["coordinate_words"]["law_status"], "partial")

    def test_law_op_arguments_must_be_native_terms(self):
        algebra = read_probe("07_induction.json")["claims"][0]
        algebra["laws"] = [dict(id="untyped", variables=["a", "b"],
                                lhs="meet(a+2,b)", rhs="meet(a,b)")]
        with self.assertRaises(ValueError):
            solve(specification([algebra]))

    def test_failed_recurrence_indices(self):
        base = dict(kind="recurrence", closed="n", multiplier="1", increment="1")
        spec = specification([dict(base, id="base", initial="0"),
                              dict(base, id="step", initial="n", increment="n-2")], start=3)
        records = self.claims(spec)
        self.assertEqual(records["base"]["least_failure"], 3)
        self.assertEqual(records["step"]["step"]["least_failure"], 4)
        self.assertEqual(records["step"]["least_failure"], 5)

    def test_guards_and_multiple_intervals(self):
        examples = [
            ("removable", "(n**2-4)/(n-2)", "eq", "n+2",
             compress((1, 1, True), (2, 2, None), (3, None, True))),
            ("nested", "1/(1/(n-3))", "eq", "n-3",
             compress((1, 2, True), (3, 3, None), (4, None, True))),
            ("zero_guard", "(n-n)/(n-n)", "eq", "0", compress((1, None, None))),
            ("guard_power_zero", "(1/(n-2))**0", "eq", "1",
             compress((1, 1, True), (2, 2, None), (3, None, True))),
            ("sign", "(n-3)/(n-2)", "gt", "0",
             compress((1, 1, True), (2, 2, None), (3, 3, False), (4, None, True))),
            ("before_pole", "1/(n-5)", "gt", "0",
             compress((1, 4, False), (5, 5, None), (6, None, True))),
            ("off_integer", "(2*n-3)*(2*n-7)", "lt", "0",
             compress((1, 1, False), (2, 3, True), (4, None, False))),
        ]
        spec = specification([relation(*row[:4]) for row in examples])
        records = self.claims(spec)
        for name, _, _, _, expected in examples:
            with self.subTest(name=name):
                r = records[name]
                self.assertEqual(r["intervals"], expected)
                self.assertEqual((r["eventual_from"], r["eventual_value"]),
                                 (expected[-1]["lo"], expected[-1]["value"]))
                failure = next(i for i in expected if i["value"] is not True)
                self.assertEqual(r["least_failure"], failure["lo"])
                self.assertEqual(r["status"], "undefined" if failure["value"] is None else "refuted")

    def test_integer_valued_and_unsupported(self):
        def word(cid, length):
            return dict(id=cid, kind="word", alphabet=2, length=length, parallel=2)
        spec = specification([word("tri", "n*(n+1)/2"), word("fractions", "n/2"),
                              word("bad_at_ten", "(n-10)**2"), word("hole", "(n*n-1)/(n-1)"),
                              dict(id="unknown", kind="unrecognized_constructor")])
        records = self.claims(spec)
        self.assertEqual(records["tri"]["status"], "proved")
        for name in ["fractions", "bad_at_ten", "hole", "unknown"]:
            self.assertEqual(records[name]["status"], "unsupported")
        for n in [1, 2, 3, 12]:
            self.assertEqual(scalar(records["tri"]["profile"]["d"], n), sum(range(n+1)))

    def test_other_alphabets_branching_and_viewport(self):
        claims = [
            dict(id="letters", kind="word", alphabet=5, length={"ceil_log": [3, "n+1"]},
                 parallel=2),
            dict(id="pages", kind="zoom", count="n", branching=3, leaf_capacity=4),
            dict(id="many_axes", kind="grid", side="2*n+1", axes=5, width="2",
                 error="0", parallel=2),
        ]
        results = self.claims(specification(claims))
        for n in [1, 2, 3, 4, 5, 8, 9, 12, 13, 27, 36, 37]:
            length = next(h for h in range(10) if 3**h >= n+1)
            depth = next(h for h in range(10) if 4*3**h >= n)
            word = results["letters"]["profile"]
            self.assertEqual(scalar(word["d"], n), length)
            self.assertEqual(scalar(word["C_P"], n), (length+1)//2)
            self.assertEqual(scalar(word["viewport_min"], n), 4)
            self.assertEqual(scalar(results["pages"]["depth"], n), depth)
            grid = results["many_axes"]
            self.assertEqual(scalar(grid["count"], n), (2*n+1)**5)
            self.assertEqual(scalar(grid["profile"]["C_P"], n), 3)
            self.assertEqual(scalar(grid["profile"]["viewport_min"], n), 0)
            self.assertEqual(scalar(grid["grid_margin"], n), Fraction(1, 2*n))
        self.assertEqual(results["many_axes"]["clearance"]["intervals"], compress((1, None, True)))

    def test_positive_clearance_tending_to_zero(self):
        # W(n) is strictly above n/2 at every index, with no fixed positive slack in radius.
        result = self.claims(specification([
            dict(id="near", kind="grid", side="n+1", axes=1, width="n/2+1/n",
                 error="1/4", parallel=1)
        ]))["near"]
        self.assertEqual(result["clearance"]["intervals"], compress((1, None, True)))
        self.assertEqual(result["growth"]["margin"], {"kind": "power", "degree": -2})
        for n in [1, 2, 7, 99]:
            self.assertEqual(scalar(result["grid_margin"], n), Fraction(1, 2*n*n))

    def test_rectangular_polynomial_inverse(self):
        # Projection recovers x from the two-coordinate map x -> (x, x^2).
        specs = [dict(id="chart", kind="left_inverse", forward=["x0", "x0**2"], inverse=["y0"]),
                 dict(id="wrong", kind="left_inverse", forward=["x0+x1"], inverse=["y0", "0"])]
        records = self.claims(specification(specs, start=7))
        self.assertIs(records["chart"]["faithful"], True)
        failed = records["wrong"]
        self.assertEqual(failed["least_failure"], 7)
        w = failed["witness"]
        x, y = w["x"]
        residual = (x+y, 0)[w["coordinate"]] - (x, y)[w["coordinate"]]
        self.assertNotEqual(residual, 0)
        self.assertEqual(exact(w["residual"]), residual)

    def test_equivalent_polynomials_describe_the_same_pair_task(self):
        spec = read_probe("03_crossover.json")
        spec["claims"][1].update(left="(2*n+n)/3", right="1+n")
        result = self.certify(spec)["comparisons"][0]["result"]
        self.assertEqual(result["crossover"]["index"], 2)
        self.assertEqual(result["eventual_frontier"], ["split"])

    def test_incomparable_tasks(self):
        spec = read_probe("03_crossover.json")
        spec["claims"][1]["right"] = "n+2"
        try:
            cert = solve(spec)
        except ValueError:
            return
        self.assertIs(verify(spec, cert), True)
        self.assertEqual(cert["comparisons"][0]["result"]["status"], "unsupported")

    def test_invalid_specification_fields(self):
        repeated = relation("duplicate", "n", "ge", "0")
        for spec in [
            specification([repeated, repeated]),
            specification([], start=0),
            specification([], start=True),
            dict(specification([]), version=41),
        ]:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    solve(spec)

    def test_renamed_schemes(self):
        spec = read_probe("03_crossover.json")
        for record, new in zip(spec["claims"], ["Zeta", "Alpha"]):
            record["id"] = new
        spec["comparisons"][0]["id"] = "some_other_name"
        spec["comparisons"][0]["schemes"] = ["Alpha", "Zeta"]
        out = self.certify(spec)["comparisons"][0]["result"]
        self.assertEqual([i["frontier"] for i in out["intervals"]], [["Zeta"], ["Alpha"]])

    def test_generated_rational_relations(self):
        rng = random.Random(113)

        def coefficients():
            return [rng.randint(-2, 2) for _ in range(3)]

        def polynomial(a):
            return f"({a[0]}+({a[1]})*n+({a[2]})*n**2)"

        def value(a, n):
            return a[0] + a[1]*n + a[2]*n*n

        for start in [1, 3, 8]:
            claims, cases = [], []
            for j in range(30):
                a, b, c, d = (coefficients() for _ in range(4))
                op = list(ORDER)[j % len(ORDER)]
                cid = f"case{j}"
                claims.append(relation(cid, f"{polynomial(a)}/{polynomial(b)}", op,
                                       f"{polynomial(c)}/{polynomial(d)}"))
                cases.append((cid, a, b, c, d, ORDER[op]))
            records = self.claims(specification(claims, start=start))
            for cid, a, b, c, d, compare in cases:
                with self.subTest(start=start, cid=cid):
                    rows = records[cid]["intervals"]
                    self.assertEqual(rows[0]["lo"], start)
                    self.assertIsNone(rows[-1]["hi"])
                    for first, second in zip(rows, rows[1:]):
                        self.assertEqual(first["hi"]+1, second["lo"])
                        self.assertIsNot(first["value"], second["value"])
                    # Numerator of ad-bc has integer coefficients of magnitude <=24.
                    # Each nonzero leading coefficient has magnitude >=1, hence
                    # every root of it or of b,d has modulus <=25.
                    for n in [*range(start, 28), 113, 1009]:
                        try:
                            truth = compare(Fraction(value(a, n), value(b, n)),
                                            Fraction(value(c, n), value(d, n)))
                        except ZeroDivisionError:
                            truth = None
                        row = next(i for i in rows if i["hi"] is None or n <= i["hi"])
                        self.assertIs(row["value"], truth)
                    self.assertLessEqual(rows[-1]["lo"], 26)
                    first_failure = next((i for i in rows if i["value"] is not True), None)
                    expected_index = first_failure["lo"] if first_failure else None
                    self.assertEqual(records[cid]["least_failure"], expected_index)


if __name__ == "__main__":
    unittest.main()
