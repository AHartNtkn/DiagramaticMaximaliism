from copy import deepcopy
from fractions import Fraction
from itertools import product
import unittest

from evidence import compile_interface, export_reader, read_from_marks, audit_evidence, verify_interface


class EvidenceTests(unittest.TestCase):
    def test_fresh_cancellation_after_a_change_of_basis(self):
        source = {"policy":"linear_rows", "source":{"dimension":3, "rows":[
            {"id":"p", "values":[2,1,0]}, {"id":"q","values":[0,1,2]}, {"id":"p+q","values":[2,2,2]}]}}
        changed = deepcopy(source)
        for row in changed["source"]["rows"]:
            row["values"] = [2*v for v in row["values"]]
        previous = None
        for spec in (source, changed):
            bundle = compile_interface(spec)
            self.assertTrue(verify_interface(bundle)["accepted"])
            reader = export_reader(bundle)
            self.assertNotIn("source", reader)
            self.assertEqual(len(reader["slots"]), 2)
            for a,b in product(range(-2,3), repeat=2):
                query = {"vector":[2*a, a+b, 2*b]}
                produced = read_from_marks(reader, query)
                evidence = produced["evidence"]
                weights = list(map(Fraction, evidence["coefficients"]))
                native = {r["id"]: r["values"] for r in spec["source"]["rows"]}
                reconstructed = [sum(w*native[key][i] for w,key in zip(weights,evidence["row_ids"]))
                                 for i in range(3)]
                self.assertEqual(reconstructed,query["vector"])
            if previous:
                value = read_from_marks(previous, {"vector":[2,1,0]})
                self.assertFalse(audit_evidence(spec, value)["accepted"])
                self.assertEqual(previous["old_data"],reader["old_data"])
            previous = reader

    def test_fresh_tolerance_requires_stronger_native_bound(self):
        source = {"policy":"continuity_linear", "source":{"slope":"7/3"}}
        changed = {"policy":"continuity_linear", "source":{"slope":"19/2"}}
        reader = export_reader(compile_interface(source))
        for epsilon in (Fraction(2,9), Fraction(17,6), Fraction(11,15)):
            evidence = read_from_marks(reader, {"epsilon":str(epsilon)})
            delta = Fraction(evidence["evidence"]["delta"])
            self.assertGreater(delta, 0)
            self.assertLessEqual(Fraction(7,3)*delta,epsilon)
            self.assertGreater(Fraction(19,2)*delta,epsilon)
            self.assertFalse(audit_evidence(changed,evidence)["accepted"])
