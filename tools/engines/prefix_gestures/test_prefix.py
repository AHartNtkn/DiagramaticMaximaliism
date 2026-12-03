"""Compare the compiler to direct partition search on small source orders."""
import json
from itertools import combinations, permutations
from pathlib import Path
import unittest

from check import check
from lattice_synth import synthesise, replay


def partitions(items):
    if not items:
        yield []
        return
    head, *tail = items
    for blocks in partitions(tail):
        yield [[head], *blocks]
        for i in range(len(blocks)):
            yield [*blocks[:i], [head, *blocks[i]], *blocks[i + 1:]]


def order_trials():
    n = 4
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        order = {p for i, p in enumerate(pairs) if mask & 1 << i}
        if any((a, d) not in order for a, b in order for c, d in order if b == c):
            continue
        ideals = [m for m in range(1 << n) if all(not (m & 1 << b) or (m & 1 << a) for a, b in order)]
        chains = [blocks for blocks in partitions(list(range(n)))
                  if all((a, b) in order for block in blocks for a, b in combinations(block, 2))]
        linear_orders = [p for p in permutations(range(n)) if all(p.index(a) < p.index(b) for a, b in order)]
        for sequence in linear_orders:
            trace = [0]
            for event in sequence:
                trace.append(trace[-1] | 1 << event)
            spec = dict(states=list(map(str, ideals)), initial="0", leq=[[str(a), str(b)] for a in ideals
                         for b in ideals if a & b == a], traces=[list(map(str, trace))] * 2)
            # Count each contiguous run by direct inspection of the chain labels.
            objectives = []
            for blocks in chains:
                where = {e: i for i, block in enumerate(blocks) for e in block}
                starts = 1 + sum(where[a] != where[b] for a, b in zip(sequence, sequence[1:]))
                objectives.append(len(blocks) + 2 * starts)
            yield spec, min(objectives)


class PrefixTest(unittest.TestCase):
    def test_partition_search(self):
        for spec, expected in order_trials():
            cert = synthesise(spec)
            self.assertEqual(check(spec, cert)["objective"], expected)

    def test_same_object_different_allowed_changes(self):
        # No workload picks a preferred branch. Restricting one legal step must
        # change the controls even though the source order is identical.
        spec = json.loads((Path(__file__).parent / "examples/branches.json").read_text())
        spec.pop("traces")
        first = synthesise(spec)
        self.assertEqual(check(spec, first)["legal_ticks"], 10)
        spec["allowed"] = [["0", "a"]]
        second = synthesise(spec)
        self.assertEqual(check(spec, second)["legal_ticks"], 1)
        route = next(t for t in second["transitions"] if t["state"] == "0")
        second["replay"] = replay(second, spec, "0", [[route["chain"], 2]])
        self.assertEqual(second["replay"]["states"], ["0", "a"])
        self.assertTrue(second["replay"]["gestures"][0]["blocked"])
        check(spec, second)

    def test_trivial_lattice(self):
        spec = dict(states=["x"], initial="x", leq=[["x", "x"]])
        self.assertEqual(check(spec, synthesise(spec))["events"], 0)


if __name__ == "__main__":
    unittest.main()
