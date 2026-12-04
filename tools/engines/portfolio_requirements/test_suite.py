"""Check the portfolio controls, including direct enumeration of definable sets."""
import json
import random
import unittest
from fractions import Fraction
from pathlib import Path

from checker import CertificateError, check_certificate
from emit_brief import generate_brief
from histories import selftest as history_checks
from relations import compile_registers
from requirements import analyze
from sensor_rails import rail_report
from sensors import SensorModel, execute_script, selftest as sensor_checks


EXAMPLES = Path(__file__).with_name("examples")


def definable_sets(source, converse):
    states = source["states"]
    all_bits = (1 << len(states)) - 1

    def bits(subset):
        return sum(1 << i for i, state in enumerate(states) if state in subset)

    relations = list(source["actions"].values())
    if converse:
        relations += [{s: [t for t in states if s in action[t]] for s in states}
                      for action in list(relations)]
    extents = {0, all_bits}
    values = source["observations"]
    for value in set(values.values()):
        extents.add(bits([s for s in states if values[s] == value]))
    while True:
        current = set(extents)
        for mask in current:
            extents.add(all_bits ^ mask)
            extents.update(mask & other for other in current)
            for action in relations:
                extents.add(bits([s for s in states if bits(action[s]) & mask]))
        if current == extents:
            return extents


class PortfolioTests(unittest.TestCase):
    def test_modal_closure(self):
        rng = random.Random(19)
        for size in range(1, 6):
            states = list(map(str, range(size)))
            for _ in range(8):
                readings = {s: rng.randrange(2) for s in states}
                source = {"states": states, "observations": readings,
                          "actions": {a: {s: [t for t in states if rng.randrange(3) == 0]
                                          for s in states} for a in ("x", "y")}}
                for converse in (True, False):
                    result = analyze(source, converse)
                    check_certificate(source, result, converse)
                    extents = definable_sets(source, converse)
                    expected = {tuple(mask >> i & 1 for mask in sorted(extents))
                                for i in range(size)}
                    self.assertEqual(len(expected), len(result["partition"]))
                    self.assertEqual(len(extents), 1 << len(expected))

    def test_dispatch_handoff(self):
        source = json.loads((EXAMPLES / "shipping.json").read_text())
        raw = analyze(source, False)
        self.assertEqual(raw["refinement_block_counts"], [3, 5, 6])
        with self.assertRaises(CertificateError):
            check_certificate(source, raw)
        check_certificate(source, raw, False)
        use = next(r for r in raw["generated_residuals"] if r["source_pair"] == ["separate", "flexible"])
        self.assertEqual(use["answers"], [True, False])
        self.assertLess(len(use["question"]), 100)
        self.assertTrue(generate_brief(source, raw)["semantic_basis"])

        # A plan displays one branch per assignment, labelled by the actions still offered.
        def menu(state):
            return [name for name in ("ship", "cancel") if source["actions"][name].get(state)]

        source["portfolio"] = {s: [source["observations"][s], menu(s),
                                   [menu(t) for t in source["actions"]["assign"].get(s, [])]]
                               for s in source["states"]}
        repaired = analyze(source, False)
        self.assertTrue(check_certificate(source, repaired, False)["semantic_coverage"])
        del source["portfolio"]
        source["actions"]["assign"]["separate"] = ["both"]
        changed = analyze(source, False)
        self.assertIn(["separate", "flexible"], changed["partition"])

    def test_registered_selection(self):
        raw = {"states": ["a", "b"], "observations": {"a": None, "b": None}}
        plain = compile_registers(raw, width=2)
        same = compile_registers(raw, width=2, compare_identity=True)
        self.assertTrue(analyze(plain, False)["semantic_coverage"])
        report = analyze(same, False)
        self.assertFalse(check_certificate(same, report, False)["semantic_coverage"])

    def test_calibration_and_histories(self):
        history_checks(max_length=8)
        sensor_checks()
        model = SensorModel(-1, 2, -3, 4)
        u, v = Fraction(25, 9), Fraction(16, 9)
        rails = rail_report(model, u, v)
        self.assertEqual(rails["same_setting"], ["2/3"])
        self.assertEqual(len(rails["independent_settings"]), 4)
        self.assertEqual(rail_report(model, u, u)["same_setting"], [])
        coincident = SensorModel(0, 0, -3, 4)
        self.assertEqual(rail_report(coincident, 1, 1)["same_setting"], ["-1", "1"])
        for x in range(-3, 5):
            for y in range(-3, 5):
                u, v = model.read("u", x), model.read("v", y)
                expected = [str(t) for t in range(-3, 5) if model.pair(t) == (u, v)]
                self.assertEqual(rail_report(model, u, v)["same_setting"], expected)
        scripted = json.loads((EXAMPLES / "sensor-script.json").read_text())
        actual = execute_script(SensorModel(**scripted["model"]), scripted["commands"])
        self.assertTrue(actual["trace"][-1]["recoveries"][0]["unique"])


if __name__ == "__main__":
    unittest.main()
