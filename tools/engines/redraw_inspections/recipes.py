"""Exact synthesis and mathematical checking of aggregate measurements after native controls."""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from typing import Any, Mapping, Sequence


Number = int | str | Fraction
Vector = list[Fraction]
Matrix = list[Vector]
SPEC_FORMAT = "redraw-inspections.recipe/1"
CERT_FORMAT = "redraw-inspections.certificate/1"


class ValidationError(ValueError):
    """A specification or certificate violates the documented contract."""


def _fraction(value: Any, context: str = "number") -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, str, Fraction)):
        raise ValidationError(f"{context}: expected an integer or exact fraction string")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValidationError(f"{context}: invalid rational {value!r}") from exc


def _sequence(value: Any, context: str) -> list[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ValidationError(f"{context}: expected an array")
    return list(value)


def _vector(values: Sequence[Number], length: int | None = None,
            context: str = "vector") -> Vector:
    result = [_fraction(v, f"{context}[{i}]")
              for i, v in enumerate(_sequence(values, context))]
    if length is not None and len(result) != length:
        raise ValidationError(f"{context}: expected length {length}, got {len(result)}")
    return result


def _matrix(values: Sequence[Sequence[Number]], ncols: int | None = None,
            context: str = "matrix") -> Matrix:
    rows = _sequence(values, context)
    if ncols is not None and (isinstance(ncols, bool) or not isinstance(ncols, int)
                              or ncols < 0):
        raise ValidationError("matrix column count must be a nonnegative integer")
    if ncols is None:
        ncols = len(_sequence(rows[0], f"{context}[0]")) if rows else 0
    return [_vector(row, ncols, f"{context}[{i}]") for i, row in enumerate(rows)]


def rref(A: Sequence[Sequence[Number]], ncols: int | None = None
         ) -> tuple[Matrix, tuple[int, ...]]:
    """Return the reduced row echelon form of A and its pivot columns."""
    out = _matrix(A, ncols)
    width = len(out[0]) if out else (ncols or 0)
    pivots: list[int] = []
    next_row = 0
    for col in range(width):
        pivot = next((i for i in range(next_row, len(out)) if out[i][col]), None)
        if pivot is None:
            continue
        out[next_row], out[pivot] = out[pivot], out[next_row]
        divisor = out[next_row][col]
        out[next_row] = [x / divisor for x in out[next_row]]
        for i in range(len(out)):
            if i != next_row and out[i][col]:
                multiple = out[i][col]
                out[i] = [x - multiple * y for x, y in zip(out[i], out[next_row])]
        pivots.append(col)
        next_row += 1
        if next_row == len(out):
            break
    return out, tuple(pivots)


def rank(A: Sequence[Sequence[Number]], ncols: int | None = None) -> int:
    """Return the rational rank of A."""
    return len(rref(A, ncols)[1])


def nullspace(A: Sequence[Sequence[Number]], ncols: int | None = None) -> list[Vector]:
    """Return a rational basis of {x : A*x=0}; [] means a zero-dimensional kernel."""
    reduced, pivots = rref(A, ncols)
    width = len(reduced[0]) if reduced else (ncols or 0)
    result: list[Vector] = []
    for free in range(width):
        if free in pivots:
            continue
        v = [Fraction(0) for _ in range(width)]
        v[free] = Fraction(1)
        for row, pivot in enumerate(pivots):
            v[pivot] = -reduced[row][free]
        result.append(v)
    return result


def solve(A: Sequence[Sequence[Number]], b: Sequence[Number],
          nvars: int | None = None) -> Vector | None:
    """Solve A*x=b exactly, choosing all free variables zero; return None if inconsistent."""
    rows = _matrix(A, nvars)
    width = len(rows[0]) if rows else (nvars or 0)
    rhs = _vector(b, len(rows), "right hand side")
    augmented = [row + [value] for row, value in zip(rows, rhs)]
    reduced, _ = rref(augmented, width + 1)
    if any(not any(row[:width]) and row[width] for row in reduced):
        return None
    solution = [Fraction(0) for _ in range(width)]
    for row in reduced:
        pivot = next((j for j in range(width) if row[j]), None)
        if pivot is not None:
            solution[pivot] = row[width]
    return solution


def dot(a: Sequence[Number], b: Sequence[Number]) -> Fraction:
    left = _vector(a)
    right = _vector(b, len(left))
    return sum((x * y for x, y in zip(left, right)), Fraction(0))


def matvec(A: Sequence[Sequence[Number]], x: Sequence[Number]) -> Vector:
    vector = _vector(x)
    matrix = _matrix(A, len(vector))
    return [dot(row, vector) for row in matrix]


def transpose(A: Sequence[Sequence[Number]], ncols: int | None = None) -> Matrix:
    matrix = _matrix(A, ncols)
    width = len(matrix[0]) if matrix else (ncols or 0)
    return [[row[j] for row in matrix] for j in range(width)]


def row_times_matrix(row: Sequence[Number], A: Sequence[Sequence[Number]]) -> Vector:
    vector = _vector(row)
    matrix = _matrix(A)
    if len(vector) != len(matrix):
        raise ValidationError("row-times-matrix dimension mismatch")
    return [dot(vector, col) for col in transpose(matrix)]


def _linear_combination(coefficients: Sequence[Number], rows: Matrix,
                        width: int) -> Vector:
    weights = _vector(coefficients, len(rows), "linear coefficients")
    return [sum((weight * row[j] for weight, row in zip(weights, rows)), Fraction(0))
            for j in range(width)]


def _names(value: Any, context: str, allow_empty: bool = False) -> list[str]:
    names = _sequence(value, context)
    if any(not isinstance(name, str) or not name for name in names):
        raise ValidationError(f"{context}: names must be nonempty strings")
    if len(set(names)) != len(names):
        raise ValidationError(f"{context}: duplicate names")
    if not names and not allow_empty:
        raise ValidationError(f"{context}: at least one name is required")
    return names


def _header(spec: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    if not isinstance(spec, Mapping):
        raise ValidationError("specification must be a JSON object")
    if spec.get("format", SPEC_FORMAT) != SPEC_FORMAT:
        raise ValidationError(f"specification format must be {SPEC_FORMAT!r}")
    if spec.get("domain") != "nonnegative_rational":
        raise ValidationError("this synthesizer requires domain='nonnegative_rational'")
    return _names(spec.get("kinds"), "kinds"), _names(spec.get("pigments"), "pigments")


def _recipes(value: Any, kinds: list[str], context: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping) or set(value) != set(kinds):
        raise ValidationError(f"{context}: specify one complete recipe for each native kind")
    return value


def compile_emissions(spec: Mapping[str, Any]) -> Matrix:
    """Sum finite emission recipes; B[p,i] is pigment-p length per unit of native kind i."""
    kinds, pigments = _header(spec)
    recipes = _recipes(spec.get("emissions"), kinds, "emissions")
    pigment_index = {name: i for i, name in enumerate(pigments)}
    B = [[Fraction(0) for _ in kinds] for _ in pigments]
    for i, kind in enumerate(kinds):
        for j, fragment in enumerate(_sequence(recipes[kind], f"emissions[{kind!r}]")):
            if not isinstance(fragment, Mapping) or set(fragment) != {"pigment", "length"}:
                raise ValidationError("each emission must have exactly pigment and length fields")
            pigment = fragment["pigment"]
            if pigment not in pigment_index:
                raise ValidationError(f"unknown emission pigment {pigment!r}")
            length = _fraction(fragment["length"], f"emissions[{kind!r}][{j}].length")
            if length <= 0:
                raise ValidationError("emitted fragments must have positive length; use [] for no emission")
            B[pigment_index[pigment]][i] += length
    return B


def compile_controls(spec: Mapping[str, Any]) -> dict[str, Matrix]:
    """Compile native recipes: T[i,j] is output kind-i quantity per unit of input kind j."""
    kinds, _ = _header(spec)
    raw = spec.get("controls", {})
    if not isinstance(raw, Mapping):
        raise ValidationError("controls must be an object")
    kind_index = {name: i for i, name in enumerate(kinds)}
    controls: dict[str, Matrix] = {}
    for name, supplied in raw.items():
        if not isinstance(name, str) or not name:
            raise ValidationError("control names must be nonempty strings")
        recipes = _recipes(supplied, kinds, f"control {name!r}")
        T = [[Fraction(0) for _ in kinds] for _ in kinds]
        for j, kind in enumerate(kinds):
            for k, output in enumerate(_sequence(recipes[kind], f"control {name!r}, kind {kind!r}")):
                if not isinstance(output, Mapping) or set(output) != {"kind", "quantity"}:
                    raise ValidationError("each control output must have exactly kind and quantity fields")
                output_kind = output["kind"]
                if output_kind not in kind_index:
                    raise ValidationError(f"unknown output kind {output_kind!r}")
                quantity = _fraction(output["quantity"], f"control {name!r}, {kind!r}, output {k}")
                if quantity < 0:
                    raise ValidationError("native control quantities must be nonnegative")
                T[kind_index[output_kind]][j] += quantity
        controls[name] = T
    return controls


def _task(spec: Mapping[str, Any], kinds: list[str]) -> Vector:
    task = spec.get("task")
    if not isinstance(task, Mapping) or not set(task).issubset(kinds):
        raise ValidationError("task must map native kind names to exact rational coefficients")
    return [_fraction(task.get(kind, 0), f"task[{kind!r}]") for kind in kinds]


def _serialized(value: Any) -> Any:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, list):
        return [_serialized(item) for item in value]
    if isinstance(value, tuple):
        return [_serialized(item) for item in value]
    if isinstance(value, dict):
        return {key: _serialized(item) for key, item in value.items()}
    return value


def _in_span(rows: Matrix, row: Vector, n: int) -> bool:
    return solve(transpose(rows, n), row, len(rows)) is not None


def _word_row(B: Matrix, controls: Mapping[str, Matrix], pigments: list[str],
              pigment: Any, word: Any) -> Vector:
    if pigment not in pigments:
        raise ValidationError(f"unknown measured pigment {pigment!r}")
    actions = _sequence(word, "experiment word")
    if any(not isinstance(action, str) or action not in controls for action in actions):
        raise ValidationError("experiment word uses an unknown control")
    row = list(B[pigments.index(pigment)])
    for action in reversed(actions):
        row = row_times_matrix(row, controls[action])
    return row


def synthesize(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Construct a finite observable-row basis, a decoder, or two indistinguishable native sources.

    If a row for word w is multiplied on the right by T_u, its executable word
    is u followed by w.  Every accepted row is independent, so at most n rows
    enter the queue.  Queue exhaustion certifies closure under all controls.
    """
    kinds, pigments = _header(spec)
    B = compile_emissions(spec)
    controls = compile_controls(spec)
    q = _task(spec, kinds)
    n = len(kinds)
    rows: Matrix = []
    records: list[dict[str, Any]] = []
    queue: deque[int] = deque()
    echelon: list[tuple[int, Vector]] = []

    def offer(row: Vector, pigment: str, word: list[str]) -> None:
        # A maintained echelon basis reduces each candidate in O(n^2)
        # rational operations.  The checker deliberately uses independent
        # linear-system solves instead of this incremental membership test.
        residual = list(row)
        for pivot, existing in echelon:
            coefficient = residual[pivot]
            if coefficient:
                residual = [x - coefficient * y for x, y in zip(residual, existing)]
        pivot = next((j for j, value in enumerate(residual) if value), None)
        if pivot is None:
            return
        divisor = residual[pivot]
        residual = [value / divisor for value in residual]
        insertion = next((j for j, (old_pivot, _) in enumerate(echelon) if old_pivot > pivot),
                         len(echelon))
        echelon.insert(insertion, (pivot, residual))
        rows.append(list(row))
        records.append({"row": list(row), "pigment": pigment, "word": word})
        queue.append(len(rows) - 1)

    for pigment, row in zip(pigments, B):
        offer(row, pigment, [])
    while queue:
        i = queue.popleft()
        for action, T in controls.items():
            offer(row_times_matrix(rows[i], T), records[i]["pigment"],
                  [action] + records[i]["word"])

    certificate: dict[str, Any] = {
        "format": CERT_FORMAT,
        "domain": "nonnegative_rational",
        "kinds": kinds,
        "pigments": pigments,
        "control_names": list(controls),
        "emission_matrix": B,
        "control_matrices": controls,
        "task": q,
        "basis": records,
        "rank": len(rows),
        "preparation": {
            "candidate_rows": len(B) + len(rows) * len(controls),
            "accepted_rows": len(rows),
            "maximum_word_length": max((len(record["word"]) for record in records), default=0),
        },
    }
    coefficients = solve(transpose(rows, n), q, len(rows))
    if coefficients is not None:
        certificate.update({"outcome": "recoverable", "coefficients": coefficients})
    else:
        h = solve(rows + [q], [Fraction(0)] * len(rows) + [Fraction(1)], n)
        if h is None:
            raise AssertionError("row-space separation failed despite exact rational arithmetic")
        positive = [max(value, Fraction(0)) for value in h]
        negative = [max(-value, Fraction(0)) for value in h]
        certificate.update({
            "outcome": "ambiguous",
            "null_direction": h,
            "witnesses": {
                "left": positive,
                "right": negative,
                "left_task": dot(q, positive),
                "right_task": dot(q, negative),
                "task_difference": Fraction(1),
            },
        })
    return _serialized(certificate)


def check_certificate(spec: Mapping[str, Any], certificate: Mapping[str, Any]) -> dict[str, Any]:
    """Check algebraic obligations independently, without calling synthesize.

    The checker validates each experiment row from the native recipes, initial
    row inclusion, and finite closure under every control.  Those checks prove
    that the certified span equals the span of all finite experiment words.
    The final obligation is either a decoder identity or a feasible pair with
    identical observations for every word and different target values.
    """
    kinds, pigments = _header(spec)
    B = compile_emissions(spec)
    controls = compile_controls(spec)
    q = _task(spec, kinds)
    n = len(kinds)
    if not isinstance(certificate, Mapping):
        raise ValidationError("certificate must be a JSON object")
    if certificate.get("format") != CERT_FORMAT:
        raise ValidationError("unknown certificate format")
    for field, expected in (("domain", "nonnegative_rational"), ("kinds", kinds),
                            ("pigments", pigments), ("control_names", list(controls))):
        if certificate.get(field) != expected:
            raise ValidationError(f"certificate {field} does not match this specification")
    if _matrix(certificate.get("emission_matrix"), n, "emission matrix") != B:
        raise ValidationError("certificate emission matrix disagrees with the recipes")
    supplied_controls = certificate.get("control_matrices")
    if not isinstance(supplied_controls, Mapping) or set(supplied_controls) != set(controls):
        raise ValidationError("certificate control matrices have different names")
    for action, T in controls.items():
        if _matrix(supplied_controls[action], n, f"control matrix {action!r}") != T:
            raise ValidationError(f"certificate matrix for {action!r} disagrees with its native recipe")
    if _vector(certificate.get("task"), n, "task") != q:
        raise ValidationError("certificate task disagrees with the native task")

    records = _sequence(certificate.get("basis"), "basis")
    if len(records) > n:
        raise ValidationError("more basis rows than native dimensions")
    rows: Matrix = []
    for i, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise ValidationError(f"basis record {i} is not an object")
        actual = _word_row(B, controls, pigments, record.get("pigment"), record.get("word"))
        claimed = _vector(record.get("row"), n, f"basis row {i}")
        if actual != claimed:
            raise ValidationError(f"basis row {i} is not the observation made by its stated word")
        rows.append(claimed)
    if rank(rows, n) != len(rows):
        raise ValidationError("certified basis rows are linearly dependent")
    certified_rank = certificate.get("rank")
    if isinstance(certified_rank, bool) or not isinstance(certified_rank, int) or certified_rank != len(rows):
        raise ValidationError("incorrect certified rank")
    for i, row in enumerate(B):
        if not _in_span(rows, row, n):
            raise ValidationError(f"initial pigment row {i} is outside the certified span")
    for i, row in enumerate(rows):
        for action, T in controls.items():
            if not _in_span(rows, row_times_matrix(row, T), n):
                raise ValidationError(f"certified span is not closed: row {i}, control {action!r}")

    expected_preparation = {
        "candidate_rows": len(B) + len(rows) * len(controls),
        "accepted_rows": len(rows),
        "maximum_word_length": max((len(record["word"]) for record in records), default=0),
    }
    if certificate.get("preparation") != expected_preparation:
        raise ValidationError("preparation counters do not match the certified basis")

    outcome = certificate.get("outcome")
    if outcome == "recoverable":
        coefficients = _vector(certificate.get("coefficients"), len(rows), "decoder coefficients")
        if _linear_combination(coefficients, rows, n) != q:
            raise ValidationError("decoder linear combination is not the task row")
        final_obligation = "decoder identity"
    elif outcome == "ambiguous":
        h = _vector(certificate.get("null_direction"), n, "null direction")
        if any(matvec(rows, h)) or dot(q, h) != 1:
            raise ValidationError("direction must satisfy A*h=0 and q*h=1")
        witnesses = certificate.get("witnesses")
        if not isinstance(witnesses, Mapping):
            raise ValidationError("missing native witnesses")
        left = _vector(witnesses.get("left"), n, "left native witness")
        right = _vector(witnesses.get("right"), n, "right native witness")
        if left != [max(v, Fraction(0)) for v in h] or right != [max(-v, Fraction(0)) for v in h]:
            raise ValidationError("native witnesses are not the nonnegative positive/negative parts of h")
        if matvec(rows, left) != matvec(rows, right):
            raise ValidationError("native witnesses disagree on a certified experiment")
        for action, T in controls.items():
            if matvec(rows, matvec(T, left)) != matvec(rows, matvec(T, right)):
                raise ValidationError(f"native witnesses disagree after control {action!r}")
        for key, actual in (("left_task", dot(q, left)), ("right_task", dot(q, right)),
                            ("task_difference", dot(q, left) - dot(q, right))):
            if _fraction(witnesses.get(key), f"witnesses.{key}") != actual:
                raise ValidationError(f"incorrect native witness {key}")
        if dot(q, left) - dot(q, right) != 1:
            raise ValidationError("native witnesses do not have distinct task values")
        final_obligation = "nonnegative native witnesses, all finite control words"
    else:
        raise ValidationError("outcome must be recoverable or ambiguous")
    return {
        "valid": True,
        "outcome": outcome,
        "native_dimension": n,
        "observable_rank": len(rows),
        "experiment_rows_verified": len(rows),
        "initial_span_checks": len(B),
        "closure_span_checks": len(rows) * len(controls),
        "final_obligation": final_obligation,
    }


def apply_word(spec: Mapping[str, Any], source: Sequence[Number],
               word: Sequence[str]) -> Vector:
    """Apply a chronological control word to a nonnegative native quantity vector."""
    kinds, _ = _header(spec)
    controls = compile_controls(spec)
    vector = _vector(source, len(kinds), "native source")
    if any(value < 0 for value in vector):
        raise ValidationError("native quantities must be nonnegative")
    for action in _sequence(word, "control word"):
        if not isinstance(action, str) or action not in controls:
            raise ValidationError(f"unknown control {action!r}")
        vector = matvec(controls[action], vector)
    return vector


def predicted_totals(spec: Mapping[str, Any], source: Sequence[Number],
                     word: Sequence[str] = ()) -> Vector:
    """Compute model-predicted totals; this is not an image-reading implementation."""
    return matvec(compile_emissions(spec), apply_word(spec, source, word))


def decode_readings(certificate: Mapping[str, Any], readings: Sequence[Number]) -> Fraction:
    """Decode one physically acquired pigment total per certified basis experiment.

    Call check_certificate before trusting an externally supplied certificate.
    Values must use the basis-record order, including its specified pigment.
    """
    if certificate.get("outcome") != "recoverable":
        raise ValidationError("an ambiguous task has no certified decoder")
    coefficients = _vector(certificate.get("coefficients"), context="decoder coefficients")
    return dot(coefficients, _vector(readings, len(coefficients), "acquired readings"))
