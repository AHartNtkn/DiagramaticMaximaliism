"""Typed finite combinators. No raw input, names, or theory tests enter decoding.

An operation table returned by this module is a decoded value, never a parameter
used by the function/conjugation closure constructors. The implementations of
those closures manipulate finite functions directly.
"""
from functools import lru_cache
from itertools import product, permutations
import json

MAX_CLOSURE = 4096
MAX_DEPTH = 32
OP_LAWS = ("row_bijective", "column_bijective", "idempotent", "commutative",
           "associative", "left_self_distributive", "right_self_distributive",
           "two_sided_identity")


def require(test, message):
    if not test:
        raise ValueError(message)


def record(value, fields):
    require(type(value) is dict and set(value) == set(fields), "incorrect term fields")


def index(value, size):
    require(type(value) is int and 0 <= value < size, "invalid finite index")
    return value


def nat(value, positive=False):
    require(type(value) is int and value >= int(positive), "invalid finite size")
    return value


def permutation(values, n):
    require(type(values) is list and len(values) == n, "wrong permutation length")
    require(all(type(x) is int for x in values) and sorted(values) == list(range(n)),
            "permutation must be a bijection")
    return values


def lehmer(values):
    unused = list(range(len(values)))
    result = []
    for x in values:
        require(x in unused, "matching is not bijective")
        result.append(unused.index(x))
        unused.remove(x)
    return result


def matching(values):
    return {"op": "matching", "digits": lehmer(values)}


def compose(left, right):
    """left after right, as actual finite functions."""
    return tuple(left[x] for x in right)


def inverse(p):
    result = [0] * len(p)
    for i, j in enumerate(p):
        result[j] = i
    return tuple(result)


def conjugate(p, q):
    return compose(p, compose(q, inverse(p)))


def _category(arrows, sizes):
    lookup = {(a["source"], a["target"], tuple(a["values"])): i for i, a in enumerate(arrows)}
    table = []
    for a in arrows:
        row = []
        for b in arrows:
            row.append(lookup[(a["source"], b["target"], compose(b["values"], a["values"]))]
                       if a["target"] == b["source"] else None)
        table.append(row)
    units = [lookup[(v, v, tuple(range(n)))] for v, n in enumerate(sizes)]
    return {"type": "category", "vertices": len(sizes), "source": [a["source"] for a in arrows],
            "target": [a["target"] for a in arrows], "units": units,
            "table": table, "arrows": arrows, "sizes": sizes}


