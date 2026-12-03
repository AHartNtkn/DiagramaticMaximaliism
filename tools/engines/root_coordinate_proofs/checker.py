"""Independent certificate checks for root-coordinate atlases and compiled interactions.

This module never calls the CAD producer, ``decide``, or ``sat``.  It checks
projection completeness, each finite lifting certificate, cell coverage and
sample membership, then derives the source/task/edit statements.  Exact scalar
and polynomial arithmetic (including the projection operation) is the declared
shared trusted kernel; this is not a proof-assistant verification of that code.
"""
import argparse
from collections import OrderedDict
from fractions import Fraction
import json

import exact
from contract import (load_json, normalize, formula_value, signs_at,
                      task_evidence_indices, assignment_slice, substitute,
                      variable, const, add, scale, mul, pread, pjson)


_verified_artifacts = OrderedDict()


def cached_check(kind, request, artifact, verifier):
    # The entire independently supplied request and artifact form the key.
    # Changing any field requires a fresh check. Failed checks are never cached.
    key = (kind, json.dumps([request, artifact], sort_keys=True,
                           separators=(",", ":"), allow_nan=False))
    if key in _verified_artifacts:
        _verified_artifacts.move_to_end(key)
        return dict(_verified_artifacts[key])
    result = verifier(request, artifact)
    _verified_artifacts[key] = dict(result)
    while len(_verified_artifacts) > 16:
        _verified_artifacts.popitem(last=False)
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_data(first, second):
    """Structural equality without Python's True == 1 coercion."""
    return json.dumps(first, sort_keys=True, separators=(",", ":"), allow_nan=False) == \
        json.dumps(second, sort_keys=True, separators=(",", ":"), allow_nan=False)


def scalar_equal(first, second):
    a, b = exact.deserialize_sample([first, second])
    return exact.ra_zero(a - b)


def polynomial_values_equal(expected, supplied):
    if not isinstance(supplied, list) or len(expected) != len(supplied):
        return False
    serialized = [exact.ra_serialize(v) for v in expected]
    values = exact.deserialize_sample(serialized + supplied)
    count = len(expected)
    return all(exact.ra_zero(values[i] - values[count + i]) for i in range(count))


def record_point(problem, record):
    names = problem["variables"]
    require(isinstance(record, dict) and set(record) == set(names),
            "an exact witness must specify every source coordinate")
    return exact.deserialize_sample([record[name] for name in names])


def cell_path(cells, cell_id):
    result = []
    cell = cells[cell_id]
    while cell["level"]:
        node = {"cell": cell["id"], "level": cell["level"],
                "kind": cell["kind"], "stack_index": cell["stack_index"]}
        if cell["kind"] == "section":
            node["root_index"] = cell["root_index"]
        else:
            node["sector_index"] = cell["stack_index"] // 2
        result.append(node)
        cell = cells[cell["parent"]]
    return result[::-1]


def root_union(specialized):
    union = [Fraction(1)]
    for polynomial in specialized:
        if len(polynomial) > 1:
            factor = exact.ra_p_squarefree(polynomial)
            novel = exact.ra_p_exact(factor, exact.ra_p_gcd(union, factor))
            union = exact.ra_p_monic(exact.ra_p_mul(union, novel))
    return exact.ra_p_squarefree(union)


