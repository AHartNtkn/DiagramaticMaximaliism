from itertools import product
import json
from pathlib import Path
import unittest

from paths import Source
from workbench import derive


def example(name):
    return json.loads((Path(__file__).parent / "examples" / f"{name}.json").read_text())


class PathTest(unittest.TestCase):
    def test_extensional_laws_against_direct_word_arithmetic(self):
        for is_clear in (False, True):
            native = example("cleared" if is_clear else "counter")
            compiled = Source(native)
            words = [word for n in range(5) for word in product(("advance", "retreat"), repeat=n)]
            reference = {}
            for word in words:
                images = []
                for start in range(4):
                    x = start
                    for step in word:
                        if step == "advance":
                            x = (x+1) % (2 if is_clear else 4)
                        else:
                            x = (x-1) % 4
                    images.append(x)
                reference[word] = images
            for left in words:
                for right in words:
                    result = compiled.compare("counter", list(left), list(right))
                    self.assertEqual(result["equal"], reference[left] == reference[right])
                    if not result["equal"]:
                        probe = result["certificate"]["input"]
                        self.assertNotEqual(reference[left][probe], reference[right][probe])
        self.assertEqual(derive(example("counter"))["plan"]["rank_one"]["order"], 4)
        self.assertEqual(derive(example("cleared"))["plan"]["status"], "rejected")

    def test_equation_changes_the_winding_order(self):
        raw = {"kind": "presentation", "objects": ["dial"],
               "generators": [{"name": "turn", "src": "dial", "dst": "dial"}]}
        for order in (3, 4):
            raw["equations"] = [{"src": "dial", "left": ["turn"] * order, "right": []}]
            model = Source(raw)
            self.assertEqual(model.groupoid["status"], "yes")
            for i, j in product(range(14), repeat=2):
                self.assertEqual(model.compare("dial", ["turn"] * i, ["turn"] * j)["equal"],
                                 (i-j) % order == 0)

    def test_a_returning_control_is_required_even_for_bijective_data(self):
        raw = {"kind": "programs", "objects": [{"name":"P","bits":1},{"name":"Q","bits":1}],
               "generators": [{"name":"go","src":"P","dst":"Q","update":[["bit",0]]}],
               "reading": {"task":"full_homotopy"}}
        self.assertEqual(derive(raw)["plan"]["status"], "rejected")
        raw["reading"] = {"task": "witness", "src": "Q", "dst": "P"}
        self.assertEqual(derive(raw)["route"]["status"], "unreachable")
        raw["generators"].append({"name":"back","src":"Q","dst":"P","update":[["bit",0]]})
        self.assertEqual(derive(raw)["route"]["status"], "reachable")
