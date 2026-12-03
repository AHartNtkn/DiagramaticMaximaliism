#!/usr/bin/env python3
"""Exact discovery of circuit actions and their coordinate drawings.

No external packages. State trajectories are real; Fraction values describe
coefficients, endpoints, and piecewise affine paths exactly.
"""
import argparse
from fractions import Fraction as F
from functools import reduce
from itertools import combinations
import json
from math import gcd, lcm
from pathlib import Path


def fraction(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, F)):
        raise ValueError("Use integer or rational-string input, not a floating point approximation")
    return F(value)


def vector(values):
    return [fraction(v) for v in values]


def strings(values):
    return [str(v) for v in values]


def matvec(matrix, values):
    return [sum((a*b for a,b in zip(row, values)), F(0)) for row in matrix]


def rref(matrix, ncols):
    rows = [list(row) for row in matrix]
    pivots = []
    r = 0
    for j in range(ncols):
        found = next((k for k in range(r, len(rows)) if rows[k][j]), None)
        if found is None:
            continue
        rows[r], rows[found] = rows[found], rows[r]
        pivot = rows[r][j]
        rows[r] = [x/pivot for x in rows[r]]
        for k in range(len(rows)):
            if k != r and rows[k][j]:
                multiplier = rows[k][j]
                rows[k] = [a-multiplier*b for a,b in zip(rows[k], rows[r])]
        pivots.append(j)
        r += 1
        if r == len(rows):
            break
    return rows, pivots


def nullspace(matrix, ncols):
    rows, pivots = rref(matrix, ncols)
    result = []
    for free in (j for j in range(ncols) if j not in pivots):
        v = [F(0)] * ncols
        v[free] = F(1)
        for i, p in enumerate(pivots):
            v[p] = -rows[i][free]
        result.append(v)
    return result


