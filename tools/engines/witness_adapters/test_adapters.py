from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import unittest

from workbench import build, check, read_witness

EXAMPLES = Path(__file__).parent / "examples"


def example(name):
    return json.loads((EXAMPLES / (name + ".json")).read_text())


class WitnessTests(unittest.TestCase):
    def test_every_allowed_output_on_every_interval(self):
        source = example("release")
        states = source["states"]
        # Enumerate the method's cuts independently, including nonnative cuts.
        for lo, hi in product(states, repeat=2):
            task = dict(source, lower=lo, upper=hi)
            answer = build(task)
            check(task, answer)
            native = [s for s in states if source["meet"][lo][s] == lo
                      and source["meet"][s][hi] == s]
            if not native:
                self.assertEqual(answer["status"], "empty_interval")
                continue
            cost = min(source["score"][s] for s in native)
            desired = {s for s in native if source["score"][s] == cost}
            network = answer["network"]
            internal = network["vertices"][1:-1]
            outcomes = []
            for k in range(len(internal) + 1):
                for terms in combinations(internal, k):
                    side = {"@s", *terms}
                    weight = sum(Fraction(c) for u,v,c,_ in network["arcs"] if u in side and v not in side)
                    outcomes.append((weight, side))
            minimum = min(w for w, _ in outcomes)
            decoded = {read_witness(task, answer, {"source_side": sorted(side)})["selection"]
                       for w, side in outcomes if w == minimum}
            self.assertEqual(decoded, desired)

    def test_identical_best_selections_and_an_independent_submodularity_witness(self):
        baseline, changed = example("release"), example("penalty")
        for source in (baseline, changed):
            self.assertEqual({state for state, cost in source["score"].items() if not cost},
                             {"unused", "left-ready"})
        answer = build(baseline)
        self.assertEqual(read_witness(baseline, answer, example("alternate-cut"))["selection"], "left-ready")
        costs = changed["score"]
        self.assertLess(costs["left-ready"] + costs["right-ready"], costs["unused"] + costs["both-ready"])
        rejection = build(changed)
        self.assertEqual(rejection["status"], "score_rejected")
        dual = rejection["fit"]["dual"]
        self.assertEqual(sum(Fraction(dual[s])*v for s,v in costs.items()), -1)

    def test_track_continuation(self):
        self.assertEqual(build(example("parallel"))["status"], "path")
        twisted = example("twisted")
        for length in range(17):
            source = dict(twisted, exact_length=length)
            answer = build(source)
            check(source, answer)
            self.assertEqual(answer["status"], "path" if length % 8 == 0 else "no_path")
            if length % 8 == 0:
                self.assertEqual(read_witness(source, answer, {"actions": ["advance"] * length})
                                 ["native_trace"][-1], twisted["start"])

    def test_transfer_changes_with_score_and_native_laws(self):
        from mark_cut import transfer
        base = transfer(example("release"))
        penalty = transfer(example("penalty"))
        self.assertEqual(base["native_mark_codes"], penalty["native_mark_codes"])
        self.assertEqual(base["cut_outcome"]["native"], "unused")
        self.assertEqual(penalty["cut_outcome"]["status"], "score_rejected")
        diamond = transfer(example("three-atoms"))
        self.assertEqual(diamond["cut_outcome"]["status"], "law_failure")
        self.assertEqual(diamond["joint_operation_failure"], {"inputs":["a","b"], "raw_union":"110",
                                                               "native_join":"top", "native_code":"111"})
        self.assertEqual(diamond["mark_contact_arity"], 2)
