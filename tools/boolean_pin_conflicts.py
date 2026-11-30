#!/usr/bin/env python3
"""Compute the sharp conflict-explanation budget for a planar Boolean library.

Python 3.9+; standard library only. This is a Boolean-domain decision procedure.

Input JSON (a file argument, or standard input when omitted or '-'):
  {"domain": [0, 1], "relations": [
    {"name": "OR", "arity": 3, "rows": [[0,0,0],[0,1,1],[1,0,1],[1,1,1]]}
  ]}

The domain field is optional and defaults to [0,1]. Relation names are optional
and default to R1, R2, ...; names must be distinct. Ports in rows are listed in
the prescribed clockwise order. Duplicate rows are accepted and deduplicated.
Empty tables are accepted and ignored: no initially satisfiable diagram can
use an empty relation. Equality junctions of degrees 1, 2, and 3 are implicit.
All certificate port numbers and relation numbers are ONE-BASED.

Commands:
  python3 tools/boolean_pin_conflicts.py library.json
  python3 tools/boolean_pin_conflicts.py --example equality
  python3 tools/boolean_pin_conflicts.py --example C4_positive
  python3 tools/boolean_pin_conflicts.py --example OR_negative --pump 5
  python3 tools/boolean_pin_conflicts.py --example mixed_forbidden --pump 3
  python3 tools/boolean_pin_conflicts.py --example-input C4_positive
  python3 tools/boolean_pin_conflicts.py --self-test

Positive output gives the sharp bound, an explicit threshold NU operation,
an exact preservation check, and a sharpness witness. Negative output gives
complete forcing-layer data and a linear formula for minimal-conflict size.
--pump N additionally constructs the Nth conflict as a wire/box/terminal
incidence list and independently checks feasibility and pin minimality.

Criterion. Enumerate all minimal forbidden partial assignments of basic
relations. Let P and N be the largest all-zero and all-one sizes, respectively
(zero if absent). Let M mean that a mixed forbidden assignment of size >=3
exists. Unboundedness is exactly M or (P>=3 and N>=2) or (N>=3 and P>=2).
Otherwise the sharp bound is max(2,P,N).

Proof. Each minimal forbidden assignment supplies a forcing star: pinning all
but one of its coordinates forces the remaining Boolean coordinate to the
opposite value, and every premise pin is necessary. A mixed assignment of
size >=3 gives a forcing layer with a premise of its own output value and at
least one further premise. Homogeneous assignments of opposite values give
two alternating layers, with positive growth precisely in the two remaining
negative cases. These chains are plane trees with all terminal leaves on the
outer face. A contrary root pin turns each forcing tree into a minimal
conflict. In the other cases the prime clauses are bijunctive or IHS-B+/-;
majority or the stated threshold NU operation preserves every relation.
The NU completion argument bounds all diagrams, including cyclic diagrams.

Reference for the Boolean NU classes and threshold operations (not for this
planar forcing proof): DeHaan, Huang, Lee, APPROX/RANDOM 2025, Remark 40,
https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2025.19 .

The finite verification is exponential; there is no size cutoff or timeout.
Exit codes: 0 success, 2 malformed input/arguments, 1 verification failure.
"""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys


class InputError(ValueError):
    """The JSON does not describe a Boolean relation library."""


class VerificationError(RuntimeError):
    """A certificate or independently checked construction is invalid."""


def require(condition, message):
    if not condition:
        raise VerificationError(message)


@dataclass(frozen=True)
class Relation:
    name: str
    arity: int
    rows: tuple
    duplicate_rows_removed: int = 0


@dataclass(frozen=True)
class Forbidden:
    relation: int
    ports: tuple
    values: tuple
    witnesses: tuple


