from copy import deepcopy
from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine import read, solve, verify


def example(name):
    return read(HERE / "examples" / (name + ".json"))


def both(source, query):
    result = solve(source, query)
    verify(source, query, result)
    return result


class CorrespondenceTests(unittest.TestCase):
    def test_two_alignments_are_choices_in_a_fresh_sum_of_products(self):
        source, query = example("packets"), example("packet-selection")
        first = both(source, query)
        second = both(source, {**query, "alignment": 1})
        self.assertEqual(len(first["alignment"]["solutions"]), 2)
        self.assertEqual(first["trace"][0]["partner"], [1, ["north", "south"]])
        self.assertEqual(second["trace"][0]["partner"], [1, ["south", "north"]])
        self.assertEqual(first["trace"][1]["partner"], second["trace"][1]["partner"])
        back = both(source, {"item": second["trace"][0]["partner"], "side": "right", "alignment": 1})
        self.assertEqual(back["trace"][0]["partner"], query["item"])
        fail = both({**source, "preserve_colors": True}, {})
        self.assertFalse(fail["alignment"]["solutions"])
        wrong = deepcopy(first)
        wrong["alignment"]["solutions"].pop()
        with self.assertRaises(ValueError):
            verify(source, query, wrong)

    def test_marked_position_moves_to_merged_block_both_directions(self):
        spec, query = example("trial-positions"), example("trial-selection")
        r = both(spec, query)
        self.assertEqual(r["trace"][-1]["selected_position"], {"position": 3, "label": "wet", "block": [1, 3, 4]})
        rr = both(spec, {"item": list(reversed(r["trace"][-1]["partner"])), "side": "right", "position": 1})
        self.assertEqual(rr["trace"][0]["partner"], ["dry", "wet", "dry", "wet", "wet"])
        bad = deepcopy(r)
        bad["trace"][-1]["selected_position"]["block"] = [3]
        with self.assertRaises(ValueError):
            verify(spec, query, bad)

    def test_mixed_base_obstruction_and_true_law_change(self):
        atom = {"kind": "atom"}
        spec = {"left": {"kind": "triple", "args": [atom], "mode": "majority"},
                "right": {"kind": "triple", "args": [atom], "mode": "mixed"}, "preserve_colors": True}
        obstructed = both(spec, {})
        self.assertEqual(obstructed["alignment"]["solutions"], [])
        self.assertEqual(obstructed["collision_rule"]["inferred"], {"red": 0, "blue": 1})
        spec["right"]["mode"] = "reverse"
        q = {"item": {"kind": "unordered_triple", "color": "blue", "labels": ["q", "u", "v"]},
             "maps": [{"q": "merged", "u": "merged", "v": "single"}]}
        deterministic = both(spec, q)
        self.assertEqual(len(deterministic["alignment"]["solutions"]), 1)
        self.assertEqual(deterministic["trace"][-1]["partner"]["first"], "single")

    def test_relabeling_and_all_four_role_type_patterns(self):
        spec = example("collision-laws")
        for colors in product("xy", repeat=4):
            first = both(spec, {"leaves": list(colors), "rank": 0})
            count = int(first["trace"][0]["chart"]["count"])
            for i in range(count):
                q = {"leaves": list(colors), "rank": i, "maps": [{"x": "new", "y": "new"}]}
                result = both(spec, q)
                self.assertEqual(result["trace"][-1]["chart"]["count"], "1")
        q = example("retained-selection")
        initial = both(spec, q)
        self.assertEqual([r["chart"]["bits"] for r in initial["trace"]], [3, 2, 0])
        self.assertEqual(initial["trace"][0]["outer_readout"]["bits"], 1)
        self.assertEqual(initial["trace"][-1]["outer_readout"]["bits"], 0)
        self.assertTrue(initial["trace"][0]["outer_readout"]["separating_mergers"])
        wrong = deepcopy(initial)
        wrong["trace"][0]["realizing_colors"] = {key: "red" for key in wrong["trace"][0]["realizing_colors"]}
        with self.assertRaises(ValueError):
            verify(spec, q, wrong)
        larger = {"left": {**spec["left"], "height": 8}, "right": {**spec["right"], "height": 8}}
        sample = both(larger, {"leaves": [str(i) for i in range(256)], "rank": 51})
        self.assertEqual(sample["trace"][0]["chart"]["bits"], 255)

    def test_explicit_palette_does_not_assume_abstract_group_closure(self):
        def term(permutations):
            return {"kind": "multiset", "degree": 3, "palette": [
                {"color": c, "permutation": p} for c, p in zip(("plain", "turn", "duplicate"), permutations)]}
        unit, turn = [0,1,2], [1,2,0]
        s = {"left": term([unit, unit, unit]), "right": term([unit, turn, turn]), "preserve_colors": True}
        q = {"word":["north","east","south"], "color":"turn", "maps":[{"north":"x","east":"y","south":"y"}]}
        a = both(s, q)
        self.assertEqual(a["trace"][0]["partner"]["entries"], ["east","south","north"])
        self.assertEqual([r["possible_partners"] for r in a["trace"]], [2,1])
        self.assertEqual(a["trace"][-1]["partner"], {"kind":"support","labels":["x","y"]})

    def test_public_cli_and_exact_native_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            cert, html = Path(tmp)/"certificate.json", Path(tmp)/"figure.html"
            inputs = [HERE/"examples/packets.json", HERE/"examples/packet-selection.json", cert]
            subprocess.run([sys.executable, HERE/"engine.py", "build", *inputs, "--html", html],
                           cwd=tmp, check=True, capture_output=True)
            subprocess.run([sys.executable, HERE/"engine.py", "check", *inputs], check=True, capture_output=True)
            self.assertIn("inlet", html.read_text())
            self.assertNotIn("src=\"https:", html.read_text())
        spec, q = example("trial-positions"), example("trial-selection")
        with self.assertRaises(ValueError):
            solve({**spec, "preserve_positions": 1}, q)
        with self.assertRaises(ValueError):
            solve(spec, {**q, "maps": [{"oak":"dry"}]})
        with self.assertRaises(ValueError):
            solve(example("collision-laws"), {"leaves": ["a","b","c","d"], "rank": 8})


if __name__ == "__main__":
    unittest.main()
