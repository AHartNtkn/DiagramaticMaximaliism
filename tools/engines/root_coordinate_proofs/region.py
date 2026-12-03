"""Derive and check exact parameter intervals from a generated counting atlas."""
from fractions import Fraction
from functools import reduce
from math import gcd, lcm

import exact
from contract import pjson, pread, ptext


def interval_runs(atlas):
    cells = {c["id"]: c for c in atlas["cad"]["cells"]}
    rowmap = {r["parameter_cell"]: r for r in atlas["fiber_rows"]}
    ordered = cells[0]["children"]
    runs, active = [], []
    for cellid in ordered:
        selected = cellid in rowmap and rowmap[cellid]["selected"]
        if selected:
            active.append(cellid)
        elif active:
            runs.append(active)
            active = []
    if active:
        runs.append(active)
    intervals = []
    for run in runs:
        first, last = cells[run[0]], cells[run[-1]]
        lower_closed = first["kind"] == "section"
        upper_closed = last["kind"] == "section"
        lower = first if lower_closed else cells[ordered[first["stack_index"]-1]]
        upper = last if upper_closed else cells[ordered[last["stack_index"]+1]]
        intervals.append({"lower": lower["sample"][0], "upper": upper["sample"][0],
                          "lower_closed": lower_closed, "upper_closed": upper_closed, "parameter_cells": run})
    return intervals


def primitive_polynomial(poly):
    coefficients = list(pread(poly, 1).values())
    denominator = lcm(*(q.denominator for q in coefficients)) if coefficients else 1
    integers = [int(q*denominator) for q in coefficients]
    content = reduce(gcd, (abs(q) for q in integers), 0) or 1
    multiplier = Fraction(denominator, content)
    return pjson(exact.ra_mp_scale(pread(poly, 1), multiplier)), multiplier


def derive_region(request, atlas):
    from checker import check_atlas
    check_atlas(request, atlas)
    if atlas["problem"]["task"]["kind"] != "fiber_count" or "select" not in atlas["problem"]["task"]:
        raise ValueError("count selection required")
    cells = {c["id"]: c for c in atlas["cad"]["cells"]}
    projection = atlas["cad"]["levels"][0]["polynomials"]
    candidates = []
    for index, poly in enumerate(projection):
        for relation in ("<", "<=", "=", "!=", ">=", ">"):
            atom = {"op": relation, "poly": index}
            if all(exact.ra_formula_eval(atom, cells[row["parameter_cell"]]["signs"]) == row["selected"]
                   for row in atlas["fiber_rows"]):
                primitive, multiplier = primitive_polynomial(poly)
                score = (max((e[0] for e in pread(poly, 1)), default=0), len(poly), index, relation)
                candidates.append((score, {"projection_index": index, "relation": relation,
                                            "polynomial": primitive, "positive_multiplier": str(multiplier)}))
    condition = min(candidates, key=lambda pair: pair[0])[1] if candidates else None
    completed_square = None
    if condition:
        p = pread(condition["polynomial"], 1)
        if max((e[0] for e in p), default=-1) == 2:
            a, b, c = (p.get((i,), Fraction(0)) for i in (2, 1, 0))
            completed_square = {"leading": str(a), "center": str(-b/(2*a)),
                                "remainder": str(c-b*b/(4*a))}
    return {"format": "root-region/1",
            "parameter": atlas["problem"]["variables"][0], "within_window": atlas["problem"]["window"][atlas["problem"]["variables"][0]],
            "intervals": interval_runs(atlas), "sign_condition": condition,
            "completed_square": completed_square}


def check_region(request, atlas, region):
    from checker import check_atlas, same_data, require
    check_atlas(request, atlas)
    require(atlas["problem"]["task"]["kind"] == "fiber_count" and "select" in atlas["problem"]["task"],
            "a selected count region is required")
    require(region.get("format") == "root-region/1", "expected a root-region/1 result")
    parameter = atlas["problem"]["variables"][0]
    require(region.get("parameter") == parameter and same_data(region.get("within_window"), atlas["problem"]["window"][parameter]),
            "parameter or window mismatch")
    require(same_data(region.get("intervals"), interval_runs(atlas)), "parameter intervals omit or alter selected cells")
    condition = region.get("sign_condition")
    if condition is not None:
        projection = atlas["cad"]["levels"][0]["polynomials"]
        index = condition.get("projection_index")
        require(type(index) is int and 0 <= index < len(projection), "unknown generated projection polynomial")
        multiplier = exact.ra_q(condition.get("positive_multiplier"))
        require(multiplier > 0 and pread(condition["polynomial"], 1) ==
                exact.ra_mp_scale(pread(projection[index], 1), multiplier), "sign condition changed its polynomial")
        atom = {"op": condition.get("relation"), "poly": index}
        exact.ra_formula_validate(atom, len(projection))
        cells = {c["id"]: c for c in atlas["cad"]["cells"]}
        require(all(exact.ra_formula_eval(atom, cells[r["parameter_cell"]]["signs"]) == r["selected"]
                    for r in atlas["fiber_rows"]), "compact condition is not equivalent on the whole parameter window")
    square = region.get("completed_square")
    if square is not None:
        require(condition is not None, "completed square has no bound polynomial")
        a, center, remainder = (exact.ra_q(square[k]) for k in ("leading", "center", "remainder"))
        expected = {(2,): a, (1,): -2*a*center, (0,): a*center*center+remainder}
        expected = {e: q for e, q in expected.items() if q}
        require(expected == pread(condition["polynomial"], 1), "completed-square identity is false")
    return {"valid": True, "meaning": "exact_selected_parameter_set_on_the_original_window"}