def decode_term(term, depth=0):
    require(depth <= MAX_DEPTH, "term depth limit exceeded")
    require(type(term) is dict and type(term.get("op")) is str, "term must have an operator")
    op = term["op"]
    child = lambda t: decode_term(t, depth + 1)
    if op == "matching":
        record(term, ("op", "digits"))
        require(type(term["digits"]) is list, "matching digits must be a list")
        unused = list(range(len(term["digits"])))
        values = [unused.pop(index(d, len(unused))) for d in term["digits"]]
        return {"type": "map", "domain": len(values), "codomain": len(values), "values": values}
    if op == "fix":
        record(term, ("op", "point", "child"))
        require(term["child"].get("op") == "matching", "fix inserts into one matching")
        p = child(term["child"])
        n = p["domain"] + 1
        fixed = index(term["point"], n)
        remaining = [x for x in range(n) if x != fixed]
        values = [fixed] * n
        for i, x in enumerate(remaining):
            values[x] = remaining[p["values"][i]]
        return {"type": "map", "domain": n, "codomain": n, "values": values}
    if op == "family":
        record(term, ("op", "children"))
        require(type(term["children"]) is list and bool(term["children"]), "family is nonempty")
        children = [child(t) for t in term["children"]]
        n = children[0]["domain"]
        require(n > 0 and all(t["type"] == "map" and t["domain"] == t["codomain"] == n for t in children),
                "matching family must have a common nonempty degree")
        kinds = {t["op"] for t in term["children"]}
        require(kinds == {"matching"} or (kinds == {"fix"} and len(children) == n
                and all(t["point"] == i for i, t in enumerate(term["children"]))),
                "family admits free matchings or one diagonal fixed point per row")
        return {"type": "operation", "inputs": [len(children), n], "output": n,
                "table": [p["values"] for p in children]}
    if op == "overlay":
        record(term, ("op", "children"))
        require(type(term["children"]) is list and len(term["children"]) == 2,
                "overlay has two typed operation projections")
        values = [child(t) for t in term["children"]]
        require(all(v["type"] == "operation" for v in values), "overlay requires operations")
        first, second = values
        require(first["inputs"] == second["inputs"] and first["output"] == second["output"]
                and first["table"] == second["table"], "overlay projections do not have the same interpretation")
        return {k: first[k] for k in ("type", "inputs", "output", "table")}
    if op == "transpose":
        record(term, ("op", "child"))
        value = child(term["child"])
        require(value["type"] == "operation", "transpose requires binary operation")
        m, n = value["inputs"]
        return {"type": "operation", "inputs": [n, m], "output": value["output"],
                "table": [[value["table"][a][b] for a in range(m)] for b in range(n)]}
    if op == "saturate":
        record(term, ("op", "children"))
        require(type(term["children"]) is list and bool(term["children"]), "saturation needs seeds")
        require(all(t.get("op") == "matching" for t in term["children"]), "saturation seeds are matchings")
        values = [child(t) for t in term["children"]]
        n = values[0]["domain"]
        require(n > 0 and all(p["domain"] == n for p in values), "seed degrees disagree")
        seeds = {tuple(p["values"]) for p in values}
        require(len(seeds) == len(values), "duplicate seed matching")
        require(len(seeds) <= MAX_CLOSURE, "conjugation closure limit exceeded")
        actions = seeds | {inverse(p) for p in seeds}
        found, queue = set(seeds), sorted(seeds)
        while queue:
            q = queue.pop()
            for p in sorted(actions):
                r = conjugate(p, q)
                if r not in found:
                    require(len(found) < MAX_CLOSURE, "conjugation closure limit exceeded")
                    found.add(r)
                    queue.append(r)
        return {"type": "permutation_set", "degree": n, "permutations": [list(p) for p in sorted(found)]}
    if op == "conjugate":
        record(term, ("op", "child", "order"))
        require(term["child"].get("op") == "saturate", "conjugation domain must be saturated")
        value = child(term["child"])
        n = len(value["permutations"])
        order = permutation(term["order"], n)
        ps = [tuple(value["permutations"][i]) for i in order]
        lookup = {p: i for i, p in enumerate(ps)}
        return {"type": "operation", "inputs": [n, n], "output": n,
                "table": [[lookup[conjugate(p, q)] for q in ps] for p in ps],
                "permutations": [list(p) for p in ps], "degree": value["degree"]}
    if op == "quiver":
        record(term, ("op", "vertices", "source", "target"))
        v = nat(term["vertices"], True)
        require(type(term["source"]) is list and type(term["target"]) is list
                and len(term["source"]) == len(term["target"]) > 0, "quiver endpoints disagree")
        for x in term["source"] + term["target"]:
            index(x, v)
        return {"type": "quiver", "vertices": v, "source": term["source"], "target": term["target"]}
    if op == "pullback":
        record(term, ("op", "child"))
        require(term["child"].get("op") == "quiver", "pullback requires quiver endpoints")
        q = child(term["child"])
        m = len(q["source"])
        pairs = [[a, b] for a in range(m) for b in range(m) if q["target"][a] == q["source"][b]]
        return {**q, "type": "domain", "pairs": pairs, "units": None, "erase": False}
    if op == "mark_units":
        record(term, ("op", "child", "arrows"))
        require(term["child"].get("op") == "pullback", "unit marks require endpoint pullback")
        q = child(term["child"])
        units = term["arrows"]
        require(type(units) is list and len(units) == q["vertices"], "one unit mark per vertex")
        for v, a in enumerate(units):
            index(a, len(q["source"]))
            require(q["source"][a] == q["target"][a] == v, "unit mark is not a loop at its vertex")
        return {**q, "units": units}
    if op == "erase_units":
        record(term, ("op", "child"))
        require(term["child"].get("op") == "mark_units", "unit erasure requires unit marks")
        return {**child(term["child"]), "erase": True}
    if op == "choose":
        record(term, ("op", "child", "digits"))
        require(term["child"].get("op") in {"pullback", "mark_units", "erase_units"}, "choice requires dependent domain")
        q = child(term["child"])
        m = len(q["source"])
        require(type(term["digits"]) is list, "choices are dependent digits")
        table = [[None] * m for _ in range(m)]
        j = 0
        for a, b in q["pairs"]:
            if q["erase"] and a == q["units"][q["source"][a]]:
                out = b
            elif q["erase"] and b == q["units"][q["target"][b]]:
                out = a
            else:
                options = [c for c in range(m) if q["source"][c] == q["source"][a]
                           and q["target"][c] == q["target"][b]]
                require(j < len(term["digits"]), "missing dependent choice digit")
                out = options[index(term["digits"][j], len(options))]
                j += 1
            table[a][b] = out
        require(j == len(term["digits"]), "non-composable or reserved pair has a stored choice")
        return {"type": "category", "vertices": q["vertices"], "source": q["source"],
                "target": q["target"], "units": q["units"], "table": table}
    if op == "functions":
        record(term, ("op", "sizes", "generators"))
        sizes = term["sizes"]
        require(type(sizes) is list and bool(sizes), "function vertices are nonempty")
        for n in sizes:
            nat(n, True)
        require(type(term["generators"]) is list, "generators must be a list")
        seen = set()
        for a in term["generators"]:
            record(a, ("source", "target", "values"))
            s, t = index(a["source"], len(sizes)), index(a["target"], len(sizes))
            require(type(a["values"]) is list and len(a["values"]) == sizes[s], "map domain size mismatch")
            for x in a["values"]:
                index(x, sizes[t])
            key = (s, t, tuple(a["values"]))
            require(key not in seen, "duplicate generator map")
            seen.add(key)
        return {"type": "generators", "sizes": sizes, "arrows": term["generators"]}
    if op == "closure":
        record(term, ("op", "child"))
        require(term["child"].get("op") == "functions", "closure requires finite maps")
        f = child(term["child"])
        found = {(a["source"], a["target"], tuple(a["values"])) for a in f["arrows"]}
        found.update((v, v, tuple(range(n))) for v, n in enumerate(f["sizes"]))
        require(len(found) <= MAX_CLOSURE, "function closure limit exceeded")
        queue = sorted(found)
        while queue:
            a = queue.pop()
            for b in list(sorted(found)):
                candidates = []
                if a[1] == b[0]:
                    candidates.append((a[0], b[1], compose(b[2], a[2])))
                if b[1] == a[0]:
                    candidates.append((b[0], a[1], compose(a[2], b[2])))
                for c in candidates:
                    if c not in found:
                        require(len(found) < MAX_CLOSURE, "function closure limit exceeded")
                        found.add(c)
                        queue.append(c)
        arrows = [{"source": s, "target": t, "values": list(values)} for s, t, values in sorted(found)]
        return _category(arrows, f["sizes"])
    if op == "reindex":
        record(term, ("op", "child", "order"))
        require(term["child"].get("op") == "closure", "reindex requires closed finite functions")
        c = child(term["child"])
        order = permutation(term["order"], len(c["arrows"]))
        return _category([c["arrows"][i] for i in order], c["sizes"])
    raise ValueError("unknown combinator: " + op)


