#!/usr/bin/env python3
"""Executable mathematical and interface checks for the Q111 continuous probes.

Run ``python -m unittest -v test_suite`` from this directory.  Assertions use
exact rational arithmetic.  The small polynomial routines below are used only
to verify certificates through the public API; they do not call engine algebra.
"""
from __future__ import annotations

import ast
import copy
from fractions import Fraction
from functools import lru_cache
import importlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
PROBES = tuple(sorted((ROOT / "probes").glob("*.json")))


def q(value):
    if isinstance(value, bool) or type(value).__name__ == "float":
        raise TypeError("A rational must be an integer or rational string")
    return Fraction(value)


def polynomial(terms, dimension):
    result = {}
    for coefficient, exponent in terms:
        exponent = tuple(exponent)
        if len(exponent) != dimension:
            raise AssertionError("Polynomial exponent has the wrong dimension")
        result[exponent] = result.get(exponent, Fraction(0)) + q(coefficient)
    return {e: c for e, c in result.items() if c}


def constant(value, dimension):
    return {(0,) * dimension: q(value)} if value else {}


def add(left, right):
    result = dict(left)
    for exponent, coefficient in right.items():
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
    return {e: c for e, c in result.items() if c}


def multiply(left, right):
    result = {}
    for e, c in left.items():
        for f, d in right.items():
            exponent = tuple(a + b for a, b in zip(e, f))
            result[exponent] = result.get(exponent, Fraction(0)) + c * d
    return {e: c for e, c in result.items() if c}


def power(value, exponent, dimension):
    result = constant(1, dimension)
    for _ in range(exponent):
        result = multiply(result, value)
    return result


def rational(coordinate, dimension):
    if isinstance(coordinate, dict):
        return (polynomial(coordinate["num"], dimension),
                polynomial(coordinate["den"], dimension))
    return polynomial(coordinate, dimension), constant(1, dimension)


def radd(left, right):
    a, b = left
    c, d = right
    return add(multiply(a, d), multiply(c, b)), multiply(b, d)


def rmultiply(left, right):
    return multiply(left[0], right[0]), multiply(left[1], right[1])


def rpower(value, exponent, dimension):
    return power(value[0], exponent, dimension), power(value[1], exponent, dimension)


def requal(left, right):
    return multiply(left[0], right[1]) == multiply(right[0], left[1])


def compose_polynomial(value, coordinates, source_dimension):
    result = ({}, constant(1, source_dimension))
    for exponent, coefficient in value.items():
        term = (constant(coefficient, source_dimension), constant(1, source_dimension))
        for coordinate, degree in zip(coordinates, exponent):
            term = rmultiply(term, rpower(coordinate, degree, source_dimension))
        result = radd(result, term)
    return result


def compose_rational(value, coordinates, source_dimension):
    numerator = compose_polynomial(value[0], coordinates, source_dimension)
    denominator = compose_polynomial(value[1], coordinates, source_dimension)
    return (multiply(numerator[0], denominator[1]),
            multiply(numerator[1], denominator[0]))


def evaluate_polynomial(value, point):
    result = Fraction(0)
    for exponent, coefficient in value.items():
        term = coefficient
        for coordinate, degree in zip(point, exponent):
            term *= coordinate ** degree
        result += term
    return result


def evaluate_rational(value, point):
    return evaluate_polynomial(value[0], point) / evaluate_polynomial(value[1], point)


def identity_map(dimension):
    return [({tuple(int(i == j) for j in range(dimension)): Fraction(1)},
             constant(1, dimension)) for i in range(dimension)]


def sensed_map(chart, profile, source_dimension):
    coordinates = [rational(c, source_dimension) for c in chart["map"]]
    if profile["sensor"] == "identity":
        return coordinates
    result = []
    for row in profile["sensor"]:
        value = ({}, constant(1, source_dimension))
        for coefficient, coordinate in zip(row, coordinates):
            value = radd(value, rmultiply(
                (constant(q(coefficient), source_dimension), constant(1, source_dimension)),
                coordinate))
        result.append(value)
    return result


