#!/usr/bin/env python3
"""Behavioral tests against raw multiset execution; no producer-derived oracle."""
import copy
import itertools
import random
import unittest
from collections import deque

import producer
import reader
import checker


def raw(species, rows):
    return {"species": species, "rules": [{"u": u, "v": v} for u, v in rows]}


def productions(vectors):
    return raw(["x", "y"], [([0, 0], list(v)) for v in vectors])


def marker_source(yields, edges, globals_=()):
    count = len(yields)
    species = ["resource"] + [f"marker_{i}" for i in range(count)]
    rows = []
    for d in globals_:
        u, v = [0] * (count + 1), [0] * (count + 1)
        v[0] = d
        rows.append((u, v))
    for i, j in edges:
        for s, t in ((i, j), (j, i)):
            u, v = [0] * (count + 1), [0] * (count + 1)
            u[s + 1] = v[t + 1] = 1
            rows.append((u, v))
    for i, ds in enumerate(yields):
        for d in ds:
            u, v = [0] * (count + 1), [0] * (count + 1)
            u[i + 1] = v[i + 1] = 1
            v[0] = d
            rows.append((u, v))
    return raw(species, rows)


def bounded_raw_reach(source, start, bounds):
    start = tuple(start)
    seen, queue = {start}, deque([start])
    while queue:
        state = queue.popleft()
        for rule in source["rules"]:
            if all(x >= u for x, u in zip(state, rule["u"])):
                nxt = tuple(x - u + v for x, u, v in zip(state, rule["u"], rule["v"]))
                if all(x <= b for x, b in zip(nxt, bounds)) and nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    return seen


