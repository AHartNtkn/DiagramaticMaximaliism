"""Generic discovery of exact task identities using source equations."""
from fractions import Fraction

from contract import (pread, pjson, variable, const, add, scale, mul, substitute,
                      task_evidence_indices)


def equality_indices(formula):
    if formula.get("op") == "=":
        return [formula["poly"]]
    return list(dict.fromkeys(i for f in formula.get("args", []) for i in equality_indices(f)))


def quotient_by_linear_equation(numerator, equation, pivot, coefficient, n):
    remainder, quotient = dict(numerator), {}
    while remainder:
        degree = max(e[pivot] for e in remainder)
        if degree == 0:
            raise ValueError("claimed source-equation reduction has a nonzero remainder")
        piece = {}
        for e, c in remainder.items():
            if e[pivot] == degree:
                powers = list(e)
                powers[pivot] -= 1
                piece[tuple(powers)] = c/coefficient
        quotient = add(quotient, piece)
        remainder = add(remainder, scale(mul(piece, equation), -1))
    return quotient


def discover_reductions(problem, legal_cells):
    names, n = problem["variables"], len(problem["variables"])
    equations = [i for i in equality_indices(problem["source"])
                 if all(c["signs"][i] == 0 for c in legal_cells)]
    out = []
    for target_index in task_evidence_indices(problem):
        target = pread(problem["polynomials"][target_index], n)
        candidates = []
        for equation_index in equations:
            equation = pread(problem["polynomials"][equation_index], n)
            for pivot, name in enumerate(names):
                if not any(e[pivot] for e in target):
                    continue
                containing = [(e, c) for e, c in equation.items() if e[pivot]]
                key = tuple(int(j == pivot) for j in range(n))
                if len(containing) != 1 or containing[0][0] != key:
                    continue
                coefficient = containing[0][1]
                rest = add(equation, scale(variable(pivot, n), -coefficient))
                solved = scale(rest, -1/coefficient)
                images = [variable(i, n) for i in range(n)]
                images[pivot] = solved
                reduced = substitute(target, images)
                quotient = quotient_by_linear_equation(add(target, scale(reduced, -1)), equation,
                                                       pivot, coefficient, n)
                used = sum(any(e[j] for e in reduced) for j in range(n))
                score = (used, max((sum(e) for e in reduced), default=0), len(reduced), equation_index, pivot)
                candidates.append((score, {"target_polynomial": target_index, "equation": equation_index,
                                            "variable": name, "solved_polynomial": pjson(solved),
                                            "reduced_polynomial": pjson(reduced), "multiplier": pjson(quotient)}))
        if candidates:
            out.append(min(candidates, key=lambda item: item[0])[1])
    return out
