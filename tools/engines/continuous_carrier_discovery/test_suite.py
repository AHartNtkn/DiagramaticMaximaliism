"""Behavioral and exact-arithmetic property tests for the Q110 deliverable.

Run ``python3 -m unittest -v test_suite`` from this directory.  Fixture
transformations and sample evaluations below are independent of the engine's
polynomial implementation.  Expected dimensions/frontiers are hand-derived.
"""

from __future__ import annotations

import copy
from fractions import Fraction
import importlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from test_exact import ExactArithmeticTests
from test_checker import CheckerCertificateTests


ROOT = Path(__file__).resolve().parent
FAMILIES = ["affine", "rational", "invariant", "polytope", "spectrahedral", "quadratic"]


def polynomial(*terms):
    return [[str(coefficient), list(exponents)] for coefficient, exponents in terms]


def specification(variables, equations=(), inequalities=(), operations=(),
                  symmetries=(), laws=(), semantics="states", families=None):
    return {
        "schema": "q110.spec.v1",
        "variables": list(variables),
        "equations": list(equations),
        "inequalities": list(inequalities),
        "operations": list(operations),
        "symmetries": list(symmetries),
        "laws": list(laws),
        "policy": {
            "semantics": semantics,
            "families": list(FAMILIES if families is None else families),
            "rational_point_bound": 6,
        },
    }


def fixtures():
    """Opaque inputs: no shape/domain label is a field of any specification."""
    constraint = {"id": "law0", "kind": "constraint", "constraint": "p0"}
    circle = specification(
        ["r", "s"],
        equations=[{"id": "p0", "poly": polynomial((1, (2, 0)), (1, (0, 2)), (-1, (0, 0)))}],
        laws=[constraint],
    )
    graph = specification(
        ["a", "b"],
        equations=[{"id": "p0", "poly": polynomial((1, (0, 1)), (-1, (2, 0)))}],
        laws=[constraint],
    )
    anchored = specification(
        ["a", "b", "c", "d"],
        equations=[{"id": "p0", "poly": polynomial((1, (2, 0, 0, 0)), (1, (0, 2, 0, 0)), (-1, (0, 0, 0, 0)))}],
        symmetries=[{"id": "g0", "kind": "linear_flow", "generator": [
            ["0", "-1", "0", "0"], ["1", "0", "0", "0"],
            ["0", "0", "0", "-1"], ["0", "0", "1", "0"]]}],
        laws=[constraint, {"id": "law1", "kind": "orbit_invariance", "symmetry": "g0"}],
        semantics="orbits",
    )
    triangle = specification(
        ["u", "v"],
        inequalities=[
            {"id": "p0", "poly": polynomial((1, (1, 0)))},
            {"id": "p1", "poly": polynomial((1, (0, 1)))},
            {"id": "p2", "poly": polynomial((1, (0, 0)), (-1, (1, 0)), (-1, (0, 1)))},
        ],
        operations=[{"id": "o0", "kind": "mixture"}],
        laws=[constraint,
              {"id": "law1", "kind": "constraint", "constraint": "p1"},
              {"id": "law2", "kind": "constraint", "constraint": "p2"},
              {"id": "law3", "kind": "mixture", "operation": "o0"}],
    )
    disk = specification(
        ["m", "n"],
        inequalities=[{"id": "p0", "poly": polynomial((1, (0, 0)), (-1, (2, 0)), (-1, (0, 2)))}],
        operations=[{"id": "o0", "kind": "mixture"}],
        laws=[constraint, {"id": "law1", "kind": "mixture", "operation": "o0"}],
    )
    elliptic = specification(
        ["e", "f"],
        equations=[{"id": "p0", "poly": polynomial((1, (0, 2)), (-1, (3, 0)), (1, (1, 0)))}],
        laws=[constraint],
    )
    scaling = specification(
        ["h", "j"],
        symmetries=[{"id": "g0", "kind": "positive_scaling"}],
        laws=[{"id": "law0", "kind": "orbit_invariance", "symmetry": "g0"}],
        semantics="orbits",
    )
    conservation = specification(
        ["q", "p"],
        operations=[{"id": "o0", "kind": "vector_field", "components": [
            polynomial((-1, (0, 1))), polynomial((1, (1, 0)))]}],
        laws=[{"id": "law0", "kind": "conservation", "operation": "o0",
               "poly": polynomial((1, (2, 0)), (1, (0, 2)))}],
    )
    high_degree = specification(
        ["k", "l"],
        equations=[{"id": "p0", "poly": polynomial((1, (0, 2)), (-1, (5, 0)), (1, (1, 0)), (-1, (0, 0)))}],
        laws=[constraint],
    )
    affine = specification(
        ["i", "j", "k"],
        equations=[{"id": "p0", "poly": polynomial((1, (1, 0, 0)), (2, (0, 1, 0)), (-1, (0, 0, 1)), (-3, (0, 0, 0)))}],
        laws=[constraint],
    )
    square = specification(
        ["u", "v"],
        inequalities=[
            {"id": "p0", "poly": polynomial((1, (1, 0)))},
            {"id": "p1", "poly": polynomial((1, (0, 1)))},
            {"id": "p2", "poly": polynomial((1, (0, 0)), (-1, (1, 0)))},
            {"id": "p3", "poly": polynomial((1, (0, 0)), (-1, (0, 1)))},
        ],
        operations=[{"id": "o0", "kind": "mixture"}],
        laws=[{"id": "law0", "kind": "mixture", "operation": "o0"}],
    )
    translated = specification(
        ["a", "b"],
        equations=[{"id": "p0", "poly": polynomial((1, (2, 0)), (2, (1, 1)), (2, (0, 2)), (2, (0, 1)))}],
        laws=[constraint],
    )
    return {
        "01_circle": circle,
        "02_polynomial_graph": graph,
        "03_anchored_rotation": anchored,
        "04_simplex": triangle,
        "05_disk": disk,
        "06_elliptic": elliptic,
        "07_scaling": scaling,
        "08_conservation": conservation,
        "09_high_degree": high_degree,
        "10_affine": affine,
        "11_square": square,
        "12_translated_ellipse": translated,
    }