def canonical(values):
    denominator = reduce(lcm, (v.denominator for v in values), 1)
    integers = [int(v * denominator) for v in values]
    divisor = reduce(gcd, (abs(v) for v in integers), 0)
    if divisor == 0:
        raise ValueError("A zero direction is not a circuit")
    sign = 1 if next(v for v in integers if v) > 0 else -1
    return [F(sign*v//divisor) for v in integers]


def circuit_catalog(matrix, ncols):
    rank = len(rref(matrix, ncols)[1])
    found = []
    for size in range(1, min(ncols, rank+1)+1):
        for support in combinations(range(ncols), size):
            restricted = [[row[j] for j in support] for row in matrix]
            basis = nullspace(restricted, size)
            if len(basis) != 1 or any(v == 0 for v in basis[0]):
                continue
            direction = [F(0)] * ncols
            for j, value in zip(support, basis[0]):
                direction[j] = value
            found.append({"id": f"c{len(found)+1:04d}",
                          "vector": strings(canonical(direction)),
                          "support": list(support)})
    return rank, found


def chart_for(circuit, pivot):
    c = vector(circuit["vector"])
    n = len(c)
    if not c[pivot]:
        raise ValueError("Selected coordinate does not move in this direction")
    rows = [[F(i == j) for j in range(n)] for i in range(n)]
    inverse = [[F(i == j) for j in range(n)] for i in range(n)]
    for i in range(n):
        if i != pivot:
            rows[i][pivot] = -c[i]/c[pivot]
            inverse[i][pivot] = c[i]/c[pivot]
    return {"id": f"{circuit['id']}-p{pivot}", "circuit": circuit["id"],
            "pivot": pivot, "rows": [strings(row) for row in rows],
            "inverse": [strings(row) for row in inverse],
            "amplification_linf": str(max(abs(v/c[pivot]) for v in c)),
            "source_writes_per_nonzero_gesture": len(circuit["support"]),
            "changed_chart_marks_per_nonzero_gesture": 1}


def interval(state, c, lower, upper):
    lo, hi = None, None
    for x, slope, lb, ub in zip(state, c, lower, upper):
        if not slope:
            continue
        if lb is not None:
            bound = (lb-x)/slope
            if slope > 0:
                lo = bound if lo is None else max(lo,bound)
            else:
                hi = bound if hi is None else min(hi,bound)
        if ub is not None:
            bound = (ub-x)/slope
            if slope > 0:
                hi = bound if hi is None else min(hi,bound)
            else:
                lo = bound if lo is None else max(lo,bound)
    return lo, hi


def normalized(spec):
    labels = spec["labels"]
    if not isinstance(labels, list):
        raise ValueError("Coordinate labels must be a list")
    n = len(labels)
    matrix = [vector(row) for row in spec["observations"]]
    immutable = list(spec.get("immutable", []))
    if len(set(immutable)) != len(immutable):
        raise ValueError("Duplicate immutable coordinate")
    for j in immutable:
        if isinstance(j, bool) or not isinstance(j,int) or not 0 <= j < n:
            raise ValueError("Invalid immutable coordinate index")
        matrix.append([F(i == j) for i in range(n)])
    lower = [None if x is None else fraction(x) for x in spec.get("lower_bounds", [None]*n)]
    upper = [None if x is None else fraction(x) for x in spec.get("upper_bounds", [None]*n)]
    initial = vector(spec["initial"])
    targets = [{"name": t["name"], "values": vector(t["values"]),
                "start": vector(t.get("start",spec["initial"]))} for t in spec["targets"]]
    if not n or len(set(labels)) != n or any(not isinstance(k,str) for k in labels):
        raise ValueError("Coordinate keys must be distinct strings")
    if any(len(row) != n for row in matrix) or len(initial) != n or len(lower) != n or len(upper) != n:
        raise ValueError("Inconsistent dimensions")
    if any(a is not None and b is not None and a > b for a,b in zip(lower,upper)):
        raise ValueError("An interval has its lower bound above its upper bound")
    result = {"labels": labels, "matrix": matrix, "initial": initial, "targets": targets,
              "immutable": immutable, "lower": lower, "upper": upper}
    names = [target["name"] for target in targets]
    if any(not isinstance(name, str) for name in names) or len(set(names)) != len(names):
        raise ValueError("Target names must be distinct strings")
    validate_state(initial, result)
    for target in targets:
        validate_state(target["start"], result)
        validate_state(target["values"], result)
        if matvec(matrix,target["start"]) != matvec(matrix,target["values"]):
            raise ValueError(f"Requested endpoint {target['name']} violates original observations")
    return result


def validate_state(state, normalized_spec):
    if len(state) != len(normalized_spec["labels"]):
        raise ValueError("Wrong state dimension")
    for x,lo,hi in zip(state, normalized_spec["lower"], normalized_spec["upper"]):
        if (lo is not None and x < lo) or (hi is not None and x > hi):
            raise ValueError("State violates a scalar bound")


def make_trace(data, circuits, charts, start, target, name):
    state = list(start)
    goal = list(target)
    validate_state(state, data)
    validate_state(goal, data)
    if matvec(data["matrix"], state) != matvec(data["matrix"], goal):
        raise ValueError("The requested endpoints do not have equal original observations")
    by_pair = {(ch["circuit"],ch["pivot"]): ch for ch in charts}
    steps = []
    while state != goal:
        difference = [b-a for a,b in zip(state, goal)]
        choice = None
        for circuit in circuits:
            c = vector(circuit["vector"])
            for sign in (1,-1):
                signed = [sign*v for v in c]
                if all(v == 0 or v*d > 0 for v,d in zip(signed, difference)):
                    choice = circuit, c, sign, signed
                    break
            if choice is not None:
                break
        if choice is None:
            raise ArithmeticError("No conformal circuit: the circuit catalog or input is invalid")
        circuit, c, sign, signed = choice
        extent = min(d/v for d,v in zip(difference,signed) if v)
        alpha = sign*extent
        after = [x+alpha*v for x,v in zip(state,c)]
        pivot = min(circuit["support"], key=lambda j: (-abs(c[j]), j))
        chart = by_pair[circuit["id"],pivot]
        rows = [vector(row) for row in chart["rows"]]
        lo,hi = interval(state,c,data["lower"],data["upper"])
        if (lo is not None and alpha < lo) or (hi is not None and alpha > hi):
            raise ArithmeticError("A synthesized step leaves the legal interval")
        steps.append({"circuit": circuit["id"], "chart": chart["id"], "pivot": pivot,
                      "delta": str(alpha*c[pivot]), "parameter_step": str(alpha),
                      "parameter_interval": [None if lo is None else str(lo), None if hi is None else str(hi)],
                      "before": strings(state), "after": strings(after),
                      "picture_before": strings(matvec(rows,state)),
                      "picture_after": strings(matvec(rows,after))})
        if len(steps) > len(state)-len(rref(data["matrix"],len(state))[1]):
            raise ArithmeticError("The proved gesture bound was violated")
        state = after
    return {"name": name, "start": strings(start), "target": strings(target), "steps": steps}


def synthesize(spec):
    data = normalized(spec)
    n = len(data["labels"])
    rank,circuits = circuit_catalog(data["matrix"],n)
    charts = [chart_for(c,j) for c in circuits for j in c["support"]]
    traces = [make_trace(data,circuits,charts,t["start"],t["values"],t["name"]) for t in data["targets"]]
    for circuit in circuits:
        lower, upper = interval(data["initial"], vector(circuit["vector"]), data["lower"], data["upper"])
        circuit["initial_parameter_interval"] = [None if v is None else str(v) for v in (lower, upper)]
    return {"format": "affine-handles/1",
            "labels": data["labels"], "matrix": [strings(row) for row in data["matrix"]],
            "rank": rank, "nullity": n-rank, "circuits": circuits, "charts": charts,
            "initial": strings(data["initial"]), "initial_observations": strings(matvec(data["matrix"],data["initial"])),
            "lower_bounds": [None if v is None else str(v) for v in data["lower"]],
            "upper_bounds": [None if v is None else str(v) for v in data["upper"]],
            "traces": traces}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--svg", type=Path, help="Draw the first gesture, or the initial state if no gesture was requested")
    args = parser.parse_args()
    try:
        result = synthesize(json.loads(args.input.read_text()))
    except (KeyError, ValueError, TypeError, ZeroDivisionError) as error:
        parser.error(str(error))
    args.output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    if args.svg:
        from draw import draw
        draw(result, args.svg)
    print(json.dumps({"rank":result["rank"],"nullity":result["nullity"],
                      "circuits":len(result["circuits"]),"charts":len(result["charts"]),
                      "trace_steps":[len(t["steps"]) for t in result["traces"]]}))


if __name__ == "__main__":
    main()
