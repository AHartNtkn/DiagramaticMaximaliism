#!/usr/bin/env python3
"""Verify the independently chosen third source without importing its compiler."""

from hashlib import sha256
import json
from pathlib import Path

import sympy as sp


ROOT = Path(__file__).resolve().parent
source_path = ROOT / "independent-third-source.json"
compiled_path = ROOT / "independent-third-compiled.json"
selection_path = ROOT / "independent-third-selection.json"
source = json.loads(source_path.read_text())
compiled = json.loads(compiled_path.read_text())
selection = json.loads(selection_path.read_text())

assert sha256(source_path.read_bytes()).hexdigest() == selection["source_sha256"]
assert sha256(compiled_path.read_bytes()).hexdigest() == selection["compiled_figure_sha256"]
assert sha256((ROOT / "compile.py").read_bytes()).hexdigest() == selection["compiler_freeze_sha256"]
assert compiled["certificate"]["source_sha256"] == selection["source_sha256"]
assert compiled["certificate"]["compiler_sha256"] == selection["compiler_freeze_sha256"]
assert compiled["certificate"]["threshold_query_or_selected_probe_used_during_construction"] is False

x, y, t = sp.symbols("x y t", real=True)
p = sp.Matrix([x, y])
laws = []
matrices = []
centers = []
for reading in source["readings"]:
    A = sp.Matrix(reading["A"]).applyfunc(sp.Rational)
    b = sp.Matrix(reading["b"]).applyfunc(sp.Rational)
    c = sp.Rational(reading["c"])
    assert A == A.T and A[0, 0] > 0 and A.det() > 0
    laws.append(sp.expand((p.T * A * p)[0] + 2 * (b.T * p)[0] + c))
    matrices.append(A)
    centers.append(-A.inv() * b)

assert centers == [sp.Matrix([0, 0]), sp.Matrix([1, -1])]
assert matrices[1] != (matrices[1][0, 0] / matrices[0][0, 0]) * matrices[0]
assert compiled["mode"] == "native_conic_overlay"
assert compiled["math"]["coordinate_expressions"] == ["x", "y"]

probes = {entry["id"]: sp.Matrix(entry["x"]).applyfunc(sp.Rational) for entry in source["probes"]}
path = sp.simplify((1 - t) * probes["V"] + t * probes["W"])
assert path == sp.Matrix([-3 + 6 * t, 0])
q1, q2 = [sp.expand(q.subs({x: path[0], y: path[1]})) for q in laws]
R, C = map(sp.Rational, selection["query"]["thresholds"])
assert sp.expand(q1 - R - 4 * (3 * t - 1) * (3 * t - 2)) == 0
assert sp.expand(q2 - C - 24 * (t - 1) * (3 * t - 1)) == 0
unit = sp.Interval(0, 1)
response_set = sp.solve_univariate_inequality(q1 >= R, t, relational=False).intersect(unit)
cost_set = sp.solve_univariate_inequality(q2 <= C, t, relational=False).intersect(unit)
joint_set = response_set.intersect(cost_set)
expected = sp.Union(sp.FiniteSet(sp.Rational(1, 3)), sp.Interval(sp.Rational(2, 3), 1))
assert joint_set == expected
assert sp.solve_univariate_inequality(q1 <= sp.Rational(source["q1_max"]), t, relational=False).intersect(unit) == unit

active_t = sp.Rational(selection["query"]["active_exact_parameter"])
assert path.subs(t, active_t) == sp.Matrix([-1, 0])
assert (q1.subs(t, active_t), q2.subs(t, active_t)) == (1, 11)
assert active_t in joint_set
for entry in selection["derivation"]["each_reading_necessary"]:
    u = sp.Rational(entry["parameter"])
    readings = (q1.subs(t, u), q2.subs(t, u))
    assert readings == tuple(map(sp.Rational, entry["readings"]))
    assert bool(readings[0] >= R) == entry["response"]
    assert bool(readings[1] <= C) == entry["cost"]

# Both adjacent open parameter intervals are excluded, so the exact point is isolated.
assert joint_set.intersect(sp.Interval.open(0, sp.Rational(1, 3))) == sp.EmptySet
assert joint_set.intersect(sp.Interval.open(sp.Rational(1, 3), sp.Rational(2, 3))) == sp.EmptySet

robust_t = sp.Rational(5, 6)
assert path.subs(t, robust_t) == sp.Matrix([2, 0])
assert (q1.subs(t, robust_t), q2.subs(t, robust_t)) == (4, 5)
scale = sp.Rational(str(compiled["plot"]["scale"]))
response_margin = scale
cost_margin_lower = scale * 3 / sp.sqrt(33)
assert response_margin > 2 and cost_margin_lower > 2

result = {
    "passed": True,
    "verification": "independent source-polynomial and hash verification; compiler and renderer are not imported",
    "mode": compiled["mode"],
    "source_sha256": selection["source_sha256"],
    "compiled_figure_sha256": selection["compiled_figure_sha256"],
    "q1_on_path": str(q1),
    "q2_on_path": str(q2),
    "response_set": str(response_set),
    "cost_set": str(cost_set),
    "complete_joint_set": str(joint_set),
    "isolated_parameter": "1/3",
    "robust_witness": ["2", "0"],
    "robust_witness_response_margin_pixels": float(response_margin),
    "robust_witness_cost_margin_lower_pixels": float(cost_margin_lower),
    "positive_error_pixels_certify_isolated_parameter": False,
    "exact_source_access_certifies_isolated_parameter": True,
}
print(json.dumps(result, indent=2))
