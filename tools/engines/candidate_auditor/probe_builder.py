#!/usr/bin/env python3
"""Write the public Q100 probes and their hand-derived expected facts.

This module does not import the auditor, run the auditor, or derive expectations
from an auditor report.  Every value in EXPECTED is a literal mathematical
expectation.  Its only dependencies are Python's standard library.
"""

from copy import deepcopy
import json
from pathlib import Path
import sys


def x(index):
    return ["x", index]


def v(index):
    return ["v", index]


def t(index):
    return ["t", index]


def candidate(identifier, contract, axes, universe):
    """Supply every schema field, including every unused optional declaration."""
    return {
        "schema": "q100.candidate/1",
        "id": identifier,
        "contract": contract,
        "space": {"axes": deepcopy(axes), "ambient": True, "legal": True},
        "universe": deepcopy(universe),
        "semantic": [x(0)],
        "task": [x(0)],
        "laws": [],
        "local": None,
        "repair": None,
        "observation": [x(0)],
        "geometry": [x(0)],
        "base": [x(0)],
        "grid": "1",
        "viewport": ["-1", "2"],
        "modalities": [],
        "cues": [],
        "gestures": [],
        "views": [],
        "coupled": [],
        "symmetries": [],
    }


BIT_SQUARE_UNIVERSE = [
    {"semantic": ["0", "0"], "task": ["0"]},
    {"semantic": ["0", "1"], "task": ["0"]},
    {"semantic": ["1", "0"], "task": ["1"]},
    {"semantic": ["1", "1"], "task": ["1"]},
]


def algebra_pair():
    intrinsic = candidate(
        "algebra.intrinsic", "q100.probe.algebra-diagonal/1",
        [["0", "1"], ["0", "1"], ["0", "1"]], BIT_SQUARE_UNIVERSE,
    )
    intrinsic["space"]["ambient"] = ["eq", x(1), x(0)]
    intrinsic["semantic"] = [x(0), x(2)]
    intrinsic["laws"] = [{"id": "result_matches_input", "test": ["eq", x(1), x(0)]}]
    intrinsic["observation"] = [x(0), x(2)]
    intrinsic["geometry"] = [x(0), x(2)]
    intrinsic["modalities"] = [{"id": "numeric", "observation": [x(0)]}]
    table = deepcopy(intrinsic)
    table["id"] = "algebra.table"
    table["space"]["ambient"] = [
        "eq", x(1),
        ["lookup", [x(0)], [[["0"], "0"], [["1"], "1"]], "0"],
    ]
    return bundle([table, intrinsic], [[table["id"], intrinsic["id"]]])


def coincidence_pair():
    drag = candidate(
        "coincidence.drag", "q100.probe.coincidence/1",
        [["0", "1"], ["0", "1"]], BIT_SQUARE_UNIVERSE,
    )
    drag["semantic"] = [x(0), x(1)]
    drag["laws"] = [{
        "id": "phase_binary",
        "test": ["eq", ["*", x(1), ["-", "1", x(1)]], "0"],
    }]
    drag["observation"] = [["*", x(0), x(1)]]
    drag["geometry"] = [x(0), x(1)]
    drag["modalities"] = [{"id": "numeric", "observation": [x(0)]}]
    drag["cues"] = [
        {"id": "coincidence", "test": ["eq", x(1), "0"], "meaning": ["eq", x(0), "0"]},
        {"id": "positive_output", "test": ["eq", ["*", x(0), x(1)], "1"], "meaning": ["eq", x(0), "1"]},
        {"id": "zero_fiber", "test": ["eq", x(0), "0"], "meaning": ["eq", x(0), "0"]},
    ]
    drag["gestures"] = [{
        "id": "toggle", "guard": True, "next": [x(0), ["-", "1", x(1)]],
    }]
    static = deepcopy(drag)
    static["id"] = "coincidence.static"
    static["gestures"][0]["guard"] = False
    return bundle([static, drag], [[static["id"], drag["id"]]])


