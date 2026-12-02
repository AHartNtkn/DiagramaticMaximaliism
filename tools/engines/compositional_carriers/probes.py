"""Opaque exact fixtures and an independent isomorphism transport.

The construction functions name mathematical examples for a human reader.
The returned specifications expose only fresh identifiers and finite tables.
No discovery module is imported here.
"""
from copy import deepcopy
from itertools import permutations, product
import json
from pathlib import Path
import random
import string


class Builder:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.used = set()
        self.values = {}
        self.indices = {}
        self.spec = {"schema": "q106.spec/1", "sorts": [],
                     "operations": [], "relations": [], "policy": {}}

    def fresh(self):
        while True:
            name = "".join(self.rng.choice(string.ascii_lowercase) for _ in range(12))
            if name not in self.used:
                self.used.add(name)
                return name

    def sort(self, values):
        values = tuple(values)
        name = self.fresh()
        self.values[name] = values
        self.indices[name] = {value: i for i, value in enumerate(values)}
        self.spec["sorts"].append({"id": name,
                                   "elements": [self.fresh() for _ in values]})
        return name

    def operation(self, inputs, output, function):
        table = [self.indices[output][function(*args)]
                 for args in product(*(self.values[s] for s in inputs))]
        self.spec["operations"].append({"id": self.fresh(), "inputs": list(inputs),
                                         "output": output, "table": table})

    def relation(self, inputs, predicate):
        table = [int(bool(predicate(*args)))
                 for args in product(*(self.values[s] for s in inputs))]
        self.spec["relations"].append({"id": self.fresh(), "inputs": list(inputs),
                                        "table": table})

    def finish(self, **policy):
        self.spec["policy"] = {
            "families": ["boolean", "birkhoff", "chain", "affine",
                         "permutation", "orthogonal", "projective"],
            "fields": ["Q"], "max_factors": 1, "scalar_limit": 3,
            "max_perm_degree": 3, "max_group_orbits": 1,
            "coupling": ["affine", "lattice", "permute", "simplex",
                         "matrix_action", "projective"]}
        self.spec["policy"].update(policy)
        return deepcopy(self.spec)


def compose(left, right):
    return tuple(left[right[i]] for i in range(len(left)))


def inverse(permutation):
    result = [0] * len(permutation)
    for source, target in enumerate(permutation):
        result[target] = source
    return tuple(result)


def heterogeneous_product(m=1, seed=10601):
    """Boolean m-cube times S3; m=3 has 48 elements."""
    b = Builder(seed)
    group = tuple(permutations(range(3)))
    identity = tuple(range(3))
    s = b.sort(product(range(1 << m), group))
    b.operation([s, s], s, lambda x, y: (x[0] & y[0], x[1]))
    b.operation([s, s], s, lambda x, y: (x[0] | y[0], x[1]))
    b.operation([s, s], s, lambda x, y: (x[0], compose(x[1], y[1])))
    b.operation([s], s, lambda x: (x[0], inverse(x[1])))
    b.operation([s], s, lambda x: (x[0], identity))
    b.operation([s], s, lambda x: (0, x[1]))
    return b.finish(max_factors=2)


def symmetry_on_boolean(seed=10602):
    b = Builder(seed)
    g = b.sort(permutations(range(3)))
    x = b.sort(range(8))
    b.operation([g, g], g, compose)
    b.operation([g], g, inverse)
    b.operation([x, x], x, lambda a, c: a & c)
    b.operation([x, x], x, lambda a, c: a | c)
    b.operation([g, x], x,
                lambda p, a: sum(((a >> i) & 1) << p[i] for i in range(3)))
    return b.finish()


def greedy_cycle(seed=10603):
    b = Builder(seed)
    g = b.sort(range(3))
    x = b.sort(range(3))
    b.operation([g, g], g, lambda a, c: (a + c) % 3)
    b.operation([g], g, lambda a: (-a) % 3)
    b.operation([g, x], x, lambda a, c: (a + c) % 3)
    return b.finish(families=["permutation", "affine"], fields=["Q"],
                    max_factors=1, scalar_limit=3, max_perm_degree=3,
                    max_group_orbits=1)


def relational_failure(seed=10604):
    b = Builder(seed)
    s = b.sort(range(3))
    b.operation([s, s], s, min)
    b.operation([s, s], s, max)
    b.relation([s], lambda a: a in (0, 2))
    return b.finish(max_factors=2)


