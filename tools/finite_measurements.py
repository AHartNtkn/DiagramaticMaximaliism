#!/usr/bin/env python3
"""Construct and check incidence diagrams from finite operation tables. Python 3.8+, standard library only.

Elements are integers 0..size-1. Algebra JSON has the form
{"size":2,"operations":[{"name":"plus","arity":2,"table":[0,1,1,0]},
{"name":"zero","arity":0,"table":[0]}]}.
Tables list outputs in lexicographic input order; a nullary table has one entry.
Vocabulary JSON is a list such as
[{"name":"sum","arity":3,"tuples":[[0,0,0],[0,1,1],[1,0,1],[1,1,0]]}].
Labels are JSON lists indexed by the diagram's ordered marks.

Commands (all results are JSON on stdout):
  python3 tools/finite_measurements.py hom MODEL.json SYSTEM.json
  python3 tools/finite_measurements.py relations MODEL.json K
  python3 tools/finite_measurements.py diagram MODEL.json SYSTEM.json VOCABULARY.json
  python3 tools/finite_measurements.py check MODEL.json SYSTEM.json VOCABULARY.json LABEL.json
  python3 tools/finite_measurements.py search MODEL.json K --max-power N
  python3 tools/finite_measurements.py search MODEL.json K --unbounded
  python3 tools/finite_measurements.py plane --q 2 --with-homs
  python3 tools/finite_measurements.py plane --k 100
  python3 tools/finite_measurements.py --self-test
  python3 tools/finite_measurements.py selftest

Search is exhaustive but can be extremely expensive. A bounded search without
a counterexample is INCONCLUSIVE. An unbounded search may never terminate.
This utility does not decide existence of a successful common arity bound.
"""
import argparse
import json
import sys
from itertools import combinations, count, product
from math import isqrt


def require(condition, message):
    if not condition:
        raise ValueError(message)


def integer(x, lower=0):
    return type(x) is int and x >= lower


class Algebra:
    def __init__(self, data):
        require(isinstance(data, dict), "algebra must be a JSON object")
        self.size = data.get("size")
        require(integer(self.size, 1), "size must be a positive integer")
        ops = data.get("operations")
        require(isinstance(ops, list), "operations must be a list")
        self.ops, self.rows = {}, {}
        for op in ops:
            require(isinstance(op, dict), "operation must be an object")
            name, arity, table = op.get("name"), op.get("arity"), op.get("table")
            require(isinstance(name, str) and name and name not in self.ops,
                    "operation names must be nonempty and distinct")
            require(integer(arity), "operation arity must be nonnegative")
            require(isinstance(table, list) and len(table) == self.size ** arity,
                    "operation table has the wrong length")
            require(all(integer(x) and x < self.size for x in table),
                    "operation table value is outside the universe")
            self.ops[name] = (arity, tuple(table))
            self.rows[name] = tuple(zip(product(range(self.size), repeat=arity), table))

    def apply(self, name, args):
        index = 0
        for x in args:
            index = index * self.size + x
        return self.ops[name][1][index]

    def json(self):
        return {"size": self.size, "operations": [
            {"name": n, "arity": a, "table": list(t)} for n, (a, t) in self.ops.items()]}


def homomorphisms(a, m):
    """Enumerate exactly all homomorphisms, assigning only algebra generators."""
    require({n: op[0] for n, op in a.ops.items()} ==
            {n: op[0] for n, op in m.ops.items()}, "algebra signatures differ")
    known, recipes, generators = set(), [], 0
    while len(known) < a.size:
        changed = True
        while changed:
            changed = False
            for name, rows in a.rows.items():
                for args, result in rows:
                    if result not in known and all(x in known for x in args):
                        known.add(result)
                        recipes.append((result, name, args))
                        changed = True
        if len(known) < a.size:
            x = next(x for x in range(a.size) if x not in known)
            known.add(x)
            recipes.append((x, None, (generators,)))
            generators += 1
    result = []
    for seeds in product(range(m.size), repeat=generators):
        h = [None] * a.size
        for x, name, args in recipes:
            h[x] = seeds[args[0]] if name is None else m.apply(name, [h[i] for i in args])
        if all(h[value] == m.apply(name, [h[i] for i in args])
               for name, rows in a.rows.items() for args, value in rows):
            result.append(tuple(h))
    return sorted(result)


