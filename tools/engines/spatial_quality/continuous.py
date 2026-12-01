"""Exact one-parameter semialgebraic sign cells and gesture exposure.

This module analyzes a closed rational interval of polynomial scenes, not a finite
sample approximation. Every input coordinate is rational or an ascending list of
rational polynomial coefficients. See ``geometry.py`` for the primitive schema.

Specification::

    {"scene": ..., "primitives": [...], "interval": ["0", "1"],
     "extra_polynomials": [[-1, 2]],
     "gestures": [{"id": "full", "interval": [0, 1]},
                  {"id": "locked", "interval": ["1/2", "1/2"]}]}

An extra polynomial is only a declared algebraic observation; it is not a spatial
primitive. Its sign is returned as ``extras`` for a caller's explicit finite-valued
task and site-observation formulas. Extra roots join the same exact partition.

Each gesture denotes all continuous parameter paths within its closed subinterval.
There is no hidden reachability approximation: any two parameters in that interval
are joined by their affine interpolation. A singleton interval permits no motion.
The default gesture, when ``gestures`` is omitted, is the full domain interval.

All rational numbers in results are strings. A parameter is encoded as either
``{"kind":"rational","value":"p/q"}`` or
``{"kind":"algebraic","polynomial":[ascending integer coefficients],
"root_index":i,"isolating_interval":["a","b"]}``. In the latter case the
polynomial is irreducible over Q, ``i`` is its index among increasing real roots,
and the open rational interval (a,b) isolates that root. ``decode_parameter``
validates this syntax using exact polynomial arithmetic, never expression eval.

``sign_polynomials`` is the normalized polynomial list used for the partition.
``cells`` gives every point stratum (including both domain endpoints) and every
intervening open interval, with an exact sample, primitive truth, all polynomial
signs, and extra signs. Open-interval samples are rational. Root samples use the
above algebraic encoding. ``critical_parameters`` is a conservative candidate
list; ``boundaries`` filters it to actual changes in the declared primitive vector,
including a truth value that differs only at an isolated point. Gesture endpoints
may create additional partition cuts without being singularities. Every gesture
has its own ``boundaries`` list computed relative to its reachable subinterval;
a locked parameter has no gesture boundary, even at an ambient singularity.

Exposure is task-independent here: ``unfalsified_nonuniversal_cues`` records all
nonuniversal primitives true throughout the gesture interval, including a
primitive a task-aware wrapper might classify as discriminative. Consequently
``nonuniversal_cue_exposure_complete`` is the all-nonuniversal-cues criterion.
Task-relative incidental-cue exposure is computed separately by the wrapper.

Completeness: every geometric branch test is a polynomial sign test; all roots of
every such nonzero polynomial are isolated exactly. Its sign is constant on each
remaining interval. At a root, reducing modulo its irreducible polynomial decides
zero, and rational interval refinement decides the sign of every nonzero
remainder. No floating-point evaluation is used anywhere in this module.
"""

from dataclasses import dataclass
from functools import cmp_to_key

import sympy as sp

try:
    from .geometry import (compile_scene, evaluate_compiled, expression,
                           rational, sign_polynomials, exact_sign)
except ImportError:
    from geometry import (compile_scene, evaluate_compiled, expression,
                          rational, sign_polynomials, exact_sign)


T = sp.Symbol("t")


def _coefficients(poly):
    return tuple(reversed(poly.all_coeffs()))


def _normalized(poly):
    _, poly = poly.clear_denoms()
    _, poly = poly.primitive()
    return -poly if poly.LC() < 0 else poly


def _poly_from_coefficients(values, symbol=T):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("a polynomial requires a nonempty coefficient list")
    return sp.Poly(expression(values, symbol), symbol, domain=sp.QQ)


@dataclass
class _Parameter:
    """An exact real algebraic number plus a refinable rational enclosure."""
    value: object
    poly: object
    root_index: object
    low: object
    high: object

    @classmethod
    def from_rational(cls, value):
        value = rational(value)
        return cls(value, None, None, value, value)

    @property
    def key(self):
        if self.poly is None:
            return ("rational", self.value)
        return ("algebraic", _coefficients(self.poly), self.root_index)

    def refine(self):
        if self.poly is not None:
            epsilon = (self.high - self.low) / 4
            self.low, self.high = self.poly.refine_root(self.low, self.high, eps=epsilon)

    def encode(self):
        if self.poly is None:
            return {"kind": "rational", "value": str(self.value)}
        return {"kind": "algebraic",
                "polynomial": [str(c) for c in _coefficients(self.poly)],
                "root_index": self.root_index,
                "isolating_interval": [str(self.low), str(self.high)]}


def _compare(a, b):
    if a.key == b.key:
        return 0
    while True:
        if a.high < b.low:
            return -1
        if b.high < a.low:
            return 1
        a.refine()
        b.refine()