def history_pair():
    universe = [
        {"semantic": ["0", "0"], "task": ["0", "0"]},
        {"semantic": ["0", "1"], "task": ["0", "1"]},
        {"semantic": ["1", "0"], "task": ["1", "0"]},
        {"semantic": ["1", "1"], "task": ["1", "1"]},
    ]
    cycle = candidate(
        "history.cycle", "q100.probe.finite-base-return/1",
        [["0", "1"], ["0", "1"]], universe,
    )
    cycle["semantic"] = [x(0), x(1)]
    cycle["task"] = [x(0), x(1)]
    cycle["laws"] = [{
        "id": "phase_binary",
        "test": ["eq", ["*", x(1), ["-", "1", x(1)]], "0"],
    }]
    cycle["observation"] = [["*", x(0), x(1)]]
    cycle["geometry"] = [x(0), x(1)]
    cycle["base"] = [x(1)]
    cycle["modalities"] = [{"id": "numeric", "observation": [x(0), x(1)]}]
    cycle["cues"] = [{
        "id": "lit", "test": ["eq", ["*", x(0), x(1)], "1"],
        "meaning": ["and", ["eq", x(0), "1"], ["eq", x(1), "1"]],
    }]
    cycle["gestures"] = [{
        "id": "step", "guard": True,
        "next": [["if", ["eq", x(1), "1"], ["-", "1", x(0)], x(0)], ["-", "1", x(1)]],
    }]
    reset = deepcopy(cycle)
    reset["id"] = "history.reset"
    reset_bit = ["if", ["eq", ["*", x(0), x(1)], "1"], "0", "1"]
    reset["gestures"][0]["next"] = [deepcopy(reset_bit), deepcopy(reset_bit)]
    return bundle([reset, cycle], [[reset["id"], cycle["id"]]])


def coupling_pair():
    compact = candidate(
        "coupled.compact", "q100.probe.coupling-conditioning/1",
        [["0", "1"], ["0", "1"], ["0", "1"]], BIT_SQUARE_UNIVERSE,
    )
    product_law = ["eq", x(2), ["*", x(0), x(1)]]
    compact["space"]["ambient"] = deepcopy(product_law)
    compact["space"]["legal"] = deepcopy(product_law)
    compact["semantic"] = [x(0), x(1)]
    compact["laws"] = [{"id": "product_result", "test": deepcopy(product_law)}]
    compact["repair"] = [x(0), x(1), ["*", x(0), x(1)]]
    compact["observation"] = [x(2)]
    compact["geometry"] = [["/", x(0), "4"], ["/", x(1), "4"]]
    compact["modalities"] = [{"id": "numeric", "observation": [x(0)]}]
    compact["cues"] = [{
        "id": "lit", "test": ["eq", x(2), "1"], "meaning": ["eq", x(0), "1"],
    }]
    compact["views"] = [
        {"id": "phase", "project": [x(1)], "repair": [v(0)]},
        {"id": "result", "project": [x(2)], "repair": [v(0)]},
    ]
    compact["coupled"] = [{
        "id": "phase_toggle", "view": "phase", "guard": True,
        "request": [["-", "1", v(0)]],
        "lift": [x(0), t(0), ["*", x(0), t(0)]], "anchors": [x(0)],
    }]
    spread = deepcopy(compact)
    spread["id"] = "coupled.spread"
    spread["space"]["ambient"] = True
    spread["geometry"] = [x(0), x(1)]
    return bundle([compact, spread], [[compact["id"], spread["id"]]])


