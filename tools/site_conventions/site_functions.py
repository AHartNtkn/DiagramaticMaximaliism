"""Independent finite-algebra and physical-gate checks for uniform site conventions."""
from __future__ import annotations

from collections import deque
from itertools import combinations, combinations_with_replacement, product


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
