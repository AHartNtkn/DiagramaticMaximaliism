#!/usr/bin/env python3
"""Discover transport values and compile typed transport diagrams to native laws.

Python 3.10+, standard library only.
  python3 heap_discovery.py discover native.json --out-dir discovered
  python3 heap_discovery.py assemble discovered/public-kit.json authored.json --out-dir result
  python3 heap_discovery.py selftest

Native input: {"alphabet": ["..."], "roles": ["a","b","c","d"], "rows": [[...],...]}.
Authored input: {"variables": {"x":"X","g":"G"}, "parts": [{"op":"id","args":["g"]}],
                "boundary": ["x","g"], "preserve_probes": []}.
Only the canonical G identity is a constant constructor. Observations are
readback queries, not constructor pins. A macro's public tuple relation is
separate from its optional private expansion certificate.
"""

from __future__ import annotations

import argparse
from collections import Counter
from html import escape
from itertools import combinations, permutations, product
import json
from pathlib import Path

from faithful_action import discover as discover_faithful_action


class NativeError(ValueError):
    pass


def native_input(source):
    if "alphabet" in source and "values" in source and source["alphabet"] != source["values"]:
        raise NativeError("Conflicting native alphabets")
    alphabet = tuple(source["alphabet"] if "alphabet" in source else source["values"])
    roles = tuple(source.get("roles", ("a", "b", "c", "d")))
    if not alphabet or any(not isinstance(x, str) for x in alphabet) or len(set(alphabet)) != len(alphabet):
        raise NativeError("The native alphabet must be nonempty and have distinct string names")
    if len(roles) != 4 or len(set(roles)) != 4:
        raise NativeError("Exactly four distinct native roles are required")
    indices = {value: i for i, value in enumerate(alphabet)}
    rows = set()
    for row in source["rows"]:
        if len(row) != 4 or any(value not in indices for value in row):
            raise NativeError("A native row has invalid values or arity")
        rows.add(tuple(indices[value] for value in row))
    return alphabet, roles, frozenset(rows)


def inspect_heap_orientation(rows, q, order):
    """Return a table or one checkable native failure witness for this order."""
    table = {}
    for row in sorted(rows):
        key = tuple(row[i] for i in order[:3])
        value = row[order[3]]
        if key in table and table[key] != value:
            return None, {"law": "functional_readback", "input": list(key),
                          "distinct_outputs": [table[key], value]}
        table[key] = value
    if len(table) != q ** 3:
        missing = next(key for key in product(range(q), repeat=3) if key not in table)
        return None, {"law": "total_readback", "input": list(missing),
                      "allowed_outputs": []}
    for x, y in product(range(q), repeat=2):
        if table[x, y, y] != x:
            return None, {"law": "h(x,y,y)=x", "assignment": {"x": x, "y": y},
                          "actual": table[x, y, y], "expected": x}
        if table[y, y, x] != x:
            return None, {"law": "h(y,y,x)=x", "assignment": {"x": x, "y": y},
                          "actual": table[y, y, x], "expected": x}
    for x, y, z, u, v in product(range(q), repeat=5):
        left_inner, right_inner = table[x, y, z], table[z, u, v]
        left, right = table[left_inner, u, v], table[x, y, right_inner]
        if left != right:
            return None, {"law": "para_associativity",
                          "assignment": dict(zip(("x", "y", "z", "u", "v"), (x, y, z, u, v))),
                          "left_inner": left_inner, "right_inner": right_inner,
                          "left": left, "right": right}
    return table, None


def heap_orientation(rows, q, order):
    """Compatibility API: table on success, None on a witnessed failure."""
    return inspect_heap_orientation(rows, q, order)[0]


def public_failure(witness, alphabet, roles, order):
    """Attach native names to the executable indexed counterexample."""
    result = dict(witness)
    if "input" in witness:
        result["native_input"] = {roles[order[i]]: alphabet[value]
                                  for i, value in enumerate(witness["input"])}
        result["output_role"] = roles[order[3]]
    if "assignment" in witness:
        result["native_assignment"] = {name: alphabet[value]
                                       for name, value in witness["assignment"].items()}
    for key in ("actual", "expected", "left_inner", "right_inner", "left", "right"):
        if key in witness:
            result["native_" + key] = alphabet[witness[key]]
    if "distinct_outputs" in witness:
        result["native_distinct_outputs"] = [alphabet[value] for value in witness["distinct_outputs"]]
    return result


def native_stamp_kit(source, alphabet, roles, rows):
    """The exact original relation, with its original permitted constructions."""
    return {
        "format": "Q189R3-native-stamp-kit-v1",
        "alphabet": list(alphabet), "sorts": ["X"],
        "native_roles": list(roles), "native_rows": [list(row) for row in sorted(rows)],
        "native_rule_name": "NativeLaw",
        "primitive_signatures": {"NativeLaw": ["X", "X", "X", "X"], "eqX": ["X", "X"]},
        "available_constants": {"X": []}, "macros": [],
        "native_operations": source.get("native_operations", []),
        "count_contract": "Count assignments to the actual authored native X identities, including hidden identities and inherited macro states.",
        "native_range": "The least relation closure of the original NativeLaw under fresh copies, identity agreement, renaming, and existential hiding. No G sort or new relation primitive is added.",
        "refusal_scope": "The checked heap-transport specialization failed; this is not an impossibility claim for other intermediaries.",
    }


def projection_checks(rows, q, roles):
    result = []
    for size in range(4):
        for scope in combinations(range(4), size):
            projected = {tuple(row[i] for i in scope) for row in rows}
            result.append({"roles": [roles[i] for i in scope], "rows": len(projected),
                           "full": len(projected) == q ** size})
    return result


