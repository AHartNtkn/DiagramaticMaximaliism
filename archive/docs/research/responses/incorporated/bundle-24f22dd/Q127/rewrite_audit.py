"""Enumerate native contextual rewrites. Run with python rewrite_audit.py.

Every program has one X assumption, two X returns, and at most three bindings
over c: () -> X and f: X -> X. References use binder positions, so alpha
renaming is already accounted for. Each rewrite also updates affected uses.

The bound is exact for these programs. Delete dead bindings, then identify
eligible duplicates in dependency order. An earlier duplicate already has
all required arguments, so the later one can move left across intervening
bindings and merge. These moves do not increase the binding count. Equal
reduced records differ only by a schedule of the same live invocations;
moving each next required invocation left can cross only independent ones.
Thus equal records within the bound have a rewrite chain within the bound.
"""

from itertools import combinations, product
import json
from pathlib import Path

from geometry import Compiler
from native_oracle import native_key


SIGNATURE = {"c": ([], "X"), "f": (["X"], "X")}
EXPECTED_CLASSES = {(): 45, ("c",): 42, ("f",): 40, ("c", "f"): 37}


def programs(bindings=()):
    available = range(1 + len(bindings))
    for outputs in product(available, repeat=2):
        yield bindings, outputs
    if len(bindings) < 3:
        for call in [("c", ())] + [("f", (ref,)) for ref in available]:
            yield from programs(bindings + (call,))


def reindex(bindings, outputs, rename):
    return (tuple((f, tuple(map(rename, args))) for f, args in bindings),
            tuple(map(rename, outputs)))


def native_rewrites(program, mergeable):
    bindings, outputs = program
    for i, (f, args) in enumerate(bindings):
        ref = i + 1
        if i + 1 < len(bindings) and ref not in bindings[i + 1][1]:
            swapped = bindings[:i] + (bindings[i + 1], bindings[i]) + bindings[i + 2:]
            def swap(r):
                if r == ref:
                    return ref + 1
                if r == ref + 1:
                    return ref
                return r
            yield "exchange", reindex(swapped, outputs, swap)

        removed = bindings[:i] + bindings[i + 1:]
        if ref not in outputs and all(ref not in later for _, later in bindings[i + 1:]):
            yield "delete", reindex(removed, outputs, lambda r: r - (r > ref))
        if i > 0 and f in mergeable and bindings[i - 1] == (f, args):
            # The previous result has index ref - 1; redirect ref to that same index.
            yield "merge", reindex(removed, outputs, lambda r: r - (r >= ref))


def components(universe, mergeable):
    numbers = {program: i for i, program in enumerate(universe)}
    parent = list(range(len(universe)))
    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    edges = {name: set() for name in ("exchange", "delete", "merge")}
    for i, program in enumerate(universe):
        for name, other in native_rewrites(program, mergeable):
            j = numbers[other]
            if i != j:
                edges[name].add((min(i, j), max(i, j)))
                parent[root(i)] = root(j)
    return [root(i) for i in range(len(universe))], {k: len(v) for k, v in edges.items()}


def partition(keys):
    """Assign a class the index of its first member in the common enumeration."""
    first = {}
    return [first.setdefault(key, i) for i, key in enumerate(keys)]


def native_program(inputs, bindings, outputs):
    return {"inputs": ["X"] * inputs, "bindings": bindings, "outputs": outputs}


def duplicate_equation(f):
    arity = len(SIGNATURE[f][0])
    call = (f, tuple(range(arity)))
    return {"left": native_program(arity, (call,), (arity, arity)),
            "right": native_program(arity, (call, call), (arity, arity + 1))}


def audit():
    universe = tuple(programs())
    if len(universe) != len(set(universe)) or len(universe) != 447:
        raise AssertionError("Incorrect program enumeration")
    reports = []
    for size in range(len(SIGNATURE) + 1):
        for selected in combinations(SIGNATURE, size):
            labels, edges = components(universe, selected)
            rewrites = partition(labels)
            compiler = Compiler({"signature": SIGNATURE,
                                 "equations": [duplicate_equation(f) for f in selected]})
            if compiler.mergeable != frozenset(selected):
                raise AssertionError(("Incorrect inferred policy", selected))
            records = [native_program(1, bindings, outputs) for bindings, outputs in universe]
            observer = partition(native_key(SIGNATURE, d, selected) for d in records)
            pictures = partition(compiler.key(compiler.depict(d)) for d in records)
            count = len(set(rewrites))
            if rewrites != observer or rewrites != pictures or count != EXPECTED_CLASSES[selected]:
                raise AssertionError(("Partition mismatch", selected))
            reports.append({"mergeable": list(selected), "classes": count,
                            "nontrivial_undirected_edges_by_rule": edges,
                            "native_observer_partition_matches": True,
                            "graphic_partition_matches": True})
    return {"signature": SIGNATURE, "input_types": ["X"], "output_types": ["X", "X"],
            "max_bindings": 3, "programs": len(universe),
            "unordered_distinct_program_pairs_per_policy": len(universe) * (len(universe) - 1) // 2,
            "policies": reports}


if __name__ == "__main__":
    result = audit()
    result["result"] = "PASS"
    text = json.dumps(result, indent=2) + "\n"
    Path(__file__).with_name("rewrite_verification.json").write_text(text)
    print(text, end="")
