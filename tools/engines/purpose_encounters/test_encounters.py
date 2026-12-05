import itertools
import unittest

from audit import audit
from encounters import discover


def translations(size, shifts):
    return {"elements": [str(i) for i in range(size)],
            "operations": [{"name": f"move {i}", "arity": 1, "table": [(x+s) % size for x in range(size)]}
                           for i, s in enumerate(shifts)]}


class PurposeDiscoveryTests(unittest.TestCase):
    def test_against_direct_native_walks(self):
        # A word is written in execution order. Its root is the last native move.
        for n, shifts, bits in itertools.product((4, 6), ((1, 2), (1, -1)), (0, 2, 3)):
            with self.subTest(size=n, shifts=shifts, bits=bits):
                source = translations(n, shifts)
                result = discover(source, calls=2, bits=bits)
                audit(source, result, calls=2, bits=bits)
                endpoint_last = set()
                for length in range(3):
                    for word in itertools.product(range(len(shifts)), repeat=length):
                        state = 0
                        for move in word:
                            state = (state + shifts[move]) % n
                        endpoint_last.add((state, word[-1] if word else None))
                self.assertEqual(len(endpoint_last), result["decision"]["full_message_count"])
                endpoints = {p for p, _ in endpoint_last}
                last = {a for _, a in endpoint_last}
                capacity = 2**bits
                if len(endpoint_last) <= capacity:
                    kind = "joint"
                elif len(endpoints) <= capacity and len(last) <= capacity:
                    kind = "clarify"
                elif min(len(endpoints), len(last)) <= capacity:
                    kind = "single_feasible_offer"
                else:
                    kind = "resource_obstruction"
                self.assertEqual(result["decision"]["kind"], kind)

    def test_spelling_and_an_actual_new_command(self):
        ordinary = translations(5, [1])
        actual_jump = translations(5, [1, 2])
        self.assertEqual(discover(ordinary, 2, 2)["decision"]["kind"], "native_baseline")
        self.assertEqual(discover(actual_jump, 2, 2)["decision"]["kind"], "single_feasible_offer")
        self.assertEqual(ordinary["operations"][0]["table"][ordinary["operations"][0]["table"][0]],
                         actual_jump["operations"][1]["table"][0])

    def test_empty_signature_has_no_new_offer(self):
        source = {"elements":["e"], "operations":[]}
        report = discover(source, 0, 0)
        audit(source, report)
        self.assertEqual(report["decision"]["kind"], "native_baseline")
