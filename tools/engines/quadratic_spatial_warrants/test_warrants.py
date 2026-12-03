"""Check discovery with independent placements, source changes and fresh instances."""
import json
from copy import deepcopy
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest import TestCase
from xml.etree import ElementTree as ET

from check_certificate import check_certificate
from invariants import discover
from scene import load_scene, read_row, render_row
from synthesis import build_catalogue, synthesize


EXAMPLES = Path(__file__).parent / "examples"


def source(name):
    return json.loads((EXAMPLES / (name + ".json")).read_text())


class WarrantTests(TestCase):
    def test_all_one_variable_measurements(self):
        forms = list(product((-1, 0, 1), repeat=2))
        expected = set()
        for a, b, c, d in product(forms, repeat=4):
            values = []
            for x in (-1, 0, 1):
                ax, bx, cx, dx = (m * x + k for k, m in (a, b, c, d))
                values.append(ax * dx - bx * cx)
            lo, zero, hi = values
            expected.add(((lo + hi) // 2 - zero, (hi - lo) // 2, zero))
        expected.remove((0, 0, 0))
        catalogue, _, _, _ = build_catalogue(1, 1)
        self.assertEqual(set(catalogue), expected)

    def test_policy_and_changed_law(self):
        self.assertEqual([discover(k)["nullity"] for k in range(5)], [0, 0, 1, 3, 6])
        for name, expected in [("multiplication", 1), ("sphere", 2), ("changed_sign", 1)]:
            result = synthesize(source(name))
            self.assertEqual(check_certificate(result)["triangles"], expected)
        sphere = synthesize(source("sphere"))
        rows = [["2/3", "1/3", "2/3"], ["6/7", "2/7", "3/7"]]
        scene = load_scene(sphere, rows, radius=1)
        readings = [read_row(scene, i) for i in range(2)]
        self.assertTrue(all(r["judgment"] for r in readings))
        self.assertEqual([1 + r["double_areas"][0] for r in readings],
                         [Fraction(4, 9), Fraction(36, 49)])

    def test_fresh_law_and_exact_drawing(self):
        result = synthesize(source("offset-circle"))
        self.assertEqual(check_certificate(result)["triangles"], 1)
        axis = [Fraction(i, 4) for i in range(-4, 5)]
        rows = list(product(axis, repeat=2))
        scene = load_scene(result, rows, radius=1)
        for index, (p, q) in enumerate(rows):
            reading = read_row(scene, index)
            self.assertEqual(reading["double_area_sum"], p*p + q*q - p)
        svg = ET.fromstring(render_row(scene, 0, read_row(scene, 0)))
        self.assertEqual(len(svg.findall("{*}circle")), 3)

    def test_same_solution_set_different_explanation_cost(self):
        p, q = ["var", 0], ["var", 1]
        for weight, expected in [(1, 1), (3, 2), (5, 3)]:
            subject = {"name": "one real zero", "variables": ["p", "q"],
                       "expr": ["add", ["mul", p, p],
                                ["mul", ["const", str(weight)], ["mul", q, q]]]}
            self.assertEqual(check_certificate(synthesize(subject))["triangles"], expected)

    def test_constant_laws_and_rational_sign(self):
        for constant, expected in [("0", True), ("2/-3", False)]:
            result = synthesize({"name": "c", "variables": [], "expr": ["const", constant]})
            check_certificate(result)
            scene = load_scene(result, [[]], radius=1)
            self.assertEqual(read_row(scene, 0)["judgment"], expected)

    def test_required_arity_and_reader(self):
        result = synthesize(source("offset-circle"))
        broken = deepcopy(result)
        del broken["reader"]
        with self.assertRaises(ValueError):
            check_certificate(broken)
        with self.assertRaises(ValueError):
            load_scene(result, [[0]], radius=1)
