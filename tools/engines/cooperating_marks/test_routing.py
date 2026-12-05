import itertools
import unittest

from routing import derive_source


class RoutingTest(unittest.TestCase):
    def test_native_residual_functions_on_every_three_site_map(self):
        # For each cut, freeze the bits on one side and observe the entire
        # function of the other side on its own outputs. Count distinct functions.
        assignments = list(itertools.product((0, 1), repeat=3))
        for rows in itertools.product(assignments, repeat=3):
            matrix = ["".join(map(str, row)) for row in rows]
            plan = derive_source({"M": matrix, "tree": [[0, 1], [1, 2]]})["plan"]
            native = {x: tuple(sum(a*b for a, b in zip(row, x)) % 2 for row in rows)
                      for x in assignments}
            for message in plan["directed_cut_ranks"]:
                inside = message["source_side"]
                outside = [i for i in range(3) if i not in inside]
                signatures = {}
                for x, y in native.items():
                    key = tuple(x[i] for i in inside)
                    signatures.setdefault(key, []).append(tuple(y[i] for i in outside))
                self.assertEqual(len(set(map(tuple, signatures.values()))), 2**message["rank"])

    def test_new_native_equation_and_changed_contact(self):
        # y0=x0, y1+y0=x1, y2+y1=x2. Evaluate by native recurrence.
        source = {"A": ["100", "110", "011"], "tree": [[0, 1], [1, 2]]}
        for x in itertools.product((0, 1), repeat=3):
            a, b, c = x
            result = derive_source(dict(source, input="".join(map(str, x))))
            self.assertEqual(result["output"], f"{a}{a^b}{a^b^c}")
        source["tree"] = [[1, 2]]
        result = derive_source(source)
        self.assertEqual(result["status"], "impossible_with_existing_code_and_contacts")
        source["A"] = ["100", "010", "011"]
        self.assertEqual(derive_source(dict(source, input="111"))["output"], "110")