def cut_analysis(rows, q, roles, left, right):
    left_values = list(product(range(q), repeat=2))
    right_values = list(product(range(q), repeat=2))
    neighborhoods = {x: frozenset(tuple(row[i] for i in right) for row in rows
                                  if tuple(row[i] for i in left) == x)
                     for x in left_values}
    witness = None
    for x, y in combinations(left_values, 2):
        first, second = neighborhoods[x], neighborhoods[y]
        overlap = first & second
        if overlap and first != second:
            if not first - second:
                x, y, first, second = y, x, second, first
            witness = {"first_left": list(x), "second_left": list(y),
                       "common_right": list(min(overlap)),
                       "only_first_right": list(min(first - second))}
            break
    result = {"left_roles": [roles[i] for i in left],
              "right_roles": [roles[i] for i in right],
              "rectangular": witness is None,
              "distinct_neighborhoods": len(set(neighborhoods.values())),
              "failure_witness": witness}
    if witness is None:
        classes = sorted(set(neighborhoods.values()), key=lambda s: tuple(sorted(s)))
        classes = [s for s in classes if s]
        selected = {s: i for i, s in enumerate(classes)}
        result["latent_values"] = len(classes)
        result["left_selector"] = [{"values": list(x), "class": selected[neighborhoods[x]]}
                                   for x in left_values if neighborhoods[x]]
        reverse = {}
        for i, neighborhood in enumerate(classes):
            for y in neighborhood:
                if y in reverse:
                    raise AssertionError("Rectangular components overlap")
                reverse[y] = i
        result["right_selector"] = [{"values": list(y), "class": reverse[y]}
                                    for y in right_values if y in reverse]
        result["rectangles"] = [
            {"left": [list(x) for x in left_values if neighborhoods[x] == neighborhood],
             "right": [list(y) for y in sorted(neighborhood)]}
            for neighborhood in classes]
    return result


def discover(source, selected_orientation=None):
    alphabet, roles, rows = native_input(source)
    q = len(alphabet)
    orientations = []
    tables = {}
    attempts = []
    for order in permutations(range(4)):
        table, failure = inspect_heap_orientation(rows, q, order)
        attempt = {"indices": list(order), "roles": [roles[i] for i in order],
                   "passes": table is not None}
        if failure is not None:
            attempt["failure_witness"] = public_failure(failure, alphabet, roles, order)
        attempts.append(attempt)
        if table is not None:
            orientations.append(order)
            tables[order] = table
    if not orientations:
        return {
            "status": "native-stamp-fallback", "native_rows": len(rows), "alphabet_size": q,
            "compatible_orientations": [], "orientation_attempts": attempts,
            "proper_projections": projection_checks(rows, q, roles),
            "cuts": [cut_analysis(rows, q, roles, left, right)
                     for left, right in (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))],
            "transport_sort_added": False, "source_reconstruction": True,
            "public_kit": native_stamp_kit(source, alphabet, roles, rows),
            "scope": "No orientation passed this specialization. The exact native stamp remains usable; other intermediate constructions are not ruled out.",
        }
    if selected_orientation is None:
        order = orientations[0]
    else:
        order = tuple(roles.index(name) if isinstance(name, str) else name
                      for name in selected_orientation)
        if order not in tables:
            raise NativeError("The requested orientation does not satisfy the heap laws")
    heap = tables[order]
    translations = sorted({tuple(heap[x, y, z] for z in range(q))
                           for x, y in product(range(q), repeat=2)})
    if len(translations) != q:
        raise AssertionError("A finite heap must have exactly q translations")
    indices = {row: i for i, row in enumerate(translations)}
    identity = indices[tuple(range(q))]
    multiply = [[indices[tuple(g[h[z]] for z in range(q))] for h in translations]
                for g in translations]
    inverse = [next(j for j in range(q) if multiply[i][j] == identity
                    and multiply[j][i] == identity) for i in range(q)]
    delta = [[indices[tuple(heap[x, y, z] for z in range(q))] for y in range(q)]
             for x in range(q)]
    reconstructed = set()
    for a, b, c in product(range(q), repeat=3):
        values = (a, b, c, translations[delta[a][b]][c])
        row = [None] * 4
        for position, value in zip(order, values):
            row[position] = value
        reconstructed.add(tuple(row))
    assert reconstructed == set(rows)
    cuts = [cut_analysis(rows, q, roles, left, right)
            for left, right in (((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2)))]
    kit = {
        "format": "Q189R3-transport-kit-v1",
        "alphabet": list(alphabet), "group_size": q, "sorts": ["X", "G"],
        "native_roles": list(roles), "selected_orientation": list(order),
        "group_values": [{"id": i, "permutation": list(row),
                          "meaning": {alphabet[j]: alphabet[row[j]] for j in range(q)}}
                         for i, row in enumerate(translations)],
        "identity": identity, "multiply": multiply, "inverse": inverse,
        "delta": delta, "action": [list(row) for row in translations],
        "available_constants": {"X": [], "G": [identity]},
        "display_chart": {
            "reference_native_value": alphabet[0],
            "native_to_group": {alphabet[x]: delta[x][0] for x in range(q)},
            "display_only": True, "native_point_pin_permitted": False,
        },
        "primitive_signatures": {
            "delta": ["X", "X", "G"], "act": ["G", "X", "X"],
            "mul": ["G", "G", "G"], "inv": ["G", "G"], "id": ["G"],
            "eqX": ["X", "X"], "eqG": ["G", "G"], "freeX": ["X"], "freeG": ["G"],
        },
        "macros": [],
        "count_contract": "Counts are canonical typed assignments, including actual hidden macro states; pair representatives are not G values.",
    }
    faithful = discover_faithful_action(multiply, [f"g{i}" for i in range(q)])
    chosen_action = faithful["optimal_actions"][0]
    kit["strand_display"] = {
        "degree": faithful["minimum_degree"],
        "permutations": chosen_action["permutations"],
        "orbits": chosen_action["orbits"],
        "membership_certificates": faithful["membership_certificates"],
        "native_point_resource": False,
        "constant_policy": "Displayed transport values are valuations, not nonidentity constant constructors.",
    }
    return {"native_rows": len(rows), "alphabet_size": q,
            "compatible_orientations": [[roles[i] for i in candidate] for candidate in orientations],
            "orientation_attempts": attempts,
            "selected_orientation": [roles[i] for i in order],
            "proper_projections": projection_checks(rows, q, roles), "cuts": cuts,
            "source_reconstruction": True, "faithful_action_discovery": faithful, "public_kit": kit}


