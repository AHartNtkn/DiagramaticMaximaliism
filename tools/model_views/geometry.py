#!/usr/bin/env python3
"""Construct exact translation quotients and certified polygonal graph bands.

Python 3.10+; SymPy 1.14.0 is required only for compile-group.
No source oracle is used by move, add, equality_evidence, graph_path, or iterate.
All mathematical coordinates and error bounds are integers or Fractions.
"""
from __future__ import annotations

import argparse
import itertools
import json
from collections import deque
from fractions import Fraction as F
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value):
    require(not isinstance(value, bool), "Boolean is not an integer coordinate")
    n = int(value)
    require(str(n) == str(value), "Use a canonical decimal integer")
    return n


def rational(value):
    require(not isinstance(value, (float, bool)), "Use a rational string or integer")
    return F(value)


def matvec(a, x):
    return [sum(integer(v) * integer(w) for v, w in zip(row, x)) for row in a]


def matrix_strings(a):
    return [[str(v) for v in row] for row in a]


def compile_group(source):
    """The input is a presentation in Ab; relations are integer column vectors."""
    from sympy import Matrix, ZZ, eye, zeros
    from sympy.matrices.normalforms import smith_normal_decomp

    require(source.get("kind") == "abelian-presentation", "Expected a presentation in Ab")
    names = source["generators"]
    require(names and all(isinstance(x, str) and x for x in names), "Nonempty generator names required")
    require(len(set(names)) == len(names), "Generator names must be distinct")
    require(isinstance(source.get("word_metric", False), bool), "word_metric must be Boolean")
    n = len(names)
    columns = [[integer(v) for v in col] for col in source["relations"]]
    require(all(len(col) == n for col in columns), "Relation column has wrong dimension")
    m = len(columns)
    a = Matrix(n, m, lambda i, j: columns[j][i]) if m else zeros(n, 0)
    if m:
        d, u, v = smith_normal_decomp(a, domain=ZZ)
    else:
        d, u, v = zeros(n, 0), eye(n), eye(0)
    # Normalize signs while retaining the certificate U A V = D.
    for i in range(min(n, m)):
        if d[i, i] < 0:
            for j in range(m):
                d[i, j] = -d[i, j]
            for j in range(n):
                u[i, j] = -u[i, j]
    ui, vi = u.inv(), v.inv()
    moduli = [int(d[i, i]) if i < m else 0 for i in range(n)]
    require(u * a * v == d and all(t.q == 1 for t in ui) and all(t.q == 1 for t in vi),
            "Invalid Smith certificate")
    active = [i for i, k in enumerate(moduli) if k != 1]
    moves = [[int(u[i, j]) for i in range(n)] for j in range(n)]
    finite = all(k > 0 for k in moduli)
    order = 1
    for k in moduli:
        order *= k
    result = {
        "schema": "native-group-v1", "id": source.get("id", "unnamed"),
        "generators": names,
        "relation_matrix": matrix_strings(a.tolist()), "relation_count": m,
        "U": matrix_strings(u.tolist()), "U_inverse": matrix_strings(ui.tolist()),
        "V": matrix_strings(v.tolist()), "V_inverse": matrix_strings(vi.tolist()),
        "D": matrix_strings(d.tolist()), "moduli": [str(k) for k in moduli],
        "active_axes": active, "moves": matrix_strings(moves),
        "finite": finite, "order": str(order) if finite else None,
        "word_metric": bool(source.get("word_metric", False)),
        "primitive_rules": "integer translation; reduce only positive-period axes modulo their periods",
    }
    return result


def normalize(model, position):
    moduli = [integer(k) for k in model["moduli"]]
    require(len(position) == len(moduli), "Wrong point dimension")
    return [integer(x) % d if d else integer(x) for x, d in zip(position, moduli)]


def encode(model, native_vector):
    require(len(native_vector) == len(model["generators"]), "Wrong native vector dimension")
    return normalize(model, matvec(model["U"], native_vector))


def readback(model, point):
    return matvec(model["U_inverse"], normalize(model, point))


def add(model, left, right):
    require(len(left) == len(right) == len(model["moduli"]), "Wrong point dimension")
    return normalize(model, [integer(x) + integer(y) for x, y in zip(left, right)])


