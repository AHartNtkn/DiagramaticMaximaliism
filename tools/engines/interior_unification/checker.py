#!/usr/bin/env python3
"""Isolated verifier for finite sorted realization certificates."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

CAP = 200000
CATEGORIES = ("structures", "arrows", "compositions", "axioms", "normalizers", "profiles", "tasks",
              "polarities", "transports", "transport_compositions", "quotients")


def check(test, message):
    if not test:
        raise ValueError(message)


def shape(x, mandatory, allowed=()):
    check(type(x) is dict, "record required")
    check(set(mandatory) <= x.keys() and x.keys() <= set(mandatory) | set(allowed), "record fields")


def array(x):
    check(type(x) is list, "array required")
    return x


def nat(x, bound=None, minimum=0):
    check(type(x) is int and x.bit_length() <= 1024, "integer required")
    check((minimum is None or minimum <= x) and (bound is None or x < bound), "integer bounds")
    return x


def name(x):
    check(type(x) is str and len(x) > 0, "name required")
    return x


def load(path):
    def pairs(items):
        d = {}
        for key, value in items:
            check(key not in d, "duplicate JSON key")
            d[key] = value
        return d
    def bad_number(value):
        raise ValueError("noninteger JSON token")
    d = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs,
                   parse_float=bad_number, parse_constant=bad_number)
    pending = [d]
    while pending:
        x = pending.pop()
        check(type(x) is not bool, "JSON boolean forbidden")
        if type(x) is int: nat(x, minimum=None)
        elif type(x) is list: pending.extend(x)
        elif type(x) is dict: pending.extend(x.values())
    return d


def sha(data):
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def number(x):
    if type(x) is int: return Fraction(nat(x, minimum=None), 1)
    shape(x, ["q"])
    q = array(x["q"])
    check(len(q) == 2, "rational pair required")
    return Fraction(nat(q[0], minimum=None), nat(q[1], minimum=1))


def out(x):
    nat(x.numerator, minimum=None)
    nat(x.denominator, minimum=1)
    if x.denominator == 1: return x.numerator
    return {"q": [x.numerator, x.denominator]}


def at(x, size):
    check(type(x) in (int, Fraction) and x.denominator == 1, "integer element required")
    return nat(int(x), size)


def ids(items):
    result = {}
    for item in array(items):
        check(type(item) is dict and "id" in item, "id required")
        key = name(item["id"])
        check(key not in result, "duplicate id")
        result[key] = item
    return result


def subsets_index(xs, bound):
    array(xs)
    for x in xs: nat(x, bound)
    check(all(xs[i] < xs[i+1] for i in range(len(xs)-1)), "indices not strictly increasing")
    return xs


def assignments(names, domains):
    total = 1
    for domain in domains: total *= len(domain)
    check(total <= CAP, "enumeration bound")
    if total == 0: return
    positions = [0] * len(names)
    while True:
        yield {n: domains[i][positions[i]] for i, n in enumerate(names)}
        cursor = len(names)-1
        while cursor >= 0:
            positions[cursor] += 1
            if positions[cursor] < len(domains[cursor]): break
            positions[cursor] = 0
            cursor -= 1
        if cursor < 0: return


def tuples(domains):
    ns = list(range(len(domains)))
    for env in assignments(ns, domains):
        yield tuple(env[i] for i in ns)


def compare(actual, expected, label):
    check(actual == expected, "receipt mismatch: " + label)


def dual(matrix, required, extent, value):
    if extent:
        check(value is None, "dual on satisfiable instance")
        return None
    subsets_index(value, max(required, default=-1)+1)
    check(set(value) <= set(required), "dual uses unrequired test")
    for row in matrix:
        check(any(row[j] == 0 for j in value), "dual fails to cover candidate")
    return value


class Auditor:
    def __init__(self, data, receipt):
        shape(data, ["version"], ["title", "identities", *CATEGORIES])
        check(data["version"] == "q98-finite-1", "input version")
        if "title" in data: check(type(data["title"]) is str, "title type")
        self.d, self.r = data, receipt
        self.raw = {k: ids(data.get(k, [])) for k in CATEGORIES}
        self.S, self.O, self.R, self.A, self.rows, self.results = {}, {}, {}, {}, {}, {}
        self.structures()
        self.maps()

    def structures(self):
        for key, model in self.raw["structures"].items():
            shape(model, ["id", "sorts", "ops", "rels"])
            check(type(model["sorts"]) is dict and len(model["sorts"]) > 0, "sort declaration")
            sizes = {name(s): nat(n, CAP+1, 1) for s, n in model["sorts"].items()}
            self.S[key] = sizes
            operations, relations = {}, {}
            for label, symbol in ids(model["ops"]).items():
                shape(symbol, ["id", "in", "out", "table"])
                ins = array(symbol["in"])
                check(all(s in sizes for s in ins) and symbol["out"] in sizes, "operation sorts")
                total = 1
                for s in ins: total *= sizes[s]
                check(total <= CAP, "operation table bound")
                table = {}
                for row in array(symbol["table"]):
                    check(type(row) is list and len(row) == len(ins)+1, "operation arity")
                    args = tuple(nat(row[i], sizes[s]) for i, s in enumerate(ins))
                    check(args not in table, "repeated operation tuple")
                    table[args] = nat(row[-1], sizes[symbol["out"]])
                check(len(table) == total, "operation not total")
                operations[label] = {"in": ins, "out": symbol["out"], "values": table}
            for label, symbol in ids(model["rels"]).items():
                shape(symbol, ["id", "sorts", "tuples"])
                sorts = array(symbol["sorts"])
                check(all(s in sizes for s in sorts), "relation sorts")
                members = set()
                for row in array(symbol["tuples"]):
                    check(type(row) is list and len(row) == len(sorts), "relation arity")
                    item = tuple(nat(row[i], sizes[s]) for i, s in enumerate(sorts))
                    check(item not in members, "repeated relation tuple")
                    members.add(item)
                relations[label] = {"sorts": sorts, "members": members}
            self.O[key], self.R[key] = operations, relations

    def same_signature(self, a, b):
        check(a in self.S and b in self.S, "unknown model")
        check(self.S[a].keys() == self.S[b].keys(), "sort signatures differ")
        check({k: (v["in"], v["out"]) for k, v in self.O[a].items()} ==
              {k: (v["in"], v["out"]) for k, v in self.O[b].items()}, "operation signatures differ")
        check({k: v["sorts"] for k, v in self.R[a].items()} ==
              {k: v["sorts"] for k, v in self.R[b].items()}, "relation signatures differ")

    def map_type(self, m, a, b):
        check(type(m) is dict and m.keys() == self.S[a].keys(), "map sorts differ")
        for s, n in self.S[a].items():
            check(type(m[s]) is list and len(m[s]) == n, "map length")
            for y in m[s]: nat(y, self.S[b][s])

    def maps(self):
        for key, arrow in self.raw["arrows"].items():
            shape(arrow, ["id", "source", "target", "map"], ["injective", "reflect"])
            a, b, m = arrow["source"], arrow["target"], arrow["map"]
            self.same_signature(a, b)
            self.map_type(m, a, b)
            injection, reflection = nat(arrow.get("injective", 0), 2), nat(arrow.get("reflect", 0), 2)
            for symbol, operation in self.O[a].items():
                for xs, z in operation["values"].items():
                    ys = tuple(m[s][x] for s, x in zip(operation["in"], xs))
                    check(m[operation["out"]][z] == self.O[b][symbol]["values"][ys], "arrow operation preservation")
            for symbol, relation in self.R[a].items():
                candidates = tuples([range(self.S[a][s]) for s in relation["sorts"]]) if reflection else relation["members"]
                for xs in candidates:
                    ys = tuple(m[s][x] for s, x in zip(relation["sorts"], xs))
                    check((xs in relation["members"]) == (ys in self.R[b][symbol]["members"]), "arrow relation preservation/reflection")
            if injection: check(all(len(set(xs)) == len(xs) for xs in m.values()), "arrow injection")
            self.A[key] = arrow
        identity = array(self.d.get("identities", []))
        check(len(identity) == len(set(identity)), "duplicate identity")
        for key in identity:
            check(key in self.A, "unknown identity")
            a = self.A[key]
            check(a["source"] == a["target"], "identity endpoints")
            for s, row in a["map"].items(): check(all(i == x for i, x in enumerate(row)), "not identity")
        self.composites(self.raw["compositions"], self.A, False)

    def composites(self, declarations, catalog, transpose):
        for d in declarations.values():
            shape(d, ["id", "first", "second", "composite"])
            check(all(d[k] in catalog for k in ("first", "second", "composite")), "unknown functorial map")
            f, g, h = [catalog[d[k]] for k in ("first", "second", "composite")]
            check(f["target"] == g["source"] and h["source"] == f["source"] and h["target"] == g["target"], "functorial endpoints")
            if transpose:
                check(all(h["rows"][x] == g["rows"][f["rows"][x]] for x in range(len(f["rows"]))), "row composite")
                check(all(h["columns"][y] == f["columns"][g["columns"][y]] for y in range(len(g["columns"]))), "column composite")
            else:
                for s in f["map"]:
                    check(all(h["map"][s][x] == g["map"][s][f["map"][s][x]] for x in range(len(f["map"][s]))), "map composite")

    def domains(self, specs):
        ns, ds = [], []
        for spec in array(specs):
            shape(spec, ["name"], ["domain", "structure", "sort"])
            n = name(spec["name"])
            check(n not in ns, "duplicate variable")
            if "domain" in spec:
                check(spec.keys() == {"name", "domain"}, "mixed domain declaration")
                values = [number(x) for x in array(spec["domain"])]
                check(values and len(set(values)) == len(values), "empty or repeated domain value")
            else:
                check(spec.keys() == {"name", "structure", "sort"} and spec["structure"] in self.S, "variable declaration")
                sizes = self.S[spec["structure"]]
                check(spec["sort"] in sizes, "variable sort")
                values = [Fraction(x) for x in range(sizes[spec["sort"]])]
            ns.append(n); ds.append(values)
        total = 1
        for values in ds: total *= len(values)
        check(total <= CAP, "enumeration bound")
        return ns, ds

    def term_type(self, e, ns, obs=False, level=0):
        check(level <= 128, "term depth")
        if type(e) is int or type(e) is dict:
            number(e)
            return "scalar"
        check(type(e) is list and e and type(e[0]) is str, "term syntax")
        tag, a = e[0], e[1:]
        if tag == "var":
            check(len(a) == 1 and a[0] in ns, "undeclared variable")
            return "scalar"
        if tag == "feasible":
            check(obs and len(a) == 1 and a[0] in self.results, "unavailable observation")
            return "scalar"
        if tag in ("op", "rel"):
            check(len(a) == 3 and a[0] in self.S and type(a[2]) is list, "term symbol syntax")
            symbols = self.O[a[0]] if tag == "op" else self.R[a[0]]
            check(a[1] in symbols, "unknown term symbol")
            s = symbols[a[1]]
            sorts = s["in"] if tag == "op" else s["sorts"]
            check(len(sorts) == len(a[2]), "term symbol arity")
            check(all(self.term_type(x, ns, obs, level+1) == "scalar" for x in a[2]), "term symbol argument type")
            return "scalar" if tag == "op" else "predicate"
        if tag == "map":
            check(len(a) == 3 and a[0] in self.A and a[1] in self.A[a[0]]["map"], "map term syntax")
            check(self.term_type(a[2], ns, obs, level+1) == "scalar", "map argument type")
            return "scalar"
        fixed = {"neg": 1, "sub": 2, "div": 2, "mod": 2, "eq": 2, "lt": 2, "le": 2, "not": 1, "implies": 2}
        check(tag in fixed or tag in ("add", "mul", "and", "or"), "unknown term")
        check(tag not in fixed or len(a) == fixed[tag], "term arity")
        boolean = tag in ("and", "or", "not", "implies")
        wanted = "predicate" if boolean else "scalar"
        types = [self.term_type(x, ns, obs, level+1) for x in a]
        check(all(t == wanted for t in types), "predicate/scalar confusion")
        return "predicate" if boolean or tag in ("eq", "lt", "le") else "scalar"

    def evaluate(self, e, env):
        if type(e) in (int, dict): return number(e)
        tag, a = e[0], e[1:]
        if tag == "var": return env[a[0]]
        if tag == "feasible": return Fraction(int(self.results[a[0]]["solution_count"] != 0))
        if tag in ("op", "rel"):
            symbol = (self.O if tag == "op" else self.R)[a[0]][a[1]]
            sorts = symbol["in"] if tag == "op" else symbol["sorts"]
            values = tuple(at(self.evaluate(x, env), self.S[a[0]][s]) for x, s in zip(a[2], sorts))
            return Fraction(symbol["values"][values]) if tag == "op" else values in symbol["members"]
        if tag == "map":
            row = self.A[a[0]]["map"][a[1]]
            return Fraction(row[at(self.evaluate(a[2], env), len(row))])
        vs = [self.evaluate(x, env) for x in a]
        if tag == "add":
            result = Fraction(0)
            for x in vs: result += x
            return result
        if tag == "mul":
            result = Fraction(1)
            for x in vs: result *= x
            return result
        if tag == "neg": return -vs[0]
        if tag == "sub": return vs[0]-vs[1]
        if tag == "div":
            check(vs[1] != 0, "division by zero")
            return vs[0]/vs[1]
        if tag == "mod":
            check(all(x.denominator == 1 for x in vs) and vs[1] > 0, "modulus type")
            return Fraction(int(vs[0]) % int(vs[1]))
        if tag == "eq": return vs[0] == vs[1]
        if tag == "lt": return vs[0] < vs[1]
        if tag == "le": return vs[0] <= vs[1]
        if tag == "and": return all(vs)
        if tag == "or": return any(vs)
        if tag == "not": return not vs[0]
        return (not vs[0]) or vs[1]

    def image_closed(self, model, image):
        for operation in self.O[model].values():
            for xs in tuples([image[s] for s in operation["in"]]):
                if operation["values"][xs] not in image[operation["out"]]: return 0
        return 1

    def normal(self, n):
        shape(n, ["id", "structure", "map"], ["observation", "steps", "rank"])
        b, e = n["structure"], n["map"]
        check(b in self.S, "normalization model")
        self.map_type(e, b, b)
        fixed = {}
        for s in sorted(self.S[b]):
            check(all(e[s][y] == y for y in e[s]), "normalization idempotence")
            fixed[s] = [x for x, y in enumerate(e[s]) if x == y]
        for operation in self.O[b].values():
            for xs, y in operation["values"].items():
                normalized_args = tuple(e[s][x] for s, x in zip(operation["in"], xs))
                check(e[operation["out"]][operation["values"][normalized_args]] == e[operation["out"]][y], "normalization congruence")
        for relation in self.R[b].values():
            for xs in tuples([range(self.S[b][s]) for s in relation["sorts"]]):
                ys = tuple(e[s][x] for s, x in zip(relation["sorts"], xs))
                check((xs in relation["members"]) == (ys in relation["members"]), "normalization relation invariance")
        if "observation" in n:
            observation = n["observation"]
            check(type(observation) is dict and observation.keys() == self.S[b].keys(), "normalization observation sorts")
            for s, size in self.S[b].items():
                check(type(observation[s]) is list and len(observation[s]) == size, "normalization observation length")
                for x in range(size):
                    nat(observation[s][x], minimum=None)
                    check(observation[s][x] == observation[s][e[s][x]], "normalization observation change")
        check(("steps" in n) == ("rank" in n), "rank/steps pair")
        longest = None
        if "steps" in n:
            steps, rank = n["steps"], n["rank"]
            check(type(steps) is dict and type(rank) is dict and steps.keys() == rank.keys() == self.S[b].keys(), "repair sorts")
            longest = 0
            for s, size in self.S[b].items():
                check(type(rank[s]) is list and len(rank[s]) == size, "repair rank length")
                for value in rank[s]: nat(value)
                edges, adjacency = set(), {x: [] for x in range(size)}
                for edge in array(steps[s]):
                    check(type(edge) is list and len(edge) == 2, "repair edge arity")
                    x, y = [nat(a, size) for a in edge]
                    check((x, y) not in edges and rank[s][x] > rank[s][y] and e[s][x] == e[s][y], "repair step invariant")
                    edges.add((x, y)); adjacency[x].append(y)
                distances = {}
                for x in sorted(range(size), key=lambda x: (rank[s][x], x)):
                    if e[s][x] == x: distances[x] = 0
                    else:
                        paths = [distances[y]+1 for y in adjacency[x] if y in distances]
                        check(paths, "normal form not reachable")
                        distances[x] = min(paths)
                    longest = max(longest, distances[x])
        normalized = {}
        for label in sorted(self.O[b]):
            f = self.O[b][label]
            normalized[label] = [list(xs)+[e[f["out"]][f["values"][xs]]] for xs in tuples([fixed[s] for s in f["in"]])]
        return {"fixed": fixed, "raw_closed": self.image_closed(b, fixed), "normalized_ops": normalized, "max_distance": longest}

    def task(self, t, proof):
        shape(t, ["id"], ["vars", "constraints", "source", "target", "injective", "reflect", "over"])
        check(("source" in t) == ("target" in t), "task endpoints")
        tests, labels = [], []
        if "source" in t:
            check(t.get("vars", []) == [], "extra hom variables")
            a, b = t["source"], t["target"]
            self.same_signature(a, b)
            injection, reflection = nat(t.get("injective", 0), 2), nat(t.get("reflect", 0), 2)
            ns = [s+":"+str(x) for s in sorted(self.S[a]) for x in range(self.S[a][s])]
            ds = [[Fraction(y) for y in range(self.S[b][s])] for s in sorted(self.S[a]) for x in range(self.S[a][s])]
            for label in sorted(self.O[a]):
                operation = self.O[a][label]
                for xs, y in sorted(operation["values"].items()):
                    labels.append("@op:"+label+":"+str(xs)); tests.append(("operation", label, xs, y))
            for label in sorted(self.R[a]):
                relation = self.R[a][label]
                domain = tuples([range(self.S[a][s]) for s in relation["sorts"]]) if reflection else sorted(relation["members"])
                for xs in domain:
                    labels.append("@rel:"+label+":"+str(xs)); tests.append(("relation", label, xs))
            if injection:
                for s in sorted(self.S[a]):
                    for x in range(self.S[a][s]):
                        for y in range(x+1, self.S[a][s]):
                            labels.append("@inj:"+s+":"+str((x, y))); tests.append(("injection", s, x, y))
            if "over" in t:
                check(t["over"] in self.A, "unknown reading arrow")
                d = self.A[t["over"]]
                check(d["source"] == b and d["target"] == a, "section reading endpoints")
                for s in sorted(self.S[a]):
                    for x in range(self.S[a][s]):
                        labels.append("@section:"+s+":"+str(x)); tests.append(("section", s, x))
        else:
            check(not (set(t) & {"over", "injective", "reflect"}), "map flag without map task")
            ns, ds = self.domains(t.get("vars", []))
        for item in array(t.get("constraints", [])):
            shape(item, ["id", "predicate"])
            labels.append(name(item["id"]))
            check(self.term_type(item["predicate"], ns) == "predicate", "constraint not predicate")
            tests.append(("expression", item["predicate"]))
        check(len(set(labels)) == len(labels) and len(labels) <= 256, "constraint names/count")
        matrix, count, first = [], 0, None
        for env in assignments(ns, ds):
            row = []
            for test in tests:
                tag = test[0]
                if tag == "expression": valid = self.evaluate(test[1], env)
                elif tag == "operation":
                    f = self.O[a][test[1]]
                    args = tuple(int(env[s+":"+str(x)]) for s, x in zip(f["in"], test[2]))
                    valid = env[f["out"]+":"+str(test[3])] == self.O[b][test[1]]["values"][args]
                elif tag == "relation":
                    rel = self.R[a][test[1]]
                    args = tuple(int(env[s+":"+str(x)]) for s, x in zip(rel["sorts"], test[2]))
                    valid = (test[2] in rel["members"]) == (args in self.R[b][test[1]]["members"])
                elif tag == "injection": valid = env[test[1]+":"+str(test[2])] != env[test[1]+":"+str(test[3])]
                else:
                    s, x = test[1:]
                    valid = self.A[t["over"]]["map"][s][int(env[s+":"+str(x)])] == x
                check(type(valid) is bool, "non-predicate result")
                row.append(int(valid))
            matrix.append(row)
            if all(row):
                count += 1
                if first is None: first = {n: out(env[n]) for n in ns}
        image, closed = None, None
        if first is not None and "source" in t:
            image = {s: sorted(set(first[s+":"+str(i)] for i in range(size))) for s, size in sorted(self.S[a].items())}
            closed = self.image_closed(b, image)
            check(closed == 1, "hom image not closed")
        check(type(proof) is dict and "dual" in proof, "task proof shape")
        result = {"candidate_count": len(matrix), "constraint_count": len(tests), "tests": labels,
                  "solution_count": count, "witness": first, "dual": dual(matrix, list(range(len(tests))), count, proof["dual"]),
                  "incidence_sha256": sha(matrix), "image": image, "raw_closed": closed}
        self.rows[t["id"]] = (matrix, len(tests))
        compare(proof, result, "task " + t["id"])
        return result

    def polarity(self, p, proof):
        shape(p, ["id"], ["task", "rows", "columns", "matrix", "predicate", "required", "seed_rows", "seed_columns", "concepts"])
        if "task" in p:
            check(not (set(p) & {"rows", "columns", "matrix", "predicate"}) and p["task"] in self.rows, "task incidence declaration")
            matrix, width = self.rows[p["task"]]
        else:
            check("rows" in p and "columns" in p and (("matrix" in p) != ("predicate" in p)), "incidence declaration")
            rr, cc = [], []
            for key, destination in (("rows", rr), ("columns", cc)):
                for row in array(p[key]): destination.append([number(x) for x in array(row)])
                check(not destination or len({len(x) for x in destination}) == 1, "incidence vector width")
            width = len(cc)
            if "matrix" in p:
                matrix = array(p["matrix"])
                check(len(matrix) == len(rr), "incidence row dimension")
                for row in matrix:
                    check(type(row) is list and len(row) == width, "incidence column dimension")
                    for cell in row: nat(cell, 2)
            else:
                ns = ["x"+str(i) for i in range(len(rr[0]) if rr else 0)] + ["y"+str(i) for i in range(len(cc[0]) if cc else 0)]
                check(self.term_type(p["predicate"], ns) == "predicate", "incidence term type")
                matrix = []
                for row in rr:
                    result = []
                    for column in cc:
                        env = {"x"+str(i): x for i, x in enumerate(row)}
                        env.update({"y"+str(i): y for i, y in enumerate(column)})
                        result.append(int(self.evaluate(p["predicate"], env)))
                    matrix.append(result)
        check(len(matrix) <= CAP and width <= 256, "incidence bound")
        required = subsets_index(p.get("required", list(range(width))), width)
        sr = subsets_index(p.get("seed_rows", []), len(matrix))
        sc = subsets_index(p.get("seed_columns", []), width)
        def common_columns(rows):
            result = set(range(width))
            for i in rows: result.intersection_update(j for j in range(width) if matrix[i][j])
            return sorted(result)
        def common_rows(columns):
            result = set(range(len(matrix)))
            for j in columns: result.intersection_update(i for i in range(len(matrix)) if matrix[i][j])
            return sorted(result)
        for concept in array(p.get("concepts", [])):
            shape(concept, ["rows", "columns"])
            rows = subsets_index(concept["rows"], len(matrix)); columns = subsets_index(concept["columns"], width)
            check(common_columns(rows) == columns and common_rows(columns) == rows, "invalid Galois concept")
        extent, intent, seed_extent = common_rows(required), common_columns(sr), common_rows(sc)
        check(type(proof) is dict and "dual" in proof, "incidence proof shape")
        result = {"row_count": len(matrix), "column_count": width, "incidence_sha256": sha(matrix), "required": required,
                  "extent": extent, "intent_of_seed": intent, "row_closure": common_rows(intent),
                  "extent_of_seed": seed_extent, "column_closure": common_columns(seed_extent), "dual": dual(matrix, required, extent, proof["dual"])}
        compare(proof, result, "polarity " + p["id"])
        return matrix, width, required

    def sorted_term(self, e, model, result_sort, variables, depth=0):
        check(depth <= 128, "sorted term depth")
        if type(e) is int:
            nat(e, self.S[model][result_sort])
        else:
            check(type(e) is list and e, "sorted term syntax")
            if e[0] == "var":
                check(len(e) == 2 and e[1] in variables and variables[e[1]] == result_sort, "sorted variable mismatch")
            else:
                check(len(e) == 4 and e[0] == "op" and e[1] == model and e[2] in self.O[model], "native term required")
                symbol = self.O[model][e[2]]
                check(symbol["out"] == result_sort and type(e[3]) is list and len(e[3]) == len(symbol["in"]), "sorted application mismatch")
                for i in range(len(e[3])): self.sorted_term(e[3][i], model, symbol["in"][i], variables, depth+1)

    def profile(self, p):
        shape(p, ["id", "structure", "laws", "candidates"])
        model = p["structure"]
        check(model in self.S, "profile model")
        laws = ids(p["laws"])
        check(laws, "profile requires laws")
        domains = {}
        for key, law in laws.items():
            shape(law, ["id", "vars", "sort", "left", "right"])
            check(law["sort"] in self.S[model], "law output sort")
            variables = {}
            for spec in array(law["vars"]):
                shape(spec, ["name", "structure", "sort"])
                check(spec["structure"] == model, "law variable model")
                variables[spec["name"]] = spec["sort"]
            domains[key] = self.domains(law["vars"])
            self.sorted_term(law["left"], model, law["sort"], variables)
            self.sorted_term(law["right"], model, law["sort"], variables)
        result, visited, best = [], set(), None
        for candidate in array(p["candidates"]):
            shape(candidate, ["normalizer", "level"])
            key, level = candidate["normalizer"], nat(candidate["level"], 3)
            check(key in self.raw["normalizers"] and key not in visited, "profile candidate reference")
            visited.add(key)
            normalizer = self.raw["normalizers"][key]
            check(normalizer["structure"] == model, "candidate belongs to wrong model")
            if level == 0:
                for xs in normalizer["map"].values(): check(all(i == x for i, x in enumerate(xs)), "nonidentity candidate at zero level")
            if level == 1: check("steps" in normalizer and "rank" in normalizer, "local candidate missing certified steps")
            truths = {}
            for label, law in laws.items():
                ns, ds = domains[label]
                row = normalizer["map"][law["sort"]]
                valid = 1
                for env in assignments(ns, ds):
                    left = at(self.evaluate(law["left"], env), len(row))
                    right = at(self.evaluate(law["right"], env), len(row))
                    if row[left] != row[right]: valid = 0
                truths[label] = valid
            accepted = int(all(truths.values()))
            if accepted and (best is None or level < best): best = level
            result.append({"normalizer": key, "level": level, "law_truths": truths, "absorbs": accepted})
        return {"candidates": result, "level": best, "tier": "U" if best is None else ("A", "L", "E")[best]}

    def transport(self, t, polarities):
        shape(t, ["id", "source", "target", "rows", "columns"])
        check(t["source"] in polarities and t["target"] in polarities, "transport reference")
        p, pn, required_p = polarities[t["source"]]; q, qn, required_q = polarities[t["target"]]
        u, v = array(t["rows"]), array(t["columns"])
        check(len(u) == len(p) and len(v) == qn, "Chu map dimensions")
        for x in u: nat(x, len(q))
        for y in v: nat(y, pn)
        for x, image in enumerate(u):
            for y, inverse in enumerate(v): check(p[x][inverse] == q[image][y], "Chu equation")
        pullback = sorted(set(v[y] for y in required_q))
        source = [i for i, row in enumerate(p) if all(row[j] for j in pullback)]
        target = [i for i, row in enumerate(q) if all(row[j] for j in required_q)]
        transported = sorted(set(u[i] for i in source))
        missing = [i for i in target if i not in transported]
        return {"row_surjective": int(all(x in u for x in range(len(q)))), "column_surjective": int(all(y in v for y in range(pn))),
                "missing_rows": [x for x in range(len(q)) if x not in u], "pullback_required": pullback,
                "requirements_match": int(required_p == pullback), "source_extent": source, "transported_extent": transported,
                "target_extent": target, "exact_image": int(len(missing) == 0), "defect": missing[0] if missing else None}

    def quotient(self, q):
        shape(q, ["id", "states"])
        check(array(q["states"]), "empty observed state family")
        obs, truths = [], []
        for state in q["states"]:
            shape(state, ["task", "observation"])
            check(state["task"] in self.results, "unknown observed task")
            check(self.term_type(state["observation"], [], True) == "scalar", "observation type")
            obs.append(self.evaluate(state["observation"], {}))
            truths.append(int(self.results[state["task"]]["solution_count"] > 0))
        conflicts = []
        for i in range(len(obs)):
            for j in range(i+1, len(obs)):
                if obs[i] == obs[j] and truths[i] != truths[j]: conflicts.append([i, j])
        witness = conflicts[0] if conflicts else None
        function = None
        if not conflicts:
            function = [[out(x), truths[obs.index(x)]] for x in sorted(set(obs))]
        return {"observations": [out(x) for x in obs], "truths": truths, "descends": int(not conflicts), "witness": witness, "function": function}

    def verify(self):
        shape(self.r, ["version", "input_sha256", "axioms", "normalizers", "profiles", "tasks", "polarities", "transports", "quotients", "validated"])
        check(self.r["version"] == "q98-receipt-1", "receipt version")
        for category in ("axioms", "normalizers", "profiles", "tasks", "polarities", "transports", "quotients"):
            check(type(self.r[category]) is dict and self.r[category].keys() == self.raw[category].keys(), "receipt family mismatch")
        axiom_counts = {}
        for key, ax in self.raw["axioms"].items():
            shape(ax, ["id", "vars", "predicate"])
            ns, ds = self.domains(ax["vars"])
            check(self.term_type(ax["predicate"], ns) == "predicate", "axiom type")
            count = 0
            for env in assignments(ns, ds):
                check(self.evaluate(ax["predicate"], env), "false declared axiom: " + key)
                count += 1
            axiom_counts[key] = count
        compare(self.r["axioms"], axiom_counts, "axioms")
        for key, n in self.raw["normalizers"].items(): compare(self.r["normalizers"][key], self.normal(n), "normalizer " + key)
        for key, p in self.raw["profiles"].items(): compare(self.r["profiles"][key], self.profile(p), "profile " + key)
        for key, t in self.raw["tasks"].items(): self.results[key] = self.task(t, self.r["tasks"][key])
        ps = {key: self.polarity(p, self.r["polarities"][key]) for key, p in self.raw["polarities"].items()}
        for key, t in self.raw["transports"].items(): compare(self.r["transports"][key], self.transport(t, ps), "transport " + key)
        self.composites(self.raw["transport_compositions"], self.raw["transports"], True)
        for key, q in self.raw["quotients"].items(): compare(self.r["quotients"][key], self.quotient(q), "quotient " + key)
        validated = {k: list(self.raw[k]) for k in ("structures", "arrows", "compositions", "transport_compositions")}
        validated["identities"] = self.d.get("identities", [])
        compare(self.r["validated"], validated, "validated declarations")
        compare(self.r["input_sha256"], sha(self.d), "input digest")


def frozen_files(directory):
    path = directory / "FREEZE.json"
    if not path.exists(): return False
    manifest = load(path)
    shape(manifest, ["version", "files"], ["created_utc", "note"])
    check(manifest["version"] == "q98-freeze-1", "freeze version")
    entries = manifest["files"]
    check(type(entries) is dict and {"engine.py", "checker.py", "PROOFS.md", "SCHEMA.md"} <= entries.keys(), "incomplete freeze manifest")
    for label in ("created_utc", "note"):
        if label in manifest: check(type(manifest[label]) is str, "freeze annotation type")
    for relative, expected in entries.items():
        check(type(relative) is str and not Path(relative).is_absolute(), "freeze path must be relative")
        file = (directory / relative).resolve()
        check(file.is_relative_to(directory) and file != directory, "freeze path escapes directory")
        check(type(expected) is str and len(expected) == 64 and all(c in "0123456789abcdef" for c in expected), "freeze digest syntax")
        compare(hashlib.sha256(file.read_bytes()).hexdigest(), expected, "frozen file " + relative)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input")
    parser.add_argument("--receipt")
    args = parser.parse_args()
    try:
        directory = Path(__file__).resolve().parent
        frozen = frozen_files(directory)
        check((args.input is None) == (args.receipt is None), "supply both --input and --receipt")
        if args.input is not None:
            pairs = [(Path(args.input), Path(args.receipt))]
        else:
            sources = [p for sub in ("development", "holdout") for p in sorted((directory/sub).glob("*.json")) if not p.name.endswith(".receipt.json")]
            check(sources, "no inputs to verify")
            pairs = [(p, p.with_name(p.stem+".receipt.json")) for p in sources]
        for source, receipt in pairs:
            Auditor(load(source), load(receipt)).verify()
            print("VERIFIED", source.name)
        print("VERIFIED", len(pairs), "input(s);", "freeze hashes match" if frozen else "unfrozen development run")
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError, OSError) as error:
        print("REJECT:", error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