def primitive_tables(kit):
    if kit.get("format") == "Q189R3-native-stamp-kit-v1":
        q = len(kit["alphabet"])
        return {"NativeLaw": (("X", "X", "X", "X"), [tuple(row) for row in kit["native_rows"]]),
                "eqX": (("X", "X"), [(value, value) for value in range(q)])}
    q, identity = kit["group_size"], kit["identity"]
    return {
        "delta": (("X", "X", "G"), [(x, y, kit["delta"][x][y]) for x, y in product(range(q), repeat=2)]),
        "act": (("G", "X", "X"), [(g, x, kit["action"][g][x]) for g, x in product(range(q), repeat=2)]),
        "mul": (("G", "G", "G"), [(g, h, kit["multiply"][g][h]) for g, h in product(range(q), repeat=2)]),
        "inv": (("G", "G"), [(g, kit["inverse"][g]) for g in range(q)]),
        "id": (("G",), [(identity,)]),
        "eqX": (("X", "X"), [(x, x) for x in range(q)]),
        "eqG": (("G", "G"), [(g, g) for g in range(q)]),
        "freeX": (("X",), [(x,) for x in range(q)]),
        "freeG": (("G",), [(g,) for g in range(q)]),
    }


def join_weight(left, right):
    return None if left is None or right is None else left * right


def add_weight(left, right):
    return None if left is None or right is None else left + right


def normalize_constraint(arguments, rows, weights):
    distinct = tuple(dict.fromkeys(arguments))
    result = {}
    for row, weight in zip(rows, weights):
        values = {}
        valid = True
        for name, value in zip(arguments, row):
            if name in values and values[name] != value:
                valid = False
                break
            values[name] = value
        if valid:
            key = tuple(values[name] for name in distinct)
            if key in result and result[key] != weight:
                raise NativeError("One tuple has conflicting weights")
            result[key] = weight
    return distinct, result


def solve_constraints(variable_names, q, constraints):
    """Finite forward-checking join; constraint rows are never full validators."""
    names = tuple(variable_names)
    if len(set(names)) != len(names):
        raise NativeError("Variable identities must be distinct")
    tables = [(scope, tuple(rows.items())) for scope, rows in constraints]
    answers = {}

    def search(assignment, active):
        if any(not rows for _, rows in active):
            return
        if len(assignment) == len(names):
            weight = 1
            for _, rows in active:
                if len(rows) != 1:
                    raise AssertionError("A complete assignment must select one relation tuple")
                weight = join_weight(weight, rows[0][1])
            answers[tuple(assignment[name] for name in names)] = weight
            return
        options = {}
        for name in names:
            if name in assignment:
                continue
            allowed = set(range(q))
            for scope, rows in active:
                if name in scope:
                    index = scope.index(name)
                    allowed &= {row[index] for row, _ in rows}
            if not allowed:
                return
            options[name] = allowed
        name = min(options, key=lambda n: (len(options[n]), names.index(n)))
        for value in sorted(options[name]):
            assignment[name] = value
            next_active = []
            for scope, rows in active:
                if name in scope:
                    index = scope.index(name)
                    rows = tuple((row, weight) for row, weight in rows if row[index] == value)
                next_active.append((scope, rows))
            search(assignment, next_active)
            del assignment[name]

    search({}, tables)
    return answers


def checked_variables(authored):
    variables = authored["variables"]
    if not isinstance(variables, dict) or any(not isinstance(name, str) for name in variables):
        raise NativeError("Variables must be an ordered dictionary from names to sorts")
    if any(sort not in ("X", "G") for sort in variables.values()):
        raise NativeError("Only the separate native sort X and translation sort G are supported")
    return variables


def assemble(kit, authored):
    variables = checked_variables(authored)
    native_stamp = kit.get("format") == "Q189R3-native-stamp-kit-v1"
    if native_stamp and any(sort != "X" for sort in variables.values()):
        raise NativeError("The native stamp fallback has no invented G sort")
    q = len(kit["alphabet"])
    tables = primitive_tables(kit)
    macros = {macro["id"]: macro for macro in kit.get("macros", [])}
    constraints = []
    introduced, agreements = set(), []
    for instance in authored.get("parts", []):
        op = instance["op"]
        arguments = tuple(instance["args"])
        if op in tables:
            signature, rows = tables[op]
            weights = [1] * len(rows)
        elif op in macros:
            macro = macros[op]
            signature = tuple(item["sort"] for item in macro["parameters"])
            rows = [tuple(row) for row in macro["rows"]]
            weights = macro["weights"]
            if len(rows) != len(weights) or len(set(rows)) != len(rows):
                raise NativeError("A public macro must give one weight for each distinct tuple")
        else:
            raise NativeError(f"Unknown public part {op!r}; arbitrary value pins are not constructors")
        if len(arguments) != len(signature):
            raise NativeError(f"Part {op!r} has the wrong number of arguments")
        for name, sort in zip(arguments, signature):
            if name not in variables or variables[name] != sort:
                raise NativeError(f"Part {op!r} requires {sort} at argument {name!r}")
        if any(len(row) != len(signature) or any(not isinstance(x, int) or x < 0 or x >= q for x in row)
               for row in rows):
            raise NativeError("A public relation table has an invalid typed value")
        if any(weight is not None and (not isinstance(weight, int) or weight < 1) for weight in weights):
            raise NativeError("A nonempty tuple weight must be a positive integer or unknown")
        constraints.append(normalize_constraint(arguments, rows, weights))
        if native_stamp:
            if op == "eqX":
                agreements.append(arguments)
            else:
                introduced.update(arguments)
    if native_stamp:
        while True:
            more = set(introduced)
            for left, right in agreements:
                if left in introduced or right in introduced:
                    more.update((left, right))
            if more == introduced:
                break
            introduced = more
        if set(variables) - introduced:
            raise NativeError("Every native field must be introduced by a source-stamp instance or certified macro; no free-value resource was added")
    result = solve_constraints(variables, q, constraints)
    observed = {}
    for name, value in authored.get("observations", {}).items():
        if name not in variables:
            raise NativeError("An observation names no declared variable")
        if variables[name] == "X":
            if value not in kit["alphabet"]:
                raise NativeError("An observed X value is outside the native alphabet")
            value = kit["alphabet"].index(value)
        elif not isinstance(value, int) or not 0 <= value < q:
            raise NativeError("An observed G value must be its derived translation id")
        observed[name] = value
    names = tuple(variables)
    matching = [row for row in result if all(row[names.index(name)] == value for name, value in observed.items())]
    total = 0
    for weight in result.values():
        total = add_weight(total, weight)
    return {"variables": dict(variables), "rows": [list(row) for row in sorted(result)],
            "weights": [result[row] for row in sorted(result)],
            "canonical_typed_assignments": len(result),
            "total_with_inherited_private_assignments": total,
            "observations": authored.get("observations", {}),
            "observations_extend_to_lawful_assignment": bool(matching),
            "observation_matching_rows": [list(row) for row in matching],
            "count_contract": kit["count_contract"]}


