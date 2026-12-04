from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from exchange import (build_lesson, check_certificate, check_decision, check_reading,
                      equation, produce, read_from_marks, solve_request, transport)
from interfaces import discover
from drawing import write_diagram

EXAMPLES = Path(__file__).parent / "examples"


def source(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text())


class ExchangeTests(unittest.TestCase):
    def test_native_reader_agrees_with_brute_force(self):
        for name in ("bijections", "covers", "junction"):
            spec = source(name)
            disputed = [k for k in spec["u"] if spec["u"][k] != spec["v"][k]]
            models = []
            for bits in product((0, 1), repeat=len(disputed)):
                x = dict(spec["u"], **dict(zip(disputed, bits)))
                if name == "bijections":
                    legal = all(sum(x[a+b] for a in "abcd") == 1 and
                                sum(x[b+a] for a in "abcd") == 1 for b in "abcd")
                elif name == "covers":
                    legal = all(n == 1 for n in (x["pair"] + x["span"], x["pair"] + x["north"],
                                                  x["south"] + x["span"], x["wrap"] + x["west"],
                                                  x["wrap"] + x["far"]))
                else:
                    legal = x["approach"] == x["east"] and x["east"] + x["north"] == x["return"] + x["canal"]
                if legal:
                    models.append(x)
            for mode in ("linear", "exact"):
                cert = produce(spec, mode)
                self.assertTrue(check_certificate(spec, cert)["checked"])
                for a, b in product(disputed, repeat=2):
                    pins = {a: 1, b: 0}
                    exists = any(all(x[i] == v for i, v in pins.items()) for x in models)
                    decision = solve_request(spec, cert, pins)
                    self.assertEqual(exists, decision["status"] == "sat")
                    self.assertTrue(check_decision(spec, cert, decision)["checked"])
                    reading = read_from_marks(spec, cert, pins)
                    self.assertTrue(check_reading(spec, cert, pins, reading)["checked"])
                    if reading["status"] != "undetermined":
                        self.assertEqual(reading["status"], decision["status"])

    def test_transfer_requires_a_valid_binding_to_the_donor(self):
        spec = source("bijections")
        lesson = build_lesson(spec, produce(spec))
        for name, result in (("covers", "applies"), ("junction", "premise fails")):
            recipient = source(name)
            cert = produce(recipient)
            self.assertEqual(transport(lesson, recipient, cert)["bindings"]["P4"]["status"], result)
        lesson["source_bindings"]["P2"] = []
        with self.assertRaisesRegex(ValueError, "source roles"):
            transport(lesson, recipient, cert)

    def test_residual_checks_match_the_mark_a_reader_uses(self):
        spec = source("junction")
        for mode in ("linear", "exact"):
            cert = produce(spec, mode)
            failure = cert["failed_free_switch"]
            if mode == "linear":
                failure["block"] = (failure["block"] + 1) % len(cert["blocks"])
            else:
                failure["quotient"] = [1] * len(cert["blocks"])
            with self.assertRaisesRegex(ValueError, "wrong source move"):
                check_certificate(spec, cert)
        spec = source("covers")
        cert = produce(spec, "exact")
        cert["residual_gates"] = [{"mark": "J1", "coefficients": ["1", "0"]}]
        with self.assertRaisesRegex(ValueError, "certificate fields"):
            check_certificate(spec, cert)

    def test_empty_exchange_and_hidden_boolean_equality(self):
        spec = source("covers")
        spec["v"] = spec["u"].copy()
        for mode in ("linear", "exact"):
            cert = produce(spec, mode)
            self.assertTrue(check_certificate(spec, cert)["independent"])
            self.assertEqual(cert["blocks"], [])
        spec = source("junction")
        spec["laws"] = [{"id": "average", "formula": equation([("north", 1), ("canal", 1), ("return", -2)])}]
        self.assertEqual(len(produce(spec)["blocks"]), 5)
        self.assertEqual(len(produce(spec, "exact")["blocks"]), 3)

    def test_literal_law_names_and_boundary_witness(self):
        spec = source("junction")
        spec["laws"][0]["id"] = "L"
        spec["laws"][0]["formula"] = {"and": [spec["laws"][0]["formula"]]}
        spec["laws"][1]["id"] = "L.1"
        cert = produce(spec)
        self.assertEqual(len(set(cert["row_names"])), 2)
        interfaces = discover(spec)["complete_separator_search"]
        self.assertTrue(any(not case["exact"] for cut in interfaces
                            for case in cut["one_bit_forgetting"]))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "view.html"
            write_diagram(spec, cert, output)
            self.assertIn("L~11", output.read_text())
