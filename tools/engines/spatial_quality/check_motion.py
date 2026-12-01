"""Independent exact verifier for continuous Q58 certificates.

This module never imports continuous.py, analyze.py, or finite.py. It uses the
small geometry predicate kernel and SymPy's exact polynomial arithmetic. It
verifies root completeness by Sturm counts against the supplied root witnesses,
then checks every point/open cell and every reported invariant, singularity,
counterexample, and interval-gesture exposure claim. A finite sample list without
complete root coverage is rejected.

The checker trusts Python, SymPy exact arithmetic, the safe rational/coefficient
parser, and geometry.py. It does not trust the producer's root list, sign table,
primitive truth, partition coverage, or summary classifications.
"""

from dataclasses import dataclass
from functools import cmp_to_key

import sympy as sp

from geometry import compile_scene, evaluate_compiled, expression, rational, sign_polynomials


T = sp.Symbol("t")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _normalize(poly):
    _, integral = poly.clear_denoms()
    _, primitive = integral.primitive()
    return -primitive if primitive.LC() < 0 else primitive


def _coefficients(poly):
    return tuple(reversed(poly.all_coeffs()))


def _polynomial(coefficients):
    _require(isinstance(coefficients, list) and coefficients, "invalid polynomial coefficient list")
    return sp.Poly(expression(coefficients, T), T, domain=sp.QQ)


def _interval(value, description):
    _require(isinstance(value, (list, tuple)) and len(value) == 2, description + " requires two endpoints")
    left, right = map(rational, value)
    _require(left <= right, description + " is reversed")
    return left, right


@dataclass
class _Real:
    polynomial: object
    index: object
    lower: object
    upper: object

    @classmethod
    def number(cls, value):
        q = rational(value)
        return cls(None, None, q, q)

    @classmethod
    def parse(cls, encoded):
        _require(isinstance(encoded, dict), "parameter must be a dictionary")
        if encoded.get("kind") == "rational":
            _require(set(encoded) == {"kind", "value"}, "unexpected rational parameter fields")
            return cls.number(encoded["value"])
        _require(encoded.get("kind") == "algebraic" and set(encoded) == {
            "kind", "polynomial", "root_index", "isolating_interval"}, "malformed algebraic parameter")
        poly = _polynomial(encoded["polynomial"])
        _require(poly.degree() > 1 and poly.is_irreducible, "defining polynomial is not irreducible of degree >1")
        poly = _normalize(poly)
        index = encoded["root_index"]
        _require(type(index) is int and index >= 0, "invalid real-root index")
        lo, hi = _interval(encoded["isolating_interval"], "root isolator")
        _require(lo < hi and poly.eval(lo) != 0 and poly.eval(hi) != 0,
                 "root isolator must be open with nonroot rational endpoints")
        _require(poly.count_roots(lo, hi) == 1, "root isolator does not isolate one real root")
        _require(poly.count_roots(-sp.oo, lo) == index, "root index disagrees with isolator")
        return cls(poly, index, lo, hi)

    @property
    def identity(self):
        return ("rational", self.lower) if self.polynomial is None else (
            "algebraic", _coefficients(self.polynomial), self.index)

    def narrow(self):
        if self.polynomial is not None:
            self.lower, self.upper = self.polynomial.refine_root(
                self.lower, self.upper, eps=(self.upper-self.lower)/8)

    def sign(self, polynomial):
        if polynomial.is_zero:
            return 0
        if self.polynomial is None:
            value = polynomial.eval(self.lower)
            return 0 if value == 0 else 1 if value > 0 else -1
        remainder = polynomial.rem(self.polynomial)
        if remainder.is_zero:
            return 0
        while True:
            coefficients = remainder.all_coeffs()
            lo = hi = coefficients[0]
            for coefficient in coefficients[1:]:
                products = (lo*self.lower, lo*self.upper, hi*self.lower, hi*self.upper)
                lo, hi = min(products)+coefficient, max(products)+coefficient
            if lo > 0:
                return 1
            if hi < 0:
                return -1
            self.narrow()


