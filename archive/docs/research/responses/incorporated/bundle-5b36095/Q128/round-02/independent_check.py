#!/usr/bin/env python3
"""Independent exhaustive checks for the native-table graphical synthesis cases.

This file does not import or call convention_synthesis.py.  It infers a physical
binary truth table, when one exists, separately for every nonconstant native
predicate by examining every native operand pair.  It groups the resulting
signatures, enumerates every minimum separating predicate basis and every site
order, checks extent shortcuts, and independently finds shortest NAND circuits.

Run fixtures.py first, then run this script.  Default output is the complete
JSON report beside this script.  The native source files contain no code,
primitive assignment, predicate list, geometry, or selection-transport rule.
"""

from __future__ import annotations

import argparse
from collections import deque
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path


TRUTH_NAMES = {
    0: "false", 1: "NOR", 2: "not-left-and-right", 3: "not-left",
    4: "left-and-not-right", 5: "not-right", 6: "XOR", 7: "NAND",
    8: "AND", 9: "XNOR", 10: "right", 11: "left-implies-right",
    12: "left", 13: "right-implies-left", 14: "OR", 15: "true",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def validate_source(source: dict) -> None:
    require(type(source) is dict and set(source) == {"elements", "operations"}, "Source has fields outside the native schema")
    elements = source["elements"]
    require(type(elements) is list and bool(elements), "At least one native element is required")
    require(all(type(x) is str and x for x in elements), "Native IDs must be nonempty strings")
    require(len(set(elements)) == len(elements), "Native IDs must be distinct")
    n = len(elements)
    names = []
    require(type(source["operations"]) is list, "Native operations must be a list")
    for operation in source["operations"]:
        require(type(operation) is dict and set(operation) == {"name", "table"}, "Operation has extra fields")
        require(type(operation["name"]) is str and bool(operation["name"]), "Native operation names must be nonempty strings")
        require(type(operation["table"]) is list and len(operation["table"]) == n * n, "Native binary table has the wrong length")
        require(all(type(x) is int and 0 <= x < n for x in operation["table"]), "Bad native target index")
        names.append(operation["name"])
    require(len(set(names)) == len(names), "Native operations must have distinct names")


def native(source: dict, operation: str, left: int, right: int) -> int:
    table = next(op["table"] for op in source["operations"] if op["name"] == operation)
    return table[left * len(source["elements"]) + right]


def predicate_value(mask: int, element: int) -> int:
    return (mask >> element) & 1


def truth_value(table: int, left: int, right: int) -> int:
    return (table >> (2 * left + right)) & 1


def figure_row(mask: int, width: int) -> str:
    """Physical site zero is printed on the left; this is not binary numeral order."""
    return "".join(str((mask >> site) & 1) for site in range(width))


def occupied_extent(mask: int) -> int:
    return mask.bit_length()


def encode(predicate_order: tuple[int, ...], element: int) -> int:
    return sum(predicate_value(predicate, element) << site for site, predicate in enumerate(predicate_order))


def apply_truth(table: int, left: int, right: int, width: int) -> int:
    return sum(
        truth_value(table, (left >> site) & 1, (right >> site) & 1) << site
        for site in range(width)
    )


def shortest_nand_programs() -> tuple[dict[int, dict], dict]:
    """Breadth-first search of available-function sets gives exact gate minima."""
    # Truth-table bits are ordered (0,0),(0,1),(1,0),(1,1).
    initial = frozenset({12, 10})
    queue = deque([(initial, ())])
    visited = {initial}
    raw = {12: (), 10: ()}
    depths = {0: 1}
    while queue and len(raw) < 16:
        available, gates = queue.popleft()
        for left, right in combinations_with_replacement(sorted(available), 2):
            result = 15 ^ (left & right)
            if result in available:
                continue
            extended = gates + ((left, right, result),)
            raw.setdefault(result, extended)
            successor = available | {result}
            if successor not in visited:
                visited.add(successor)
                queue.append((successor, extended))
                depths[len(extended)] = depths.get(len(extended), 0) + 1
    require(len(raw) == 16, "NAND search did not reach all binary truth functions")
    programs = {}
    for target, semantic_gates in raw.items():
        reference = {12: 0, 10: 1}
        gates = []
        for left, right, result in semantic_gates:
            gates.append([reference[left], reference[right]])
            reference[result] = len(gates) + 1
        program = {
            "truth_table": target,
            "gates": gates,
            "output": reference[target],
            "gate_count": len(gates),
        }
        for left, right in product((0, 1), repeat=2):
            output, _ = run_nand(program, left, right, 1)
            require(output == truth_value(target, left, right), "Invalid NAND program")
        programs[target] = program
    expected = {8: 2, 14: 3, 6: 4, 9: 5}
    require({table: programs[table]["gate_count"] for table in expected} == expected, "Unexpected NAND optima")
    return programs, {
        "distinct_available_function_sets_visited": len(visited),
        "visited_sets_by_depth": depths,
        "truth_functions_reached": len(programs),
        "minimal_gate_counts": {TRUTH_NAMES[table]: programs[table]["gate_count"] for table in sorted(programs)},
    }


def run_nand(program: dict, left: int, right: int, width: int) -> tuple[int, list[dict]]:
    full = (1 << width) - 1
    registers = [left, right]
    trace = []
    for offset, (first, second) in enumerate(program["gates"]):
        require(0 <= first < len(registers) and 0 <= second < len(registers), "Gate references a future wire")
        result = full ^ (registers[first] & registers[second])
        registers.append(result)
        trace.append({
            "wire": offset + 2,
            "inputs": [first, second],
            "input_rows": [figure_row(registers[first], width), figure_row(registers[second], width)],
            "output_row": figure_row(result, width),
        })
    return registers[program["output"]], trace


def infer_signature(source: dict, use: list[str], predicate: int) -> tuple[int, ...] | None:
    n = len(source["elements"])
    signature = []
    for operation in use:
        bins = [set() for _ in range(4)]
        for left in range(n):
            for right in range(n):
                slot = 2 * predicate_value(predicate, left) + predicate_value(predicate, right)
                bins[slot].add(predicate_value(predicate, native(source, operation, left, right)))
        # A nonconstant predicate takes both bit values, so all four bins occur.
        require(all(bins), "A nonconstant predicate unexpectedly misses a Boolean operand pair")
        if any(len(values) != 1 for values in bins):
            return None
        signature.append(sum(next(iter(values)) << slot for slot, values in enumerate(bins)))
    return tuple(signature)


def separates(predicates: tuple[int, ...], n: int) -> bool:
    return len({tuple(predicate_value(predicate, x) for predicate in predicates) for x in range(n)}) == n


def minimum_bases(predicates: list[int], n: int) -> list[tuple[int, ...]]:
    for size in range(len(predicates) + 1):
        result = [basis for basis in combinations(predicates, size) if separates(basis, n)]
        if result:
            return result
    return []


def extent_shortcuts(source: dict, use: list[str], codes: list[int]) -> dict[str, list[str]]:
    n = len(codes)
    selectors = {
        "choose-longer-extent": lambda a, b: a if occupied_extent(a) >= occupied_extent(b) else b,
        "choose-shorter-extent": lambda a, b: a if occupied_extent(a) <= occupied_extent(b) else b,
    }
    return {
        operation: [
            name for name, choose in selectors.items()
            if all(
                choose(codes[left], codes[right]) == codes[native(source, operation, left, right)]
                for left in range(n) for right in range(n)
            )
        ]
        for operation in use
    }


def analyze(source: dict, use: list[str], programs: dict[int, dict]) -> dict:
    validate_source(source)
    available = {operation["name"] for operation in source["operations"]}
    require(type(use) is list and all(type(name) is str and name in available for name in use)
            and len(set(use)) == len(use), "Bad native-use list")
    n = len(source["elements"])
    groups: dict[tuple[int, ...], list[int]] = {}
    rejected = 0
    for predicate in range(1, (1 << n) - 1):
        signature = infer_signature(source, use, predicate)
        if signature is None:
            rejected += 1
        else:
            groups.setdefault(signature, []).append(predicate)
    if n == 1:
        groups = {signature: [] for signature in product(range(16), repeat=len(use))}
    entries = []
    for signature, predicates in sorted(groups.items()):
        bases = minimum_bases(predicates, n)
        if not bases:
            continue
        families = []
        for basis in bases:
            layouts = []
            for order in permutations(basis):
                codes = [encode(order, x) for x in range(n)]
                require(len(set(codes)) == n, "Code is not injective")
                shortcuts = extent_shortcuts(source, use, codes)
                for operation, table in zip(use, signature):
                    for left in range(n):
                        for right in range(n):
                            require(
                                apply_truth(table, codes[left], codes[right], len(order))
                                == codes[native(source, operation, left, right)],
                                "Physical operation does not commute with native operation",
                            )
                layouts.append({
                    "predicate_order": list(order),
                    "native_codes": codes,
                    "native_rows": [figure_row(code, len(order)) for code in codes],
                    "total_occupied_extent": sum(occupied_extent(code) for code in codes),
                    "total_ink": sum(code.bit_count() for code in codes),
                    "extent_shortcuts": shortcuts,
                    "operation_costs": {
                        operation: min(programs[table]["gate_count"], 1)
                        if shortcuts[operation] else programs[table]["gate_count"]
                        for operation, table in zip(use, signature)
                    },
                })
            best = min(layout["total_occupied_extent"] for layout in layouts)
            families.append({
                "basis": list(basis),
                "all_layout_count": len(layouts),
                "minimum_occupied_extent": best,
                "all_layouts": layouts,
                "minimum_layouts": [layout for layout in layouts if layout["total_occupied_extent"] == best],
            })
        compatible_constants = [
            value for value in (0, 1)
            if all(truth_value(table, value, value) == value for table in signature)
        ]
        entries.append({
            "signature": dict(zip(use, signature)),
            "signature_names": {operation: TRUTH_NAMES[table] for operation, table in zip(use, signature)},
            "nand_gate_counts": {operation: programs[table]["gate_count"] for operation, table in zip(use, signature)},
            "nonconstant_predicate_count": len(predicates),
            "nonconstant_predicates": predicates,
            "predicate_true_sets": [
                [source["elements"][x] for x in range(n) if predicate_value(predicate, x)]
                for predicate in predicates
            ],
            "compatible_constant_values": compatible_constants,
            "total_compatible_predicates": len(predicates) + len(compatible_constants),
            "minimum_basis_size": len(bases[0]),
            "minimum_basis_count": len(bases),
            "families": families,
        })
    return {
        "native_elements": source["elements"],
        "use": use,
        "nonconstant_predicates_examined": (1 << n) - 2,
        "predicates_without_uniform_signature": rejected,
        "separating_signature_count": len(entries),
        "signatures": entries,
    }


def by_signature(result: dict, *tables: int) -> dict:
    expected = dict(zip(result["use"], tables))
    return next(entry for entry in result["signatures"] if entry["signature"] == expected)


def check_expected_counts(results: dict) -> None:
    for name in ("chain4", "boolean3"):
        result = results[name]
        require(result["separating_signature_count"] == 2, f"Wrong {name} signature count")
        for entry in result["signatures"]:
            require(entry["nonconstant_predicate_count"] == 3, f"Wrong {name} predicate count")
            require(entry["total_compatible_predicates"] == 5, f"Wrong {name} constant count")
            require((entry["minimum_basis_size"], entry["minimum_basis_count"]) == (3, 1), f"Wrong {name} basis count")
    for entry in results["chain4"]["signatures"]:
        family = entry["families"][0]
        require(family["minimum_occupied_extent"] == 6 and len(family["minimum_layouts"]) == 1, "Wrong chain layout optimum")
        require(family["minimum_layouts"][0]["operation_costs"] == {"f": 1, "g": 1}, "Chain extent shortcuts failed")
    for entry in results["boolean3"]["signatures"]:
        family = entry["families"][0]
        require(family["minimum_occupied_extent"] == 17 and len(family["minimum_layouts"]) == 6, "Wrong Boolean layout optimum")
        require(all(not values for layout in family["all_layouts"] for values in layout["extent_shortcuts"].values()), "False Boolean extent shortcut")
    require(by_signature(results["boolean3"], 14, 8)["nand_gate_counts"] == {"f": 3, "g": 2}, "Wrong positive Boolean costs")
    require(by_signature(results["boolean3"], 8, 14)["nand_gate_counts"] == {"f": 2, "g": 3}, "Wrong dual Boolean costs")
    group = results["klein4"]
    require(group["separating_signature_count"] == 2, "Wrong Klein signature count")
    for entry in group["signatures"]:
        require(entry["nonconstant_predicate_count"] == 3 and entry["total_compatible_predicates"] == 4, "Wrong Klein predicate count")
        require((entry["minimum_basis_size"], entry["minimum_basis_count"]) == (2, 3), "Wrong Klein basis count")
        require(all(family["minimum_occupied_extent"] == 5 and len(family["minimum_layouts"]) == 2 for family in entry["families"]), "Wrong Klein layouts")
        require(all(not values for family in entry["families"] for layout in family["all_layouts"] for values in layout["extent_shortcuts"].values()), "False Klein extent shortcut")
    require(by_signature(group, 6)["nand_gate_counts"] == {"f": 4}, "Wrong XOR cost")
    require(by_signature(group, 9)["nand_gate_counts"] == {"f": 5}, "Wrong XNOR cost")
    require(results["m3_both"]["separating_signature_count"] == 0, "M3 incorrectly received a faithful both-operation convention")
    only = results["m3_join_only"]
    require(only["separating_signature_count"] == 2, "Wrong M3 join-only signatures")
    for entry in only["signatures"]:
        require(entry["nonconstant_predicate_count"] == 4 and entry["total_compatible_predicates"] == 6, "Wrong M3 join-only predicates")
        require((entry["minimum_basis_size"], entry["minimum_basis_count"]) == (3, 1), "Wrong M3 join-only basis")
        require(len(entry["families"][0]["minimum_layouts"]) == 6, "Wrong M3 join-only layouts")
    require(by_signature(only, 14)["families"][0]["minimum_occupied_extent"] == 11, "Wrong M3 positive footprint")
    require(by_signature(only, 8)["families"][0]["minimum_occupied_extent"] == 9, "Wrong M3 dual footprint")


def boolean_probes(source: dict, result: dict, programs: dict[int, dict]) -> dict:
    names = source["elements"]
    index = {name: i for i, name in enumerate(names)}
    # These are native elements, selected for the probe.  Their site meanings
    # are derived from native tests f(atom,x)=x, then checked against the complete
    # independently discovered predicate basis.
    atoms = [index[name] for name in ("e", "g", "h")]
    predicates = tuple(
        sum((native(source, "f", atom, x) == x) << x for x in range(len(names)))
        for atom in atoms
    )
    positive = by_signature(result, 14, 8)
    require(set(predicates) == set(positive["nonconstant_predicates"]), "Native probe predicates are not exactly the synthesized basis")
    codes = [encode(predicates, x) for x in range(len(names))]
    rows = [figure_row(code, 3) for code in codes]
    require(rows == ["110", "000", "111", "101", "100", "011", "010", "001"], "Unexpected aligned Boolean figures")
    inverse = {code: names[x] for x, code in enumerate(codes)}
    left, right = codes[index["a"]], codes[index["f"]]
    join, join_trace = run_nand(programs[14], left, right, 3)
    meet, meet_trace = run_nand(programs[8], left, right, 3)
    require((figure_row(join, 3), inverse[join]) == ("111", "c"), "Wrong graphical join")
    require((figure_row(meet, 3), inverse[meet]) == ("010", "g"), "Wrong graphical meet")
    dual_codes = [7 ^ code for code in codes]
    dual_predicates = tuple(((1 << len(names)) - 1) ^ predicate for predicate in predicates)
    require(set(dual_predicates) == set(by_signature(result, 8, 14)["nonconstant_predicates"]), "Complement did not give the dual basis")
    dual_join, dual_join_trace = run_nand(programs[8], dual_codes[index["a"]], dual_codes[index["f"]], 3)
    dual_meet, dual_meet_trace = run_nand(programs[14], dual_codes[index["a"]], dual_codes[index["f"]], 3)
    require(dual_join == dual_codes[index["c"]] and dual_meet == dual_codes[index["g"]], "Dual graphical operations failed")
    preimage = [names[x] for x in range(len(names)) if predicate_value(predicates[0], x)]
    require(preimage == ["a", "c", "d", "e"], "Wrong selected-feature preimage")
    require(native(source, "g", index["a"], index["f"]) == index["g"], "Wrong first quotient counterexample")
    require(native(source, "g", index["e"], index["f"]) == index["b"], "Wrong second quotient counterexample")
    command = [native(source, "f", x, index["e"]) for x in range(len(names))]
    repeated = [command[command[x]] for x in range(len(names))]
    require(command == repeated, "Native P is not idempotent")
    require(command[index["b"]] == index["e"], "Wrong actual-undo separation")
    return {
        "aligned_predicate_order": list(predicates),
        "site_meanings": [f"f({atom},x)=x" for atom in ("e", "g", "h")],
        "positive_rows": dict(zip(names, rows)),
        "negative_rows": {name: figure_row(dual_codes[x], 3) for x, name in enumerate(names)},
        "inputs": {"a": figure_row(left, 3), "f": figure_row(right, 3)},
        "native_join": {"gate_count": programs[14]["gate_count"], "trace": join_trace, "output_row": figure_row(join, 3), "decoded_native_id": inverse[join]},
        "native_meet": {"gate_count": programs[8]["gate_count"], "trace": meet_trace, "output_row": figure_row(meet, 3), "decoded_native_id": inverse[meet]},
        "dual_join": {"trace": dual_join_trace, "output_row": figure_row(dual_join, 3), "decoded_native_id": "c"},
        "dual_meet": {"trace": dual_meet_trace, "output_row": figure_row(dual_meet, 3), "decoded_native_id": "g"},
        "same_native_member_transport": "Complement all three sites; native identity is preserved.",
        "selected_left_feature_preimage": preimage,
        "quotient_counterexample": {"same_feature": ["a", "e"], "right_operand": "f", "meet_results": ["g", "b"]},
        "history_probe": {
            "native_command": "P(x)=f(x,e)",
            "P_effect": [names[x] for x in command],
            "PP_effect": [names[x] for x in repeated],
            "exact_histories": [["P"], ["P", "P"]],
            "prefixes_after_actual_undo": [[], ["P"]],
            "prefix_results_from_b": ["b", "e"],
        },
    }


def concise_summary(results: dict) -> dict:
    return {
        name: [
            {
                "physical_operations": entry["signature_names"],
                "nonconstant_predicates": entry["nonconstant_predicate_count"],
                "all_predicates_including_compatible_constants": entry["total_compatible_predicates"],
                "minimum_sites": entry["minimum_basis_size"],
                "minimum_bases": entry["minimum_basis_count"],
                "minimum_layout_count": sum(len(family["minimum_layouts"]) for family in entry["families"]),
                "minimum_footprints": sorted({family["minimum_occupied_extent"] for family in entry["families"]}),
                "operation_costs_on_minimum_layouts": [family["minimum_layouts"][0]["operation_costs"] for family in entry["families"]],
            }
            for entry in result["signatures"]
        ]
        for name, result in results.items()
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "independent-results.json")
    args = parser.parse_args()
    source_names = ("chain4", "boolean3", "klein4", "m3")
    sources = {name: json.loads((args.source_dir / f"{name}.json").read_text(encoding="utf-8")) for name in source_names}
    programs, nand_summary = shortest_nand_programs()
    results = {
        "chain4": analyze(sources["chain4"], ["f", "g"], programs),
        "boolean3": analyze(sources["boolean3"], ["f", "g"], programs),
        "klein4": analyze(sources["klein4"], ["f"], programs),
        "m3_both": analyze(sources["m3"], ["f", "g"], programs),
        "m3_join_only": analyze(sources["m3"], ["f"], programs),
    }
    check_expected_counts(results)
    probes = boolean_probes(sources["boolean3"], results["boolean3"], programs)
    report = {
        "independence": "No imports or calls to convention_synthesis.py; native tables are exhaustively analyzed independently.",
        "physical_bit_convention": "Site zero is leftmost. Truth-table bit index is 2*left+right.",
        "nand_search": nand_summary,
        "nand_programs": {str(table): programs[table] for table in sorted(programs)},
        "summary": concise_summary(results),
        "cases": results,
        "boolean_figure_and_selection_probes": probes,
        "all_checks_passed": True,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(args.out), "nand_minima": nand_summary["minimal_gate_counts"], "summary": report["summary"], "all_checks_passed": True}, indent=2))


if __name__ == "__main__":
    main()
