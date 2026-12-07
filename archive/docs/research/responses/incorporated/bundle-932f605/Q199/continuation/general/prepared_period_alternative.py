#!/usr/bin/env python3
"""Separate native period-three proof realization; frozen compiler is unchanged."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from native_bit_compiler import (encode_queries, native_value, recurrence_program,
                                 compile_program, run, run_worksheet, validate_controller,
                                 verify_routes, render_svg, worksheet_model, write_json)


def period_controller() -> dict:
    names = ["halt", "receive-source"]
    for a in (0, 1):
        names.extend([f"start-{a}", f"emit-{a}-0", f"emit-{a}-1"])
        names.extend(f"count-{a}-{r}" for r in range(3))
        names.extend(f"select-{a}-{r}" for r in range(3))
    ids = {name: index for index, name in enumerate(names)}
    code = []
    for name in names:
        if name == "halt":
            instruction = {"op": "halt"}
        elif name == "receive-source":
            instruction = {"op": "branch_input", "port": "source",
                           "zero": ids["start-0"], "one": ids["start-1"]}
        else:
            fields = name.split("-")
            role, a = fields[0], int(fields[1])
            if role == "start":
                instruction = {"op": "branch_input", "port": "query",
                               "zero": ids["halt"], "one": ids[f"count-{a}-0"]}
            elif role == "emit":
                instruction = {"op": "emit_const", "port": "answer", "bit": int(fields[2]),
                               "next": ids[f"start-{a}"]}
            elif role == "count":
                r = int(fields[2])
                instruction = {"op": "branch_input", "port": "query",
                               "zero": ids[f"select-{a}-{r}"],
                               "one": ids[f"count-{a}-{(r+1)%3}"]}
            elif role == "select":
                r = int(fields[2])
                native_period = (a, 1-a, 1)
                instruction = {"op": "branch_input", "port": "query",
                               "zero": ids[f"emit-{a}-{native_period[r]}"],
                               "one": ids[f"emit-{a}-{native_period[(r+1)%3]}"]}
            else:
                raise AssertionError(name)
        code.append({**instruction, "origin": f"native-period-proof:{name}"})
    result = {"format": "native-bit-controller-v1", "tape": [0], "head": 0,
              "entry": ids["receive-source"], "code": code,
              "legend": [
                  "Same native source, pulse/query framing, XOR law and retained trajectory as the main example.",
                  "Native lemma: trajectory has period 3 with values (a,1-a,1).",
                  "The source bit a and residue mod3 are retained by the current controller-state identity.",
                  "All later replies use that same source-selected trajectory; no further source bit is read.",
                  "The one printed tape bit is unused. There is no unbounded integer register.",
                  "Native transitions for a completed session: 3 + sum(n+4).",
              ]}
    validate_controller(result)
    return result


def audit() -> dict:
    prepared = period_controller()
    direct = compile_program(recurrence_program())
    sessions, replies = 0, 0
    for a in (0, 1):
        cases = [[(n, j)] for n in range(65) for j in (0, 1)]
        cases += [[(n, j) for n in range(40, -1, -1) for j in (1, 0)],
                  [(0, 0), (1000, 1), (1, 0), (1000, 0), (0, 1)], []]
        for queries in cases:
            inputs = {"source": [a], "query": encode_queries(queries)}
            execution = run(prepared, inputs)
            direct_execution = run(direct, inputs)
            expected = [native_value(a, n+j) for n, j in queries]
            if execution.status != "halted" or execution.outputs.get("answer", []) != expected:
                raise AssertionError((a, queries, execution.as_dict()))
            if execution.outputs != direct_execution.outputs:
                raise AssertionError("The equal-permission native methods disagree")
            if execution.transitions != 3 + sum(n+4 for n, _ in queries):
                raise AssertionError("Prepared native transition formula failed")
            if execution.input_bits != direct_execution.input_bits or execution.input_bits["source"] != 1:
                raise AssertionError("Source or message permissions differed")
            sessions += 1
            replies += len(queries)
    inputs = {"source": [1], "query": encode_queries([(7,0),(2,1),(0,0),(12,1)])}
    printed = run_worksheet(prepared, inputs)
    scalar = run(prepared, inputs)
    for key in ("status", "transitions", "input_bits", "outputs", "tape"):
        if printed[key] != getattr(scalar, key):
            raise AssertionError(("Printed prepared alternative differs", key))
    original_model, prepared_model = worksheet_model(direct), worksheet_model(prepared)
    changed = run(prepared, {"source": [0], "query": encode_queries([(3,0)])})
    if changed.outputs["answer"] != [0]:
        raise AssertionError("Old XOR implementation unexpectedly changed")
    actual_changed_or_answer = 1
    if changed.outputs["answer"][0] == actual_changed_or_answer:
        raise AssertionError("The changed-law contrast failed")
    return {"sessions_checked": sessions, "later_replies_checked": replies,
            "same_native_inputs_source_reads_and_outputs": True,
            "prepared_native_transition_formula": "3 + sum(n+4)",
            "direct_native_transition_formula": "7 + sum(22+7*n+2*j)",
            "original_controller_states": len(direct["code"]),
            "prepared_controller_states": len(prepared["code"]),
            "original_surface_cells": original_model["glyph_cells"],
            "prepared_surface_cells": prepared_model["glyph_cells"],
            "prepared_tape_bits": 1,
            "prepared_witness_storage": "The a component of the current controller-state identity",
            "changed_law_old_xor_x3": 0,
            "changed_law_new_or_x3": 1,
            "prepared_printed_replay": printed,
            **verify_routes(prepared)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    results = audit()
    if args.write is not None:
        args.write.mkdir(parents=True, exist_ok=True)
        controller = period_controller()
        write_json(args.write / "prepared-period-controller.json", controller)
        results["renderer"] = render_svg(controller, args.write / "prepared-period-worksheet.svg")
        write_json(args.write / "prepared-period-comparison.json", results)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
