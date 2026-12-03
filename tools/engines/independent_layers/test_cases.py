import json
from copy import deepcopy
from pathlib import Path
import unittest

from case_check import check_case
import check_updates
from layers import build
from source import parse


EXAMPLE = Path(__file__).resolve().parent / "examples" / "compatibility.json"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads(EXAMPLE.read_text())

    def test_witness_after_relation_change_and_fresh_negative(self):
        spec = parse(self.source)
        scenes = build(spec)
        self.assertEqual([s["operations"][0]["result"] for s in scenes], [
            {"kind": "witness", "pair": [3, 2]}, {"kind": "negative"},
            {"kind": "witness", "pair": [5, 2]}, {"kind": "negative"}])
        self.assertEqual(check_case(spec, json.loads(json.dumps(scenes)))["status"], "passed")
        self.source["changes"][1]["value"] = 0
        with self.assertRaisesRegex(ValueError, "convention"):
            check_case(parse(self.source), scenes)

    def test_each_layout_finds_offdiagonal_and_rejects_unused_question(self):
        self.source.pop("changes")
        self.source["questions"] = ["find", {"task": "verify", "pair": [3, 2]}]
        for mode in ("fanout", "edges", "rectangles", "relationtree", "runrank", "auto", "bitmap"):
            spec = parse({**self.source, "mode": mode})
            scenes = build(spec)
            self.assertEqual(scenes[0]["operations"][0]["result"]["pair"], [3, 2])
            self.assertEqual(check_case(spec, scenes)["status"], "passed")
            other = deepcopy(spec)
            other["questions"][1]["pair"] = [4, 2]
            with self.assertRaisesRegex(ValueError, "questions"):
                check_case(other, scenes)

    def test_insufficient_observations_fail_even_for_true_answer(self):
        # Right name 2 can produce a true transformed-right leaf at left name 3.
        # A witness must also bind the original right membership at the raw strip.
        self.source["questions"] = ["find"]
        self.source["changes"] = []
        spec = parse(self.source)
        scenes = build(spec)
        op = scenes[0]["operations"][0]
        last = op["probes"].pop()
        op["new_probes"] -= 1
        for side in ("left", "right"):
            del op["evidence_after"][side][last["address"]]
        with self.assertRaisesRegex(ValueError, "witness must bind"):
            check_case(spec, scenes)

    def test_changed_row_cannot_retain_old_observations(self):
        spec = parse(self.source)
        scenes = build(spec)
        scenes[1]["reused_side"] = "left"
        with self.assertRaisesRegex(ValueError, "unchanged layer"):
            check_case(spec, scenes)

    def test_successor_fast_path_states_and_access_bounds(self):
        self.assertEqual(check_updates.sequential_update_checks()["sequential_flips_checked"], 648)
        self.assertEqual(check_updates.no_iteration_checks()["guarded_updates_checked"], 12)
        self.assertEqual(check_updates.codec_work_checks()["comparisons_checked"], 4)
        self.assertGreaterEqual(check_updates.gray_checks()["valid_transitions_checked"], 2049)
