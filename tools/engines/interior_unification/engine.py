#!/usr/bin/env python3
"""Finite sorted lifting, incidence, normalization, and transport generator."""
import argparse
from collections import deque
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import sys

LIMIT = 200000
ROOT_FIELDS = {"version", "title", "structures", "arrows", "compositions", "identities",
               "axioms", "normalizers", "profiles", "tasks", "polarities", "transports", "transport_compositions", "quotients"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required=(), optional=()):
    need(type(value) is dict and set(required) <= set(value) <= set(required) | set(optional), "invalid fields")
    return value


def sequence(value):
    need(type(value) is list, "expected array")
    return value


def integer(value, lo=None, hi=None):
    need(type(value) is int and value.bit_length() <= 1024, "expected bounded integer")
    need((lo is None or value >= lo) and (hi is None or value < hi), "integer out of range")
    return value


def identifier(value):
    need(type(value) is str and bool(value), "invalid identifier")
    return value


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        need(k not in result, "duplicate JSON key")
        result[k] = v
    return result


def forbidden_number(value):
    raise ValueError("noninteger JSON number")


def read_json(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                       parse_float=forbidden_number, parse_constant=forbidden_number)
    def inspect(x):
        need(type(x) is not bool, "JSON boolean forbidden")
        if type(x) is int:
            integer(x)
        if type(x) is list:
            for y in x:
                inspect(y)
        if type(x) is dict:
            for y in x.values():
                inspect(y)
    inspect(value)
    return value


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def rational(x):
    if type(x) is int:
        return Fraction(integer(x))
    fields(x, ["q"])
    q = sequence(x["q"])
    need(len(q) == 2, "rational arity")
    return Fraction(integer(q[0]), integer(q[1], 1))


def encode(x):
    integer(x.numerator)
    integer(x.denominator, 1)
    return x.numerator if x.denominator == 1 else {"q": [x.numerator, x.denominator]}


def element(x, size):
    need(type(x) in (int, Fraction) and x.denominator == 1 and 0 <= x < size, "ill-typed element")
    return int(x)


def index_set(xs, size):
    sequence(xs)
    for x in xs:
        integer(x, 0, size)
    need(xs == sorted(set(xs)), "index set must be strictly increasing")
    return xs


def indexed(xs):
    result = {}
    for x in sequence(xs):
        need(type(x) is dict and "id" in x, "missing id")
        name = identifier(x["id"])
        need(name not in result, "duplicate id")
        result[name] = x
    return result


def combinations(domains):
    count = 1
    for d in domains:
        count *= len(d)
    need(count <= LIMIT, "finite enumeration limit exceeded")
    return itertools.product(*domains)