def check_stack_certificate(parent, specialized, next_level):
    cert = parent.get("stack_certificate")
    required = {"level", "specialized_polynomials", "nullified_indices",
                "union_squarefree", "sturm_chain", "isolators", "infinity_signs"}
    require(isinstance(cert, dict) and set(cert) == required,
            "a parent must supply the complete lifting certificate")
    require(type(cert["level"]) is int and cert["level"] == next_level,
            "lifting level mismatch")
    supplied = cert["specialized_polynomials"]
    require(isinstance(supplied, list) and len(supplied) == len(specialized),
            "specialized polynomial coverage mismatch")
    for expected, actual in zip(specialized, supplied):
        require(polynomial_values_equal(expected, actual),
                "lifting polynomial is not the producer polynomial at the actual prefix")
    require(same_data(cert["nullified_indices"],
                      [i for i, polynomial in enumerate(specialized) if not polynomial]),
            "nullified polynomial list is incorrect")
    union = root_union(specialized)
    require(polynomial_values_equal(union, cert["union_squarefree"]),
            "root union omits or changes a lifting polynomial")
    chain = exact.ra_sturm(union)
    require(isinstance(cert["sturm_chain"], list) and len(cert["sturm_chain"]) == len(chain),
            "incorrect Sturm chain length")
    for expected, actual in zip(chain, cert["sturm_chain"]):
        require(polynomial_values_equal(expected, actual), "invalid Sturm identity")
    infinity = [exact.ra_sturm_signs(chain, "-infinity"),
                exact.ra_sturm_signs(chain, "+infinity")]
    require(same_data(cert["infinity_signs"], infinity), "incorrect signs at infinity")
    total = exact.ra_variations(infinity[0]) - exact.ra_variations(infinity[1])
    isolators = cert["isolators"]
    require(isinstance(isolators, list) and len(isolators) == total,
            "isolators do not cover every real root")
    previous_upper = None
    for interval in isolators:
        require(isinstance(interval, list) and len(interval) == 2, "invalid root isolator")
        lower, upper = (exact.ra_q(v) for v in interval)
        require(lower < upper and (previous_upper is None or previous_upper <= lower),
                "isolators must be ordered and disjoint")
        require(not exact.ra_zero(exact.ra_p_evaluate(union, lower)) and
                not exact.ra_zero(exact.ra_p_evaluate(union, upper)),
                "isolator endpoint is a root")
        require(exact.ra_sturm_count(chain, lower, upper) == 1,
                "isolator does not certify exactly one root")
        previous_upper = upper
    return union, chain, total


