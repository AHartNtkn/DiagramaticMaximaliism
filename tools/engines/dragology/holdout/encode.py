#!/usr/bin/env python3
"""Post-freeze, data-only encoder for four chips on the triangle graph.

This module uses only the Python standard library. It neither imports nor
changes any Q69 core module. The two descriptions of legal firing below are
independent: vector arithmetic constructs the table; token removal checks it.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations_with_replacement, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERTICES = ("A", "B", "C")
TOTAL = 4
SELECTED_UTC = "2026-12-01T03:51:44Z"
FREEZE_SHA256 = "0a4e5b1b4a3bc6bc0aae0764161bb8e1fd207a465db3b9b01d627f26b8269eba"
DOMAIN = "Four indistinguishable chips on the triangle graph K3, with legal single-vertex chip-firing and explicit self-targets."
DATA_RELATIVE = "data/holdout_chip_firing.json"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rational(value):
    number = Fraction(value)
    return str(number.numerator) if number.denominator == 1 else f"{number.numerator}/{number.denominator}"


def state_id(counts):
    return "c_" + "_".join(map(str, counts))


def handle(vertex):
    return "handle:" + vertex


def visual(kind, x, y, w=0, h=0, text="", **extras):
    result = dict(kind=kind, x=rational(x), y=rational(y),
                  w=rational(w), h=rational(h), text=text)
    result.update({key: rational(value) for key, value in extras.items()})
    return result


def firing(counts, index):
    if counts[index] < 2:
        return None
    return tuple(value + (1 if position != index else -2)
                 for position, value in enumerate(counts))


def token_firing(counts, index):
    tokens = [vertex for vertex, number in zip(VERTICES, counts)
              for _ in range(number)]
    source = VERTICES[index]
    if tokens.count(source) < 2:
        return None
    tokens.remove(source)
    tokens.remove(source)
    tokens.extend(vertex for vertex in VERTICES if vertex != source)
    counts_after = Counter(tokens)
    return tuple(counts_after[vertex] for vertex in VERTICES)


def residue(counts):
    a, b, c = counts
    return [(b - a) % 3, (c - a) % 3]


def fixed_graph(counts):
    positions = dict(A=(64, 160), B=(256, 160), C=(160, 32))
    records = {}
    for first, second in (("A", "B"), ("B", "C"), ("C", "A")):
        x, y = positions[first]
        end_x, end_y = positions[second]
        records["edge:" + first + second] = visual(
            "line", x, y, 2, 2, x2=end_x, y2=end_y)
    for vertex, count in zip(VERTICES, counts):
        x, y = positions[vertex]
        records[handle(vertex)] = visual("rect", x, y, 28, 24, vertex)
        records["count:" + vertex] = visual("text", x, y + 28, 16, 20, str(count))
    return records


def count_heights(counts):
    records = {"baseline": visual("line", 40, 164, 2, 2, x2=280, y2=164)}
    for vertex, count, x in zip(VERTICES, counts, (64, 160, 256)):
        y = 164 - 12 * count
        records["stem:" + vertex] = visual("line", x, 164, 2, 2, x2=x, y2=y)
        records[handle(vertex)] = visual("rect", x, y, 28, 24, vertex)
        records["count:" + vertex] = visual("text", x, 192, 16, 20, str(count))
    return records


def barycentric(counts):
    _, b, c = counts
    point = (60 + 48 * b, 220 - 48 * c)
    corners = dict(A=(60, 220), B=(252, 220), C=(60, 28))
    offsets = dict(A=(-20, 16), B=(20, 16), C=(0, -24))
    records = {}
    for first, second in (("A", "B"), ("B", "C"), ("C", "A")):
        x, y = corners[first]
        end_x, end_y = corners[second]
        records["simplex:" + first + second] = visual(
            "line", x, y, 2, 2, x2=end_x, y2=end_y)
    for vertex in VERTICES:
        x, y = corners[vertex]
        records["corner:" + vertex] = visual("text", x, y - 18, 28, 16, "4" + vertex)
    records["state-point"] = visual("point", *point, 6, 6)
    for vertex, count in zip(VERTICES, counts):
        dx, dy = offsets[vertex]
        x, y = point[0] + dx, point[1] + dy
        records[handle(vertex)] = visual("rect", x, y, 28, 24, vertex)
        records["count:" + vertex] = visual("text", x, y + 18, 16, 16, str(count))
    return records


def assert_semantics(data, counts_list):
    # Alternate enumeration by four unordered tokens, not by integer solutions.
    token_states = set()
    for tokens in combinations_with_replacement(VERTICES, TOTAL):
        token_counts = Counter(tokens)
        token_states.add(tuple(token_counts[vertex] for vertex in VERTICES))
    assert set(counts_list) == token_states
    assert len(counts_list) == 15
    assert all(sum(counts) == 4 and min(counts) >= 0 for counts in counts_list)

    id_to_counts = {state_id(counts): counts for counts in counts_list}
    actual = {(edge["source"], edge["handle"], edge["target"])
              for edge in data["transitions"]}
    assert len(actual) == len(data["transitions"])
    expected = set()
    nontrivial = []
    for counts in counts_list:
        for index, vertex in enumerate(VERTICES):
            source = state_id(counts)
            expected.add((source, handle(vertex), source))
            after = token_firing(counts, index)
            assert after == firing(counts, index)
            if after is not None:
                assert after in token_states and sum(after) == sum(counts)
                assert residue(counts) == residue(after)
                expected.add((source, handle(vertex), state_id(after)))
                nontrivial.append((counts, index, after))
    assert actual == expected
    assert len(actual) == 63 and len(nontrivial) == 18
    assert sum(source == target for source, _, target in actual) == 45

    # Every whole render identifies counts, even if one selected anchor aliases.
    for layout in data["layouts"]:
        seen = set()
        for state, records in layout["renders"].items():
            counts = id_to_counts[state]
            reconstructed = tuple(int(records["count:" + vertex]["text"])
                                  for vertex in VERTICES)
            assert reconstructed == counts
            seen.add(reconstructed)
            assert all(handle(vertex) in records for vertex in VERTICES)
        assert len(seen) == 15

    by_layout = {layout["id"]: layout["renders"] for layout in data["layouts"]}
    assert len(by_layout) == 3
    for counts in counts_list:
        state = state_id(counts)
        height = by_layout["count-heights"][state]
        bary = by_layout["barycentric-simplex"][state]
        for vertex, count in zip(VERTICES, counts):
            assert Fraction(height[handle(vertex)]["y"]) == 164 - 12 * count
        point = bary["state-point"]
        recovered_b = (Fraction(point["x"]) - 60) / 48
        recovered_c = (220 - Fraction(point["y"])) / 48
        assert (4 - recovered_b - recovered_c, recovered_b, recovered_c) == counts
        assert (height[handle("A")]["y"] == height[handle("B")]["y"]) == (counts[0] == counts[1])

    squared_distances = defaultdict(set)
    changed_record_counts = defaultdict(set)
    for before, index, after in nontrivial:
        source, target, selected = state_id(before), state_id(after), handle(VERTICES[index])
        for layout, renders in by_layout.items():
            left, right = renders[source], renders[target]
            dx = Fraction(right[selected]["x"]) - Fraction(left[selected]["x"])
            dy = Fraction(right[selected]["y"]) - Fraction(left[selected]["y"])
            squared_distances[layout].add(dx * dx + dy * dy)
            changed_record_counts[layout].add(sum(left[key] != right[key] for key in left))
    assert squared_distances["fixed-graph"] == {0}
    assert squared_distances["count-heights"] == {576}
    assert squared_distances["barycentric-simplex"] == {4608, 11520}
    assert changed_record_counts == {
        "fixed-graph": {3}, "count-heights": {9}, "barycentric-simplex": {7}}

    # The designated reader question is exactly equality of A and B counts.
    for state, counts in id_to_counts.items():
        assert data["reader"]["answers"][state] == (counts[0] == counts[1])
    views = {view["id"]: view["values"] for view in data["views"]}
    assert set(views) == {"counts", "sorted-counts", "A-count", "firing-residues", "A-equals-B"}
    fibres = {}
    for view, values in views.items():
        sizes = Counter(json.dumps(value, sort_keys=True) for value in values.values())
        fibres[view] = sorted(sizes.values())
    assert fibres == {
        "counts": [1] * 15,
        "sorted-counts": [3, 3, 3, 6],
        "A-count": [1, 2, 3, 4, 5],
        "firing-residues": [5, 5, 5],
        "A-equals-B": [3, 12],
    }
    assert all(set(values) == set(data["states"]) for values in views.values())
    return {
        "states": 15, "contexts": 45, "transitions": 63,
        "self_targets": 45, "legal_nonself_firings": 18,
        "singleton_contexts": 27, "two_target_contexts": 18,
        "view_fibre_sizes": fibres,
        "nonself_squared_anchor_distances": {
            key: sorted(map(rational, values), key=Fraction)
            for key, values in squared_distances.items()},
        "nonself_changed_record_counts": {
            key: sorted(values) for key, values in changed_record_counts.items()},
        "independent_semantics_assertions": "passed",
        "core_imports": [],
    }


def main():
    assert digest(ROOT / "freeze-manifest.json") == FREEZE_SHA256
    counts_list = [counts for counts in product(range(TOTAL + 1), repeat=3)
                   if sum(counts) == TOTAL]
    states = [state_id(counts) for counts in counts_list]
    transitions = []
    for counts in counts_list:
        for index, vertex in enumerate(VERTICES):
            source = state_id(counts)
            transitions.append(dict(source=source, handle=handle(vertex), target=source))
            after = firing(counts, index)
            if after is not None:
                transitions.append(dict(source=source, handle=handle(vertex), target=state_id(after)))
    view_functions = {
        "counts": lambda counts: list(counts),
        "sorted-counts": lambda counts: sorted(counts),
        "A-count": lambda counts: counts[0],
        "firing-residues": residue,
        "A-equals-B": lambda counts: counts[0] == counts[1],
    }
    render_functions = {
        "fixed-graph": fixed_graph,
        "count-heights": count_heights,
        "barycentric-simplex": barycentric,
    }
    data = {
        "version": 1,
        "kind": "finite",
        "id": "holdout-triangle-chip-firing",
        "world": "4",
        "states": states,
        "initial": state_id((2, 1, 1)),
        "handles": [handle(vertex) for vertex in VERTICES],
        "transitions": transitions,
        "labels": {state_id(counts): ", ".join(f"{vertex}={count}" for vertex, count in zip(VERTICES, counts))
                   for counts in counts_list},
        "models": {state_id(counts): {"chips": list(counts), "vertices": list(VERTICES), "total": TOTAL}
                   for counts in counts_list},
        "layouts": [
            {"id": layout, "renders": {state_id(counts): renderer(counts) for counts in counts_list}}
            for layout, renderer in render_functions.items()],
        "views": [{"id": name, "values": {state_id(counts): function(counts) for counts in counts_list}}
                  for name, function in view_functions.items()],
        "lift_queries": [
            {"view": "counts", "value": [2, 1, 1]},
            {"view": "counts", "value": [4, 0, 1]},
            {"view": "sorted-counts", "value": [0, 1, 3]},
            {"view": "sorted-counts", "value": [0, 0, 4]},
            {"view": "A-count", "value": 2},
            {"view": "A-count", "value": 5},
            {"view": "firing-residues", "value": [2, 2]},
            {"view": "A-equals-B", "value": True},
        ],
        "reader": {
            "answers": {state_id(counts): counts[0] == counts[1] for counts in counts_list},
            "sequential": [{"kind": "text", "record": "count:" + vertex} for vertex in VERTICES],
            "spatial": [{"kind": "equal_y", "records": [handle("A"), handle("B")]}],
        },
    }
    checks = assert_semantics(data, counts_list)
    destination = ROOT / DATA_RELATIVE
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    checks["data_sha256"] = digest(destination)
    (ROOT / "holdout/encoder_checks.json").write_text(
        json.dumps(checks, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    receipt = {
        "schema": "q69-holdout-v1",
        "freeze_manifest_sha256": FREEZE_SHA256,
        "selected_utc": SELECTED_UTC,
        "domain": DOMAIN,
        "selection_method": "fresh agent chose after reading frozen schema, before training data",
        "data_files": [{"path": DATA_RELATIVE, "sha256": digest(destination)}],
        "encoder": {"path": "holdout/encode.py", "sha256": digest(Path(__file__))},
    }
    (ROOT / "holdout-receipt.json").write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(checks, sort_keys=True))


if __name__ == "__main__":
    main()
