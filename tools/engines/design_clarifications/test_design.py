import copy
from collections import deque
from functools import lru_cache
import itertools
import json
from pathlib import Path
import unittest

from design import build, check


def forward_readings(source):
    """Explore whole partial transformations and grammar state, reading words forward."""
    states = tuple(source["states"])
    selected = [states.index(x) for x in source["selected"]]
    initial = source["grammar"]["initial"], states
    seen, todo, meanings = {initial}, deque([initial]), set()
    while todo:
        q, outputs = todo.popleft()
        if q in source["grammar"]["accepting"]:
            row = tuple(outputs[i] is not None for i in selected)
            if any(row) and not all(row):
                meanings.add(row)
        for a, transitions in source["actions"].items():
            item = source["grammar"]["transitions"][a][q], tuple(
                transitions[y] if y is not None else None for y in outputs)
            if item not in seen:
                seen.add(item)
                todo.append(item)
    return tuple(sorted(meanings))


def brute_depth(meanings, pairs, bits):
    """Try all pair partitions of the use family and count distinct joint answers at each leaf."""
    @lru_cache(None)
    def d(group):
        if len(set(zip(*group))) <= 2**bits:
            return 0
        best = float("inf")
        for x, y in pairs:
            equal = tuple(r for r in group if r[x] == r[y])
            different = tuple(r for r in group if r[x] != r[y])
            if equal and different:
                best = min(best, 1 + max(d(equal), d(different)))
        return best
    return d(meanings)


class ClarificationTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((Path(__file__).parent / "examples/dial.json").read_text())

    def test_changed_native_laws_and_restricted_dialogues(self):
        for enabled in (["north"], ["north","amber"], ["north","south"]):
            self.source["actions"]["ring"] = {x: x if x in enabled else None for x in self.source["states"]}
            expected = forward_readings(self.source)
            for comparisons in (None, [], [["north","amber"]], [["north","amber"],["green","south"]]):
                if comparisons is None:
                    self.source.pop("comparisons", None)
                    pairs = list(itertools.combinations(range(6),2))
                else:
                    self.source["comparisons"] = comparisons
                    pairs = [(self.source["states"].index(x),self.source["states"].index(y)) for x,y in comparisons]
                for bits in range(4):
                    cert = build(self.source, bits)
                    check(self.source, bits, cert)
                    recovered = tuple(sorted(tuple(bool(row["mask"] >> i & 1) for i in range(6))
                                             for row in cert["readings"]))
                    self.assertEqual(expected, recovered)
                    policy = cert["policy"]
                    actual = policy.get("depth", 0 if policy["kind"] == "design" else float("inf"))
                    self.assertEqual(brute_depth(expected,pairs,bits),actual)

    def test_proof_obligations_and_empty_brief(self):
        initial = build(self.source,3)
        for action in ("drop-proof","wrong-decoder","wrong-partition"):
            report = copy.deepcopy(initial)
            if action == "drop-proof":
                report["closure"].pop()
            elif action == "wrong-decoder":
                report["policy"]["design"]["decoders"]["0"][0] ^= 1
            else:
                report["policy"]["design"]["blocks"].reverse()
            with self.assertRaises(ValueError):
                check(self.source, 3, report)
        self.source["selected"] = ["north"]
        cert = build(self.source,0)
        self.assertEqual(cert["policy"]["kind"],"inconsistent_brief")
        check(self.source,0,cert)