def move(model, point, generator, count=1):
    require(0 <= generator < len(model["moves"]), "Unknown generator")
    vector = [integer(count) * integer(v) for v in model["moves"][generator]]
    raw = [integer(x) + v for x, v in zip(normalize(model, point), vector)]
    end = normalize(model, raw)
    crossings = [(x - y) // integer(d) if integer(d) else 0
                 for x, y, d in zip(raw, end, model["moduli"])]
    return {"point": end, "seam_counts": crossings}


def equality_evidence(model, left_native, right_native):
    require(len(left_native) == len(right_native) == len(model["moduli"]), "Wrong word dimension")
    delta = [integer(x) - integer(y) for x, y in zip(left_native, right_native)]
    image = matvec(model["U"], delta)
    residues = normalize(model, image)
    if any(residues):
        i = next(i for i, x in enumerate(residues) if x)
        return {"equal": False, "axis": i, "value": str(residues[i]),
                "period": model["moduli"][i], "functional": model["U"][i]}
    t = [0] * model["relation_count"]
    for i, d in enumerate(model["moduli"]):
        if integer(d):
            t[i] = image[i] // integer(d)
    witness = matvec(model["V"], t)
    require(matvec(model["relation_matrix"], witness) == delta, "Relation witness failure")
    return {"equal": True, "relation_coefficients": [str(x) for x in witness]}


def graph_path(model, start, end, vertex_budget=100000):
    """BFS in the fixed marked Cayley graph; no native relation solver is called."""
    require(model.get("word_metric"), "Word metric was not included in the contract")
    require(type(vertex_budget) is int and vertex_budget >= 1, "Positive integer vertex budget required")
    a, b = tuple(normalize(model, start)), tuple(normalize(model, end))
    seen = {a: None}
    q = deque([a])
    while q:
        p = q.popleft()
        if p == b:
            path = []
            while seen[p] is not None:
                previous, j, sign = seen[p]
                path.append({"from": list(previous), "to": list(p), "generator": j, "sign": sign})
                p = previous
            path.reverse()
            return {"status": "exact", "distance": len(path), "path": path, "visited": len(seen)}
        for j in range(len(model["moves"])):
            for sign in (1, -1):
                target = tuple(move(model, p, j, sign)["point"])
                if target not in seen:
                    if len(seen) >= vertex_budget:
                        return {"status": "resource-limit", "visited": len(seen)}
                    seen[target] = (p, j, sign)
                    q.append(target)
    raise RuntimeError("Generators failed to connect the promised group")


def _sample_rows(samples, self_map):
    by_x = {}
    for item in samples:
        require(len(item) == 3, "Sample must be [x, lower, upper]")
        x, lo, hi = map(rational, item)
        require(0 <= x <= 1 and lo <= hi, "Invalid sample interval")
        if self_map:
            lo, hi = max(F(0), lo), min(F(1), hi)
        if x in by_x:
            old_lo, old_hi = by_x[x]
            lo, hi = max(lo, old_lo), min(hi, old_hi)
        require(lo <= hi, "Inconsistent intervals at one point")
        by_x[x] = lo, hi
    require(by_x and min(by_x) == 0 and max(by_x) == 1, "Both domain endpoints must be sampled")
    return [(x, *by_x[x]) for x in sorted(by_x)]


