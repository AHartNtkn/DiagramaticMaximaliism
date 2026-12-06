#!/usr/bin/env python3
"""Exhaust every binary raster map, then solve its exact reader problem.

No chart templates or hand-selected cue list. A source is a finite index;
an image is a width-bit raster. A read returns the bit at one addressed
site and costs one. A leaf must output ONE witness legal in every source
still possible there. Branch memory and decoding tables are explicit in
the returned tree. The example bounds depth by the number of raster sites.
"""
from functools import lru_cache
from itertools import product
import json
import math


def best_reader(images, valid):
    """valid[x] is a frozenset of legal witnesses for hidden source x."""
    width = len(images[0])

    @lru_cache(None)
    def solve(states):
        common = set(valid[states[0]])
        for x in states[1:]:
            common.intersection_update(valid[x])
        if common:
            witness = min(common, key=repr)
            return (0, ("return", witness))
        best = (math.inf, None)
        for site in range(width):
            blocks = tuple(tuple(x for x in states if images[x][site] == bit)
                           for bit in (0, 1))
            if not all(blocks):
                continue
            children = tuple(solve(block) for block in blocks)
            cost = 1 + max(child[0] for child in children)
            if cost < best[0]:
                best = (cost, ("inspect", site,
                               children[0][1], children[1][1]))
        return best

    return solve(tuple(range(len(images))))


def synthesize(width, tasks):
    """Return all Pareto-optimal raw raster maps and their reader trees."""
    n = len(tasks[0])
    assert all(len(task) == n for task in tasks)
    alphabet = tuple(product((0, 1), repeat=width))
    adequate = []
    inspected = 0
    for images in product(alphabet, repeat=n):
        inspected += 1
        readers = tuple(best_reader(images, task) for task in tasks)
        costs = tuple(reader[0] for reader in readers)
        if all(math.isfinite(cost) for cost in costs):
            adequate.append((costs, images, tuple(r[1] for r in readers)))
    vectors = set(row[0] for row in adequate)
    frontier = {v for v in vectors
                if not any(all(a <= b for a, b in zip(u, v)) and u != v
                           for u in vectors)}
    selected = [row for row in adequate if row[0] in frontier]
    return dict(width=width, examined=inspected, adequate=len(adequate),
                frontier=sorted(frontier), attaining=len(selected),
                example=min(selected, key=lambda row: (row[1], row[0]))
                if selected else None)


def singleton(values):
    return tuple(frozenset((v,)) for v in values)


def main():
    sources = tuple(product((0, 1), repeat=2))
    first = singleton(a for a, b in sources)
    parity = singleton(a ^ b for a, b in sources)
    joint = singleton((a, a ^ b) for a, b in sources)
    independent = [synthesize(width, (first, parity, joint))
                   for width in (1, 2)]
    raw = tuple((a, b) for a, b in sources)
    raw_costs = tuple(best_reader(raw, task)[0]
                      for task in (first, parity, joint))
    redundant_joint = singleton((a, a) for a, b in sources)
    redundant = synthesize(1, (first, first, redundant_joint))
    witness_task = (frozenset(("a", "b")), frozenset(("b", "c")),
                    frozenset(("a", "c")))
    assert all(witness_task[i] & witness_task[j]
               for i in range(3) for j in range(i))
    assert not set.intersection(*(set(v) for v in witness_task))
    hypergraph = synthesize(1, (witness_task,))
    assert independent[0]["adequate"] == 0
    assert independent[1]["examined"] == 256
    assert independent[1]["adequate"] == 24
    assert independent[1]["frontier"] == [(1, 1, 2)]
    assert independent[1]["attaining"] == 8
    assert raw_costs == (1, 2, 2)
    assert redundant["frontier"] == [(1, 1, 1)]
    assert redundant["attaining"] == 2
    assert hypergraph["frontier"] == [(1,)]
    print(json.dumps(dict(scope="Semantic-channel USE frontier for all raw binary raster maps. The arbitrary decoder is treated as available and is not transmitted in this legacy experiment; this is not the revised end-to-end reader certificate. Synthesis and creation costs are separate.",
                          fixed_LUT_accounting={"two_pixel_map_storage_bits": 8,
                                                "one_pixel_map_storage_bits": 4,
                                                "two_pixel_map_candidates_evaluated": 256,
                                                "source_bits_needed_to_address_LUT": 2,
                                                "pixel_writes_per_two_pixel_render": 2},
                          streaming_accounting="The selected (a,a xor b) map adds one XOR per source render relative to raw (a,b). These arithmetic operations are not pixel-inspection time units.",
                          source_order=sources, independent=independent,
                          raw_source_raster_costs=raw_costs,
                          changed_law_redundant=redundant,
                          nonpairwise_witness=hypergraph), indent=2))


if __name__ == "__main__":
    main()