def check_cad(cad, variables, polynomial_data, formula):
    """Verify a complete CAD by local projection and lifting obligations."""
    require(isinstance(cad, dict) and cad.get("kind") == "cad", "CAD certificate required")
    n = len(variables)
    fields = {"kind", "variables", "projection_operator", "quantifiers", "free_dimension",
              "levels", "cells", "truth_cells", "false_cells"}
    if n:
        fields.add("elimination")
    summary_fields = {"final_cells", "universal", "existential", "satisfying_sample", "counterexample_sample"}
    require(set(cad) == fields or set(cad) == fields | summary_fields,
            "CAD has an incomplete decision summary or unsupported fields")
    require(same_data(cad.get("variables"), variables), "CAD coordinate order mismatch")
    require(cad.get("projection_operator") == "all_coefficients_reducta_principal_subresultants",
            "unsupported or incomplete projection operator")
    require(cad.get("quantifiers") == [] and type(cad.get("free_dimension")) is int and
            cad["free_dimension"] == n, "unexpected quantification in a source atlas")
    original = [exact.ra_mp_read(p, n) for p in polynomial_data]
    exact.ra_formula_validate(formula, len(original))
    records = cad.get("levels")
    require(isinstance(records, list) and len(records) == max(n, 1),
            "missing or extra projection levels")
    levels = {}
    for expected_level, record in zip(range(1, n + 1) if n else [0], records):
        require(isinstance(record, dict) and set(record) == {"level", "variables", "polynomials"},
                "invalid projection-level descriptor")
        require(type(record["level"]) is int and record["level"] == expected_level and
                same_data(record["variables"], variables[:expected_level]),
                "projection level has the wrong variables")
        require(isinstance(record["polynomials"], list), "polynomial list required")
        levels[expected_level] = [exact.ra_mp_read(p, expected_level) for p in record["polynomials"]]
    require(levels[n] == original, "top CAD polynomials differ from the requested source/task/edit problem")
    for level in range(n, 1, -1):
        required_projection = exact.ra_projection(levels[level], level)
        require(levels[level - 1] == required_projection,
                "projection level omits or alters required coefficients/reducta/subresultants")
    raw_cells = cad.get("cells")
    require(isinstance(raw_cells, list) and raw_cells, "nonempty CAD tree required")
    cells = {}
    for record in raw_cells:
        require(isinstance(record, dict) and type(record.get("id")) is int,
                "cell identifier must be an integer")
        require(record["id"] not in cells, "duplicate cell identifier")
        cells[record["id"]] = record
    require(set(cells) == set(range(len(cells))), "cell identifiers must be complete consecutive indices")
    base = cells[0]
    require(base.get("parent") is None and base.get("level") == 0 and
            base.get("dimension") == 0 and base.get("kind") == "base" and base.get("sample") == [],
            "incorrect root cell")
    incidence = {i: 0 for i in cells}
    for cell in cells.values():
        require(type(cell.get("level")) is int and 0 <= cell["level"] <= n and
                type(cell.get("dimension")) is int and 0 <= cell["dimension"] <= cell["level"],
                "invalid cell level or dimension")
        expected_fields = {"id", "parent", "level", "dimension", "kind", "sample", "signs", "children"}
        expected_fields.add("truth" if cell["level"] == n else "stack_certificate")
        if cell["level"]:
            expected_fields.add("stack_index")
            require(type(cell.get("parent")) is int, "a child must have an integer parent identifier")
        if cell["kind"] == "section":
            expected_fields.add("root_index")
        require(set(cell) == expected_fields, "cell claims data outside its level and kind")
        require(isinstance(cell.get("sample"), list) and len(cell["sample"]) == cell["level"],
                "cell sample has the wrong coordinate arity")
        sample = exact.deserialize_sample(cell["sample"])
        expected_signs = ([exact.ra_sgn(exact.ra_mp_evaluate(p, sample))
                           for p in levels[cell["level"]]] if cell["level"] or n == 0 else [])
        require(same_data(cell.get("signs"), expected_signs), "incorrect cell sign evidence")
        children = cell.get("children")
        require(isinstance(children, list) and all(type(i) is int and i in cells for i in children)
                and len(set(children)) == len(children), "invalid parent-child incidence")
        if cell["level"] == n:
            require(children == [], "a terminal cell has unexplained children")
            truth = formula_value(formula, expected_signs)
            require(type(cell.get("truth")) is bool and cell["truth"] is truth,
                    "terminal truth differs from the original source formula")
            continue
        specialized = [exact.ra_mp_specialize(p, sample) for p in levels[cell["level"] + 1]]
        union, chain, root_count = check_stack_certificate(cell, specialized, cell["level"] + 1)
        require(len(children) == 2 * root_count + 1,
                "parent children do not cover every root section and intervening sector")
        serialized_union = [exact.ra_serialize(v) for v in union]
        for position, child_id in enumerate(children):
            child = cells[child_id]
            incidence[child_id] += 1
            kind = "section" if position % 2 else "sector"
            require(child.get("parent") == cell["id"] and child.get("level") == cell["level"] + 1,
                    "child points to a different parent or level")
            require(child.get("kind") == kind and type(child.get("stack_index")) is int and
                    child["stack_index"] == position and
                    child.get("dimension") == cell["dimension"] + int(kind == "sector"),
                    "incorrect section/sector ordering or dimension")
            if kind == "section":
                require(type(child.get("root_index")) is int and child["root_index"] == position // 2,
                        "section lost its exact root ordinal")
            else:
                require("root_index" not in child, "a sector cannot assert a section root ordinal")
            # Decode every scalar into one ordered tower, so comparison is
            # semantic even when root isolators differ textually.
            joined = exact.deserialize_sample(cell["sample"] + child["sample"] + serialized_union)
            m = len(cell["sample"])
            prefix, child_sample = joined[:m], joined[m:m + m + 1]
            union_here = joined[m + m + 1:]
            require(all(exact.ra_zero(a - b) for a, b in zip(prefix, child_sample)),
                    "child sample changes its parent's sample prefix")
            point = child_sample[-1]
            is_root = exact.ra_zero(exact.ra_p_evaluate(union_here, point))
            chain_here = exact.ra_sturm(union_here)
            # Sturm's zero-skipping endpoint convention counts a simple
            # root at the right endpoint. Subtract it to count roots below.
            below = exact.ra_sturm_count(chain_here, "-infinity", point) - int(is_root)
            require(is_root == (kind == "section") and below == position // 2,
                    "child sample has the wrong root rank or sector membership")
    require(incidence[0] == 0 and all(incidence[i] == 1 for i in cells if i),
            "CAD has an omitted, multiply referenced, or disconnected cell")
    final = [cell for cell in raw_cells if cell["level"] == n]
    true_ids = [c["id"] for c in final if c["truth"]]
    false_ids = [c["id"] for c in final if not c["truth"]]
    require(same_data(cad.get("truth_cells"), true_ids) and
            same_data(cad.get("false_cells"), false_ids), "truth-cell coverage is incorrect")
    if n:
        require(same_data(cad.get("elimination"), exact.ra_elimination_records(original, n)),
                "incorrect elimination-polynomial records")
    if "final_cells" in cad:
        require(same_data(cad["final_cells"], [c["id"] for c in final]), "incorrect final-cell list")
        require(cad.get("universal") is (not false_ids) and cad.get("existential") is bool(true_ids),
                "incorrect decision summary")
        for field, candidates in (("satisfying_sample", true_ids), ("counterexample_sample", false_ids)):
            if not candidates:
                require(cad.get(field) is None, "spurious decision witness")
            else:
                supplied = cad.get(field)
                require(isinstance(supplied, list) and len(supplied) == n, "missing decision witness")
                witness = exact.deserialize_sample(supplied)
                signs = [exact.ra_sgn(exact.ra_mp_evaluate(p, witness)) for p in original]
                require(formula_value(formula, signs) is (field == "satisfying_sample"),
                        "decision witness fails its original formula")
    return cells, final