def promote(assembled, boundary, probes=(), identifier="M", keep_counts=True):
    variables = assembled["variables"]
    boundary, probes = tuple(boundary), tuple(probes)
    if len(set(boundary)) != len(boundary) or len(set(probes)) != len(probes):
        raise NativeError("Public identities and probe names must be distinct in their lists")
    if not (set(boundary) | set(probes)) <= set(variables):
        raise NativeError("A public identity or promised probe is absent from the assembly")
    public = tuple(dict.fromkeys(boundary + probes))
    original = tuple(variables)
    index = [original.index(name) for name in public]
    weighted = {}
    for row, weight in zip(assembled["rows"], assembled["weights"]):
        projected = tuple(row[i] for i in index)
        if not keep_counts:
            weighted[projected] = None
        elif projected in weighted:
            weighted[projected] = add_weight(weighted[projected], weight)
        else:
            weighted[projected] = weight
    rows = sorted(weighted)
    return {"id": identifier,
            "parameters": [{"name": name, "sort": variables[name]} for name in public],
            "attachment_names": list(boundary), "promised_probes": list(probes),
            "probe_meanings": {name: {"native_identity": name, "public_parameter": public.index(name)}
                               for name in probes},
            "rows": [list(row) for row in rows], "weights": [weighted[row] for row in rows],
            "count_contract": "Exact joint relation on attachment and named probe identities; weights count actual hidden typed assignments and inherited macro states." if keep_counts
                              else "Feasibility only; hidden counts have been erased.",
            "native_certificate_required_for_new_macro": True}


def expand_macros(kit, authored, certificates=None):
    """Use private certificates only for native-range auditing, never handoff."""
    certificates = certificates or {}
    primitives = set(primitive_tables(kit))
    macros = {macro["id"]: macro for macro in kit.get("macros", [])}
    checked_certificates = set()
    variables = dict(checked_variables(authored))
    output = []
    counter = 0

    def fresh(label):
        nonlocal counter
        while True:
            counter += 1
            candidate = f"private#{counter}:{label}"
            if candidate not in variables:
                return candidate

    def expand(instance, ancestry):
        op = instance["op"]
        if op in primitives:
            output.append(instance)
            return
        if op in ancestry or op not in certificates:
            raise NativeError(f"Native compilation needs a finite private expansion certificate for {op!r}")
        certificate = certificates[op]
        definition = certificate["definition"]
        public = certificate["public_parameters"]
        if op not in macros:
            raise NativeError("A private expansion has no declared public macro")
        if op not in checked_certificates:
            macro = macros[op]
            if public != [parameter["name"] for parameter in macro["parameters"]]:
                raise NativeError("A private expansion names different public parameters")
            verified = promote(assemble(kit, definition), public, identifier=op)
            if verified["parameters"] != macro["parameters"] or verified["rows"] != macro["rows"]:
                raise NativeError("The private expansion has a different public relation")
            for expected, actual in zip(macro["weights"], verified["weights"]):
                if expected is not None and expected != actual:
                    raise NativeError("The private expansion has different public counts")
            checked_certificates.add(op)
        if len(public) != len(instance["args"]):
            raise NativeError("A macro certificate has the wrong public arity")
        mapping = dict(zip(public, instance["args"]))
        for name, sort in checked_variables(definition).items():
            if name in mapping:
                if variables[mapping[name]] != sort:
                    raise NativeError("A macro certificate has a sort mismatch")
            else:
                mapped = fresh(name)
                mapping[name] = mapped
                variables[mapped] = sort
        for child in definition.get("parts", []):
            expand({"op": child["op"], "args": [mapping[name] for name in child["args"]]}, ancestry + (op,))

    for instance in authored.get("parts", []):
        expand(instance, ())
    return {"variables": variables, "parts": output}