def parse_library(data):
    if not isinstance(data, dict):
        raise InputError("The top-level JSON value must be an object.")
    unknown = set(data) - {"domain", "relations", "name"}
    if unknown:
        raise InputError("Unknown library fields: " + ", ".join(sorted(unknown)))
    domain = data.get("domain", [0, 1])
    if (not isinstance(domain, list) or len(domain) != 2
            or any(type(x) is not int for x in domain) or set(domain) != {0, 1}):
        raise InputError("This program accepts only the Boolean domain [0,1].")
    if "name" in data and not isinstance(data["name"], str):
        raise InputError("The optional library name must be a string.")
    entries = data.get("relations")
    if not isinstance(entries, list):
        raise InputError("The library must have a 'relations' array.")
    relations = []
    names = set()
    for index, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            raise InputError(f"Relation {index} must be an object.")
        unknown = set(entry) - {"name", "arity", "rows"}
        if unknown:
            raise InputError(f"Relation {index} has unknown fields: "
                             + ", ".join(sorted(unknown)))
        name = entry.get("name", f"R{index}")
        if not isinstance(name, str) or not name:
            raise InputError(f"Relation {index} must have a nonempty string name.")
        if name in names:
            raise InputError(f"Duplicate relation name: {name}")
        names.add(name)
        arity = entry.get("arity")
        if type(arity) is not int or arity < 1:
            raise InputError(f"Relation {name}: arity must be a positive integer.")
        table = entry.get("rows")
        if not isinstance(table, list):
            raise InputError(f"Relation {name}: rows must be an array.")
        rows = set()
        for row_number, row in enumerate(table, 1):
            if not isinstance(row, list) or len(row) != arity:
                raise InputError(f"Relation {name}, row {row_number}: "
                                 f"expected an array of length {arity}.")
            if any(type(x) is not int or x not in (0, 1) for x in row):
                raise InputError(f"Relation {name}, row {row_number}: "
                                 "entries must be integers 0 or 1, not booleans.")
            rows.add(tuple(row))
        relations.append(Relation(name, arity, tuple(sorted(rows)), len(table)-len(rows)))
    return tuple(relations)


def minimal_forbidden(relation, relation_index):
    """Enumerate (1), retaining a full-table witness for each deleted pin."""
    if not relation.rows:
        return []
    projections = {(): {(): relation.rows[0]}}
    result = []
    for size in range(1, relation.arity + 1):
        for ports in combinations(range(relation.arity), size):
            projected = {}
            for row in relation.rows:
                projected.setdefault(tuple(row[j] for j in ports), row)
            projections[ports] = projected
            for values in product((0, 1), repeat=size):
                if values in projected:
                    continue
                witnesses = []
                for deleted in range(size):
                    smaller_ports = ports[:deleted] + ports[deleted+1:]
                    smaller_values = values[:deleted] + values[deleted+1:]
                    witness = projections[smaller_ports].get(smaller_values)
                    if witness is None:
                        break
                    witnesses.append(witness)
                else:
                    result.append(Forbidden(relation_index, ports, values, tuple(witnesses)))
    return result


def verify_forbidden(relations, forbidden):
    relation = relations[forbidden.relation]
    require(bool(relation.rows), "Forbidden-assignment witness uses an empty table.")
    require(len(forbidden.ports) == len(forbidden.values) == len(forbidden.witnesses),
            "Forbidden-assignment certificate has inconsistent lengths.")
    require(not any(all(row[j] == a for j, a in zip(forbidden.ports, forbidden.values))
                    for row in relation.rows), "The claimed forbidden assignment is feasible.")
    for deleted, row in enumerate(forbidden.witnesses):
        require(row in relation.rows, "A deletion witness is not in its relation table.")
        for position, (port, value) in enumerate(zip(forbidden.ports, forbidden.values)):
            require(row[port] == (1-value if position == deleted else value),
                    "A deletion witness does not flip exactly its designated pinned coordinate.")


def forbidden_json(relations, forbidden):
    verify_forbidden(relations, forbidden)
    relation = relations[forbidden.relation]
    return {
        "relation": relation.name,
        "relation_number": forbidden.relation + 1,
        "ports": [port + 1 for port in forbidden.ports],
        "values": list(forbidden.values),
        "capped_ports": [port + 1 for port in range(relation.arity)
                         if port not in forbidden.ports],
        "deletion_witness_rows": [
            {"deleted_port": port + 1, "row": list(row)}
            for port, row in zip(forbidden.ports, forbidden.witnesses)
        ],
    }