def check_views(problem, views):
    require(isinstance(views, dict) and set(views) == {"identity", "normalized", "reverse_double"},
            "missing or extra affine view")
    names = problem["variables"]
    for name, view in views.items():
        require(isinstance(view, dict) and set(view) == {"axes", "meaning"} and
                view["meaning"] == "individual_source_state_with_full_coordinate_witness",
                "view has lost its individual-state witness contract")
        axes = view["axes"]
        require(isinstance(axes, list) and len(axes) == len(names), "view omits a source coordinate witness")
        for variable_name, axis in zip(names, axes):
            require(isinstance(axis, dict) and set(axis) ==
                    {"source", "display", "scale", "offset", "image_window", "unit"},
                    "invalid affine axis descriptor")
            require(axis["source"] == variable_name and axis["display"] == "z_" + variable_name and
                    axis["unit"] == problem["units"][variable_name] == "1", "axis coordinate or unit mismatch")
            a, b = exact.ra_q(axis["scale"]), exact.ra_q(axis["offset"])
            require(a != 0, "noninvertible affine view loses a source witness")
            lo, hi = map(Fraction, problem["window"][variable_name])
            # Names label producer defaults, not a restriction of the affine
            # grammar. A valid alternative must be consumed mathematically.
            require(same_data(axis["image_window"], [str(v) for v in sorted((a * lo + b, a * hi + b))]),
                    "affine view reverses or rescales the source window incorrectly")