def operation_laws(table, output=None):
    m, n = len(table), len(table[0])
    output = n if output is None else output
    require(all(len(row) == n for row in table), "ragged operation")
    result = {"row_bijective": all(sorted(row) == list(range(output)) for row in table),
              "column_bijective": all(sorted(table[a][b] for a in range(m)) == list(range(output)) for b in range(n))}
    if m != n or n != output or any(type(x) is not int or not 0 <= x < n for row in table for x in row):
        return result
    T, R = table, range(n)
    result.update({
        "column_bijective": all(sorted(T[a][b] for a in R) == list(R) for b in R),
        "idempotent": all(T[a][a] == a for a in R),
        "commutative": all(T[a][b] == T[b][a] for a, b in product(R, repeat=2)),
        "associative": all(T[T[a][b]][c] == T[a][T[b][c]] for a, b, c in product(R, repeat=3)),
        "left_self_distributive": all(T[a][T[b][c]] == T[T[a][b]][T[a][c]] for a, b, c in product(R, repeat=3)),
        "right_self_distributive": all(T[T[a][b]][c] == T[T[a][c]][T[b][c]] for a, b, c in product(R, repeat=3)),
        "two_sided_identity": any(all(T[e][a] == T[a][e] == a for a in R) for e in R),
    })
    return result


