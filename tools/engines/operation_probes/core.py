"""Exact finite rational algebra inputs, faithful actions, and source readback.

All coefficient arithmetic uses SymPy Rational; JSON numbers may
be integers or strings such as "-2/3".  Floating point coefficients are rejected.

The four entry formats accepted by compile_input are described in its docstring.
No numerical rank, tolerance, randomized search, or unsafe expression eval is
used.  A drawing can use the action matrices returned here, but equality means
equality in the source algebra, not equality on a preselected list of queries.
"""

from __future__ import annotations

import ast
import itertools
import keyword
from dataclasses import dataclass, field
from typing import Any, Iterable, Sequence

import sympy as S


def rational(x: Any) -> S.Rational:
    """Parse an exact rational, rejecting floating point and nonrational input."""
    if isinstance(x, (float, S.Float, bool)):
        raise ValueError("Use integers or rational strings, never floating point")
    try:
        q = S.Rational(x)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("A coefficient must be an integer or an exact rational string") from exc
    if not q.is_Rational:
        raise ValueError("A coefficient is not rational")
    return q


def column(xs: Iterable[Any], n: int | None = None) -> S.Matrix:
    result = S.Matrix([rational(x) for x in xs])
    if result.rows == 0:
        result = S.zeros(0, 1)
    if n is not None and result.shape != (n, 1):
        raise ValueError(f"Expected {n} source coefficients")
    return result


def matrix(xs: Any) -> S.Matrix:
    if isinstance(xs, S.MatrixBase):
        return xs.applyfunc(rational)
    if not isinstance(xs, (list, tuple)):
        raise ValueError("A matrix must be supplied as rows of exact rationals")
    if not xs:
        return S.zeros(0, 0)
    # SymPy sympifies string entries during Matrix construction.  Validate each
    # entry first so JSON coefficient strings can never invoke that expression
    # evaluator (even though the later rational check would reject its result).
    if all(not isinstance(row, (list, tuple)) for row in xs):
        return S.Matrix([rational(x) for x in xs])
    if any(not isinstance(row, (list, tuple)) for row in xs):
        raise ValueError("Matrix rows must all be lists")
    width = len(xs[0])
    if any(len(row) != width for row in xs):
        raise ValueError("Matrix rows must have equal lengths")
    entries = [rational(x) for row in xs for x in row]
    return S.Matrix(len(xs), width, entries)


def json_vector(v: Iterable[Any]) -> list[str]:
    return [str(rational(x)) for x in v]


def json_matrix(m: S.MatrixBase) -> list[list[str]]:
    return [json_vector(m.row(i)) for i in range(m.rows)]


def flatten(m: S.MatrixBase) -> S.Matrix:
    return S.Matrix(m.rows * m.cols, 1, list(m))


def coordinates(columns: S.MatrixBase, value: S.MatrixBase) -> S.Matrix:
    """Unique coordinates in linearly independent columns, with exact checking."""
    if columns.rows != value.rows or value.cols != 1:
        raise ValueError("Coordinate dimension mismatch")
    if columns.cols == 0:
        if value != S.zeros(value.rows, 1):
            raise ValueError("Value is outside the zero-dimensional span")
        return S.zeros(0, 1)
    solution, parameters = columns.gauss_jordan_solve(value)
    if parameters.rows:
        raise ValueError("Coordinate columns are linearly dependent")
    if columns * solution != value:
        raise ValueError("Value is outside the indicated span")
    return solution


def linear_combination(coefficients: Sequence[Any] | S.MatrixBase,
                       matrices: Sequence[S.MatrixBase], size: int | None = None) -> S.Matrix:
    if len(coefficients) != len(matrices):
        raise ValueError("Wrong number of coefficients")
    if matrices:
        rows, cols = matrices[0].shape
    elif size is not None:
        rows = cols = size
    else:
        rows = cols = 0
    answer = S.zeros(rows, cols)
    for a, m in zip(coefficients, matrices):
        if m.shape != (rows, cols):
            raise ValueError("Matrices have different sizes")
        answer += rational(a) * m
    return answer