def check_threshold_preservation(relation, arity, threshold):
    """Check every row matrix exactly by its capped column-count vector.

    Values beyond the threshold are indistinguishable, so they are merged.
    A predecessor tuple retains an actual counterexample if a check fails.
    """
    if not relation.rows:
        return {"preserves": True, "reachable_final_vectors": 0}
    count_zeros = arity - threshold + 1 < threshold
    cap = arity - threshold + 1 if count_zeros else threshold
    counted_rows = [tuple(1-x if count_zeros else x for x in row)
                    for row in relation.rows]
    states = {(0,) * relation.arity: ()}
    for _ in range(arity):
        next_states = {}
        for counts, witness in states.items():
            for row_number, row in enumerate(counted_rows):
                new = tuple(min(cap, x+y) for x, y in zip(counts, row))
                if new not in next_states:
                    next_states[new] = witness + (row_number,)
        states = next_states
    rows_set = set(relation.rows)
    for counts, witness in states.items():
        output = tuple(int(x < cap) if count_zeros else int(x >= cap) for x in counts)
        if output not in rows_set:
            return {"preserves": False,
                    "counterexample_rows": [list(relation.rows[i]) for i in witness],
                    "output": list(output)}
    return {"preserves": True, "reachable_final_vectors": len(states)}


def make_layer(relations, forbidden, output_position, continuation_position):
    require(output_position != continuation_position, "Layer ports must be distinct.")
    certificate = forbidden_json(relations, forbidden)
    output_value = 1-forbidden.values[output_position]
    input_value = forbidden.values[continuation_position]
    return {
        "relation": relations[forbidden.relation].name,
        "relation_number": forbidden.relation + 1,
        "output_port": forbidden.ports[output_position] + 1,
        "forced_output_value": output_value,
        "continuation_port": forbidden.ports[continuation_position] + 1,
        "required_continuation_value": input_value,
        "side_pins": [
            {"port": port + 1, "value": value}
            for position, (port, value) in enumerate(zip(forbidden.ports, forbidden.values))
            if position not in (output_position, continuation_position)
        ],
        "capped_ports": certificate["capped_ports"],
        "minimal_forbidden_assignment": certificate,
    }


