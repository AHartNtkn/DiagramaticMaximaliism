"""Full CAD construction with smaller checked root-defining polynomials.

The projection/lifting procedure is adapted from exact.ra_cad, whose original
pinned source and attribution remain in exact.py. The only algorithmic change
selects a squarefree lifting polynomial with one root in the complete union's
isolator. It changes root descriptions, never root coverage or cell semantics.
"""
from fractions import Fraction
from exact import (ra_mp_read, ra_formula_validate, ra_projection,
    ra_mp_specialize, ra_p_squarefree, ra_p_monic, ra_p_mul, ra_p_exact,
    ra_p_gcd, ra_isolate, ra_serialize, ra_sturm_signs, ra_root_summary,
    ra_make_root, ra_common_field, ra_Alg, ra_sgn, ra_mp_evaluate,
    ra_formula_eval, ra_mp_json, ra_elimination_records, ra_sturm,
    ra_sturm_count)


def compact_root(parent, specialized, union, lower, upper):
    candidates = []
    for polynomial in specialized:
        if len(polynomial) <= 1:
            continue
        factor = ra_p_squarefree(polynomial)
        if ra_sturm_count(ra_sturm(factor), lower, upper) == 1:
            candidates.append(factor)
    chosen = min(candidates, key=len) if candidates else union
    return ra_make_root(parent, chosen, lower, upper)


def construct_cad(job):
    if set(job) - {"kind", "variables", "polynomials", "formula", "quantifiers", "root_polynomial"}:
        raise ValueError("unknown CAD job field")
    variables = job.get("variables")
    if not isinstance(variables, list) or not variables or any(not isinstance(v, str) or not v for v in variables) or len(set(variables)) != len(variables):
        raise ValueError("variables must be a nonempty list of distinct names")
    dimension = len(variables)
    supplied = job.get("polynomials")
    if not isinstance(supplied, list):
        raise ValueError("CAD polynomials must be a list")
    original = [ra_mp_read(terms, dimension) for terms in supplied]
    formula = job.get("formula")
    if formula is not None:
        ra_formula_validate(formula, len(original))
    quantifiers = job.get("quantifiers", [])
    if not isinstance(quantifiers, list) or len(quantifiers) > dimension:
        raise ValueError("quantifiers must be an ordered suffix list")
    for index, quantifier in enumerate(quantifiers):
        if (not isinstance(quantifier, dict) or set(quantifier) != {"var", "kind"} or
                quantifier["var"] != variables[dimension - len(quantifiers) + index] or
                quantifier["kind"] not in ("exists", "forall")):
            raise ValueError("quantifiers must name the variable suffix in outer-to-inner order")
    if quantifiers and formula is None:
        raise ValueError("quantifiers require a formula")
    root_index = job.get("root_polynomial")
    if root_index is not None and (type(root_index) is not int or not 0 <= root_index < len(original)):
        raise ValueError("root_polynomial index is invalid")
    levels = {dimension: original}
    for level in range(dimension, 1, -1):
        levels[level - 1] = ra_projection(levels[level], level)
    cells = [{"id": 0, "parent": None, "level": 0, "dimension": 0, "kind": "base", "sample": [],
              "signs": [], "children": [], "_sample": [], "_field": None}]
    current = [0]
    for level in range(1, dimension + 1):
        following = []
        for parent_id in current:
            parent = cells[parent_id]
            prefix = parent["_sample"]
            specialized = [ra_mp_specialize(polynomial, prefix) for polynomial in levels[level]]
            union = [Fraction(1)]
            nullified = []
            for index, polynomial in enumerate(specialized):
                if not polynomial:
                    nullified.append(index)
                elif len(polynomial) > 1:
                    factor = ra_p_squarefree(polynomial)
                    union = ra_p_monic(ra_p_mul(union, ra_p_exact(factor, ra_p_gcd(union, factor))))
            union, chain, intervals = ra_isolate(union)
            parent["stack_certificate"] = {
                "level": level, "specialized_polynomials": [[ra_serialize(c) for c in p] for p in specialized],
                "nullified_indices": nullified, "union_squarefree": [ra_serialize(c) for c in union],
                "sturm_chain": [[ra_serialize(c) for c in p] for p in chain],
                "isolators": [[str(a), str(b)] for a, b in intervals],
                "infinity_signs": [ra_sturm_signs(chain, "-infinity"), ra_sturm_signs(chain, "+infinity")]}
            if level == dimension and root_index is not None:
                parent.update(ra_root_summary(specialized[root_index]))
            entries = []
            for index in range(len(intervals) + 1):
                if not intervals:
                    point = Fraction(0)
                elif index == 0:
                    point = intervals[0][0] - 1
                elif index == len(intervals):
                    point = intervals[-1][1] + 1
                else:
                    point = (intervals[index - 1][1] + intervals[index][0]) / 2
                entries.append(("sector", point, None))
                if index < len(intervals):
                    lower, upper = intervals[index]
                    root = compact_root(parent["_field"], specialized, union, lower, upper)
                    entries.append(("section", root, index))
            for stack_index, (kind, point, root_number) in enumerate(entries):
                sample = prefix + [point]
                signs = [ra_sgn(ra_mp_evaluate(polynomial, sample)) for polynomial in levels[level]]
                field = ra_common_field(point, parent["_field"].generator()) if parent["_field"] is not None else (point.field if isinstance(point, ra_Alg) else None)
                cell = {"id": len(cells), "parent": parent_id, "level": level,
                        "dimension": parent["dimension"] + int(kind == "sector"), "kind": kind,
                        "stack_index": stack_index, "sample": [ra_serialize(v) for v in sample],
                        "signs": signs, "children": [], "_sample": sample, "_field": field}
                if root_number is not None:
                    cell["root_index"] = root_number
                if level == dimension and formula is not None:
                    cell["truth"] = ra_formula_eval(formula, signs)
                parent["children"].append(cell["id"])
                following.append(cell["id"])
                cells.append(cell)
        current = following
    free_dimension = dimension - len(quantifiers)
    for quantifier_index in range(len(quantifiers) - 1, -1, -1):
        level = free_dimension + quantifier_index
        quantifier = quantifiers[quantifier_index]
        for cell in cells:
            if cell["level"] == level:
                values = [cells[child]["truth"] for child in cell["children"]]
                cell["truth"] = any(values) if quantifier["kind"] == "exists" else all(values)
                witnesses = [child for child in cell["children"] if cells[child]["truth"] == cell["truth"]]
                if (quantifier["kind"] == "exists" and cell["truth"]) or (quantifier["kind"] == "forall" and not cell["truth"]):
                    cell["witness_child"] = witnesses[0]
    for cell in cells:
        cell["sample"] = [ra_serialize(value) for value in cell.pop("_sample")]
        cell.pop("_field")
    return {"kind": "cad", "variables": variables, "projection_operator": "all_coefficients_reducta_principal_subresultants",
            "levels": [{"level": level, "variables": variables[:level],
                        "polynomials": [ra_mp_json(p) for p in levels[level]]} for level in range(1, dimension + 1)],
            "cells": cells, "elimination": ra_elimination_records(original, dimension),
            "quantifiers": quantifiers, "free_dimension": free_dimension,
            "truth_cells": [c["id"] for c in cells if c["level"] == free_dimension and c.get("truth") is True],
            "false_cells": [c["id"] for c in cells if c["level"] == free_dimension and c.get("truth") is False]}