def parse_polynomial(text: str | int, names: Sequence[str]) -> S.Expr:
    """A small, safe rational polynomial grammar: names, integers, +,-,*,/,**.

    Division is allowed only by a nonzero rational constant, and powers only by
    nonnegative integer constants.  No function calls or attribute access exist.
    """
    if any(not isinstance(x, str) or not x.isidentifier() or keyword.iskeyword(x) for x in names) or len(set(names)) != len(names):
        raise ValueError("Generator names must be distinct Python identifiers")
    symbols = dict(zip(names, S.symbols(" ".join(names), seq=True))) if names else {}

    def visit(node: ast.AST) -> S.Expr:
        if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
            return S.Integer(node.value)
        if isinstance(node, ast.Name) and node.id in symbols:
            return symbols[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = visit(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp):
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div) and b.is_Rational and b != 0:
                return a / b
            if isinstance(node.op, ast.Pow) and b.is_Integer and b >= 0:
                return a ** int(b)
        raise ValueError("Expression is outside the exact polynomial grammar")

    try:
        return S.expand(visit(ast.parse(str(text), mode="eval").body))
    except SyntaxError as exc:
        raise ValueError("Invalid polynomial expression") from exc


@dataclass
class Algebra:
    """A rational algebra in the supplied basis.

    table[i][j][k] is the coefficient of names[k] in names[i]*names[j].
    The identity is an arbitrary coordinate column; no distinguished basis
    vector is assumed.  source records exact conversions and original inputs.
    """

    names: list[str]
    table: list[list[list[Any]]]
    unit: Any = None
    source: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.names = list(self.names)
        if len(set(self.names)) != len(self.names):
            raise ValueError("Basis names must be distinct")
        n = self.n
        if len(self.table) != n or any(len(row) != n for row in self.table):
            raise ValueError("Multiplication table must have shape n by n by n")
        self.table = [[json_vector(column(v, n)) for v in row] for row in self.table]
        self.table = [[[rational(c) for c in v] for v in row] for row in self.table]
        if self.unit is None:
            regular = self.regular_action()
            columns = S.Matrix.hstack(*(flatten(m) for m in regular)) if regular else S.zeros(0, 0)
            try:
                self.unit = coordinates(columns, flatten(S.eye(n)))
            except ValueError as exc:
                raise ValueError("The multiplication table has no identity") from exc
        else:
            self.unit = column(self.unit, n)

    @property
    def n(self) -> int:
        return len(self.names)

    def basis(self, i: int) -> S.Matrix:
        if not 0 <= i < self.n:
            raise IndexError(i)
        return S.eye(self.n).col(i)

    def multiply(self, a: Iterable[Any], b: Iterable[Any]) -> S.Matrix:
        a, b = column(a, self.n), column(b, self.n)
        result = S.zeros(self.n, 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    if bj:
                        result += ai * bj * column(self.table[i][j], self.n)
        return result

    def regular_action(self) -> list[S.Matrix]:
        return [S.Matrix.hstack(*(column(self.table[i][j], self.n) for j in range(self.n)))
                for i in range(self.n)]

    def validate(self) -> None:
        """Check the complete finite input, not merely its chosen generators."""
        n = self.n
        regular = self.regular_action()
        for i in range(n):
            for j in range(n):
                if self.table[i][j] != self.table[j][i]:
                    raise ValueError(f"Noncommutative product at ({i},{j})")
        if linear_combination(self.unit, regular, n) != S.eye(n):
            raise ValueError("Supplied identity is not an identity")
        for i in range(n):
            for j in range(n):
                if regular[i] * regular[j] != linear_combination(self.table[i][j], regular, n):
                    raise ValueError(f"Nonassociative product at ({i},{j})")

    def to_dict(self, include_source: bool = True) -> dict[str, Any]:
        result = {"kind": "table", "basis": self.names,
                  "unit": json_vector(self.unit),
                  "table": [[json_vector(v) for v in row] for row in self.table]}
        if include_source:
            result["source"] = self.source
        return result

    def vector(self, expression: Any) -> S.Matrix:
        """Translate an expression in original generators to source coordinates."""
        if isinstance(expression, (list, tuple, S.MatrixBase)):
            return column(expression, self.n)
        kind = self.source.get("kind", "table")
        if kind == "polynomial":
            names = self.source["generators"]
            expr = parse_polynomial(expression, names)
            symbols = S.symbols(" ".join(names), seq=True)
            relations = [parse_polynomial(r, names) for r in self.source["relations"]]
            g = S.groebner(relations, *symbols, order="lex", domain=S.QQ)
            remainder = g.reduce(expr)[1]
            if self.n == 0:
                if remainder != 0:
                    raise ValueError("Incorrect zero-algebra reduction")
                return S.zeros(0, 1)
            coefficients = S.Poly(remainder, *symbols, domain=S.QQ).as_dict()
            exponents = [tuple(e) for e in self.source["standard_exponents"]]
            if any(e not in exponents for e in coefficients):
                raise ValueError("Remainder is outside the recorded quotient basis")
            return column([coefficients.get(e, 0) for e in exponents], self.n)
        if kind in ("operators", "response"):
            names = self.source["generator_names"]
            expr = parse_polynomial(expression, names)
            generators = [matrix(m) for m in self.source["generator_matrices"]]
            size = self.source["operator_size"]
            value = evaluate_operator_polynomial(expr, names, generators, size)
            action = [matrix(m) for m in self.source["original_action"]]
            basis_columns = S.Matrix.hstack(*(flatten(m) for m in action)) if action else S.zeros(size * size, 0)
            return coordinates(basis_columns, flatten(value))
        # For a multiplication table, b0,b1,... are unambiguous basis variables.
        names = [f"b{i}" for i in range(self.n)]
        expr = parse_polynomial(expression, names)
        return evaluate_algebra_polynomial(self, expr, names, [self.basis(i) for i in range(self.n)])

    def readback(self, coefficients: Iterable[Any]) -> str:
        coefficients = column(coefficients, self.n)
        reads = self.source.get("basis_readback", [f"b{i}" for i in range(self.n)])
        terms = [f"({c})*({word})" for c, word in zip(coefficients, reads) if c]
        return " + ".join(terms) if terms else "0"


def evaluate_operator_polynomial(expr: S.Expr, names: Sequence[str],
                                 generators: Sequence[S.MatrixBase], size: int) -> S.Matrix:
    if len(generators) != len(names):
        raise ValueError("Generator name/matrix mismatch")
    if not names:
        return rational(expr) * S.eye(size)
    symbols = S.symbols(" ".join(names), seq=True)
    polynomial = S.Poly(expr, *symbols, domain=S.QQ)
    result = S.zeros(size, size)
    for powers, coefficient in polynomial.terms():
        term = rational(coefficient) * S.eye(size)
        for generator, exponent in zip(generators, powers):
            term = term * (generator ** exponent)
        result += term
    return result


def evaluate_algebra_polynomial(algebra: Algebra, expr: S.Expr, names: Sequence[str],
                                generators: Sequence[S.MatrixBase]) -> S.Matrix:
    if not names:
        return rational(expr) * algebra.unit
    symbols = S.symbols(" ".join(names), seq=True)
    polynomial = S.Poly(expr, *symbols, domain=S.QQ)
    result = S.zeros(algebra.n, 1)
    for powers, coefficient in polynomial.terms():
        term = rational(coefficient) * algebra.unit
        for generator, exponent in zip(generators, powers):
            for _ in range(exponent):
                term = algebra.multiply(term, generator)
        result += term
    return result


def algebra_from_polynomial(names: Sequence[str], relations: Sequence[str]) -> Algebra:
    """Finite quotient conversion; fail explicitly if the ideal is not zero-dimensional."""
    names = list(names)
    if not names:
        # A polynomial algebra in no variables is either Q or the zero algebra.
        parsed = [parse_polynomial(r, []) for r in relations]
        if any(r != 0 for r in parsed):
            return Algebra([], [], [], {"kind": "table", "basis_readback": []})
        return Algebra(["1"], [[[1]]], [1], {"kind": "table", "basis_readback": ["1"]})
    symbols = S.symbols(" ".join(names), seq=True)
    parsed = [parse_polynomial(r, names) for r in relations]
    groebner = S.groebner(parsed, *symbols, order="lex", domain=S.QQ)
    source = {"kind": "polynomial", "generators": names, "relations": list(relations),
              "groebner_basis": [str(p.as_expr()) for p in groebner.polys]}
    if any(p.as_expr() == 1 for p in groebner.polys):
        source.update(standard_exponents=[], basis_readback=[])
        return Algebra([], [], [], source)
    if not groebner.is_zero_dimensional:
        raise ValueError("Polynomial quotient is not finite-dimensional")
    leading = [p.LM(order=groebner.order).exponents for p in groebner.polys]
    bounds = []
    for i in range(len(names)):
        powers = [a[i] for a in leading if a[i] > 0 and all(a[j] == 0 for j in range(len(names)) if j != i)]
        if not powers:
            raise ValueError("Missing pure leading power in a zero-dimensional ideal")
        bounds.append(min(powers))
    standard = [e for e in itertools.product(*(range(b) for b in bounds))
                if not any(all(ei >= ai for ei, ai in zip(e, a)) for a in leading)]
    standard.sort(key=lambda e: (sum(e), tuple(-x for x in e)))
    monomials = [S.prod(x ** e for x, e in zip(symbols, exponent)) for exponent in standard]

    def reduce_vector(expr: S.Expr) -> list[S.Rational]:
        coeffs = S.Poly(groebner.reduce(expr)[1], *symbols, domain=S.QQ).as_dict()
        if any(e not in standard for e in coeffs):
            raise ValueError("Groebner normal form outside standard monomials")
        return [rational(coeffs.get(e, 0)) for e in standard]

    source.update(standard_exponents=[list(e) for e in standard], basis_readback=[str(m) for m in monomials])
    table = [[reduce_vector(a * b) for b in monomials] for a in monomials]
    algebra = Algebra([str(m) for m in monomials], table, reduce_vector(S.Integer(1)), source)
    algebra.validate()
    return algebra


def algebra_from_operators(generators: Sequence[Any], names: Sequence[str] | None = None,
                           size: int | None = None) -> Algebra:
    """Compute the unital algebra generated by commuting rational matrices.

    The search is finite: independent flattened matrices are added until closure,
    and at most size**2 matrices can be added.  Basis words provide readback.
    """
    generators = [matrix(g) for g in generators]
    if names is None:
        names = [f"g{i}" for i in range(len(generators))]
    names = list(names)
    parse_polynomial(0, names)  # Validate identifiers, even for zero generators.
    if len(names) != len(generators):
        raise ValueError("Wrong number of generator names")
    if size is not None and (type(size) is not int or size < 0):
        raise ValueError("Operator size must be a nonnegative integer")
    if generators:
        if size is not None and size != generators[0].rows:
            raise ValueError("Supplied size disagrees with operator matrices")
        size = generators[0].rows
    if size is None:
        raise ValueError("Specify operator size when no generators are supplied")
    if any(g.shape != (size, size) for g in generators):
        raise ValueError("Generators must be square matrices of the same size")
    if any(a * b != b * a for a in generators for b in generators):
        raise ValueError("Operator generators do not commute")
    basis: list[S.Matrix] = []
    words: list[S.Expr] = []
    columns = S.zeros(size * size, 0)

    def add(m: S.Matrix, word: S.Expr) -> bool:
        nonlocal columns
        candidate = columns.row_join(flatten(m))
        if candidate.rank() > columns.cols:
            columns = candidate
            basis.append(m)
            words.append(S.expand(word))
            return True
        return False

    add(S.eye(size), S.Integer(1))
    symbols = S.symbols(" ".join(names), seq=True) if names else []
    cursor = 0
    while cursor < len(basis):
        current, word = basis[cursor], words[cursor]
        for symbol, generator in zip(symbols, generators):
            add(current * generator, word * symbol)
        cursor += 1
    table = [[list(coordinates(columns, flatten(a * b))) for b in basis] for a in basis]
    source = {"kind": "operators", "generator_names": names,
              "generator_matrices": [json_matrix(g) for g in generators],
              "operator_size": size, "basis_readback": [str(w) for w in words],
              "original_action": [json_matrix(m) for m in basis],
              "generator_coordinates": [json_vector(coordinates(columns, flatten(g))) for g in generators]}
    algebra = Algebra([str(w) for w in words], table, coordinates(columns, flatten(S.eye(size))), source)
    algebra.validate()
    return algebra


def response_shift_matrix(p: int, q: int, mixed_basis: Sequence[S.MatrixBase],
                          h: Sequence[Any], k: Sequence[Any]) -> S.Matrix:
    """The exact matrix of f(s+h,t+k)-f(s,t), including h^T M k."""
    h, k = column(h, p), column(k, q)
    size = 1 + p + q + len(mixed_basis)
    delta = S.zeros(size, size)
    for i in range(p):
        delta[0, 1 + i] = h[i]
    for j in range(q):
        delta[0, 1 + p + j] = k[j]
    for ell, m in enumerate(mixed_basis):
        if m.shape != (p, q):
            raise ValueError("Mixed response matrix has the wrong shape")
        index = 1 + p + q + ell
        delta[0, index] = (h.T * m * k)[0]
        mk, mth = m * k, m.T * h
        for i in range(p):
            delta[1 + i, index] = mk[i]
        for j in range(q):
            delta[1 + p + j, index] = mth[j]
    return delta


def algebra_from_responses(p: int, q: int, mixed_basis: Sequence[Any] | None = None,
                           settings: Sequence[dict[str, Any]] | None = None) -> Algebra:
    """Generate the operator algebra on the entire permitted response space.

    All constant and linear terms are permitted.  mixed_basis spans the permitted
    coefficient matrices; omitted means all matrices.  Dependent spanning lists
    are reduced to an independent list with the same exact span.  Omitted
    settings means each separate unit change in s and t is available.
    """
    if type(p) is not int or type(q) is not int or p < 0 or q < 0:
        raise ValueError("p,q must be nonnegative integers")
    if mixed_basis is None:
        mixed_basis = [S.eye(p).col(i) * S.eye(q).col(j).T for i in range(p) for j in range(q)]
    candidates = [matrix(m) for m in mixed_basis]
    if any(m.shape != (p, q) for m in candidates):
        raise ValueError("Mixed response matrix shape mismatch")
    span = S.zeros(p * q, 0)
    mixed: list[S.Matrix] = []
    for m in candidates:
        new = span.row_join(flatten(m))
        if new.rank() > span.cols:
            span = new
            mixed.append(m)
    if settings is None:
        settings = ([{"name": f"x{i+1}", "h": list(S.eye(p).col(i)), "k": [0] * q} for i in range(p)]
                    + [{"name": f"y{j+1}", "h": [0] * p, "k": list(S.eye(q).col(j))} for j in range(q)])
    for setting in settings:
        if not isinstance(setting, dict) or set(setting) - {"name", "h", "k"}:
            raise ValueError("Each response change must specify h, k and optionally its name")
    names = [setting.get("name", f"d{i}") for i, setting in enumerate(settings)]
    normalized = [{"name": name, "h": json_vector(column(setting["h"], p)),
                   "k": json_vector(column(setting["k"], q))}
                  for name, setting in zip(names, settings)]
    operators = [response_shift_matrix(p, q, mixed, s["h"], s["k"]) for s in normalized]
    size = 1 + p + q + len(mixed)
    algebra = algebra_from_operators(operators, names, size)
    s_names = [f"s{i+1}" for i in range(p)]
    t_names = [f"t{j+1}" for j in range(q)]
    ss = S.symbols(" ".join(s_names), seq=True) if s_names else []
    ts = S.symbols(" ".join(t_names), seq=True) if t_names else []
    polynomials = [S.Integer(1), *ss, *ts,
                   *(S.expand(sum(m[i, j] * ss[i] * ts[j] for i in range(p) for j in range(q))) for m in mixed)]
    algebra.source.update(kind="response", p=p, q=q, settings=normalized,
                          mixed_basis=[json_matrix(m) for m in mixed],
                          response_basis=[str(f) for f in polynomials],
                          response_coordinate_order=["a", *[f"b{i+1}" for i in range(p)],
                                                     *[f"c{j+1}" for j in range(q)],
                                                     *[f"mixed{i+1}" for i in range(len(mixed))]])
    return algebra


def compile_input(spec: dict[str, Any]) -> Algebra:
    """Compile one of four complete JSON source formats.

    table: {kind,basis:[names],unit:[rationals],table:[[[rationals]]]}.
      unit may be omitted and is then recovered by exact linear algebra.
      Table variables are b0,b1,... in the supplied basis order.
    polynomial: {kind,generators:[identifiers],relations:[polynomial strings]}.
    operators: {kind,generators:[rational square matrices],names:[identifiers]}.
      size is needed only for an empty list of operator generators.
    response: {kind,p,q,mixed_basis:[p-by-q matrices],settings:[{name,h,k}]}.
      mixed_basis and settings are optional with the defaults documented above.
    """
    if not isinstance(spec, dict):
        raise ValueError("A source must be a JSON object")
    kind = spec.get("kind")
    fields = {
        "table": {"basis", "unit", "table"},
        "multiplication_table": {"basis", "unit", "table"},
        "response": {"p", "q", "mixed_basis", "settings"},
        "operators": {"generators", "names", "size"},
        "polynomial": {"generators", "relations"},
    }
    if kind not in fields:
        raise ValueError(f"Unknown input kind: {kind}")
    unknown = set(spec) - fields[kind] - {"kind"}
    if unknown:
        raise ValueError(f"Unsupported {kind} fields: {', '.join(sorted(unknown))}")
    if kind in ("table", "multiplication_table"):
        # Metadata supplied with a table is not evidence of an independently
        # specified polynomial or operator presentation.  Its only expressions
        # are b0,b1,... in the explicitly supplied basis.
        algebra = Algebra(spec["basis"], spec["table"], spec.get("unit"), {"kind": "table"})
        algebra.validate()
        return algebra
    if kind == "polynomial":
        return algebra_from_polynomial(spec["generators"], spec["relations"])
    if kind == "operators":
        return algebra_from_operators(spec["generators"], spec.get("names"), spec.get("size"))
    if kind == "response":
        return algebra_from_responses(spec["p"], spec["q"], spec.get("mixed_basis"), spec.get("settings"))
    raise ValueError(f"Unknown input kind: {kind}")


def action_certificate(algebra: Algebra, matrices: Sequence[Any], label: str = "exact action") -> dict[str, Any]:
    matrices = [matrix(m) for m in matrices]
    certificate = {"format": "operation-probes-action-v1",
                   "source_dimension": algebra.n,
                   "action_dimension": matrices[0].rows if matrices else 0,
                   "basis_matrices": [json_matrix(m) for m in matrices], "label": label}
    check_action(algebra, certificate)
    return certificate


def check_action(algebra: Algebra, certificate: dict[str, Any]) -> dict[str, Any]:
    """Verify source laws, every basis product, identity, and injectivity.

    The checker does not trust a producer's multiplication claims, rank claims,
    selected query outputs, labels, or chosen basis of probes.
    """
    algebra.validate()
    if certificate.get("format") != "operation-probes-action-v1":
        raise ValueError("Unknown certificate format")
    if certificate.get("source_dimension") != algebra.n:
        raise ValueError("Wrong source dimension")
    matrices = [matrix(m) for m in certificate["basis_matrices"]]
    dimension = certificate["action_dimension"]
    if not isinstance(dimension, int) or dimension < 0:
        raise ValueError("Invalid action dimension")
    if len(matrices) != algebra.n or any(m.shape != (dimension, dimension) for m in matrices):
        raise ValueError("Wrong shape of source basis matrices")
    if linear_combination(algebra.unit, matrices, dimension) != S.eye(dimension):
        raise ValueError("The action does not preserve identity")
    for i in range(algebra.n):
        for j in range(algebra.n):
            expected = linear_combination(algebra.table[i][j], matrices, dimension)
            if matrices[i] * matrices[j] != expected:
                raise ValueError(f"Action does not preserve source product ({i},{j})")
    columns = S.Matrix.hstack(*(flatten(m) for m in matrices)) if matrices else S.zeros(dimension * dimension, 0)
    rank = columns.rank()
    if rank != algebra.n:
        raise ValueError("Action loses a nonzero source operation")
    return {"valid": True, "source_dimension": algebra.n, "action_dimension": dimension,
            "rank": rank, "basis_products_checked": algebra.n * algebra.n,
            "nonzero_basis_coefficients": sum(sum(c != 0 for c in m) for m in matrices)}


def difference_witness(algebra: Algebra, matrices: Sequence[Any], a: Any, b: Any = None) -> dict[str, Any]:
    """Choose a rational basis probe and coordinate after an arbitrary query.

    Equality returns its zero source coordinate certificate.  Inequality returns
    a source difference, a probe, its complete response, and a differing output
    coordinate.  A faithful action must be checked before this function is used.
    """
    matrices = [matrix(m) for m in matrices]
    a = algebra.vector(a)
    b = S.zeros(algebra.n, 1) if b is None else algebra.vector(b)
    difference = a - b
    dimension = matrices[0].rows if matrices else 0
    action = linear_combination(difference, matrices, dimension)
    base = {"source_difference": json_vector(difference), "source_readback": algebra.readback(difference),
            "equal": difference == S.zeros(algebra.n, 1)}
    if base["equal"]:
        if action != S.zeros(dimension, dimension):
            raise ValueError("Zero source difference has a nonzero supplied action")
        return base
    for j in range(dimension):
        for i in range(dimension):
            if action[i, j] != 0:
                return {**base, "probe_index": j, "probe": json_vector(S.eye(dimension).col(j)),
                        "response": json_vector(action.col(j)), "output_index": i,
                        "value": str(action[i, j])}
    raise ValueError("Nonzero source operation is invisible in the supplied action")


def response_witness(algebra: Algebra, a: Any, b: Any = None) -> dict[str, Any]:
    """Return an actual permitted polynomial and rational setting separating a,b."""
    if algebra.source.get("kind") != "response":
        raise ValueError("A permitted response witness needs a response-family input")
    action = [matrix(m) for m in algebra.source["original_action"]]
    result = difference_witness(algebra, action, a, b)
    if result["equal"]:
        return result
    p, q = algebra.source["p"], algebra.source["q"]
    response = column(result["response"])
    mixed = [matrix(m) for m in algebra.source["mixed_basis"]]

    def value(s: S.Matrix, t: S.Matrix) -> S.Rational:
        return S.expand(response[0] + sum(response[1+i] * s[i] for i in range(p))
                        + sum(response[1+p+j] * t[j] for j in range(q))
                        + sum(response[1+p+q+l] * (s.T*m*t)[0] for l, m in enumerate(mixed)))

    # These (p+1)(q+1) settings determine every permitted bilinear response.
    ss = [S.zeros(p, 1)] + [S.eye(p).col(i) for i in range(p)]
    ts = [S.zeros(q, 1)] + [S.eye(q).col(j) for j in range(q)]
    for s in ss:
        for t in ts:
            observed = value(s, t)
            if observed != 0:
                j = result["probe_index"]
                return {**result, "legal_test_response": algebra.source["response_basis"][j],
                        "response_coefficients": json_vector(S.eye(len(response)).col(j)),
                        "setting_s": json_vector(s), "setting_t": json_vector(t),
                        "observed_difference": str(observed)}
    raise ValueError("Nonzero bilinear response vanished on its determining grid")


def check_difference_witness(algebra: Algebra, certificate: dict[str, Any],
                             a: Any, b: Any, witness: dict[str, Any]) -> bool:
    """Recompute a query certificate; accept any valid supplied basis probe."""
    check_action(algebra, certificate)
    difference = algebra.vector(a) - algebra.vector(b)
    if json_vector(difference) != witness.get("source_difference"):
        raise ValueError("Incorrect source-coordinate difference")
    zero = difference == S.zeros(algebra.n, 1)
    if witness.get("equal") != zero:
        raise ValueError("Incorrect equality claim")
    if zero:
        return True
    matrices = [matrix(m) for m in certificate["basis_matrices"]]
    value = linear_combination(difference, matrices)
    i, j = witness["output_index"], witness["probe_index"]
    if not (0 <= i < value.rows and 0 <= j < value.cols):
        raise ValueError("Probe index outside the action")
    if witness.get("probe") != json_vector(S.eye(value.cols).col(j)):
        raise ValueError("Incorrect basis probe")
    if witness.get("response") != json_vector(value.col(j)) or value[i, j] == 0:
        raise ValueError("Probe fails to distinguish the query")
    if rational(witness["value"]) != value[i, j]:
        raise ValueError("Incorrect observed difference")
    return True


def check_response_witness(algebra: Algebra, a: Any, b: Any,
                           witness: dict[str, Any]) -> bool:
    """Independently verify a legal response and its exact observed difference.

    Rebuild finite changes from the supplied response subspace and settings;
    evaluate the recorded source words on those changes; verify their complete
    faithful action.  The response need not be a basis response, but its supplied
    coefficient vector must express it in the permitted response space.
    """
    source = algebra.source
    if source.get("kind") != "response":
        raise ValueError("Response certificate requires a response-family source")
    p, q = source["p"], source["q"]
    mixed = [matrix(m) for m in source["mixed_basis"]]
    size = 1 + p + q + len(mixed)
    settings = source["settings"]
    rebuilt = algebra_from_responses(p, q, mixed, settings)
    if rebuilt.to_dict() != algebra.to_dict():
        raise ValueError("Response source does not agree with the supplied source algebra")
    action = [matrix(m) for m in rebuilt.source["original_action"]]
    # This verifies all source identities, rather than assuming the stored action.
    action_certificate(algebra, action, "independently rebuilt response action")
    difference = rebuilt.vector(a) - rebuilt.vector(b)
    if witness.get("source_difference") != json_vector(difference):
        raise ValueError("Incorrect source difference in response certificate")
    zero = difference == S.zeros(algebra.n, 1)
    if witness.get("equal") != zero:
        raise ValueError("Incorrect equality claim in response certificate")
    if zero:
        return True
    coefficients = column(witness["response_coefficients"], size)
    response = linear_combination(difference, action, size) * coefficients
    s, t = column(witness["setting_s"], p), column(witness["setting_t"], q)
    value = (response[0] + sum(response[1+i] * s[i] for i in range(p))
             + sum(response[1+p+j] * t[j] for j in range(q))
             + sum(response[1+p+q+l] * (s.T*m*t)[0] for l, m in enumerate(mixed)))
    if value == 0 or value != rational(witness["observed_difference"]):
        raise ValueError("The legal response fails to witness the claimed difference")
    response_names = [f"s{i+1}" for i in range(p)] + [f"t{j+1}" for j in range(q)]
    polynomials = [parse_polynomial(f, response_names) for f in rebuilt.source["response_basis"]]
    actual = S.expand(sum(c*f for c, f in zip(coefficients, polynomials)))
    if parse_polynomial(witness["legal_test_response"], response_names) != actual:
        raise ValueError("The displayed response differs from its legal coefficient vector")
    return True
