#!/usr/bin/env python3
"""Independent checks of two operator-selected printed-diagram actions.

This script does not read producer source, targets, or verification output.
Native facts come from the brief; readback formulas come from the two images.
Run: python3 operator-check.py
"""

import json


VERTICES = tuple("ABCDE")
ALLOWED = frozenset(("AB", "BC", "CD", "DE", "AC", "BD", "CE", "AE"))


def check_tree(edges):
    edges = frozenset(edges)
    assert edges <= ALLOWED, ("edge outside native graph", edges - ALLOWED)
    assert len(edges) == len(VERTICES) - 1, ("wrong edge count", edges)
    parent = {v: v for v in VERTICES}
    degrees = {v: 0 for v in VERTICES}

    def root(v):
        while parent[v] != v:
            v = parent[v]
        return v

    for edge in sorted(edges):
        u, v = edge
        assert u in parent and v in parent and u != v
        ru, rv = root(u), root(v)
        assert ru != rv, ("cycle", edge, sorted(edges))
        parent[ru] = rv
        degrees[u] += 1
        degrees[v] += 1

    assert len({root(v) for v in VERTICES}) == 1, ("disconnected", edges)
    return tuple(degrees[v] for v in VERTICES)


def readback(cycle, fixed_present, gap):
    cycle = frozenset(cycle)
    fixed_present = frozenset(fixed_present)
    assert not cycle & fixed_present
    assert gap in cycle
    return (cycle - {gap}) | fixed_present


def review(name, initial, cycle, fixed_present, chosen, predicted_degrees):
    initial = frozenset(initial)
    cycle = frozenset(cycle)
    fixed_present = frozenset(fixed_present)
    assert readback(cycle, fixed_present, "AE") == initial
    before = check_tree(initial)
    assert chosen in cycle - {"AE"}
    final = readback(cycle, fixed_present, chosen)
    after = check_tree(final)
    assert final - initial == {"AE"}
    assert initial - final == {chosen}
    assert after == predicted_degrees
    assert "AE" in final

    alternatives = []
    for gap in sorted(cycle - {"AE"}):
        candidate = readback(cycle, fixed_present, gap)
        check_tree(candidate)
        assert "AE" in candidate
        assert candidate ^ initial == {"AE", gap}
        alternatives.append({"gap": gap, "T": sorted(candidate)})

    # A later placement restores the previous gap and removes the new gap.
    # This checks the distinction identified in the initial main figure's text.
    for old_gap in cycle - {"AE"}:
        old = readback(cycle, fixed_present, old_gap)
        for new_gap in cycle - {"AE", old_gap}:
            new = readback(cycle, fixed_present, new_gap)
            assert new - old == {old_gap}
            assert old - new == {new_gap}
            assert "AE" in new
            check_tree(new)

    return {
        "figure": name,
        "chosen_gap": chosen,
        "recovered_T": sorted(final),
        "degrees_before": before,
        "degrees_after": after,
        "all_printed_open_destinations": alternatives,
        "native_legality": "connected, acyclic, four edges, all native vertices",
    }


def main():
    cases = [
        review(
            "physical-figure.png",
            {"AB", "BC", "CD", "DE"},
            {"AB", "BC", "CD", "DE", "AE"},
            set(),
            "BC",
            (2, 1, 1, 2, 2),
        ),
        review(
            "physical-triangle.png",
            {"BC", "AC", "BD", "CE"},
            {"AC", "CE", "AE"},
            {"BC", "BD"},
            "AC",
            (1, 2, 2, 1, 2),
        ),
    ]
    cycle = {"AB", "BC", "CD", "DE", "AE"}
    repeated_before = readback(cycle, set(), "BC")
    repeated_after = readback(cycle, set(), "CD")
    assert repeated_after - repeated_before == {"BC"}
    assert repeated_before - repeated_after == {"CD"}
    assert check_tree(repeated_before) == (2, 1, 1, 2, 2)
    assert check_tree(repeated_after) == (2, 2, 1, 1, 2)
    assert "AE" in repeated_after
    print(json.dumps({
        "selected_placements_checked": len(cases) + 1,
        "all_printed_open_destinations_checked": sum(
            len(case["all_printed_open_destinations"]) for case in cases
        ),
        "browser_events_issued": 0,
        "human_physical_placements_observed": 0,
        "cases": cases,
        "repeated_placement": {
            "from_gap": "BC",
            "to_gap": "CD",
            "recovered_T": sorted(repeated_after),
            "restored_edge": "BC",
            "removed_edge": "CD",
            "degrees_after": check_tree(repeated_after),
        },
        "result": "PASS",
    }, indent=2))


if __name__ == "__main__":
    main()
