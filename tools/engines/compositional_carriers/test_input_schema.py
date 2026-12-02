"""Strict raw-table validation and exact JSON entry points."""
from copy import deepcopy
import importlib
import importlib.util
from pathlib import Path
import tempfile
import unittest


def schema_module():
    module_name = __package__ + ".input_schema" if __package__ else "input_schema"
    if importlib.util.find_spec(module_name) is None:
        raise AssertionError("The strict source-normalization entry point is missing")
    return importlib.import_module(module_name)


def source():
    return {"schema": "q106.spec/1",
            "sorts": [{"id": "A", "elements": ["first", "second"]}],
            "operations": [{"id": "c", "inputs": [], "output": "A", "table": [1]},
                           {"id": "u", "inputs": ["A"], "output": "A", "table": [1, 0]}],
            "relations": [{"id": "r", "inputs": ["A"], "table": [0, 1]}]}


class InputSchemaTests(unittest.TestCase):
    def test_normalization_installs_independent_defaults(self):
        raw = source()
        original = deepcopy(raw)
        result = schema_module().normalize(raw)
        self.assertEqual(raw, original)
        self.assertEqual(result["policy"], {
            "families": ["boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal", "projective"],
            "fields": ["Q", 2, 3, 5, 7], "max_factors": 2, "scalar_limit": 4,
            "max_perm_degree": 6, "max_group_orbits": 2,
            "coupling": ["affine", "lattice", "permute", "simplex", "matrix_action", "projective"]})
        result["policy"]["fields"].append(11)
        result["sorts"][0]["elements"][0] = "changed"
        self.assertEqual(schema_module().normalize(source())["policy"]["fields"], ["Q", 2, 3, 5, 7])
        self.assertEqual(raw, original)

    def test_rejects_boolean_and_float_table_entries(self):
        for category, value in (("operations", True), ("relations", False), ("operations", 1.0)):
            raw = source()
            raw[category][0]["table"][0] = value
            with self.subTest(category=category, value=value), self.assertRaises(ValueError):
                schema_module().normalize(raw)

    def test_rejects_wrong_table_length_and_undeclared_output(self):
        for change in (lambda raw: raw["operations"][1].update(table=[0]),
                       lambda raw: raw["operations"][0].update(output="missing"),
                       lambda raw: raw["operations"][0].update(output=[]),
                       lambda raw: raw["relations"][0].update(inputs=[]),
                       lambda raw: raw["operations"][0].update(table=[2])):
            raw = source()
            change(raw)
            with self.assertRaises(ValueError):
                schema_module().normalize(raw)

    def test_rejects_unknown_keys_at_all_levels(self):
        for where in ("root", "sort", "operation", "relation", "policy"):
            raw = source()
            raw["policy"] = {}
            selected = {"root": raw, "sort": raw["sorts"][0], "operation": raw["operations"][0],
                        "relation": raw["relations"][0], "policy": raw["policy"]}[where]
            selected["domain_hint"] = "arbitrary"
            with self.subTest(where=where), self.assertRaises(ValueError):
                schema_module().normalize(raw)

    def test_rejects_empty_or_duplicate_identifiers(self):
        changes = [lambda raw: raw["sorts"][0].update(id=""),
                   lambda raw: raw["sorts"][0].update(elements=["", "second"]),
                   lambda raw: raw["sorts"][0].update(elements=["first", "first"]),
                   lambda raw: raw["operations"][1].update(id="c"),
                   lambda raw: raw["relations"][0].update(id="u")]
        for change in changes:
            raw = source()
            change(raw)
            with self.assertRaises(ValueError):
                schema_module().normalize(raw)

    def test_policy_validation_rejects_malformed_enumeration_scope(self):
        invalid = [{"families": ["affine", "affine"]}, {"families": ["unknown"]},
                   {"fields": [2, 2]}, {"fields": [4]}, {"fields": [True]},
                   {"coupling": ["lookup"]}, {"coupling": ["affine", "affine"]},
                   {"max_factors": 0}, {"scalar_limit": -1}, {"max_perm_degree": True},
                   {"max_group_orbits": 1.0}]
        for policy in invalid:
            raw = source()
            raw["policy"] = policy
            with self.subTest(policy=policy), self.assertRaises(ValueError):
                schema_module().normalize(raw)

    def test_accepts_empty_enabled_lists_and_prime_beyond_base_menu(self):
        raw = source()
        raw["policy"] = {"families": [], "fields": [11, "Q"], "coupling": [],
                         "max_perm_degree": 0, "max_group_orbits": 0, "scalar_limit": 0}
        result = schema_module().normalize(raw)
        self.assertEqual(result["policy"]["fields"], [11, "Q"])
        self.assertEqual(schema_module().normalize(result), result)

    def test_accepts_multi_sort_mixed_radix_tables_and_large_sort(self):
        raw = {"schema": "q106.spec/1", "sorts": [{"id": "a", "elements": [str(i) for i in range(65)]},
                                                   {"id": "b", "elements": ["x", "y"]}],
               "operations": [{"id": "f", "inputs": ["a", "b"], "output": "b", "table": [0, 1]*65}],
               "relations": []}
        self.assertEqual(len(schema_module().normalize(raw)["operations"][0]["table"]), 130)

    def test_json_reader_rejects_decimal_nonfinite_and_duplicate_keys(self):
        invalid = ["{\"schema\":\"q106.spec/1\",\"schema\":\"q106.spec/1\"}",
                   "{\"number\": 1.0}", "{\"number\": 1e0}", "{\"number\": NaN}", "{\"number\": Infinity}"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"source.json"
            for text in invalid:
                path.write_text(text, encoding="utf-8")
                with self.subTest(text=text), self.assertRaises(ValueError):
                    schema_module().read_json(path)

    def test_json_reader_returns_normalized_source(self):
        import json
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"source.json"
            path.write_text(json.dumps(source()), encoding="utf-8")
            self.assertEqual(schema_module().read_json(path), schema_module().normalize(source()))


if __name__ == "__main__":
    unittest.main()
