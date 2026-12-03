import itertools
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from compare import compare
from discover import discover, load_json, verify
from selection import render_svg, selection

EXAMPLES = Path(__file__).resolve().parent / "examples"


class ActionViews(unittest.TestCase):
    def test_all_pairs_of_binary_commands(self):
        # A shortest word visits distinct effects, so its length is at most three.
        for a, b in itertools.product(itertools.product(range(2), repeat=2), repeat=2):
            source = {"states": ["0", "1"], "commands": [{"name": "a", "table": list(a)},
                                                         {"name": "b", "table": list(b)}]}
            tables = set()
            for length in range(4):
                for word in itertools.product([a, b], repeat=length):
                    outputs = [0, 1]
                    for command in word:
                        outputs = [command[x] for x in outputs]
                    tables.add(tuple(outputs))
            certificate = discover(source)
            self.assertEqual({tuple(e["table"]) for e in certificate["effects"]}, tables)
            self.assertTrue(verify(source, certificate)["verified"])

    def test_two_bit_register_and_changed_law(self):
        source = load_json(EXAMPLES / "register.json")
        certificate = discover(source)
        # Each output bit is either zero or a different original bit; no copying.
        tables = set()
        for a, b in itertools.product([0, 1, 2], repeat=2):
            if a == b != 0:
                continue
            def evaluate(i):
                bits = [0, i // 2, i % 2]
                return 2 * bits[a] + bits[b]
            tables.add(tuple(evaluate(i) for i in range(4)))
        self.assertEqual({tuple(e["table"]) for e in certificate["effects"]}, tables)
        v = verify(source, certificate)
        self.assertEqual((v["effects"], v["nonempty_fibres"], v["kernels"]), (7, 9, 4))
        result = selection(source, certificate, members=["10", "11"])
        pairs = {(r["effect"], r["output"]) for r in result["execution_rows"]}
        self.assertEqual(len(result["execution_rows"]), 4)
        self.assertEqual(len(pairs), 2)
        self.assertEqual({certificate["effects"][e]["table"][2] for e, _ in pairs}, {1, 2})
        self.assertEqual(ET.fromstring(render_svg(source, certificate, result)).tag,
                         "{http://www.w3.org/2000/svg}svg")
        empty = selection(source, certificate, history=[])
        two = selection(source, certificate, history=["turn", "turn"])
        self.assertEqual(empty["execution_rows"], two["execution_rows"])
        self.assertIsNone(empty["undo"])
        self.assertEqual(two["undo"]["prefix"], ["turn"])
        source["commands"][1] = {"name": "flip", "table": [2, 3, 0, 1]}
        reversible = discover(source)
        v = verify(source, reversible)
        self.assertEqual((v["effects"], v["nonempty_fibres"], v["kernels"]), (8, 4, 1))
        self.assertFalse(selection(source, reversible, members=["10", "11"])["nonempty"])

    def test_closure_witnesses_beyond_four_states(self):
        source = {"states": list("abcde"), "commands": [{"name": "step", "table": [1, 2, 3, 4, 0]}]}
        certificate = discover(source)
        v = verify(source, certificate)
        self.assertEqual((v["effects"], v["functional_correspondences"]), (5, 31**2))
        certificate["effects"][1]["shortest_word"] += ["step"] * 5
        with self.assertRaisesRegex(ValueError, "shorter witness"):
            verify(source, certificate)

    def test_workload_switch_and_packing(self):
        streams = load_json(EXAMPLES / "histories.json")
        source = load_json(EXAMPLES / "register.json")
        mixed = compare(source, streams, 2, 2)
        self.assertEqual(set(mixed["winners_in_menu"]), {"effect_and_undo", "packed_effect_and_undo"})
        self.assertEqual(mixed["plans"]["effect_and_undo"]["workload_total"], 72)
        self.assertEqual(mixed["direct_answers_any_builder_lower_bound"], 50)
        self.assertEqual(compare(source, streams, 10, 0)["winners_in_menu"], ["effect"])
        self.assertEqual(compare(source, streams, 0, 20)["winners_in_menu"], ["undo"])

    def test_empty_alphabet_and_input_types(self):
        source = {"states": ["single"], "commands": []}
        self.assertEqual(verify(source, discover(source))["effects"], 1)
        with self.assertRaises(ValueError):
            discover({"states": ["one"], "commands": [{"name": "x", "table": [False]}]})


if __name__ == "__main__":
    unittest.main()