def compile_band(source):
    """Construct the exact pointwise feasible band, using only observation intervals."""
    require(source.get("kind") == "lipschitz-observations", "Expected Lipschitz observations")
    lip = rational(source["L"])
    require(lip >= 0, "Negative Lipschitz bound")
    require(isinstance(source.get("self_map", False), bool), "self_map must be Boolean")
    self_map = bool(source.get("self_map", False))
    rows = _sample_rows(source["samples"], self_map)
    count = len(rows)
    # Prefix/suffix extrema: four passes; each gap has at most three affine faces.
    pre_lo, pre_hi, suf_lo, suf_hi = [], [], [F(0)] * count, [F(0)] * count
    for x, lo, hi in rows:
        pre_lo.append(max(pre_lo[-1], lo + lip*x) if pre_lo else lo + lip*x)
        pre_hi.append(min(pre_hi[-1], hi - lip*x) if pre_hi else hi - lip*x)
    for i in range(count-1, -1, -1):
        x, lo, hi = rows[i]
        suf_lo[i] = max(suf_lo[i+1], lo-lip*x) if i+1 < count else lo-lip*x
        suf_hi[i] = min(suf_hi[i+1], hi+lip*x) if i+1 < count else hi+lip*x
    points = {}
    for i in range(count-1):
        a, b = rows[i][0], rows[i+1][0]
        low_lines = [(-lip, pre_lo[i]), (lip, suf_lo[i+1])]
        high_lines = [(lip, pre_hi[i]), (-lip, suf_hi[i+1])]
        if self_map:
            low_lines.append((F(0), F(0)))
            high_lines.append((F(0), F(1)))
        breaks = {a, b}
        for lines in (low_lines, high_lines):
            for (s1,c1), (s2,c2) in itertools.combinations(lines, 2):
                if s1 != s2:
                    x = (c2-c1)/(s1-s2)
                    if a < x < b:
                        breaks.add(x)
        for x in sorted(breaks):
            lo = max(s*x+c for s,c in low_lines)
            hi = min(s*x+c for s,c in high_lines)
            require(lo <= hi, "Samples are inconsistent with the Lipschitz/range promise")
            points[x] = (lo, hi)
    vertices = [(x, *points[x]) for x in sorted(points)]
    epsilon = max((hi-lo)/2 for x,lo,hi in vertices)
    mesh = max(rows[i+1][0]-rows[i][0] for i in range(count-1))
    eta = max((hi-lo)/2 for x,lo,hi in rows)
    require(epsilon <= eta + lip*mesh/2, "Envelope width exceeded certified bound")
    return {
        "schema": "native-band-v1", "id": source.get("id", "unnamed"),
        "L": str(lip), "self_map": self_map,
        "samples": [[str(z) for z in row] for row in rows],
        "vertices": [[str(z) for z in row] for row in vertices],
        "epsilon": str(epsilon), "mesh": str(mesh), "eta": str(eta),
    }


def band_value(model, x):
    x = rational(x)
    require(0 <= x <= 1, "Point outside the domain")
    vertices = [tuple(map(rational, row)) for row in model["vertices"]]
    # Binary search among the already constructed polygon segments.
    lo, hi = 0, len(vertices)-1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if vertices[mid][0] <= x:
            lo = mid
        else:
            hi = mid
    a, l0, u0 = vertices[lo]
    b, l1, u1 = vertices[hi]
    t = (x-a)/(b-a)
    return l0+(l1-l0)*t, u0+(u1-u0)*t


def iterate(model, x, count):
    require(model.get("self_map"), "Iteration requires a self-map contract")
    require(type(count) is int and 0 <= count, "Nonnegative iteration count required")
    y, error = rational(x), F(0)
    require(0 <= y <= 1, "Initial point outside [0,1]")
    lip, eps = rational(model["L"]), rational(model["epsilon"])
    trace = [{"step": 0, "center": str(y), "error": "0", "lower": str(y), "upper": str(y)}]
    for step in range(1, count+1):
        lo, hi = band_value(model, y)
        y = (lo+hi)/2
        error = min(F(1), lip*error+eps)
        trace.append({"step": step, "center": str(y), "error": str(error),
                      "lower": str(max(F(0), y-error)), "upper": str(min(F(1), y+error))})
    return trace


def integral_range(model, a, b):
    a, b = rational(a), rational(b)
    require(0 <= a <= b <= 1, "Expected 0 <= a <= b <= 1")
    xs = [a]+[rational(row[0]) for row in model["vertices"] if a < rational(row[0]) < b]+[b]
    low, high = F(0), F(0)
    for x, y in zip(xs, xs[1:]):
        lx, ux = band_value(model, x)
        ly, uy = band_value(model, y)
        low += (y-x)*(lx+ly)/2
        high += (y-x)*(ux+uy)/2
    return [str(low), str(high)]


def maximum_range(model, a, b):
    a, b = rational(a), rational(b)
    require(0 <= a <= b <= 1, "Expected 0 <= a <= b <= 1")
    xs = [a]+[rational(row[0]) for row in model["vertices"] if a < rational(row[0]) < b]+[b]
    intervals = [band_value(model, x) for x in xs]
    return [str(max(x[0] for x in intervals)), str(max(x[1] for x in intervals))]


def choose_level(lip, iterations, tolerance, max_level=30):
    lip, tolerance = rational(lip), rational(tolerance)
    require(lip >= 0 and tolerance > 0 and type(iterations) is int and iterations >= 0,
            "Invalid accuracy request")
    require(type(max_level) is int and max_level >= 0, "Nonnegative integer maximum level required")
    growth, power = F(0), F(1)
    for _ in range(iterations):
        growth += power
        power *= lip
    for level in range(max_level+1):
        if lip*growth/(2*2**level) <= tolerance:
            return {"status": "guaranteed", "level": level, "exact_sample_count": 2**level+1,
                    "error_bound": str(lip*growth/(2*2**level))}
    return {"status": "resource-limit", "max_level": max_level}