def classify(relations):
    forbidden = [item for index, relation in enumerate(relations)
                 for item in minimal_forbidden(relation, index)]
    for item in forbidden:
        verify_forbidden(relations, item)
    zeros = [item for item in forbidden if all(x == 0 for x in item.values)]
    ones = [item for item in forbidden if all(x == 1 for x in item.values)]
    mixed = [item for item in forbidden if len(item.ports) >= 3 and len(set(item.values)) == 2]
    zero = max(zeros, key=lambda item: len(item.ports), default=None)
    one = max(ones, key=lambda item: len(item.ports), default=None)
    p = 0 if zero is None else len(zero.ports)
    n = 0 if one is None else len(one.ports)
    unbounded = bool(mixed) or (p >= 3 and n >= 2) or (n >= 3 and p >= 2)
    counts = Counter(item.relation for item in forbidden)
    result = {
        "problem": "Boolean planar terminal-pin explanation bound",
        "domain": [0, 1],
        "bounded": not unbounded,
        "sharp_bound": None if unbounded else max(2, p, n),
        "criterion": {"max_all_zero_size": p, "max_all_one_size": n,
                      "mixed_size_at_least_three": bool(mixed),
                      "minimal_forbidden_assignments": len(forbidden)},
        "relations": [
            {"name": relation.name, "arity": relation.arity, "rows": len(relation.rows),
             "duplicate_rows_removed": relation.duplicate_rows_removed,
             "minimal_forbidden_assignments": counts[index]}
            for index, relation in enumerate(relations)
        ],
        "ignored_empty_relations": [relation.name for relation in relations if not relation.rows],
    }
    if unbounded:
        if mixed:
            item = mixed[0]
            continuation = next(i for i, value in enumerate(item.values)
                                if value != item.values[0])
            layers = [make_layer(relations, item, 0, continuation)]
            forced = 1-item.values[0]
            kind = "mixed_assignment"
        else:
            layers = [make_layer(relations, one, 0, 1),
                      make_layer(relations, zero, 0, 1)]
            forced = 1
            kind = "alternating_homogeneous_assignments"
        current = forced
        for layer in layers:
            require(layer["required_continuation_value"] == current,
                    "Forcing layers have incompatible values.")
            current = layer["forced_output_value"]
        require(current == forced, "Forcing layers do not return to their seed value.")
        growth = sum(len(layer["side_pins"]) for layer in layers)
        require(growth > 0, "The claimed pumping construction does not grow.")
        result["pumping"] = {
            "kind": kind,
            "seed_leaf_pin": forced,
            "root_forced_value": forced,
            "root_conflict_pin": 1-forced,
            "layers_inner_to_outer": layers,
            "growth_per_iteration": growth,
            "conflict_size": {"constant": 2, "coefficient": growth,
                              "formula": f"2 + {growth} * iterations"},
            "construction": "Start with one wire and a seed leaf pin. For each iteration, "
                            "apply the listed layers in order: join the previous output wire "
                            "to the continuation port, add the side pins, and cap unused ports. "
                            "Finally add the root conflict pin. Each box keeps its original "
                            "clockwise port order; the box incidence graph is a chain.",
        }
        result["verification"] = {"forbidden_assignments_checked_against_tables": True,
                                  "forcing_cycle_checked": True}
        return result
    bound = result["sharp_bound"]
    threshold = bound if n >= 3 else 2
    family = "majority" if bound == 2 else "threshold"
    checks = [check_threshold_preservation(relation, bound + 1, threshold)
              for relation in relations]
    require(all(check["preserves"] for check in checks),
            "The proposed NU operation failed its exact preservation check: " + repr(checks))
    require(2 <= threshold <= bound, "The proposed threshold operation is not NU.")
    result["near_unanimity"] = {
        "family": family, "arity": bound + 1, "threshold": threshold,
        "definition": f"Return 1 iff at least {threshold} of the {bound+1} inputs equal 1.",
    }
    sharp = max(forbidden, key=lambda item: len(item.ports), default=None)
    result["sharpness_witness"] = (
        {"kind": "single_box_projection", "pins": len(sharp.ports),
         "assignment": forbidden_json(relations, sharp)}
        if sharp is not None and len(sharp.ports) > 2 else
        {"kind": "equality_wire", "pins": 2,
         "terminal_values": [0, 1], "description": "Pin the two ends of one wire differently."}
    )
    result["verification"] = {
        "forbidden_assignments_checked_against_tables": True,
        "nu_preserves_all_tables": True,
        "nu_check_method": "Exact dynamic program over capped column counts for all input-row matrices.",
        "nu_table_checks": [{"relation": relation.name, **check}
                            for relation, check in zip(relations, checks)],
    }
    return result