def embeds(a, marks):
    """Positive-power membership, for marks returned by homomorphisms(a,m)."""
    return bool(marks) and len({tuple(f[x] for f in marks) for x in range(a.size)}) == a.size


def tuple_set(m, arity, rows):
    require(integer(arity, 1), "relation arity must be positive")
    require(isinstance(rows, (list, tuple, set, frozenset)), "tuples must be a sequence")
    require(all(isinstance(t, (list, tuple)) and len(t) == arity and
                all(integer(x) and x < m.size for x in t) for t in rows),
            "relation tuple has invalid length or value")
    return {tuple(t) for t in rows}


def compatible(m, arity, rows):
    r = tuple_set(m, arity, rows)
    return bool(r) and all(
        tuple(m.apply(name, [t[j] for t in ts]) for j in range(arity)) in r
        for name, (n, _) in m.ops.items() for ts in product(r, repeat=n))


def relations(m, k):
    require(integer(k, 1), "k must be positive")
    for arity in range(1, k + 1):
        universe = list(product(range(m.size), repeat=arity))
        for mask in range(1, 1 << len(universe)):
            r = [t for i, t in enumerate(universe) if mask >> i & 1]
            if compatible(m, arity, r):
                yield {"name": "R%d_%d" % (arity, mask), "arity": arity, "tuples": r}


def induced(m, tuples):
    require(isinstance(tuples, (list, tuple)) and tuples and
            isinstance(tuples[0], (list, tuple)), "subalgebra must be nonempty")
    arity = len(tuples[0])
    r = tuple_set(m, arity, tuples)
    require(len(r) == len(tuples) and compatible(m, arity, tuples),
            "tuples must be distinct and closed under all operations")
    tuples = [tuple(t) for t in tuples]
    index = {t: i for i, t in enumerate(tuples)}
    return Algebra({"size": len(tuples), "operations": [
        {"name": name, "arity": n, "table": [
            index[tuple(m.apply(name, [t[j] for t in ts]) for j in range(arity))]
            for ts in product(tuples, repeat=n)]} for name, (n, _) in m.ops.items()]})


def make_diagram(m, a, vocabulary):
    marks = homomorphisms(a, m)
    require(embeds(a, marks), "system does not embed in a positive power of the model")
    require(isinstance(vocabulary, list), "vocabulary must be a list")
    tables, names = [], set()
    for entry in vocabulary:
        require(isinstance(entry, dict), "relation must be an object")
        name, arity = entry.get("name"), entry.get("arity")
        require(isinstance(name, str) and name and name not in names,
                "relation names must be nonempty and distinct")
        names.add(name)
        r = tuple_set(m, arity, entry.get("tuples"))
        require(compatible(m, arity, r), "relation %s is empty or incompatible" % name)
        edges = [indices for indices in product(range(len(marks)), repeat=arity)
                 if all(tuple(marks[i][x] for i in indices) in r for x in range(a.size))]
        tables.append({"name": name, "arity": arity, "tuples": sorted(r), "incidences": edges})
    return {"model": m.json(), "system": a.json(), "marks": marks, "relations": tables}


def check_label(diagram, label):
    """Check a diagram produced by make_diagram; respecting a vocabulary alone
    does not assert that this vocabulary works for every finite system."""
    marks, size = diagram["marks"], diagram["model"]["size"]
    require(isinstance(label, (list, tuple)) and len(label) == len(marks) and
            all(integer(x) and x < size for x in label), "invalid label list")
    violation = None
    for relation in diagram["relations"]:
        allowed = {tuple(t) for t in relation["tuples"]}
        for edge in relation["incidences"]:
            values = tuple(label[i] for i in edge)
            if values not in allowed:
                violation = {"relation": relation["name"], "marks": edge, "values": values}
                break
        if violation is not None:
            break
    matches = [x for x in range(diagram["system"]["size"])
               if all(f[x] == value for f, value in zip(marks, label))]
    require(len(matches) <= 1, "diagram does not separate states")
    return {"respects_vocabulary": violation is None, "first_violation": violation,
            "attainable": bool(matches), "decoded_state": matches[0] if matches else None}


