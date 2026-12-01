#!/usr/bin/env python3
"""Independent exact checker for Q58 linear reading and reflection reports.

No optimizer is imported.  SymPy matrix ranks check the analyzer's rational
elimination results; direct rational identities check every upper/lower
witness.  The scene wrapper uses only linear_scene.linear_model, the pure
scene-to-equations parser, and independently checks cue/motion annotations.

Usage: python check_linear.py specification.json report.json
Both bare q58-linear-cost/1 proofs and complete q58-report/1 scene reports
are accepted, with their corresponding model or scene specification.
"""
from fractions import Fraction
from itertools import combinations
import argparse
import json

import sympy as sp


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _q(value, field):
    _require(not isinstance(value, bool) and isinstance(value, (int, str, Fraction)),
             f"{field} must be an exact rational")
    try:
        number = Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"{field} is not a rational") from error
    return sp.Rational(number.numerator, number.denominator)


def _vector(values, count, field):
    _require(isinstance(values, (list, tuple)) and len(values) == count,
             f"{field} has the wrong dimension")
    return [_q(value, f"{field}[{i}]") for i, value in enumerate(values)]


def _matrix(rows, columns):
    return sp.Matrix(len(rows), columns, [value for row in rows for value in row])


def _dot(left, right):
    return sum((a * b for a, b in zip(left, right)), sp.Rational(0))


def _indices(values, count, field):
    _require(isinstance(values, list) and all(type(j) is int and 0 <= j < count for j in values),
             f"{field} has invalid indices")
    _require(values == sorted(set(values)), f"{field} must be strictly increasing")
    return tuple(values)


def _read_model(model):
    _require(isinstance(model, dict), "linear model must be a dictionary")
    variables = model.get("variables")
    _require(isinstance(variables, list) and all(isinstance(x, str) for x in variables),
             "invalid variable names")
    _require(len(set(variables)) == len(variables), "duplicate variable name")
    dimension = len(variables)
    center = _vector(model.get("center"), dimension, "center")
    radius = _vector(model.get("radius"), dimension, "radius")
    _require(all(r > 0 for r in radius), "the domain must be an open box with positive radii")
    sites = model.get("site_forms")
    _require(isinstance(sites, list), "site_forms must be a list")
    names, rows, constants = [], [], []
    for i, site in enumerate(sites):
        _require(isinstance(site, dict) and isinstance(site.get("id"), str), "invalid site id")
        names.append(site["id"])
        rows.append(_vector(site.get("coefficients"), dimension, f"site[{i}].coefficients"))
        constants.append(_q(site.get("constant", 0), f"site[{i}].constant"))
    _require(len(set(names)) == len(names), "duplicate site id")
    query = model.get("query_rows")
    _require(isinstance(query, list), "query_rows must be a list")
    query = [_vector(row, dimension, f"query[{i}]") for i, row in enumerate(query)]
    return dimension, center, radius, names, rows, constants, query