def build_conflict(relations, pumping, iterations):
    """Expand the returned recipe into an explicit finite diagram."""
    if type(iterations) is not int or iterations < 0:
        raise InputError("The pumping iteration count must be a nonnegative integer.")
    wires, boxes, terminals, caps, pins = [], [], [], [], []

    def new_wire():
        wire = f"w{len(wires)}"
        wires.append(wire)
        return wire

    def pin_terminal(wire, value, role):
        terminal = f"t{len(terminals)}"
        terminals.append({"name": terminal, "wire": wire, "role": role})
        pins.append({"terminal": terminal, "value": value})

    output = new_wire()
    pin_terminal(output, pumping["seed_leaf_pin"], "seed")
    for _ in range(iterations):
        for layer in pumping["layers_inner_to_outer"]:
            relation = relations[layer["relation_number"]-1]
            continuation = layer["continuation_port"]-1
            scope = [output if port == continuation else new_wire()
                     for port in range(relation.arity)]
            boxes.append({"name": f"b{len(boxes)}", "relation": relation.name,
                          "relation_number": layer["relation_number"], "ports": scope})
            for pin in layer["side_pins"]:
                pin_terminal(scope[pin["port"]-1], pin["value"], "side")
            caps.extend(scope[port-1] for port in layer["capped_ports"])
            output = scope[layer["output_port"]-1]
    pin_terminal(output, pumping["root_conflict_pin"], "root")
    require(len(pins) == 2 + iterations*pumping["growth_per_iteration"],
            "Expanded pin count does not match the pumping formula.")
    return {"iterations": iterations, "wires": wires, "boxes": boxes,
            "terminals": terminals, "caps": caps, "pins": pins,
            "embedding": "Box ports have their input clockwise order. The incidence graph "
                         "is a tree, so all terminal leaves can be placed on the disk boundary."}


def verify_conflict(relations, diagram):
    """Verify the incidence tree and solve all pin-deletion instances exactly."""
    wires = diagram["wires"]
    require(len(wires) == len(set(wires)), "Repeated wire identifier.")
    terminal_wires = {terminal["name"]: terminal["wire"] for terminal in diagram["terminals"]}
    require(len(terminal_wires) == len(diagram["terminals"]), "Repeated terminal identifier.")
    endpoint_counts = Counter()
    parent = {}

    def find(vertex):
        parent.setdefault(vertex, vertex)
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    def edge(left, right):
        a, b = find(left), find(right)
        require(a != b, "The constructed incidence graph has a cycle.")
        parent[a] = b

    box_data = []
    for index, box in enumerate(diagram["boxes"]):
        relation = relations[box["relation_number"]-1]
        require(box["relation"] == relation.name, "Wrong relation name in a box.")
        require(len(box["ports"]) == relation.arity, "Wrong box arity.")
        require(len(set(box["ports"])) == relation.arity, "A tree box repeats a wire.")
        for wire in box["ports"]:
            require(wire in wires, "Box uses an undefined wire.")
            endpoint_counts[wire] += 1
            edge(("wire", wire), ("box", index))
        box_data.append((relation, tuple(box["ports"])))
    for terminal, wire in terminal_wires.items():
        require(wire in wires, "Terminal uses an undefined wire.")
        endpoint_counts[wire] += 1
        edge(("wire", wire), ("terminal", terminal))
    for index, wire in enumerate(diagram["caps"]):
        require(wire in wires, "Cap uses an undefined wire.")
        endpoint_counts[wire] += 1
        edge(("wire", wire), ("cap", index))
    require(all(endpoint_counts[wire] == 2 for wire in wires), "A wire does not have exactly two ends.")
    require(len({find(vertex) for vertex in list(parent)}) == 1, "The diagram is disconnected.")
    pin_terminals = [pin["terminal"] for pin in diagram["pins"]]
    require(len(pin_terminals) == len(set(pin_terminals)), "More than one pin on a terminal.")
    for pin in diagram["pins"]:
        require(pin["terminal"] in terminal_wires and type(pin["value"]) is int
                and pin["value"] in (0, 1), "Invalid pin.")

    def feasible(pins):
        # Generalized arc consistency is exact on the verified factor tree.
        domains = {wire: {0, 1} for wire in wires}
        for pin in pins:
            domains[terminal_wires[pin["terminal"]]].intersection_update({pin["value"]})
        if any(not values for values in domains.values()):
            return False
        changed = True
        while changed:
            changed = False
            for relation, scope in box_data:
                supported = [row for row in relation.rows
                             if all(value in domains[wire] for wire, value in zip(scope, row))]
                if not supported:
                    return False
                for position, wire in enumerate(scope):
                    allowed = {row[position] for row in supported}
                    if allowed != domains[wire]:
                        domains[wire] = allowed
                        changed = True
        return True

    pins = diagram["pins"]
    require(feasible([]), "The diagram is infeasible before pinning.")
    require(not feasible(pins), "The full pin set is feasible.")
    for deleted in range(len(pins)):
        require(feasible(pins[:deleted] + pins[deleted+1:]),
                f"Deleting pin {deleted+1} does not restore feasibility.")
    return {"initially_satisfiable": True, "all_pins_infeasible": True,
            "every_single_pin_deletion_satisfiable": True, "minimal_conflict": True,
            "pin_count": len(pins), "box_count": len(box_data),
            "incidence_graph_is_a_tree": True,
            "method": "Incidence-tree check, then exact tree arc consistency for each pin deletion."}


