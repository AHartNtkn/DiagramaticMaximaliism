"""Exact meanings of generated root charts and visible root-order inference."""
from fractions import Fraction
import json
import math

import exact
from cad_producer import compact_root
from contract import pread, ptext, signs_at, formula_value, task_evidence_indices


def roots_of(polynomial, prefix=(), context=(), factors=None):
    polynomial = exact.ra_p_trim(polynomial)
    squarefree, chain, intervals = exact.ra_isolate(polynomial)
    field = None
    for value in list(prefix) + list(context):
        if isinstance(value, exact.ra_Alg):
            field = value.field if field is None else exact.ra_common_field(value, field.generator())
    roots = []
    for a, b in intervals:
        root = compact_root(field, factors, squarefree, a, b) if factors is not None else exact.ra_make_root(field, squarefree, a, b)
        roots.append(root)
        if isinstance(root, exact.ra_Alg):
            # A linear factor may return a value in an ancestor field. Retain
            # the whole input/root tower so subsequent roots remain comparable.
            field = root.field if field is None else exact.ra_common_field(root, field.generator())
    return roots, squarefree, chain, intervals


def stack_roots(atlas, level, prefix, context=()):
    """Read the producer's actual level polynomials, specialized at this prefix."""
    record = next(r for r in atlas["cad"]["levels"] if r["level"] == level)
    specialized = [exact.ra_mp_specialize(pread(p, level), prefix) for p in record["polynomials"]]
    union = [Fraction(1)]
    for p in specialized:
        if len(p) > 1:
            q = exact.ra_p_squarefree(p)
            union = exact.ra_p_monic(exact.ra_p_mul(union, exact.ra_p_exact(q, exact.ra_p_gcd(union, q))))
    return roots_of(union, prefix, context, specialized)[0]


def locate(atlas, point):
    if len(point) != len(atlas["problem"]["variables"]):
        raise ValueError("wrong source tuple dimension")
    cells = {c["id"]: c for c in atlas["cad"]["cells"]}
    parent = cells[0]
    parameters = []
    for level, value in enumerate(point, 1):
        roots = stack_roots(atlas, level, point[:level-1], point)
        equal = next((j for j, r in enumerate(roots) if exact.ra_sgn(value-r) == 0), None)
        if equal is not None:
            stack_index = 2 * equal + 1
        else:
            k = sum(exact.ra_sgn(value-r) > 0 for r in roots)
            stack_index = 2 * k
            if not 0 < k < len(roots):
                raise ValueError("source lies in an unbounded sector, outside the declared bounded window")
            parameters.append((value-roots[k-1])/(roots[k]-roots[k-1]))
        parent = cells[parent["children"][stack_index]]
    if parent["id"] not in {c["id"] for c in atlas["charts"]}:
        raise ValueError("state is outside the legal source")
    return {"chart_id": parent["id"], "parameters": exact.serialize_sample(parameters)}


def decode(atlas, location):
    chart = next((c for c in atlas["charts"] if c["id"] == location.get("chart_id")), None)
    if chart is None:
        raise ValueError("unknown legal chart")
    values = exact.deserialize_sample(location.get("parameters", []))
    if len(values) != len(chart["parameters"]):
        raise ValueError("lost or extra chart-coordinate witness")
    point, index = [], 0
    for step in chart["path"]:
        roots = stack_roots(atlas, step["level"], point, values)
        if step["kind"] == "section":
            point.append(roots[step["root_index"]])
        else:
            parameter = values[index]
            index += 1
            if exact.ra_sgn(parameter) <= 0 or exact.ra_sgn(parameter-1) >= 0:
                raise ValueError("chart coordinates must be strictly between zero and one")
            k = step["sector_index"]
            if not 0 < k < len(roots):
                raise ValueError("unbounded sector cannot use a bounded interpolation chart")
            point.append((1-parameter)*roots[k-1] + parameter*roots[k])
    return point


