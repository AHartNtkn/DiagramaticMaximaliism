"""Behavioral tests for raw-independent carrier syntax and universal laws."""

from copy import deepcopy
import importlib
import importlib.util
import itertools
import unittest


def entries(n, function):
    return [{"args": [a, b], "value": function(a, b)}
            for a, b in itertools.product(range(n), repeat=2)]


def symmetric_code():
    return {"sort": 0, "n": 2, "ops": [{
        "symbol": 0, "arity": 2, "mode": "symmetric",
        "entries": [{"args": [0, 0], "value": 0},
                    {"args": [0, 1], "value": 1},
                    {"args": [1, 1], "value": 0}],
    }]}


def fiber_code():
    blocks = [[0, 2], [1, 3]]
    return {"sort": 0, "n": 4, "blocks": blocks, "ops": [{
        "symbol": 0, "arity": 2,
        "quotient": entries(2, lambda a, b: (a + b) % 2),
        "residuals": [{"args": [a, b], "index": blocks[(a + b) % 2].index((a + b) % 4)}
                      for a, b in itertools.product(range(4), repeat=2)],
    }]}


def product_code():
    return {"sort": 0, "n": 4, "dimensions": [2, 2],
            "coordinates": [[0, 0], [0, 1], [1, 0], [1, 1]],
            "ops": [{"symbol": 0, "arity": 2,
                     "factors": [entries(2, lambda a, b: a ^ b),
                                 entries(2, lambda a, b: a ^ b)]}]}


def order_code(kind):
    base = {"relation": 0, "sorts": [0, 1], "classes": [[0], [1]],
            "generators": [[], [1], [0]]}
    if kind == "order_hasse":
        base.update(heights=[0, 1], edges=[[0, 1]])
    else:
        base.update(site_count=2, masks=[[0], [0, 1]])
    return base


class CarrierTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec("carriers"), "carrier implementation is absent")
        self.c = importlib.import_module("carriers")

    def laws(self, kind, code):
        return {entry["law"]: entry["holds"] for entry in self.c.property_values(kind, code)}

    def test_unordered_address_absorbs_commutativity_without_checking_associativity(self):
        code = symmetric_code()
        self.assertTrue(self.c.wellformed("symmetric_table", code))
        decoded = self.c.decode("symmetric_table", code)
        self.assertEqual(decoded["operations"][0]["table"], entries(2, lambda a, b: a ^ b))
        ledger = self.c.ledger("symmetric_table", code)
        self.assertEqual([(entry["law"], entry["proof_rule"]) for entry in ledger["absorbed"]],
                         [("commutative", "unordered_arguments")])
        self.assertTrue(ledger["qualifies"])
        code["ops"][0]["entries"][0]["value"] = 1
        self.assertTrue(self.c.wellformed("symmetric_table", code))
        self.assertTrue(self.laws("symmetric_table", code)["commutative"])
        self.assertFalse(self.laws("symmetric_table", code)["associative"])
        code["ops"][0]["entries"].append({"args": [1, 0], "value": 0})
        self.assertFalse(self.c.wellformed("symmetric_table", code))

    def test_typed_residual_enforces_congruence_and_rejects_invalid_local_index(self):
        code = fiber_code()
        decoded = self.c.decode("fiber_bundle", code)
        self.assertEqual(decoded["operations"][0]["table"], entries(4, lambda a, b: (a + b) % 4))
        self.assertTrue(self.laws("fiber_bundle", code)["congruence_compatible"])
        self.assertEqual([e["law"] for e in self.c.ledger("fiber_bundle", code)["absorbed"]],
                         ["congruence_compatible"])
        code["ops"][0]["residuals"][0]["index"] = 1
        self.assertTrue(self.c.wellformed("fiber_bundle", code))
        self.assertTrue(self.laws("fiber_bundle", code)["congruence_compatible"])
        self.assertFalse(self.laws("fiber_bundle", code)["associative"])
        code["ops"][0]["residuals"][0]["index"] = 2
        self.assertFalse(self.c.wellformed("fiber_bundle", code))

    def test_coordinatewise_product_enforces_both_kernels_and_independence(self):
        code = product_code()
        decoded = self.c.decode("product_grid", code)
        self.assertEqual(decoded["operations"][0]["table"], entries(4, lambda a, b: a ^ b))
        absorbed = self.c.ledger("product_grid", code)["absorbed"]
        self.assertEqual([(e["law"], e["scope"]) for e in absorbed], [
            ("congruence_compatible", {"operation": 0, "partition": 0}),
            ("congruence_compatible", {"operation": 0, "partition": 1}),
            ("factor_independent", {"operation": 0}),
        ])
        code["ops"][0]["factors"][0][1]["value"] = 0
        self.assertTrue(self.c.wellformed("product_grid", code))
        self.assertTrue(self.laws("product_grid", code)["factor_independent"])
        self.assertFalse(self.laws("product_grid", code)["commutative"])
        code["coordinates"][3] = [0, 0]
        self.assertFalse(self.c.wellformed("product_grid", code))

    def test_row_permutations_absorb_only_row_cancellation(self):
        code = {"sort": 0, "n": 3, "operation": 0,
                "lehmer": [[0, 0, 0], [1, 1, 0], [2, 0, 0]]}
        for kind in ("latin_table", "translation_matching"):
            self.assertTrue(self.c.wellformed(kind, code))
            self.assertEqual(self.c.decode(kind, code)["operations"][0]["table"],
                             entries(3, lambda a, b: (a + b) % 3))
            ledger = self.c.ledger(kind, code)
            self.assertEqual([e["law"] for e in ledger["absorbed"]], ["row_bijective"])
            admitted = {e["law"]: e for e in ledger["illegal_states"]["admitted"]}
            self.assertIn("column_bijective", admitted)
            self.assertFalse(self.laws(kind, admitted["column_bijective"]["code"])["column_bijective"])
        code["lehmer"][0][1] = 2
        self.assertFalse(self.c.wellformed("latin_table", code))

    def test_order_carriers_enforce_native_order_and_upward_generation(self):
        for kind in ("order_hasse", "order_regions"):
            code = order_code(kind)
            decoded = self.c.decode(kind, code)
            self.assertEqual(decoded["auxiliary_order"], {"size": 2, "pairs": [[0, 0], [0, 1], [1, 1]]})
            self.assertEqual(decoded["relations"][0]["tuples"], [[0, 2], [1, 1], [1, 2]])
            laws = self.laws(kind, code)
            self.assertTrue(all(laws[name] for name in (
                "reflexive", "transitive", "antisymmetric", "incidence_upward", "row_order_exact", "topology")))
            ledger = self.c.ledger(kind, code)
            self.assertEqual({e["law"] for e in ledger["absorbed"]},
                             {"reflexive", "transitive", "antisymmetric", "incidence_upward"})
            code["generators"] = [[], [], []]
            self.assertTrue(self.c.wellformed(kind, code))
            laws = self.laws(kind, code)
            self.assertFalse(laws["row_order_exact"])
            self.assertFalse(laws["topology"])
            self.assertTrue(laws["incidence_upward"])

    def test_native_order_syntax_excludes_cycles_and_duplicate_masks(self):
        hasse = order_code("order_hasse")
        hasse["edges"].append([1, 0])
        self.assertFalse(self.c.wellformed("order_hasse", hasse))
        regions = order_code("order_regions")
        regions["masks"][1] = [0]
        self.assertFalse(self.c.wellformed("order_regions", regions))

    def test_region_site_bound_excludes_large_mask_padding_exploit(self):
        code = {"relation": 0, "sorts": [0, 1], "classes": [[0], [1]],
                "site_count": 121, "masks": [list(range(120)), [120]],
                "generators": [[], [0], [1]]}
        # These masks are incomparable, but the old 125-unit padding of the
        # first region covers the second region's site 40 units away.
        self.assertFalse(self.c.wellformed("order_regions", code))
        code.update(site_count=8, masks=[[0], [0, 7]])
        self.assertTrue(self.c.wellformed("order_regions", code))

    def test_simple_graph_absorbs_symmetry_but_admits_disconnection(self):
        code = {"relation": 0, "sort": 0, "n": 3, "edges": [[0, 1], [1, 2]]}
        self.assertEqual(self.c.decode("simple_graph", code)["relations"][0]["tuples"],
                         [[0, 1], [1, 0], [1, 2], [2, 1]])
        ledger = self.c.ledger("simple_graph", code)
        self.assertEqual({e["law"] for e in ledger["absorbed"]}, {"symmetric", "irreflexive"})
        self.assertIn("connected", {e["law"] for e in ledger["illegal_states"]["admitted"]})
        code["edges"] = []
        self.assertTrue(self.c.wellformed("simple_graph", code))
        self.assertFalse(self.laws("simple_graph", code)["connected"])

    def test_only_a_complete_cube_absorbs_connectedness_and_isometry(self):
        square = {"relation": 0, "sort": 0, "n": 4, "bits": [[0, 0], [0, 1], [1, 0], [1, 1]]}
        path = {"relation": 0, "sort": 0, "n": 4, "bits": [[0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 1]]}
        full = {e["law"] for e in self.c.ledger("cut_panel", square)["absorbed"]}
        partial = {e["law"] for e in self.c.ledger("cut_panel", path)["absorbed"]}
        self.assertEqual(full - partial, {"connected", "distance_isometric"})
        self.assertEqual(partial, {"symmetric", "irreflexive", "bipartite", "coordinate_consistent"})
        self.assertTrue(self.laws("cut_panel", path)["distance_isometric"])
        path["bits"][3] = path["bits"][0][:]
        self.assertFalse(self.c.wellformed("cut_panel", path))

    def test_positive_mirrored_distances_do_not_absorb_metric_consistency(self):
        code = {"relation": 0, "sort": 0, "n": 3, "entries": [
            {"args": [0, 1], "value": 1}, {"args": [0, 2], "value": 3},
            {"args": [1, 2], "value": 1},
        ]}
        self.assertTrue(self.c.wellformed("symmetric_distance", code))
        laws = self.laws("symmetric_distance", code)
        self.assertFalse(laws["display_triangle"])
        self.assertFalse(laws["display_exact_distance"])
        self.assertTrue(laws["connected"])
        code["entries"][0]["value"] = 0
        self.assertFalse(self.c.wellformed("symmetric_distance", code))

    def test_baselines_have_zero_absorption_and_boolean_values_are_strict(self):
        raw = symmetric_code()
        raw["ops"][0].update(mode="full", entries=entries(2, lambda a, b: a ^ b))
        matrix = {"relation": 0, "sorts": [0, 1], "rows": 2, "columns": 3,
                  "values": [[False, False, True], [False, True, True]]}
        for kind, code in (("raw_table", raw), ("raw_matrix", matrix), ("sign_rail", {"values": [True, False]})):
            ledger = self.c.ledger(kind, code)
            self.assertEqual(ledger["absorbed"], [])
            self.assertFalse(ledger["qualifies"])
        matrix["values"][0][0] = 0
        self.assertFalse(self.c.wellformed("raw_matrix", matrix))
        raw["n"] = True
        self.assertFalse(self.c.wellformed("raw_table", raw))

    def test_every_admitted_countercode_preserves_frame_and_falsifies_its_true_law(self):
        examples = [("symmetric_table", symmetric_code()), ("fiber_bundle", fiber_code()),
                    ("product_grid", product_code()), ("order_hasse", order_code("order_hasse")),
                    ("order_regions", order_code("order_regions"))]
        for kind, code in examples:
            ledger = self.c.ledger(kind, code)
            true_external = {(e["law"], str(e["scope"])) for e in ledger["external"] if e["holds"]}
            for entry in ledger["illegal_states"]["admitted"]:
                self.assertIn((entry["law"], str(entry["scope"])), true_external)
                self.assertTrue(self.c.wellformed(kind, entry["code"]))
                self.assertEqual(self.c.carrier_frame(kind, entry["code"]), self.c.carrier_frame(kind, code))
                observed = next(e for e in self.c.property_values(kind, entry["code"])
                                if e["law"] == entry["law"] and e["scope"] == entry["scope"])
                self.assertFalse(observed["holds"])

    def test_partial_reduct_does_not_enter_total_algebra_carriers(self):
        from structural import discover
        structure = {"sizes": [2], "relations": [], "operations": [
            {"inputs": [0, 0], "output": 0, "table": entries(2, lambda a, b: a ^ b)},
            {"inputs": [0], "output": 0, "table": [{"args": [0], "value": 0}]},
        ]}
        routes = self.c.generate_codes(structure, discover(structure))
        self.assertEqual([route["substrate"] for route in routes],
                         ["latin_table", "translation_matching", "sign_rail"])
        for route in routes[:-1]:
            decoded = self.c.decode(route["substrate"], route["code"])
            self.assertEqual(decoded["operations"][0], {"symbol": 0, **structure["operations"][0]})
            self.assertEqual(route["focus"], {"sorts": [0], "operations": [0], "relations": []})

    def test_routing_reads_tables_and_does_not_put_verdicts_into_primary_codes(self):
        from structural import discover
        structure = {"sizes": [2, 3], "operations": [],
                     "relations": [{"sorts": [0, 1], "tuples": [[0, 2], [1, 1], [1, 2]]}]}
        discovery = discover(structure)
        routes = self.c.generate_codes(structure, discovery)
        self.assertEqual([route["substrate"] for route in routes],
                         ["raw_matrix", "order_hasse", "order_regions", "sign_rail"])
        for route in routes[:-1]:
            decoded = self.c.decode(route["substrate"], route["code"])
            self.assertEqual(decoded["relations"][0], {"symbol": 0, **structure["relations"][0]})
        self.assertEqual(routes[-1]["code"], {"values": [True]})
        self.assertTrue(self.c.wellformed("sign_rail", {"values": [False]}))
        self.assertEqual(self.c.property_values("sign_rail", {"values": [False]}), [])

    def bound_scenes(self, structure):
        from structural import discover
        self.assertTrue(hasattr(self.c, "bind_input_obligations"), "input-obligation binder is absent")
        discovery = discover(structure)
        scenes = self.c.generate_codes(structure, discovery)
        for scene in scenes:
            scene["ledger"] = self.c.ledger(scene["substrate"], scene["code"])
            self.assertNotIn("input_obligations", scene["ledger"])
            self.assertIs(self.c.bind_input_obligations(structure, discovery, scene), scene)
        return discovery, scenes

    def test_input_obligations_cover_omitted_operations_and_whole_algebra_catalogues(self):
        structure = {"sizes": [4], "relations": [], "operations": [
            {"inputs": [0, 0], "output": 0, "table": entries(4, lambda a, b: (a + b) % 4)},
            {"inputs": [0, 0], "output": 0, "table": entries(4, lambda a, b: (a * b) % 4)},
        ]}
        _, scenes = self.bound_scenes(structure)
        signatures = []
        for scene in scenes:
            obligations = scene["ledger"]["input_obligations"]
            signatures.append([{key: value for key, value in record.items()
                                if key not in ("enforcement", "proof_rules")} for record in obligations])
            self.assertEqual(len(obligations), 22)
            self.assertTrue(all(record["enforcement"] in ("absorbed", "external", "omitted") for record in obligations))
        self.assertTrue(all(signature == signatures[0] for signature in signatures))
        raw = next(scene for scene in scenes if scene["substrate"] == "raw_table")
        self.assertTrue(all(record["enforcement"] == "external" for record in raw["ledger"]["input_obligations"]))
        rail = next(scene for scene in scenes if scene["substrate"] == "sign_rail")
        self.assertTrue(all(record["enforcement"] == "omitted" for record in rail["ledger"]["input_obligations"]))
        latin = next(scene for scene in scenes if scene["substrate"] == "latin_table")
        obligations = latin["ledger"]["input_obligations"]
        self.assertTrue(all(record["enforcement"] == "omitted" for record in obligations
                            if record["scope"].get("operation") == 1 or "sort" in record["scope"]))
        row = next(record for record in obligations if record["law"] == "row_bijective" and record["scope"] == {"operation": 0})
        self.assertEqual((row["enforcement"], row["proof_rules"]), ("absorbed", ["deletion_permutation"]))

    def test_product_obligations_absorb_only_the_selected_input_partitions(self):
        structure = {"sizes": [4], "relations": [], "operations": [
            {"inputs": [0], "output": 0, "table": [{"args": [a], "value": a} for a in range(4)]},
        ]}
        discovery, scenes = self.bound_scenes(structure)
        selected = next(scene for scene in scenes if scene["substrate"] == "product_grid")
        obligations = selected["ledger"]["input_obligations"]
        congruences = [record for record in obligations if record["law"] == "congruence_compatible"]
        self.assertEqual(len(congruences), 13)
        self.assertEqual(sum(record["enforcement"] == "absorbed" for record in congruences), 2)
        decompositions = [record for record in obligations if record["law"] == "direct_product_decomposition"]
        self.assertEqual(len(decompositions), len(discovery["algebras"][0]["products"]))
        self.assertEqual(sum(record["enforcement"] == "absorbed" for record in decompositions), 1)

    def test_input_native_order_laws_do_not_absorb_row_order_exactness_or_fca_catalogues(self):
        structure = {"sizes": [2, 3], "operations": [],
                     "relations": [{"sorts": [0, 1], "tuples": [[0, 2], [1, 1], [1, 2]]}]}
        _, scenes = self.bound_scenes(structure)
        order = next(scene for scene in scenes if scene["substrate"] == "order_regions")
        obligations = order["ledger"]["input_obligations"]
        self.assertEqual(len(obligations), 12)
        self.assertEqual({record["law"] for record in obligations if record["enforcement"] == "absorbed"},
                         {"reflexive", "antisymmetric", "transitive", "incidence_upward"})
        for law in ("concept_catalogue_exact", "concept_covers_exact", "row_preorder_exact",
                    "row_quotient_exact", "row_order_exact", "topology"):
            record = next(record for record in obligations if record["law"] == law)
            self.assertEqual(record["enforcement"], "external")
            self.assertEqual(record["proof_rules"], [])

    def test_full_cube_input_obligations_bind_isometry_but_retain_external_cut_catalogue(self):
        pairs = sorted([list(pair) for a, b in ((0, 1), (1, 2), (2, 3), (0, 3))
                        for pair in ((a, b), (b, a))])
        structure = {"sizes": [4], "operations": [], "relations": [{"sorts": [0, 0], "tuples": pairs}]}
        _, scenes = self.bound_scenes(structure)
        cut = next(scene for scene in scenes if scene["substrate"] == "cut_panel")
        obligations = cut["ledger"]["input_obligations"]
        self.assertEqual(len(obligations), 20)
        isometry = next(record for record in obligations if record["law"] == "distance_isometric")
        self.assertEqual((isometry["enforcement"], isometry["proof_rules"]), ("absorbed", ["complete_cube"]))
        eligible = next(record for record in obligations if record["law"] == "graph_eligible")
        self.assertEqual(eligible["proof_rules"], ["complete_cube", "hamming_one_coordinates"])
        exact = next(record for record in obligations if record["law"] == "distance_cut_result_exact")
        self.assertEqual(exact["enforcement"], "external")


if __name__ == "__main__":
    unittest.main()