def _compare(a, b):
    if a.identity == b.identity:
        return 0
    while a.upper >= b.lower and b.upper >= a.lower:
        a.narrow()
        b.narrow()
    return -1 if a.upper < b.lower else 1


def _same_parameter(encoded, expected, description):
    actual = _Real.parse(encoded)
    _require(actual.identity == expected.identity, description)
    return actual


def _boolean_map(actual, expected, description):
    _require(isinstance(actual, dict) and set(actual) == set(expected)
             and all(type(value) is bool for value in actual.values()) and actual == expected,
             description)


def _sign_list(actual, expected, description):
    _require(isinstance(actual, list) and all(type(value) is int and value in {-1, 0, 1} for value in actual)
             and actual == expected, description)


def _boundary_strata(cells, primitive_ids):
    expected = []
    for index, cell in enumerate(cells):
        if cell["kind"] != "point":
            continue
        nearby = cells[max(0, index-1):min(len(cells), index+2)]
        changed = [pid for pid in primitive_ids if len({c["truth"][pid] for c in nearby}) > 1]
        if changed:
            expected.append((cell["sample"], changed,
                             cells[index-1]["truth"] if index else None, cell["truth"],
                             cells[index+1]["truth"] if index+1 < len(cells) else None))
    return expected


def _check_boundaries(reported_boundaries, expected_boundaries):
    _require(isinstance(reported_boundaries, list) and len(reported_boundaries) == len(expected_boundaries),
             "missing or spurious qualitative boundary strata")
    for reported, (point, changed, before, at, after) in zip(reported_boundaries, expected_boundaries):
        _require(isinstance(reported, dict) and set(reported) == {"parameter", "primitives", "left_truth", "at_truth", "right_truth"},
                 "malformed qualitative boundary")
        _same_parameter(reported["parameter"], point, "wrong qualitative boundary parameter")
        _require(reported["primitives"] == changed, "incorrect changed primitive list")
        for key, expected in (("left_truth", before), ("at_truth", at), ("right_truth", after)):
            if expected is None:
                _require(reported[key] is None, "invented exterior boundary truth")
            else:
                _boolean_map(reported[key], expected, "incorrect boundary truth vector")


