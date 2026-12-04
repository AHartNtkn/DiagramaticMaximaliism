#!/usr/bin/env python3
"""Compile exact polynomial observations and recover native evaluations.

The adapter supplies monomial exponents, box coordinates, observation locations,
and optional nonpositive coefficient laws. It does not supply interpolation
weights, supporting faces, sufficient observation subsets, or reading formulas.
Those are returned by the shared cone.py producer.

Dependency: SymPy, in addition to the adjacent cone.py.
"""
from __future__ import annotations

import sympy as sp

from cone import synthesize, evaluate, check_certificate


def rat(value):
    if isinstance(value, (list, tuple)) and len(value) == 2:
        assert all(type(x) is int for x in value) and value[1] > 0
        return sp.Rational(value[0], value[1])
    assert type(value) is int or isinstance(value, sp.Rational)
    return sp.Rational(value)


def pair(value):
    value = rat(value)
    return [int(value.p), int(value.q)]


def polynomial_value(exponent, point):
    return sp.prod(rat(x) ** int(k) for x, k in zip(point, exponent))


def native_value(family, coefficients, point):
    assert len(coefficients) == len(family["monomials"])
    return sp.expand(sum(rat(c) * polynomial_value(e, point)
                         for c, e in zip(coefficients, family["monomials"])))


def compile_family(family):
    exponents = [tuple(e) for e in family["monomials"]]
    dimension = len(family["box"])
    assert exponents and len(exponents) == len(set(exponents))
    assert all(len(e) == dimension and all(isinstance(k, int) and k >= 0 for k in e)
               for e in exponents)
    box = [(rat(a), rat(b)) for a, b in family["box"]]
    assert all(a <= b for a, b in box)
    parameters = tuple(sp.Symbol(f"t{i}") for i in range(dimension))
    native_query = [a + t * (b - a) for (a, b), t in zip(box, parameters)]
    # This substitution is the only construction of target polynomials here.
    target = sp.Matrix([sp.expand(sp.prod(x ** k for x, k in zip(native_query, e)))
                        for e in exponents])
    columns, descriptions = [], []
    for observation in family["observations"]:
        p = [rat(x) for x in observation["point"]]
        assert len(p) == dimension
        assert all(a <= x <= b for x, (a, b) in zip(p, box))
        columns.append(sp.Matrix([polynomial_value(e, p) for e in exponents]))
        descriptions.append({"kind": "evaluation", "name": observation["name"],
                             "point": [pair(x) for x in p]})
    for exponent in family.get("nonpositive_coefficients", []):
        e = tuple(exponent)
        assert e in exponents
        index = exponents.index(e)
        column = sp.zeros(len(exponents), 1)
        column[index] = -1
        columns.append(column)
        descriptions.append({"kind": "negative_coefficient", "name": "minus_c_" + "_".join(map(str, e)),
                             "exponent": list(e), "coefficient_index": index})
    matrix = sp.Matrix.hstack(*columns) if columns else sp.zeros(len(exponents), 0)
    # These are the raw normalized-box inequalities, not candidate weights.
    generators = [g for t in parameters for g in (t, 1 - t)]
    return {"A": matrix, "b": target, "parameters": parameters,
            "generators": generators, "observations": descriptions,
            "native_query": native_query, "dimension": dimension}


def design(family):
    compiled = compile_family(family)
    certificate = synthesize(compiled["A"], compiled["b"],
                             parameters=compiled["parameters"],
                             generators=compiled["generators"])
    checked = check_certificate(compiled["A"], compiled["b"],
                                compiled["parameters"], compiled["generators"], certificate)
    return compiled, certificate, checked


def normalize_point(family, point):
    assert len(point) == len(family["box"])
    normalized = []
    for coordinate, (low, high) in zip(point, family["box"]):
        x, a, b = rat(coordinate), rat(low), rat(high)
        assert a <= x <= b
        normalized.append(sp.S.Zero if a == b else (x - a) / (b - a))
    return normalized


