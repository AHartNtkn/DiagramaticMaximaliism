#!/usr/bin/env python3
"""Classify a reading of a pinned specimen using exact sign branches and metric sections."""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
from functools import lru_cache
from html import escape
import itertools
import json
import keyword
from pathlib import Path
import sys
from typing import Any, Iterable

import sympy as sp
from sympy.matrices.exceptions import NonInvertibleMatrixError


class Unsupported(ValueError):
    """The declared display primitives do not certify this source."""


class InvalidQuery(ValueError):
    """The query does not denote a legal exact setting."""


class CheckError(ValueError):
    """A proposed certificate failed a mathematical or source-identity check."""


def clean(value: Any) -> sp.Expr:
    return sp.cancel(sp.simplify(sp.sympify(value)))


def _interval(value: sp.Expr, bits: int) -> tuple[sp.Rational, sp.Rational]:
    """Certified rational enclosures for the arithmetic used by the engine."""
    if value.is_Rational:
        return value, value
    if isinstance(value, sp.AlgebraicNumber):
        return _interval(value.as_expr(), bits)
    if isinstance(value, sp.CRootOf):
        if value.is_real is not True:
            raise InvalidQuery("A root denotes a non-real number.")
        value.eval_rational(dx=sp.Rational(1, 2**bits))
        interval = value._get_interval()
        return sp.Rational(interval.a), sp.Rational(interval.b)
    if value.is_Add:
        intervals = [_interval(arg, bits) for arg in value.args]
        return sum(a for a, _ in intervals), sum(b for _, b in intervals)
    if value.is_Mul:
        lower = upper = sp.S.One
        for arg in value.args:
            a, b = _interval(arg, bits)
            products = [lower*a, lower*b, upper*a, upper*b]
            lower, upper = min(products), max(products)
        return lower, upper
    if value.is_Pow:
        base, exponent = value.args
        lower, upper = _interval(base, bits)
        if exponent.is_Integer:
            power = int(exponent)
            if power < 0:
                if lower <= 0 <= upper:
                    raise ArithmeticError("Refine an interval crossing a denominator zero.")
                reciprocal = (1/upper, 1/lower)
                lower, upper = reciprocal
                power = -power
            if power == 0:
                return sp.S.One, sp.S.One
            if power % 2:
                return lower**power, upper**power
            values = [lower**power, upper**power]
            return (sp.S.Zero if lower <= 0 <= upper else min(values)), max(values)
        if exponent.is_Rational:
            numerator_power, root_degree = int(exponent.p), int(exponent.q)
            if upper < 0:
                raise InvalidQuery("A principal radical is not real.")
            lower = max(lower, sp.S.Zero)
            scale = 2**bits
            def bound(r: sp.Rational) -> tuple[sp.Rational, sp.Rational]:
                numerator, denominator = map(int, sp.fraction(r))
                floor = int(sp.integer_nthroot((numerator * scale**root_degree)//denominator, root_degree)[0])
                lo = sp.Rational(floor, scale)
                hi = lo if lo**root_degree == r else sp.Rational(floor+1, scale)
                return lo, hi
            lower, upper = bound(lower)[0], bound(upper)[1]
            if numerator_power < 0:
                if lower == 0:
                    raise ArithmeticError("Refine a radical denominator interval.")
                return upper**numerator_power, lower**numerator_power
            return lower**numerator_power, upper**numerator_power
    raise Unsupported("The exact-number backend cannot enclose: " + str(value))


@lru_cache(maxsize=100000)
def exact_sign(value: sp.Expr) -> int:
    value = clean(value)
    if value.free_symbols:
        raise ValueError("exact_sign expects a real algebraic number.")
    if value.is_zero is True:
        return 0
    if value.is_positive is True:
        return 1
    if value.is_negative is True:
        return -1
    if value.is_real is False or value.is_algebraic is False:
        raise InvalidQuery("An exact real algebraic number was required: " + str(value))
    z = sp.Dummy("minimal_polynomial_variable")
    minimal = sp.Poly(sp.minpoly(value, z), z)
    if minimal.eval(0) == 0:
        return 0
    bits = 8
    while True:
        try:
            lower, upper = _interval(value, bits)
            if lower > 0:
                return 1
            if upper < 0:
                return -1
        except ArithmeticError:
            pass
        bits *= 2


def zero(value: Any) -> bool:
    value = clean(value)
    if value == 0:
        return True
    if value.free_symbols:
        return False
    return exact_sign(value) == 0


def equal(left: Any, right: Any) -> bool:
    return zero(sp.sympify(left)-sp.sympify(right))


def mclean(matrix: sp.MatrixBase) -> sp.Matrix:
    return sp.Matrix(matrix.rows, matrix.cols, [clean(v) for v in matrix])


def mequal(left: sp.MatrixBase, right: sp.MatrixBase) -> bool:
    return left.shape == right.shape and all(equal(a, b) for a, b in zip(left, right))


def mzero(matrix: sp.MatrixBase) -> bool:
    return all(zero(v) for v in matrix)


def expr_string(value: Any) -> str:
    return sp.sstr(clean(value))


def vec_data(vector: sp.MatrixBase) -> list[str]:
    return [expr_string(v) for v in vector]


def mat_data(matrix: sp.MatrixBase) -> dict[str, Any]:
    return {"shape": [matrix.rows, matrix.cols],
            "data": [[expr_string(matrix[i, j]) for j in range(matrix.cols)]
                     for i in range(matrix.rows)]}


def parse_expression(text: str, symbols: dict[str, sp.Symbol] | None = None,
                     *, source: bool = False) -> sp.Expr:
    """A small non-evaluating parser; source expressions have rational coefficients."""
    symbols = symbols or {}
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError as exc:
        raise Unsupported("Malformed exact expression: " + text) from exc

    def visit(node: ast.AST) -> sp.Expr:
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return sp.Integer(node.value)
        if isinstance(node, ast.Name) and node.id in symbols:
            return symbols[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = visit(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp):
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return left+right
            if isinstance(node.op, ast.Sub):
                return left-right
            if isinstance(node.op, ast.Mult):
                return left*right
            if isinstance(node.op, ast.Div):
                if source and right.free_symbols:
                    raise Unsupported("Variable denominators are outside the declared polynomial class.")
                if right == 0:
                    raise InvalidQuery("Division by zero in an exact expression.")
                return left/right
            if isinstance(node.op, ast.Pow):
                if source and (not right.is_Integer or (right < 0 and left.free_symbols)):
                    raise Unsupported("Source polynomials use nonnegative integer powers.")
                if not source and right.is_Rational is not True:
                    raise Unsupported("Exact-number exponents must be rational; use an isolating interval for other algebraic roots.")
                return left**right
        if not source and isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "sqrt" and len(node.args) == 1 and not node.keywords:
                return sp.sqrt(visit(node.args[0]))
            # SymPy's certificate spelling for an exact isolated polynomial root.
            if node.func.id == "CRootOf" and len(node.args) == 2 and not node.keywords:
                bound_names = {item.id for item in ast.walk(node.args[0]) if isinstance(item, ast.Name)}
                if len(bound_names) != 1:
                    raise InvalidQuery("An isolated-root polynomial must be univariate.")
                bound_name = next(iter(bound_names))
                root_variable = sp.Symbol(bound_name)
                old = symbols.get(bound_name)
                symbols[bound_name] = root_variable
                try:
                    polynomial = visit(node.args[0])
                finally:
                    if old is None:
                        del symbols[bound_name]
                    else:
                        symbols[bound_name] = old
                index = visit(node.args[1])
                if not index.is_Integer:
                    raise InvalidQuery("Root index must be an integer.")
                return sp.CRootOf(polynomial, int(index))
        raise Unsupported("Disallowed exact-expression syntax: " + ast.dump(node))

    result = visit(tree.body)
    if result.has(sp.Float) or result.has(sp.zoo, sp.oo, -sp.oo, sp.nan):
        raise InvalidQuery("Only finite exact numbers are accepted.")
    return sp.expand(result) if source else clean(result)


def number(value: Any) -> sp.Expr:
    if isinstance(value, dict):
        if set(value) != {"poly", "interval"}:
            raise InvalidQuery("An isolated root needs poly and interval fields.")
        coefficients = [number(v) for v in value["poly"]]
        if not coefficients or any(v.is_Rational is not True for v in coefficients):
            raise InvalidQuery("Isolating polynomials must have rational coefficients.")
        lower, upper = [number(v) for v in value["interval"]]
        if lower.is_Rational is not True or upper.is_Rational is not True or lower >= upper:
            raise InvalidQuery("An isolating interval needs ordered rational endpoints.")
        z = sp.Symbol("_pinned_root")
        polynomial = sp.Poly.from_list(coefficients, gens=z)
        if polynomial.degree() < 1 or polynomial.eval(lower) == 0 or polynomial.eval(upper) == 0:
            raise InvalidQuery("Use a nonconstant polynomial and endpoints that are not roots.")
        if polynomial.count_roots(lower, upper) != 1:
            raise InvalidQuery("The supplied interval does not isolate one distinct real root.")
        roots = polynomial.real_roots(radicals=False)
        candidates = [r for r in roots if exact_sign(r-lower) > 0 and exact_sign(upper-r) > 0]
        unique = list(dict.fromkeys(candidates))
        if len(unique) != 1:
            raise InvalidQuery("The supplied interval does not select one real root.")
        return unique[0]
    if isinstance(value, str):
        result = parse_expression(value)
    elif isinstance(value, (int, sp.Expr)) and not isinstance(value, bool):
        result = sp.sympify(value)
    else:
        raise InvalidQuery("Use integer, rational-expression, or isolated-root coordinates.")
    if result.free_symbols:
        raise InvalidQuery("A query coordinate must be a number.")
    exact_sign(result)
    return result


def vector(values: Iterable[Any]) -> sp.Matrix:
    values = list(values)
    return sp.Matrix(len(values), 1, [number(v) for v in values])


def read_matrix(record: dict[str, Any]) -> sp.Matrix:
    rows, columns = record["shape"]
    values = record["data"]
    if type(rows) is not int or type(columns) is not int or min(rows, columns) < 0:
        raise CheckError("Invalid matrix dimensions.")
    if len(values) != rows or any(len(row) != columns for row in values):
        raise CheckError("Matrix shape disagrees with its entries.")
    return sp.Matrix(rows, columns, [number(v) for row in values for v in row])


def matrix_rank(matrix: sp.MatrixBase) -> int:
    return len(sp.Matrix(matrix).rref(iszerofunc=zero, simplify=clean)[1])


def affine_solve(A: sp.Matrix, b: sp.Matrix) -> dict[str, Any]:
    """Exact elimination, with a contradictory linear combination when infeasible."""
    m, n = A.shape
    augmented = A.row_join(b)
    transform = sp.eye(m)
    pivot_columns: list[int] = []
    pivot_row = 0
    for column in range(n):
        candidate = next((i for i in range(pivot_row, m) if not zero(augmented[i, column])), None)
        if candidate is None:
            continue
        if candidate != pivot_row:
            augmented.row_swap(candidate, pivot_row)
            transform.row_swap(candidate, pivot_row)
        divisor = augmented[pivot_row, column]
        augmented[pivot_row, :] = mclean(augmented[pivot_row, :]/divisor)
        transform[pivot_row, :] = mclean(transform[pivot_row, :]/divisor)
        for row in range(m):
            if row != pivot_row and not zero(augmented[row, column]):
                factor = augmented[row, column]
                augmented[row, :] = mclean(augmented[row, :]-factor*augmented[pivot_row, :])
                transform[row, :] = mclean(transform[row, :]-factor*transform[pivot_row, :])
        pivot_columns.append(column)
        pivot_row += 1
    for row in range(pivot_row, m):
        if not zero(augmented[row, n]):
            return {"consistent": False, "rank": len(pivot_columns),
                    "inconsistency": transform[row, :].T}
    free = [j for j in range(n) if j not in pivot_columns]
    origin = sp.zeros(n, 1)
    basis = sp.zeros(n, len(free))
    for row, column in enumerate(pivot_columns):
        origin[column] = augmented[row, n]
        for j, free_column in enumerate(free):
            basis[column, j] = -augmented[row, free_column]
    for j, free_column in enumerate(free):
        basis[free_column, j] = 1
    return {"consistent": True, "rank": len(pivot_columns),
            "origin": mclean(origin), "basis": mclean(basis)}


def polynomial_parts(expression: sp.Expr, variables: tuple[sp.Symbol, ...]) -> tuple[sp.Matrix, sp.Matrix, sp.Expr]:
    n = len(variables)
    if not variables:
        return sp.zeros(0), sp.zeros(0, 1), clean(expression)
    polynomial = sp.Poly(expression, *variables)
    if polynomial.total_degree() > 2:
        raise Unsupported("The declared instruction supports polynomials of degree at most two.")
    H = sp.Matrix(n, n, lambda i, j: clean(sp.diff(expression, variables[i], variables[j])/2))
    at_zero = dict.fromkeys(variables, sp.S.Zero)
    linear = sp.Matrix([clean(sp.diff(expression, z).subs(at_zero)) for z in variables])
    constant = clean(expression.subs(at_zero))
    return H, linear, constant


def positive_definite(matrix: sp.Matrix) -> bool:
    return (matrix.rows == matrix.cols and mequal(matrix, matrix.T)
            and all(exact_sign(matrix[:i, :i].det()) > 0 for i in range(1, matrix.rows+1)))


def polynomial_value(H: sp.Matrix, linear: sp.Matrix, constant: sp.Expr,
                     point: sp.Matrix) -> sp.Expr:
    if not point.rows:
        return constant
    return clean((point.T*H*point)[0]+(linear.T*point)[0]+constant)


@dataclass
class Reading:
    name: str
    native: sp.Expr
    reduced: sp.Expr
    H: sp.Matrix
    linear: sp.Matrix
    constant: sp.Expr
    kind: str
    root_linear: sp.Matrix | None = None
    root_constant: sp.Expr | None = None
    scale: sp.Expr | None = None

    def value(self, point: sp.Matrix) -> sp.Expr:
        return polynomial_value(self.H, self.linear, self.constant, point)

    def root_value(self, point: sp.Matrix) -> sp.Expr:
        if self.root_linear is None or self.root_constant is None:
            raise ValueError("This reading has no affine square root.")
        return clean((self.root_linear.T*point)[0]+self.root_constant)


@dataclass
class Compiled:
    raw: dict[str, Any]
    coordinates: tuple[sp.Symbol, ...]
    laws: tuple[sp.Expr, ...]
    origin: sp.Matrix
    basis: sp.Matrix
    left_inverse: sp.Matrix
    variables: tuple[sp.Symbol, ...]
    readings: dict[str, Reading]
    metric: sp.Matrix | None

    def native(self, reduced: sp.Matrix) -> sp.Matrix:
        return mclean(self.origin+self.basis*reduced)

    def reduced_point(self, point: sp.Matrix) -> sp.Matrix:
        if point.shape != self.origin.shape:
            raise InvalidQuery("Wrong number of query coordinates.")
        result = mclean(self.left_inverse*(point-self.origin))
        if not mequal(self.native(result), point):
            raise InvalidQuery("The initial setting violates a source equation.")
        return result

    def native_affine(self, coefficients: sp.Matrix, constant: sp.Expr) -> sp.Expr:
        native_vector = sp.Matrix(self.coordinates)
        return clean((coefficients.T*self.left_inverse*(native_vector-self.origin))[0]+constant)


def compile_source(source: dict[str, Any]) -> Compiled:
    if not isinstance(source, dict):
        raise Unsupported("Supply an object with coordinate names, affine laws and named readings.")
    extra = set(source) - {"coordinates", "laws", "readings", "name"}
    if extra:
        raise Unsupported("Unrecognized source fields: " + ", ".join(sorted(extra)))
    raw_laws = source.get("laws", [])
    if not isinstance(raw_laws, list) or any(not isinstance(law, str) for law in raw_laws):
        raise Unsupported("Supply laws as a list of affine expressions equal to zero.")
    names = source.get("coordinates")
    if not isinstance(names, list) or not names or any(not isinstance(n, str) for n in names) or len(set(names)) != len(names):
        raise Unsupported("Supply a nonempty list of distinct coordinate names.")
    if any(not isinstance(n, str) or not n.isidentifier() or keyword.iskeyword(n) or n.startswith("_pinned_") for n in names):
        raise Unsupported("Coordinate names must be identifiers outside the reserved _pinned_ prefix.")
    coordinates = tuple(sp.Symbol(n, real=True) for n in names)
    symbols = dict(zip(names, coordinates))
    laws = tuple(parse_expression(s, symbols, source=True) for s in raw_laws)
    for law in laws:
        polynomial = sp.Poly(law, *coordinates)
        if polynomial.total_degree() > 1 or any(c.is_Rational is not True for c in polynomial.coeffs()):
            raise Unsupported("Source laws must be affine equations with rational coefficients.")
    A, b = sp.linear_eq_to_matrix(laws, coordinates) if laws else (sp.zeros(0, len(names)), sp.zeros(0, 1))
    legal = affine_solve(A, b)
    if not legal["consistent"]:
        raise Unsupported("The affine source has no legal setting.")
    origin, basis = legal["origin"], legal["basis"]
    d = basis.cols
    variables = tuple(sp.Symbol(f"_pinned_u{i}", real=True) for i in range(d))
    u = sp.Matrix(d, 1, variables)
    native_parameterization = origin+basis*u
    substitutions = dict(zip(coordinates, native_parameterization))
    left_inverse = mclean((basis.T*basis).inv()*basis.T) if d else sp.zeros(0, len(names))
    raw_readings = source.get("readings")
    if not isinstance(raw_readings, dict) or not raw_readings:
        raise Unsupported("Supply finitely many named reading formulas.")
    readings: dict[str, Reading] = {}
    metric: sp.Matrix | None = None
    for name in sorted(raw_readings):
        if not isinstance(name, str) or not isinstance(raw_readings[name], str):
            raise Unsupported("Reading names and their formulas must be strings.")
        native = parse_expression(raw_readings[name], symbols, source=True)
        native_poly = sp.Poly(native, *coordinates)
        if any(c.is_Rational is not True for c in native_poly.coeffs()):
            raise Unsupported("Reading formulas must have rational coefficients.")
        reduced = sp.expand(native.subs(substitutions, simultaneous=True))
        H, linear, constant = polynomial_parts(reduced, variables)
        if mzero(H):
            readings[name] = Reading(name, native, reduced, H, linear, constant, "affine")
            continue
        square = None
        for i in range(d):
            if exact_sign(H[i, i]) > 0:
                root_linear = mclean(H[:, i]/sp.sqrt(H[i, i]))
                root_constant = clean(linear[i]/(2*root_linear[i]))
                root_expr = (root_linear.T*u)[0]+root_constant
                if clean(reduced-root_expr**2) == 0:
                    square = (root_linear, root_constant)
                break
        if square is not None:
            readings[name] = Reading(name, native, reduced, H, linear, constant, "square",
                                     root_linear=square[0], root_constant=square[1])
            continue
        if not positive_definite(H):
            raise Unsupported(f"Reading {name!r}: its quadratic part is neither an affine square nor positive definite.")
        minimum = clean(constant-(linear.T*H.inv()*linear)[0]/4)
        if exact_sign(minimum) < 0:
            raise Unsupported(f"Reading {name!r}: a range-type quadratic has negative minimum.")
        if metric is None:
            metric = H
            scale = sp.S.One
        else:
            scale = clean(H[0, 0]/metric[0, 0])
            if exact_sign(scale) <= 0 or not mequal(H, scale*metric):
                raise Unsupported(f"Reading {name!r}: range quadratic parts do not share one positive metric.")
        readings[name] = Reading(name, native, reduced, H, linear, constant, "range", scale=scale)
    return Compiled(source, coordinates, laws, origin, basis, left_inverse, variables, readings, metric)


def preprocessing(compiled: Compiled) -> dict[str, Any]:
    records: dict[str, Any] = {}
    for name, reading in compiled.readings.items():
        record = {"kind": reading.kind, "native_formula": str(reading.native),
                  "reduced_formula": str(reading.reduced)}
        if reading.kind == "square":
            record["derived_root_native"] = str(compiled.native_affine(reading.root_linear, reading.root_constant))
        if reading.kind == "range":
            record["metric_scale"] = expr_string(reading.scale)
        records[name] = record
    return {"legal_origin": vec_data(compiled.origin), "legal_basis": mat_data(compiled.basis),
            "metric": mat_data(compiled.metric) if compiled.metric is not None else None,
            "readings": records}


def sign_assignments(compiled: Compiled, point: sp.Matrix, pins: list[str]) -> list[dict[str, int]]:
    square_pins = [p for p in pins if compiled.readings[p].kind == "square"]
    options = [(0,) if zero(compiled.readings[p].root_value(point)) else (1, -1)
               for p in square_pins]
    return [dict(zip(square_pins, values)) for values in itertools.product(*options)]


def branch_rows(compiled: Compiled, point: sp.Matrix, pins: list[str], signs: dict[str, int]) -> tuple[sp.Matrix, sp.Matrix, list[dict[str, str]], str | None]:
    d = len(compiled.variables)
    rows: list[list[sp.Expr]] = []
    rhs: list[sp.Expr] = []
    provenance: list[dict[str, str]] = []
    ranges = [p for p in pins if compiled.readings[p].kind == "range"]
    reference = ranges[0] if ranges else None
    for pin in pins:
        reading = compiled.readings[pin]
        if reading.kind == "affine":
            rows.append(list(reading.linear))
            rhs.append(clean(reading.value(point)-reading.constant))
            provenance.append({"rule": "retain_affine", "reading": pin})
        elif reading.kind == "square":
            root_value = reading.root_value(point)
            magnitude = exact_sign(root_value)*root_value
            rows.append(list(reading.root_linear))
            rhs.append(clean(signs[pin]*magnitude-reading.root_constant))
            provenance.append({"rule": "choose_square_sign", "reading": pin})
        elif pin != reference:
            first = compiled.readings[reference]
            rows.append(list(mclean(reading.linear/reading.scale-first.linear/first.scale)))
            rhs.append(clean((reading.value(point)-reading.constant)/reading.scale
                             -(first.value(point)-first.constant)/first.scale))
            provenance.append({"rule": "difference_ranges", "reading": pin, "reference": reference})
    return sp.Matrix(len(rows), d, [v for row in rows for v in row]), vector(rhs), provenance, reference


def restricted_challenge(reading: Reading, center: sp.Matrix, basis: sp.Matrix) -> tuple[sp.Matrix, sp.Matrix, sp.Expr]:
    return (mclean(basis.T*reading.H*basis),
            mclean(basis.T*(2*reading.H*center+reading.linear)), reading.value(center))


def challenge_summary(reading: Reading, geometry: dict[str, Any], basis: sp.Matrix) -> dict[str, Any] | None:
    if geometry["kind"].startswith("empty"):
        return None
    center = vector(geometry["center"])
    H, linear, constant = restricted_challenge(reading, center, basis)
    kind = geometry["kind"]
    k = basis.cols
    result: dict[str, Any] = {"H": mat_data(H), "linear": vec_data(linear), "constant": expr_string(constant)}
    if kind == "point":
        is_constant, value = True, constant
    elif kind == "affine":
        is_constant = mzero(H) and mzero(linear)
        value = constant if is_constant else None
    else:
        K = read_matrix(geometry["K"])
        radius = number(geometry["radius_squared"])
        multiplier = clean(H[0, 0]/K[0, 0])
        is_constant = mzero(linear) and mequal(H, multiplier*K)
        value = clean(constant+multiplier*radius) if is_constant else None
        if k == 1:
            extent = sp.sqrt(radius/K[0, 0])
            result["component_values"] = {"+": expr_string(constant+H[0, 0]*extent**2+linear[0]*extent),
                                          "-": expr_string(constant+H[0, 0]*extent**2-linear[0]*extent)}
        result["radial_multiplier"] = expr_string(multiplier)
    result["constant_on_branch"] = is_constant
    result["branch_value"] = expr_string(value) if value is not None else None
    return result


def make_branch(compiled: Compiled, point: sp.Matrix, pins: list[str], challenge: str,
                signs: dict[str, int]) -> dict[str, Any]:
    A, b, provenance, reference = branch_rows(compiled, point, pins, signs)
    solution = affine_solve(A, b)
    linear: dict[str, Any] = {"A": mat_data(A), "b": vec_data(b), "provenance": provenance,
                              "rank": solution["rank"], "consistent": solution["consistent"]}
    branch: dict[str, Any] = {"signs": signs, "linear": linear, "reference_range": reference}
    if not solution["consistent"]:
        linear["inconsistency"] = vec_data(solution["inconsistency"])
        branch["geometry"] = {"kind": "empty_linear", "components": 0}
        branch["challenge"] = None
        return branch
    origin, basis = solution["origin"], solution["basis"]
    linear.update(origin=vec_data(origin), basis=mat_data(basis))
    k = basis.cols
    if reference is None:
        geometry = {"kind": "affine", "center": vec_data(origin), "native_center": vec_data(compiled.native(origin)),
                    "dimension": k, "components": 1}
    else:
        reading = compiled.readings[reference]
        Q = compiled.metric
        K = mclean(basis.T*Q*basis)
        d = mclean(reading.linear/reading.scale)
        shift = mclean(-K.inv()*basis.T*(2*Q*origin+d)/2) if k else sp.zeros(0, 1)
        center = mclean(origin+basis*shift)
        radius = clean((reading.value(point)-reading.value(center))/reading.scale)
        sign = exact_sign(radius)
        if sign < 0 or (k == 0 and sign != 0):
            kind, dimension, components = "empty_radius", -1, 0
        elif sign == 0:
            kind, dimension, components = "point", 0, 1
        else:
            kind, dimension, components = "sphere", k-1, (2 if k == 1 else 1)
        geometry = {"kind": kind, "center": vec_data(center), "native_center": vec_data(compiled.native(center)),
                    "K": mat_data(K), "radius_squared": expr_string(radius),
                    "dimension": dimension, "components": components}
    branch["geometry"] = geometry
    branch["challenge"] = challenge_summary(compiled.readings[challenge], geometry, basis)
    return branch


def basis_coordinates(basis: sp.Matrix, difference: sp.Matrix) -> sp.Matrix:
    if basis.cols == 0:
        if not mzero(difference):
            raise CheckError("A point is outside a zero-dimensional affine solution.")
        return sp.zeros(0, 1)
    coordinates = mclean((basis.T*basis).inv()*basis.T*difference)
    if not mequal(basis*coordinates, difference):
        raise CheckError("A point is outside the certified affine solution.")
    return coordinates


def component_label(branch: dict[str, Any], point: sp.Matrix) -> str:
    geometry = branch["geometry"]
    if geometry["kind"].startswith("empty"):
        raise CheckError("An empty branch has no component.")
    A, b = read_matrix(branch["linear"]["A"]), vector(branch["linear"]["b"])
    if not mequal(A*point, b):
        raise CheckError("A point violates a branch equation.")
    center, basis = vector(geometry["center"]), read_matrix(branch["linear"]["basis"])
    if geometry["kind"] == "point":
        if not mequal(point, center):
            raise CheckError("A point differs from the certified singleton.")
        return "singleton"
    coordinates = basis_coordinates(basis, point-center)
    if geometry["kind"] == "sphere":
        K = read_matrix(geometry["K"])
        if not equal((coordinates.T*K*coordinates)[0], number(geometry["radius_squared"])):
            raise CheckError("A point violates the residual sphere equation.")
        if basis.cols == 1:
            return "+" if exact_sign(coordinates[0]) > 0 else "-"
    return "connected"


def component_constant(branch: dict[str, Any]) -> bool:
    geometry = branch["geometry"]
    return geometry["kind"] == "point" or geometry["components"] == 2 or branch["challenge"]["constant_on_branch"]


def orthogonal_frame(K: sp.Matrix) -> list[sp.Matrix]:
    frame: list[sp.Matrix] = []
    for i in range(K.rows):
        v = sp.eye(K.rows)[:, i]
        for previous in frame:
            v = mclean(v-previous*(previous.T*K*v)[0]/(previous.T*K*previous)[0])
        frame.append(v)
    return frame


def sample_points(branch: dict[str, Any]) -> Iterable[sp.Matrix]:
    geometry = branch["geometry"]
    if geometry["kind"].startswith("empty"):
        return
    center, basis = vector(geometry["center"]), read_matrix(branch["linear"]["basis"])
    k = basis.cols
    if geometry["kind"] == "point":
        yield center
    elif geometry["kind"] == "affine":
        yield center
        for i in range(k):
            yield mclean(center+basis[:, i])
            yield mclean(center-basis[:, i])
        for i in range(k):
            for j in range(i+1, k):
                yield mclean(center+basis[:, i]+basis[:, j])
    else:
        K, radius = read_matrix(geometry["K"]), number(geometry["radius_squared"])
        axes = [mclean(v*sp.sqrt(radius/(v.T*K*v)[0])) for v in orthogonal_frame(K)]
        for axis in axes:
            yield mclean(center+basis*axis)
            yield mclean(center-basis*axis)
        for i in range(k):
            for j in range(i+1, k):
                yield mclean(center+basis*(axes[i]+axes[j])/sp.sqrt(2))


def find_different(compiled: Compiled, branch: dict[str, Any], challenge: str, value: sp.Expr) -> sp.Matrix | None:
    reading = compiled.readings[challenge]
    return next((point for point in sample_points(branch) if not equal(reading.value(point), value)), None)


def path_segment(compiled: Compiled, geometry: dict[str, Any], start: sp.Matrix,
                 end: sp.Matrix) -> dict[str, Any]:
    s = sp.Symbol("s", real=True)
    if geometry["kind"] == "affine":
        curve = compiled.origin+compiled.basis*((1-s)*start+s*end)
        kind = "straight"
    else:
        center, radius = vector(geometry["center"]), number(geometry["radius_squared"])
        chord = (1-s)*(start-center)+s*(end-center)
        norm = clean((chord.T*compiled.metric*chord)[0])
        curve = compiled.origin+compiled.basis*(center+sp.sqrt(radius/norm)*chord)
        kind = "radial_arc"
    return {"kind": kind, "parameter": "s", "interval": ["0", "1"],
            "from": vec_data(compiled.native(start)), "to": vec_data(compiled.native(end)),
            "expressions": [str(sp.simplify(v)) for v in curve]}


PATH_COMPOSITION = "Traverse each segment on its closed unit interval in the listed order."


def make_path(compiled: Compiled, branch: dict[str, Any], start: sp.Matrix, end: sp.Matrix) -> dict[str, Any]:
    geometry = branch["geometry"]
    if geometry["kind"] == "affine":
        points = [start, end]
    else:
        center, radius = vector(geometry["center"]), number(geometry["radius_squared"])
        if not mequal(start+end, 2*center):
            points = [start, end]
        else:
            basis = read_matrix(branch["linear"]["basis"])
            displacement = start-center
            waypoint = None
            for i in range(basis.cols):
                candidate = mclean(basis[:, i]-displacement*(displacement.T*compiled.metric*basis[:, i])[0]/radius)
                if not mzero(candidate):
                    waypoint = mclean(center+candidate*sp.sqrt(radius/(candidate.T*compiled.metric*candidate)[0]))
                    break
            if waypoint is None:
                raise AssertionError("Connected sphere lacks a transverse direction.")
            points = [start, waypoint, end]
    return {"segments": [path_segment(compiled, geometry, a, b) for a, b in zip(points, points[1:])],
            "composition": PATH_COMPOSITION}


def separation(compiled: Compiled, initial_branch: dict[str, Any], target_branch: dict[str, Any],
               initial: sp.Matrix, target: sp.Matrix) -> dict[str, Any]:
    differing = [p for p in initial_branch["signs"] if initial_branch["signs"][p] != target_branch["signs"][p]]
    if differing:
        pin = differing[0]
        reading = compiled.readings[pin]
        return {"kind": "locked_square_sign", "reading": pin,
                "separator_native": str(compiled.native_affine(reading.root_linear, reading.root_constant)),
                "initial_separator": expr_string(reading.root_value(initial)),
                "endpoint_separator": expr_string(reading.root_value(target)),
                "locked_square": expr_string(reading.value(initial))}
    geometry = initial_branch["geometry"]
    basis, center = read_matrix(initial_branch["linear"]["basis"]), vector(geometry["center"])
    if geometry["kind"] != "sphere" or basis.cols != 1:
        raise AssertionError("A component-only change has no derived separator.")
    coefficients = mclean(basis[:, 0]/(basis[:, 0].T*basis[:, 0])[0])
    constant = clean(-(coefficients.T*center)[0])
    return {"kind": "residual_sphere_sign",
            "separator_native": str(compiled.native_affine(coefficients, constant)),
            "initial_separator": expr_string((coefficients.T*initial)[0]+constant),
            "endpoint_separator": expr_string((coefficients.T*target)[0]+constant),
            "K": expr_string(read_matrix(geometry["K"])[0, 0]),
            "radius_squared": geometry["radius_squared"]}


def solve(source: dict[str, Any], point: Iterable[Any], pins: Iterable[str], challenge: str) -> dict[str, Any]:
    return solve_compiled(compile_source(source), point, pins, challenge)


def solve_compiled(compiled: Compiled, point: Iterable[Any], pins: Iterable[str], challenge: str) -> dict[str, Any]:
    native_point = vector(point)
    reduced = compiled.reduced_point(native_point)
    pins = sorted(set(pins))
    if any(p not in compiled.readings for p in pins) or challenge not in compiled.readings:
        raise InvalidQuery("A pin or challenge names no source reading.")
    value = compiled.readings[challenge].value(reduced)
    assignments = sign_assignments(compiled, reduced, pins)
    branches = [make_branch(compiled, reduced, pins, challenge, signs) for signs in assignments]
    actual_signs = {p: exact_sign(compiled.readings[p].root_value(reduced)) for p in assignments[0]}
    initial_index = assignments.index(actual_signs)
    initial_branch = branches[initial_index]
    initial_component = component_label(initial_branch, reduced)
    certificate: dict[str, Any] = {
        "format": "pinned-readings/1",
        "query": {"point": vec_data(native_point), "pins": pins, "challenge": challenge},
        "preprocessing": preprocessing(compiled), "initial_value": expr_string(value),
        "branches": branches, "initial_branch": initial_index, "initial_component": initial_component}
    if not component_constant(initial_branch):
        target = find_different(compiled, initial_branch, challenge, value)
        if target is None:
            raise AssertionError("A nonconstant quadratic escaped its determining samples.")
        certificate["verdict"] = "movable"
        certificate["witness"] = {"kind": "drag", "point": vec_data(compiled.native(target)),
                                  "value": expr_string(compiled.readings[challenge].value(target)),
                                  "branch": initial_index,
                                  "path": make_path(compiled, initial_branch, reduced, target)}
    else:
        different = next(((i, target) for i, branch in enumerate(branches)
                          if (target := find_different(compiled, branch, challenge, value)) is not None), None)
        if different is None:
            certificate["verdict"] = "forced"
            certificate["witness"] = {"kind": "universal_constancy", "value": expr_string(value),
                                      "checked_branches": list(range(len(branches)))}
        else:
            index, target = different
            certificate["verdict"] = "component"
            certificate["witness"] = {"kind": "alternate", "point": vec_data(compiled.native(target)),
                                      "value": expr_string(compiled.readings[challenge].value(target)),
                                      "branch": index, "component": component_label(branches[index], target),
                                      "separation": separation(compiled, initial_branch, branches[index], reduced, target)}
    return certificate


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckError(message)


def _check(source: dict[str, Any], certificate: dict[str, Any], expected_query: dict[str, Any] | None = None) -> bool:
    """Independent certificate verification; does not call solve or make_branch."""
    _require(certificate["format"] == "pinned-readings/1", "Unknown certificate format.")
    compiled = compile_source(source)
    query = certificate["query"]
    if expected_query is not None:
        expected_point = vector(expected_query["point"])
        _require(mequal(expected_point, vector(query["point"])) and
                 sorted(set(expected_query["pins"])) == query["pins"] and
                 expected_query["challenge"] == query["challenge"], "The certificate answers a different query.")
    point = compiled.reduced_point(vector(query["point"]))
    pins, challenge = query["pins"], query["challenge"]
    _require(pins == sorted(set(pins)), "Pin names are not canonical or contain duplicates.")
    _require(all(p in compiled.readings for p in pins) and challenge in compiled.readings, "Unknown reading name.")
    _require(certificate["preprocessing"] == preprocessing(compiled), "Derived source marks are incorrect.")
    q = compiled.readings[challenge]
    q0 = q.value(point)
    _require(equal(number(certificate["initial_value"]), q0), "Incorrect initial challenge value.")
    assignments = sign_assignments(compiled, point, pins)
    branches = certificate["branches"]
    _require(len(branches) == len(assignments), "Incomplete or duplicated sign-branch enumeration.")
    summaries: list[dict[str, Any]] = []
    n = len(compiled.variables)
    for index, (branch, signs) in enumerate(zip(branches, assignments)):
        _require(branch["signs"] == signs, "Sign branches are missing, duplicated, or reordered.")
        A, b, provenance, reference = branch_rows(compiled, point, pins, signs)
        linear = branch["linear"]
        _require(mequal(read_matrix(linear["A"]), A) and mequal(vector(linear["b"]), b), "A branch equation dropped or altered a pin.")
        _require(linear["provenance"] == provenance and branch["reference_range"] == reference, "Incorrect source provenance.")
        _require(linear["rank"] == matrix_rank(A), "Incorrect affine rank.")
        geometry = branch["geometry"]
        if linear["consistent"] is False:
            contradiction = vector(linear["inconsistency"])
            _require(contradiction.rows == A.rows and mzero(contradiction.T*A)
                     and not zero((contradiction.T*b)[0]), "The proposed inconsistent row combination is invalid.")
            _require(geometry == {"kind": "empty_linear", "components": 0} and branch["challenge"] is None,
                     "An inconsistent branch was given nonempty geometry.")
            summaries.append({"empty": True})
            continue
        _require(linear["consistent"] is True, "Invalid consistency flag.")
        origin, basis = vector(linear["origin"]), read_matrix(linear["basis"])
        k = basis.cols
        _require(origin.shape == (n, 1) and basis.rows == n, "Wrong affine parameter dimensions.")
        _require(mequal(A*origin, b) and mzero(A*basis), "Affine parameters violate a branch equation.")
        _require(matrix_rank(basis) == k and k+matrix_rank(A) == n, "Affine parameters do not describe all solutions.")
        center = vector(geometry["center"])
        _require(center.shape == (n, 1), "Wrong center dimension.")
        _require(mequal(vector(geometry["native_center"]), compiled.native(center)), "The displayed center is not the native center.")
        basis_coordinates(basis, center-origin)
        K = None
        radius = None
        if reference is None:
            _require(mequal(center, origin), "An affine branch must use its certified origin.")
            _require(geometry["kind"] == "affine" and geometry["dimension"] == k and geometry["components"] == 1,
                     "Incorrect affine geometry.")
            expected_kind = "affine"
        else:
            reading = compiled.readings[reference]
            K = mclean(basis.T*compiled.metric*basis)
            _require(mequal(read_matrix(geometry["K"]), K), "Incorrect residual metric.")
            _require(positive_definite(K), "Residual metric is not positive definite.")
            _require(mzero(basis.T*(2*compiled.metric*center+reading.linear/reading.scale)), "The alleged center is not stationary on the affine solution.")
            radius = clean((reading.value(point)-reading.value(center))/reading.scale)
            _require(equal(number(geometry["radius_squared"]), radius), "Incorrect residual radius.")
            radius_sign = exact_sign(radius)
            if radius_sign < 0 or (k == 0 and radius_sign != 0):
                expected_kind, dimension, components = "empty_radius", -1, 0
            elif radius_sign == 0:
                expected_kind, dimension, components = "point", 0, 1
            else:
                expected_kind, dimension, components = "sphere", k-1, 2 if k == 1 else 1
            _require(geometry["kind"] == expected_kind and geometry["dimension"] == dimension and geometry["components"] == components,
                     "Incorrect sphere dimension, feasibility, or number of components.")
        if expected_kind.startswith("empty"):
            _require(branch["challenge"] is None, "An empty branch has a challenge value.")
            summaries.append({"empty": True})
            continue
        H = mclean(basis.T*q.H*basis)
        v = mclean(basis.T*(2*q.H*center+q.linear))
        c = q.value(center)
        proof = branch["challenge"]
        _require(mequal(read_matrix(proof["H"]), H) and mequal(vector(proof["linear"]), v)
                 and equal(number(proof["constant"]), c), "Incorrect challenge restriction.")
        if expected_kind == "point":
            constant, value = True, c
        elif expected_kind == "affine":
            constant = mzero(H) and mzero(v)
            value = c if constant else None
        else:
            multiplier = clean(H[0, 0]/K[0, 0])
            _require(equal(number(proof["radial_multiplier"]), multiplier), "Incorrect radial challenge multiplier.")
            constant = mzero(v) and mequal(H, multiplier*K)
            value = clean(c+multiplier*radius) if constant else None
            if k == 1:
                extent = sp.sqrt(radius/K[0, 0])
                for label, sign in [("+", 1), ("-", -1)]:
                    expected_value = clean(c+H[0, 0]*extent**2+sign*v[0]*extent)
                    _require(equal(number(proof["component_values"][label]), expected_value), "Incorrect value on a residual singleton.")
        _require(type(proof["constant_on_branch"]) is bool and proof["constant_on_branch"] == constant,
                 "Incorrect constancy assertion.")
        _require((proof["branch_value"] is None and value is None) or
                 (proof["branch_value"] is not None and value is not None and equal(number(proof["branch_value"]), value)),
                 "Incorrect branch value.")
        summaries.append({"empty": False, "constant": constant, "value": value,
                          "component_constant": expected_kind == "point" or (expected_kind == "sphere" and k == 1) or constant})
    actual_signs = {p: exact_sign(compiled.readings[p].root_value(point)) for p in assignments[0]}
    initial_index = assignments.index(actual_signs)
    _require(certificate["initial_branch"] == initial_index, "Incorrect initial sign branch.")
    initial_branch = branches[initial_index]
    _require(certificate["initial_component"] == component_label(initial_branch, point), "Incorrect initial connected component.")
    witness, verdict = certificate["witness"], certificate["verdict"]
    if verdict == "forced":
        _require(witness["kind"] == "universal_constancy" and witness["checked_branches"] == list(range(len(branches)))
                 and equal(number(witness["value"]), q0), "Incomplete universal witness.")
        _require(all(s["empty"] or (s["constant"] and equal(s["value"], q0)) for s in summaries),
                 "A purportedly forced reading differs or varies on a feasible branch.")
        return True
    _require(verdict in ("component", "movable"), "Unknown verdict.")
    target_native = vector(witness["point"])
    target = compiled.reduced_point(target_native)
    _require(all(equal(compiled.readings[p].value(target), compiled.readings[p].value(point)) for p in pins),
             "The endpoint fails a retained pin.")
    target_value = q.value(target)
    _require(equal(number(witness["value"]), target_value) and not equal(target_value, q0), "The endpoint does not change the challenge.")
    target_index = witness["branch"]
    _require(type(target_index) is int and 0 <= target_index < len(branches), "Unknown endpoint branch.")
    target_label = component_label(branches[target_index], target)
    if verdict == "component":
        _require(witness["kind"] == "alternate" and summaries[initial_index]["component_constant"],
                 "The initial component does not force the challenge.")
        _require(witness["component"] == target_label, "Wrong alternative component label.")
        expected_separation = separation(compiled, initial_branch, branches[target_index], point, target)
        _require(witness["separation"] == expected_separation, "Incorrect separation witness.")
        _require(exact_sign(number(expected_separation["initial_separator"])) *
                 exact_sign(number(expected_separation["endpoint_separator"])) == -1,
                 "The separator has no sign change.")
        return True
    _require(witness["kind"] == "drag" and target_index == initial_index, "A drag switches a sign branch.")
    _require(target_label == certificate["initial_component"], "A drag switches a residual singleton.")
    segments = witness["path"]["segments"]
    _require(witness["path"]["composition"] == PATH_COMPOSITION, "Incorrect path concatenation rule.")
    _require(1 <= len(segments) <= 2, "A certified drag uses one or two segments.")
    cursor = point
    for segment in segments:
        start = compiled.reduced_point(vector(segment["from"]))
        end = compiled.reduced_point(vector(segment["to"]))
        _require(mequal(start, cursor), "Discontinuous concatenation of drag segments.")
        _require(component_label(initial_branch, start) == certificate["initial_component"] and
                 component_label(initial_branch, end) == certificate["initial_component"], "A segment endpoint changes component.")
        geometry = initial_branch["geometry"]
        if geometry["kind"] == "sphere":
            _require(read_matrix(initial_branch["linear"]["basis"]).cols >= 2 and
                     not mequal(start+end, 2*vector(geometry["center"])),
                     "A radial arc has an antipodal singularity or lies on S^0.")
        else:
            _require(geometry["kind"] == "affine", "A singleton cannot be dragged.")
        expected = path_segment(compiled, geometry, start, end)
        _require(segment == expected, "A path expression is not its certified straight segment or normalized chord.")
        cursor = end
    _require(mequal(cursor, target), "The drag does not end at its challenge-changing endpoint.")
    return True


def check(source: dict[str, Any], certificate: dict[str, Any], expected_query: dict[str, Any] | None = None) -> bool:
    try:
        return _check(source, certificate, expected_query)
    except CheckError:
        raise
    except (KeyError, TypeError, ValueError, IndexError, AssertionError, NonInvertibleMatrixError) as exc:
        raise CheckError("Malformed or invalid certificate: " + str(exc)) from exc



def query_fields(query):
    if not isinstance(query, dict) or set(query) != {"point", "pins", "challenge"}:
        raise InvalidQuery("Supply exactly point, pins and challenge for the query.")
    if not isinstance(query["point"], list) or not isinstance(query["challenge"], str):
        raise InvalidQuery("Supply a coordinate list and a named challenge.")
    pins = query["pins"]
    if not isinstance(pins, list) or any(not isinstance(name, str) for name in pins):
        raise InvalidQuery("Pins must be a list of reading names.")
    if len(set(pins)) != len(pins):
        raise InvalidQuery("Each pin may be selected only once.")
    return query["point"], sorted(pins), query["challenge"]


def pin_subsets(pins):
    for size in range(len(pins) + 1):
        for released in itertools.combinations(pins, size):
            yield list(released), [name for name in pins if name not in released]


def minimal_releases(cases):
    rank = {"forced": 0, "component": 1, "movable": 2}
    result = {}
    for verdict in ("component", "movable"):
        minimal = []
        for case in cases:
            if rank[case["certificate"]["verdict"]] >= rank[verdict]:
                if not any(set(smaller).issubset(case["released"]) for smaller in minimal):
                    minimal.append(case["released"])
        result[verdict] = minimal
    return result


def release_certificate(source, query):
    point, pins, challenge = query_fields(query)
    compiled = compile_source(source)
    cases = []
    for released, retained in pin_subsets(pins):
        cert = solve_compiled(compiled, point, retained, challenge)
        cases.append({"released": released, "certificate": cert})
    return {"format": "pinned-releases/1", "query": query, "cases": cases,
            "minimal_releases_to_at_least": minimal_releases(cases)}


def verify(source, result, original=None):
    if original is not None:
        query_fields(original)
    if result.get("format") != "pinned-releases/1":
        query_fields(result.get("query"))
        return check(source, result, original)
    point, pins, challenge = query_fields(result["query"])
    if original is not None:
        opoint, opins, ochallenge = query_fields(original)
        _require(mequal(vector(point), vector(opoint)) and pins == opins and challenge == ochallenge,
                 "The release collection belongs to another query.")
    cases = result["cases"]
    _require(len(cases) == 2**len(pins), "The release collection is incomplete.")
    for case, (released, retained) in zip(cases, pin_subsets(pins)):
        _require(case["released"] == released, "Wrong release selection.")
        check(source, case["certificate"], {"point": point, "pins": retained, "challenge": challenge})
    _require(result["minimal_releases_to_at_least"] == minimal_releases(cases),
             "The claimed minimal release sets disagree with the verified cases.")
    return True


def read(path):
    def fields(pairs):
        record = {}
        for key, value in pairs:
            if key in record:
                raise ValueError("Duplicate JSON field: " + key)
            record[key] = value
        return record
    return json.loads(Path(path).read_text(), object_pairs_hook=fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("solve", "releases"):
        sub = commands.add_parser(name)
        sub.add_argument("source")
        sub.add_argument("query")
        sub.add_argument("output")
        sub.add_argument("--html", help="Write an offline figure for this specimen.")
    sub = commands.add_parser("check")
    sub.add_argument("source")
    sub.add_argument("certificate")
    sub.add_argument("--query", help="Verify that the artifact answers this particular query.")
    args = parser.parse_args()
    try:
        source = read(args.source)
        query = read(args.query) if args.query else None
        if args.command == "check":
            verify(source, read(args.certificate), query)
            print("Verified against source.")
            return 0
        point, pins, challenge = query_fields(query)
        if args.command == "solve":
            result = solve(source, point, pins, challenge)
        else:
            result = release_certificate(source, query)
        verify(source, result, query)
        if args.html:
            from figure import render
            Path(args.html).write_text(render(source, result))
        Path(args.output).write_text(json.dumps(result, indent=2) + "\n")
        print(result.get("verdict") or f"Verified {len(result['cases'])} pin selections.")
        return 0
    except Unsupported as exc:
        if args.command == "check":
            parser.exit(2, f"Unsupported: {exc}\n")
        Path(args.output).write_text(json.dumps({"status": "unsupported", "reason": str(exc),
                                                 "query": query}, indent=2) + "\n")
        if args.html:
            Path(args.html).write_text(
                "<!doctype html><html lang='en'><meta charset='utf-8'>"
                "<title>Unsupported source</title><h1>Unsupported source</h1>"
                f"<p>{escape(str(exc))}</p></html>\n"
            )
        print(f"Unsupported: {exc}")
        return 0
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        parser.exit(2, f"Invalid {args.command} input: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