def _between(a, b):
    if _compare(a, b) >= 0:
        raise ValueError("rational separator requires increasing distinct parameters")
    while a.high >= b.low:
        a.refine()
        b.refine()
    return _Parameter.from_rational((a.high + b.low) / 2)


def _roots_of_irreducible(poly):
    roots = poly.real_roots(radicals=False)
    intervals = poly.intervals(eps=sp.Rational(1, 16))
    if len(roots) != len(intervals):
        raise ArithmeticError("root isolation did not produce one interval per distinct root")
    result = []
    for index, (root, ((low, high), multiplicity)) in enumerate(zip(roots, intervals)):
        if multiplicity != 1:
            raise ArithmeticError("an irreducible characteristic-zero polynomial has repeated roots")
        if root.is_Rational:
            result.append(_Parameter.from_rational(root))
        else:
            result.append(_Parameter(root, poly, index, low, high))
    return result


def _all_roots(polynomials):
    irreducibles = {}
    for poly in polynomials:
        if not poly.is_zero and poly.degree() > 0:
            for factor, _multiplicity in sp.factor_list(poly)[1]:
                factor = _normalized(factor)
                irreducibles[_coefficients(factor)] = factor
    points = {}
    for coefficients in sorted(irreducibles, key=lambda x: (len(x), x)):
        for point in _roots_of_irreducible(irreducibles[coefficients]):
            points[point.key] = point
    return sorted(points.values(), key=cmp_to_key(_compare))


def _interval_evaluate(poly, low, high):
    coefficients = poly.all_coeffs()
    result_low = result_high = coefficients[0]
    for coefficient in coefficients[1:]:
        products = (result_low*low, result_low*high, result_high*low, result_high*high)
        result_low, result_high = min(products) + coefficient, max(products) + coefficient
    return result_low, result_high


def _sign_at(poly, point):
    if poly.is_zero:
        return 0
    if point.poly is None:
        return exact_sign(poly.eval(point.value))
    if poly.gen != point.poly.gen:
        defining = sp.Poly.from_list(point.poly.all_coeffs(), poly.gen, domain=sp.QQ)
    else:
        defining = point.poly
    remainder = poly.rem(defining)
    if remainder.is_zero:
        return 0
    while True:
        low, high = _interval_evaluate(remainder, point.low, point.high)
        if low > 0:
            return 1
        if high < 0:
            return -1
        point.refine()


def _decode_point(encoded):
    if not isinstance(encoded, dict):
        raise ValueError("parameter encoding must be a dictionary")
    if encoded.get("kind") == "rational":
        if set(encoded) != {"kind", "value"}:
            raise ValueError("invalid rational parameter fields")
        return _Parameter.from_rational(encoded["value"])
    if encoded.get("kind") != "algebraic" or set(encoded) != {
            "kind", "polynomial", "root_index", "isolating_interval"}:
        raise ValueError("invalid algebraic parameter fields")
    poly = _poly_from_coefficients(encoded["polynomial"])
    if poly.degree() <= 1 or not poly.is_irreducible:
        raise ValueError("algebraic parameters require an irreducible polynomial of degree at least two")
    poly = _normalized(poly)
    index = encoded["root_index"]
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("root_index must be a nonnegative integer")
    interval = encoded["isolating_interval"]
    if not isinstance(interval, (list, tuple)) or len(interval) != 2:
        raise ValueError("an isolating interval requires two rational endpoints")
    low, high = map(rational, interval)
    if low >= high or poly.eval(low) == 0 or poly.eval(high) == 0:
        raise ValueError("an algebraic isolating interval must be open with nonroot endpoints")
    if poly.count_roots(low, high) != 1 or poly.count_roots(-sp.oo, low) != index:
        raise ValueError("isolating interval does not identify the requested real root")
    return _Parameter(sp.CRootOf(poly, index), poly, index, low, high)


def decode_parameter(encoded):
    """Safely validate and reconstruct an exact rational or real algebraic value."""
    return _decode_point(encoded).value


def sign_at(value, parameter, symbol=T):
    """Exact sign of a parsed polynomial at a safely encoded parameter."""
    if isinstance(value, bool) or not isinstance(value, (int, sp.Expr)):
        raise ValueError("sign_at requires an already parsed polynomial expression")
    if not isinstance(symbol, sp.Symbol):
        raise ValueError("sign_at requires a symbolic polynomial variable")
    point = _decode_point(parameter)
    poly = sp.Poly(value, symbol, domain=sp.QQ)
    return _sign_at(poly, point)


def _parse_interval(value, description):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(description + " must have two rational endpoints")
    low, high = map(rational, value)
    if low > high:
        raise ValueError(description + " endpoints are reversed")
    return low, high