def write_probes():
    directory = ROOT / "probes"
    directory.mkdir(exist_ok=True)
    for name, spec in fixtures().items():
        (directory / (name + ".json")).write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")


def read_polynomial(poly):
    result = {}
    for coefficient, exponents in poly:
        exponent = tuple(exponents)
        result[exponent] = result.get(exponent, Fraction(0)) + Fraction(coefficient)
    return {e: c for e, c in result.items() if c}


def dump_polynomial(poly):
    return [[str(coefficient), list(exponents)]
            for exponents, coefficient in sorted(poly.items()) if coefficient]


def add_polynomials(first, second):
    result = dict(first)
    for exponent, coefficient in second.items():
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
        if not result[exponent]:
            del result[exponent]
    return result


def multiply_polynomials(first, second):
    result = {}
    for e1, c1 in first.items():
        for e2, c2 in second.items():
            exponent = tuple(a + b for a, b in zip(e1, e2))
            result[exponent] = result.get(exponent, Fraction(0)) + c1 * c2
    return {e: c for e, c in result.items() if c}


def substitute_linear(poly, matrix):
    """Independently expand p(Mz); used only for change-of-basis fixtures."""
    n = len(matrix)
    linear_forms = []
    for row in matrix:
        form = {}
        for j, value in enumerate(row):
            if value:
                exponent = [0] * n
                exponent[j] = 1
                form[tuple(exponent)] = Fraction(value)
        linear_forms.append(form)
    result = {}
    for coefficient, exponents in poly:
        term = {(0,) * n: Fraction(coefficient)}
        for form, power in zip(linear_forms, exponents):
            for _ in range(power):
                term = multiply_polynomials(term, form)
        result = add_polynomials(result, term)
    return dump_polynomial(result)


def matrix_multiply(first, second):
    return [[sum((Fraction(a) * Fraction(b) for a, b in zip(row, column)), Fraction(0))
             for column in zip(*second)] for row in first]


def transform_spec(spec, matrix, inverse):
    """x=M z, vector fields/maps transform by M^-1 and generators conjugate."""
    n = len(matrix)
    product = matrix_multiply(matrix, inverse)
    if product != [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]:
        raise ValueError("fixture change of basis must have the stated inverse")
    result = copy.deepcopy(spec)
    for collection in ("equations", "inequalities"):
        for item in result[collection]:
            item["poly"] = substitute_linear(item["poly"], matrix)
    for law in result["laws"]:
        if "poly" in law:
            law["poly"] = substitute_linear(law["poly"], matrix)
    for operation in result["operations"]:
        if "components" in operation:
            old = [read_polynomial(substitute_linear(p, matrix)) for p in operation["components"]]
            operation["components"] = []
            for row in inverse:
                poly = {}
                for coefficient, source in zip(row, old):
                    poly = add_polynomials(poly, {e: Fraction(coefficient) * c for e, c in source.items()})
                operation["components"].append(dump_polynomial(poly))
    for symmetry in result["symmetries"]:
        if "generator" in symmetry:
            value = matrix_multiply(matrix_multiply(inverse, symmetry["generator"]), matrix)
            symmetry["generator"] = [[str(x) for x in row] for row in value]
    result["variables"] = ["new_" + str(i) for i in range(n)]
    return result