def stabilizer_probe():
    example = candidate(
        "stabilizer.reflection", "q100.probe.stabilizer-reflection/1",
        [["-1", "0", "1"]], [
            {"semantic": ["-1"], "task": ["1"]},
            {"semantic": ["0"], "task": ["0"]},
            {"semantic": ["1"], "task": ["1"]},
        ],
    )
    radius = ["*", x(0), x(0)]
    example["task"] = [deepcopy(radius)]
    example["laws"] = [{"id": "nonnegative_radius", "test": ["le", "0", deepcopy(radius)]}]
    example["observation"] = [deepcopy(radius)]
    example["viewport"] = ["-2", "2"]
    example["modalities"] = [{"id": "numeric", "observation": [x(0)]}]
    example["views"] = [{"id": "radius", "project": [deepcopy(radius)], "repair": [v(0)]}]
    example["coupled"] = [{
        "id": "open", "view": "radius", "guard": ["eq", v(0), "0"],
        "request": ["1"], "lift": [["if", ["eq", t(0), "0"], "0", "1"]],
        "anchors": [],
    }]
    example["symmetries"] = [{"id": "reflection", "next": [["-", x(0)]]}]
    return bundle([example], [])


def bundle(candidates, comparisons):
    return {"schema": "q100.bundle/1", "candidates": candidates, "comparisons": comparisons}