def category_laws(c):
    s, t, T = c["source"], c["target"], c["table"]
    R = range(len(s))
    result = {
        "composable_domain": all((T[a][b] is not None) == (t[a] == s[b]) for a, b in product(R, repeat=2)),
        "endpoint_output": all(T[a][b] is None or (s[T[a][b]] == s[a] and t[T[a][b]] == t[b])
                               for a, b in product(R, repeat=2)),
        "associative": all(T[T[a][b]][d] == T[a][T[b][d]]
                           for a, b, d in product(R, repeat=3) if t[a] == s[b] and t[b] == s[d]),
    }
    if c["units"] is not None:
        result["identities"] = all(T[c["units"][s[a]]][a] == T[a][c["units"][t[a]]] == a for a in R)
    return result


def term_profile(term):
    value = decode_term(term)
    op = term["op"]
    if value["type"] == "operation":
        if op == "overlay":
            profiles = [term_profile(t) for t in term["children"]]
            absorbed = set().union(*(set(p["A"]) for p in profiles))
            schema = "overlay:" + json.dumps([p["schema"] for p in profiles], separators=(",", ":"))
        elif op == "transpose":
            child = term_profile(term["child"])
            swap = {"row_bijective": "column_bijective", "column_bijective": "row_bijective",
                    "left_self_distributive": "right_self_distributive", "right_self_distributive": "left_self_distributive"}
            absorbed = {swap.get(x, x) for x in child["A"]}
            schema = "opposite:" + child["schema"]
        elif op == "conjugate":
            absorbed = {"row_bijective", "idempotent", "left_self_distributive"}
            schema = "conjugation"
        else:
            fixed = term["children"][0]["op"] == "fix"
            absorbed = {"row_bijective"} | ({"idempotent"} if fixed else set())
            schema = "pointed_matching_family" if fixed else "matching_family"
        laws = list(OP_LAWS) if value["inputs"] == [value["output"]] * 2 else ["row_bijective", "column_bijective"]
        return {"schema": schema, "A": sorted(set(laws) & absorbed),
                "L": [], "E": sorted(set(laws) - absorbed)}
    if value["type"] == "category":
        laws = set(category_laws(value))
        absorbed = {"composable_domain", "endpoint_output"}
        if op in {"closure", "reindex"}:
            absorbed |= {"identities", "associative"}
            schema = "finite_function_closure"
        else:
            erased = term["child"]["op"] == "erase_units"
            if erased:
                absorbed.add("identities")
            schema = "unit_endpoint_choices" if erased else "endpoint_choices"
            if value["units"] is None:
                schema += "_unmarked"
        return {"schema": schema, "A": sorted(laws & absorbed), "L": [], "E": sorted(laws - absorbed)}
    raise ValueError("term is not a bound subject")


def family_term(table, fixed=False):
    children = []
    for i, row in enumerate(table):
        if fixed:
            require(row[i] == i, "cannot insert required diagonal point")
            remaining = [x for x in range(len(row)) if x != i]
            children.append({"op": "fix", "point": i,
                             "child": matching([remaining.index(row[x]) for x in remaining])})
        else:
            children.append(matching(row))
    return {"op": "family", "children": children}


def choice_term(source, target, table, units=None, erase=False, vertices=None):
    q = {"op": "quiver", "vertices": max(source + target) + 1 if vertices is None else vertices,
         "source": source, "target": target}
    domain = {"op": "pullback", "child": q}
    if units is not None:
        domain = {"op": "mark_units", "child": domain, "arrows": units}
    if erase:
        require(units is not None, "unit erasure needs anchors")
        domain = {"op": "erase_units", "child": domain}
    digits = []
    for a in range(len(source)):
        for b in range(len(source)):
            if target[a] != source[b]:
                require(table[a][b] is None, "value outside endpoint pullback")
                continue
            if erase and (a == units[source[a]] or b == units[target[b]]):
                required = b if a == units[source[a]] else a
                require(table[a][b] == required, "unit insertion not faithful")
                continue
            options = [c for c in range(len(source)) if source[c] == source[a] and target[c] == target[b]]
            require(table[a][b] in options, "value outside dependent output fiber")
            digits.append(options.index(table[a][b]))
    result = {"op": "choose", "child": domain, "digits": digits}
    decode_term(result)
    return result