def check_fiber_rows(problem, cad, cells, rows):
    if problem["task"]["kind"] != "fiber_count":
        require(rows == [], "non-count task has unrelated fiber conclusions")
        return
    require(isinstance(rows, list), "fiber inference rows required")
    lo, hi = map(Fraction, problem["window"][problem["variables"][0]])
    expected_bases = []
    for cell in cad["cells"]:
        if cell["level"] == 1:
            point = exact.deserialize_sample(cell["sample"])[0]
            if exact.ra_sgn(point - lo) >= 0 and exact.ra_sgn(hi - point) >= 0:
                expected_bases.append(cell)
    require(len(rows) == len(expected_bases), "fiber rows omit a parameter cell")
    by_id = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) ==
                {"parameter_cell", "path", "sample", "total", "class_counts", "admitted_sections", "selected"},
                "invalid fiber row")
        require(type(row["parameter_cell"]) is int and row["parameter_cell"] not in by_id,
                "duplicate fiber row")
        by_id[row["parameter_cell"]] = row
    require(set(by_id) == {c["id"] for c in expected_bases}, "fiber row parameter coverage mismatch")
    for base in expected_bases:
        row = by_id[base["id"]]
        require(same_data(row["path"], cell_path(cells, base["id"])) and
                scalar_equal(row["sample"], base["sample"][0]), "fiber row has the wrong parameter reading")
        admitted = [cells[i] for i in base["children"] if
                    formula_value(problem["source"], cells[i]["signs"]) and
                    formula_value(problem["hypotheses"], cells[i]["signs"])]
        total = "continuum" if any(c["kind"] == "sector" for c in admitted) else len(admitted)
        counts = {}
        for name, condition in problem["classifiers"].items():
            selected = [c for c in admitted if formula_value(condition, c["signs"])]
            counts[name] = "continuum" if any(c["kind"] == "sector" for c in selected) else len(selected)
        selection = problem["task"].get("select")
        selected_flag = counts[selection["class"]] == selection["count"] if selection else None
        require(same_data(row["total"], total) and same_data(row["class_counts"], counts) and
                same_data(row["admitted_sections"], [c["id"] for c in admitted if c["kind"] == "section"]) and
                row["selected"] is selected_flag, "fiber count or selected parameter conclusion is unproved")


def check_reductions(problem, legal, reductions):
    require(isinstance(reductions, list), "explicit source-equation reduction list required")
    n, names = len(problem["variables"]), problem["variables"]

    def original_equalities(formula):
        if formula["op"] == "=":
            return {formula["poly"]}
        result = set()
        for child in formula.get("args", []):
            result.update(original_equalities(child))
        return result

    equations = original_equalities(problem["source"])
    targets = set(task_evidence_indices(problem))
    seen = set()
    for reduction in reductions:
        require(isinstance(reduction, dict) and set(reduction) ==
                {"target_polynomial", "equation", "variable", "solved_polynomial", "reduced_polynomial", "multiplier"},
                "invalid source-equation reduction descriptor")
        ti, ei, name = reduction["target_polynomial"], reduction["equation"], reduction["variable"]
        require(type(ti) is int and ti in targets and type(ei) is int and ei in equations and
                isinstance(name, str) and name in names,
                "reduction is not tied to an original task polynomial and source equality")
        key = (ti, ei, name)
        require(key not in seen, "duplicate source-equation reduction")
        seen.add(key)
        require(all(cell["signs"][ei] == 0 for cell in legal),
                "reduction uses an equation not true throughout its source domain")
        pivot = names.index(name)
        equation = pread(problem["polynomials"][ei], n)
        target = pread(problem["polynomials"][ti], n)
        solved = pread(reduction["solved_polynomial"], n)
        reduced = pread(reduction["reduced_polynomial"], n)
        multiplier = pread(reduction["multiplier"], n)
        pivot_monomial = tuple(int(i == pivot) for i in range(n))
        containing = [(powers, coefficient) for powers, coefficient in equation.items() if powers[pivot]]
        require(len(containing) == 1 and containing[0][0] == pivot_monomial and containing[0][1] != 0,
                "solved source equation is not linear with nonzero constant pivot coefficient")
        require(all(powers[pivot] == 0 for powers in solved) and
                all(powers[pivot] == 0 for powers in reduced),
                "source-equation reduction still depends on its eliminated variable")
        images = [variable(i, n) for i in range(n)]
        images[pivot] = solved
        require(not substitute(equation, images), "solved polynomial does not solve the original equation")
        require(substitute(target, images) == reduced,
                "reduced task is not the original task under the checked substitution")
        require(add(reduced, mul(multiplier, equation)) == target,
                "invalid polynomial identity in the visible inference")