def check_linear_cost(model, proof):
    """Check exact optimum and all rational witnesses without the optimizer."""
    dimension, center, radius, names, rows, constants, query = _read_model(model)
    _require(isinstance(proof, dict), "linear proof must be a dictionary")
    _require(proof.get("schema") == "q58-linear-cost/1", "unsupported linear proof schema")
    _require(proof.get("model") == "exact_scalar_observations_on_open_box", "wrong observation model")
    count = len(rows)
    all_subsets = {chosen for size in range(count + 1) for chosen in combinations(range(count), size)}
    records = proof.get("subset_ranks")
    _require(isinstance(records, list) and len(records) == len(all_subsets),
             "rank certificate must enumerate every site subset")
    seen, feasible = set(), []
    for record in records:
        _require(isinstance(record, dict), "invalid subset-rank record")
        chosen = _indices(record.get("indices"), count, "rank subset")
        _require(chosen not in seen, "duplicate rank subset")
        seen.add(chosen)
        selected_rows = [rows[j] for j in chosen]
        rank_sites = int(_matrix(selected_rows, dimension).rank())
        rank_augmented = int(_matrix(selected_rows + query, dimension).rank())
        _require(type(record.get("rank_sites")) is int and record["rank_sites"] == rank_sites,
                 "incorrect site rank")
        _require(type(record.get("rank_augmented")) is int and record["rank_augmented"] == rank_augmented,
                 "incorrect augmented rank")
        spans = rank_sites == rank_augmented
        _require(type(record.get("spans_query")) is bool and record["spans_query"] == spans,
                 "incorrect spanning claim")
        if spans:
            feasible.append(chosen)
    _require(seen == all_subsets, "incomplete subset-rank enumeration")
    optimum = min(map(len, feasible)) if feasible else None
    readable = optimum is not None
    _require(type(proof.get("readable")) is bool and proof["readable"] == readable,
             "incorrect readability claim")
    _require((proof.get("cost") is None if optimum is None
              else type(proof.get("cost")) is int and proof["cost"] == optimum),
             "incorrect optimal cost")
    query_rank = int(_matrix(query, dimension).rank())
    _require(type(proof.get("query_rank")) is int and proof["query_rank"] == query_rank,
             "incorrect query rank")
    chosen = _indices(proof.get("selected_indices"), count, "selected sites")
    _require(proof.get("selected_sites") == [names[j] for j in chosen], "selected site names disagree")
    if readable:
        _require(len(chosen) == optimum and chosen in feasible, "selected sites are not an optimum")
        upper = proof.get("upper_bound")
        _require(isinstance(upper, dict), "missing upper-bound proof")
        observed_center = _vector(upper.get("center_readings"), len(chosen), "center_readings")
        _require(observed_center == [_dot(rows[j], center) + constants[j] for j in chosen],
                 "incorrect reference readings")
        combinations_report = upper.get("query_combinations")
        _require(isinstance(combinations_report, list) and len(combinations_report) == len(query),
                 "missing query reconstruction row")
        weights = [_vector(row, len(chosen), f"reconstruction[{i}]")
                   for i, row in enumerate(combinations_report)]
        recovered = _matrix(weights, len(chosen)) * _matrix([rows[j] for j in chosen], dimension)
        _require(recovered == _matrix(query, dimension), "false query reconstruction coefficients")
        _require(upper.get("decision_rule") ==
                 "Subtract center_readings from the selected exact scalar readings; "
                 "multiply by query_combinations; answer true exactly when every result is zero.",
                 "the displayed decision rule differs from the checked reconstruction")
        required_witnesses = {subset for subset in all_subsets if len(subset) < optimum}
    else:
        _require(not chosen and proof.get("upper_bound") is None, "unreadable model has a claimed strategy")
        required_witnesses = all_subsets

    witnesses = proof.get("lower_bound_witnesses")
    _require(isinstance(witnesses, list) and len(witnesses) == len(required_witnesses),
             "missing lower-bound witness")
    witnessed = set()
    for witness in witnesses:
        _require(isinstance(witness, dict), "invalid lower-bound witness")
        selected = _indices(witness.get("indices"), count, "witness subset")
        _require(selected in required_witnesses and selected not in witnessed,
                 "extra or duplicate witness subset")
        witnessed.add(selected)
        direction = _vector(witness.get("direction"), dimension, "direction")
        scale = _q(witness.get("scale"), "scale")
        _require(scale > 0, "witness scale must be positive")
        point = _vector(witness.get("point"), dimension, "point")
        _require(point == [a + scale * v for a, v in zip(center, direction)],
                 "witness point does not equal the declared displacement")
        _require(all(abs(a - b) < r for a, b, r in zip(point, center, radius)),
                 "counterexample is outside the open box")
        displacement = [a - b for a, b in zip(point, center)]
        query_values = [_dot(row, displacement) for row in query]
        _require(any(value != 0 for value in query_values), "counterexample has the same query answer")
        _require(_vector(witness.get("query_values"), len(query), "query_values") == query_values,
                 "incorrect counterexample query values")
        site_values = [_dot(rows[j], point) + constants[j] for j in selected]
        _require(site_values == [_dot(rows[j], center) + constants[j] for j in selected],
                 "counterexample changes a queried scalar")
        _require(_vector(witness.get("site_values"), len(selected), "site_values") == site_values,
                 "incorrect counterexample site values")
    _require(witnessed == required_witnesses, "incomplete lower-bound enumeration")
    return {"linear_subsets": len(all_subsets), "linear_lower_witnesses": len(witnessed)}