def examples():
    c4 = [list(row) for row in product((0, 1), repeat=4) if any(row)]
    mixed = [list(row) for row in product((0, 1), repeat=3) if row != (0, 0, 1)]
    return {
        "equality": {"name": "Equality alone", "domain": [0, 1], "relations": []},
        "C4_positive": {"name": "Positive four-literal clause", "domain": [0, 1],
                        "relations": [{"name": "C4", "arity": 4, "rows": c4}]},
        "OR_negative": {"name": "Boolean OR function graph", "domain": [0, 1],
                        "relations": [{"name": "OR", "arity": 3,
                                       "rows": [[0,0,0], [0,1,1], [1,0,1], [1,1,1]]}]},
        "mixed_forbidden": {"name": "One mixed forbidden triple", "domain": [0, 1],
                            "relations": [{"name": "not_001", "arity": 3, "rows": mixed}]},
    }


def self_test():
    """Independent row-matrix checks plus concrete negative constructions."""
    checked = positive = negative = matrices = instances = 0
    for arity in range(1, 4):
        universe = tuple(product((0, 1), repeat=arity))
        for mask in range(1, 1 << len(universe)):
            rows = [list(row) for i, row in enumerate(universe) if (mask >> i) & 1]
            relations = parse_library({"relations": [{"arity": arity, "rows": rows}]})
            result = classify(relations)
            checked += 1
            if result["bounded"]:
                positive += 1
                op = result["near_unanimity"]
                row_set = set(relations[0].rows)
                # This checks matrices directly, independently of capped-count DP.
                for matrix in product(relations[0].rows, repeat=op["arity"]):
                    output = tuple(int(sum(column) >= op["threshold"]) for column in zip(*matrix))
                    require(output in row_set, "Self-test found a non-preserving returned NU operation.")
                    matrices += 1
            else:
                negative += 1
                for iterations in (0, 1, 3):
                    verify_conflict(relations, build_conflict(relations, result["pumping"], iterations))
                    instances += 1
    require((checked, positive, negative) == (273, 185, 88),
            "Unexpected exhaustive Boolean classification counts.")
    for name, expected in (("equality", 2), ("C4_positive", 4),
                           ("OR_negative", None), ("mixed_forbidden", None)):
        result = classify(parse_library(examples()[name]))
        require(result["sharp_bound"] == expected, f"Wrong result for {name}.")
    extra_positive = [
        ({"relations": [{"arity": 3, "rows": []}]}, 2),
        ({"relations": [{"arity": 2, "rows": [[0,0], [1,1], [1,1]]}]}, 2),
        ({"domain": [1,0], "relations": [{"arity": 1, "rows": [[0]]},
                                         {"arity": 1, "rows": [[1]]}]}, 2),
        ({"relations": [{"arity": 4, "rows": [list(row) for row in product((0,1), repeat=4)
                                                if not all(row)]}]}, 4),
    ]
    for data, expected in extra_positive:
        require(classify(parse_library(data))["sharp_bound"] == expected,
                "An empty-table, duplicate-row, unit, or dual-threshold check failed.")
    alternating = parse_library({"relations": [
        {"name": "C3", "arity": 3, "rows": [list(row) for row in product((0,1), repeat=3) if any(row)]},
        {"name": "NAND", "arity": 2, "rows": [[0,0], [0,1], [1,0]]},
    ]})
    result = classify(alternating)
    require(not result["bounded"] and result["pumping"]["growth_per_iteration"] == 1,
            "The cross-relation alternating obstruction was missed.")
    verify_conflict(alternating, build_conflict(alternating, result["pumping"], 5))
    instances += 1
    invalid = [
        [], {}, {"relations": None}, {"domain": [0,1,2], "relations": []},
        {"domain": [False,True], "relations": []},
        {"relations": [{"arity": 0, "rows": []}]},
        {"relations": [{"arity": True, "rows": [[0]]}]},
        {"relations": [{"arity": 1}]},
        {"relations": [{"arity": 2, "rows": [[0]]}]},
        {"relations": [{"arity": 1, "rows": [[2]]}]},
        {"relations": [{"arity": 1, "rows": [[True]]}]},
        {"relations": [{"arity": 1, "rows": [[0.0]]}]},
        {"relations": [{"name": "", "arity": 1, "rows": []}]},
        {"relations": [{"name": "R", "arity": 1, "rows": []},
                       {"name": "R", "arity": 1, "rows": []}]},
        {"relations": [], "relation": []},
        {"relations": [{"arity": 1, "rows": [], "row": []}]},
    ]
    for data in invalid:
        try:
            parse_library(data)
        except InputError:
            continue
        raise VerificationError("Malformed input was accepted: " + repr(data))
    return {"status": "passed", "nonempty_relations_checked": checked,
            "positive_relations": positive, "negative_relations": negative,
            "independent_nu_row_matrices_checked": matrices,
            "constructed_minimal_conflicts_checked": instances,
            "malformed_inputs_rejected": len(invalid),
            "named_examples_checked": 4, "additional_positive_cases_checked": len(extra_positive)}