def _check_atlas(request, atlas):
    problem = normalize(request)
    atlas_fields = {"format", "source", "problem", "cad", "views", "charts", "inference",
                    "verdict", "fiber_rows", "reductions", "generation"}
    require(isinstance(atlas, dict) and set(atlas) == atlas_fields and
            atlas.get("format") == "root-atlas/1", "expected a root-coordinate atlas")
    require(same_data(atlas.get("source"), request),
            "artifact source/domain differs from the independently supplied request")
    require(same_data(atlas.get("problem"), problem), "normalized source/task/edit problem mismatch")
    cells, final = check_cad(atlas.get("cad"), problem["variables"], problem["polynomials"], problem["source"])
    legal = [cell for cell in final if cell["truth"]]
    check_views(problem, atlas.get("views"))
    charts = atlas.get("charts")
    require(isinstance(charts, list) and len(charts) == len(legal), "chart atlas does not cover all legal cells")
    charts_by_id = {}
    for chart in charts:
        require(isinstance(chart, dict) and set(chart) ==
                {"id", "path", "parameters", "parameter_domain", "meaning"}, "invalid chart descriptor")
        require(type(chart["id"]) is int and chart["id"] not in charts_by_id, "duplicate chart")
        charts_by_id[chart["id"]] = chart
    require(set(charts_by_id) == {cell["id"] for cell in legal}, "chart domains omit or add source states")
    for cell in legal:
        chart = charts_by_id[cell["id"]]
        path = cell_path(cells, cell["id"])
        params = [{"name": "lambda_" + problem["variables"][s["level"] - 1], "level": s["level"]}
                  for s in path if s["kind"] == "sector"]
        require(same_data(chart["path"], path) and same_data(chart["parameters"], params) and
                chart["parameter_domain"] == "open_unit_cube" and
                chart["meaning"] == "individual_source_state", "chart changes its root path or loses a free witness")
        for step in path:
            if step["kind"] == "sector":
                parent = cells[cells[step["cell"]]["parent"]]
                root_count = (len(parent["children"]) - 1) // 2
                require(0 < step["sector_index"] < root_count,
                        "legal root-interpolation chart has an unbounded sector")
    rows = atlas.get("inference")
    require(isinstance(rows, list) and len(rows) == len(legal), "inference rows do not cover every legal chart")
    rows_by_id = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) ==
                {"chart_id", "signs", "hypotheses", "claim", "evidence_polynomials", "rule"},
                "invalid inference descriptor")
        require(type(row["chart_id"]) is int and row["chart_id"] not in rows_by_id, "duplicate inference row")
        rows_by_id[row["chart_id"]] = row
    require(set(rows_by_id) == set(charts_by_id), "inference and chart domains disagree")
    for cell in legal:
        row = rows_by_id[cell["id"]]
        h = formula_value(problem["hypotheses"], cell["signs"])
        p = formula_value(problem["claim"], cell["signs"]) if problem["claim"] is not None else None
        require(same_data(row["signs"], cell["signs"]) and row["hypotheses"] is h and row["claim"] is p and
                same_data(row["evidence_polynomials"], task_evidence_indices(problem)) and
                row["rule"] == "all_real_roots_sign_parity", "inference is not the original task on this chart")
    legal_h = [cell for cell in legal if formula_value(problem["hypotheses"], cell["signs"])]
    verdict = atlas.get("verdict")
    require(isinstance(verdict, dict), "task verdict required")
    kind = problem["task"]["kind"]
    if kind == "prove":
        bad = [c for c in legal_h if not formula_value(problem["claim"], c["signs"])]
        require(set(verdict) == {"status", "nonvacuous", "counterexample"} and
                verdict["status"] == ("DISPROVED" if bad else "PROVED") and
                verdict["nonvacuous"] is bool(legal_h), "unproved uniform verdict or vacuity claim")
        if bad:
            signs = signs_at(problem, record_point(problem, verdict["counterexample"]))
            require(formula_value(problem["source"], signs) and formula_value(problem["hypotheses"], signs)
                    and not formula_value(problem["claim"], signs), "counterexample does not refute the original claim")
        else:
            require(verdict["counterexample"] is None, "a proved task asserts a spurious counterexample")
    elif kind == "witness":
        good = [c for c in legal_h if formula_value(problem["condition"], c["signs"])]
        require(set(verdict) == {"status", "witness"} and
                verdict["status"] == ("WITNESS_FOUND" if good else "NO_WITNESS"), "unproved witness verdict")
        if good:
            signs = signs_at(problem, record_point(problem, verdict["witness"]))
            require(formula_value(problem["source"], signs) and formula_value(problem["hypotheses"], signs)
                    and formula_value(problem["condition"], signs), "witness fails the original condition")
        else:
            require(verdict["witness"] is None, "empty witness query asserts a witness")
    else:
        require(verdict == {"status": "VALUE_RULE" if kind == "value" else "FIBER_COUNTS"},
                "incorrect task-mode verdict")
    check_fiber_rows(problem, atlas["cad"], cells, atlas.get("fiber_rows"))
    check_reductions(problem, legal, atlas.get("reductions"))
    generation = {"grammar": "root-line-atlas/1", "supplied_geometry": False,
                  "variable_order": problem["variables"], "chart_coordinates": "recursive_root_interpolation",
                  "proof_rule": "Sturm_complete_roots_then_leading_sign_and_multiplicity_parity"}
    require(same_data(atlas.get("generation"), generation), "unsupported diagram grammar or generation claim")
    return {"valid": True, "legal_charts": len(legal), "cells_checked": len(cells),
            "checker": "local_projection_lifting_coverage_and_source_semantics",
            "trusted_kernel": "exact_scalar_polynomial_Sturm_and_projection_arithmetic"}


