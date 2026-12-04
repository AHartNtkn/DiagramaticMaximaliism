from copy import deepcopy
import json
from pathlib import Path
import unittest

import workbench


def example(name):
    return json.loads((Path(__file__).parent / "examples" / (name + ".json")).read_text())


class CompatibleChoices(unittest.TestCase):
    def test_native_renaming_and_plural_alternative(self):
        source = example("star")
        packet = workbench.construct(source)
        result = workbench.verify(source, packet)
        self.assertEqual(result["all_native_witnesses"]["tuples"], [["ash"]])
        relabelled = deepcopy(source)
        relabelled["tokens"].reverse()
        for pairs in relabelled["relations"].values():
            pairs["tuples"].reverse()
        self.assertEqual(workbench.verify(relabelled, workbench.construct(relabelled))
                         ["all_native_witnesses"]["tuples"], [["ash"]])
        complete = example("complete-graph")
        packet = workbench.construct(complete)
        result = workbench.verify(complete, packet)
        self.assertEqual(result["verdict"], "NO")
        self.assertEqual(packet["linear_certificate"]["obstruction_order"], 2)
        self.assertEqual(result["plural_alternative"]["minimum_cardinality"], 4)

    def test_prescribed_edge_turn_changes_extension(self):
        for name, verdict in [("prescribed-disk","NO"), ("released-disk","YES")]:
            source = example(name)
            packet = workbench.construct(source)
            result = workbench.verify(source, packet)
            self.assertEqual(result["verdict"], verdict)
            self.assertEqual(packet["compiled"]["local_data"]["cochain"], [2])
            for weights in [["1/2","1/3","1/6"], ["2/7","1/7","4/7"]]:
                x,y,z = workbench.read_surface(source, packet, 0, weights)["arrow"]
                self.assertAlmostEqual(x + 2*y + 2*z, 0)
                self.assertAlmostEqual(x*x + y*y + z*z, 1)
            if verdict == "NO":
                self.assertEqual(result["native_repair"]["punctured_faces"], [0])
                with self.assertRaises(ValueError):
                    workbench.read_surface(source, packet, 0, ["1/3"]*3)
                self.assertEqual(workbench.read_surface(source, packet, 0, ["1/3"]*3, local=True)
                                 ["construction"], "local frame")
            else:
                self.assertEqual(abs(next(iter(result["native_construction"]["turns"].values()))), 2)