def permute_spec(spec, permutation):
    """New coordinate i is old coordinate permutation[i]."""
    n = len(permutation)
    matrix = [[int(permutation[j] == i) for j in range(n)] for i in range(n)]
    inverse = [list(column) for column in zip(*matrix)]
    return transform_spec(spec, matrix, inverse)


def scramble_terms(spec, seed):
    """Insert cancelling terms, split coefficients, and reorder all monomials."""
    result = copy.deepcopy(spec)
    rng = random.Random(seed)
    polys = [x["poly"] for key in ("equations", "inequalities") for x in result[key]]
    polys.extend(law["poly"] for law in result["laws"] if "poly" in law)
    polys.extend(p for operation in result["operations"] for p in operation.get("components", []))
    n = len(spec["variables"])
    for poly in polys:
        replacement = []
        for coefficient, exponents in poly:
            half = Fraction(coefficient) / 2
            replacement.extend([[str(half), list(exponents)], [str(half), list(exponents)]])
        exponent = [0] * n
        exponent[rng.randrange(n)] = 3
        replacement.extend([["7/11", exponent], ["-7/11", list(exponent)]])
        rng.shuffle(replacement)
        poly[:] = replacement
    return result


def evaluate_polynomial(poly, values):
    total = Fraction(0)
    for coefficient, exponents in poly:
        term = Fraction(coefficient)
        for value, power in zip(values, exponents):
            term *= Fraction(value) ** power
        total += term
    return total


def evaluate_rational(rational, values):
    return evaluate_polynomial(rational["num"], values) / evaluate_polynomial(rational["den"], values)


def score(carrier):
    m = carrier["metrics"]
    return (m["intrinsic_dimension"], tuple(sorted(carrier["absorbed_laws_A"])),
            m["algebraic_degree"], m["chart_count"], m["singularity_count"])


