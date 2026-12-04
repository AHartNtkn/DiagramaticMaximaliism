import json
from itertools import product
from pathlib import Path
import unittest

from workbench import build, check


class DialReadings(unittest.TestCase):
    def test_all_binary_lamps_on_a_six_position_dial(self):
        source = json.loads((Path(__file__).parent / "examples/dial.json").read_text())
        for lamps in product(("off", "on"), repeat=6):
            source["operations"][1]["values"] = list(lamps)
            result = build(source)
            check(source, result)
            words = {}
            for i in range(6):
                words.setdefault(lamps[i:] + lamps[:i], set()).add(str(i))
            self.assertCountEqual([set(group) for group in result["classes"]["Position"]], words.values())

    def test_ruler_selection_under_a_changed_source(self):
        from ruler_bookmarks import convert
        root = Path(__file__).parent / "examples"
        for name, count in [("diamond", 2), ("three-atoms", 5)]:
            spec = convert(json.loads((root / (name + ".json")).read_text()), 0, "bottom", "b")
            result = build(spec)
            check(spec, result)
            self.assertEqual(len(result["classes"]["Element"]), count)
            self.assertEqual(result["answers"], [] if count == 2 else ["0", "1"])