def scalar_label(value):
    if not isinstance(value, exact.ra_Alg):
        return str(Fraction(value))
    encoded = exact.ra_serialize(value)
    return "root(" + json.dumps(encoded, separators=(",", ":")) + ")"


def approximation(value):
    """Drawing only. This function is never used by a mathematical decision."""
    def finite_float(number):
        try:
            result = float(number)
        except OverflowError:
            return 1e100 if number > 0 else -1e100
        if not math.isfinite(result):
            return math.copysign(1e100, result)
        return max(-1e100, min(1e100, result))

    if not isinstance(value, exact.ra_Alg):
        out = finite_float(value)
    else:
        # Refine the defining root's isolator; evaluate the expression at midpoint.
        field = value.field
        for _ in range(36):
            if field.upper - field.lower < Fraction(1, 10**12):
                break
            field.refine()
        point = (field.lower+field.upper)/2
        out = 0.0
        for coefficient in reversed(value.coefficients):
            out = out*finite_float(point) + approximation(coefficient)
            if not math.isfinite(out):
                out = math.copysign(1e100, out)
    return out if math.isfinite(out) else math.copysign(1e100, out)


def root_evidence(poly, names, point):
    """Use a maximal variable that actually occurs, not an answer label."""
    p = pread(poly, len(names))
    last = max((i for exps in p for i, e in enumerate(exps) if e), default=0)
    # Set later independent coordinates to their actual values (all exponents are zero).
    reduced = {e[:last+1]: c for e, c in p.items()}
    uni = exact.ra_mp_specialize(reduced, point[:last])
    value = point[last]
    roots, sq, chain, intervals = roots_of(uni, point[:last], point)
    records, odd_crossings, point_root = [], 0, None
    roots_left = 0
    for j, root in enumerate(roots):
        derivative = uni
        multiplicity = 0
        while derivative and exact.ra_zero(exact.ra_p_evaluate(derivative, root)):
            multiplicity += 1
            derivative = exact.ra_p_derivative(derivative)
        comparison = exact.ra_sgn(value-root)
        if comparison > 0:
            roots_left += 1
        if comparison == 0:
            point_root = j
        if comparison < 0 and multiplicity % 2:
            odd_crossings += 1
        records.append({"label": scalar_label(root), "exact": exact.ra_serialize(root),
                        "approx": approximation(root), "multiplicity": multiplicity})
    leading = exact.ra_sgn(uni[-1]) if uni else 0
    derived = 0 if not uni or point_root is not None else leading * (-1)**odd_crossings
    actual = exact.ra_sgn(exact.ra_p_evaluate(uni, value))
    if derived != actual:
        raise ValueError("root parity evidence disagrees with exact polynomial evaluation")
    variations = [exact.ra_variations(exact.ra_sturm_signs(chain, end)) for end in ("-infinity", "+infinity")]
    return {"polynomial": ptext(poly, names), "variable": names[last],
            "point_label": scalar_label(value), "point_approx": approximation(value),
            "leading_sign": leading, "zero_polynomial": not bool(uni), "roots": records,
            "sign": derived, "roots_left_of_point": roots_left, "odd_crossings": odd_crossings, "point_root_index": point_root,
            "sturm_variations": variations,
            "sturm_chain": [[exact.ra_serialize(c) for c in row] for row in chain],
            "isolators": [[str(a), str(b)] for a, b in intervals],
            "specialized_coefficients": [exact.ra_serialize(c) for c in uni],
            "identity": "zero polynomial" if not uni else
                        "sign(p) = 0 at a root; otherwise sign(leading coefficient) times (-1) to odd crossings from +infinity"}


def same_tuple(first, second):
    # Join independent algebraic encodings in one ordered tower before comparison.
    values = exact.deserialize_sample(exact.serialize_sample(list(first)+list(second)))
    n = len(first)
    return len(second) == n and all(exact.ra_sgn(a-b) == 0 for a, b in zip(values[:n], values[n:]))