def check_continuous(spec, cert):
    """Verify all continuous certificate claims; return verification counts."""
    _require(isinstance(spec, dict) and isinstance(cert, dict), "specification and certificate must be dictionaries")
    fields = {"schema", "parameter", "interval", "sign_polynomials", "critical_parameters", "cells",
              "universal", "globally_constant", "counterexamples", "boundaries", "observation_boundaries",
              "gestures", "gesture_invariant", "gesture_intervals_cover_domain",
              "nonuniversal_cue_exposure_complete_on_declared_intervals"}
    _require(set(cert) == fields, "missing or unrecognized continuous certificate fields")
    _require(cert["schema"] == "q58-continuous-v1" and cert["parameter"] == "t", "unsupported continuous certificate schema")
    lo, hi = _interval(spec.get("interval"), "domain")
    _require(cert["interval"] == [str(lo), str(hi)], "altered continuous domain")
    compiled = compile_scene(spec.get("scene", {}), spec.get("primitives", []), T)
    ids = [primitive["id"] for primitive in compiled.primitives]
    raw_extras = spec.get("extra_polynomials", [])
    _require(isinstance(raw_extras, list), "extra_polynomials must be a list")
    extras = [_polynomial(coefficients) for coefficients in raw_extras]
    relevant = {}
    for value in sign_polynomials(compiled):
        poly = _normalize(sp.Poly(value, T, domain=sp.QQ))
        relevant[_coefficients(poly)] = poly
    for poly in extras:
        if not poly.is_zero and poly.degree() > 0:
            poly = _normalize(poly)
            relevant[_coefficients(poly)] = poly
    polynomials = [relevant[key] for key in sorted(relevant, key=lambda k: (len(k), k))]
    _require(cert["sign_polynomials"] == [[str(x) for x in _coefficients(p)] for p in polynomials],
             "sign-polynomial list does not match the independent geometry derivation")

    raw_gestures = spec.get("gestures", [{"id": "full", "interval": [str(lo), str(hi)]}])
    _require(isinstance(raw_gestures, list), "gestures must be a list")
    gestures, gesture_ids = [], set()
    for gesture in raw_gestures:
        _require(isinstance(gesture, dict) and set(gesture) == {"id", "interval"}, "malformed gesture specification")
        name = gesture["id"]
        _require(isinstance(name, str) and name and name not in gesture_ids, "invalid or repeated gesture id")
        gesture_ids.add(name)
        a, b = _interval(gesture["interval"], "gesture interval")
        _require(lo <= a <= b <= hi, "gesture leaves the legal domain")
        gestures.append((name, a, b))

    left, right = _Real.number(lo), _Real.number(hi)
    _require(isinstance(cert["critical_parameters"], list), "critical parameters must be a list")
    roots = [_Real.parse(encoded) for encoded in cert["critical_parameters"]]
    for index, root in enumerate(roots):
        _require(_compare(left, root) <= 0 and _compare(root, right) <= 0, "critical parameter outside domain")
        if index:
            _require(_compare(roots[index-1], root) < 0, "critical parameters are unordered or duplicated")
        _require(any(root.sign(poly) == 0 for poly in polynomials), "declared critical parameter is not a polynomial root")
    # Sturm counts prove absence of any missing root, including roots of even
    # multiplicity and irrational roots. Counting only sign changes would fail.
    for polynomial in polynomials:
        distinct_count = polynomial.sqf_part().count_roots(lo, hi)
        declared_count = sum(root.sign(polynomial) == 0 for root in roots)
        _require(declared_count == distinct_count, "incomplete root coverage for a sign polynomial")

    cuts = {left.identity: left, right.identity: right}
    cuts.update({root.identity: root for root in roots})
    for _name, a, b in gestures:
        for value in (a, b):
            point = _Real.number(value)
            cuts[point.identity] = point
    ordered = sorted(cuts.values(), key=cmp_to_key(_compare))
    expected_cells = []
    for index, point in enumerate(ordered):
        if index:
            expected_cells.append(("open", ordered[index-1], point))
        expected_cells.append(("point", point, point))
    cells = cert["cells"]
    _require(isinstance(cells, list) and len(cells) == len(expected_cells), "cell decomposition does not cover every stratum")
    parsed_cells = []
    sign_cache, polynomial_cache = {}, {}

    def sign(value, point):
        value = sp.expand(value)
        if value not in polynomial_cache:
            polynomial_cache[value] = sp.Poly(value, T, domain=sp.QQ)
        poly = polynomial_cache[value]
        key = (point.identity, tuple(poly.all_coeffs()))
        if key not in sign_cache:
            sign_cache[key] = point.sign(poly)
        return sign_cache[key]

    def truth_at(point):
        return evaluate_compiled(compiled, lambda value: sign(value, point))

    for index, (cell, (kind, a, b)) in enumerate(zip(cells, expected_cells)):
        _require(isinstance(cell, dict) and set(cell) == {"id", "kind", "left", "right", "sample", "truth", "signs", "extras"},
                 "malformed cell certificate")
        _require(cell["id"] == "c" + str(index) and cell["kind"] == kind, "incorrect cell id or dimension")
        _same_parameter(cell["left"], a, "wrong cell left endpoint")
        _same_parameter(cell["right"], b, "wrong cell right endpoint")
        sample = _Real.parse(cell["sample"])
        if kind == "point":
            _require(sample.identity == a.identity, "point-cell sample differs from its point")
        else:
            _require(sample.polynomial is None, "open-cell sample must be rational")
            _require(_compare(a, sample) < 0 and _compare(sample, b) < 0, "open-cell sample is not strictly interior")
        expected_truth = truth_at(sample)
        _boolean_map(cell["truth"], expected_truth, "cell truth disagrees with exact geometry")
        _sign_list(cell["signs"], [sign(p.as_expr(), sample) for p in polynomials], "false sign-polynomial table")
        _sign_list(cell["extras"], [sign(p.as_expr(), sample) for p in extras], "false extra-polynomial table")
        parsed_cells.append({"id": cell["id"], "kind": kind, "left": a, "right": b,
                             "sample": sample, "truth": expected_truth, "extras": cell["extras"]})

    universal = {pid: all(cell["truth"][pid] for cell in parsed_cells) for pid in ids}
    constant = {pid: len({cell["truth"][pid] for cell in parsed_cells}) == 1 for pid in ids}
    _boolean_map(cert["universal"], universal, "incorrect universal primitive report")
    _boolean_map(cert["globally_constant"], constant, "incorrect global constancy report")
    false_ids = {pid for pid in ids if not universal[pid]}
    _require(isinstance(cert["counterexamples"], dict) and set(cert["counterexamples"]) == false_ids,
             "missing or extraneous universal counterexamples")
    for pid, encoded in cert["counterexamples"].items():
        point = _Real.parse(encoded)
        _require(_compare(left, point) <= 0 and _compare(point, right) <= 0, "counterexample outside legal domain")
        _require(not truth_at(point)[pid], "declared universal counterexample satisfies the primitive")

    expected_boundaries, expected_observations = _boundary_strata(parsed_cells, ids), []
    for index, cell in enumerate(parsed_cells):
        if cell["kind"] != "point":
            continue
        nearby = parsed_cells[max(0, index-1):min(len(parsed_cells), index+2)]
        extra_changes = [j for j in range(len(extras)) if len({c["extras"][j] for c in nearby}) > 1]
        if extra_changes:
            expected_observations.append((cell["sample"], extra_changes))
    _check_boundaries(cert["boundaries"], expected_boundaries)
    _require(isinstance(cert["observation_boundaries"], list)
             and len(cert["observation_boundaries"]) == len(expected_observations), "incomplete extra-observation boundary list")
    for reported, (point, indices) in zip(cert["observation_boundaries"], expected_observations):
        _require(isinstance(reported, dict) and set(reported) == {"parameter", "extras"}, "malformed observation boundary")
        _same_parameter(reported["parameter"], point, "wrong observation boundary parameter")
        _require(reported["extras"] == indices and all(type(x) is int for x in reported["extras"]), "wrong changed extra indices")

    scene_varies = any(sp.Poly(coordinate, T).degree() > 0
                       for point in compiled.points.values() for coordinate in point)
    _require(isinstance(cert["gestures"], list) and len(cert["gestures"]) == len(gestures), "missing gesture reports")
    checked_invariants, checked_exposures = [], []
    for reported, (name, a, b) in zip(cert["gestures"], gestures):
        gesture_fields = {"id", "interval", "parameter_degrees_of_freedom", "degrees_of_freedom", "reachable_cells", "boundaries",
                          "invariant", "invariance_counterexamples", "nonuniversal_cue_exposure_witnesses", "unfalsified_nonuniversal_cues",
                          "nonuniversal_cue_exposure_complete", "preserves_universal"}
        _require(isinstance(reported, dict) and set(reported) == gesture_fields, "malformed gesture report")
        _require(reported["id"] == name and reported["interval"] == [str(a), str(b)], "altered gesture protocol")
        ga, gb = _Real.number(a), _Real.number(b)
        reachable = [cell for cell in parsed_cells if _compare(ga, cell["left"]) <= 0 and _compare(cell["right"], gb) <= 0]
        _require(reported["reachable_cells"] == [cell["id"] for cell in reachable], "incorrect reachable cell set")
        _check_boundaries(reported["boundaries"], _boundary_strata(reachable, ids))
        for key, expected in (("parameter_degrees_of_freedom", int(bool(a < b))),
                              ("degrees_of_freedom", int(bool(a < b and scene_varies)))):
            _require(type(reported[key]) is int and reported[key] == expected, "incorrect gesture dimension")
        invariant = {pid: len({cell["truth"][pid] for cell in reachable}) == 1 for pid in ids}
        unfalsified = [pid for pid in ids if not universal[pid] and all(cell["truth"][pid] for cell in reachable)]
        _boolean_map(reported["invariant"], invariant, "false gesture invariant")
        _require(reported["unfalsified_nonuniversal_cues"] == unfalsified, "incorrect unfalsified nonuniversal cue list")
        _require(type(reported["nonuniversal_cue_exposure_complete"]) is bool
                 and reported["nonuniversal_cue_exposure_complete"] == (not unfalsified),
                 "false nonuniversal cue exposure claim")
        preserves = all(invariant[pid] for pid in ids if universal[pid])
        _require(type(reported["preserves_universal"]) is bool and reported["preserves_universal"] == preserves,
                 "false preservation of universal predicates")
        varying = {pid for pid in ids if not invariant[pid]}
        for key in ("invariance_counterexamples", "nonuniversal_cue_exposure_witnesses"):
            expected_ids = varying if key == "invariance_counterexamples" else {pid for pid in varying if not universal[pid]}
            witnesses = reported[key]
            _require(isinstance(witnesses, dict) and set(witnesses) == expected_ids, "missing or extraneous gesture witness")
            for pid, witness in witnesses.items():
                _require(isinstance(witness, dict) and set(witness) == {"from", "to"}, "malformed gesture witness")
                source, target = _Real.parse(witness["from"]), _Real.parse(witness["to"])
                _require(_compare(ga, source) <= 0 and _compare(source, gb) <= 0
                         and _compare(ga, target) <= 0 and _compare(target, gb) <= 0,
                         "gesture witness leaves its reachable interval")
                _require(truth_at(source)[pid] and not truth_at(target)[pid], "gesture witness does not refute the stated primitive")
        checked_invariants.append(invariant)
        checked_exposures.append(not unfalsified)

    total_invariant = {pid: all(invariant[pid] for invariant in checked_invariants) for pid in ids}
    _boolean_map(cert["gesture_invariant"], total_invariant, "false aggregate gesture invariance")
    covered = []
    for _name, a, b in sorted(gestures, key=lambda g: (g[1], g[2])):
        if covered and a <= covered[-1][1]:
            covered[-1] = (covered[-1][0], max(covered[-1][1], b))
        else:
            covered.append((a, b))
    complete_cover = len(covered) == 1 and covered[0] == (lo, hi)
    _require(type(cert["gesture_intervals_cover_domain"]) is bool
             and cert["gesture_intervals_cover_domain"] == complete_cover, "incorrect domain coverage by gesture intervals")
    _require(type(cert["nonuniversal_cue_exposure_complete_on_declared_intervals"]) is bool
             and cert["nonuniversal_cue_exposure_complete_on_declared_intervals"] == all(checked_exposures),
             "incorrect aggregate nonuniversal cue exposure claim")
    return {"cells": len(parsed_cells), "sign_polynomials": len(polynomials),
            "critical_parameters": len(roots), "boundary_strata": len(expected_boundaries), "gestures": len(gestures)}