def check_atlas(request, atlas):
    try:
        return cached_check("atlas", request, atlas, _check_atlas)
    except (KeyError, TypeError, IndexError, ZeroDivisionError, ArithmeticError) as exc:
        raise ValueError("malformed or invalid atlas certificate: " + str(exc)) from exc


def _check_program(request, program):
    require(isinstance(program, dict) and set(program) ==
            {"format", "atlas", "edits", "transition_rule", "witness"} and
            program.get("format") == "root-program/1", "expected a compiled root-coordinate program")
    result = check_atlas(request, program["atlas"])
    require(program["transition_rule"] == "decode_actual_chart_then_edit_then_locate_actual_target" and
            program["witness"] == "chart_id_and_all_open_unit_parameters", "program discards its exact source witness")
    problem = normalize(request)
    n, names = len(problem["variables"]), problem["variables"]
    legal = [c for c in program["atlas"]["cad"]["cells"] if c["level"] == n and c["truth"]]
    edits = program["edits"]
    require(isinstance(edits, list) and len(edits) == len(problem["edits"]), "compiled edit coverage mismatch")
    for source_edit, edit in zip(problem["edits"], edits):
        added = {"display_updates", "checks"} if source_edit["kind"] == "map" else {"completion"}
        require(isinstance(edit, dict) and set(edit) == set(source_edit) | added and
                same_data({key: edit[key] for key in source_edit}, source_edit),
                "compiled edit changes its declared source formula or domain")
        if source_edit["kind"] == "map":
            updates = edit["display_updates"]
            views = program["atlas"]["views"]
            require(isinstance(updates, dict) and set(updates) == set(views), "missing conjugated edit view")
            for name, view in views.items():
                require(isinstance(updates[name], list) and len(updates[name]) == n,
                        "display edit drops a coordinate")
                inverses = [scale(add(variable(i, n), const(-Fraction(axis["offset"]), n)),
                                  1 / Fraction(axis["scale"])) for i, axis in enumerate(view["axes"])]
                for image, axis, actual in zip(source_edit["images"], view["axes"], updates[name]):
                    expected = add(scale(substitute(pread(image, n), inverses), Fraction(axis["scale"])),
                                   const(Fraction(axis["offset"]), n))
                    require(pread(actual, n) == expected, "edit-then-display and display-then-edit disagree")
            checks = edit["checks"]
            require(isinstance(checks, dict) and set(checks) ==
                    {"preserves_hypotheses", "guard_implies_legal_target", "hypothesis_counterexample", "guard_counterexample"},
                    "missing edit-domain or theorem-preservation evidence")
            bad_h = [c for c in legal if formula_value(source_edit["domain"], c["signs"]) and
                     formula_value(problem["hypotheses"], c["signs"]) and
                     not formula_value(source_edit["target_hypotheses"], c["signs"])]
            bad_guard = [c for c in legal if formula_value(source_edit["guard"], c["signs"]) and
                         not formula_value(source_edit["target_source"], c["signs"])]
            require(checks["preserves_hypotheses"] is (not bad_h) and
                    checks["guard_implies_legal_target"] is (not bad_guard), "unproved edit preservation assertion")
            for field, bad, predicate in (
                    ("hypothesis_counterexample", bad_h,
                     lambda s: formula_value(source_edit["domain"], s) and formula_value(problem["hypotheses"], s)
                     and not formula_value(source_edit["target_hypotheses"], s)),
                    ("guard_counterexample", bad_guard,
                     lambda s: formula_value(problem["source"], s) and formula_value(source_edit["guard"], s)
                     and not formula_value(source_edit["target_source"], s))):
                if bad:
                    require(predicate(signs_at(problem, record_point(problem, checks[field]))),
                            "edit counterexample fails its original condition")
                else:
                    require(checks[field] is None, "spurious edit counterexample")
        else:
            completion = edit["completion"]
            require(isinstance(completion, dict) and set(completion) == {"slice", "cad", "target_cells", "cardinality"},
                    "invalid assignment-completion certificate")
            sliced = assignment_slice(problem, source_edit["values"])
            require(same_data(completion["slice"], sliced), "assignment changes a fixed value or omits a source constraint")
            _, final = check_cad(completion["cad"], sliced["variables"], sliced["polynomials"], sliced["source"])
            targets = [c for c in final if c["truth"]]
            cardinality = "continuum" if any(c["dimension"] for c in targets) else len(targets)
            require(same_data(completion["target_cells"], [c["id"] for c in targets]) and
                    same_data(completion["cardinality"], cardinality),
                    "assignment loses a completion branch or falsely claims uniqueness")
    return {**result, "edits_checked": len(edits), "artifact_consumption": "verified_actual_atlas_and_edit_polynomials"}


def check_program(request, program):
    try:
        return cached_check("program", request, program, _check_program)
    except (KeyError, TypeError, IndexError, ZeroDivisionError, ArithmeticError) as exc:
        raise ValueError("malformed or invalid program certificate: " + str(exc)) from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    parser.add_argument("artifact")
    args = parser.parse_args()
    try:
        request = load_json(args.request)
        artifact = load_json(args.artifact)
        if isinstance(artifact, dict) and artifact.get("format") == "root-program/1":
            result = check_program(request, artifact)
        else:
            result = check_atlas(request, artifact)
    except (ValueError, OSError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