def _primitive_boundaries(records, primitive_ids):
    boundaries = []
    for index, record in enumerate(records):
        if record["kind"] != "point":
            continue
        neighbors = records[max(0, index-1):min(len(records), index+2)]
        changed = [name for name in primitive_ids if len({c["truth"][name] for c in neighbors}) > 1]
        if changed:
            boundaries.append({"parameter_point": record["sample_point"], "primitives": changed,
                               "left_truth": records[index-1]["truth"] if index else None,
                               "at_truth": record["truth"],
                               "right_truth": records[index+1]["truth"] if index+1 < len(records) else None})
    return boundaries


def analyze_continuous(spec):
    """Return a complete exact sign-cell, invariance, and exposure certificate."""
    if not isinstance(spec, dict):
        raise ValueError("continuous specification must be a dictionary")
    allowed = {"scene", "primitives", "interval", "gestures", "extra_polynomials", "id", "description"}
    if set(spec) - allowed:
        raise ValueError("unknown continuous specification fields: " + ", ".join(sorted(set(spec)-allowed)))
    lo, hi = _parse_interval(spec.get("interval"), "domain interval")
    compiled = compile_scene(spec.get("scene", {}), spec.get("primitives", []), T)
    primitive_ids = [p["id"] for p in compiled.primitives]
    extra_inputs = spec.get("extra_polynomials", [])
    if not isinstance(extra_inputs, list):
        raise ValueError("extra_polynomials must be a list of coefficient lists")
    extras = [_poly_from_coefficients(coefficients) for coefficients in extra_inputs]
    polynomials = {}
    for value in sign_polynomials(compiled):
        poly = _normalized(sp.Poly(value, T, domain=sp.QQ))
        polynomials[_coefficients(poly)] = poly
    for poly in extras:
        if not poly.is_zero and poly.degree() > 0:
            poly = _normalized(poly)
            polynomials[_coefficients(poly)] = poly
    polys = [polynomials[key] for key in sorted(polynomials, key=lambda x: (len(x), x))]

    raw_gestures = spec.get("gestures", [{"id": "full", "interval": [str(lo), str(hi)]}])
    if not isinstance(raw_gestures, list):
        raise ValueError("gestures must be a list")
    gestures = []
    gesture_ids = set()
    for gesture in raw_gestures:
        if not isinstance(gesture, dict) or set(gesture) != {"id", "interval"}:
            raise ValueError("a gesture must have exactly id and interval fields")
        name = gesture["id"]
        if not isinstance(name, str) or not name or name in gesture_ids:
            raise ValueError("gesture ids must be distinct nonempty strings")
        gesture_ids.add(name)
        a, b = _parse_interval(gesture["interval"], "gesture interval")
        if a < lo or b > hi:
            raise ValueError("gesture interval extends beyond the legal domain")
        gestures.append((name, a, b))

    left, right = _Parameter.from_rational(lo), _Parameter.from_rational(hi)
    roots = [point for point in _all_roots(polys)
             if _compare(left, point) <= 0 and _compare(point, right) <= 0]
    cuts = {left.key: left, right.key: right}
    for point in roots:
        cuts[point.key] = point
    for _name, a, b in gestures:
        for value in (a, b):
            point = _Parameter.from_rational(value)
            cuts[point.key] = point
    cut_list = sorted(cuts.values(), key=cmp_to_key(_compare))

    # Store exact point identities while evaluating; serialize only afterwards so
    # every certificate uses the final refined isolating interval consistently.
    records = []
    polynomial_cache = {}
    sign_cache = {}

    def sign(value, point):
        value = sp.expand(value)
        if value not in polynomial_cache:
            polynomial_cache[value] = sp.Poly(value, T, domain=sp.QQ)
        poly = polynomial_cache[value]
        key = (point.key, tuple(poly.all_coeffs()))
        if key not in sign_cache:
            sign_cache[key] = _sign_at(poly, point)
        return sign_cache[key]

    def add_record(kind, a, b, sample):
        truth = evaluate_compiled(compiled, lambda value: sign(value, sample))
        records.append({"id": "c" + str(len(records)), "kind": kind,
                        "left_point": a, "right_point": b, "sample_point": sample,
                        "truth": truth,
                        "signs": [sign(poly.as_expr(), sample) for poly in polys],
                        "extras": [sign(poly.as_expr(), sample) for poly in extras]})

    for index, point in enumerate(cut_list):
        if index:
            previous = cut_list[index - 1]
            add_record("open", previous, point, _between(previous, point))
        add_record("point", point, point, point)

    universal = {name: all(cell["truth"][name] for cell in records) for name in primitive_ids}
    globally_constant = {name: len({cell["truth"][name] for cell in records}) == 1
                         for name in primitive_ids}
    counterexamples = {name: next(cell["sample_point"] for cell in records if not cell["truth"][name])
                       for name in primitive_ids if not universal[name]}
    boundaries = _primitive_boundaries(records, primitive_ids)
    observation_boundaries = []
    for index, record in enumerate(records):
        if record["kind"] != "point":
            continue
        neighbors = records[max(0, index-1):min(len(records), index+2)]
        changed_extras = [i for i in range(len(extras)) if len({c["extras"][i] for c in neighbors}) > 1]
        if changed_extras:
            observation_boundaries.append({"parameter_point": record["sample_point"], "extras": changed_extras})

    scene_varies = any(sp.Poly(coordinate, T).degree() > 0
                       for point in compiled.points.values() for coordinate in point)
    gesture_reports = []
    for name, a, b in gestures:
        ga, gb = _Parameter.from_rational(a), _Parameter.from_rational(b)
        reachable = [cell for cell in records
                     if _compare(ga, cell["left_point"]) <= 0 and _compare(cell["right_point"], gb) <= 0]
        invariant = {pid: len({cell["truth"][pid] for cell in reachable}) == 1 for pid in primitive_ids}
        unfalsified = [pid for pid in primitive_ids if not universal[pid]
                      and all(cell["truth"][pid] for cell in reachable)]
        variation = {}
        exposure = {}
        for pid in primitive_ids:
            true_cell = next((c for c in reachable if c["truth"][pid]), None)
            false_cell = next((c for c in reachable if not c["truth"][pid]), None)
            if true_cell is not None and false_cell is not None:
                witness = {"from_point": true_cell["sample_point"], "to_point": false_cell["sample_point"]}
                variation[pid] = witness
                if not universal[pid]:
                    exposure[pid] = witness
        gesture_reports.append({"id": name, "interval": [str(a), str(b)],
                                "parameter_degrees_of_freedom": int(bool(a < b)),
                                "degrees_of_freedom": int(bool(a < b and scene_varies)),
                                "reachable_cells": [cell["id"] for cell in reachable],
                                "boundaries": _primitive_boundaries(reachable, primitive_ids),
                                "invariant": invariant,
                                "invariance_counterexamples_internal": variation,
                                "nonuniversal_cue_exposure_witnesses_internal": exposure,
                                "unfalsified_nonuniversal_cues": unfalsified,
                                "nonuniversal_cue_exposure_complete": not unfalsified,
                                "preserves_universal": all(invariant[pid] for pid in primitive_ids if universal[pid])})

    # An empty gesture family preserves every predicate vacuously, but has no
    # exposure guarantee outside its empty union of allowed parameter intervals.
    gesture_invariant = {pid: all(g["invariant"][pid] for g in gesture_reports) for pid in primitive_ids}
    coverage = []
    for _name, a, b in sorted(gestures, key=lambda g: (g[1], g[2])):
        if coverage and a <= coverage[-1][1]:
            coverage[-1] = (coverage[-1][0], max(coverage[-1][1], b))
        else:
            coverage.append((a, b))
    covers_domain = len(coverage) == 1 and coverage[0] == (lo, hi)

    cells = [{"id": c["id"], "kind": c["kind"], "left": c["left_point"].encode(),
              "right": c["right_point"].encode(), "sample": c["sample_point"].encode(),
              "truth": c["truth"], "signs": c["signs"], "extras": c["extras"]} for c in records]
    for boundary in boundaries:
        boundary["parameter"] = boundary.pop("parameter_point").encode()
    for boundary in observation_boundaries:
        boundary["parameter"] = boundary.pop("parameter_point").encode()
    for gesture in gesture_reports:
        for boundary in gesture["boundaries"]:
            boundary["parameter"] = boundary.pop("parameter_point").encode()
        for name in ("invariance_counterexamples", "nonuniversal_cue_exposure_witnesses"):
            gesture[name] = {pid: {"from": witness["from_point"].encode(), "to": witness["to_point"].encode()}
                             for pid, witness in gesture.pop(name + "_internal").items()}
    return {"schema": "q58-continuous-v1", "parameter": "t", "interval": [str(lo), str(hi)],
            "sign_polynomials": [[str(c) for c in _coefficients(poly)] for poly in polys],
            "critical_parameters": [point.encode() for point in roots], "cells": cells,
            "universal": universal, "globally_constant": globally_constant,
            "counterexamples": {name: point.encode() for name, point in counterexamples.items()},
            "boundaries": boundaries, "observation_boundaries": observation_boundaries,
            "gestures": gesture_reports, "gesture_invariant": gesture_invariant,
            "gesture_intervals_cover_domain": covers_domain,
            "nonuniversal_cue_exposure_complete_on_declared_intervals":
                all(g["nonuniversal_cue_exposure_complete"] for g in gesture_reports)}
