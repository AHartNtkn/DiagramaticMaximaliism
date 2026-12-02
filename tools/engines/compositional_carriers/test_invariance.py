"""Ambient basis changes must not change abstract frontier profiles."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import sys
import unittest

# The executable package also supports direct execution from its own directory.
if __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine


def source(sizes, operations, relations=(), **policy):
    defaults = {"fields": ["Q"], "max_factors": 1, "scalar_limit": 0,
                "max_perm_degree": 4, "max_group_orbits": 1}
    defaults.update(policy)
    return {"schema": "q106.spec/1",
            "sorts": [{"id": sid, "elements": [sid+str(i) for i in range(n)]} for sid, n in sizes],
            "operations": list(operations), "relations": list(relations), "policy": defaults}


def cycle(sort, n):
    return {"id": "cycle-"+sort, "inputs": [sort], "output": sort, "table": [(a+1) % n for a in range(n)]}


def group(sort, n):
    return {"id": "product-"+sort, "inputs": [sort, sort], "output": sort,
            "table": [(a+b) % n for a in range(n) for b in range(n)]}


def reindex(raw, sort, new_to_old):
    result = deepcopy(raw)
    sizes = {s["id"]: len(s["elements"]) for s in raw["sorts"]}
    old_to_new = {a: i for i, a in enumerate(new_to_old)}
    for record in result["sorts"]:
        if record["id"] == sort:
            old = record["elements"][:]
            record["elements"] = [old[a] for a in new_to_old]
    for category in ("operations", "relations"):
        for old, new in zip(raw[category], result[category]):
            table = []
            for args in product(*(range(sizes[s]) for s in old["inputs"])):
                address = 0
                for sid, a in zip(old["inputs"], args):
                    address = address*sizes[sid]+(new_to_old[a] if sid == sort else a)
                value = old["table"][address]
                table.append(old_to_new[value] if category == "operations" and old["output"] == sort else value)
            new["table"] = table
    return result


def profiles(raw):
    certificate = engine.compile_spec(raw)
    return {(tuple(certificate["candidates"][i]["cost"]), tuple(certificate["candidates"][i]["grammar"]))
            for i in certificate["frontier"]}


class InvarianceTests(unittest.TestCase):
    def test_affine_features_do_not_use_arbitrary_permutation_port_numbers(self):
        raw = source([("G", 4), ("T", 2)], [group("G", 4),
            {"id": "parity", "inputs": ["G"], "output": "T", "table": [0, 1, 0, 1]}],
            families=["permutation", "affine"], coupling=["affine"])
        self.assertEqual(profiles(raw), profiles(reindex(raw, "G", [0, 1, 3, 2])))

    def test_cross_sort_equality_does_not_identify_independent_affine_bases(self):
        raw = source([("A", 3), ("B", 3)], [cycle("A", 3), cycle("B", 3)],
            [{"id": "correspondence", "inputs": ["A", "B"],
              "table": [int(a == b) for a in range(3) for b in range(3)]}],
            families=["affine"], coupling=[])
        self.assertEqual(profiles(raw), profiles(reindex(raw, "B", [0, 2, 1])))

    def test_direct_permutation_requires_a_coordinate_lattice(self):
        raw = source([("G", 2), ("T", 3)], [group("G", 2),
            {"id": "action", "inputs": ["G", "T"], "output": "T", "table": [0, 1, 2, 0, 2, 1]}],
            families=["permutation", "affine"], coupling=["permute"], max_perm_degree=2)
        self.assertEqual(profiles(raw), profiles(reindex(raw, "T", [1, 0, 2])))

    def test_cross_sort_projection_uses_explicit_affine_morphism_support(self):
        raw = source([("A", 3), ("B", 3)], [cycle("A", 3), cycle("B", 3),
            {"id": "identification", "inputs": ["A"], "output": "B", "table": [0, 1, 2]}],
            families=["affine"], coupling=["affine"])
        self.assertEqual(profiles(raw), profiles(reindex(raw, "B", [0, 2, 1])))

    def test_simplex_actions_do_not_silently_identify_distinct_target_sorts(self):
        raw = source([("G", 3), ("T", 3), ("U", 3)], [group("G", 3),
            {"id": "translated", "inputs": ["G", "T"], "output": "U",
             "table": [(a+b) % 3 for a in range(3) for b in range(3)]}],
            families=["permutation", "affine"], coupling=["simplex"], max_perm_degree=3)
        self.assertEqual(profiles(raw), profiles(reindex(raw, "U", [1, 0, 2])))

    def test_matrix_actions_do_not_silently_identify_distinct_target_sorts(self):
        raw = source([("G", 2), ("T", 2), ("U", 2)], [group("G", 2),
            {"id": "reflected", "inputs": ["G", "T"], "output": "U", "table": [0, 1, 1, 0]}],
            families=["orthogonal", "affine"], coupling=["matrix_action"], max_perm_degree=2)
        self.assertEqual(profiles(raw), profiles(reindex(raw, "U", [1, 0])))

    def test_simplex_action_on_its_output_sort_remains_available(self):
        raw = source([("G", 3), ("T", 3)], [group("G", 3),
            {"id": "action", "inputs": ["G", "T"], "output": "T",
             "table": [(a+b) % 3 for a in range(3) for b in range(3)]}],
            families=["permutation", "affine"], coupling=["simplex"], max_perm_degree=3)
        before = profiles(raw)
        self.assertTrue(any(cost[2] == -1 and "coupling:simplex" in grammar for cost, grammar in before))
        self.assertEqual(before, profiles(reindex(raw, "T", [1, 0, 2])))


if __name__ == "__main__":
    unittest.main()