def determinant3(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


def fano_incidence(seed=10606):
    b = Builder(seed)
    points = [p for p in product(range(2), repeat=3) if any(p)]
    s = b.sort(points)
    # These two collineations generate a primitive action, preventing a
    # relation-only seven-point example from enumerating all 877 partitions.
    b.operation([s], s, lambda p: (p[1], p[2], p[0]))
    b.operation([s], s, lambda p: (p[0] ^ p[1], p[1], p[2]))
    b.relation([s, s, s], lambda a, c, d: determinant3(a, c, d) % 2 == 0)
    return b.finish(families=["projective"], fields=[2], max_factors=1,
                    scalar_limit=0, max_perm_degree=0, max_group_orbits=0,
                    coupling=["projective"])


def affine_field_control(seed=10607):
    """An F3 affine cross-map and a provably nonaffine square map."""
    b = Builder(seed)
    x = b.sort(range(3))
    y = b.sort(range(3))
    for s in (x, y):
        b.operation([s, s], s, lambda a, c: (a + c) % 3)
        b.operation([s], s, lambda a: (-a) % 3)
    b.operation([x], y, lambda a: (2 * a + 1) % 3)
    b.operation([x], y, lambda a: a * a % 3)
    return b.finish(families=["affine"], fields=[3], max_factors=1,
                    scalar_limit=0, max_perm_degree=0, max_group_orbits=0,
                    coupling=["affine"])


def singleton_control(seed=10608):
    b = Builder(seed)
    s = b.sort([0])
    b.operation([], s, lambda: 0)
    b.operation([s], s, lambda a: a)
    b.operation([s, s], s, lambda a, c: 0)
    b.relation([s], lambda a: False)
    return b.finish(families=[], fields=[], max_factors=1,
                    scalar_limit=0, max_perm_degree=0, max_group_orbits=0,
                    coupling=[])


def all_probes():
    return {
        "heterogeneous_product12": heterogeneous_product(1),
        "symmetry_on_boolean": symmetry_on_boolean(),
        "greedy_cycle": greedy_cycle(),
        "relational_failure": relational_failure(),
        "heterogeneous_product48": heterogeneous_product(3, 10605),
        "fano_incidence": fano_incidence(),
        "affine_field_control": affine_field_control(),
        "singleton_control": singleton_control(),
    }


def rename_spec(spec, seed):
    """Independently transport every table along random sort bijections.

    Element order, identifiers, sort order, operation order and relation order
    all change. The function does not inspect operation semantics or import
    discovery code.
    """
    rng = random.Random(seed)
    used = set()

    def fresh():
        while True:
            candidate = "".join(rng.choice(string.ascii_lowercase) for _ in range(14))
            if candidate not in used:
                used.add(candidate)
                return candidate

    names = {s["id"]: fresh() for s in spec["sorts"]}
    orders, reverse, sizes = {}, {}, {}
    sorts = []
    for s in spec["sorts"]:
        sid = s["id"]
        n = len(s["elements"])
        order = list(range(n))
        rng.shuffle(order)
        orders[sid] = order
        reverse[sid] = {old: new for new, old in enumerate(order)}
        sizes[sid] = n
        sorts.append({"id": names[sid], "elements": [fresh() for _ in range(n)]})
    rng.shuffle(sorts)

    def transported(table, inputs, output=None):
        result = []
        for new_tuple in product(*(range(sizes[s]) for s in inputs)):
            address = 0
            for sid, new_index in zip(inputs, new_tuple):
                address = address * sizes[sid] + orders[sid][new_index]
            value = table[address]
            result.append(value if output is None else reverse[output][value])
        return result

    operations = []
    for op in spec["operations"]:
        operations.append({"id": fresh(), "inputs": [names[s] for s in op["inputs"]],
                           "output": names[op["output"]],
                           "table": transported(op["table"], op["inputs"], op["output"])})
    rng.shuffle(operations)
    relations = []
    for relation in spec["relations"]:
        relations.append({"id": fresh(), "inputs": [names[s] for s in relation["inputs"]],
                          "table": transported(relation["table"], relation["inputs"])})
    rng.shuffle(relations)
    return {"schema": spec["schema"], "sorts": sorts, "operations": operations,
            "relations": relations, "policy": deepcopy(spec.get("policy", {}))}


def write_inputs(directory):
    destination = Path(directory)
    destination.mkdir(parents=True, exist_ok=True)
    for name, spec in all_probes().items():
        (destination / (name + ".json")).write_text(
            json.dumps(spec, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Write the opaque Q106 input probes.")
    parser.add_argument("directory", nargs="?", default="probes")
    write_inputs(parser.parse_args().directory)
