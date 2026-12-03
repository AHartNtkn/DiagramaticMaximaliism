import itertools
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from check import check
from drag import move
from draw import draw
from synthesize import synthesize

HERE = Path(__file__).resolve().parent


class HandlesTests(unittest.TestCase):
    def test_transportation_cycles(self):
        # Independently, the difference of two 3×3 permutation tables is either
        # zero, one alternating rectangle, or one alternating hexagon.
        matchings = list(itertools.permutations(range(3)))
        cells = list(itertools.product(range(3), repeat=2))
        states = [[int(matching[i] == j) for i, j in cells] for matching in matchings]
        rows = [[int(cell[axis] == k) for cell in cells] for axis in (0, 1) for k in range(3)]
        spec = {"labels": [f"{i},{j}" for i, j in cells], "observations": rows,
                "lower_bounds": [0] * 9, "initial": states[0], "targets": []}
        supports = set()
        for a, start in enumerate(states):
            for b, target in enumerate(states):
                spec["targets"].append({"name": f"{a}-{b}", "start": start, "values": target})
                if start != target:
                    supports.add(tuple(i for i, pair in enumerate(zip(start, target)) if pair[0] != pair[1]))
        result = synthesize(spec)
        self.assertEqual(supports, {tuple(c["support"]) for c in result["circuits"]})
        self.assertEqual(Counter(map(len, supports)), {4: 9, 6: 6})
        self.assertEqual(len(result["charts"]), 72)
        self.assertEqual([len(path["steps"]) for path in result["traces"]],
                         [int(start != target) for start in states for target in states])
        with tempfile.TemporaryDirectory() as directory:
            subject, output = Path(directory) / "table.json", Path(directory) / "result.json"
            subject.write_text(json.dumps(spec))
            output.write_text(json.dumps(result))
            self.assertEqual(check(subject, output)["steps"], 30)

    def test_actual_boundary_and_coordinate_selection(self):
        spec = json.loads((HERE / "examples/margins.json").read_text())
        result = synthesize(spec)
        self.assertEqual(result["circuits"][0]["initial_parameter_interval"], ["-1/4", "3/4"])
        # Negative orientation of the top-right pivot changes the admissible drag distance.
        self.assertEqual(move(result, "c0001-p1", "-3/4")["source_after"], ["1", "0", "0", "1"])
        with self.assertRaisesRegex(ValueError, "legal interval"):
            move(result, "c0001-p1", "1/2")
        with self.assertRaisesRegex(ValueError, "preserved observation"):
            move(result, "c0001-p1", "0", [0, 0, 0, 0])

    def test_initial_drawings(self):
        for matrix in ([], [[1]]):
            with self.subTest(matrix=matrix), tempfile.TemporaryDirectory() as directory:
                result = synthesize({"labels": ["A & B"], "observations": matrix, "lower_bounds": [0],
                                     "upper_bounds": [0], "initial": [0], "targets": []})
                output = Path(directory) / "drawing.svg"
                draw(result, output)
                self.assertIn("A & B", "".join(ET.parse(output).getroot().itertext()))


if __name__ == "__main__":
    unittest.main()
