#!/usr/bin/env python3
"""Task-free linear display synthesis; Python 3.10+, standard library only.

Integers encode vectors with index zero in the least significant bit.
Rows are linear forms; matvec returns a column vector. The public interface
uses original source coordinates, including for queries and translations.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Iterable


def parity(value: int) -> int:
    return value.bit_count() & 1


def indices(mask: int) -> list[int]:
    if type(mask) is not int or mask < 0:
        raise ValueError("A bit mask must be a nonnegative integer")
    result = []
    while mask:
        low = mask & -mask
        result.append(low.bit_length() - 1)
        mask ^= low
    return result


def check_mask(mask: int, width: int) -> int:
    if type(mask) is not int or mask < 0 or mask >> width:
        raise ValueError(f"Mask does not fit {width} source coordinates")
    return mask


def terms_mask(terms: Iterable[int], width: int) -> int:
    if not isinstance(terms, (list, tuple)):
        raise ValueError("Terms must be a list of source indices")
    result = 0
    for index in terms:
        if type(index) is not int or not 0 <= index < width:
            raise ValueError(f"Source index {index!r} is out of range")
        result ^= 1 << index
    return result


def bits_mask(bits: list[int]) -> int:
    if not isinstance(bits, list) or any(type(b) is not int or b not in (0, 1) for b in bits):
        raise ValueError("An instance must be a list of integer bits")
    return sum(b << i for i, b in enumerate(bits))


def vector_bits(mask: int, width: int) -> list[int]:
    return [(mask >> i) & 1 for i in range(width)]


def matvec(rows: Iterable[int], vector: int) -> int:
    return sum(parity(row & vector) << i for i, row in enumerate(rows))


def row_times(row: int, matrix: list[int]) -> int:
    result = 0
    for i in indices(row):
        result ^= matrix[i]
    return result


def invert(rows: list[int], d: int) -> list[int]:
    if len(rows) != d or any(type(r) is not int or r < 0 or r >> d for r in rows):
        raise ValueError("Expected a square binary matrix")
    augmented = [row | (1 << (d + i)) for i, row in enumerate(rows)]
    for column in range(d):
        pivot = next((j for j in range(column, d) if (augmented[j] >> column) & 1), None)
        if pivot is None:
            raise ValueError("Singular display matrix")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        for j in range(d):
            if j != column and ((augmented[j] >> column) & 1):
                augmented[j] ^= augmented[column]
    return [row >> d for row in augmented]


def _independent_add(row: int, echelon: dict[int, int]) -> bool:
    residue = row
    while residue:
        pivot = residue.bit_length() - 1
        if pivot in echelon:
            residue ^= echelon[pivot]
        else:
            echelon[pivot] = residue
            return True
    return False


def normalize(subject: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(subject, dict):
        raise ValueError("A subject must be a JSON record")
    allowed = {"name", "variables", "equations", "maps", "instance", "definitions"}
    unknown = set(subject) - allowed
    if unknown:
        raise ValueError(f"Unexpected subject fields: {sorted(unknown)}")
    variables = subject.get("variables")
    if not isinstance(subject.get("name"), str) or not isinstance(variables, list):
        raise ValueError("Expected a subject name and a variable list")
    if any(not isinstance(s, str) or not s for s in variables) or len(set(variables)) != len(variables):
        raise ValueError("Source variable names must be distinct nonempty strings")
    m = len(variables)
    instance = subject.get("instance")
    x = bits_mask(instance)
    if len(instance) != m:
        raise ValueError("Instance width differs from source dimension")
    equations = subject.get("equations", [])
    if not isinstance(equations, list):
        raise ValueError("Equations must be a list")
    constraint_rows, constraint_values = [], []
    for equation in equations:
        if not isinstance(equation, dict) or set(equation) != {"terms", "value"}:
            raise ValueError("An equation has exactly terms and value")
        value = equation["value"]
        if type(value) is not int or value not in (0, 1):
            raise ValueError("Equation right sides must be bits")
        constraint_rows.append(terms_mask(equation["terms"], m))
        constraint_values.append(value)
    augmented = [r | (b << m) for r, b in zip(constraint_rows, constraint_values)]
    pivots: list[int] = []
    row_number = 0
    for column in range(m):
        pivot = next((i for i in range(row_number, len(augmented)) if (augmented[i] >> column) & 1), None)
        if pivot is None:
            continue
        augmented[row_number], augmented[pivot] = augmented[pivot], augmented[row_number]
        for i in range(len(augmented)):
            if i != row_number and ((augmented[i] >> column) & 1):
                augmented[i] ^= augmented[row_number]
        pivots.append(column)
        row_number += 1
    source_mask = (1 << m) - 1
    if any((r & source_mask) == 0 and (r >> m) for r in augmented):
        raise ValueError("The source equations are inconsistent")
    if any(parity(row & x) != value for row, value in zip(constraint_rows, constraint_values)):
        raise ValueError("The supplied instance violates a source equation")
    pivot_set = set(pivots)
    free = [i for i in range(m) if i not in pivot_set]
    d = len(free)
    normal_rows = [0] * m
    for j, source_index in enumerate(free):
        normal_rows[source_index] = 1 << j
    base_state = 0
    for i, source_index in enumerate(pivots):
        row = augmented[i]
        base_state |= (row >> m) << source_index
        normal_rows[source_index] = sum(((row >> f) & 1) << j for j, f in enumerate(free))
    maps = subject.get("maps", [])
    if not isinstance(maps, list):
        raise ValueError("Structural maps must be a list")
    names = set()
    for structural in maps:
        if not isinstance(structural, dict) or set(structural) != {"name", "outputs", "rows"}:
            raise ValueError("A structural map has exactly name, outputs and rows")
        name = structural["name"]
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("Structural map names must be distinct nonempty strings")
        names.add(name)
        if not isinstance(structural["outputs"], list) or not isinstance(structural["rows"], list):
            raise ValueError("Map outputs and rows must be lists")
        if len(structural["outputs"]) != len(structural["rows"]):
            raise ValueError("Each map output must have one row")
        if any(not isinstance(label, str) for label in structural["outputs"]):
            raise ValueError("Map output labels must be strings")
        for row in structural["rows"]:
            terms_mask(row, m)
    if not isinstance(subject.get("definitions", {}), dict):
        raise ValueError("Definitions must be a dictionary of conservative expressions")
    return {
        "n_source": m, "dimension": d, "base_state": base_state,
        "normal_rows": normal_rows, "free_indices": free,
        "constraint_rows": constraint_rows, "constraint_values": constraint_values,
    }


def _coordinates(model: dict[str, Any], x: int) -> int:
    return sum(((x >> source_index) & 1) << j for j, source_index in enumerate(model["free_indices"]))


def _check_state(model: dict[str, Any], x: int) -> None:
    check_mask(x, model["n_source"])
    if any(parity(row & x) != value for row, value in zip(model["constraint_rows"], model["constraint_values"])):
        raise ValueError("State violates a source equation")


def _view(subject: dict[str, Any], model: dict[str, Any], view_id: str,
          title: str, source_rows: list[int], labels: list[str], roles: list[str],
          map_rank: int, map_name: str | None) -> dict[str, Any]:
    d, m = model["dimension"], model["n_source"]
    rows = [row_times(row, model["normal_rows"]) for row in source_rows]
    inverse = invert(rows, d)
    source_from_display = [row_times(row, inverse) for row in model["normal_rows"]]
    unit_edits = [sum(((row >> j) & 1) << i for i, row in enumerate(source_from_display)) for j in range(d)]
    constants = [parity(row & model["base_state"]) for row in source_rows]
    x = bits_mask(subject["instance"])
    values = matvec(rows, _coordinates(model, x))
    return {
        "id": view_id, "title": title, "rows": rows, "inverse": inverse,
        "row_source": source_rows, "row_constants": constants,
        "labels": labels, "roles": roles, "map_rank": map_rank,
        "map_name": map_name, "unit_edits": unit_edits,
        "instance_bits": vector_bits(values, d),
        "build": {"source_reads": m, "display_writes": d,
                  "xors": sum(max(0, row.bit_count() - 1) for row in rows),
                  "validation_xors": sum(max(0, row.bit_count() - 1) for row in model["constraint_rows"]),
                  "live_bits": d,
                  "dense_matrix_metadata_bits": 2 * d * d + 2 * m * d},
    }


def encode(cert: dict[str, Any], view: dict[str, Any], x: int) -> int:
    model = cert["model"]
    _check_state(model, x)
    return matvec(view["rows"], _coordinates(model, x))


def decode(cert: dict[str, Any], view: dict[str, Any], y: int) -> int:
    model = cert["model"]
    check_mask(y, model["dimension"])
    z = matvec(view["inverse"], y)
    return model["base_state"] ^ matvec(model["normal_rows"], z)


def query_plan(cert: dict[str, Any], view: dict[str, Any], source_mask: int,
               constant: int = 0) -> dict[str, Any]:
    model = cert["model"]
    check_mask(source_mask, model["n_source"])
    if type(constant) is not int or constant not in (0, 1):
        raise ValueError("An affine constant must be a bit")
    q = row_times(source_mask, model["normal_rows"])
    a = row_times(q, view["inverse"])
    c = constant ^ parity(source_mask & model["base_state"])
    d, m = model["dimension"], model["n_source"]
    return {"source_mask": source_mask, "source_constant": constant,
            "coeff": a, "constant": c, "cells": indices(a),
            "compile_bit_operations_bound": m * d + d * d + m + d,
            "online_xors": max(0, a.bit_count() - 1) + int(bool(a) and bool(c)),
            "output_bits": 1}


def shift_plan(cert: dict[str, Any], view: dict[str, Any], source_delta: int) -> dict[str, Any]:
    model = cert["model"]
    check_mask(source_delta, model["n_source"])
    if any(parity(row & source_delta) for row in model["constraint_rows"]):
        raise ValueError("Translation fails to preserve the source equations")
    z_delta = _coordinates(model, source_delta)
    y_delta = matvec(view["rows"], z_delta)
    m, d = model["n_source"], model["dimension"]
    return {"source_delta": source_delta, "display_delta": y_delta,
            "cells": indices(y_delta),
            "compile_bit_operations_bound": len(model["constraint_rows"]) * m + d * d + m + d}


def transfer_plan(cert: dict[str, Any], target: dict[str, Any], host: dict[str, Any]) -> dict[str, Any]:
    """Simulate target operations on host without constructing target state."""
    d = cert["model"]["dimension"]
    read_rows = [row_times(row, host["inverse"]) for row in target["rows"]]
    host_from_target = [row_times(row, target["inverse"]) for row in host["rows"]]
    toggle_columns = [sum(((row >> j) & 1) << i for i, row in enumerate(host_from_target)) for j in range(d)]
    return {"target": target["id"], "host": host["id"],
            "read_masks": read_rows, "toggle_masks": toggle_columns,
            "read_factor": max((r.bit_count() for r in read_rows), default=0),
            "write_factor": max((r.bit_count() for r in toggle_columns), default=0)}


def synthesize(subject: dict[str, Any]) -> dict[str, Any]:
    model = normalize(subject)
    m, d = model["n_source"], model["dimension"]
    variables = subject["variables"]
    base_rows = [1 << i for i in model["free_indices"]]
    views = [_view(subject, model, "atoms", "Source coordinates", base_rows,
                   [variables[i] for i in model["free_indices"]], ["coordinate"] * d, 0, None)]
    for map_index, structural in enumerate(subject.get("maps", [])):
        selected, labels, roles = [], [], []
        echelon: dict[int, int] = {}
        for output, terms in zip(structural["outputs"], structural["rows"]):
            row = terms_mask(terms, m)
            normalized = row_times(row, model["normal_rows"])
            if _independent_add(normalized, echelon):
                selected.append(row)
                centered = parity(row & model["base_state"])
                labels.append(f"{structural['name']}[{output}]" + (" XOR 1" if centered else ""))
                roles.append("map")
        rank = len(selected)
        for source_index in model["free_indices"]:
            row = 1 << source_index
            if _independent_add(model["normal_rows"][source_index], echelon):
                selected.append(row)
                labels.append(variables[source_index])
                roles.append("coordinate")
        if len(selected) != d:
            raise AssertionError("Coordinate completion failed")
        views.append(_view(subject, model, f"split-{map_index}",
                           f"Split by {structural['name']}", selected, labels, roles, rank, structural["name"]))
    cert: dict[str, Any] = {"schema": "affine-activity-views/1", "subject": subject,
                            "model": model, "views": views, "witnesses": [], "transfers": []}
    for preferred in views:
        for other in views:
            if preferred is other:
                continue
            cert["transfers"].append(transfer_plan(cert, preferred, other))
            for cell, (source_row, c) in enumerate(zip(preferred["row_source"], preferred["row_constants"])):
                other_plan = query_plan(cert, other, source_row, c)
                if len(other_plan["cells"]) > 1:
                    cert["witnesses"].append({"kind": "query", "preferred": preferred["id"],
                                              "other": other["id"], "source_mask": source_row,
                                              "source_constant": c, "preferred_cell": cell,
                                              "preferred_cost": 1, "other_cost": len(other_plan["cells"]),
                                              "instance_answer": preferred["instance_bits"][cell]})
                    break
            for cell, delta in enumerate(preferred["unit_edits"]):
                other_plan = shift_plan(cert, other, delta)
                if len(other_plan["cells"]) > 1:
                    preserved = {}
                    for structural in subject.get("maps", []):
                        preserved[structural["name"]] = [label for label, terms in zip(structural["outputs"], structural["rows"])
                                                          if not parity(terms_mask(terms, m) & delta)]
                    cert["witnesses"].append({"kind": "translation", "preferred": preferred["id"],
                                              "other": other["id"], "source_delta": delta,
                                              "preferred_cell": cell, "preferred_cost": 1,
                                              "other_cost": len(other_plan["cells"]),
                                              "preserved_map_outputs": preserved})
                    break
    return cert


def _expression(subject: dict[str, Any], expression: dict[str, Any], kind: str,
                seen: frozenset[str] = frozenset()) -> tuple[int, int]:
    if not isinstance(expression, dict):
        raise ValueError("An expression must be a JSON record")
    if set(expression) == {"name"}:
        name = expression["name"]
        definitions = subject.get("definitions", {})
        if not isinstance(name, str) or name in seen or name not in definitions:
            raise ValueError("Undefined or cyclic conservative name")
        definition = definitions[name]
        if not isinstance(definition, dict) or definition.get("kind") != kind:
            raise ValueError("Definition has the wrong expression type")
        return _expression(subject, {k: v for k, v in definition.items() if k != "kind"}, kind, seen | {name})
    if set(expression) == {"xor"}:
        if not isinstance(expression["xor"], list):
            raise ValueError("An XOR expression requires a list")
        mask, constant = 0, 0
        for part in expression["xor"]:
            q, c = _expression(subject, part, kind, seen)
            mask ^= q
            constant ^= c
        return mask, constant
    allowed = {"terms", "constant"} if kind == "affine" else {"terms"}
    if "terms" not in expression or set(expression) - allowed:
        raise ValueError("A literal expression requires source terms")
    constant = expression.get("constant", 0)
    if type(constant) is not int or constant not in (0, 1):
        raise ValueError("Expression constant is not a bit")
    return terms_mask(expression["terms"], len(subject["variables"])), constant


def run_program(cert: dict[str, Any], view: dict[str, Any], program: dict[str, Any],
                x: int | None = None) -> dict[str, Any]:
    """Execute Return, Shift or Branch, preserving every explicit shift barrier.

    Routes are compiled before reading each instruction. ``resources`` counts
    the concrete source experiment, not a claimed whole-program optimum.
    Final state/trace diagnostics are charged separately; their value accesses
    are included in ``combined_value_resources``. Earlier answers are not
    reused by this deliberately simple interpreter. Route compilation bounds
    concern flattened coefficients; source parsing/definition expansion and
    serialized metadata are distinct from those bounds.
    """
    if x is None:
        x = bits_mask(cert["subject"]["instance"])
    y = encode(cert, view, x)
    totals = {"inspections": 0, "toggles": 0, "address_visits": 0,
              "xor_operations": 0, "compile_bit_operations_bound": 0, "output_bits": 0}
    trace: list[dict[str, Any]] = []
    node = program
    while True:
        if not isinstance(node, dict):
            raise ValueError("A program instruction must be a JSON record")
        if set(node) == {"return"}:
            expressions = node["return"]
            if not isinstance(expressions, list):
                raise ValueError("Return requires a list of affine expressions")
            plans = [query_plan(cert, view, *_expression(cert["subject"], e, "affine")) for e in expressions]
            union = 0
            for plan in plans:
                union |= plan["coeff"]
            values = {i: (y >> i) & 1 for i in indices(union)}
            answers = []
            for plan in plans:
                answer = plan["constant"]
                for i in plan["cells"]:
                    answer ^= values[i]
                answers.append(answer)
            r = union.bit_count()
            totals["inspections"] += r
            totals["address_visits"] += r
            totals["xor_operations"] += sum(len(p["cells"]) for p in plans)
            totals["compile_bit_operations_bound"] += sum(p["compile_bit_operations_bound"] for p in plans)
            totals["output_bits"] += len(answers)
            trace.append({"instruction": "return", "inspected_cells": indices(union), "answers": answers})
            model = cert["model"]
            diagnostic = {
                "inspections": model["dimension"], "toggles": 0,
                "address_visits": model["dimension"],
                "xor_operations": sum(row.bit_count() for row in view["inverse"])
                                  + sum(row.bit_count() for row in model["normal_rows"]),
                "compile_bit_operations_bound": 0,
                "output_bits": model["n_source"] + model["dimension"],
            }
            payload = {
                "final_source": vector_bits(decode(cert, view, y), model["n_source"]),
                "final_display": vector_bits(y, model["dimension"]), "trace": trace,
            }
            return {
                "answers": answers, **payload, "resources": totals,
                "diagnostic_resources": diagnostic,
                "combined_value_resources": {key: totals[key] + diagnostic[key] for key in totals},
                "diagnostic_payload_utf8_bytes": len(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")),
                "resource_scope": {
                    "resources": "Semantic experiment answers and committed edits only.",
                    "diagnostic_resources": "A fresh final-state inspection/decoding pass and explicit final source/display value bits.",
                    "combined_value_resources": "Sum of the two value-access accounts, not an end-to-end CPU-time or total file-size claim.",
                    "compile_bit_operations_bound": "Flattened-coefficient route compilation only; parsing and conservative-definition expansion additionally cost expanded expression length.",
                    "diagnostic_payload_utf8_bytes": "Compact UTF-8 serialization of final_source, final_display and trace; counter fields and outer JSON syntax are additional output metadata.",
                },
            }
        if set(node) == {"shift", "then"}:
            delta, _ = _expression(cert["subject"], node["shift"], "delta")
            plan = shift_plan(cert, view, delta)
            y ^= plan["display_delta"]
            w = len(plan["cells"])
            totals["toggles"] += w
            totals["address_visits"] += w
            totals["compile_bit_operations_bound"] += plan["compile_bit_operations_bound"]
            trace.append({"instruction": "shift", "source_delta": indices(delta), "toggled_cells": plan["cells"]})
            node = node["then"]
            continue
        if set(node) == {"if", "zero", "one"}:
            plan = query_plan(cert, view, *_expression(cert["subject"], node["if"], "affine"))
            answer = plan["constant"]
            for i in plan["cells"]:
                answer ^= (y >> i) & 1
            r = len(plan["cells"])
            totals["inspections"] += r
            totals["address_visits"] += r
            totals["xor_operations"] += r
            totals["compile_bit_operations_bound"] += plan["compile_bit_operations_bound"]
            trace.append({"instruction": "branch", "inspected_cells": plan["cells"], "answer": answer})
            node = node["one"] if answer else node["zero"]
            continue
        raise ValueError("Expected return, shift/then, or if/zero/one")


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Synthesize a subject without a selected activity")
    build.add_argument("source", type=Path)
    build.add_argument("--out", type=Path, required=True)
    build.add_argument("--render", action="store_true")
    build.add_argument("--figures", type=Path, help="Directory for SVGs and the offline trial; implies --render")
    trial = commands.add_parser("trial", help="Try an arbitrary source query and legal translation")
    trial.add_argument("source", type=Path)
    trial.add_argument("--view", default="atoms")
    trial.add_argument("--query", type=int, help="Nonnegative original-source coefficient bit mask")
    trial.add_argument("--constant", type=int, default=0)
    trial.add_argument("--shift", type=int, default=0, help="Original-source translation bit mask")
    trial.add_argument("--out", type=Path)
    execute = commands.add_parser("run", help="Execute a finite source program")
    execute.add_argument("source", type=Path)
    execute.add_argument("program", type=Path)
    execute.add_argument("--view", default="atoms")
    execute.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out and args.out.resolve() == args.source.resolve():
        parser.error("Choose an output path distinct from the source")
    cert = synthesize(_load(args.source))
    if args.command == "build":
        _write_json(args.out, cert)
        if args.render or args.figures:
            from render import render_certificate
            render_certificate(cert, args.figures or (args.out.parent / args.out.stem))
        print(json.dumps({"certificate": str(args.out.resolve()), "dimension": cert["model"]["dimension"],
                          "views": len(cert["views"]), "witnesses": len(cert["witnesses"])}))
        return
    view = next((v for v in cert["views"] if v["id"] == args.view), None)
    if view is None:
        raise ValueError(f"Unknown view {args.view!r}")
    if args.command == "run":
        result = run_program(cert, view, _load(args.program))
    else:
        returned = [] if args.query is None else [{"terms": indices(args.query), "constant": args.constant}]
        program = {"shift": {"terms": indices(args.shift)}, "then": {"return": returned}}
        result = run_program(cert, view, program)
        result["view"] = view["id"]
        result["build"] = view["build"]
    if args.out:
        _write_json(args.out, result)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