def local_tests(a, marks, k):
    require(integer(k, 1), "k must be positive")
    # Smaller sets extend to a set of this size, so this single size suffices.
    return [(indices, {tuple(marks[i][x] for i in indices) for x in range(a.size)})
            for indices in combinations(range(len(marks)), min(k, len(marks)))]


def local(a, marks, label, k):
    return all(tuple(label[i] for i in indices) in values
               for indices, values in local_tests(a, marks, k))


def search(m, k, max_power=1):
    require(integer(k, 1), "k must be positive")
    require(max_power is None or integer(max_power, 1), "max_power must be positive or None")
    checked = 0
    for n in count(1):
        if max_power is not None and n > max_power:
            return {"status": "inconclusive", "k": k,
                    "searched_max_power": max_power, "checked_systems": checked}
        for relation in relations_of_arity(m, n):
            a = induced(m, relation)
            marks = homomorphisms(a, m)
            checked += 1
            if len(marks) <= k:
                continue
            evaluations = {tuple(f[x] for f in marks) for x in range(a.size)}
            tests = local_tests(a, marks, k)
            for label in product(range(m.size), repeat=len(marks)):
                if label not in evaluations and all(
                        tuple(label[i] for i in indices) in values for indices, values in tests):
                    return {"status": "counterexample", "k": k, "power": n,
                            "checked_systems": checked, "model": m.json(),
                            "system": a.json(), "embedding": relation,
                            "marks": marks, "label": label}


def relations_of_arity(m, arity):
    universe = list(product(range(m.size), repeat=arity))
    for mask in range(1, 1 << len(universe)):
        r = [t for i, t in enumerate(universe) if mask >> i & 1]
        if compatible(m, arity, r):
            yield r


def prime(q):
    return integer(q, 2) and all(q % d for d in range(2, isqrt(q) + 1))


def plane(q):
    """Explicit finite obstruction for 0,a,b with aa=b and other products 0."""
    require(prime(q), "q must be prime")
    points = [(1, x, y) for x in range(q) for y in range(q)]
    points += [(0, 1, x) for x in range(q)] + [(0, 0, 1)]
    lines = [{i for i, p in enumerate(points) if sum(x*y for x, y in zip(p, v)) % q == 0}
             for v in points]
    n = len(points)
    x = [tuple(1 if j == n or j in line else 0 for j in range(n + 1)) for line in lines]
    y = [tuple(2 if j == n or j in line else 0 for j in range(n + 1)) for line in lines]
    d = [tuple(2 if j == n or j == i else 0 for j in range(n + 1)) for i in range(n)]
    embedding = x + y + d + [(0,) * (n + 1)]
    m = Algebra({"size": 3, "operations": [
        {"name": "multiply", "arity": 2, "table": [0, 0, 0, 0, 2, 0, 0, 0, 0]}]})
    return {"model": m.json(), "system": induced(m, embedding).json(),
            "q": q, "points": n, "embedding": embedding, "point_states": list(range(2*n, 3*n)),
            "label_passes_through_arity": n - 1,
            "label_rule": "2 if every point_state has reading 2; otherwise 0"}


def plane_label(marks, point_states):
    return [2 if all(f[x] == 2 for x in point_states) else 0 for f in marks]