def conjugation_term(table):
    require(all(sorted(row) == list(range(len(table))) for row in table), "conjugation requires translations")
    require(len({tuple(row) for row in table}) == len(table), "translation embedding is not injective")
    saturation = {"op": "saturate", "children": [matching(row) for row in table]}
    native = decode_term(saturation)["permutations"]
    require(len(native) == len(table), "translation orbit has extra elements")
    result = {"op": "conjugate", "child": saturation, "order": [native.index(row) for row in table]}
    require(decode_term(result)["table"] == table, "native conjugation is not this operation")
    return result


def regular_term(source, target, table, vertices=None):
    v = max(source + target) + 1 if vertices is None else vertices
    fibers = [[a for a, t in enumerate(target) if t == o] for o in range(v)]
    require(all(fibers), "incoming-arrow fibers must be nonempty")
    arrows = []
    for a, (s, t) in enumerate(zip(source, target)):
        values = []
        for h in fibers[s]:
            require(table[h][a] in fibers[t], "regular map output not in its endpoint fiber")
            values.append(fibers[t].index(table[h][a]))
        arrows.append({"source": s, "target": t, "values": values})
    closure = {"op": "closure", "child": {"op": "functions", "sizes": list(map(len, fibers)), "generators": arrows}}
    native = decode_term(closure)
    require(len(native["arrows"]) == len(arrows), "regular closure has extra arrows")
    result = {"op": "reindex", "child": closure, "order": [native["arrows"].index(a) for a in arrows]}
    require(decode_term(result)["table"] == table, "regular action is not faithful to composition")
    return result


def synthesize_terms(table, disabled=()):
    """Finite bottom-up closure of the disclosed operation productions."""
    disabled = set(disabled)
    results = []
    for opposite in (False, True):
        if opposite and "transpose" in disabled:
            continue
        t = [list(row) for row in zip(*table)] if opposite else table
        if "matching" not in disabled and "family" not in disabled:
            try:
                terms = [family_term(t)]
                if len(t) == len(t[0]) and "fix" not in disabled:
                    try:
                        terms.append(family_term(t, True))
                    except ValueError:
                        pass
                for term in terms:
                    results.append({"op": "transpose", "child": term} if opposite else term)
            except ValueError:
                pass
        if not {"matching", "saturate", "conjugate"} & disabled:
            try:
                term = conjugation_term(t)
                results.append({"op": "transpose", "child": term} if opposite else term)
            except ValueError:
                pass
    results = sorted(results, key=lambda x: json.dumps(x, sort_keys=True, separators=(",", ":")))
    if "overlay" not in disabled:
        leaves = list(results)
        for i, left in enumerate(leaves):
            A = set(term_profile(left)["A"])
            for right in leaves[i + 1:]:
                B = set(term_profile(right)["A"])
                if not A <= B and not B <= A:
                    term = {"op": "overlay", "children": [left, right]}
                    decode_term(term)
                    countercodes(term_profile(term)["schema"])
                    results.append(term)
    return sorted(results, key=lambda x: json.dumps(x, sort_keys=True, separators=(",", ":")))


def encode_schema(schema, T):
    if schema.startswith("overlay:"):
        return {"op": "overlay", "children": [encode_schema(s, T) for s in json.loads(schema[8:])]}
    if schema.startswith("opposite:"):
        return {"op": "transpose", "child": encode_schema(schema[9:], [list(row) for row in zip(*T)])}
    if schema == "conjugation":
        return conjugation_term(T)
    require(schema in {"matching_family", "pointed_matching_family"}, "not an operation schema")
    return family_term(T, schema == "pointed_matching_family")


def finite_witness_tables():
    """Disclosed input-independent configurations; not an input router."""
    yield [[0, 3, 1, 2], [2, 1, 3, 0], [3, 0, 2, 1], [1, 2, 0, 3]]
    yield [[0, 2, 1, 4, 3], [3, 1, 4, 2, 0], [4, 3, 2, 0, 1], [1, 4, 0, 3, 2], [2, 0, 3, 1, 4]]
    # Coordinates in Z/3 x Z/5: (x,a)*(y,b)=(2y-x,-a+mu(x-y)b).
    T = [[5 * ((2 * y - x) % 3) + ((-a + (2 if x == y else -1) * b) % 5)
          for y in range(3) for b in range(5)] for x in range(3) for a in range(5)]
    yield T
    yield [list(row) for row in zip(*T)]
    for n in (2, 3):
        for rows in product(list(permutations(range(n))), repeat=n):
            T = list(map(list, rows))
            yield T
            yield [list(row) for row in zip(*T)]