def load_json(stream):
    def reject_duplicate_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise InputError(f"Duplicate JSON object key: {key}")
            result[key] = value
        return result

    def reject_constant(value):
        raise InputError(f"Invalid JSON numeric constant: {value}")

    try:
        return json.load(stream, object_pairs_hook=reject_duplicate_keys,
                         parse_constant=reject_constant)
    except json.JSONDecodeError as error:
        raise InputError(f"Invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}") from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="JSON file; omit or use '-' for standard input")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--example", choices=tuple(examples()), help="classify a built-in example")
    group.add_argument("--example-input", choices=tuple(examples()), help="print a built-in JSON input")
    group.add_argument("--self-test", action="store_true", help="run the exhaustive finite verification")
    parser.add_argument("--pump", type=int, metavar="N", help="construct and verify the Nth negative instance")
    args = parser.parse_args(argv)
    try:
        if args.input is not None and (args.example or args.example_input or args.self_test):
            raise InputError("A file argument cannot be combined with an example or --self-test.")
        if args.pump is not None and (args.pump < 0 or args.example_input or args.self_test):
            raise InputError("--pump requires a nonnegative integer and a library to classify.")
        if args.self_test:
            result = self_test()
        elif args.example_input:
            result = examples()[args.example_input]
        else:
            if args.example:
                data = examples()[args.example]
            elif args.input in (None, "-"):
                data = load_json(sys.stdin)
            else:
                with open(args.input, "r", encoding="utf-8") as stream:
                    data = load_json(stream)
            relations = parse_library(data)
            result = classify(relations)
            if args.pump is not None:
                if result["bounded"]:
                    raise InputError("--pump applies only to a library classified as unbounded.")
                instance = build_conflict(relations, result["pumping"], args.pump)
                result["instance_verification"] = verify_conflict(relations, instance)
                result["instance"] = instance
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (InputError, OSError, UnicodeError) as error:
        print(json.dumps({"error": "invalid_input", "message": str(error)}), file=sys.stderr)
        return 2
    except VerificationError as error:
        print(json.dumps({"error": "verification_failed", "message": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