def selftest():
    # Catch omitted operations/constants, wrong local tests, and false search success.
    def rejects(thunk):
        try:
            thunk()
        except ValueError:
            return
        raise AssertionError("invalid input was accepted")

    empty = lambda n: Algebra({"size": n, "operations": []})
    bool_m, bool_a = empty(2), empty(3)
    meet = {"name": "meet", "arity": 3,
            "tuples": [[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 1]]}
    neg = {"name": "complement", "arity": 2, "tuples": [[0, 1], [1, 0]]}
    zero = {"name": "zero", "arity": 1, "tuples": [[0]]}
    one = {"name": "one", "arity": 1, "tuples": [[1]]}
    h = homomorphisms(bool_a, bool_m)
    assert len(h) == 8 and embeds(bool_a, h)
    majority = [int(sum(f) >= 2) for f in h]
    assert local(bool_a, h, majority, 2) and not local(bool_a, h, majority, 3)
    d = make_diagram(bool_m, bool_a, [meet, neg, zero, one])
    assert not check_label(d, majority)["respects_vocabulary"]
    for a in range(3):
        r = check_label(d, [f[a] for f in h])
        assert r["respects_vocabulary"] and r["decoded_state"] == a
    assert {c for c in product(range(2), repeat=8) if check_label(d, c)["respects_vocabulary"]} == {
        tuple(f[a] for f in h) for a in range(3)}
    small = list(relations(bool_m, 2))
    assert len(small) == 18
    r = check_label(make_diagram(bool_m, bool_a, small), majority)
    assert r["respects_vocabulary"] and not r["attainable"]

    f2 = Algebra({"size": 2, "operations": [
        {"name": "plus", "arity": 2, "table": [0, 1, 1, 0]},
        {"name": "zero", "arity": 0, "table": [0]}]})
    vector = induced(f2, list(product(range(2), repeat=2)))
    plus = {"name": "sum", "arity": 3,
            "tuples": [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]]}
    h2 = homomorphisms(vector, f2)
    bad2 = [int(any(f)) for f in h2]
    assert len(h2) == 4 and local(vector, h2, bad2, 2)
    assert not local(vector, h2, bad2, 3)
    d2 = make_diagram(f2, vector, [plus, zero])
    assert not check_label(d2, bad2)["respects_vocabulary"]
    for a in range(4):
        r = check_label(d2, [f[a] for f in h2])
        assert r["respects_vocabulary"] and r["decoded_state"] == a
    assert {c for c in product(range(2), repeat=4) if check_label(d2, c)["respects_vocabulary"]} == {
        tuple(f[a] for f in h2) for a in range(4)}
    assert len(list(relations(f2, 2))) == 7
    found = search(f2, 2, 2)
    assert found["status"] == "counterexample"
    assert found["power"] == 2 and found["system"]["size"] == 4
    assert search(f2, 3, 1)["status"] == "inconclusive"

    single = empty(1)
    assert homomorphisms(single, single) == [(0,)]
    assert check_label(make_diagram(single, single, []), [0])["decoded_state"] == 0
    cm = Algebra({"size": 2, "operations": [
        {"name": "c", "arity": 0, "table": [0]}]})
    ca = Algebra({"size": 1, "operations": [
        {"name": "c", "arity": 0, "table": [0]}]})
    assert homomorphisms(ca, cm) == [(0,)]
    assert not compatible(cm, 1, [(1,)])
    separated_constants = Algebra({"size": 2, "operations": [
        {"name": "c", "arity": 0, "table": [0]},
        {"name": "d", "arity": 0, "table": [1]}]})
    collapsed_constants = Algebra({"size": 1, "operations": [
        {"name": "c", "arity": 0, "table": [0]},
        {"name": "d", "arity": 0, "table": [0]}]})
    assert homomorphisms(collapsed_constants, separated_constants) == []
    assert not embeds(collapsed_constants, [])
    rejects(lambda: make_diagram(separated_constants, collapsed_constants, []))
    unary_m = Algebra({"size": 2, "operations": [{"name": "f", "arity": 1, "table": [0, 0]}]})
    unary_a = Algebra({"size": 2, "operations": [{"name": "f", "arity": 1, "table": [0, 1]}]})
    assert homomorphisms(unary_a, unary_m) == [(0, 0)]
    assert not embeds(unary_a, [(0, 0)])
    rejects(lambda: make_diagram(unary_m, unary_a, []))
    rejects(lambda: Algebra({"size": 0, "operations": []}))
    rejects(lambda: Algebra({"size": 2, "operations": [
        {"name": "f", "arity": 1, "table": [0]}]}))
    rejects(lambda: Algebra({"size": 2, "operations": [
        {"name": "f", "arity": 0, "table": [2]}]}))
    rejects(lambda: make_diagram(bool_m, bool_a, [
        {"name": "bad", "arity": 0, "tuples": [[]]}]))
    rejects(lambda: make_diagram(bool_m, bool_a, [
        {"name": "bad", "arity": 1, "tuples": []}]))
    rejects(lambda: check_label(d, [0]))
    rejects(lambda: check_label(d, [2] * 8))
    rejects(lambda: induced(bool_m, [()]))
    rejects(lambda: plane(4))

    p = plane(2)
    m3, a3 = Algebra(p["model"]), Algebra(p["system"])
    h3 = homomorphisms(a3, m3)
    ds = p["point_states"]
    ghost_label = plane_label(h3, ds)
    assert p["points"] == 7 and a3.size == 22 and len(h3) == 689
    for f, value in zip(h3, ghost_label):
        assert sum(f[a] != value for a in ds) <= 1
    assert all(tuple(ghost_label) != tuple(f[a] for f in h3) for a in range(22))
    for j in range(8):
        coordinate = tuple(a[j] for a in p["embedding"])
        assert ghost_label[h3.index(coordinate)] == (2 if j == 7 else 0)
    return {"status": "passed", "boolean_marks": 8, "binary_vector_marks": 4,
            "fano_states": 22, "fano_marks": 689,
            "fano_max_exceptions_per_mark": 1,
            "fano_label_passes_through_arity": 6}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test", action="store_true",
                        help="run the built-in verification suite")
    commands = parser.add_subparsers(dest="command")
    for name in ("hom", "relations", "diagram", "check", "search"):
        sub = commands.add_parser(name)
        sub.add_argument("model")
        if name in ("hom", "diagram", "check"):
            sub.add_argument("system")
        if name in ("diagram", "check"):
            sub.add_argument("vocabulary")
        if name == "check":
            sub.add_argument("label")
        if name in ("relations", "search"):
            sub.add_argument("k", type=int)
        if name == "search":
            bounds = sub.add_mutually_exclusive_group()
            bounds.add_argument("--max-power", type=int, default=1)
            bounds.add_argument("--unbounded", action="store_true")
    sub = commands.add_parser("plane")
    choose = sub.add_mutually_exclusive_group()
    choose.add_argument("--q", type=int)
    choose.add_argument("--k", type=int)
    sub.add_argument("--with-homs", action="store_true",
                     help="enumerate every mark; exponential in the number of plane lines")
    commands.add_parser("selftest")
    args = parser.parse_args(argv)
    if args.self_test:
        if args.command:
            parser.error("--self-test cannot be combined with a subcommand")
        return selftest()
    if not args.command:
        parser.error("choose a subcommand or --self-test")
    def read(path):
        with open(path, encoding="utf-8") as stream:
            return json.load(stream)
    if args.command == "selftest":
        return selftest()
    if args.command == "plane":
        q = args.q if args.q is not None else 2
        if args.k is not None:
            require(integer(args.k, 1), "k must be positive")
            q = next(p for p in count(2) if prime(p) and p*p + p + 1 > args.k)
        result = plane(q)
        if args.with_homs:
            result["marks"] = homomorphisms(Algebra(result["system"]), Algebra(result["model"]))
            result["label"] = plane_label(result["marks"], result["point_states"])
        return result
    m = Algebra(read(args.model))
    if args.command == "relations":
        return list(relations(m, args.k))
    if args.command == "search":
        return search(m, args.k, None if args.unbounded else args.max_power)
    a = Algebra(read(args.system))
    if args.command == "hom":
        marks = homomorphisms(a, m)
        return {"embeds_in_positive_power": embeds(a, marks), "marks": marks}
    diagram = make_diagram(m, a, read(args.vocabulary))
    return diagram if args.command == "diagram" else check_label(diagram, read(args.label))


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2))
    except KeyboardInterrupt:
        print(json.dumps({"status": "interrupted", "conclusion": "inconclusive"}), file=sys.stderr)
        sys.exit(130)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        sys.exit(2)