class Kernel:
    def __init__(self, data):
        fields(data, ["version"], ROOT_FIELDS - {"version"})
        need(data["version"] == "q98-finite-1", "unsupported input version")
        if "title" in data:
            need(type(data["title"]) is str, "invalid title")
        self.data, self.structures, self.arrows, self.matrices, self.task_results = data, {}, {}, {}, {}
        self.collections = {k: indexed(data.get(k, [])) for k in ROOT_FIELDS - {"version", "title", "identities"}}
        sequence(data.get("identities", []))
        self.load_structures()
        self.load_arrows()

    def load_structures(self):
        for name, raw in self.collections["structures"].items():
            fields(raw, ["id", "sorts", "ops", "rels"])
            need(type(raw["sorts"]) is dict and raw["sorts"], "nonempty sorts required")
            sizes = {identifier(s): integer(n, 1, LIMIT+1) for s, n in raw["sorts"].items()}
            ops, rels = {}, {}
            for symbol, item in indexed(raw["ops"]).items():
                fields(item, ["id", "in", "out", "table"])
                ins = sequence(item["in"])
                need(all(s in sizes for s in ins) and item["out"] in sizes, "unknown operation sort")
                domain = set(combinations([range(sizes[s]) for s in ins]))
                table = {}
                for row in sequence(item["table"]):
                    sequence(row)
                    need(len(row) == len(ins)+1, "operation row arity")
                    args = tuple(integer(a, 0, sizes[s]) for a, s in zip(row[:-1], ins))
                    need(args not in table, "duplicate operation arguments")
                    table[args] = integer(row[-1], 0, sizes[item["out"]])
                need(set(table) == domain, "operation is not total")
                ops[symbol] = (ins, item["out"], table)
            for symbol, item in indexed(raw["rels"]).items():
                fields(item, ["id", "sorts", "tuples"])
                ins = sequence(item["sorts"])
                need(all(s in sizes for s in ins), "unknown relation sort")
                tuples = set()
                for row in sequence(item["tuples"]):
                    sequence(row)
                    need(len(row) == len(ins), "relation tuple arity")
                    args = tuple(integer(a, 0, sizes[s]) for a, s in zip(row, ins))
                    need(args not in tuples, "duplicate relation tuple")
                    tuples.add(args)
                rels[symbol] = (ins, tuples)
            self.structures[name] = (sizes, ops, rels)

    def compatible(self, a, b):
        need(a in self.structures and b in self.structures, "unknown structure")
        sa, oa, ra = self.structures[a]
        sb, ob, rb = self.structures[b]
        need(set(sa) == set(sb) and {k: v[:2] for k, v in oa.items()} == {k: v[:2] for k, v in ob.items()}
             and {k: v[0] for k, v in ra.items()} == {k: v[0] for k, v in rb.items()}, "signature mismatch")

    def typed_map(self, mapping, source, target):
        sa, sb = self.structures[source][0], self.structures[target][0]
        need(type(mapping) is dict and set(mapping) == set(sa), "map sort mismatch")
        for s in sa:
            need(type(mapping[s]) is list and len(mapping[s]) == sa[s], "map size mismatch")
            for y in mapping[s]:
                integer(y, 0, sb[s])

    def variables(self, specs):
        names, domains = [], []
        for spec in sequence(specs):
            fields(spec, ["name"], ["domain", "structure", "sort"])
            name = identifier(spec["name"])
            need(name not in names, "duplicate variable")
            if "domain" in spec:
                need(set(spec) == {"name", "domain"}, "mixed variable domain")
                values = [rational(x) for x in sequence(spec["domain"])]
                need(values and len(values) == len(set(values)), "empty or duplicate variable values")
            else:
                need(set(spec) == {"name", "structure", "sort"} and spec["structure"] in self.structures, "unknown variable structure")
                sizes = self.structures[spec["structure"]][0]
                need(spec["sort"] in sizes, "unknown variable sort")
                values = list(map(Fraction, range(sizes[spec["sort"]])))
            names.append(name)
            domains.append(values)
        combinations(domains)
        return names, domains

    def expression(self, e, names, feasible=False, depth=0):
        need(depth <= 128, "expression depth exceeded")
        if type(e) in (int, dict):
            n = rational(e)
            return "n", lambda env, n=n: n
        need(type(e) is list and e and type(e[0]) is str, "invalid expression")
        code, args = e[0], e[1:]
        if code == "var":
            need(len(args) == 1 and args[0] in names, "unknown variable")
            return "n", lambda env: env[args[0]]
        if code == "feasible":
            need(feasible and len(args) == 1 and args[0] in self.task_results, "unavailable task observation")
            n = Fraction(int(self.task_results[args[0]]["solution_count"] > 0))
            return "n", lambda env: n
        if code in ("op", "rel"):
            need(len(args) == 3 and args[0] in self.structures and type(args[2]) is list, "invalid symbol application")
            sizes, ops, rels = self.structures[args[0]]
            catalog = ops if code == "op" else rels
            need(args[1] in catalog, "unknown symbol")
            symbol = catalog[args[1]]
            sorts = symbol[0]
            need(len(sorts) == len(args[2]), "symbol arity")
            children = [self.expression(x, names, feasible, depth+1) for x in args[2]]
            need(all(t == "n" for t, _ in children), "non-numeric symbol argument")
            def apply(env):
                values = tuple(element(f(env), sizes[s]) for (_, f), s in zip(children, sorts))
                return Fraction(symbol[2][values]) if code == "op" else values in symbol[1]
            return ("n" if code == "op" else "b"), apply
        if code == "map":
            need(len(args) == 3 and args[0] in self.arrows, "unknown map")
            a = self.arrows[args[0]]
            need(args[1] in a["map"], "unknown map sort")
            typ, term = self.expression(args[2], names, feasible, depth+1)
            need(typ == "n", "non-numeric map argument")
            return "n", lambda env: Fraction(a["map"][args[1]][element(term(env), len(a["map"][args[1]]))])
        arities = {"neg": 1, "sub": 2, "div": 2, "mod": 2, "eq": 2, "lt": 2, "le": 2, "not": 1, "implies": 2}
        need(code in set(arities) | {"add", "mul", "and", "or"}, "unknown expression opcode")
        need(code not in arities or len(args) == arities[code], "expression arity")
        children = [self.expression(x, names, feasible, depth+1) for x in args]
        boolean = code in ("and", "or", "not", "implies")
        need(all(t == ("b" if boolean else "n") for t, _ in children), "scalar/predicate type mismatch")
        def calculate(env):
            values = [f(env) for _, f in children]
            if code == "add": return sum(values, Fraction(0))
            if code == "mul":
                result = Fraction(1)
                for x in values: result *= x
                return result
            if code == "neg": return -values[0]
            if code == "sub": return values[0] - values[1]
            if code == "div":
                need(values[1] != 0, "zero division")
                return values[0] / values[1]
            if code == "mod":
                need(all(x.denominator == 1 for x in values) and values[1] > 0, "invalid modulus")
                return Fraction(values[0].numerator % values[1].numerator)
            if code == "eq": return values[0] == values[1]
            if code == "lt": return values[0] < values[1]
            if code == "le": return values[0] <= values[1]
            if code == "and": return all(values)
            if code == "or": return any(values)
            if code == "not": return not values[0]
            return not values[0] or values[1]
        return ("b" if boolean or code in ("eq", "lt", "le") else "n"), calculate

    def hom_tests(self, source, target, injective=0, reflect=0, over=None):
        self.compatible(source, target)
        sizes, ops, rels = self.structures[source]
        tests = []
        def variable(s, x): return ["var", s+":"+str(x)]
        def add(name, p): tests.append({"id": name, "predicate": p})
        for name in sorted(ops):
            ins, out, table = ops[name]
            for xs, y in sorted(table.items()):
                add("@op:"+name+":"+str(xs), ["eq", variable(out, y), ["op", target, name, [variable(s, x) for s, x in zip(ins, xs)]]])
        for name in sorted(rels):
            ins, tuples = rels[name]
            domain = combinations([range(sizes[s]) for s in ins]) if reflect else sorted(tuples)
            for xs in domain:
                p = ["rel", target, name, [variable(s, x) for s, x in zip(ins, xs)]]
                add("@rel:"+name+":"+str(xs), p if xs in tuples else ["not", p])
        if injective:
            for s in sorted(sizes):
                for x in range(sizes[s]):
                    for y in range(x+1, sizes[s]):
                        add("@inj:"+s+":"+str((x, y)), ["not", ["eq", variable(s, x), variable(s, y)]])
        if over is not None:
            need(over in self.arrows, "unknown reading")
            d = self.arrows[over]
            need(d["source"] == target and d["target"] == source, "reading endpoints")
            for s in sorted(sizes):
                for x in range(sizes[s]):
                    add("@section:"+s+":"+str(x), ["eq", ["map", over, s, variable(s, x)], x])
        return tests

    def load_arrows(self):
        for name, a in self.collections["arrows"].items():
            fields(a, ["id", "source", "target", "map"], ["injective", "reflect"])
            self.compatible(a["source"], a["target"])
            self.typed_map(a["map"], a["source"], a["target"])
            integer(a.get("injective", 0), 0, 2)
            integer(a.get("reflect", 0), 0, 2)
            self.arrows[name] = a
        for a in self.arrows.values():
            env = {s+":"+str(i): Fraction(y) for s, ys in a["map"].items() for i, y in enumerate(ys)}
            for test in self.hom_tests(a["source"], a["target"], a.get("injective", 0), a.get("reflect", 0)):
                need(self.expression(test["predicate"], set(env))[1](env), "map does not preserve required structure")
        identities = self.data.get("identities", [])
        need(len(identities) == len(set(identities)), "duplicate identity")
        for name in identities:
            need(name in self.arrows, "unknown identity")
            a = self.arrows[name]
            need(a["source"] == a["target"] and all(xs == list(range(len(xs))) for xs in a["map"].values()), "false identity")
        self.compose(self.collections["compositions"], self.arrows, False)

    def compose(self, claims, maps, chu):
        for claim in claims.values():
            fields(claim, ["id", "first", "second", "composite"])
            need(all(claim[k] in maps for k in ("first", "second", "composite")), "unknown composite map")
            f, g, h = (maps[claim[k]] for k in ("first", "second", "composite"))
            need(f["target"] == g["source"] and h["source"] == f["source"] and h["target"] == g["target"], "composition endpoints")
            if chu:
                need(h["rows"] == [g["rows"][x] for x in f["rows"]] and h["columns"] == [f["columns"][y] for y in g["columns"]], "false transport composite")
            else:
                need(all(h["map"][s] == [g["map"][s][x] for x in f["map"][s]] for s in f["map"]), "false map composite")

    def closed(self, model, image):
        _, ops, _ = self.structures[model]
        return int(all(table[xs] in image[out] for ins, out, table in ops.values()
                       for xs in combinations([image[s] for s in ins])))

    def normalize(self, raw):
        fields(raw, ["id", "structure", "map"], ["observation", "steps", "rank"])
        name = raw["structure"]
        need(name in self.structures, "unknown normalizer structure")
        sizes, ops, rels = self.structures[name]
        self.typed_map(raw["map"], name, name)
        e = raw["map"]
        need(all(e[s][e[s][x]] == e[s][x] for s in sizes for x in range(sizes[s])), "non-idempotent normalizer")
        for ins, out, table in ops.values():
            for xs, value in table.items():
                need(e[out][table[tuple(e[s][x] for s, x in zip(ins, xs))]] == e[out][value], "normalizer is not operation-congruent")
        for ins, tuples in rels.values():
            for xs in combinations([range(sizes[s]) for s in ins]):
                need((xs in tuples) == (tuple(e[s][x] for s, x in zip(ins, xs)) in tuples), "normalizer is not relation-congruent")
        if "observation" in raw:
            obs = raw["observation"]
            need(type(obs) is dict and set(obs) == set(sizes), "observation sorts")
            for s in sizes:
                need(type(obs[s]) is list and len(obs[s]) == sizes[s], "observation size")
                for x in range(sizes[s]):
                    integer(obs[s][x])
                    need(obs[s][e[s][x]] == obs[s][x], "normalizer changes observation")
        need(("steps" in raw) == ("rank" in raw), "steps and rank must appear together")
        distance = None
        if "steps" in raw:
            steps, ranks = raw["steps"], raw["rank"]
            need(type(steps) is dict and type(ranks) is dict and set(steps) == set(ranks) == set(sizes), "local-step sorts")
            distance = 0
            for s in sizes:
                need(type(ranks[s]) is list and len(ranks[s]) == sizes[s], "rank size")
                for r in ranks[s]: integer(r, 0)
                graph = {x: [] for x in range(sizes[s])}
                seen = set()
                for edge in sequence(steps[s]):
                    need(type(edge) is list and len(edge) == 2, "step arity")
                    a, b = (integer(x, 0, sizes[s]) for x in edge)
                    need((a, b) not in seen and ranks[s][a] > ranks[s][b] and e[s][a] == e[s][b], "invalid local step")
                    seen.add((a, b)); graph[a].append(b)
                for x in range(sizes[s]):
                    queue, visited, found = deque([(x, 0)]), {x}, None
                    while queue:
                        y, n = queue.popleft()
                        if y == e[s][x]: found = n; break
                        for z in graph[y]:
                            if z not in visited: visited.add(z); queue.append((z, n+1))
                    need(found is not None, "unreachable normal form")
                    distance = max(distance, found)
        fixed = {s: [x for x in range(sizes[s]) if e[s][x] == x] for s in sorted(sizes)}
        normalized = {k: [list(xs)+[e[out][table[xs]]] for xs in combinations([fixed[s] for s in ins])]
                      for k, (ins, out, table) in sorted(ops.items())}
        return {"fixed": fixed, "raw_closed": self.closed(name, fixed), "normalized_ops": normalized, "max_distance": distance}

    def solve(self, raw):
        fields(raw, ["id"], ["vars", "constraints", "source", "target", "injective", "reflect", "over"])
        need(("source" in raw) == ("target" in raw), "task endpoints incomplete")
        tests = []
        if "source" in raw:
            need(raw.get("vars", []) == [], "hom task cannot declare extra variables")
            a, b = raw["source"], raw["target"]
            self.compatible(a, b)
            variables = [{"name": s+":"+str(x), "structure": b, "sort": s}
                         for s, n in sorted(self.structures[a][0].items()) for x in range(n)]
            if "over" in raw: identifier(raw["over"])
            tests = self.hom_tests(a, b, integer(raw.get("injective", 0), 0, 2), integer(raw.get("reflect", 0), 0, 2), raw.get("over"))
        else:
            need(not ({"injective", "reflect", "over"} & set(raw)), "map options on ordinary task")
            variables = raw.get("vars", [])
        names, domains = self.variables(variables)
        tests += sequence(raw.get("constraints", []))
        indexed(tests)
        need(len(tests) <= 256, "too many tests")
        compiled = []
        for t in tests:
            fields(t, ["id", "predicate"])
            typ, f = self.expression(t["predicate"], set(names))
            need(typ == "b", "constraint must be a predicate")
            compiled.append(f)
        matrix, witness, solution_count = [], None, 0
        for xs in combinations(domains):
            env = dict(zip(names, xs))
            row = [int(f(env)) for f in compiled]
            matrix.append(row)
            if all(row):
                solution_count += 1
                if witness is None: witness = {n: encode(env[n]) for n in names}
        image, raw_closed = None, None
        if witness is not None and "source" in raw:
            image = {s: sorted({witness[s+":"+str(x)] for x in range(n)}) for s, n in sorted(self.structures[raw["source"]][0].items())}
            raw_closed = self.closed(raw["target"], image)
            need(raw_closed == 1, "internal image closure failure")
        self.matrices[raw["id"]] = (matrix, len(tests))
        return {"candidate_count": len(matrix), "constraint_count": len(tests), "tests": [t["id"] for t in tests],
                "solution_count": solution_count, "witness": witness, "dual": cover(matrix, list(range(len(tests)))) if solution_count == 0 else None,
                "incidence_sha256": digest(matrix), "image": image, "raw_closed": raw_closed}

    def native_term(self, term, model, sort, variables, depth=0):
        need(depth <= 128, "native term depth exceeded")
        if type(term) is int:
            integer(term, 0, self.structures[model][0][sort])
            return
        need(type(term) is list and term, "invalid native term")
        if term[0] == "var":
            need(len(term) == 2 and term[1] in variables and variables[term[1]] == sort, "native variable sort")
            return
        need(term[0] == "op" and len(term) == 4 and term[1] == model and term[2] in self.structures[model][1], "native operation required")
        ins, out, _ = self.structures[model][1][term[2]]
        need(out == sort and type(term[3]) is list and len(term[3]) == len(ins), "native operation sort/arity")
        for arg, s in zip(term[3], ins): self.native_term(arg, model, s, variables, depth+1)

    def profile(self, p):
        fields(p, ["id", "structure", "laws", "candidates"])
        model = p["structure"]
        need(model in self.structures, "unknown profile structure")
        laws, compiled = indexed(p["laws"]), {}
        need(laws, "empty law bundle")
        for label, law in laws.items():
            fields(law, ["id", "vars", "sort", "left", "right"])
            need(law["sort"] in self.structures[model][0], "law result sort")
            sorts = {}
            for var in sequence(law["vars"]):
                fields(var, ["name", "structure", "sort"])
                need(var["structure"] == model, "law variable structure")
                sorts[var["name"]] = var["sort"]
            names, domains = self.variables(law["vars"])
            self.native_term(law["left"], model, law["sort"], sorts)
            self.native_term(law["right"], model, law["sort"], sorts)
            compiled[label] = (names, domains, law["sort"], self.expression(law["left"], set(names))[1], self.expression(law["right"], set(names))[1])
        candidates, seen, levels = [], set(), []
        for candidate in sequence(p["candidates"]):
            fields(candidate, ["normalizer", "level"])
            key, level = candidate["normalizer"], integer(candidate["level"], 0, 3)
            need(key in self.collections["normalizers"] and key not in seen, "unknown or repeated profile normalizer")
            seen.add(key)
            normal = self.collections["normalizers"][key]
            need(normal["structure"] == model, "profile normalizer structure")
            e = normal["map"]
            if level == 0: need(all(xs == list(range(len(xs))) for xs in e.values()), "level zero requires identity normalization")
            if level == 1: need("steps" in normal and "rank" in normal, "level one requires checked local repair")
            truths = {}
            for label, (names, domains, sort, left, right) in compiled.items():
                passed = []
                for xs in combinations(domains):
                    env = dict(zip(names, xs))
                    passed.append(e[sort][element(left(env), len(e[sort]))] == e[sort][element(right(env), len(e[sort]))])
                truths[label] = int(all(passed))
            absorbs = int(all(truths.values()))
            if absorbs: levels.append(level)
            candidates.append({"normalizer": key, "level": level, "law_truths": truths, "absorbs": absorbs})
        minimum = min(levels) if levels else None
        return {"candidates": candidates, "level": minimum, "tier": {0: "A", 1: "L", 2: "E"}.get(minimum, "U")}

    def polarity(self, p):
        fields(p, ["id"], ["task", "rows", "columns", "matrix", "predicate", "required", "seed_rows", "seed_columns", "concepts"])
        if "task" in p:
            need(not ({"rows", "columns", "matrix", "predicate"} & set(p)) and p["task"] in self.matrices, "invalid task polarity")
            matrix, n = self.matrices[p["task"]]
        else:
            need({"rows", "columns"} <= set(p) and (("matrix" in p) != ("predicate" in p)), "incomplete polarity")
            vectors = []
            for key in ("rows", "columns"):
                items = [[rational(x) for x in sequence(row)] for row in sequence(p[key])]
                need(not items or all(len(r) == len(items[0]) for r in items), "ragged vector family")
                vectors.append(items)
            rows, columns = vectors
            n = len(columns)
            if "matrix" in p:
                matrix = sequence(p["matrix"])
                need(len(matrix) == len(rows), "matrix row count")
                for row in matrix:
                    need(type(row) is list and len(row) == n, "matrix column count")
                    for entry in row: integer(entry, 0, 2)
            else:
                names = {"x"+str(i) for i in range(len(rows[0]) if rows else 0)} | {"y"+str(i) for i in range(len(columns[0]) if columns else 0)}
                typ, fun = self.expression(p["predicate"], names)
                need(typ == "b", "incidence must be a predicate")
                matrix = [[int(fun({**{"x"+str(i): x for i, x in enumerate(row)}, **{"y"+str(i): x for i, x in enumerate(col)}})) for col in columns] for row in rows]
        need(len(matrix) <= LIMIT and n <= 256, "polarity limit exceeded")
        required = index_set(p.get("required", list(range(n))), n)
        sr = index_set(p.get("seed_rows", []), len(matrix))
        sc = index_set(p.get("seed_columns", []), n)
        rp = lambda a: [j for j in range(n) if all(matrix[i][j] for i in a)]
        cp = lambda b: [i for i in range(len(matrix)) if all(matrix[i][j] for j in b)]
        for concept in sequence(p.get("concepts", [])):
            fields(concept, ["rows", "columns"])
            a, b = index_set(concept["rows"], len(matrix)), index_set(concept["columns"], n)
            need(rp(a) == b and cp(b) == a, "false concept equations")
        extent = cp(required)
        result = {"row_count": len(matrix), "column_count": n, "incidence_sha256": digest(matrix), "required": required,
                  "extent": extent, "intent_of_seed": rp(sr), "row_closure": cp(rp(sr)),
                  "extent_of_seed": cp(sc), "column_closure": rp(cp(sc)), "dual": cover(matrix, required) if not extent else None}
        return (matrix, n, required), result

    def transport(self, t, ps):
        fields(t, ["id", "source", "target", "rows", "columns"])
        need(t["source"] in ps and t["target"] in ps, "unknown transport endpoint")
        p, pn, pr = ps[t["source"]]; q, qn, qr = ps[t["target"]]
        u, v = sequence(t["rows"]), sequence(t["columns"])
        need(len(u) == len(p) and len(v) == qn, "transport dimensions")
        for x in u: integer(x, 0, len(q))
        for y in v: integer(y, 0, pn)
        need(all(p[x][v[y]] == q[u[x]][y] for x in range(len(p)) for y in range(qn)), "false Chu equation")
        pullback = sorted({v[y] for y in qr})
        source_extent = [x for x in range(len(p)) if all(p[x][y] for y in pullback)]
        target_extent = [x for x in range(len(q)) if all(q[x][y] for y in qr)]
        image = sorted({u[x] for x in source_extent})
        missing = sorted(set(target_extent)-set(image))
        return {"row_surjective": int(set(u) == set(range(len(q)))), "column_surjective": int(set(v) == set(range(pn))),
                "missing_rows": sorted(set(range(len(q)))-set(u)), "pullback_required": pullback,
                "requirements_match": int(pr == pullback), "source_extent": source_extent,
                "transported_extent": image, "target_extent": target_extent, "exact_image": int(not missing), "defect": missing[0] if missing else None}

    def quotient(self, q):
        fields(q, ["id", "states"])
        states = sequence(q["states"])
        need(states, "empty state family")
        observations, truths = [], []
        for state in states:
            fields(state, ["task", "observation"])
            need(state["task"] in self.task_results, "unknown state task")
            typ, f = self.expression(state["observation"], set(), True)
            need(typ == "n", "observation must be scalar")
            observations.append(f({})); truths.append(int(self.task_results[state["task"]]["solution_count"] > 0))
        witness = next(([i, j] for i in range(len(states)) for j in range(i+1, len(states)) if observations[i] == observations[j] and truths[i] != truths[j]), None)
        function = [[encode(x), truths[observations.index(x)]] for x in sorted(set(observations))] if witness is None else None
        return {"observations": [encode(x) for x in observations], "truths": truths, "descends": int(witness is None), "witness": witness, "function": function}

    def run(self):
        axioms = {}
        for name, ax in self.collections["axioms"].items():
            fields(ax, ["id", "vars", "predicate"])
            names, domains = self.variables(ax["vars"])
            typ, f = self.expression(ax["predicate"], set(names))
            need(typ == "b", "axiom must be a predicate")
            count = 0
            for xs in combinations(domains):
                need(f(dict(zip(names, xs))), "false axiom: " + name)
                count += 1
            axioms[name] = count
        normalizers = {k: self.normalize(v) for k, v in self.collections["normalizers"].items()}
        profiles = {k: self.profile(v) for k, v in self.collections["profiles"].items()}
        for k, v in self.collections["tasks"].items(): self.task_results[k] = self.solve(v)
        ps, polarities = {}, {}
        for k, v in self.collections["polarities"].items(): ps[k], polarities[k] = self.polarity(v)
        transports = {k: self.transport(v, ps) for k, v in self.collections["transports"].items()}
        self.compose(self.collections["transport_compositions"], self.collections["transports"], True)
        quotients = {k: self.quotient(v) for k, v in self.collections["quotients"].items()}
        return {"version": "q98-receipt-1", "input_sha256": digest(self.data), "axioms": axioms,
                "normalizers": normalizers, "profiles": profiles, "tasks": self.task_results, "polarities": polarities, "transports": transports, "quotients": quotients,
                "validated": {k: list(self.collections[k]) for k in ("structures", "arrows", "compositions", "transport_compositions")} |
                             {"identities": self.data.get("identities", [])}}


def cover(matrix, required):
    remaining, chosen = set(range(len(matrix))), []
    while remaining:
        candidates = [(sum(not matrix[i][j] for i in remaining), -j, j) for j in required if j not in chosen]
        need(candidates, "no obstruction cover exists")
        score, _, column = max(candidates)
        need(score > 0, "no obstruction cover exists")
        chosen.append(column)
        remaining = {i for i in remaining if matrix[i][column]}
    return sorted(chosen)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        receipt = Kernel(read_json(args.input)).run()
        Path(args.output).write_text(json.dumps(receipt, sort_keys=True, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
        print("GENERATED", args.output)
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError, OSError) as error:
        print("REJECT:", error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
