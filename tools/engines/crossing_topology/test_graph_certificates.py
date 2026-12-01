"""Independent positive and adversarial checks for graph certificate verification."""
import copy
import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent


class GraphCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verifier_path = ROOT / "graph_verify_fragment.py"
        if cls.verifier_path.exists():
            spec = importlib.util.spec_from_file_location("graph_check", cls.verifier_path)
            cls.module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.module)
        else:
            cls.module = None

    def test_rotation_realizes_sphere_and_detects_handle(self):
        self.assertIsNotNone(self.module, "graph verification implementation is required")
        edges = [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]
        sphere = [[1, 3, 2], [0, 2, 3], [0, 3, 1], [0, 1, 2]]
        self.assertEqual(self.module.graph_rotation_characteristic(4, edges, sphere), 2)
        sphere[0].reverse()
        self.assertEqual(self.module.graph_rotation_characteristic(4, edges, sphere), 0)

    def test_girth_and_automorphisms_are_computed(self):
        self.assertIsNotNone(self.module, "graph verification implementation is required")
        edges = [[a, b] for a in range(3) for b in range(3, 6)]
        self.assertEqual(self.module.graph_girth(6, edges), 4)
        self.assertEqual(len(self.module.graph_automorphisms(6, edges)), 72)
        self.assertEqual(len(self.module.graph_automorphisms(6, edges, [0, 0, 0, 1, 1, 1])), 36)

    def load_certificates(self):
        self.assertIsNotNone(self.module, "graph verification implementation is required")
        self.assertTrue((ROOT / "graph_data.json").exists(), "generated graph certificates required")
        return json.loads((ROOT / "graph_data.json").read_text())["certificates"]

    def test_all_mandatory_exact_controls(self):
        certificates = self.load_certificates()
        expected = {"K4": (0, 0), "K5": (1, 1), "K33": (1, 1),
                    "Heawood": (3, 1), "MobiusKantor": (4, 1)}
        self.assertEqual({c["id"] for c in certificates}, set(expected))
        for c in certificates:
            with self.subTest(graph=c["id"]):
                result = self.module.verify_graph(c)
                self.assertEqual((result["crossing_number"], result["genus"]), expected[c["id"]])

    def test_forged_crossing_count_rejected(self):
        c = copy.deepcopy(self.load_certificates()[1])
        c["planar"]["claimed_crossings"] += 1
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_crossing_routes_rejected(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "K5")
        c["planar"]["edge_crossing_orders"][c["planar"]["crossings"][0][0]] = []
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_crossing_alternation_rejected(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "K5")
        row = c["planar"]["rotation"][c["n"]]
        row[0], row[1] = row[1], row[0]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_adjacent_crossing_rejected(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "K5")
        c["planar"]["crossings"][0] = [0, 1]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_outer_face_rejected(self):
        c = copy.deepcopy(self.load_certificates()[0])
        faces = self.module.graph_face_walks(c["planar"]["rotation"])
        for face in faces:
            vertices = [u for u, v in face]
            if not self.module.graph_cyclic_equal(vertices, c["planar"]["outer_face"]):
                c["planar"]["outer_face"] = vertices
                break
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_surface_genus_rejected(self):
        c = copy.deepcopy(self.load_certificates()[1])
        c["surface"]["genus"] = 0
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_lower_bound_rejected(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "Heawood")
        c["lower_bound"]["value"] = 4
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_symmetry_rejected(self):
        c = copy.deepcopy(self.load_certificates()[0])
        c["symmetry"]["plane_automorphisms"] = c["symmetry"]["plane_automorphisms"][:-1]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_point_line_duality_is_not_typed_symmetry(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "Heawood")
        c["symmetry"]["color_preserving_automorphisms"] = c["symmetry"]["automorphisms"]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_sphere_symmetry_cannot_be_claimed_for_plane(self):
        c = copy.deepcopy(self.load_certificates()[0])
        c["symmetry"]["plane_automorphisms"] = c["symmetry"]["surface_automorphisms"]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_forged_geometric_coordinate_rejected(self):
        c = copy.deepcopy(self.load_certificates()[0])
        c["planar"]["positions"][1] = c["planar"]["positions"][0]
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_mobius_exhaustive_audit_is_bound(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "MobiusKantor")
        c["lower_bound"]["audit"]["deletion_orbits"] += 1
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_boolean_is_not_a_vertex_index(self):
        c = copy.deepcopy(self.load_certificates()[0])
        c["symmetry"]["automorphisms"][0][0] = False
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_float_is_not_a_vertex_index(self):
        c = copy.deepcopy(self.load_certificates()[0])
        c["symmetry"]["automorphisms"][0][1] = 1.0
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def test_boolean_is_not_an_enumeration_count(self):
        c = next(copy.deepcopy(x) for x in self.load_certificates() if x["id"] == "MobiusKantor")
        c["lower_bound"]["audit"]["disconnected_obstructions"] = True
        with self.assertRaises(ValueError):
            self.module.verify_graph(c)

    def load_producer(self):
        path = ROOT / "graph_generate.py"
        self.assertTrue(path.exists(), "standalone generic producer required")
        spec = importlib.util.spec_from_file_location("graph_producer", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_generic_synthesis_is_independent_of_names_and_labels(self):
        producer = self.load_producer()
        permutation = [2, 4, 0, 5, 1, 3]
        edges = [sorted([permutation[u], permutation[v]]) for u in range(3) for v in range(3, 6)]
        c = producer.synthesize_graph(6, edges, graph_id="relabeled mandatory control")
        result = self.module.verify_graph(c)
        self.assertEqual(result["crossing_number"], 1)
        self.assertEqual(result["genus"], 1)
        self.assertEqual(result["automorphism_order"], 72)

    def test_insufficient_budget_is_unknown_not_a_false_minimum(self):
        producer = self.load_producer()
        edges = [[u, v] for u in range(5) for v in range(u + 1, 5)]
        result = producer.synthesize_graph(5, edges, crossing_budget=0)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["crossing_lower_bound"], 1)


if __name__ == "__main__":
    unittest.main()