class EndToEnd(unittest.TestCase):
    def certificate(self, source):
        cert = producer.build(source)
        checker.check_certificate(cert)
        return cert

    def answer(self, cert, start, target):
        result = reader.decide(cert, start, target)
        if result["status"] == "reachable":
            history = reader.expand_history(result)
            checker.verify_history(cert["source"], start, history, target)
        return result["status"]

    def test_required_production_families_and_added_generator(self):
        source = productions([(2, 2), (1, 2), (2, 3)])
        cert = self.certificate(source)
        for k in range(70):
            self.assertEqual(self.answer(cert, [0, 0], [k, k]),
                             "reachable" if k % 2 == 0 else "unreachable")
            self.assertEqual(self.answer(cert, [0, 0], [k, k + 1]),
                             "reachable" if k >= 1 else "unreachable")
        changed = self.certificate(productions([(2, 2), (1, 2), (2, 3), (1, 1)]))
        for k in range(40):
            self.assertEqual(self.answer(changed, [0, 0], [k, k]), "reachable")

    def test_unfamiliar_planar_family_and_nonzero_start(self):
        for modulus in range(2, 9):
            source = productions([(modulus, modulus), (1, 2), (2, 3)])
            cert = self.certificate(source)
            start = [3, 7]
            for d, n in itertools.product(range(6), range(16)):
                target = [start[0] + d + n, start[1] + 2 * d + n]
                expected = "reachable" if d >= n % modulus else "unreachable"
                self.assertEqual(self.answer(cert, start, target), expected)

    def test_guard_difference_and_postdesign_start_change(self):
        guarded = raw(["a", "c"], [([0, 0], [2, 0]), ([0, 1], [1, 1])])
        free = raw(["a", "c"], [([0, 0], [2, 0]), ([0, 0], [1, 0])])
        g, f = self.certificate(guarded), self.certificate(free)
        for k in range(35):
            self.assertEqual(self.answer(g, [0, 0], [k, 0]),
                             "reachable" if k % 2 == 0 else "unreachable")
            for cert, start, target in ((f, [0, 0], [k, 0]),
                                         (g, [0, 1], [k, 1]),
                                         (f, [0, 1], [k, 1])):
                self.assertEqual(self.answer(cert, start, target), "reachable")

    def test_components_small_holes_and_bridge(self):
        source = marker_source([[4], [], [5], [6], [10], []], [(0, 1), (1, 2), (3, 4)])
        cert = self.certificate(source)
        for s in range(6):
            start = [0] * 7
            start[s + 1] = 1
            seen = bounded_raw_reach(source, start, [45] + [1] * 6)
            for target_marker, k in itertools.product(range(6), range(46)):
                target = [k] + [0] * 6
                target[target_marker + 1] = 1
                self.assertEqual(self.answer(cert, start, target),
                                 "reachable" if tuple(target) in seen else "unreachable")
        bridge = marker_source([[4], [], [5], [6], [10], []],
                               [(0, 1), (1, 2), (3, 4), (2, 3)])
        bridged = self.certificate(bridge)
        for s in range(5):
            start = [0] * 7
            start[s + 1] = 1
            for k in (6, 11, 13):
                target = start.copy()
                target[0] = k
                self.assertEqual(self.answer(bridged, start, target), "reachable")
            target = start.copy()
            target[0] = 7
            self.assertEqual(self.answer(bridged, start, target), "unreachable")

    def test_random_graphs_against_exhaustive_raw_execution(self):
        rng = random.Random(136)
        for _ in range(35):
            size = rng.randrange(1, 7)
            ys = [[rng.randrange(1, 13) for _ in range(rng.randrange(3))] for i in range(size)]
            edges = [(i, j) for i in range(size) for j in range(i + 1, size) if rng.randrange(4) == 0]
            source = marker_source(ys, edges)
            cert = self.certificate(source)
            for s in range(size):
                start = [2] + [0] * size
                start[s + 1] = 1
                seen = bounded_raw_reach(source, start, [32] + [1] * size)
                for k in range(31):
                    target = start.copy()
                    target[0] += k
                    self.assertEqual(self.answer(cert, start, target),
                                     "reachable" if tuple(target) in seen else "unreachable")

    def test_random_productions_against_exhaustive_raw_execution(self):
        rng = random.Random(137)
        for _ in range(25):
            vectors = [(1, 1), (1, 3)]
            vectors += [(rng.randrange(1, 5), rng.randrange(1, 8)) for i in range(2)]
            source = productions(vectors)
            cert = self.certificate(source)
            seen = bounded_raw_reach(source, [0, 0], [16, 16])
            for x, y in itertools.product(range(17), repeat=2):
                self.assertEqual(self.answer(cert, [0, 0], [x, y]),
                                 "reachable" if (x, y) in seen else "unreachable")

    def test_rule_and_piece_renaming(self):
        source = marker_source([[4], [], [5], [6], [10]], [(0, 1), (1, 2), (3, 4)])
        perm = [4, 1, 5, 2, 0, 3]
        renamed = raw([f"opaque_{j * 37}" for j in range(6)],
                      [([r["u"][i] for i in perm], [r["v"][i] for i in perm])
                       for r in reversed(source["rules"])])
        c0, c1 = self.certificate(source), self.certificate(renamed)
        for s in range(5):
            start = [0] * 6
            start[s + 1] = 1
            for k in range(25):
                target = start.copy()
                target[0] = k
                self.assertEqual(self.answer(c0, start, target),
                                 self.answer(c1, [start[i] for i in perm], [target[i] for i in perm]))

    def test_every_two_step_composite_preserves_answers(self):
        source = marker_source([[3], [4], [6]], [(0, 1)])
        cert = self.certificate(source)
        for i, j in itertools.product(range(len(source["rules"])), repeat=2):
            changed = copy.deepcopy(source)
            changed["rules"].append(checker.compose(source, i, j))
            new = self.certificate(changed)
            for s in range(3):
                start = [0] * 4
                start[s + 1] = 1
                for k in range(18):
                    target = start.copy()
                    target[0] = k
                    self.assertEqual(self.answer(cert, start, target), self.answer(new, start, target))

    def test_residual_class_sizes_and_distinguishing_suffixes(self):
        for m in range(3, 12):
            source = marker_source([[m, m + 1]], [])
            cert = self.certificate(source)
            chart = next(c for c in cert["charts"] if c["kind"] == "counter" and c["counter"] == 0)
            summary = chart["components"][0]["summary"]
            residual = reader.residual_shape(summary)
            c = m * (m - 1)
            self.assertEqual(residual, {"tail": c, "period": 1, "states": c + 1})
            for i in range(c):
                t = c - 1 - i
                self.assertFalse(checker.member(summary, i + t))
                self.assertTrue(checker.member(summary, i + 1 + t))
        summary = producer.semigroup([6, 10])
        self.assertEqual(reader.residual_shape(summary), {"tail": 15, "period": 2, "states": 17})

    def test_unsupported_guard_is_inconclusive(self):
        source = raw(["a", "c"], [([2, 0], [1, 1]), ([0, 1], [1, 0])])
        cert = self.certificate(source)
        self.assertEqual(self.answer(cert, [2, 0], [0, 2]), "inconclusive")

    def test_empty_alphabet_has_only_the_zero_state(self):
        for rules in ([], [([], [])]):
            cert = self.certificate(raw([], rules))
            self.assertEqual(self.answer(cert, [], []), "reachable")


if __name__ == "__main__":
    unittest.main(verbosity=2)