def compile_native(kit, authored, certificates=None, mode="pairs"):
    """Compile all typed cells to the native heap without choosing a point.

Pair mode has q^m representatives per typed assignment. Gauge mode uses one
existing X variable as a coordinate frame, or adds a hidden frame with q choices.
The latter is compilation data, not a public native point constant.
"""
    if mode not in ("pairs", "gauge"):
        raise NativeError("Compilation mode must be pairs or gauge")
    expanded = expand_macros(kit, authored, certificates)
    if kit.get("format") == "Q189R3-native-stamp-kit-v1":
        if any(sort != "X" for sort in expanded["variables"].values()):
            raise NativeError("The native stamp fallback admits only native X variables")
        return {"mode": "native-stamp", "native_variables": list(expanded["variables"]),
                "clauses": [{"op": part["op"], "args": list(part["args"])} for part in expanded["parts"]],
                "representatives": {}, "original_variables": dict(authored["variables"]),
                "expanded_variables": expanded["variables"], "representative_multiplicity_exponent": 0,
                "representatives_per_canonical_assignment": 1, "frame": None, "frame_added": False,
                "count_rule": "The expansion is already a native construction; raw and canonical counts agree.",
                "native_point_constant_added": False}
    variables = expanded["variables"]
    originals = tuple(authored["variables"])
    native_names = [name for name, sort in variables.items() if sort == "X"]
    taken = set(variables)
    counter = 0

    def fresh(label):
        nonlocal counter
        while True:
            counter += 1
            name = f"native#{counter}:{label}"
            if name not in taken:
                taken.add(name)
                native_names.append(name)
                return name

    frame_added = False
    frame = None
    if mode == "gauge":
        if native_names:
            frame = native_names[0]
        else:
            frame = fresh("frame")
            frame_added = True
    representatives = {}
    for name, sort in variables.items():
        if sort == "G":
            representatives[name] = (fresh(name + ":a"),
                                     fresh(name + ":b") if mode == "pairs" else frame)
    clauses = []
    for part in expanded["parts"]:
        op, args = part["op"], part["args"]
        if op == "delta":
            x, y, g = args
            a, b = representatives[g]
            clauses.append({"op": "H", "args": [x, y, b, a]})
        elif op == "act":
            g, x, y = args
            a, b = representatives[g]
            clauses.append({"op": "H", "args": [a, b, x, y]})
        elif op == "mul":
            g, h, k = args
            a, b = representatives[g]
            c, d = representatives[h]
            e, f = representatives[k]
            if mode == "gauge":
                clauses.append({"op": "H", "args": [a, frame, c, e]})
            else:
                u = fresh("product-witness")
                clauses += [{"op": "H", "args": [c, d, f, u]},
                            {"op": "H", "args": [a, b, u, e]}]
        elif op == "inv":
            g, h = args
            a, b = representatives[g]
            c, d = representatives[h]
            clauses.append({"op": "H", "args": [b, a, d, c]})
        elif op == "id":
            a, b = representatives[args[0]]
            clauses.append({"op": "eq", "args": [a, b]})
        elif op == "eqG":
            a, b = representatives[args[0]]
            c, d = representatives[args[1]]
            clauses.append({"op": "H", "args": [a, b, d, c]})
        elif op == "eqX":
            clauses.append({"op": "eq", "args": list(args)})
        elif op not in ("freeX", "freeG"):
            raise AssertionError("A nonprimitive survived certificate expansion")
    # A native free observation is supplied by the diagonal source instance
    # H(x,x,x,x), not by an unlisted native value-creation operation. Repeated
    # coordinates are explicit identity agreements and add no witness choices.
    incident_to_source = {name for clause in clauses if clause["op"] == "H" for name in clause["args"]}
    for name in native_names:
        if name not in incident_to_source:
            clauses.append({"op": "H", "args": [name, name, name, name]})
    exponent = len(representatives) if mode == "pairs" else int(frame_added)
    return {"mode": mode, "native_variables": native_names, "clauses": clauses,
            "representatives": {name: list(pair) for name, pair in representatives.items()},
            "original_variables": {name: authored["variables"][name] for name in originals},
            "expanded_variables": variables,
            "representative_multiplicity_exponent": exponent,
            "representatives_per_canonical_assignment": kit["group_size"] ** exponent,
            "frame": frame, "frame_added": frame_added,
            "count_rule": "Divide raw native representative counts by representatives_per_canonical_assignment to count canonical typed assignments.",
            "native_point_constant_added": False}


def evaluate_native(kit, compiled):
    q = len(kit["alphabet"])
    native_stamp = kit.get("format") == "Q189R3-native-stamp-kit-v1"
    heap_rows = ([tuple(row) for row in kit["native_rows"]] if native_stamp else
                 [(x, y, z, kit["action"][kit["delta"][x][y]][z])
                  for x, y, z in product(range(q), repeat=3)])
    equality = [(x, x) for x in range(q)]
    constraints = []
    for clause in compiled["clauses"]:
        rows = heap_rows if clause["op"] in ("H", "NativeLaw") else equality
        constraints.append(normalize_constraint(tuple(clause["args"]), rows, [1] * len(rows)))
    full = solve_constraints(compiled["native_variables"], q, constraints)
    positions = {name: i for i, name in enumerate(compiled["native_variables"])}
    decoded = Counter()
    for row, weight in full.items():
        values = []
        for name, sort in compiled["original_variables"].items():
            if sort == "X":
                values.append(row[positions[name]])
            else:
                a, b = compiled["representatives"][name]
                values.append(kit["delta"][row[positions[a]]][row[positions[b]]])
        decoded[tuple(values)] += weight
    return {"raw_native_assignments": len(full),
            "decoded_rows": [list(row) for row in sorted(decoded)],
            "raw_weights": [decoded[row] for row in sorted(decoded)],
            "normalization": compiled["representatives_per_canonical_assignment"],
            "normalized_weights": [decoded[row] // compiled["representatives_per_canonical_assignment"]
                                   for row in sorted(decoded)],
            "all_weights_divisible": all(weight % compiled["representatives_per_canonical_assignment"] == 0
                                        for weight in decoded.values())}


def check_native_translation(kit, authored, certificates=None, mode="gauge"):
    typed = assemble(kit, authored)
    compiled = compile_native(kit, authored, certificates, mode)
    native = evaluate_native(kit, compiled)
    assert native["all_weights_divisible"]
    assert native["decoded_rows"] == typed["rows"]
    for expected, actual in zip(typed["weights"], native["normalized_weights"]):
        if expected is not None:
            assert expected == actual
    return {"status": "passed", "mode": compiled["mode"],
            "typed_assignments": len(typed["rows"]),
            "raw_native_assignments": native["raw_native_assignments"],
            "normalization": native["normalization"],
            "native_clause_count": len(compiled["clauses"])}