def signature(result):
    candidates = {carrier["id"]: carrier for carrier in result["carriers"]}
    return (
        result["status"],
        tuple(sorted((carrier["family"], carrier["kind"], score(carrier)) for carrier in candidates.values())),
        tuple(sorted(score(candidates[cid]) for cid in result["pareto_frontier"])),
        tuple(sorted((item["family"], item["kind"]) for item in result["obstructions"])),
        tuple(sorted((name, item["status"]) for name, item in result["family_reports"].items())),
    )


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.specs = fixtures()
        cls.engine = importlib.import_module("engine") if (ROOT / "engine.py").exists() else None
        cls.checker = importlib.import_module("checker") if (ROOT / "checker.py").exists() else None

    def run_spec(self, spec):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        self.assertIsNotNone(self.checker, "checker.py is not implemented yet")
        result = self.engine.discover(copy.deepcopy(spec))
        checked = self.checker.check_result(spec, result)
        self.assertTrue(checked["valid"], checked["errors"])
        self.assertEqual(checked["checked_carriers"], len(result["carriers"]))
        self.assertEqual(checked["checked_obstructions"], len(result["obstructions"]))
        return result

    def carrier(self, result, kind):
        matches = [item for item in result["carriers"] if item["kind"] == kind]
        self.assertEqual(len(matches), 1, (kind, [item["kind"] for item in result["carriers"]]))
        return matches[0]

    def assert_no_floats(self, value):
        self.assertNotIsInstance(value, float)
        if isinstance(value, dict):
            for key, item in value.items():
                self.assert_no_floats(key)
                self.assert_no_floats(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                self.assert_no_floats(item)

    def test_every_probe_passes_independent_checker(self):
        for name, spec in self.specs.items():
            with self.subTest(name=name):
                result = self.run_spec(spec)
                self.assert_no_floats(result)
                self.assertEqual(result["schema"], "q110.result.v1")

    def test_circle_exact_pareto_tradeoff(self):
        result = self.run_spec(self.specs["01_circle"])
        atlas = self.carrier(result, "conic_atlas")
        shell = self.carrier(result, "quadratic_shell")
        self.assertEqual(score(atlas), (1, ("law0",), 1, 2, 0))
        self.assertEqual(score(shell), (1, ("law0",), 2, 1, 0))
        self.assertEqual(atlas["metrics"]["ambient_dimension"], 1)
        self.assertEqual(atlas["metrics"]["decoder_degree"], 2)
        self.assertEqual(set(result["pareto_frontier"]), {atlas["id"], shell["id"]})

    def test_pareto_compares_law_sets_by_inclusion_not_cardinality(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        def candidate(cid, laws, degree):
            return {"id": cid, "absorbed_laws_A": laws,
                    "metrics": {"intrinsic_dimension": 1, "algebraic_degree": degree,
                                "chart_count": 1, "singularity_count": 0}}
        first = candidate("a", ["p", "q"], 1)
        second = candidate("b", ["r"], 2)
        worse = candidate("c", ["p"], 3)
        self.assertFalse(self.engine.dominates(first, second))
        self.assertFalse(self.engine.dominates(second, first))
        self.assertTrue(self.engine.dominates(first, worse))
        self.assertFalse(self.engine.dominates(first, first))
        for ordering in itertools.permutations([first, second, worse]):
            self.assertEqual(set(self.engine.pareto(list(ordering))), {"a", "b"})

    def test_pareto_does_not_scalarize_degree_against_chart_count(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        def candidate(cid, degree, charts):
            return {"id": cid, "absorbed_laws_A": ["law"],
                    "metrics": {"intrinsic_dimension": 1, "algebraic_degree": degree,
                                "chart_count": charts, "singularity_count": 0}}
        first, second = candidate("a", 1, 2), candidate("b", 2, 1)
        tied = candidate("a_tie", 1, 2)
        self.assertEqual(set(self.engine.pareto([first, second, tied])), {"a", "b", "a_tie"})

    def test_atlas_covers_each_other_charts_missing_point(self):
        spec = self.specs["01_circle"]
        atlas = self.carrier(self.run_spec(spec), "conic_atlas")
        charts = atlas["maps"]["charts"]
        self.assertEqual(len(charts), 2)
        basepoints = []
        for chart in charts:
            point = [evaluate_rational(f, [0]) for f in chart["decode"]]
            basepoints.append(point)
            self.assertEqual(evaluate_polynomial(spec["equations"][0]["poly"], point), 0)
        self.assertNotEqual(basepoints[0], basepoints[1])
        for i, point in enumerate(basepoints):
            self.assertEqual(evaluate_rational(charts[i]["encode"][0], point), 0)
            self.assertEqual(evaluate_polynomial(charts[1-i]["encode"][0]["den"], point), 0)
        for chart in charts:
            for parameter in [Fraction(-7, 3), Fraction(-1), Fraction(0), Fraction(2, 5), Fraction(4)]:
                point = [evaluate_rational(f, [parameter]) for f in chart["decode"]]
                self.assertEqual(evaluate_polynomial(spec["equations"][0]["poly"], point), 0)
                self.assertEqual(evaluate_rational(chart["encode"][0], point), parameter)

    def test_polynomial_graph_lowers_ambient_dimension(self):
        result = self.run_spec(self.specs["02_polynomial_graph"])
        graph = self.carrier(result, "polynomial_graph")
        self.assertEqual(score(graph), (1, ("law0",), 1, 1, 0))
        self.assertEqual(graph["metrics"]["decoder_degree"], 2)
        for parameter in [Fraction(-5, 2), Fraction(0), Fraction(17, 9)]:
            point = [evaluate_rational(f, [parameter]) for f in graph["maps"]["decode"]]
            self.assertEqual(point[1], point[0] ** 2)

    def test_rotation_quotient_syzygy_and_compression(self):
        result = self.run_spec(self.specs["03_anchored_rotation"])
        free = self.carrier(result, "anchored_rotation_free")
        syzygy = self.carrier(result, "anchored_rotation_syzygy")
        self.assertEqual(score(free), (2, ("law0", "law1"), 1, 1, 0))
        self.assertEqual(syzygy["metrics"]["ambient_dimension"], 3)
        self.assertLess(syzygy["metrics"]["ambient_dimension"], 4)
        self.assertEqual(syzygy["metrics"]["intrinsic_dimension"], 2)
        self.assertEqual(result["pareto_frontier"], [free["id"]])
        for c, d in [(Fraction(2), Fraction(-3)), (Fraction(1, 3), Fraction(4, 7))]:
            native = [c, d, c*c+d*d]
            point = [evaluate_rational(f, native) for f in syzygy["maps"]["decode"]]
            encoded = [evaluate_rational(f, point) for f in syzygy["maps"]["encode"]]
            self.assertEqual(encoded, native)

    def test_simplex_has_exact_vertices_and_native_mixture(self):
        result = self.run_spec(self.specs["04_simplex"])
        hull = self.carrier(result, "polytope_hull")
        self.assertEqual(score(hull), (2, ("law0", "law1", "law2", "law3"), 1, 1, 0))
        self.assertEqual(len(hull["witness"]["vertices"]), 3)
        actual = set()
        for native in hull["witness"]["vertices"]:
            actual.add(tuple(evaluate_rational(f, native) for f in hull["maps"]["decode"]))
        self.assertEqual(actual, {(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))})

    def test_square_uses_points_not_barycentric_records_as_states(self):
        hull = self.carrier(self.run_spec(self.specs["11_square"]), "polytope_hull")
        self.assertEqual(len(hull["witness"]["vertices"]), 4)
        self.assertEqual(hull["metrics"]["ambient_dimension"], 2)
        self.assertEqual(len(hull["maps"]["encode"]), 2)
        self.assertEqual(hull["native"]["kind"], "convex_hull")

    def test_disk_curvature_obstruction_and_lmi_success(self):
        result = self.run_spec(self.specs["05_disk"])
        body = self.carrier(result, "quadratic_body")
        lmi = self.carrier(result, "ellipsoid_lmi")
        self.assertEqual(score(body), (2, ("law0", "law1"), 1, 1, 0))
        self.assertEqual(score(body), score(lmi))
        self.assertEqual(set(result["pareto_frontier"]), {body["id"], lmi["id"]})
        self.assertTrue(any(x["kind"] == "curved_not_polyhedral" and x["family"] == "polytope" for x in result["obstructions"]))
        self.assertFalse(any(x["family"] == "polytope" for x in result["carriers"]))

    def test_elliptic_returns_obstruction_not_approximation(self):
        result = self.run_spec(self.specs["06_elliptic"])
        self.assertEqual(result["status"], "OBSTRUCTED")
        self.assertEqual(result["carriers"], [])
        self.assertTrue(any(x["kind"] == "squarefree_cubic" for x in result["obstructions"]))
        self.assertEqual(result["family_reports"]["rational"]["status"], "OBSTRUCTED")

    def test_scaling_distinguishes_orbits_from_polynomial_invariants(self):
        result = self.run_spec(self.specs["07_scaling"])
        self.assertEqual(result["status"], "OBSTRUCTED")
        self.assertEqual(result["carriers"], [])
        obstruction = next(x for x in result["obstructions"] if x["kind"] == "scaling_nonseparation")
        self.assertNotEqual(obstruction["witness"]["first"], obstruction["witness"]["second"])

    def test_conservation_becomes_a_native_energy_coordinate(self):
        result = self.run_spec(self.specs["08_conservation"])
        foliation = self.carrier(result, "quadratic_foliation")
        self.assertEqual(foliation["laws"]["law0"]["tier"], "A")
        self.assertEqual(foliation["metrics"]["intrinsic_dimension"], 2)
        self.assertEqual(foliation["metrics"]["ambient_dimension"], 3)
        self.assertEqual(foliation["native"]["kind"], "quadratic_graph")
        for point in [(Fraction(3), Fraction(4)), (Fraction(1, 2), Fraction(-2, 3))]:
            encoded = [evaluate_rational(f, point) for f in foliation["maps"]["encode"]]
            self.assertEqual(encoded[-1], point[0]**2 + point[1]**2)

    def test_squarefree_cubic_with_quadratic_term_is_obstructed(self):
        spec = copy.deepcopy(self.specs["06_elliptic"])
        spec["equations"][0]["poly"] = polynomial((2, (0, 2)), (-2, (3, 0)), (4, (2, 0)), (2, (1, 0)), (-4, (0, 0)))
        result = self.run_spec(spec)
        self.assertTrue(any(x["kind"] == "squarefree_cubic" for x in result["obstructions"]))

    def test_repeated_root_cubic_does_not_receive_a_genus_one_certificate(self):
        spec = copy.deepcopy(self.specs["06_elliptic"])
        spec["equations"][0]["poly"] = polynomial((1, (0, 2)), (-1, (3, 0)), (1, (2, 0)))
        result = self.run_spec(spec)
        self.assertFalse(any(x["kind"] == "squarefree_cubic" for x in result["obstructions"]))

    def test_one_dimensional_ball_is_not_declared_nonpolyhedral(self):
        spec = specification(["u"], inequalities=[{"id": "p0", "poly": polynomial((1, (0,)), (-1, (2,)))}])
        result = self.run_spec(spec)
        self.assertFalse(any(x["kind"] == "curved_not_polyhedral" for x in result["obstructions"]))
        self.assertTrue(any(c["kind"] == "quadratic_body" for c in result["carriers"]))

    def test_indefinite_conserved_quadratic_is_diagonalized(self):
        spec = specification(["u", "v"],
            operations=[{"id": "o0", "kind": "vector_field", "components": [polynomial((1, (1, 0))), polynomial((-1, (0, 1)))]}],
            laws=[{"id": "law0", "kind": "conservation", "operation": "o0", "poly": polynomial((2, (1, 1)))}])
        foliation = self.carrier(self.run_spec(spec), "quadratic_foliation")
        diagonal = [Fraction(x) for x in foliation["witness"]["diagonal"]]
        self.assertEqual(sum(x > 0 for x in diagonal), 1)
        self.assertEqual(sum(x < 0 for x in diagonal), 1)
        self.assertEqual(foliation["laws"]["law0"]["tier"], "A")

    def test_high_degree_control_is_honestly_inconclusive(self):
        result = self.run_spec(self.specs["09_high_degree"])
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["carriers"], [])
        self.assertEqual(result["obstructions"], [])
        self.assertTrue(all(v["status"] == "INCONCLUSIVE" for v in result["family_reports"].values()))

    def test_affine_rank_and_inverse_are_exact(self):
        result = self.run_spec(self.specs["10_affine"])
        affine = self.carrier(result, "affine_space")
        self.assertEqual(affine["metrics"]["intrinsic_dimension"], 2)
        self.assertEqual(affine["metrics"]["ambient_dimension"], 2)
        point = [Fraction(3), Fraction(2), Fraction(4)]
        native = [evaluate_rational(f, point) for f in affine["maps"]["encode"]]
        reconstructed = [evaluate_rational(f, native) for f in affine["maps"]["decode"]]
        self.assertEqual(reconstructed, point)

    def test_affine_law_audit_is_coordinate_permutation_invariant(self):
        spec = specification(["x", "y"], equations=[
            {"id": "e0", "poly": polynomial((1, (1, 0)), (1, (0, 1)))},
            {"id": "e1", "poly": polynomial((1, (0, 1)))},
        ], operations=[{"id": "f", "kind": "vector_field", "components": [polynomial((1, (0, 1))), []]}],
            laws=[{"id": "h", "kind": "conservation", "operation": "f", "poly": polynomial((1, (1, 0)))}],
            families=["affine"])
        original = self.run_spec(spec)
        permuted = self.run_spec(permute_spec(spec, [1, 0]))
        for result in (original, permuted):
            carrier = self.carrier(result, "affine_space")
            self.assertEqual(carrier["laws"]["h"]["tier"], "A")
            self.assertEqual(carrier["operation_support"]["f"], "CERTIFIED")
        self.assertEqual(signature(original), signature(permuted))

    def test_translated_quadratic_has_complete_atlas(self):
        result = self.run_spec(self.specs["12_translated_ellipse"])
        atlas = self.carrier(result, "conic_atlas")
        self.assertEqual(score(atlas), (1, ("law0",), 1, 2, 0))

    def test_renaming_has_no_mathematical_effect(self):
        for name, spec in self.specs.items():
            with self.subTest(name=name):
                renamed = copy.deepcopy(spec)
                renamed["variables"] = ["opaque_" + str(97-i) for i in range(len(spec["variables"]))]
                self.assertEqual(signature(self.run_spec(spec)), signature(self.run_spec(renamed)))

    def test_coordinate_permutations_preserve_verdicts_and_frontiers(self):
        for name, spec in self.specs.items():
            with self.subTest(name=name):
                permutation = list(reversed(range(len(spec["variables"]))))
                self.assertEqual(signature(self.run_spec(spec)), signature(self.run_spec(permute_spec(spec, permutation))))

    def test_term_order_splitting_and_cancellation_do_not_change_results(self):
        for seed, (name, spec) in enumerate(self.specs.items()):
            with self.subTest(name=name):
                self.assertEqual(signature(self.run_spec(spec)), signature(self.run_spec(scramble_terms(spec, seed))))

    def test_rational_shears_preserve_decided_classes(self):
        for name in ("01_circle", "02_polynomial_graph", "04_simplex", "05_disk", "08_conservation", "12_translated_ellipse"):
            for shear in (Fraction(1), Fraction(1, 2)):
                with self.subTest(name=name, shear=shear):
                    spec = self.specs[name]
                    transformed = transform_spec(spec, [[1, shear], [0, 1]], [[1, -shear], [0, 1]])
                    self.assertEqual(signature(self.run_spec(spec)), signature(self.run_spec(transformed)))

    def test_anchored_action_conjugation_is_not_coordinate_pattern_matching(self):
        spec = self.specs["03_anchored_rotation"]
        matrix = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 0, 1]]
        inverse = [[1, -1, 0, 0], [0, 1, 0, 0], [0, 0, 1, -1], [0, 0, 0, 1]]
        self.assertEqual(signature(self.run_spec(spec)), signature(self.run_spec(transform_spec(spec, matrix, inverse))))

    def test_failed_bounded_point_search_is_not_an_obstruction(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["policy"]["families"] = ["rational"]
        spec["policy"]["rational_point_bound"] = 0
        result = self.run_spec(spec)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["carriers"], [])
        self.assertEqual(result["obstructions"], [])

    def test_extra_inequality_must_not_be_dropped(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["inequalities"] = [{"id": "p1", "poly": polynomial((1, (1, 0)))}]
        result = self.run_spec(spec)
        self.assertFalse(any(c["kind"] in ("conic_atlas", "quadratic_shell") for c in result["carriers"]))

    def test_unbounded_halfspace_is_not_a_finite_vertex_hull(self):
        spec = specification(["u", "v"], inequalities=[{"id": "p0", "poly": polynomial((1, (1, 0)))}], families=["polytope"])
        result = self.run_spec(spec)
        self.assertEqual(result["carriers"], [])
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_lower_dimensional_inequality_hull_is_not_given_wrong_dimension(self):
        spec = specification(["u", "v"], inequalities=[
            {"id": "p0", "poly": polynomial((1, (1, 0)))},
            {"id": "p1", "poly": polynomial((-1, (1, 0)))},
            {"id": "p2", "poly": polynomial((1, (0, 1)))},
            {"id": "p3", "poly": polynomial((1, (0, 0)), (-1, (0, 1)))},
        ], families=["polytope"])
        result = self.run_spec(spec)
        self.assertFalse(any(c["metrics"]["intrinsic_dimension"] != 1 for c in result["carriers"]))
        if not result["carriers"]:
            self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_inconsistent_affine_equations_do_not_create_a_carrier(self):
        spec = specification(["u"], equations=[
            {"id": "p0", "poly": polynomial((1, (1,)))},
            {"id": "p1", "poly": polynomial((1, (1,)), (-1, (0,)))},
        ], families=["affine"])
        result = self.run_spec(spec)
        self.assertEqual(result["carriers"], [])
        self.assertNotEqual(result["status"], "CERTIFIED")

    def test_damped_field_does_not_receive_a_conservation_certificate(self):
        spec = copy.deepcopy(self.specs["08_conservation"])
        spec["operations"][0]["components"] = [polynomial((-1, (1, 0))), polynomial((-1, (0, 1)))]
        result = self.run_spec(spec)
        self.assertFalse(any(c["kind"] == "quadratic_foliation" for c in result["carriers"]))
        self.assertTrue(result["carriers"])
        self.assertTrue(all(c["laws"]["law0"]["tier"] != "A" for c in result["carriers"]))

    def test_unsupported_law_is_not_promoted_to_ambient(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["laws"].append({"id": "law_other", "kind": "unimplemented_order"})
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        self.assertTrue(all(c["laws"]["law_other"]["tier"] == "U" for c in result["carriers"]))
        self.assertTrue(all(c["fully_verified"] is False for c in result["carriers"]))

    def test_nonpreserving_polynomial_map_is_not_certified(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["operations"] = [{"id": "o0", "kind": "polynomial_map", "components": [
            polynomial((2, (1, 0))), polynomial((2, (0, 1)))]}]
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertNotEqual(carrier["operation_support"]["o0"], "CERTIFIED")
            self.assertIs(carrier["fully_verified"], False)

    def test_preserving_polynomial_map_is_certified(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["operations"] = [{"id": "o0", "kind": "polynomial_map", "components": [
            polynomial((-1, (0, 1))), polynomial((1, (1, 0)))]}]
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertEqual(carrier["operation_support"]["o0"], "CERTIFIED")
            self.assertIs(carrier["fully_verified"], True)

    def test_unsupported_operation_is_not_certified(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["operations"] = [{"id": "o0", "kind": "unimplemented_operation"}]
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertNotEqual(carrier["operation_support"]["o0"], "CERTIFIED")
            self.assertIs(carrier["fully_verified"], False)

    def test_declared_symmetry_must_preserve_the_legal_locus(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["symmetries"] = [{"id": "g", "kind": "positive_scaling"}]
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertIn("symmetry_support", carrier)
            self.assertEqual(carrier["symmetry_support"]["g"], "INCONCLUSIVE")
            self.assertIs(carrier["fully_verified"], False)

    def test_rotation_is_a_certified_symmetry_of_the_circle(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["symmetries"] = [{"id": "g", "kind": "linear_flow", "generator": [["0", "-1"], ["1", "0"]]}]
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertIn("symmetry_support", carrier)
            self.assertEqual(carrier["symmetry_support"]["g"], "CERTIFIED")
            self.assertIs(carrier["fully_verified"], True)

    def test_quotient_equivariance_is_checked_on_the_legal_locus(self):
        spec = copy.deepcopy(self.specs["03_anchored_rotation"])
        p = copy.deepcopy(spec["equations"][0]["poly"])
        spec["operations"] = [{"id": "f", "kind": "vector_field", "components": [p, [], [], []]}]
        result = self.run_spec(spec)
        self.assertEqual(len(result["carriers"]), 2)
        for carrier in result["carriers"]:
            self.assertEqual(carrier["operation_support"]["f"], "CERTIFIED")
            self.assertIs(carrier["fully_verified"], True)

    def test_conservation_can_hold_on_the_locus_without_global_identity(self):
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["operations"] = [{"id": "o0", "kind": "vector_field", "components": [
            polynomial((-1, (0, 1)), (1, (1, 0)), (-1, (3, 0)), (-1, (1, 2))),
            polynomial((1, (1, 0)), (1, (0, 1)), (-1, (2, 1)), (-1, (0, 3)))]}]
        spec["laws"].append({"id": "law1", "kind": "conservation", "operation": "o0",
                             "poly": polynomial((1, (2, 0)), (1, (0, 2)))})
        result = self.run_spec(spec)
        self.assertTrue(result["carriers"])
        for carrier in result["carriers"]:
            self.assertEqual(carrier["laws"]["law1"]["tier"], "A")
            self.assertEqual(carrier["operation_support"]["o0"], "CERTIFIED")

    def test_float_coefficient_is_rejected(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["equations"][0]["poly"][0][0] = json.loads("0.5")
        with self.assertRaises((ValueError, TypeError)):
            self.engine.discover(spec)

    def test_missing_declaration_kind_is_invalid_input(self):
        for collection in ("operations", "symmetries", "laws"):
            with self.subTest(collection=collection):
                spec = specification(["x"])
                spec[collection] = [{"id": "declaration"}]
                with self.assertRaises(ValueError):
                    self.engine.discover(spec)

    def test_float_in_policy_is_rejected(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["policy"]["rational_point_bound"] = json.loads("1.0")
        with self.assertRaises((ValueError, TypeError)):
            self.engine.discover(spec)

    def test_zero_denominator_coefficient_is_rejected(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        spec = copy.deepcopy(self.specs["01_circle"])
        spec["equations"][0]["poly"][0][0] = "1/0"
        with self.assertRaises((ValueError, TypeError, ZeroDivisionError)):
            self.engine.discover(spec)

    def test_disabled_families_cannot_emit_carriers_or_obstructions(self):
        spec = copy.deepcopy(self.specs["05_disk"])
        spec["policy"]["families"] = ["quadratic"]
        result = self.run_spec(spec)
        self.assertEqual(set(result["family_reports"]), {"quadratic"})
        self.assertTrue(all(c["family"] == "quadratic" for c in result["carriers"]))
        self.assertEqual(result["obstructions"], [])

    def test_cli_engine_and_checker(self):
        self.assertIsNotNone(self.engine, "engine.py is not implemented yet")
        self.assertIsNotNone(self.checker, "checker.py is not implemented yet")
        with tempfile.TemporaryDirectory() as directory:
            spec_path = Path(directory) / "spec.json"
            output_path = Path(directory) / "result.json"
            spec_path.write_text(json.dumps(self.specs["01_circle"]), encoding="utf-8")
            discover = subprocess.run([sys.executable, str(ROOT / "engine.py"), str(spec_path), "--output", str(output_path)], capture_output=True, text=True, check=False)
            self.assertEqual(discover.returncode, 0, discover.stdout + discover.stderr)
            self.assertTrue(output_path.exists())
            check = subprocess.run([sys.executable, str(ROOT / "checker.py"), str(spec_path), str(output_path)], capture_output=True, text=True, check=False)
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)


if __name__ == "__main__":
    if sys.argv[1:] == ["--write-probes"]:
        write_probes()
    else:
        unittest.main()
