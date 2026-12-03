#!/usr/bin/env python3
"""Independently check quadratic source/area certificates using exact rationals.

There are no imports from the synthesizer or its polynomial normalizer.  The
source AST is interpreted directly; every geometric value is calculated by
the shoelace formula on the triangle with vertices (0, 0), u(x), v(x).

A certificate claims

    source(x) = source_scale * sum(signed_double_area(triangle, x)).

Source ASTs must have syntactic degree at most two.  Every point coordinate
must be affine with integer coefficients, so the difference between the two
sides is also a polynomial of degree at most two.  For k variables, write it
as c + sum(a_i*x_i) + sum(b_i*x_i**2) + sum(d_ij*x_i*x_j, i < j).
Checking zero gives c = 0.  Checking both e_i and -e_i then gives a_i = b_i = 0.
Checking e_i + e_j gives d_ij = 0.  Thus exact agreement at

    {0, +e_i, -e_i, e_i + e_j : 0 <= i < j < k}

proves the identity for ALL real tuples, not just for the rational tuples
checked.  These (k + 1)*(k + 2)//2 points form a quadratic unisolvent set.
The degree and affine-coordinate checks are essential to that conclusion.

The generated measurement polynomial is checked
independently against signed double area at the 15 quadratic unisolvent points
in (u_x, u_y, v_x, v_y).  Its powers are checked to give degree at most two,
so this also proves an identity for every real relative-coordinate tuple.
The reader must test whether the sum of every measurement, each used
exactly once, equals zero.  Diagnostic metadata about the discovery process
is not part of the mathematical claim checked here.

Public functions:
    check_certificate(cert): JSON-safe verification metadata, or ValueError.
    eval_source(expr, row): direct exact AST value as Fraction.
    areas(cert, row): tuple of signed DOUBLE areas as Fractions.
    witness(cert, row): independently recovered values, including the source
        value and geometric values.  It evaluates one row; only
        check_certificate establishes a universal identity.

Rational constants and source_scale are strings such as "-3" or "2/7".
Rows accept integers, Fraction values, or such strings; floats are rejected.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Iterable, Sequence


_RATIONAL = re.compile(r"([+-]?\d+)(?:/([+-]?\d+))?\Z")
_ARITY = {"const": 2, "var": 2, "neg": 2, "add": 3, "sub": 3, "mul": 3}
_Instruction = tuple[str, Fraction | int | None]
_AffinePoint = tuple[tuple[int, ...], tuple[int, ...]]
_Triangle = tuple[_AffinePoint, _AffinePoint]


def _rational(value: Any, label: str) -> Fraction:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be an integer or fraction string")
    match = _RATIONAL.fullmatch(value.strip())
    if match is None:
        raise ValueError(f"{label} is not an integer or fraction string")
    numerator = int(match.group(1))
    denominator = int(match.group(2)) if match.group(2) is not None else 1
    if denominator == 0:
        raise ValueError(f"{label} has zero denominator")
    return Fraction(numerator, denominator)


def _row(values: Iterable[Any], arity: int | None = None) -> tuple[Fraction, ...]:
    if isinstance(values, (str, bytes, dict)):
        raise ValueError("row must be a sequence of exact rational scalars")
    try:
        items = tuple(values)
    except TypeError as exc:
        raise ValueError("row must be a sequence of exact rational scalars") from exc
    if arity is not None and len(items) != arity:
        raise ValueError(f"row has arity {len(items)}; expected {arity}")
    result = []
    for index, value in enumerate(items):
        if isinstance(value, Fraction):
            result.append(value)
        elif type(value) is int:
            result.append(Fraction(value))
        elif isinstance(value, str):
            result.append(_rational(value, f"row[{index}]"))
        else:
            raise ValueError(f"row[{index}] must be an integer, Fraction, or rational string")
    return tuple(result)


def _source_program(expr: Any, arity: int) -> tuple[tuple[_Instruction, ...], int]:
    """Validate an AST and compile its direct evaluation, without normalization."""
    pending = [(expr, False)]
    active: set[int] = set()
    degrees: list[int] = []
    program: list[_Instruction] = []
    while pending:
        node, leaving = pending.pop()
        if leaving:
            active.remove(id(node))
            tag = node[0]
            right_degree = degrees.pop()
            if tag == "neg":
                degree = right_degree
            else:
                left_degree = degrees.pop()
                degree = (left_degree + right_degree if tag == "mul"
                          else max(left_degree, right_degree))
            if degree > 2:
                raise ValueError("source AST has syntactic degree greater than two")
            degrees.append(degree)
            program.append((tag, None))
            continue
        if not isinstance(node, list) or not node or not isinstance(node[0], str):
            raise ValueError("each source AST node must be a nonempty list with an operator")
        tag = node[0]
        if tag not in _ARITY or len(node) != _ARITY[tag]:
            raise ValueError(f"invalid source AST operator or node arity: {tag!r}")
        if id(node) in active:
            raise ValueError("source AST must not have reference cycles")
        if tag == "const":
            program.append((tag, _rational(node[1], "source constant")))
            degrees.append(0)
        elif tag == "var":
            index = node[1]
            if type(index) is not int or not 0 <= index < arity:
                raise ValueError(f"source variable index must be an integer in [0, {arity})")
            program.append((tag, index))
            degrees.append(1)
        else:
            active.add(id(node))
            pending.append((node, True))
            if tag != "neg":
                pending.append((node[2], False))
            pending.append((node[1], False))
    return tuple(program), degrees[0]


def _eval(program: Sequence[_Instruction], row: Sequence[Fraction]) -> Fraction:
    values: list[Fraction] = []
    for tag, argument in program:
        if tag == "const":
            values.append(argument)  # Validated as Fraction by _source_program.
        elif tag == "var":
            values.append(row[argument])  # Validated as a bounded int.
        elif tag == "neg":
            values.append(-values.pop())
        else:
            right, left = values.pop(), values.pop()
            if tag == "add":
                values.append(left + right)
            elif tag == "sub":
                values.append(left - right)
            else:
                values.append(left * right)
    return values[0]


def eval_source(expr: Any, row: Iterable[Any]) -> Fraction:
    """Directly evaluate a degree-at-most-two source AST on an exact row."""
    exact_row = _row(row)
    program, _degree = _source_program(expr, len(exact_row))
    return _eval(program, exact_row)


def _point(value: Any, arity: int, label: str) -> _AffinePoint:
    if not isinstance(value, list) or len(value) != 2:
        raise ValueError(f"{label} must have two affine coordinate coefficient lists")
    coordinates = []
    for axis, coefficients in enumerate(value):
        if not isinstance(coefficients, list) or len(coefficients) != arity + 1:
            raise ValueError(f"{label}[{axis}] must have {arity + 1} coefficients")
        if any(type(coefficient) is not int for coefficient in coefficients):
            raise ValueError(f"{label}[{axis}] coefficients must be integers")
        coordinates.append(tuple(coefficients))
    return coordinates[0], coordinates[1]


@dataclass(frozen=True)
class _Prepared:
    name: str
    variables: tuple[str, ...]
    program: tuple[_Instruction, ...]
    degree: int
    scale: Fraction
    triangles: tuple[_Triangle, ...]
    sensor_identity_points: int | None


def _signed_double_area(vertices: Sequence[tuple[Fraction, Fraction]]) -> Fraction:
    value = Fraction(0)
    for index, (x, y) in enumerate(vertices):
        next_x, next_y = vertices[(index + 1) % len(vertices)]
        value += x * next_y - y * next_x
    return value


def _validate_measurement(metadata: Any) -> int:
    if not isinstance(metadata, dict):
        raise ValueError("derived_measurement must be an object")
    basis = metadata.get("basis")
    if not isinstance(basis, list) or len(basis) != 1:
        raise ValueError("derived_measurement.basis must have exactly one polynomial")
    polynomial = basis[0]
    if not isinstance(polynomial, list):
        raise ValueError("derived_measurement.basis[0] must be a sparse polynomial list")
    if "variables" in metadata:
        variables = metadata["variables"]
        if (not isinstance(variables, list) or len(variables) != 4
                or any(not isinstance(name, str) for name in variables)
                or len(set(variables)) != 4):
            raise ValueError("measurement variables must be four distinct string names")
    terms = []
    for index, term in enumerate(polynomial):
        if not isinstance(term, dict):
            raise ValueError(f"measurement term {index} must be an object")
        powers = term.get("powers")
        if (not isinstance(powers, list) or len(powers) != 4
                or any(type(power) is not int or power < 0 for power in powers)):
            raise ValueError(f"measurement term {index} needs four nonnegative integer powers")
        if sum(powers) > 2:
            raise ValueError(f"measurement term {index} has degree greater than two")
        coefficient = _rational(term.get("coefficient"), f"measurement term {index} coefficient")
        terms.append((coefficient, tuple(powers)))
    checked = 0
    for point in _identity_points(4):
        measured = Fraction(0)
        for coefficient, powers in terms:
            value = coefficient
            for coordinate, power in zip(point, powers):
                value *= coordinate ** power
            measured += value
        vertices = ((Fraction(0), Fraction(0)), (point[0], point[1]), (point[2], point[3]))
        expected = _signed_double_area(vertices)
        if measured != expected:
            coordinates = ", ".join(str(value) for value in point)
            raise ValueError(
                f"measurement identity fails at ({coordinates}): "
                f"polynomial={measured}, signed double area={expected}"
            )
        checked += 1
    return checked


def _validate_reader(reader: Any, measurement_count: int) -> None:
    if (not isinstance(reader, dict) or set(reader) != {"operation", "argument"}
            or reader.get("operation") != "equals_zero"):
        raise ValueError("reader must be exactly equals_zero with one argument")
    argument = reader["argument"]
    if (not isinstance(argument, dict) or set(argument) != {"operation", "measurements"}
            or argument.get("operation") != "sum"):
        raise ValueError("reader argument must be exactly a sum of measurements")
    indices = argument["measurements"]
    if (not isinstance(indices, list) or any(type(index) is not int for index in indices)
            or sorted(indices) != list(range(measurement_count))):
        raise ValueError("reader measurements must be a permutation of every measurement index")


def _prepare(cert: Any) -> _Prepared:
    if not isinstance(cert, dict):
        raise ValueError("certificate must be a JSON object")
    source = cert.get("source")
    if not isinstance(source, dict):
        raise ValueError("certificate.source must be an object")
    name = source.get("name")
    if not isinstance(name, str):
        raise ValueError("source.name must be a string")
    variables = source.get("variables")
    if not isinstance(variables, list) or any(not isinstance(v, str) for v in variables):
        raise ValueError("source.variables must be a list of strings")
    if len(set(variables)) != len(variables):
        raise ValueError("source.variables must have distinct names")
    program, degree = _source_program(source.get("expr"), len(variables))
    scale = _rational(cert.get("source_scale"), "source_scale")
    if scale == 0:
        raise ValueError("source_scale must be nonzero")
    raw_triangles = cert.get("triangles")
    if not isinstance(raw_triangles, list):
        raise ValueError("triangles must be a list")
    triangles = []
    for index, triangle in enumerate(raw_triangles):
        if not isinstance(triangle, dict):
            raise ValueError(f"triangles[{index}] must be an object")
        u = _point(triangle.get("u"), len(variables), f"triangles[{index}].u")
        v = _point(triangle.get("v"), len(variables), f"triangles[{index}].v")
        triangles.append((u, v))
    bound = cert.get("coefficient_bound")
    if type(bound) is not int or bound < 1 or cert.get("coordinate_support_bound") != 2:
        raise ValueError("invalid affine palette")
    for triangle in triangles:
        for point in triangle:
            for form in point:
                if sum(bool(c) for c in form) > 2 or any(abs(c) > bound for c in form):
                    raise ValueError("placement exceeds the declared affine palette")
    if type(cert.get("measurement_count")) is not int or cert["measurement_count"] != len(triangles):
        raise ValueError("measurement count differs from the placements")
    sensor_identity_points = _validate_measurement(cert.get("derived_measurement"))
    _validate_reader(cert.get("reader"), len(triangles))
    return _Prepared(name, tuple(variables), program, degree, scale, tuple(triangles),
                     sensor_identity_points)


def _located(point: _AffinePoint, row: Sequence[Fraction]) -> tuple[Fraction, Fraction]:
    return tuple(
        Fraction(coefficients[0]) + sum(
            (coefficient * value for coefficient, value in zip(coefficients[1:], row)),
            Fraction(0),
        )
        for coefficients in point
    )


def _double_areas(data: _Prepared, row: Sequence[Fraction]) -> tuple[Fraction, ...]:
    result = []
    for u, v in data.triangles:
        vertices = ((Fraction(0), Fraction(0)), _located(u, row), _located(v, row))
        result.append(_signed_double_area(vertices))
    return tuple(result)


def areas(cert: Any, row: Iterable[Any]) -> tuple[Fraction, ...]:
    """Recover each signed double area directly from the affine vertices."""
    data = _prepare(cert)
    exact_row = _row(row, len(data.variables))
    return _double_areas(data, exact_row)


def witness(cert: Any, row: Iterable[Any]) -> dict[str, Any]:
    """Recover exact source and geometric values for one row, independently."""
    data = _prepare(cert)
    exact_row = _row(row, len(data.variables))
    measured = _double_areas(data, exact_row)
    area_sum = sum(measured, Fraction(0))
    source_value = _eval(data.program, exact_row)
    scaled_sum = data.scale * area_sum
    return {
        "row": exact_row,
        "source_value": source_value,
        "double_areas": measured,
        "double_area_sum": area_sum,
        "source_scale": data.scale,
        "scaled_area_sum": scaled_sum,
        "identity_holds": source_value == scaled_sum,
    }


def _identity_points(arity: int) -> Iterable[tuple[Fraction, ...]]:
    yield (Fraction(0),) * arity
    for index in range(arity):
        for sign in (1, -1):
            point = [Fraction(0)] * arity
            point[index] = Fraction(sign)
            yield tuple(point)
    for left in range(arity):
        for right in range(left + 1, arity):
            point = [Fraction(0)] * arity
            point[left] = point[right] = Fraction(1)
            yield tuple(point)


def check_certificate(cert: Any) -> dict[str, Any]:
    """Prove the claimed real polynomial identity, or raise ValueError."""
    data = _prepare(cert)
    checked = 0
    for row in _identity_points(len(data.variables)):
        source_value = _eval(data.program, row)
        reconstructed = data.scale * sum(_double_areas(data, row), Fraction(0))
        if source_value != reconstructed:
            coordinates = ", ".join(str(value) for value in row)
            raise ValueError(
                f"identity fails at ({coordinates}): source={source_value}, "
                f"scaled area sum={reconstructed}"
            )
        checked += 1
    result = {
        "ok": True,
        "source_name": data.name,
        "variables": list(data.variables),
        "arity": len(data.variables),
        "syntactic_degree": data.degree,
        "triangles": len(data.triangles),
        "source_scale": str(data.scale),
        "identity_points": checked,
        "claim": "polynomial identity over all real inputs",
    }
    if data.sensor_identity_points is not None:
        result["sensor_identity_points"] = data.sensor_identity_points
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args(argv)
    try:
        source = json.loads(args.source.read_text())
        certificate = json.loads(args.certificate.read_text())
        if not isinstance(certificate, dict) or certificate.get("source") != source:
            raise ValueError("certificate describes a different source")
        result = check_certificate({**certificate, "source": source})
    except (OSError, ValueError) as error:
        parser.exit(2, str(error) + "\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