def checked_piecewise_sampler(spec):
    """A reproducible source adapter; only acquire_levels receives its closure."""
    require(spec.get("kind") == "piecewise-linear-source", "Expected piecewise-linear-source")
    knots = [tuple(map(rational, row)) for row in spec["knots"]]
    lip = rational(spec["L"])
    require(len(knots) >= 2 and knots[0][0] == 0 and knots[-1][0] == 1, "Invalid source endpoints")
    require(lip >= 0 and all(0 <= y <= 1 for x,y in knots), "Source must be a self map")
    for (a, u), (b, v) in zip(knots, knots[1:]):
        require(a < b and abs(v-u) <= lip*(b-a), "Source violates its Lipschitz promise")

    def sample(x):
        x = rational(x)
        require(0 <= x <= 1, "Observation outside domain")
        for (a, u), (b, v) in zip(knots, knots[1:]):
            if a <= x <= b:
                return u+(v-u)*(x-a)/(b-a)
        raise RuntimeError("No source segment")
    return sample


def acquire_levels(sample, lip, max_level, identity="sampled-specimen"):
    require(type(max_level) is int and 0 <= max_level, "Invalid refinement level")
    lip = rational(lip)
    require(lip >= 0, "Negative Lipschitz bound")
    measured, levels = {}, []
    for level in range(max_level+1):
        for i in range(2**level+1):
            x = F(i, 2**level)
            if x not in measured:
                measured[x] = rational(sample(x))
        observations = {"kind": "lipschitz-observations", "id": identity,
                        "L": str(rational(lip)), "self_map": True,
                        "samples": [[str(x), str(y), str(y)] for x,y in sorted(measured.items())]}
        model = compile_band(observations)
        model["level"] = level
        model["observations_acquired"] = len(measured)
        levels.append(model)
    return {"schema": "native-refinement-v1", "id": identity,
            "total_observations_acquired": len(measured), "levels": levels,
            "reader_has_source_formula": False}


def load(path):
    return json.loads(Path(path).read_text())


def dump(data, path=None):
    value = json.dumps(data, indent=2, sort_keys=True)+"\n"
    if path:
        Path(path).write_text(value)
    else:
        print(value, end="")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    for command in ("compile-group", "compile-band"):
        p = subs.add_parser(command)
        p.add_argument("input")
        p.add_argument("-o", "--output")
    p = subs.add_parser("acquire")
    p.add_argument("input")
    p.add_argument("--level", type=int, required=True)
    p.add_argument("-o", "--output")
    p = subs.add_parser("walk")
    p.add_argument("model")
    p.add_argument("counts", nargs="+")
    p = subs.add_parser("iterate")
    p.add_argument("model")
    p.add_argument("--level", type=int, default=-1)
    p.add_argument("--x", required=True)
    p.add_argument("--steps", type=int, required=True)
    p = subs.add_parser("accuracy")
    p.add_argument("--L", required=True)
    p.add_argument("--steps", type=int, required=True)
    p.add_argument("--tolerance", required=True)
    p.add_argument("--max-level", type=int, default=30)
    args = parser.parse_args()
    if args.command == "compile-group":
        dump(compile_group(load(args.input)), args.output)
    elif args.command == "compile-band":
        dump(compile_band(load(args.input)), args.output)
    elif args.command == "acquire":
        spec = load(args.input)
        sampler = checked_piecewise_sampler(spec)
        model = acquire_levels(sampler, spec["L"], args.level, spec.get("id", "sampled-specimen"))
        dump(model, args.output)
    elif args.command == "walk":
        model = load(args.model)
        require(len(args.counts) == len(model["moves"]), "One count per generator required")
        p, trace = [0]*len(model["moduli"]), []
        for j, count in enumerate(args.counts):
            step = move(model, p, j, integer(count))
            p = step["point"]
            trace.append({"generator": model["generators"][j], "count": count, **step})
        dump({"trace": trace, "native_readback": readback(model, p)})
    elif args.command == "iterate":
        model = load(args.model)
        if model["schema"] == "native-refinement-v1":
            model = model["levels"][args.level]
        dump(iterate(model, args.x, args.steps))
    elif args.command == "accuracy":
        dump(choose_level(args.L, args.steps, args.tolerance, args.max_level))


if __name__ == "__main__":
    main()
