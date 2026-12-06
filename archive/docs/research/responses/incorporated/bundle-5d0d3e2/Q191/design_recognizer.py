#!/usr/bin/env python3
"""Certify polynomial observables and recover a translation/shear chart.

The source has only simultaneous integer polynomial register commands.
No chart, moments, group recognizer, geometry tag, or source renderer is read.
This constructor was written during the recorded design, after the native
command-count proposal failed. It is not pre-existing discovery infrastructure.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from math import gcd
from functools import reduce
from pathlib import Path
import re

import sympy as sp


class ResourceUnknown(RuntimeError):
    """A computation budget was exceeded; no semantic impossibility follows."""


class BridgeNotCertified(ValueError):
    """The proposed translation/shear bridge did not meet its hypotheses."""


def canonical_sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def normalized(expr, variables, costs):
    costs["polynomial_normalizations"] += 1
    polynomial = sp.Poly(sp.expand(expr), *variables, domain=sp.QQ)
    terms = len(polynomial.terms())
    costs["max_normalized_terms"] = max(costs["max_normalized_terms"], terms)
    degree = 0 if polynomial.is_zero else int(polynomial.total_degree())
    costs["max_normalized_degree"] = max(costs["max_normalized_degree"], degree)
    if terms > 20_000 or degree > 64:
        raise ResourceUnknown("polynomial expansion exceeds 20,000 terms or degree 64")
    return polynomial.as_expr()


def parse_source(source, costs):
    names = source.get("state_variables")
    if (not isinstance(names, list) or not names
            or any(not isinstance(n, str) or re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", n) is None for n in names)
            or len(set(names)) != len(names)):
        raise ValueError("state_variables must be distinct identifier strings")
    variables = tuple(sp.Symbol(name) for name in names)
    commands = {}
    for name, outputs in source["commands"].items():
        if not isinstance(name, str) or len(outputs) != len(variables):
            raise ValueError("each named command must give one polynomial per native coordinate")
        result = []
        for terms in outputs:
            expr = sp.Integer(0)
            for term in terms:
                if not isinstance(term, list) or len(term) != 2:
                    raise ValueError("a term must be [integer coefficient, exponent vector]")
                coefficient, exponents = term
                if type(coefficient) is not int or not isinstance(exponents, list) or len(exponents) != len(variables):
                    raise ValueError("invalid polynomial term")
                if any(type(e) is not int or e < 0 for e in exponents):
                    raise ValueError("exponents must be nonnegative integers")
                if sum(exponents) > 64:
                    raise ResourceUnknown("input degree exceeds the declared normalization budget 64")
                costs["source_term_records"] += 1
                costs["max_source_coefficient_bits"] = max(costs["max_source_coefficient_bits"], abs(coefficient).bit_length())
                expr += coefficient * sp.prod(variable ** exponent for variable, exponent in zip(variables, exponents))
            result.append(normalized(expr, variables, costs))
        commands[name] = tuple(result)
    return variables, commands


def compose(first, second, variables, costs):
    """Execute first, then second, with simultaneous assignment semantics."""
    costs["polynomial_map_compositions"] += 1
    costs["scalar_simultaneous_substitutions"] += len(variables)
    substitution = dict(zip(variables, first))
    return tuple(normalized(expr.subs(substitution, simultaneous=True), variables, costs) for expr in second)


def coefficient_columns(polynomials, variables):
    polys = [sp.Poly(p, *variables, domain=sp.QQ) for p in polynomials]
    monomials = sorted(set().union(*(set(p.monoms()) for p in polys)))
    return sp.Matrix([[p.coeff_monomial(m) for p in polys] for m in monomials]), monomials


def feature_closure(variables, commands, feature_budget, costs):
    """Complete whole-polynomial pullback-span test up to the stated rank."""
    basis = [sp.Integer(1), *variables]
    if len(basis) > feature_budget:
        return dict(status="dimension_obstruction", budget=feature_budget,
                    independent_polynomials=[str(p) for p in basis])
    rounds, independent = [], []
    while True:
        before = list(basis)
        round_record = {"starting_dimension": len(before), "new_polynomials": []}
        for command, transformation in commands.items():
            substitution = dict(zip(variables, transformation))
            for polynomial in before:
                costs["feature_pullbacks"] += 1
                costs["scalar_simultaneous_substitutions"] += 1
                pulled = normalized(polynomial.subs(substitution, simultaneous=True), variables, costs)
                columns, _ = coefficient_columns([*basis, pulled], variables)
                costs["exact_rank_tests"] += 1
                rank = columns.rank()
                if rank > len(basis):
                    basis.append(pulled)
                    witness = dict(command=command, original=str(polynomial), pullback=str(pulled))
                    independent.append(witness)
                    round_record["new_polynomials"].append(witness)
                    if len(basis) > feature_budget:
                        rounds.append(round_record)
                        return dict(status="dimension_obstruction", budget=feature_budget,
                                    independent_polynomials=[str(p) for p in basis], rounds=rounds)
        rounds.append(round_record)
        if len(basis) == len(before):
            break
        if costs["feature_pullbacks"] > 10_000:
            raise ResourceUnknown("feature pullback budget exceeded 10,000")
    matrices = {}
    for name, transformation in commands.items():
        rows = []
        substitution = dict(zip(variables, transformation))
        for polynomial in basis:
            pulled = normalized(polynomial.subs(substitution, simultaneous=True), variables, costs)
            costs["scalar_simultaneous_substitutions"] += 1
            columns, _ = coefficient_columns([*basis, pulled], variables)
            solution, parameters = columns[:, :-1].gauss_jordan_solve(columns[:, -1])
            costs["exact_span_solves"] += 1
            assert not parameters.rows
            rows.append([str(value) for value in solution])
        matrices[name] = rows
    return dict(status="closed", budget=feature_budget, dimension=len(basis),
                basis=[str(p) for p in basis], rounds=rounds, command_matrices=matrices)


def integer_matrix(matrix):
    if any(not x.is_Integer for x in matrix):
        raise BridgeNotCertified("the recovered chart is not integral")
    return [[str(int(x)) for x in row] for row in matrix.tolist()]


def recover_chart(variables, commands, horizontal, vertical, costs):
    if len(variables) != 2:
        raise BridgeNotCertified("this discovered bridge requires two native integer registers")
    identity = sp.Matrix(variables)
    a = sp.Matrix(commands[horizontal]) - identity
    if any(expr.free_symbols for expr in a) or a == sp.zeros(2, 1):
        raise BridgeNotCertified("the proposed horizontal command is not a nonzero translation")
    displacement = [sp.Poly(commands[vertical][i] - variables[i], *variables, domain=sp.ZZ) for i in range(2)]
    monomials = sorted(set().union(*(set(p.monoms()) for p in displacement)))
    vectors = [sp.Matrix([p.coeff_monomial(m) for p in displacement]) for m in monomials]
    vectors = [v for v in vectors if v != sp.zeros(2, 1)]
    if not vectors:
        raise BridgeNotCertified("vertical command is identity; a collapsed-axis model is required")
    selected = vectors[0]
    divisor = reduce(gcd, (abs(int(x)) for x in selected))
    costs["integer_gcd_reductions"] += 1
    d = selected / divisor
    if next(x for x in d if x) < 0:
        d = -d
    for vector in vectors:
        costs["direction_determinants"] += 1
        if sp.Matrix.hstack(d, vector).det() != 0:
            raise BridgeNotCertified("the vertical displacement has multiple independent directions")
    chart_to_native = sp.Matrix.hstack(a, d)
    determinant = chart_to_native.det()
    costs["chart_determinants"] += 1
    if abs(determinant) != 1:
        raise BridgeNotCertified("recovered directions do not give an integral bijection of native states")
    chart_from_native = chart_to_native.inv()
    costs["exact_chart_inversions"] += 1
    x, y = sp.symbols("x y")
    native_expression = chart_to_native * sp.Matrix([x, y])
    substitution = dict(zip(variables, native_expression))
    adapted = {}
    for name, transformation in commands.items():
        values = sp.Matrix([expr.subs(substitution, simultaneous=True) for expr in transformation])
        costs["scalar_simultaneous_substitutions"] += 2
        image = chart_from_native * values
        adapted[name] = tuple(normalized(expr, (x, y), costs) for expr in image)
    if adapted[horizontal] != (x + 1, y):
        raise BridgeNotCertified("horizontal chart normalization failed")
    if adapted[vertical][0] != x:
        raise BridgeNotCertified("vertical command changes the recovered horizontal coordinate")
    polynomial = normalized(adapted[vertical][1] - y, (x, y), costs)
    if y in polynomial.free_symbols or polynomial == 0:
        raise BridgeNotCertified("vertical command is not a nonzero univariate shear")
    f = sp.Poly(polynomial, x, domain=sp.ZZ)
    order = int(f.degree())
    coefficients = [int(f.nth(i)) for i in range(order + 1)]
    moment_matrix = sp.Matrix([[sp.Integer(k) ** j for k in range(order + 1)] for j in range(order + 1)])
    response = sp.Matrix([
        [coefficients[j + k] * sp.binomial(j + k, j) if j + k <= order else 0
         for k in range(order + 1)] for j in range(order + 1)
    ])
    assert moment_matrix.det() != 0 and response.det() != 0
    return dict(
        chart_to_native=integer_matrix(chart_to_native),
        chart_from_native=integer_matrix(chart_from_native),
        chart_determinant=str(int(determinant)),
        horizontal_native_translation=[str(int(v)) for v in a],
        primitive_vertical_direction=[str(int(v)) for v in d],
        adapted_commands={name: [str(p) for p in outputs] for name, outputs in adapted.items()},
        shear_polynomial=str(f.as_expr()),
        shear_coefficients=[str(c) for c in coefficients],
        moment_order=order,
        measurement_names=["signed vertical displacement"] + [
            "oriented area" if j == 1 else f"column moment sum(x^{j} * signed vertical displacement)"
            for j in range(1, order + 1)
        ],
        construction_rail_positions=list(range(order + 1)),
        moment_rail_columns=integer_matrix(moment_matrix),
        native_response_columns=integer_matrix(response),
        moment_rail_inverse=[[str(v) for v in row] for row in moment_matrix.inv().tolist()],
        native_response_inverse=[[str(v) for v in row] for row in response.inv().tolist()],
    )


def recognize(source, feature_budget=6, horizontal="A", vertical="B"):
    costs = Counter()
    variables, commands = parse_source(source, costs)
    inverse_checks = []
    for first, second in source["inverse_pairs"]:
        for before, after in [(first, second), (second, first)]:
            result = compose(commands[before], commands[after], variables, costs)
            passed = result == variables
            inverse_checks.append(dict(history=[before, after], result=[str(p) for p in result], passed=passed))
            if not passed:
                raise BridgeNotCertified(f"declared inverse pair {before}, {after} is false")
    closure = feature_closure(variables, commands, feature_budget, costs)
    chart = recover_chart(variables, commands, horizontal, vertical, costs)
    inverse_names = {}
    for a, b in source["inverse_pairs"]:
        inverse_names[a], inverse_names[b] = b, a
    model = dict(
        format="q191-discovered-column-moment-model-v1",
        native_name=source["name"], native_variables=source["state_variables"],
        source_canonical_sha256=canonical_sha(source),
        horizontal_positive=horizontal, horizontal_negative=inverse_names[horizontal],
        vertical_positive=vertical, vertical_negative=inverse_names[vertical],
        execution_order="command words are executed from left to right",
        construction="concatenate signed horizontal/vertical grid paths, translating the second path by the first endpoint",
        semantics="endpoint p and moment sums M_j = sum(horizontal_abscissa^j * signed vertical_run)",
        **chart
    )
    receipt = dict(format="q191-native-recognition-v1",
                   source_canonical_sha256=canonical_sha(source),
                   model_canonical_sha256=canonical_sha(model),
                   inverse_checks=inverse_checks, observable_closure=closure,
                   costs=dict(costs),
                   design_choices_supplied=[
                       "test command-count quotient before assuming commutation",
                       f"choose {horizontal} as candidate translation after checking its native polynomial map",
                       f"inspect common native displacement direction of {vertical}",
                       "normalize its primitive direction by integer gcd and test an integral coordinate basis",
                       "interpret vertical command history as signed columns and derive area/moment response from the recovered shear"
                   ],
                   no_eventual_query_selected=True,
                   existing_subject_specific_recognizer_used=False)
    return model, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--output", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--feature-budget", type=int, default=6)
    parser.add_argument("--horizontal", default="A")
    parser.add_argument("--vertical", default="B")
    args = parser.parse_args()
    try:
        source_path = Path(args.source)
        source = json.loads(source_path.read_text())
        model, receipt = recognize(source, args.feature_budget, args.horizontal, args.vertical)
        receipt["source_file_bytes"] = source_path.stat().st_size
        receipt["source_file_sha256"] = hashlib.sha256(source_path.read_bytes()).hexdigest()
        Path(args.output).write_text(json.dumps(model, indent=2) + "\n")
        Path(args.receipt).write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(dict(status="certified", output=args.output, receipt=args.receipt,
                              feature_dimension=receipt["observable_closure"].get("dimension"),
                              moment_order=model["moment_order"], recovered_polynomial=model["shear_polynomial"],
                              costs=receipt["costs"]), indent=2))
    except ResourceUnknown as exc:
        raise SystemExit(f"UNKNOWN: computation resource exhausted: {exc}") from exc
    except BridgeNotCertified as exc:
        raise SystemExit(f"BRIDGE NOT CERTIFIED: {exc}") from exc
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"INPUT FAILURE: {exc}") from exc


if __name__ == "__main__":
    main()
