import copy
from fractions import Fraction
import math
import unittest

from cells import NativeError, check_certificate, solve, trace_selected_mark
from workbench import display_data


def two_stations(m, r, *, reversed_return=False, keep=("lap", "pin")):
    """An independently constructed polygonal source with two vertex orbits."""
    source = dict(m=m, r=r, vertices=[], edges=[], faces=[],
                  action={"vertices": {}, "edges": {}, "faces": {}})
    for i in range(m):
        j = (i + 1) % m
        for base in ("dock", "hub"):
            vertex = base + str(i)
            source["vertices"].append(vertex)
            source["action"]["vertices"][vertex] = base + str(j)
        for name, src, dst in (("leg", f"dock{i}", f"hub{i}"),
                               ("back", f"hub{i}", f"dock{j}"),
                               ("ring", f"dock{i}", f"dock{i}")):
            source["edges"].append({"id": name + str(i), "src": src, "dst": dst})
            source["action"]["edges"][name + str(i)] = name + str(j)
        lap = [[edge + str((i + step) % m), 1] for step in range(m)
               for edge in ("leg", "back")] + [[f"ring{i}", 1]]
        pin = [[f"ring{i}", 1], [f"ring{i}", -1 if reversed_return else 1]]
        for name, boundary in (("lap", lap), ("pin", pin)):
            if name in keep:
                source["faces"].append({"id": name + str(i), "boundary": boundary})
                source["action"]["faces"][name + str(i)] = name + str(j)
    return source


class SelectionTests(unittest.TestCase):
    def test_cell_laws_and_their_intersection(self):
        for m in range(2, 8):
            for r in range(m):
                for arguments, expected in (({}, m // math.gcd(m, r)),
                                            ({"reversed_return": True}, 1),
                                            ({"keep": ("lap",)}, 1),
                                            ({"keep": ("pin",)}, 1)):
                    with self.subTest(m=m, r=r, **arguments):
                        source = two_stations(m, r, **arguments)
                        certificate = solve(source)
                        self.assertEqual(check_certificate(source, certificate)
                                         ["minimum_distinct_marks"], expected)

    def test_visible_and_exact_mark_on_a_mixed_loop(self):
        source = two_stations(5, 2)
        certificate = solve(source)
        model = display_data(source, certificate)
        operations = [{"edge": "leg0"}, {"edge": "back0"}, {"rename": -1}]
        labels = ["Follow leg0", "Follow back0", "Rename backward"]
        for start in range(5):
            vertex, chosen = "dock0", start
            for label in labels:
                move, = (row for row in model["moves"][vertex] if row["label"] == label)
                vertex, chosen = move["to"], (chosen + move["offset"]) % 5
            trace = trace_selected_mark(source, certificate, "dock0", start, operations)
            self.assertEqual(vertex, "dock0")
            self.assertEqual(trace["states"][-1]["selected_phase"], model["angles"][vertex][chosen])
            self.assertEqual(Fraction(model["angles"][vertex][chosen]), Fraction((start - 2) % 5, 5))
            self.assertTrue(trace["history_needed_at_return"])
            self.assertTrue(trace_selected_mark(source, certificate, "dock0", start,
                                                operations * 5)["same_selected_mark"])

    def test_obstructed_single_selection(self):
        source = two_stations(5, 2)
        single_mark = copy.deepcopy(solve(source))
        single_mark["minimum_distinct_marks"] = 1
        with self.assertRaises(NativeError):
            check_certificate(source, single_mark)