# These constants are derived in PROBES.md.  They intentionally do not reproduce
# an engine report schema: they are an independent list of mathematical facts.
EXPECTED = {
    "schema": "q100.probe-expectations/1",
    "provenance": "Hand-derived finite mathematics; not produced from audit outputs.",
    "pair_verdicts": {
        "01_table_vs_intrinsic.json": "right_dominates",
        "02_static_vs_drag.json": "right_dominates",
        "03_history_vs_reset.json": "right_dominates",
        "04_coupling_conditioning.json": "incomparable",
    },
    "candidates": {
        "algebra.table": {
            "ambient_states": [["0", "0", "0"], ["0", "0", "1"], ["1", "1", "0"], ["1", "1", "1"]],
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": [], "L": [], "E": ["result_matches_input"], "U": []},
            "table_free": False, "runtime_lookup_count": 1,
            "partitions": {"E0": [[0], [1], [2], [3]], "E1": [[0], [1], [2], [3]], "E2": [[0], [1], [2], [3]], "E3": [[0], [1], [2], [3]]},
            "strict_boundaries": [],
            "invariant_atoms": [[0], [1], [2], [3]],
            "observable_invariant_atoms": [[0], [1], [2], [3]],
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": True, "numeric": True, "snapped_geometry": True},
        },
        "algebra.intrinsic": {
            "ambient_states": [["0", "0", "0"], ["0", "0", "1"], ["1", "1", "0"], ["1", "1", "1"]],
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["result_matches_input"], "L": [], "E": [], "U": []},
            "table_free": True, "runtime_lookup_count": 0,
            "partitions": {"E0": [[0], [1], [2], [3]], "E1": [[0], [1], [2], [3]], "E2": [[0], [1], [2], [3]], "E3": [[0], [1], [2], [3]]},
            "strict_boundaries": [],
            "invariant_atoms": [[0], [1], [2], [3]],
            "observable_invariant_atoms": [[0], [1], [2], [3]],
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": True, "numeric": True, "snapped_geometry": True},
        },
        "coincidence.static": {
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["phase_binary"], "L": [], "E": [], "U": []},
            "table_free": True,
            "partitions": {"E0": [[0, 1, 2], [3]], "E1": [[0, 1, 2], [3]], "E2": [[0, 1, 2], [3]], "E3": [[0, 1, 2], [3]]},
            "strict_boundaries": [],
            "reachability": [[0], [1], [2], [3]],
            "invariant_atoms": [[0], [1], [2], [3]],
            "observable_invariant_atoms": [[0, 1, 2], [3]],
            "cue_warrant_failures": {"coincidence": [2], "positive_output": [], "zero_fiber": []},
            "cue_classes": {"coincidence": {"0": "Incidental", "2": "Incidental"}, "positive_output": {"3": "Discriminative"}, "zero_fiber": {"0": "Discriminative", "1": "Discriminative"}},
            "minimal_task_certificates": {"0": [["zero_fiber"]], "1": [["zero_fiber"]], "2": [], "3": [["positive_output"]]},
            "cue_refutations": {"coincidence": [], "positive_output": [], "zero_fiber": []},
            "cue_unrefuted": {"coincidence": [0, 2], "positive_output": [3], "zero_fiber": [0, 1]},
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": True},
            "raw_task_collisions": [[0, 2], [1, 2]],
        },
        "coincidence.drag": {
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["phase_binary"], "L": [], "E": [], "U": []},
            "table_free": True,
            "partitions": {"E0": [[0, 1, 2], [3]], "E1": [[0, 1], [2], [3]], "E2": [[0, 1], [2], [3]], "E3": [[0, 1], [2], [3]]},
            "strict_boundaries": ["E0_E1"],
            "boundary_witness": {"boundary": "E0_E1", "pair": [0, 2], "start": 2, "other": 0, "word": ["g:toggle"], "states": [2, 3], "new_output": ["1"], "other_reachable_outputs": [["0"]]},
            "reachability": [[0, 1], [0, 1], [2, 3], [2, 3]],
            "invariant_atoms": [[0, 1], [2, 3]],
            "observable_invariant_atoms": [[0, 1, 2, 3]],
            "cue_warrant_failures": {"coincidence": [2], "positive_output": [], "zero_fiber": []},
            "cue_classes": {"coincidence": {"0": "Incidental", "2": "Incidental"}, "positive_output": {"3": "Discriminative"}, "zero_fiber": {"0": "Discriminative", "1": "Discriminative"}},
            "minimal_task_certificates": {"0": [["zero_fiber"]], "1": [["zero_fiber"]], "2": [], "3": [["positive_output"]]},
            "cue_refutations": {"coincidence": [{"start": 0, "end": 1, "word": ["g:toggle"], "states": [0, 1]}, {"start": 2, "end": 3, "word": ["g:toggle"], "states": [2, 3]}], "positive_output": [{"start": 3, "end": 2, "word": ["g:toggle"], "states": [3, 2]}], "zero_fiber": []},
            "cue_unrefuted": {"coincidence": [], "positive_output": [], "zero_fiber": [0, 1]},
            "cue_cut_edges": {"coincidence": [[0, 1], [1, 0], [2, 3], [3, 2]], "positive_output": [[2, 3], [3, 2]], "zero_fiber": []},
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": True},
            "raw_task_collisions": [[0, 2], [1, 2]],
        },
        "history.reset": {
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["phase_binary"], "L": [], "E": [], "U": []},
            "table_free": True,
            "partitions": {"E0": [[0, 1, 2], [3]], "E1": [[0, 1, 2], [3]], "E2": [[0, 1, 2], [3]], "E3": [[0, 1, 2], [3]]},
            "strict_boundaries": [],
            "ordinary_step_targets": [3, 3, 3, 0],
            "reachability": [[0, 3], [0, 1, 3], [0, 2, 3], [0, 3]],
            "invariant_atoms": [[0, 1, 2, 3]], "observable_invariant_atoms": [[0, 1, 2, 3]],
            "command_collision": {"command": "g:step", "sources": [0, 1], "target": 3},
            "base_return_words": {"0": None, "1": ["g:step"], "2": ["g:step", "g:step"], "3": None},
            "base_return_endpoints": {"0": None, "1": 3, "2": 0, "3": None},
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": True},
        },
        "history.cycle": {
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["phase_binary"], "L": [], "E": [], "U": []},
            "table_free": True,
            "partitions": {"E0": [[0, 1, 2], [3]], "E1": [[0, 1, 2], [3]], "E2": [[0], [1], [2], [3]], "E3": [[0], [1], [2], [3]]},
            "strict_boundaries": ["E1_E2"],
            "boundary_witness": {"boundary": "E1_E2", "pair": [0, 2], "word": ["g:step"], "left_states": [0, 1], "right_states": [2, 3], "left_records": [["ok", ["0"]]], "right_records": [["ok", ["1"]]]},
            "ordinary_step_targets": [1, 2, 3, 0],
            "reachability": [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]],
            "invariant_atoms": [[0, 1, 2, 3]], "observable_invariant_atoms": [[0, 1, 2, 3]],
            "command_collision": None,
            "base_return_words": {"0": ["g:step", "g:step"], "1": ["g:step", "g:step"], "2": ["g:step", "g:step"], "3": ["g:step", "g:step"]},
            "base_return_endpoints": {"0": 2, "1": 3, "2": 0, "3": 1},
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": True},
        },
        "coupled.compact": {
            "ambient_states": [["0", "0", "0"], ["0", "1", "0"], ["1", "0", "0"], ["1", "1", "1"]],
            "legal_indices": [0, 1, 2, 3], "exact_coverage": True,
            "law_partition": {"A": ["product_result"], "L": [], "E": [], "U": []},
            "table_free": True, "repair_valid": True, "sync_sound": True,
            "partitions": {"E0": [[0, 1, 2], [3]], "E1": [[0, 1, 2], [3]], "E2": [[0, 1, 2], [3]], "E3": [[0, 1], [2], [3]]},
            "strict_boundaries": ["E2_E3"],
            "boundary_witness": {"boundary": "E2_E3", "pair": [0, 2], "word": ["e:phase_toggle"], "left_states": [0, 1], "right_states": [2, 3], "left_records": [["ok", ["0"]]], "right_records": [["ok", ["1"]]]},
            "view_commutation_failures": {"phase": [], "result": []},
            "lens_laws": {"phase_toggle": {"PutGet": True, "GetPut": True, "PutPut": True}},
            "actual_edit_targets": {"0": 1, "1": 0, "2": 3, "3": 2},
            "actual_edit_lift_counts": {"0": "1", "1": "1", "2": "1", "3": "1"},
            "stabilizer_obstructions": [],
            "conditioning": {"task_separation": "1/4", "task_radius": "1/8", "state_separation": "1/4", "grid_margin": "1/4", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "task_separation_pair": [0, 2], "grid_margin_witness": {"state": 1, "coordinate": 1},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": False},
            "raw_task_collisions": [[0, 2], [1, 2]],
            "snapped_task_collisions": [[0, 2], [0, 3], [1, 2], [1, 3]],
        },
        "coupled.spread": {
            "ambient_states": [["0", "0", "0"], ["0", "0", "1"], ["0", "1", "0"], ["0", "1", "1"], ["1", "0", "0"], ["1", "0", "1"], ["1", "1", "0"], ["1", "1", "1"]],
            "legal_indices": [0, 2, 4, 7], "exact_coverage": True,
            "law_partition": {"A": [], "L": [], "E": ["product_result"], "U": []},
            "table_free": True, "repair_valid": True, "sync_sound": False,
            "partitions": {"E0": [[0, 2, 4], [7]], "E1": [[0, 2, 4], [7]], "E2": [[0, 2, 4], [7]], "E3": [[0, 2], [4], [7]]},
            "strict_boundaries": ["E2_E3"],
            "boundary_witness": {"boundary": "E2_E3", "pair": [0, 4], "word": ["e:phase_toggle"], "left_states": [0, 2], "right_states": [4, 7], "left_records": [["ok", ["0"]]], "right_records": [["ok", ["1"]]]},
            "view_commutation_failures": {"phase": [], "result": [1, 3, 5, 6]},
            "least_commutation_failure": {"view": "result", "ambient_index": 1, "ambient_state": ["0", "0", "1"], "project_after_repair": ["0"], "repair_after_project": ["1"]},
            "lens_laws": {"phase_toggle": {"PutGet": True, "GetPut": True, "PutPut": True}},
            "actual_edit_targets": {"0": 2, "2": 0, "4": 7, "7": 4},
            "actual_edit_lift_counts": {"0": "1", "2": "1", "4": "1", "7": "1"},
            "stabilizer_obstructions": [],
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "1", "voronoi_margin": "0"},
            "task_separation_pair": [0, 4], "grid_margin_witness": {"state": 0, "coordinate": 0},
            "voronoi_witness": {"ambient_index": 3, "selected": 2, "competitor": 7},
            "adequacy": {"raw": False, "numeric": True, "snapped_geometry": True},
            "raw_task_collisions": [[0, 4], [2, 4]], "snapped_task_collisions": [],
        },
        "stabilizer.reflection": {
            "ambient_states": [["-1"], ["0"], ["1"]], "legal_indices": [0, 1, 2], "exact_coverage": True,
            "law_partition": {"A": ["nonnegative_radius"], "L": [], "E": [], "U": []},
            "table_free": True,
            "partitions": {"E0": [[0, 2], [1]], "E1": [[0, 2], [1]], "E2": [[0, 2], [1]], "E3": [[0, 2], [1]]},
            "strict_boundaries": [],
            "view_commutation_failures": {"radius": []},
            "lens_laws": {"open": {"PutGet": True, "GetPut": False, "PutPut": True}},
            "getput_failure_starts": [0],
            "group_permutations": [[0, 1, 2], [2, 1, 0]],
            "actual_edit": {"start": 1, "target": ["1"], "result": 2, "admissible_lifts": [0, 2], "fixed_lifts": [], "ambiguous": True, "obstruction": True},
            "conditioning": {"task_separation": "1", "task_radius": "1/2", "state_separation": "1", "grid_margin": "1/2", "drag_clearance": "inf", "voronoi_margin": "1/2"},
            "adequacy": {"raw": True, "numeric": True, "snapped_geometry": True},
        },
    },
    "opposing_coordinates": {
        "04_coupling_conditioning.json": {
            "left_better": ["A", "A+L", "sync_sound", "drag_clearance", "voronoi_margin"],
            "right_better": ["task_radius", "grid_margin", "adequate_modalities"],
        },
    },
}


