#!/usr/bin/env python3
"""Exact finite-table synthesis of fold/orbit diagrams.

Python 3.10+, standard library only.  Input symbols are opaque JSON strings;
``values`` uses lexicographic products of input-alphabet indices.  No generator
recipe, hierarchy, donor, recipient, or query is accepted by ``synthesize``.

The default search uses global contextual quotients.  ``complete=True`` adds a
finite exhaustive search through all refinements with at most ``max_states``
states.  It is complete for the declared fold/orbit class, but its worst-case
cost is enormous.  If no certificate is found, an exact quotient-table design
is returned.  The returned design has no arrays indexed by complete input
assignments.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path


VERSION = 1


def _product(shape):
    return itertools.product(*(range(k) for k in shape))


def _strides(shape):
    result, stride = [], 1
    for k in reversed(shape):
        result.append(stride)
        stride *= k
    return list(reversed(result))


def validate_table(table):
    positions = table["positions"]
    if not isinstance(positions, list) or len(positions) < 2:
        raise ValueError("At least two positions are required")
    if any(not isinstance(p["name"], str) for p in positions):
        raise ValueError("Position keys must be opaque strings")
    if len({p["name"] for p in positions}) != len(positions):
        raise ValueError("Position keys must be distinct")
    for p in positions:
        if not isinstance(p["alphabet"], list) or any(not isinstance(x, str) for x in p["alphabet"]):
            raise ValueError("Input keys must be opaque strings")
        if not p["alphabet"] or len(set(p["alphabet"])) != len(p["alphabet"]):
            raise ValueError("Input alphabets must be nonempty with distinct keys")
    outputs = table["outputs"]
    if not isinstance(outputs, list) or any(not isinstance(x, str) for x in outputs):
        raise ValueError("Output keys must be opaque strings")
    if not outputs or len(set(outputs)) != len(outputs):
        raise ValueError("Output alphabet must be nonempty with distinct keys")
    shape = [len(p["alphabet"]) for p in positions]
    if not isinstance(table["values"], list) or len(table["values"]) != math.prod(shape):
        raise ValueError("The complete expanded table is required")
    if any(type(x) is not int or x < 0 or x >= len(outputs) for x in table["values"]):
        raise ValueError("Invalid output-alphabet index")
    return shape


class Quotients:
    """Temporary preprocessing data; never copied to a retained design."""

    def __init__(self, table):
        self.table = table
        self.shape = validate_table(table)
        self.n = len(self.shape)
        self.strides = _strides(self.shape)
        self.cache = {}
        self.cells_examined = 0

    def region(self, mask):
        return [i for i in range(self.n) if mask >> i & 1]

    def get(self, mask):
        if mask in self.cache:
            return self.cache[mask]
        region = self.region(mask)
        exterior = [i for i in range(self.n) if not (mask >> i & 1)]
        assignments = list(_product([self.shape[i] for i in region]))
        exteriors = list(_product([self.shape[i] for i in exterior]))
        offsets = [sum(x * self.strides[i] for i, x in zip(exterior, e)) for e in exteriors]
        classes, keys, representatives = [], {}, []
        for a in assignments:
            base = sum(x * self.strides[i] for i, x in zip(region, a))
            signature = tuple(self.table["values"][base + e] for e in offsets)
            self.cells_examined += len(signature)
            if signature not in keys:
                keys[signature] = len(keys)
                representatives.append(a)
            classes.append(keys[signature])
        result = {"region": region, "assignments": assignments,
                  "assignment_index": {a: i for i, a in enumerate(assignments)},
                  "classes": tuple(classes), "q": len(keys), "reps": representatives}
        self.cache[mask] = result
        return result

    def join(self, mask, left, right, left_map=None, right_map=None, parent_map=None):
        p, a, b = self.get(mask), self.get(left), self.get(right)
        am = a["classes"] if left_map is None else left_map
        bm = b["classes"] if right_map is None else right_map
        pm = p["classes"] if parent_map is None else parent_map
        rows = [[None] * (max(bm) + 1) for _ in range(max(am) + 1)]
        apos = [p["region"].index(i) for i in a["region"]]
        bpos = [p["region"].index(i) for i in b["region"]]
        for values, z in zip(p["assignments"], pm):
            x = am[a["assignment_index"][tuple(values[i] for i in apos)]]
            y = bm[b["assignment_index"][tuple(values[i] for i in bpos)]]
            if rows[x][y] is not None and rows[x][y] != z:
                return None
            rows[x][y] = z
        assert all(x is not None for row in rows for x in row)
        return rows


def _permutation(values, n):
    return isinstance(values, list) and sorted(values) == list(range(n))


def _inverse(p):
    inverse = [0] * len(p)
    for i, j in enumerate(p):
        inverse[j] = i
    return inverse


def _power_apply(p, x, exponent):
    # No uncharged precomputed power tables are used by the executable reader.
    if exponent < 0:
        p, exponent = _inverse(p), -exponent
    for _ in range(exponent):
        x = p[x]
    return x


def _cycle_index(permutation):
    cycles, key = [], [None] * len(permutation)
    for start in range(len(permutation)):
        if key[start] is not None:
            continue
        cycle, current = [], start
        while key[current] is None:
            key[current] = [len(cycles), len(cycle)]
            cycle.append(current)
            current = permutation[current]
        if current != start:
            raise ValueError("Not a permutation")
        cycles.append(cycle)
    return cycles, key


def _compiled_fields(cert):
    if cert["kind"] == "fold":
        return {"left_rank": _inverse(cert["left_order"]),
                "right_rank": _inverse(cert["right_order"])}
    if cert["kind"] == "orbit":
        beta_cycles, beta_key = _cycle_index(cert["beta"])
        gamma_cycles, gamma_key = _cycle_index(cert["gamma"])
        return {"alpha_rank": _inverse(cert["alpha"]),
                "beta_cycles": beta_cycles, "beta_key": beta_key,
                "gamma_cycles": gamma_cycles, "gamma_key": gamma_key}
    return {}


def _indexed_power(cert, prefix, x, exponent):
    cycle_id, offset = cert[prefix + "_key"][x]
    cycle = cert[prefix + "_cycles"][cycle_id]
    return cycle[(offset + exponent) % len(cycle)]


def operation(cert, x, y):
    kind = cert["kind"]
    if kind == "fold":
        i = cert["left_rank"][x] if "left_rank" in cert else cert["left_order"].index(x)
        j = cert["right_rank"][y] if "right_rank" in cert else cert["right_order"].index(y)
        return cert["profile"][min(i, j)]
    if kind == "orbit":
        if "alpha_rank" in cert:
            i = cert["alpha_rank"][x]
            b = _indexed_power(cert, "beta", y, -i)
            return _indexed_power(cert, "gamma", cert["profile"][b], i)
        i = cert["alpha"].index(x)
        b = _power_apply(cert["beta"], y, -i)
        return _power_apply(cert["gamma"], cert["profile"][b], i)
    if kind == "table":
        return cert["rows"][x][y]
    raise ValueError("Unknown certificate kind")


def recognize_fold(rows):
    """Recognize independently relabelled, possibly output-coloured chain meet."""
    a, b = len(rows), len(rows[0])
    if a != b:
        return None

    xs, ys = list(range(a)), list(range(b))
    left, right, profile = [], [], []
    while xs:
        # All constant rows of the remaining matrix are identical once a
        # constant column exists, and conversely. Any eligible pair can be
        # moved to the first rank of a valid fold by swapping equal slices.
        x = next((x for x in xs if all(rows[x][y] == rows[x][ys[0]] for y in ys)), None)
        y = next((y for y in ys if all(rows[x][y] == rows[xs[0]][y] for x in xs)), None)
        if x is None or y is None:
            return None
        left.append(x)
        right.append(y)
        profile.append(rows[x][y])
        xs.remove(x)
        ys.remove(y)
    return {"kind": "fold", "left_order": left, "right_order": right, "profile": profile}


def _cycles(n):
    if n == 1:
        yield [0]
        return
    for tail in itertools.permutations(range(1, n)):
        yield [0, *tail]


def _successor(order):
    answer = [0] * len(order)
    for a, b in zip(order, order[1:] + order[:1]):
        answer[a] = b
    return answer


def _beta_candidates(n):
    """Try identity and cycles first; then every remaining permutation."""
    identity = tuple(range(n))
    yield list(identity)
    if n == 1:
        return
    for order in _cycles(n):
        yield _successor(order)
    # Full cycles have already been tried. Detect one by following zero's
    # orbit. This needs only the current permutation, even on a long cycle.
    for permutation in itertools.permutations(range(n)):
        if permutation == identity:
            continue
        vertex, length = permutation[0], 1
        while vertex != 0:
            vertex = permutation[vertex]
            length += 1
        if length != n:
            yield list(permutation)


def recognize_orbit(rows):
    """Find f(alpha x,beta y)=gamma f(x,y), alpha a single full cycle.

    beta and gamma may be arbitrary permutations.  Once alpha/beta are chosen,
    the complete, surjective local table determines gamma uniquely.
    """
    a, b = len(rows), len(rows[0])
    q = 1 + max(max(row) for row in rows)
    if set(x for row in rows for x in row) != set(range(q)):
        raise ValueError("Local output labels must be contiguous and reachable")
    for order in _cycles(a):
        alpha = _successor(order)
        for beta in _beta_candidates(b):
            gamma, inverse_gamma = [-1] * q, [-1] * q
            good = True
            for x in range(a):
                for y in range(b):
                    source, target = rows[x][y], rows[alpha[x]][beta[y]]
                    if (gamma[source] not in (-1, target)
                            or inverse_gamma[target] not in (-1, source)):
                        good = False
                        break
                    gamma[source] = target
                    inverse_gamma[target] = source
                if not good:
                    break
            if good:
                return {"kind": "orbit", "alpha": order, "beta": beta,
                        "gamma": gamma, "profile": list(rows[order[0]])}
    return None


def recognize(rows):
    certificate = recognize_fold(rows)
    return certificate if certificate is not None else recognize_orbit(rows)


def _splits(mask):
    """Each unordered nontrivial split once; orientation is tried separately."""
    low = mask & -mask
    left = (mask - 1) & mask
    while left:
        right = mask ^ left
        if right and left & low:
            yield left, right
        left = (left - 1) & mask


def _witnesses(rows, q):
    answer = [None] * q
    for x, row in enumerate(rows):
        for y, z in enumerate(row):
            if answer[z] is None:
                answer[z] = [x, y]
    assert all(x is not None for x in answer)
    return answer


def _global_map(local_map, global_classes):
    answer = [None] * (max(local_map) + 1)
    for state, global_class in zip(local_map, global_classes):
        if answer[state] not in (None, global_class):
            raise ValueError("Latent state does not determine the contextual class")
        answer[state] = global_class
    return answer


def _leaf_tree(quotients, mask, mapping=None):
    data = quotients.get(mask)
    mapping = data["classes"] if mapping is None else tuple(mapping)
    q = max(mapping) + 1
    return {"region": data["region"], "q": q, "leaf": data["region"][0],
            "encoding": list(mapping), "global_map": _global_map(mapping, data["classes"]),
            "witness": [mapping.index(i) for i in range(q)]}


def _join_tree(quotients, mask, left, right, certificate, rows, mapping=None):
    data = quotients.get(mask)
    mapping = data["classes"] if mapping is None else tuple(mapping)
    q = max(mapping) + 1
    return {"region": data["region"], "q": q, "left_tree": left, "right_tree": right,
            "certificate": certificate, "global_map": _global_map(mapping, data["classes"]),
            "witness": _witnesses(rows, q)}


def _quotient_search(quotients, width):
    dp = {}
    all_masks = sorted(range(1, 1 << quotients.n), key=lambda x: (x.bit_count(), x))
    for mask in all_masks:
        data = quotients.get(mask)
        if data["q"] > width:
            continue
        if mask.bit_count() == 1:
            dp[mask] = _leaf_tree(quotients, mask)
            continue
        found = False
        for a, b in _splits(mask):
            if a not in dp or b not in dp:
                continue
            for left, right in ((a, b), (b, a)):
                rows = quotients.join(mask, left, right)
                cert = recognize(rows)
                if cert is not None:
                    dp[mask] = _join_tree(quotients, mask, dp[left], dp[right], cert, rows)
                    found = True
                    break
            if found:
                break
    return dp.get((1 << quotients.n) - 1)


def _refinements(global_classes, width):
    """All canonical partitions refining the global row partition, finitely."""
    mapping, state_colour, counts = [], [], []
    next_state = [0] * (len(global_classes) + 1)
    i = 0
    while i >= 0:
        if i == len(global_classes):
            yield tuple(mapping)
            chosen = None
        else:
            chosen = None
            for state in range(next_state[i], min(width, len(state_colour) + 1)):
                if state == len(state_colour) or state_colour[state] == global_classes[i]:
                    chosen = state
                    break
        if chosen is None:
            next_state[i] = 0
            i -= 1
            if i >= 0:
                state = mapping.pop()
                counts[state] -= 1
                if counts[state] == 0:
                    assert state == len(state_colour) - 1
                    state_colour.pop()
                    counts.pop()
            continue
        next_state[i] = chosen + 1
        if chosen == len(state_colour):
            state_colour.append(global_classes[i])
            counts.append(0)
        counts[chosen] += 1
        mapping.append(chosen)
        i += 1
        next_state[i] = 0


def _complete_search(quotients, width):
    """Finite complete bounded-state search, including latent refinements.

    This is deliberately explicit, not a promise to implement a search later.
    Canonical state naming loses nothing because the recognizers search port
    permutations.  Parent assignments are enumerated before queries exist.
    """
    dp = {}
    full = (1 << quotients.n) - 1
    masks = sorted(range(1, full + 1), key=lambda x: (x.bit_count(), x))
    for mask in masks:
        data = quotients.get(mask)
        dp[mask] = {}
        if data["q"] > width:
            continue
        if mask.bit_count() == 1:
            for mapping in _refinements(data["classes"], width):
                dp[mask][mapping] = _leaf_tree(quotients, mask, mapping)
            continue
        for mapping in _refinements(data["classes"], width):
            found = False
            for a, b in _splits(mask):
                for left, right in ((a, b), (b, a)):
                    for lm, lt in dp[left].items():
                        for rm, rt in dp[right].items():
                            rows = quotients.join(mask, left, right, lm, rm, mapping)
                            if rows is None:
                                continue
                            certificate = recognize(rows)
                            if certificate is not None:
                                tree = _join_tree(quotients, mask, lt, rt, certificate, rows, mapping)
                                if mask == full:
                                    return tree
                                dp[mask][mapping] = tree
                                found = True
                                break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
    return None


def _fallback(quotients, mask):
    if mask.bit_count() == 1:
        return _leaf_tree(quotients, mask)
    left = mask & -mask
    right = mask ^ left
    rows = quotients.join(mask, left, right)
    return _join_tree(quotients, mask, _fallback(quotients, left), _fallback(quotients, right),
                      {"kind": "table", "rows": rows}, rows)


def _flatten(tree):
    nodes = []

    def visit(t):
        node = {k: v for k, v in t.items() if k not in ("left_tree", "right_tree", "region")}
        if "left_tree" in t:
            node["left"] = visit(t["left_tree"])
            node["right"] = visit(t["right_tree"])
            node["certificate"].update(_compiled_fields(node["certificate"]))
        node["id"] = len(nodes)
        nodes.append(node)
        return node["id"]

    root = visit(tree)
    return nodes, root


def node_region(design, region_id):
    """Derive scope from child pointers; no quadratic scope lists are retained."""
    result, stack = [], [region_id]
    while stack:
        node = design["nodes"][stack.pop()]
        if "leaf" in node:
            result.append(node["leaf"])
        else:
            stack.extend([node["left"], node["right"]])
    return sorted(result)


def regions(design):
    """Transient convenience index, not part of the retained instruction."""
    return {node["id"]: node_region(design, node["id"]) for node in design["nodes"]}


def synthesize(table, max_states=None, complete=False):
    quotients = Quotients(table)
    width = max(quotients.shape) if max_states is None else max_states
    if type(width) is not int or width < 1:
        raise ValueError("max_states must be a positive integer")
    tree = _quotient_search(quotients, width)
    status = "compact_quotient"
    if tree is None and complete:
        tree = _complete_search(quotients, width)
        status = "compact_refinement"
    if tree is None:
        tree = _fallback(quotients, (1 << quotients.n) - 1)
        status = "exact_fallback"
    nodes, root = _flatten(tree)
    design = {"version": VERSION, "positions": table["positions"], "outputs": table["outputs"],
              "nodes": nodes, "root": root, "status": status, "width_bound": width,
              "search_complete": bool(complete), "root_output": []}
    design["parents"] = [None] * len(nodes)
    for node in nodes:
        if "leaf" not in node:
            design["parents"][node["left"]] = [node["id"], 1]
            design["parents"][node["right"]] = [node["id"], 0]
    root_node = nodes[root]
    output_by_global_class = []
    for assignment in quotients.get((1 << quotients.n) - 1)["reps"]:
        index = sum(x * s for x, s in zip(assignment, quotients.strides))
        output_by_global_class.append(table["values"][index])
    design["root_output"] = [output_by_global_class[c] for c in root_node["global_map"]]
    design["preprocessing"] = {"expanded_rows": len(table["values"]),
                               "row_signature_cells_examined": quotients.cells_examined,
                               "subsets_examined": len(quotients.cache)}
    return design


def load_example(design, assignment):
    """Construct every intermediate mark; this is charged per example."""
    if len(assignment) != len(design["positions"]):
        raise ValueError("Wrong number of inputs")
    for x, position in zip(assignment, design["positions"]):
        if type(x) is not int or not 0 <= x < len(position["alphabet"]):
            raise ValueError("Bad input-alphabet index")
    states = []
    for node in design["nodes"]:
        if "leaf" in node:
            state = node["encoding"][assignment[node["leaf"]]]
        else:
            state = operation(node["certificate"], states[node["left"]], states[node["right"]])
        states.append(state)
    return {"inputs": list(assignment), "states": states,
            "output": design["root_output"][states[design["root"]]],
            "constructed_marks": len(states), "joins_evaluated": len(design["positions"]) - 1}


def evaluate(design, assignment):
    return load_example(design, assignment)["output"]


def _parents(design):
    if "parents" in design:
        return design["parents"]
    parents = {}
    for node in design["nodes"]:
        if "leaf" not in node:
            parents[node["left"]] = (node["id"], True)
            parents[node["right"]] = (node["id"], False)
    return parents


def substitute(design, donor, recipient, region_id):
    nodes, parents = design["nodes"], _parents(design)
    if not 0 <= region_id < len(nodes):
        raise ValueError("Unknown derived region")
    state = donor["states"][region_id]
    trace = [{"node": region_id, "state": state}]
    current = region_id
    while current != design["root"]:
        parent, is_left = parents[current]
        node = nodes[parent]
        sibling = node["right"] if is_left else node["left"]
        fixed = recipient["states"][sibling]
        state = operation(node["certificate"], state, fixed) if is_left else operation(node["certificate"], fixed, state)
        trace.append({"node": parent, "state": state, "fixed_sibling": sibling, "fixed_state": fixed})
        current = parent
    return {"output": design["root_output"][state], "trace": trace,
            "joins_evaluated": len(trace) - 1, "new_marks": len(trace)}


def accepted_states(design, recipient, region_id, desired_output, include_witnesses=True):
    """Pull a whole allowed set back along the exposed path, without the table."""
    nodes, parents = design["nodes"], _parents(design)
    if not 0 <= region_id < len(nodes):
        raise ValueError("Unknown derived region")
    path, current = [], region_id
    while current != design["root"]:
        parent, is_left = parents[current]
        path.append((parent, current, is_left))
        current = parent
    if type(desired_output) is not int or not 0 <= desired_output < len(design["outputs"]):
        raise ValueError("Unknown output-alphabet index")
    allowed = [value == desired_output for value in design["root_output"]]
    steps, inspected = [], 0
    for parent, child, is_left in reversed(path):
        node = nodes[parent]
        sibling = node["right"] if is_left else node["left"]
        fixed = recipient["states"][sibling]
        before = [q for q, accepted in enumerate(allowed) if accepted]
        candidates = range(nodes[child]["q"])
        allowed = [allowed[operation(node["certificate"], x, fixed) if is_left
                           else operation(node["certificate"], fixed, x)] for x in candidates]
        inspected += nodes[child]["q"]
        steps.append({"join": parent, "child": child, "sibling": sibling, "fixed": fixed,
                      "allowed_parent": before,
                      "allowed_child": [q for q, accepted in enumerate(allowed) if accepted],
                      "candidate_marks_inspected": nodes[child]["q"]})
    states = [q for q, accepted in enumerate(allowed) if accepted]
    class_mask = [False] * (max(nodes[region_id]["global_map"]) + 1)
    for state in states:
        class_mask[nodes[region_id]["global_map"][state]] = True
    classes = [q for q, accepted in enumerate(class_mask) if accepted]
    answer = {"states": states, "global_classes": classes, "steps": steps,
              "candidate_marks_inspected": inspected,
              "membership_cells_initialized": nodes[design["root"]]["q"] + inspected}
    if include_witnesses:
        witnesses = {str(x): realize_state(design, region_id, x) for x in states}
        answer["state_witnesses"] = witnesses
        answer["witness_leaf_entries_constructed"] = sum(len(w) for w in witnesses.values())
    return answer


def realize_state(design, region_id, state):
    """Unfold witness pointers, writing each original input exactly once."""
    answer, stack = {}, [(region_id, state)]
    while stack:
        current, wanted = stack.pop()
        node = design["nodes"][current]
        if not 0 <= wanted < node["q"]:
            raise ValueError("Invalid state")
        witness = node["witness"][wanted]
        if "leaf" in node:
            answer[str(node["leaf"])] = witness
        else:
            left, right = witness
            stack.append((node["right"], right))
            stack.append((node["left"], left))
    return answer


def enumerate_realizations(design, region_id, allowed_states):
    """Enumerate all originals; copy a tuple only when emitting a full result.

    Each call scans at most q_left*q_right local pairs. A mutable assignment
    avoids copying every intermediate partial tuple on an unbalanced tree.
    """
    assignment = {}

    def visit(current, allowed):
        node = design["nodes"][current]
        if "leaf" in node:
            key = str(node["leaf"])
            for value, state in enumerate(node["encoding"]):
                if state in allowed:
                    assignment[key] = value
                    yield None
            assignment.pop(key, None)
            return
        left, right = design["nodes"][node["left"]], design["nodes"][node["right"]]
        for x in range(left["q"]):
            for y in range(right["q"]):
                if operation(node["certificate"], x, y) in allowed:
                    for _ in visit(left["id"], {x}):
                        for _ in visit(right["id"], {y}):
                            yield None

    for _ in visit(region_id, set(allowed_states)):
        yield dict(assignment)


def storage_report(design):
    """Conservative packed-bit bound, plus actual JSON and opaque-key bytes.

    Every integer in the retained structural data is charged at one common
    fixed width; list lengths and node type tags are charged as integers.
    This is an upper bound for a direct prefix-length binary serialization.
    ``preprocessing`` is run metadata, not a source-dependent reader legend.
    """
    data = {k: v for k, v in design.items() if k not in ("positions", "outputs", "preprocessing")}
    integers = []
    tags = 0

    def walk(value):
        nonlocal tags
        if type(value) is int:
            integers.append(value)
        elif isinstance(value, list):
            integers.append(len(value))
            for item in value:
                walk(item)
        elif isinstance(value, dict):
            integers.append(len(value))
            for item in value.values():
                walk(item)
        elif isinstance(value, (str, bool)):
            tags += 1
        elif value is None:
            tags += 1
        else:
            raise TypeError(type(value))

    walk(data)
    # Position/alphabet cardinalities and their positional indices are structural.
    integers += [len(design["positions"]), len(design["outputs"])]
    integers += [len(p["alphabet"]) for p in design["positions"]]
    width = max(1, max(integers, default=0).bit_length())
    key_strings = [p["name"] for p in design["positions"]]
    key_strings += [s for p in design["positions"] for s in p["alphabet"]]
    key_strings += design["outputs"]
    key_bytes = sum(len(s.encode("utf-8")) for s in key_strings)
    # Byte lengths are retained explicitly; their bit-length can exceed width.
    key_length_bits = sum(max(1, len(s.encode("utf-8")).bit_length()) * 2 + 1 for s in key_strings)
    bound = width * (len(integers) + tags) + key_length_bits + 2 * width.bit_length() + 1
    return {"structural_and_key_length_bits_upper_bound": bound,
            "opaque_key_payload_bits": 8 * key_bytes,
            "total_packed_bits_upper_bound": bound + 8 * key_bytes,
            "json_bytes": len(json.dumps(design, separators=(",", ":")).encode("utf-8")),
            "state_marks": sum(node["q"] for node in design["nodes"]),
            "integer_field_width_bits": width, "integer_fields_and_tags": len(integers) + tags}


def _read(path):
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    produce = commands.add_parser("produce")
    produce.add_argument("table")
    produce.add_argument("design")
    produce.add_argument("--max-states", type=int)
    produce.add_argument("--complete", action="store_true")
    query = commands.add_parser("query")
    query.add_argument("design")
    query.add_argument("--recipient", required=True, help="JSON input-index list")
    query.add_argument("--region", required=True, type=int)
    query.add_argument("--desired", required=True, type=int, help="output-alphabet index")
    query.add_argument("--donor", help="Also substitute this separately loaded JSON input-index list")
    query.add_argument("--enumerate", action="store_true", help="List every matching original assignment")
    args = parser.parse_args()
    if args.command == "produce":
        design = synthesize(_read(args.table), args.max_states, args.complete)
        Path(args.design).write_text(json.dumps(design, indent=2) + "\n")
        print(json.dumps({"status": design["status"], "storage": storage_report(design)}, indent=2))
    else:
        design = _read(args.design)
        recipient = load_example(design, json.loads(args.recipient))
        answer = accepted_states(design, recipient, args.region, args.desired)
        if args.donor is not None:
            donor = load_example(design, json.loads(args.donor))
            answer["substitution"] = substitute(design, donor, recipient, args.region)
        if args.enumerate:
            answer["all_original_assignments"] = list(enumerate_realizations(design, args.region, answer["states"]))
        print(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main()