def nearest_grid(value, step):
    shifted = value / step + Fraction(1, 2)
    return shifted.numerator // shifted.denominator


def in_domain(data, point):
    if not any(all(q(lo) <= value <= q(hi)
                   for value, (lo, hi) in zip(point, box))
               for box in data["domain"]["boxes"]):
        return False
    for constraint in data["domain"].get("constraints", []):
        value = evaluate_polynomial(polynomial(constraint["poly"], len(point)), point)
        relation = constraint["relation"]
        if not {"eq": value == 0, "ge": value >= 0, "gt": value > 0,
                "le": value <= 0, "lt": value < 0}[relation]:
            return False
    return True


@lru_cache(maxsize=None)
def probe(index):
    return json.loads(PROBES[index - 1].read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def output(index):
    engine = importlib.import_module("engine")
    return engine.solve(copy.deepcopy(probe(index)))


def single(result, task, profile, chart):
    rows = [r for r in result["rows"]
            if r["kind"] == "single" and r["task"] == task
            and r["profile"] == profile and r["chart"] == chart]
    if len(rows) != 1:
        raise AssertionError(("Expected exactly one single row", task, profile, chart, rows))
    return rows[0]


def frontier(result, task, profile):
    rows = [r for r in result["frontiers"]
            if r["task"] == task and r["profile"] == profile]
    if len(rows) != 1:
        raise AssertionError(("Expected exactly one frontier", task, profile, rows))
    return rows[0]


def find_chart(result, coordinates, source_dimension):
    expected = [rational(c, source_dimension) for c in coordinates]
    matches = [c["id"] for c in result["charts"]
               if len(c["map"]) == len(expected)
               and all(requal(rational(a, source_dimension), b)
                       for a, b in zip(c["map"], expected))]
    if len(matches) != 1:
        raise AssertionError(("Expected one chart with the requested map", matches))
    return matches[0]


def renamed(data):
    changed = copy.deepcopy(data)
    changed["id"] = "an_unrelated_subject_label"
    changed["variables"] = ["renamed_coordinate_" + str(i) for i in range(len(data["variables"]))]
    aliases = {}
    for key in ("tasks", "profiles", "charts", "families"):
        aliases[key] = {}
        for i, record in enumerate(changed.get(key, [])):
            if "id" in record:
                old = record["id"]
                new = key + "_opaque_" + str(37 + i)
                record["id"] = new
                aliases[key][new] = old
    return changed, aliases


def permuted(data, order):
    changed = copy.deepcopy(data)
    changed["variables"] = [data["variables"][i] for i in order]

    def transform_polynomial(terms):
        return [[coefficient, [exponent[i] for i in order]] for coefficient, exponent in terms]

    def transform_coordinate(coordinate):
        if isinstance(coordinate, dict):
            return {"num": transform_polynomial(coordinate["num"]),
                    "den": transform_polynomial(coordinate["den"])}
        return transform_polynomial(coordinate)

    changed["domain"]["boxes"] = [[box[i] for i in order]
                                        for box in data["domain"]["boxes"]]
    for constraint in changed["domain"].get("constraints", []):
        constraint["poly"] = transform_polynomial(constraint["poly"])
    for task in changed["tasks"]:
        task["observables"] = [transform_polynomial(p) for p in task["observables"]]
    for chart in changed["charts"]:
        chart["map"] = [transform_coordinate(c) for c in chart["map"]]
    for family in changed.get("families", []):
        if family["kind"] == "feature_subsets":
            family["features"] = [transform_coordinate(c) for c in family["features"]]
        elif family["kind"] == "quadratic_shear":
            family["i"] = order.index(family["i"])
            family["j"] = order.index(family["j"])
    return changed


def decision_signature(data, result, order=None, aliases=None):
    """Ignore witness choice while retaining every status, metric, and comparison.

    Display coordinate order is ignored only when assigning chart identities.
    Each supplied probe has a distinct unordered coordinate list for each chart.
    Sensor maps, decoder identities, and transitions are checked separately.
    """
    n = len(data["variables"])
    order = tuple(range(n)) if order is None else tuple(order)
    aliases = {} if aliases is None else aliases

    def label(kind, value):
        return aliases.get(kind, {}).get(value, value)

    def polynomial_key(terms):
        result = []
        for exponent, coefficient in polynomial(terms, n).items():
            original = [0] * n
            for new_axis, old_axis in enumerate(order):
                original[old_axis] = exponent[new_axis]
            result.append((tuple(original), coefficient))
        return tuple(sorted(result))

    def coordinate_key(coordinate):
        if isinstance(coordinate, dict):
            return polynomial_key(coordinate["num"]), polynomial_key(coordinate["den"])
        return polynomial_key(coordinate), (((0,) * n, Fraction(1)),)

    charts = {c["id"]: tuple(sorted((coordinate_key(x) for x in c["map"]), key=repr))
              for c in result["charts"]}
    candidates = {}
    for row in result["rows"]:
        if row["kind"] == "single":
            key = ("single", charts[row["chart"]])
        else:
            key = ("atlas", tuple(sorted((charts[c] for c in row["charts"]), key=repr)),
                   tuple(charts[row["charts"][route]] for route in row["routes"]))
        candidates[(row["task"], row["profile"], row["candidate"])] = key

    def candidate(task, profile, identifier):
        return candidates[(task, profile, identifier)]

    rows = []
    for row in result["rows"]:
        metrics = tuple((key, q(row[key])) for key in ("degree", "work", "dimension", "margin")
                        if key in row)
        vectors = tuple((key, tuple(q(x) for x in row[key]))
                        for key in ("lipschitz", "errors", "quality") if key in row)
        rows.append((label("tasks", row["task"]), label("profiles", row["profile"]),
                     candidate(row["task"], row["profile"], row["candidate"]),
                     row["status"], row.get("resolution"), metrics, vectors,
                     row.get("minimal_degree")))
    fronts = [(label("tasks", f["task"]), label("profiles", f["profile"]),
               tuple(sorted((candidate(f["task"], f["profile"], c) for c in f["candidates"]), key=repr)),
               f["complete"]) for f in result["frontiers"]]
    dominance = [(label("tasks", d["task"]), label("profiles", d["profile"]),
                  candidate(d["task"], d["profile"], d["better"]),
                  candidate(d["task"], d["profile"], d["worse"])) for d in result["dominance"]]
    flips = [(label("tasks", f["task"]), label("profiles", f["first_profile"]),
              label("profiles", f["second_profile"]),
              candidate(f["task"], f["first_profile"], f["first_winner"]),
              candidate(f["task"], f["second_profile"], f["second_winner"]))
             for f in result["flips"]]
    return tuple(tuple(sorted(records, key=repr)) for records in (rows, fronts, dominance, flips))


class ContinuousProbeTests(unittest.TestCase):
    def assert_rationals(self, values, expected):
        self.assertEqual([q(x) for x in values], [q(x) for x in expected])

    def assert_metric(self, row, degree, work, dimension, lipschitz, errors, margin):
        self.assertEqual(row["status"], "CERTIFIED")
        self.assertEqual(row["resolution"], "CERTIFIED")
        self.assertEqual(row["degree"], degree)
        self.assertEqual(q(row["work"]), q(work))
        self.assertEqual(row["dimension"], dimension)
        self.assert_rationals(row["lipschitz"], lipschitz)
        self.assert_rationals(row["errors"], errors)
        self.assertEqual(q(row["margin"]), q(margin))
        self.assert_rationals(row["quality"],
                              [0, 0, degree, work, dimension, max(map(q, lipschitz)), -q(margin)])

    def assert_only_frontier(self, result, task, profile, candidates, complete=True):
        record = frontier(result, task, profile)
        self.assertEqual(set(record["candidates"]), set(candidates))
        self.assertIs(record["complete"], complete)

    def test_probe_inputs_are_continuous_and_exact(self):
        self.assertGreaterEqual(len(PROBES), 8)
        for path in PROBES:
            with self.subTest(probe=path.name):
                data = json.loads(path.read_text(encoding="utf-8"))
                self.assertTrue(data["domain"]["boxes"])
                for box in data["domain"]["boxes"]:
                    self.assertEqual(len(box), len(data["variables"]))
                    self.assertTrue(all(q(lo) < q(hi) for lo, hi in box))
                self.assert_no_float(data)

    def assert_no_float(self, value):
        self.assertNotEqual(type(value).__name__, "float")
        if isinstance(value, dict):
            for item in value.values():
                self.assert_no_float(item)
        elif isinstance(value, (list, tuple)):
            for item in value:
                self.assert_no_float(item)

    def test_independent_checker_accepts_every_probe(self):
        checker = importlib.import_module("checker")
        for i, path in enumerate(PROBES, 1):
            with self.subTest(probe=path.name):
                result = output(i)
                self.assert_no_float(result)
                self.assertIs(checker.check(copy.deepcopy(probe(i)), copy.deepcopy(result)), True)

    def test_every_exact_factorization(self):
        for i, path in enumerate(PROBES, 1):
            data, result = probe(i), output(i)
            n = len(data["variables"])
            charts = {c["id"]: c for c in result["charts"]}
            tasks = {t["id"]: t for t in data["tasks"]}
            profiles = {p["id"]: p for p in data["profiles"]}
            for row in result["rows"]:
                if row["kind"] != "single" or row["status"] != "CERTIFIED":
                    continue
                with self.subTest(probe=path.name, task=row["task"], candidate=row["candidate"]):
                    mapping = sensed_map(charts[row["chart"]], profiles[row["profile"]], n)
                    targets = tasks[row["task"]]["observables"]
                    self.assertEqual(len(row["decoders"]), len(targets))
                    for decoder, target in zip(row["decoders"], targets):
                        composed = compose_polynomial(polynomial(decoder, len(mapping)), mapping, n)
                        self.assertTrue(requal(composed, rational(target, n)))
            for analysis in result["chart_analysis"]:
                if analysis["status"] == "CERTIFIED":
                    mapping = [rational(c, n) for c in charts[analysis["chart"]]["map"]]
                    for decoder, target in zip(analysis["decoders"], tasks[analysis["task"]]["observables"]):
                        self.assertTrue(requal(compose_polynomial(polynomial(decoder, len(mapping)), mapping, n),
                                               rational(target, n)))

    def test_collision_witnesses_belong_to_the_real_domain(self):
        count = 0
        for i, path in enumerate(PROBES, 1):
            data, result = probe(i), output(i)
            n = len(data["variables"])
            charts = {c["id"]: c for c in result["charts"]}
            tasks = {t["id"]: t for t in data["tasks"]}
            profiles = {p["id"]: p for p in data["profiles"]}
            for row in result["rows"]:
                if row["status"] != "FIBRE_COLLISION":
                    continue
                with self.subTest(probe=path.name, candidate=row["candidate"]):
                    count += 1
                    witness = row["collision"]
                    left, right = [list(map(q, witness[key])) for key in ("left", "right")]
                    self.assertTrue(in_domain(data, left))
                    self.assertTrue(in_domain(data, right))
                    mapping = sensed_map(charts[row["chart"]], profiles[row["profile"]], n)
                    self.assertEqual([evaluate_rational(c, left) for c in mapping],
                                     [evaluate_rational(c, right) for c in mapping])
                    target = polynomial(tasks[row["task"]]["observables"][witness["observable"]], n)
                    self.assertNotEqual(evaluate_polynomial(target, left), evaluate_polynomial(target, right))
        self.assertGreaterEqual(count, 10)

    def test_compression_and_strict_task_refinement(self):
        result = output(1)
        radial = single(result, "radial_level", "coordinate_reader", "radial_projection")
        self.assert_metric(radial, 1, 1, 1, [1], ["1/16"], "7/16")
        cartesian = single(result, "radial_level", "coordinate_reader", "cartesian")
        self.assert_metric(cartesian, 2, 4, 2, ["17/4"], ["17/64"], "15/64")
        refined = single(result, "radial_and_position", "coordinate_reader", "radial_projection")
        self.assertEqual(refined["status"], "FIBRE_COLLISION")
        self.assertEqual(refined["collision"]["observable"], 1)
        self.assert_only_frontier(result, "radial_level", "coordinate_reader", [radial["candidate"]])
        self.assert_only_frontier(result, "radial_and_position", "coordinate_reader", ["cartesian"])

    def test_three_tasks_select_three_distinct_scalar_charts(self):
        data, result = probe(2), output(2)
        winners = []
        for task in data["tasks"]:
            identifier = find_chart(result, [task["observables"][0]], 2)
            row = single(result, task["id"], "coordinate_reader", identifier)
            self.assert_metric(row, 1, 1, 1, [1], ["1/16"], "7/16")
            self.assert_only_frontier(result, task["id"], "coordinate_reader", [row["candidate"]])
            winners.append(row["candidate"])
        self.assertEqual(len(set(winners)), 3)
        reports = [d for d in result["task_divergences"]
                   if d["profile"] == "coordinate_reader" and len(d["tasks"]) == 3]
        self.assertTrue(reports)
        self.assertEqual(reports[0]["common"], [])
        ranks = [c for c in result["universal"] if c["type"] == "affine_decoder_rank"
                 and set(c["tasks"]) == {t["id"] for t in data["tasks"]}]
        self.assertTrue(ranks)
        self.assertEqual(ranks[0]["rank"], 4)
        self.assertEqual(ranks[0]["minimum_coordinates"], 3)

    def test_modality_reverses_strict_dominance_with_exact_margins(self):
        result = output(3)
        task = "sum_observable"
        for profile, winner, loser in (("coordinate_reader", "sum_chart", "cartesian"),
                                       ("sheared_reader", "cartesian", "sum_chart")):
            win = single(result, task, profile, winner)
            lose = single(result, task, profile, loser)
            self.assert_metric(win, 1, 1, 2, [1], ["1/16"], "3/16")
            self.assert_metric(lose, 1, 2, 2, [2], ["1/8"], "1/8")
            self.assert_only_frontier(result, task, profile, [winner])
            self.assertIn({"task": task, "profile": profile, "better": winner, "worse": loser},
                          result["dominance"])
        self.assertIn({"task": task, "first_profile": "coordinate_reader",
                       "second_profile": "sheared_reader", "first_winner": "sum_chart",
                       "second_winner": "cartesian"}, result["flips"])

    def test_atlas_strictly_dominates_all_declared_single_charts(self):
        result = output(4)
        shear_ids = {}
        for coefficient in (Fraction(0), Fraction(1, 2), Fraction(1)):
            coordinate = [[1, [0, 1]]]
            if coefficient:
                coordinate.append([str(-coefficient), [2, 0]])
            shear_ids[coefficient] = find_chart(result, [[[1, [1, 0]]], coordinate], 2)
        expected = {
            Fraction(0): (4, [1, "25/8"], ["1/16", "25/128"], "39/128"),
            Fraction(1, 2): (6, ["33/16", "33/16"], ["33/256", "33/256"], "95/256"),
            Fraction(1): (4, ["25/8", 1], ["25/128", "1/16"], "39/128"),
        }
        for coefficient, identifier in shear_ids.items():
            work, bounds, errors, margin = expected[coefficient]
            self.assert_metric(single(result, "paired_levels", "coordinate_reader", identifier),
                               2, work, 2, bounds, errors, margin)
        record = frontier(result, "paired_levels", "coordinate_reader")
        self.assertIs(record["complete"], True)
        self.assertEqual(len(record["candidates"]), 1)
        winner = next(r for r in result["rows"] if r["candidate"] == record["candidates"][0])
        self.assertEqual(winner["kind"], "atlas")
        self.assert_metric(winner, 1, "5/2", 2, [1, 1], ["1/16", "1/16"], "7/16")
        self.assertEqual([winner["charts"][route] for route in winner["routes"]],
                         [shear_ids[Fraction(0)], shear_ids[Fraction(1)]])
        for identifier in shear_ids.values():
            self.assertIn({"task": "paired_levels", "profile": "coordinate_reader",
                           "better": winner["candidate"], "worse": identifier}, result["dominance"])
        bounds = [c for c in result["universal"] if c["type"] == "shear_atlas_bound"]
        self.assertEqual(len(bounds), 1)
        theorem = bounds[0]
        self.assertEqual(theorem["single_degree_lower"], 2)
        self.assertEqual(q(theorem["single_work_lower"]), 4)
        self.assertEqual(q(theorem["single_lipschitz_lower"]), Fraction(33, 16))
        self.assertEqual(q(theorem["single_margin_upper"]), Fraction(95, 256))
        self.assertEqual(theorem["atlas_candidate"], winner["candidate"])
        self.assertEqual(q(theorem["switch_cost"]), Fraction(1, 2))

    def test_atlas_links_and_inverses_are_two_sided_identities(self):
        data, result = probe(4), output(4)
        n = len(data["variables"])
        charts = {c["id"]: [rational(x, n) for x in c["map"]] for c in result["charts"]}
        count = 0
        for row in result["rows"]:
            if row["kind"] != "atlas":
                continue
            count += 1
            first, second = [charts[c] for c in row["charts"]]
            forward = [rational(x, len(first)) for x in row["transitions"]["forward"]]
            backward = [rational(x, len(second)) for x in row["transitions"]["backward"]]
            with self.subTest(candidate=row["candidate"]):
                for value, target in zip(forward, second):
                    self.assertTrue(requal(compose_rational(value, first, n), target))
                for value, target in zip(backward, first):
                    self.assertTrue(requal(compose_rational(value, second, n), target))
                for value, target in zip(backward, identity_map(len(first))):
                    self.assertTrue(requal(compose_rational(value, forward, len(first)), target))
                for value, target in zip(forward, identity_map(len(second))):
                    self.assertTrue(requal(compose_rational(value, backward, len(second)), target))
                self.assertEqual(len(row["inverses"]), 2)
                for chart, inverse_json in zip((first, second), row["inverses"]):
                    inverse = [rational(x, len(chart)) for x in inverse_json]
                    for value, target in zip(inverse, identity_map(n)):
                        self.assertTrue(requal(compose_rational(value, chart, n), target))
                    for value, target in zip(chart, identity_map(len(chart))):
                        self.assertTrue(requal(compose_rational(value, inverse, len(chart)), target))
        self.assertEqual(count, 6)

    def test_scalar_joint_task_obstruction(self):
        result = output(5)
        self.assertEqual(len(result["rows"]), 3)
        self.assertTrue(all(r["status"] == "FIBRE_COLLISION" for r in result["rows"]))
        self.assert_only_frontier(result, "joint_position", "coordinate_reader", [])
        ranks = [c for c in result["universal"] if c["type"] == "task_jacobian_rank"]
        self.assertTrue(any(c["rank"] == 2 and c["minimum_continuous_coordinates"] == 2
                            for c in ranks))

    def test_finite_resolution_impossibility_has_exact_same_cell_witness(self):
        data, result = probe(6), output(6)
        row = result["rows"][0]
        self.assertEqual(row["status"], "CERTIFIED")
        self.assertEqual(row["resolution"], "IMPOSSIBLE")
        self.assertEqual(q(row["margin"]), Fraction(-3, 16))
        witness = row["quantization_collision"]
        left, right = [list(map(q, witness[key])) for key in ("left", "right")]
        self.assertTrue(in_domain(data, left))
        self.assertTrue(in_domain(data, right))
        self.assertEqual(nearest_grid(left[0], Fraction(1, 2)), nearest_grid(right[0], Fraction(1, 2)))
        self.assertGreater(abs(left[0] - right[0]), Fraction(1, 8))
        self.assert_only_frontier(result, "position", "coordinate_reader", [])

    def test_high_degree_search_limit_is_honestly_inconclusive(self):
        result = output(7)
        self.assertEqual(len(result["rows"]), 1)
        row = result["rows"][0]
        self.assertEqual(row["status"], "INCONCLUSIVE")
        self.assertNotIn("collision", row)
        self.assertNotIn("quantization_collision", row)
        self.assert_only_frontier(result, "position", "coordinate_reader", [], complete=False)

    def test_rational_chart_uses_exact_decoder_and_noise_enlarged_bounds(self):
        result = output(8)
        row = result["rows"][0]
        self.assert_metric(row, 2, 3, 2, ["33/8"], ["33/128"], "31/128")
        expected = polynomial([[1, [1, 0]], [1, [1, 1]]], 2)
        self.assertEqual(polynomial(row["decoders"][0], 2), expected)
        self.assertEqual([[q(a), q(b)] for a, b in row["bounds"]],
                         [[Fraction(7, 16), Fraction(33, 16)],
                          [Fraction(-1, 16), Fraction(17, 16)]])
        self.assertIs(row["minimal_degree"], True)
        self.assert_only_frontier(result, "horizontal_position", "coordinate_reader", ["rational_chart"])

    def test_labels_and_coordinate_names_have_no_mathematical_effect(self):
        engine, checker = importlib.import_module("engine"), importlib.import_module("checker")
        for i, path in enumerate(PROBES, 1):
            with self.subTest(probe=path.name):
                changed, aliases = renamed(probe(i))
                result = engine.solve(changed)
                self.assertIs(checker.check(changed, result), True)
                self.assertEqual(decision_signature(probe(i), output(i)),
                                 decision_signature(changed, result, aliases=aliases))

    def test_coordinate_permutation_preserves_all_decisions_and_metrics(self):
        engine, checker = importlib.import_module("engine"), importlib.import_module("checker")
        for i, path in enumerate(PROBES, 1):
            n = len(probe(i)["variables"])
            for order in itertools.permutations(range(n)):
                if order == tuple(range(n)):
                    continue
                with self.subTest(probe=path.name, permutation=order):
                    changed = permuted(probe(i), order)
                    result = engine.solve(changed)
                    self.assertIs(checker.check(changed, result), True)
                    self.assertEqual(decision_signature(probe(i), output(i)),
                                     decision_signature(changed, result, order=order))

    def test_cli_engine_and_standalone_checker(self):
        with tempfile.TemporaryDirectory(prefix="q111-tests-") as directory:
            temporary = Path(directory)
            isolated = temporary / "independent"
            isolated.mkdir()
            shutil.copy2(ROOT / "checker.py", isolated / "checker.py")
            for i, path in enumerate(PROBES, 1):
                with self.subTest(probe=path.name):
                    certificate = temporary / (path.stem + "-certificate.json")
                    process = subprocess.run([sys.executable, str(ROOT / "engine.py"), str(path),
                                              "-o", str(certificate)], cwd=temporary,
                                             text=True, capture_output=True, check=False)
                    self.assertEqual(process.returncode, 0, process.stderr)
                    saved = json.loads(certificate.read_text(encoding="utf-8"))
                    self.assertEqual(decision_signature(probe(i), saved),
                                     decision_signature(probe(i), output(i)))
                    process = subprocess.run([sys.executable, "-I", str(isolated / "checker.py"),
                                              str(path), str(certificate)], cwd=isolated,
                                             text=True, capture_output=True, check=False)
                    self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
                    self.assertEqual(process.stdout.strip(), "VERIFIED")

    def test_implementation_uses_stdlib_without_floating_point_or_checker_engine_imports(self):
        for filename in ("engine.py", "checker.py"):
            tree = ast.parse((ROOT / filename).read_text(encoding="utf-8"), filename=filename)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    self.assertNotEqual(type(node.value).__name__, "float", (filename, node.lineno))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotEqual(node.func.id, "float", (filename, node.lineno))
                if isinstance(node, ast.Import):
                    imports = [alias.name.split(".")[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    imports = [(node.module or "").split(".")[0]]
                else:
                    continue
                for name in imports:
                    self.assertIn(name, sys.stdlib_module_names, (filename, name))
                    if filename == "checker.py":
                        self.assertNotEqual(name, "engine")


if __name__ == "__main__":
    unittest.main(verbosity=2)