def exact_readback(family, certificate, point, *, coefficients=None,
                   observation_values=None, certified_family_membership=False,
                   trusted_nonnegative_observations=False):
    """Return actual native value and its derived nonnegative decomposition.

    Coefficient mode independently checks all source inequalities and evaluates
    f(point). Observation mode assumes declared native family membership, checks
    all raw observation signs unless trusted, and uses only positively weighted
    observations in the value calculation. A trusted sign-only inference need
    not inspect any magnitudes; that mode is provided separately below.
    """
    compiled = compile_family(family)
    parameter_values = normalize_point(family, point)
    choice = evaluate(certificate, parameter_values)
    assert choice["status"] == "WITNESS", choice
    weights = [rat(w) for w in choice["weights"]]
    assert len(weights) == compiled["A"].cols and all(w >= 0 for w in weights)
    target = compiled["b"].subs(dict(zip(compiled["parameters"], parameter_values)))
    assert compiled["A"] * sp.Matrix(weights) == target
    nonzero = [i for i, w in enumerate(weights) if w != 0]
    assert nonzero == choice["support"]
    coefficients = None if coefficients is None else [rat(c) for c in coefficients]
    computed_native_points = {}
    magnitude_reads = 0
    if coefficients is not None:
        assert len(coefficients) == compiled["A"].rows
        observed = []
        for description in compiled["observations"]:
            if description["kind"] == "evaluation":
                p = tuple(rat(x) for x in description["point"])
                if p not in computed_native_points:
                    computed_native_points[p] = native_value(family, coefficients, p)
                observed.append(computed_native_points[p])
            else:
                observed.append(-coefficients[description["coefficient_index"]])
        assert sp.Matrix(observed) == compiled["A"].T * sp.Matrix(coefficients)
        assert all(v >= 0 for v in observed), "Native source premise is false"
        direct = native_value(family, coefficients, point)
        membership = "given by the actual coefficient vector in the input monomial span"
        checked_signs = len(observed)
        coefficient_records = len(coefficients)
    else:
        assert certified_family_membership, "Observation-only readback requires native family membership"
        assert observation_values is not None and len(observation_values) == len(weights)
        if trusted_nonnegative_observations:
            observed = [None] * len(weights)
            for i in nonzero:
                observed[i] = rat(observation_values[i])
            magnitude_reads = len(nonzero)
        else:
            observed = [rat(x) for x in observation_values]
            magnitude_reads = len(observed)
            assert all(v >= 0 for v in observed), "Native source premise is false"
        checked_signs = 0 if trusted_nonnegative_observations else len(observed)
        direct = None
        membership = "native family membership supplied as an explicit premise"
        coefficient_records = 0
    # Repeated native observation points are one evaluation, even if the source
    # corner syntax listed two bit strings for a collapsed interval.
    active_points = {tuple(rat(x) for x in compiled["observations"][i]["point"])
                     for i in nonzero if compiled["observations"][i]["kind"] == "evaluation"}
    active_coefficient_observations = sum(compiled["observations"][i]["kind"] != "evaluation"
                                          for i in nonzero)
    total = sum(weights[i] * observed[i] for i in nonzero)
    assert total >= 0
    if direct is not None:
        assert total == direct, "Derived readback disagrees with native evaluation"
    terms = [{"column": i, "name": compiled["observations"][i]["name"],
              "kind": compiled["observations"][i]["kind"],
              "weight": pair(weights[i]), "native_value": pair(observed[i]),
              "contribution": pair(weights[i] * observed[i])} for i in nonzero]
    return {
        "status": "NATIVE_READBACK", "point": [pair(x) for x in point],
        "normalized_point": [pair(x) for x in parameter_values],
        "basis": choice["basis"], "support": nonzero,
        "weights": [pair(w) for w in weights], "terms": terms,
        "value": pair(total), "native_direct_value": None if direct is None else pair(direct),
        "nonnegative": True, "strictly_positive": bool(total > 0),
        "strict_support": [i for i in nonzero if observed[i] > 0],
        "family_membership": membership,
        "counts": {"provided_coefficient_records_checked": coefficient_records,
                   "source_observation_signs_checked": checked_signs,
                   "observation_magnitudes_read": magnitude_reads,
                   "native_corner_evaluations_computed": len(computed_native_points),
                   "native_query_evaluations_computed": int(direct is not None),
                   "active_constraint_records": len(nonzero),
                   "distinct_active_native_evaluations": len(active_points),
                   "active_coefficient_constraints": active_coefficient_observations,
                   "weighted_terms": len(terms),
                   "external_native_graph_searches": 0},
    }
