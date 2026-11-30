"""Primitive-observation accounting and exact Pareto comparison tests."""

import unittest
from itertools import product

try:
    import evaluate
except ModuleNotFoundError:
    evaluate = None


def variable(name):
    return {"var": name}


def constant(element):
    return {"const": {"sort": 0, "element": element}}


def operation(argument):
    return {"op": {"symbol": 0, "args": [argument]}}


def task(expression, variables=()):
    return {"id": "task", "variables": list(variables), "expression": expression}


def quality(index, total, worst, **metrics):
    result = {
        "scene": index, "qualifies": True, "loss": {"collapsed_pairs": 0, "omitted_entries": 0},
        "marks": 0, "proper_crossings": 0, "node_edge_hits": 0,
        "coincidences": 0, "enclosure_pairs": 0, "convex_regions": 0,
        "compactness_sum": [0, 1], "grid_alignment_pairs": 0,
        "reflection_matches": 0, "translation_matches": 0,
        "crossing_free_reach_pairs": 0, "forced_crossings": 0,
        "tasks": [{"task": 0, "answers": [True], "costs": [total],
                   "cases": 1, "total": total, "worst": worst, "unsupported": False}],
    }
    result.update(metrics)
    return result


def geometry_scene(kind, *, nodes=(), cells=(), edges=(), regions=(), operations=(), relations=(), sorts=(0,)):
    nodes, cells = list(nodes), list(cells)
    return {"id": 0, "substrate": kind, "code": {}, "ledger": {"qualifies": kind not in {"raw_table", "raw_matrix", "sign_rail"}},
            "focus": {"sorts": list(sorts), "operations": list(operations), "relations": list(relations)},
            "geometry": {"nodes": nodes, "cells": cells, "edges": list(edges), "regions": list(regions),
                         "panes": [{"key": ["test"], "nodes": [n["key"] for n in nodes],
                                    "cells": [c["key"] for c in cells]}]}}


def site(key, x, y):
    return {"key": list(key), "x": x, "y": y}


def value_cell(key, x, y, value):
    return {**site(key, x, y), "value": value}


def link(a, b, directed=False):
    return {"a": list(a), "b": list(b), "directed": directed}


def operation_structure(n):
    # Deliberately constant raw outputs: scene-reading tests must not use them.
    return {"sizes": [n], "relations": [], "operations": [
        {"inputs": [0, 0], "output": 0,
         "table": [{"args": [a, b], "value": 0} for a, b in product(range(n), repeat=2)]}]}


def binary_task(constructor="op"):
    return task({constructor: {"symbol": 0, "args": [variable("a"), variable("b")]}},
                [{"id": "a", "sort": 0}, {"id": "b", "sort": 0}])


class RawEvaluationTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(evaluate, "the evaluator implementation is missing")
        self.structure = {
            "sizes": [2],
            "operations": [{"inputs": [0], "output": 0,
                            "table": [{"args": [0], "value": 1}]}],
            "relations": [{"sorts": [0, 0], "tuples": [[0, 1], [1, 0]]}],
        }

    def test_undefined_arguments_preserve_inner_probes_and_skip_outer_probe(self):
        tasks = [task(operation(operation(variable("x"))), [{"id": "x", "sort": 0}])]
        self.assertEqual(evaluate.evaluate_tasks(self.structure, tasks), [{
            "task": 0, "answers": [None, None], "costs": [2, 1], "cases": 2,
            "total": 3, "worst": 2, "unsupported": False,
        }])

    def test_existential_observation_is_exhaustive_after_true_witness(self):
        expression = {"exists": {"var": "x", "sort": 0,
                                 "body": {"eq": [operation(variable("x")), constant(1)]}}}
        result = evaluate.evaluate_tasks(self.structure, [task(expression)])[0]
        self.assertEqual(result["answers"], [True])
        self.assertEqual(result["costs"], [2])
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["worst"], 2)

    def test_row_implication_charges_both_rows_at_each_column(self):
        expression = {"row_leq": {"symbol": 0, "args": [variable("x"), variable("y")]}}
        variables = [{"id": "x", "sort": 0}, {"id": "y", "sort": 0}]
        result = evaluate.evaluate_tasks(self.structure, [task(expression, variables)])[0]
        self.assertEqual(result["answers"], [True, False, False, True])
        self.assertEqual(result["costs"], [4, 4, 4, 4])
        self.assertEqual(result["total"], 16)
        self.assertEqual(result["worst"], 4)

    def test_graph_distance_scans_all_unordered_edge_slots_per_assignment(self):
        expression = {"distance": {"symbol": 0, "args": [variable("x"), variable("y")]}}
        variables = [{"id": "x", "sort": 0}, {"id": "y", "sort": 0}]
        result = evaluate.evaluate_tasks(self.structure, [task(expression, variables)])[0]
        self.assertEqual(result["answers"], [0, 1, 1, 0])
        self.assertEqual(result["costs"], [1, 1, 1, 1])

    def test_distance_outside_connected_simple_graph_scope_is_unsupported(self):
        self.structure["relations"][0]["tuples"] = []
        expression = {"distance": {"symbol": 0, "args": [variable("x"), variable("y")]}}
        variables = [{"id": "x", "sort": 0}, {"id": "y", "sort": 0}]
        self.assertEqual(evaluate.evaluate_tasks(self.structure, [task(expression, variables)]), [{
            "task": 0, "answers": None, "costs": None, "cases": 4,
            "total": None, "worst": None, "unsupported": True,
        }])


class ParetoTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(evaluate, "the comparison implementation is missing")

    def test_parallel_benefits_preserve_a_sequentially_dominated_alternative(self):
        matrix = quality(0, 1, 1, marks=25)
        spatial = quality(1, 4, 4, marks=5, enclosure_pairs=2,
                          crossing_free_reach_pairs=6, compactness_sum=[2, 1])
        result = evaluate.compare([matrix, spatial], 1)[0]
        self.assertEqual(result["sequential"]["frontier"], [0])
        self.assertEqual(result["sequential"]["dominance"], [[0, 1]])
        self.assertEqual(result["joint"]["frontier"], [0, 1])
        self.assertEqual(result["joint"]["dominance"], [])

    def test_fractional_compactness_is_compared_without_float_rounding(self):
        lower = quality(0, 1, 1, compactness_sum=[9007199254740992, 9007199254740993])
        higher = quality(1, 1, 1, compactness_sum=[1, 1])
        result = evaluate.compare([lower, higher], 1)[0]
        self.assertEqual(result["joint"]["frontier"], [1])
        self.assertEqual(result["joint"]["dominance"], [[1, 0]])
        self.assertEqual(result["joint"]["all_strict"], [])

    def test_equal_vectors_neither_dominate_nor_remove_each_other(self):
        result = evaluate.compare([quality(4, 2, 2), quality(9, 2, 2)], 1)[0]
        for mode in ("sequential", "joint"):
            self.assertEqual(result[mode]["frontier"], [4, 9])
            self.assertEqual(result[mode]["dominance"], [])

    def test_unsupported_probe_counts_are_explicit_lower_bounds(self):
        unsupported = quality(0, 0, 0)
        unsupported["tasks"][0].update(answers=None, costs=None, cases=4,
                                        total=None, worst=None, unsupported=True)
        result = evaluate.compare([unsupported], 1)[0]
        self.assertEqual(result["sequential"]["vectors"][0]["costs"], [0, 0, 4, 0, 0])
        self.assertEqual(result["sequential"]["benefit_axes"], [])

    def test_structural_front_excludes_baselines_and_recomputes_dominance(self):
        baseline = quality(0, 1, 1, qualifies=False)
        structural = quality(1, 3, 3)
        unsupported = quality(2, 0, 0, qualifies=False)
        unsupported["tasks"][0].update(answers=None, costs=None, total=None, worst=None, unsupported=True)
        result = evaluate.compare([baseline, structural, unsupported], 1)[0]
        self.assertEqual(result["sequential"]["frontier"], [0, 2])
        self.assertEqual(result["sequential"]["feasible_frontier"], [0])
        self.assertEqual(result["sequential"]["structural_frontier"], [1])
        self.assertNotIn("qualifies", result["sequential"]["cost_axes"])


class SceneReadingTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(evaluate, "the scene-reader implementation is missing")

    def test_table_families_read_geometry_and_do_not_require_code_values(self):
        cells = [value_cell(["op", 0, a, b], 60 * b, 60 * a, a ^ b)
                 for a, b in product(range(2), repeat=2)]
        for kind in ("raw_table", "symmetric_table", "latin_table"):
            with self.subTest(kind=kind):
                scene = geometry_scene(kind, cells=cells, operations=[0])
                result = evaluate.evaluate_tasks(operation_structure(2), [binary_task()], scene)[0]
                self.assertEqual(result["answers"], [0, 1, 1, 0])
                self.assertEqual(result["costs"], [1, 1, 1, 1])

    def test_matching_reads_edges_and_charges_source_plus_edge_observation(self):
        nodes = [site(["L", a, stage, x], 200 * a + 50 * stage, 40 * x)
                 for a, stage, x in product(range(2), repeat=3)]
        edges = [link(["L", a, 0, x], ["L", a, 1, a ^ x], True)
                 for a, x in product(range(2), repeat=2)]
        scene = geometry_scene("translation_matching", nodes=nodes, edges=edges, operations=[0])
        result = evaluate.evaluate_tasks(operation_structure(2), [binary_task()], scene)[0]
        self.assertEqual(result["answers"], [0, 1, 1, 0])
        self.assertEqual(result["costs"], [2, 2, 2, 2])

    def test_product_operation_uses_lattice_inverse_and_displayed_factor_cells(self):
        nodes = [site(["element", 0, e], 100 + 60 * (e // 2), 100 + 60 * (e % 2))
                 for e in range(4)]
        cells = [value_cell(["factor", dimension, 0, a, b], 60 * b, 400 + 200 * dimension + 60 * a, a ^ b)
                 for dimension, a, b in product(range(2), repeat=3)]
        scene = geometry_scene("product_grid", nodes=nodes, cells=cells, operations=[0])
        result = evaluate.evaluate_tasks(operation_structure(4), [binary_task()], scene)[0]
        self.assertEqual(result["answers"], [0, 1, 2, 3, 1, 0, 3, 2, 2, 3, 0, 1, 3, 2, 1, 0])
        self.assertEqual(result["costs"], [5] * 16)
        self.assertEqual(result["total"], 80)

    def test_fibre_operation_types_residual_by_geometric_output_region(self):
        nodes = [site(["element", 0, e], 100 * (e % 2), 20 * (e // 2)) for e in range(4)]
        regions = [{"key": ["fibre", c], "tiles": [[100 * c - 10, -10, 100 * c + 10, 30]],
                    "members": [["element", 0, c], ["element", 0, c + 2]]} for c in range(2)]
        cells = [value_cell(["q", 0, a, b], 60 * b, 100 + 60 * a, a ^ b)
                 for a, b in product(range(2), repeat=2)]
        cells += [value_cell(["res", 0, a, b], 60 * b, 400 + 60 * a, ((a + b) % 4) // 2)
                  for a, b in product(range(4), repeat=2)]
        scene = geometry_scene("fiber_bundle", nodes=nodes, cells=cells, regions=regions, operations=[0])
        result = evaluate.evaluate_tasks(operation_structure(4), [binary_task()], scene)[0]
        self.assertEqual(result["answers"], [0, 1, 2, 3, 1, 2, 3, 0, 2, 3, 0, 1, 3, 0, 1, 2])
        self.assertEqual(result["costs"], [5] * 16)

    def test_order_views_use_generator_membership_and_geometric_native_order(self):
        structure = {"sizes": [2, 3], "operations": [],
                     "relations": [{"sorts": [0, 1], "tuples": []}]}
        expression = {"rel": {"symbol": 0, "args": [variable("p"), variable("u")]}}
        tasks = [task(expression, [{"id": "p", "sort": 0}, {"id": "u", "sort": 1}])]
        cells = [value_cell(["class_of", p], 60 * p, 200, p) for p in range(2)]
        cells += [value_cell(["generator", u, c], 60 * c, 300 + 60 * u,
                            (u, c) in {(1, 1), (2, 0)})
                  for u in range(3) for c in range(2)]
        hasse = geometry_scene("order_hasse", nodes=[site(["class", 0], 0, 100), site(["class", 1], 0, 0)],
                               cells=cells, edges=[link(["class", 0], ["class", 1], True)],
                               relations=[0], sorts=[0, 1])
        regions = [{"key": ["downset", 0], "tiles": [[54, 74, 66, 86]], "members": [["site", 0]]},
                   {"key": ["downset", 1], "tiles": [[53, 73, 67, 87], [93, 73, 107, 87]],
                    "members": [["site", 0], ["site", 1]]}]
        enclosure = geometry_scene("order_regions", nodes=[site(["site", 0], 60, 80), site(["site", 1], 100, 80)],
                                   cells=cells, regions=regions, relations=[0], sorts=[0, 1])
        for scene, cost in ((hasse, 4), (enclosure, 11)):
            result = evaluate.evaluate_tasks(structure, tasks, scene)[0]
            self.assertEqual(result["answers"], [False, False, True, False, True, True])
            self.assertEqual(result["costs"], [cost] * 6)

    def test_graph_cut_and_distance_readings_agree_at_distinct_probe_costs(self):
        structure = {"sizes": [3], "operations": [], "relations": [
            {"sorts": [0, 0], "tuples": [[0, 1], [1, 0], [1, 2], [2, 1]]}]}
        graph = geometry_scene("simple_graph", nodes=[site(["vertex", i], 60 + 45 * i, 60 + 6 * i * i)
                                                       for i in range(3)],
                               edges=[link(["vertex", 0], ["vertex", 1]), link(["vertex", 1], ["vertex", 2])],
                               relations=[0])
        bit_rows = [[0, 0], [0, 1], [1, 1]]
        panel = geometry_scene("cut_panel", cells=[value_cell(["bit", i, j], 60 * j, 60 * i, bit)
                                                     for i, row in enumerate(bit_rows) for j, bit in enumerate(row)],
                               relations=[0])
        distances = geometry_scene("symmetric_distance", cells=[value_cell(["distance", a, b], 60 * b, 60 * a, abs(a - b))
                                                                   for a, b in product(range(3), repeat=2)], relations=[0])
        for scene, cost in ((graph, 3), (panel, 4), (distances, 1)):
            result = evaluate.evaluate_tasks(structure, [binary_task("distance")], scene)[0]
            self.assertEqual(result["answers"], [0, 1, 2, 1, 0, 1, 2, 1, 0])
            self.assertEqual(result["costs"], [cost] * 9)

    def test_sign_rail_retains_public_identifier_equality_but_no_symbol_reading(self):
        structure = operation_structure(2)
        scene = geometry_scene("sign_rail", sorts=[])
        equality = task({"eq": [variable("a"), variable("b")]},
                        [{"id": "a", "sort": 0}, {"id": "b", "sort": 0}])
        result = evaluate.evaluate_tasks(structure, [equality, {**binary_task(), "id": "operation"}], scene)
        self.assertEqual(result[0]["answers"], [True, False, False, True])
        self.assertEqual(result[0]["costs"], [0, 0, 0, 0])
        self.assertTrue(result[1]["unsupported"])

    def test_loss_counts_omitted_sort_pairs_and_all_omitted_argument_slots(self):
        structure = {"sizes": [3, 2], "relations": [{"sorts": [0, 1], "tuples": []}],
                     "operations": [{"inputs": [0], "output": 0,
                                     "table": [{"args": [x], "value": x} for x in range(3)]}]}
        scene = geometry_scene("raw_table", cells=[value_cell(["op", 0, x], 0, 60 * x, x)
                                                    for x in range(3)], operations=[0])
        record = evaluate.measure(structure, [task({"eq": [constant(0), constant(0)]})], [scene])[0]
        self.assertEqual(record["loss"], {"collapsed_pairs": 1, "omitted_entries": 6})
        self.assertEqual(record["marks"], 3)
        self.assertEqual(record["forced_crossings"], 0)


class ConvexCrossingTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(evaluate, "the crossing-minimum implementation is missing")

    def test_convex_four_clique_forces_one_crossing_in_every_order(self):
        edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
        self.assertEqual(evaluate.convex_layout(4, tuple(edges))[0], 1)

    def test_bad_drawn_order_does_not_imply_a_forced_crossing(self):
        self.assertEqual(evaluate.convex_layout(4, ((0, 2), (1, 3)))[0], 0)

    def test_order_hasse_two_by_two_levels_force_one_crossing(self):
        structure = {"sizes": [4, 1], "operations": [],
                     "relations": [{"sorts": [0, 1], "tuples": []}]}
        nodes = [site(["class", 0], 80, 160), site(["class", 1], 180, 160),
                 site(["class", 2], 80, 80), site(["class", 3], 180, 80)]
        edges = [link(["class", a], ["class", b], True) for a in (0, 1) for b in (2, 3)]
        scene = geometry_scene("order_hasse", nodes=nodes, edges=edges, relations=[0], sorts=[0, 1])
        result = evaluate.measure(structure, [task({"eq": [constant(0), constant(0)]})], [scene])[0]
        self.assertEqual(result["proper_crossings"], 1)
        self.assertEqual(result["forced_crossings"], 1)
        # The same four-cycle admits a zero-crossing convex cyclic order; the
        # height-level slot restriction is therefore material to this bound.
        self.assertEqual(evaluate.convex_layout(4, ((0, 2), (0, 3), (1, 2), (1, 3)))[0], 0)

    def test_order_hasse_chain_forces_no_crossing(self):
        structure = {"sizes": [2, 1], "operations": [],
                     "relations": [{"sorts": [0, 1], "tuples": []}]}
        scene = geometry_scene("order_hasse", nodes=[site(["class", 0], 80, 160), site(["class", 1], 80, 80)],
                               edges=[link(["class", 0], ["class", 1], True)], relations=[0], sorts=[0, 1])
        result = evaluate.measure(structure, [task({"eq": [constant(0), constant(0)]})], [scene])[0]
        self.assertEqual(result["forced_crossings"], 0)


if __name__ == "__main__":
    unittest.main()