@lru_cache(None)
def countercodes(schema):
    """Construct complete witnesses for every E law of a parametric type."""
    if schema.startswith("overlay:"):
        witnesses = {}
        expected = None
        for T in finite_witness_tables():
            try:
                term = encode_schema(schema, T)
                value = decode_term(term)
            except (ValueError, KeyError):
                continue
            if expected is None:
                expected = set(term_profile(term)["E"])
            facts = operation_laws(value["table"], value["output"])
            for law in expected - witnesses.keys():
                if not facts[law]:
                    witnesses[law] = term
            if expected == witnesses.keys():
                return witnesses
        raise ValueError("the disclosed witness constructor cannot certify this overlay ledger")
    if schema.startswith("opposite:"):
        base = countercodes(schema.split(":", 1)[1])
        swap = {"row_bijective": "column_bijective", "column_bijective": "row_bijective",
                "left_self_distributive": "right_self_distributive", "right_self_distributive": "left_self_distributive"}
        return {swap.get(law, law): {"op": "transpose", "child": term} for law, term in base.items()}
    if schema == "finite_function_closure":
        return {}
    if schema.startswith("endpoint_choices") or schema == "unit_endpoint_choices":
        marked = not schema.endswith("unmarked")
        erased = schema == "unit_endpoint_choices"
        tables = ([[0, 1, 2], [1, 1, 0], [2, 0, 0]],) if erased else (
            [[0, 0], [0, 0]], [[0, 0], [1, 0]])
        witnesses = {}
        for T in tables:
            n = len(T)
            term = choice_term([0] * n, [0] * n, T, [0] if marked else None, erased)
            for law in term_profile(term)["E"]:
                if not category_laws(decode_term(term))[law]:
                    witnesses.setdefault(law, term)
        require(set(witnesses) == set(term_profile(term)["E"]), "missing category countercode")
        return witnesses
    if schema == "conjugation":
        T = [[0, 1, 2, 3], [0, 1, 3, 2], [0, 3, 2, 1], [0, 2, 1, 3]]
        term = conjugation_term(T)
        laws = operation_laws(T)
        require(all(not laws[law] for law in term_profile(term)["E"]), "incomplete conjugation witness")
        return {law: term for law in term_profile(term)["E"]}
    require(schema in {"matching_family", "pointed_matching_family"}, "unknown countercode type")
    fixed = schema == "pointed_matching_family"
    witnesses, expected = {}, None
    for n in (2, 3, 4):
        options = [[p for p in permutations(range(n)) if not fixed or p[i] == i] for i in range(n)]
        for rows in product(*options):
            T = list(map(list, rows))
            laws = operation_laws(T)
            term = family_term(T, fixed)
            if expected is None:
                expected = set(term_profile(term)["E"])
            for law in expected - witnesses.keys():
                if not laws[law]:
                    witnesses[law] = term
            if witnesses.keys() == expected:
                return witnesses
    raise ValueError("countercode search exhausted without coverage")


def ledger(term, homogeneous=True):
    value, profile = decode_term(term), term_profile(term)
    if value["type"] == "operation":
        actual = operation_laws(value["table"], value["output"])
        if not homogeneous:
            applicable = (set(profile["A"]) | set(profile["E"])) & {"row_bijective", "column_bijective"}
        else:
            applicable = set(OP_LAWS)
    else:
        actual = category_laws(value)
        applicable = set(actual)
    witnesses = countercodes(profile["schema"])
    entries = []
    for law in sorted(applicable):
        enforcement = "A" if law in profile["A"] else "E"
        require(enforcement != "A" or actual[law], "universal proof contradicted by decoded term")
        entry = {"law": law, "status": enforcement, "holds": actual[law],
                 "rule": profile["schema"] if enforcement == "A" else "finite_countercode"}
        if enforcement == "E":
            witness = witnesses[law]
            w = decode_term(witness)
            require(term_profile(witness)["schema"] == profile["schema"], "countercode changes type")
            facts = operation_laws(w["table"]) if w["type"] == "operation" else category_laws(w)
            require(not facts[law], "countercode does not refute declared law")
            entry["countercode"] = witness
        entries.append(entry)
    return {"schema": profile["schema"], "parameter_scope": "all finite sizes admitted by this parametric type",
            "entries": entries, "L": [], "qualifies": any(e["status"] == "A" for e in entries)}