def check_motion(spec, report):
    """Verify a continuous-family report and both complete reading-cost proofs."""
    from check import check_tree, check_classification
    from check_quantities import check_quantities
    from specification import canonical, digest, motion_data

    _require(isinstance(report, dict) and set(report) == {
        "schema", "mode", "name", "spec_sha256", "continuous", "quantities", "data", "sequential", "parallel", "classification", "task_exposure", "metrics"},
        "malformed continuous quality report")
    _require(report["schema"] == "q58-report/1" and report["mode"] == "continuous"
             and spec.get("mode") == "continuous", "unsupported continuous report schema")
    _require(report["name"] == spec.get("name", "") and report["spec_sha256"] == digest(spec),
             "report specification identity mismatch")
    verified = check_continuous(spec["family"], report["continuous"])
    verified_quantities = check_quantities(spec["family"], spec.get("quantities", []), report["quantities"])
    data = motion_data(spec, report["continuous"])
    _require(canonical(report["data"]) == canonical(data), "stored observations disagree with certified cell geometry or query")
    primitive_weights = [p.get("cost", 1) for p in spec["family"].get("primitives", [])]
    site_weights = [s.get("cost", 1) for s in spec.get("site_observations", [])]
    nodes = check_tree(report["sequential"], data["site_rows"], data["answers"], data["site_names"], site_weights)
    nodes += check_tree(report["parallel"], data["parallel_rows"], data["answers"],
                        data["parallel_names"], primitive_weights + site_weights)
    check_classification(data, report["classification"], spec.get("salient"))
    certificate = report["continuous"]
    indices = {case: i for i, case in enumerate(data["ids"])}
    columns = {name: j for j, name in enumerate(data["primitive_names"])}
    expected_exposure = []
    for protocol in certificate["gestures"]:
        reachable = protocol["reachable_cells"]
        cases = []
        for start in reachable:
            artifacts = [cue for cue in report["classification"][indices[start]]["cues"]
                         if cue["class"] == "incidental" and cue["specialization_counterexample"] is not None]
            witnesses = []
            unrefuted = []
            for cue in artifacts:
                name = cue["primitive"]
                false_cases = [target for target in reachable if not data["primitive_rows"][indices[target]][columns[name]]]
                target = false_cases[0] if false_cases else None
                witnesses.append({"primitive": name, "counterexample": target})
                if target is None:
                    unrefuted.append(name)
            cases.append({"case": start, "artifacts": len(artifacts), "exposed": len(artifacts)-len(unrefuted),
                          "unrefuted": unrefuted, "witnesses": witnesses})
        expected_exposure.append({"id": protocol["id"], "cases": cases,
                                  "exposure_complete": all(not case["unrefuted"] for case in cases)})
    _require(canonical(report["task_exposure"]) == canonical(expected_exposure),
             "task-relative artifact exposure disagrees with checked classifications and reachability")
    parameter_dimension = int(rational(certificate["interval"][0]) != rational(certificate["interval"][1]))
    # Coordinate input syntax is a rational or a coefficient list. Checking
    # positive-degree coefficients directly is independent of the producer's
    # SymPy degree calculation and correctly ignores trailing zero coefficients.
    geometry_varies = any(isinstance(coordinate, (list, tuple))
                         and any(rational(coefficient) != 0 for coefficient in coordinate[1:])
                         for point in spec["family"].get("scene", {}).get("points", {}).values()
                         for coordinate in point)
    geometric_dimension = int(bool(parameter_dimension and geometry_varies))
    expected_metrics = {"sequential_cost": report["sequential"]["cost"],
                        "parallel_cost": report["parallel"]["cost"],
                        "max_unwarranted_burden": max(c["unwarranted_burden"] for c in report["classification"]),
                        "primitive_jump_count": len(certificate["boundaries"]),
                        "degrees_of_freedom": geometric_dimension,
                        "parameter_degrees_of_freedom": parameter_dimension}
    _require(canonical(report["metrics"]) == canonical(expected_metrics), "continuous metrics disagree with checked proofs")
    return {"cases": len(data["ids"]), "bellman_states": nodes, **verified, **verified_quantities}