def render_transport_palette(kit):
    """An exact faithful strand picture, with no invented native point value."""
    degree = kit["strand_display"]["degree"]
    permutations_ = kit["strand_display"]["permutations"]
    columns, cell_width = 2, 420
    cell_height = max(200, 50 + 34 * max(1, degree))
    rows = (len(permutations_) + columns - 1) // columns
    width, height = columns * cell_width + 40, 150 + rows * cell_height
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:Arial,sans-serif;fill:#172033}.title{font-size:22px;font-weight:bold}.body{font-size:14px}.id{font-size:16px;font-weight:bold}</style>',
        '<text x="24" y="32" class="title">Discovered transport values as faithful strand maps</text>',
        f'<text x="24" y="58" class="body">{len(permutations_)} transport values; {degree} display strands. Strands name the listed cosets.</text>',
        '<text x="24" y="80" class="body">Follow h, then g, to read the product g after h. Crossings are not junctions.</text>',
        '<text x="24" y="102" class="body">These are value drawings. Only the identity is an available constant constructor.</text>',
    ]
    colors = ("#1d4ed8", "#b45309", "#047857", "#a21caf", "#be123c", "#334155")
    for index, permutation in enumerate(permutations_):
        left = 25 + (index % columns) * cell_width
        top = 125 + (index // columns) * cell_height
        suffix = " (identity)" if index == kit["identity"] else ""
        svg.append(f'<text x="{left}" y="{top + 20}" class="id">g{index}{suffix}</text>')
        if not degree:
            svg.append(f'<text x="{left}" y="{top + 60}" class="body">Empty bundle; the group has one value.</text>')
        for source, target in enumerate(permutation):
            y1, y2 = top + 55 + source * 32, top + 55 + target * 32
            x1, x2 = left + 45, left + 300
            color = colors[source % len(colors)]
            svg.append(f'<path d="M{x1},{y1} C{x1 + 90},{y1} {x2 - 90},{y2} {x2},{y2}" fill="none" stroke="{color}" stroke-width="2.4"/>')
            svg.append(f'<circle cx="{x1}" cy="{y1}" r="3" fill="{color}"/>')
            svg.append(f'<circle cx="{x2}" cy="{y2}" r="3" fill="{color}"/>')
            svg.append(f'<text x="{x1 - 15}" y="{y1 + 5}" text-anchor="end" class="body">{source}</text>')
            svg.append(f'<text x="{x2 + 15}" y="{top + 60 + source * 32}" class="body">{source}</text>')
    svg.append("</svg>")
    return "\n".join(svg) + "\n"


def render_native_stamp(kit):
    """Show the uncompressed whole native rule; no transport glyph is implied."""
    rows = ["(" + ", ".join(kit["alphabet"][value] for value in row) + ")"
            for row in kit["native_rows"]]
    if not rows:
        rows = ["No allowed assignment: this native rule is false."]
    columns = min(3, max(1, (len(rows) + 29) // 30))
    per_column = (len(rows) + columns - 1) // columns
    cell_width = max(310, 8 * max(len(row) for row in rows) + 35)
    width, height = max(760, columns * cell_width + 40), 155 + 22 * per_column
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<style>text{font-family:monospace;fill:#172033;font-size:13px}.title{font-family:Arial,sans-serif;font-size:22px;font-weight:bold}</style>',
        '<text x="24" y="32" class="title">NativeLaw: the complete original native constraint</text>',
        f'<text x="24" y="59">Four native contacts, in order: {escape(", ".join(kit["native_roles"]))}</text>',
        '<text x="24" y="82">Only X values. Copy this rule, agree explicit identities, and hide declared fields.</text>',
        f'<text x="24" y="105">Allowed assignments: {len(kit["native_rows"])}. No intermediary or transport operation was added.</text>',
    ]
    for i, row in enumerate(rows):
        x, y = 24 + (i // per_column) * cell_width, 138 + (i % per_column) * 22
        lines.append(f'<text x="{x}" y="{y}">{escape(row)}</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_discovery(source, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    found = discover(source)
    write_json(out_dir / "native.json", source)
    write_json(out_dir / "discovery.json", found)
    write_json(out_dir / "public-kit.json", found["public_kit"])
    if found.get("status") == "native-stamp-fallback":
        write_json(out_dir / "native-failure-witnesses.json", found["orientation_attempts"])
        (out_dir / "native-stamp.svg").write_text(render_native_stamp(found["public_kit"]), encoding="utf-8")
        for stale_name in ("faithful-action.json", "transport-palette.svg"):
            stale = out_dir / stale_name
            if stale.is_file():
                stale.unlink()
        return {"directory": str(out_dir.resolve()), "status": "native-stamp-fallback",
                "failed_orientations_with_witnesses": len(found["orientation_attempts"]),
                "native_rule_rows": found["native_rows"], "available_sorts": ["X"],
                "transport_sort_added": False,
                "next_action": "Use NativeLaw and eqX with the ordinary assemble command. The exact original native relation is retained."}
    write_json(out_dir / "faithful-action.json", found["faithful_action_discovery"])
    (out_dir / "transport-palette.svg").write_text(render_transport_palette(found["public_kit"]), encoding="utf-8")
    return {"directory": str(out_dir.resolve()), "alphabet_size": found["alphabet_size"],
            "compatible_orientations": len(found["compatible_orientations"]),
            "all_proper_projections_full": all(item["full"] for item in found["proper_projections"]),
            "rectangular_cuts": sum(cut["rectangular"] for cut in found["cuts"])}


def write_assembly(kit, authored, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    assembled = assemble(kit, authored)
    boundary = authored.get("boundary", list(authored["variables"]))
    probes = authored.get("preserve_probes", [])
    identifier = authored.get("export_id", "M")
    existing = set(primitive_tables(kit)) | {macro["id"] for macro in kit.get("macros", [])}
    if identifier in existing:
        if "export_id" in authored:
            raise NativeError("The requested macro id is already public")
        suffix = 2
        while f"M{suffix}" in existing:
            suffix += 1
        identifier = f"M{suffix}"
    macro = promote(assembled, boundary, probes, identifier,
                    authored.get("keep_counts", True))
    certificate = {"public_parameters": [item["name"] for item in macro["parameters"]],
                   "definition": {"variables": authored["variables"], "parts": authored.get("parts", [])}}
    write_json(out_dir / "authored.json", authored)
    write_json(out_dir / "native-readback.json", assembled)
    write_json(out_dir / "macro.json", macro)
    write_json(out_dir / "private-certificate.json", certificate)
    next_kit = dict(kit)
    next_kit["macros"] = list(kit.get("macros", [])) + [macro]
    write_json(out_dir / "macro-kit.json", next_kit)
    return {"directory": str(out_dir.resolve()),
            "canonical_typed_assignments": assembled["canonical_typed_assignments"],
            "total_with_inherited_private_assignments": assembled["total_with_inherited_private_assignments"],
            "public_assignments": len(macro["rows"]),
            "observations_extend_to_lawful_assignment": assembled["observations_extend_to_lawful_assignment"]}


def group_source(multiplication, inverse, prefix="v"):
    """Self-test fixture only; discovery never receives these generating tables."""
    q = len(multiplication)
    alphabet = [f"{prefix}{i}" for i in range(q)]
    return {"alphabet": alphabet, "roles": ["a", "b", "c", "d"],
            "rows": [[alphabet[a], alphabet[b], alphabet[c],
                      alphabet[multiplication[multiplication[a][inverse[b]]][c]]]
                     for a, b, c in product(range(q), repeat=3)]}


def selftest():
    # Group fixtures are deliberately confined to implementation checks.
    fixture_results = []
    kits = []
    for q in (1, 2, 3, 4):
        multiplication = [[(a + b) % q for b in range(q)] for a in range(q)]
        source = group_source(multiplication, [(-a) % q for a in range(q)])
        found = discover(source)
        assert all(item["full"] for item in found["proper_projections"])
        assert all(item["rectangular"] for item in found["cuts"])
        fixture_results.append({"fixture": f"C{q}", "heap_orientations": len(found["compatible_orientations"]),
                                "rectangular_cuts": 3})
        kits.append(found["public_kit"])
    perms = list(permutations(range(3)))
    index = {perm: i for i, perm in enumerate(perms)}
    multiplication = [[index[tuple(g[h[i]] for i in range(3))] for h in perms] for g in perms]
    identity = index[(0, 1, 2)]
    inverse = [next(j for j in range(6) if multiplication[i][j] == identity) for i in range(6)]
    source = group_source(multiplication, inverse, "s")
    found = discover(source)
    assert [cut["rectangular"] for cut in found["cuts"]] == [True, False, True]
    assert all(item["full"] for item in found["proper_projections"])
    fixture_results.append({"fixture": "S3", "heap_orientations": len(found["compatible_orientations"]),
                            "rectangular_cuts": 2, "crossed_cut_has_failure_witness": True})
    kits.append(found["public_kit"])
    tested = []
    for kit in (kits[1], kits[2]):
        constructions = [
            {"variables": {"a": "X", "b": "X", "c": "X", "d": "X", "g": "G"},
             "parts": [{"op": "delta", "args": ["a", "b", "g"]},
                       {"op": "act", "args": ["g", "c", "d"]}]},
            {"variables": {"r": "X", "g": "G", "h": "G", "k": "G"},
             "parts": [{"op": "mul", "args": ["g", "h", "k"]},
                       {"op": "inv", "args": ["g", "h"]}, {"op": "id", "args": ["k"]}]},
            {"variables": {"g": "G", "h": "G"}, "parts": [{"op": "inv", "args": ["g", "h"]}]},
        ]
        for authored in constructions:
            for mode in ("pairs", "gauge"):
                tested.append(check_native_translation(kit, authored, mode=mode))
        original = constructions[0]
        built = assemble(kit, original)
        macro = promote(built, ("a", "b", "c", "d"), identifier="Hmacro")
        assert set(macro["weights"]) == {1}
        new_kit = dict(kit)
        new_kit["macros"] = [macro]
        reused = {"variables": {"x": "X", "y": "X", "z": "X", "w": "X"},
                  "parts": [{"op": "Hmacro", "args": ["x", "y", "z", "w"]}]}
        certificates = {"Hmacro": {"public_parameters": ["a", "b", "c", "d"], "definition": original}}
        tested.append(check_native_translation(new_kit, reused, certificates, "gauge"))
        try:
            assemble(kit, {"variables": {"x": "X", "g": "G"},
                           "parts": [{"op": "act", "args": ["x", "x", "x"]}]})
        except NativeError:
            pass
        else:
            raise AssertionError("The native and translation sorts were conflated")
        try:
            assemble(kit, {"variables": {"x": "X"}, "parts": [{"op": "pin", "args": ["x"]}]})
        except NativeError:
            pass
        else:
            raise AssertionError("An unavailable point pin was silently granted")
    kit = kits[-1]
    nonabelian_cases = [
        {"variables": {"r": "X", "g": "G", "h": "G", "k": "G"},
         "parts": [{"op": "mul", "args": ["g", "h", "k"]}]},
        {"variables": {"a": "X", "b": "X", "c": "X", "d": "X", "g": "G"},
         "parts": [{"op": "delta", "args": ["a", "b", "g"]},
                   {"op": "act", "args": ["g", "c", "d"]}]},
        {"variables": {"g": "G", "h": "G"},
         "parts": [{"op": "inv", "args": ["g", "h"]}]},
        {"variables": {"r": "X", "g": "G", "k": "G"},
         "parts": [{"op": "mul", "args": ["g", "g", "k"]},
                   {"op": "eqG", "args": ["g", "g"]}]},
    ]
    for authored in nonabelian_cases:
        tested.append(check_native_translation(kit, authored, mode="gauge"))
    tested.append(check_native_translation(kit, nonabelian_cases[2], mode="pairs"))
    diagonal = assemble(kit, {"variables": {"g": "G", "h": "G"},
                             "parts": [{"op": "eqG", "args": ["g", "h"]}]})
    inverse_graph = assemble(kit, {"variables": {"g": "G", "h": "G"},
                                  "parts": [{"op": "inv", "args": ["g", "h"]}]})
    assert promote(diagonal, ("g",))["rows"] == promote(inverse_graph, ("g",))["rows"]
    assert promote(diagonal, ("h",))["rows"] == promote(inverse_graph, ("h",))["rows"]
    assert diagonal["rows"] != inverse_graph["rows"]
    assert len(diagonal["rows"]) == len(inverse_graph["rows"]) == 6
    equality_continuation = sum(row[0] == row[1] for row in inverse_graph["rows"])
    assert equality_continuation == 4
    changed = dict(source)
    changed["rows"] = source["rows"][:-1]
    fallback = discover(changed)
    assert fallback["status"] == "native-stamp-fallback"
    assert len(fallback["orientation_attempts"]) == 24
    assert all(not attempt["passes"] and attempt["failure_witness"]["law"] == "total_readback"
               for attempt in fallback["orientation_attempts"])
    stamp = fallback["public_kit"]
    assert "G" not in stamp["sorts"] and "action" not in stamp
    _, _, expected_native = native_input(changed)
    assert {tuple(row) for row in stamp["native_rows"]} == set(expected_native)
    authored_stamp = {
        "variables": {"a": "X", "b": "X", "c": "X", "d": "X", "e": "X", "f": "X"},
        "parts": [{"op": "NativeLaw", "args": ["a", "b", "c", "d"]},
                  {"op": "NativeLaw", "args": ["d", "b", "e", "f"]}],
        "boundary": ["a", "f"],
    }
    built_stamp = assemble(stamp, authored_stamp)
    direct = Counter()
    for first in expected_native:
        for second in expected_native:
            if second[0] == first[3] and second[1] == first[1]:
                direct[(first[0], first[1], first[2], first[3], second[2], second[3])] += 1
    assert {tuple(row): weight for row, weight in zip(built_stamp["rows"], built_stamp["weights"])} == dict(direct)
    stamp_macro = promote(built_stamp, authored_stamp["boundary"], identifier="NativePair")
    reused_stamp = dict(stamp)
    reused_stamp["macros"] = [stamp_macro]
    stamp_context = {"variables": {"u": "X", "v": "X"},
                     "parts": [{"op": "NativePair", "args": ["u", "v"]}]}
    stamp_certificate = {"NativePair": {"public_parameters": authored_stamp["boundary"],
                                       "definition": authored_stamp}}
    fallback_reuse = check_native_translation(reused_stamp, stamp_context, stamp_certificate)
    try:
        assemble(stamp, {"variables": {"unintroduced": "X"}, "parts": []})
    except NativeError:
        free_value_refused = True
    else:
        free_value_refused = False
    assert free_value_refused
    witness_kinds = []
    # Each refusal branch reports a concrete assignment, not just a tag.
    not_functional = set(product(range(2), repeat=4))
    table, witness = inspect_heap_orientation(not_functional, 2, (0, 1, 2, 3))
    assert table is None and witness["law"] == "functional_readback"
    assert all(tuple(witness["input"]) + (value,) in not_functional
               for value in witness["distinct_outputs"])
    witness_kinds.append(witness["law"])
    projection_operation = {(x, y, z, z) for x, y, z in product(range(2), repeat=3)}
    table, witness = inspect_heap_orientation(projection_operation, 2, (0, 1, 2, 3))
    assert table is None and witness["law"] == "h(x,y,y)=x"
    assert witness["actual"] != witness["expected"]
    witness_kinds.append(witness["law"])
    altered = {(x, y, z): x ^ y ^ z for x, y, z in product(range(2), repeat=3)}
    altered[0, 1, 0] = 0
    altered_rows = {key + (value,) for key, value in altered.items()}
    table, witness = inspect_heap_orientation(altered_rows, 2, (0, 1, 2, 3))
    assert table is None and witness["law"] == "para_associativity"
    x, y, z, u, v = (witness["assignment"][name] for name in ("x", "y", "z", "u", "v"))
    assert witness["left"] == altered[altered[x, y, z], u, v]
    assert witness["right"] == altered[x, y, altered[z, u, v]]
    assert witness["left"] != witness["right"]
    witness_kinds += [witness["law"], "total_readback"]
    rejected = True
    return {"status": "passed", "group_fixture_checks": fixture_results,
            "native_compiler_checks": tested, "native_compiler_check_count": len(tested),
            "correlation_separator": {"diagonal_count_after_equality": 6,
                                      "inverse_graph_count_after_equality": 4},
            "nonheap_transport_refused": rejected,
            "native_stamp_fallback": {"failed_orientations_with_witnesses": 24,
                                     "source_rows_retained": len(expected_native),
                                     "two_stamp_native_assignments": len(direct),
                                     "promoted_rows": len(stamp_macro["rows"]),
                                     "reuse_check": fallback_reuse,
                                     "unintroduced_native_value_refused": free_value_refused,
                                     "witness_kinds_verified": witness_kinds}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("selftest")
    discover_command = commands.add_parser("discover")
    discover_command.add_argument("source", type=Path)
    discover_command.add_argument("--out-dir", type=Path, required=True)
    assemble_command = commands.add_parser("assemble")
    assemble_command.add_argument("kit", type=Path)
    assemble_command.add_argument("authored", type=Path)
    assemble_command.add_argument("--out-dir", type=Path, required=True)
    arguments = parser.parse_args()
    try:
        if arguments.command == "selftest":
            result = selftest()
        elif arguments.command == "discover":
            result = write_discovery(json.loads(arguments.source.read_text()), arguments.out_dir)
        else:
            result = write_assembly(json.loads(arguments.kit.read_text()),
                                    json.loads(arguments.authored.read_text()), arguments.out_dir)
    except (NativeError, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Refused: {error}") from error
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