def _check_annotations(model, geometry, report):
    dimension, center, radius, _, _, _, query = _read_model(model)
    rank = int(_matrix(query, dimension).rank())
    cues = report.get("cue_report")
    gestures = report.get("gesture_report")
    _require(isinstance(cues, list) and isinstance(gestures, dict), "missing linear cue/motion reports")
    is_reflection = geometry["kind"] == "reflection"
    _require(len(cues) == int(is_reflection), "unexpected linear cue count")
    invariants = {}
    strata = gestures.get("singularity_strata")
    _require(isinstance(strata, list), "missing singularity strata")
    if is_reflection:
        primitive = geometry["primitive"]
        cue = cues[0]
        _require(isinstance(cue, dict) and cue.get("primitive") == primitive, "incorrect reflection cue")
        universal = rank == 0
        _require(type(cue.get("universal")) is bool and cue["universal"] == universal,
                 "incorrect universal reflection claim")
        _require(cue.get("class_when_true") == ("universal" if universal else "discriminative"),
                 "incorrect reflection classification")
        _require(cue.get("minimum_certificate_when_true") == ([] if universal else [primitive]),
                 "incorrect reflection certificate")
        _require(cue.get("layout_counterexample") is None, "this fixed affine construction has no alternative layout")
        if universal:
            _require(cue.get("false_instance") is None and strata == [],
                     "constant reflection has a false witness or singularity")
        else:
            false_point = _vector(cue.get("false_instance"), dimension, "false_instance")
            _require(all(abs(a - b) < r for a, b, r in zip(false_point, center, radius)),
                     "reflection counterexample lies outside the box")
            delta = [a - b for a, b in zip(false_point, center)]
            _require(any(_dot(row, delta) != 0 for row in query), "false reflection witness satisfies the query")
            _require(len(strata) == 1 and isinstance(strata[0], dict), "incorrect affine singularity count")
            stratum = strata[0]
            _require(stratum.get("primitive") == primitive, "stratum refers to a different primitive")
            _require(_vector(stratum.get("center"), dimension, "stratum center") == center,
                     "incorrect affine singularity center")
            equations = stratum.get("equation_rows")
            _require(isinstance(equations, list), "missing singularity equations")
            equations = [_vector(row, dimension, "stratum equation") for row in equations]
            _require(_matrix(equations, dimension).rank() == rank
                     and _matrix(equations + query, dimension).rank() == rank,
                     "singularity equations describe a different affine subspace")
            _require(type(stratum.get("codimension")) is int and stratum["codimension"] == rank,
                     "incorrect singularity codimension")
            _require(type(stratum.get("dimension")) is int and stratum["dimension"] == dimension - rank,
                     "incorrect singularity dimension")
        invariants[primitive] = universal
    else:
        _require(strata == [], "fixed geometry has a claimed jump stratum")
    _require(gestures.get("protocol") == "all_straight_segments_in_open_box", "incorrect linear gesture protocol")
    _require(type(gestures.get("degrees_of_freedom")) is int and gestures["degrees_of_freedom"] == dimension,
             "incorrect linear degrees of freedom")
    _require(gestures.get("degrees_of_freedom_space") == "legal_parameter_box",
             "linear dimension must identify the legal parameter box")
    _require(gestures.get("invariant") == invariants, "incorrect linear invariants")
    _require(gestures.get("unwarranted_specialization_count") == 0
             and gestures.get("exposed_unwarranted_count") == 0, "incorrect linear incidental-cue counts")


def check_linear(spec, report):
    """Check a full affine scene report, including geometric equivalence."""
    from linear_scene import linear_model
    from specification import digest
    _require(isinstance(report, dict) and report.get("schema") == "q58-report/1", "unsupported report schema")
    _require(spec.get("mode") == "linear" and report.get("mode") == "linear", "incorrect linear report mode")
    _require(report.get("name") == spec.get("name", ""), "report name mismatch")
    _require(report.get("spec_sha256") == digest(spec), "specification digest mismatch")
    model, geometry = linear_model(spec)
    _require(report.get("model") == model, "stored linear model disagrees with the scene")
    _require(report.get("geometry") == geometry, "stored geometric certificate disagrees with exact derivation")
    checked = check_linear_cost(model, report.get("sequential"))
    dimension, _, _, _, _, _, query = _read_model(model)
    rank = int(_matrix(query, dimension).rank())
    _require(geometry.get("query_rank") == rank, "geometric query rank mismatch")
    parallel_cost = (0 if rank == 0 else 1 if geometry["kind"] == "reflection"
                     and geometry.get("equivalent_to_query") is True else report["sequential"]["cost"])
    _require(report.get("parallel_cost") == parallel_cost, "incorrect parallel reading cost")
    _check_annotations(model, geometry, report)
    _require(report.get("metrics") == {
        "sequential_cost": report["sequential"]["cost"], "parallel_cost": parallel_cost,
        "max_unwarranted_burden": 0, "degrees_of_freedom": dimension,
        "degrees_of_freedom_space": "legal_parameter_box",
    }, "linear metrics disagree with checked claims")
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification")
    parser.add_argument("report")
    args = parser.parse_args()
    with open(args.specification, encoding="utf-8") as stream:
        spec = json.load(stream)
    with open(args.report, encoding="utf-8") as stream:
        report = json.load(stream)
    checked = (check_linear_cost(spec, report) if report.get("schema") == "q58-linear-cost/1"
               else check_linear(spec, report))
    print(json.dumps({"verified": True, **checked}, sort_keys=True))


if __name__ == "__main__":
    main()