REQUIRED_FIELDS = {
    "schema", "id", "contract", "space", "universe", "semantic", "task", "laws", "local",
    "repair", "observation", "geometry", "base", "grid", "viewport", "modalities", "cues",
    "gestures", "views", "coupled", "symmetries",
}


def validate_builder_contract(document):
    """Check construction mistakes without pretending to replace the auditor."""
    by_id = {}
    for item in document["candidates"]:
        if set(item) != REQUIRED_FIELDS:
            raise ValueError("Probe does not provide precisely the candidate field set")
        if item["id"] in by_id:
            raise ValueError("Repeated candidate ID")
        by_id[item["id"]] = item
    for left_id, right_id in document["comparisons"]:
        left, right = by_id[left_id], by_id[right_id]
        for field in ["contract", "universe", "viewport", "grid"]:
            if left[field] != right[field]:
                raise ValueError("Pair contract mismatch: " + field)
        for field in ["laws", "cues", "modalities", "views", "coupled", "gestures"]:
            if {item["id"] for item in left[field]} != {item["id"] for item in right[field]}:
                raise ValueError("Pair declaration ID mismatch: " + field)


def main(arguments):
    if len(arguments) > 1:
        raise SystemExit("usage: python3 -I probe_builder.py [OUTPUT_DIRECTORY]")
    destination = Path(arguments[0]) if arguments else Path(__file__).resolve().parent / "probes"
    destination.mkdir(parents=True, exist_ok=True)
    documents = {
        "01_table_vs_intrinsic.json": algebra_pair(),
        "02_static_vs_drag.json": coincidence_pair(),
        "03_history_vs_reset.json": history_pair(),
        "04_coupling_conditioning.json": coupling_pair(),
        "05_stabilizer_obstruction.json": stabilizer_probe(),
    }
    for name, document in documents.items():
        validate_builder_contract(document)
        (destination / name).write_text(json.dumps(document, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (destination / "expected.json").write_text(json.dumps(EXPECTED, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Wrote five public probe bundles and independent expected.json to " + str(destination))


if __name__ == "__main__":
    main(sys.argv[1:])
