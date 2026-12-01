"""Transparent lowering of the pinned layouts to reusable finite primitives.

The interpreter below never dispatches on a legacy grammar. Only the compiler
does, and its output exposes every stored scalar and every composition node.
"""
from itertools import product
from kernel import decode_term, require, record, index, nat

PRIMITIVES = ("cells", "unordered", "tensor", "transport", "partition", "fibre",
              "ranked_edges", "reach", "distinct_masks", "inclusion", "upper",
              "preimage", "mirror", "bit_injection", "hamming", "equal_value", "diagnostic")


def addresses(domain):
    if domain["op"] == "power":
        record(domain, ("op", "n", "arity"))
        return list(product(range(nat(domain["n"], True)), repeat=nat(domain["arity"])))
    if domain["op"] == "rectangle":
        record(domain, ("op", "sizes"))
        require(type(domain["sizes"]) is list, "rectangle sizes")
        return list(product(*(range(nat(n, True)) for n in domain["sizes"])))
    if domain["op"] == "pairs":
        record(domain, ("op", "n", "strict"))
        require(type(domain["strict"]) is bool, "strict-pair flag")
        n = nat(domain["n"], True)
        return [(a, b) for a in range(n) for b in range(a + domain["strict"], n)]
    raise ValueError("unknown address constructor")


def dimensions(domain):
    return ([domain["n"]] * domain["arity"] if domain["op"] == "power" else
            domain["sizes"] if domain["op"] == "rectangle" else [domain["n"], domain["n"]])


def _fun(dims, output, values):
    return {"type": "function", "inputs": dims, "output": output, "values": values}


def interpret(term):
    op = term["op"]
    if op in {"family", "transpose", "overlay", "conjugate"}:
        v = decode_term(term)
        return _fun(v["inputs"], {"finite": v["output"]}, {(a, b): x for a, row in enumerate(v["table"]) for b, x in enumerate(row)})
    if op == "cells":
        record(term, ("op", "domain", "output", "values"))
        keys = addresses(term["domain"])
        output = term["output"]
        require(type(term["values"]) is list and len(term["values"]) == len(keys), "one scalar per address")
        for value in term["values"]:
            if type(output) is dict:
                record(output, ("finite",))
                index(value, nat(output["finite"], True))
            elif output == "boolean":
                require(type(value) is bool, "boolean cell")
            elif output == "positive":
                nat(value, True)
            elif output == "natural":
                nat(value)
            else:
                raise ValueError("unknown scalar type")
        return _fun(dimensions(term["domain"]), output, dict(zip(keys, term["values"])))
    if op == "unordered":
        record(term, ("op", "child"))
        f = interpret(term["child"])
        n, m = f["inputs"]
        require(n == m and set(f["values"]) == {(a, b) for a in range(n) for b in range(a, n)}, "upper-pair function")
        return _fun([n, n], f["output"], {(a, b): f["values"][tuple(sorted((a, b)))] for a, b in product(range(n), repeat=2)})
    if op == "tensor":
        record(term, ("op", "children"))
        require(len(term["children"]) == 2, "binary tensor")
        fs = [interpret(t) for t in term["children"]]
        require(len(fs[0]["inputs"]) == len(fs[1]["inputs"]), "tensor arities differ")
        require(all(type(f["output"]) is dict and set(f["output"]) == {"finite"}
                    and f["inputs"] == [f["output"]["finite"]] * len(f["inputs"]) for f in fs), "homogeneous tensor factors")
        sizes = [f["output"]["finite"] for f in fs]
        arity = len(fs[0]["inputs"])
        coords = list(product(*(range(n) for n in sizes)))
        values = {}
        for args in product(coords, repeat=arity):
            values[args] = tuple(f["values"][tuple(a[i] for a in args)] for i, f in enumerate(fs))
        return {"type": "tensor", "dimensions": sizes, "arity": arity, "values": values}
    if op == "transport":
        record(term, ("op", "coordinates", "child"))
        f = interpret(term["child"])
        require(f["type"] == "tensor", "transport requires coordinate product")
        coords = term["coordinates"]
        expected = list(product(*(range(n) for n in f["dimensions"])))
        require(type(coords) is list and all(type(c) is list and all(type(x) is int for x in c) for c in coords)
                and sorted(map(tuple, coords)) == expected, "coordinate map must be a full product bijection")
        inverse = {tuple(c): i for i, c in enumerate(coords)}
        n = len(coords)
        values = {args: inverse[f["values"][tuple(tuple(coords[a]) for a in args)]]
                  for args in product(range(n), repeat=f["arity"])}
        return _fun([n] * f["arity"], {"finite": n}, values)
    if op == "partition":
        record(term, ("op", "blocks"))
        blocks = term["blocks"]
        require(type(blocks) is list and bool(blocks) and all(type(b) is list and b for b in blocks), "nonempty partition blocks")
        n = sum(map(len, blocks))
        require(all(all(type(x) is int for x in b) and b == sorted(set(b)) for b in blocks)
                and sorted(x for b in blocks for x in b) == list(range(n)), "blocks partition finite set")
        projection = [0] * n
        for i, block in enumerate(blocks):
            for x in block:
                projection[x] = i
        return {"type": "partition", "blocks": blocks, "projection": projection}
    if op == "fibre":
        record(term, ("op", "partition", "quotient", "residual"))
        p, q, r = interpret(term["partition"]), interpret(term["quotient"]), interpret(term["residual"])
        blocks, pi = p["blocks"], p["projection"]
        require(q["output"] == {"finite": len(blocks)} and q["inputs"] == [len(blocks)] * len(r["inputs"])
                and r["inputs"] == [len(pi)] * len(r["inputs"]), "dependent fibre signatures")
        values = {}
        for args, digit in r["values"].items():
            block = blocks[q["values"][tuple(pi[a] for a in args)]]
            values[args] = block[index(digit, len(block))]
        return _fun(r["inputs"], {"finite": len(pi)}, values)
    if op == "ranked_edges":
        record(term, ("op", "heights", "edges"))
        heights, edges = term["heights"], term["edges"]
        require(type(heights) is list and bool(heights) and all(type(h) is int for h in heights), "integer height per vertex")
        require(type(edges) is list and all(type(e) is list and len(e) == 2 for e in edges), "edge pairs")
        for a, b in edges:
            index(a, len(heights)); index(b, len(heights))
            require(heights[a] < heights[b], "edge must rise in height")
        require(edges == sorted(map(list, set(map(tuple, edges)))), "distinct sorted edges")
        return {"type": "graph", "n": len(heights), "edges": edges}
    if op == "reach":
        record(term, ("op", "child"))
        g = interpret(term["child"])
        require(term["child"]["op"] == "ranked_edges", "acyclic reachability requires ranked edges")
        n = g["n"]
        pairs = {(i, i) for i in range(n)} | set(map(tuple, g["edges"]))
        for k in range(n):
            pairs |= {(i, j) for i, j in product(range(n), repeat=2) if (i, k) in pairs and (k, j) in pairs}
        return _fun([n, n], "boolean", {(i, j): (i, j) in pairs for i, j in product(range(n), repeat=2)})
    if op == "distinct_masks":
        record(term, ("op", "sites", "masks"))
        n = nat(term["sites"], True)
        masks = term["masks"]
        require(type(masks) is list and bool(masks), "mask list")
        for mask in masks:
            require(type(mask) is list and bool(mask) and all(type(x) is int for x in mask) and mask == sorted(set(mask)), "nonempty mask")
            for x in mask:
                index(x, n)
        require(len(set(map(tuple, masks))) == len(masks), "distinct masks required")
        return {"type": "masks", "masks": masks}
    if op == "inclusion":
        record(term, ("op", "child"))
        v = interpret(term["child"])
        require(v["type"] == "masks", "inclusion requires masks")
        sets = list(map(set, v["masks"]))
        return _fun([len(sets)] * 2, "boolean", {(i, j): a <= b for i, a in enumerate(sets) for j, b in enumerate(sets)})
    if op == "upper":
        record(term, ("op", "order", "generators"))
        p = interpret(term["order"])
        n = p["inputs"][0]
        require(term["order"]["op"] in {"reach", "inclusion"}, "upper closure requires native order")
        generators = term["generators"]
        require(type(generators) is list and bool(generators), "generator family")
        for mask in generators:
            require(type(mask) is list and all(type(x) is int for x in mask) and mask == sorted(set(mask)), "generator subset")
            for x in mask:
                index(x, n)
        return _fun([n, len(generators)], "boolean", {(x, u): any(p["values"][(g, x)] for g in mask)
                    for x in range(n) for u, mask in enumerate(generators)})
    if op == "preimage":
        record(term, ("op", "partition", "child"))
        p, f = interpret(term["partition"]), interpret(term["child"])
        require(len(f["inputs"]) == 2 and f["inputs"][0] == len(p["blocks"]), "partition preimage signature")
        return _fun([len(p["projection"]), f["inputs"][1]], f["output"],
                    {(a, b): f["values"][(c, b)] for a, c in enumerate(p["projection"]) for b in range(f["inputs"][1])})
    if op == "mirror":
        record(term, ("op", "diagonal", "child"))
        f = interpret(term["child"])
        n, m = f["inputs"]
        require(n == m and set(f["values"]) == {(a, b) for a in range(n) for b in range(a + 1, n)}, "strict unordered addresses")
        require((f["output"] == "boolean" and type(term["diagonal"]) is bool) or
                (f["output"] == "positive" and type(term["diagonal"]) is int and term["diagonal"] == 0), "mirror diagonal type")
        output = "natural" if f["output"] == "positive" else f["output"]
        return _fun([n, n], output, {(a, b): term["diagonal"] if a == b else f["values"][tuple(sorted((a, b)))]
                                        for a, b in product(range(n), repeat=2)})
    if op == "bit_injection":
        record(term, ("op", "bits"))
        bits = term["bits"]
        require(type(bits) is list and bool(bits) and type(bits[0]) is list and bool(bits[0]), "nonempty bit rows")
        d = len(bits[0])
        require(all(type(row) is list and len(row) == d and all(type(x) is int and x in (0, 1) for x in row) for row in bits)
                and len(set(map(tuple, bits))) == len(bits), "injective binary coordinates")
        return {"type": "bits", "bits": bits}
    if op == "hamming":
        record(term, ("op", "child"))
        bits = interpret(term["child"])["bits"]
        n = len(bits)
        return _fun([n, n], "natural", {(a, b): sum(x != y for x, y in zip(bits[a], bits[b])) for a, b in product(range(n), repeat=2)})
    if op == "equal_value":
        record(term, ("op", "value", "child"))
        f = interpret(term["child"])
        require(type(term["value"]) is int, "equality constant must be integer")
        return _fun(f["inputs"], "boolean", {a: v == term["value"] for a, v in f["values"].items()})
    if op == "diagnostic":
        record(term, ("op", "values"))
        require(type(term["values"]) is list and all(type(v) is bool for v in term["values"]), "diagnostic bits")
        return {"type": "unbound", "values": term["values"]}
    raise ValueError("unknown finite primitive: " + op)


def cells(n, arity, entries, output=None, unordered=False, strict=False, field="value"):
    domain = {"op": "pairs", "n": n, "strict": strict} if unordered else {"op": "power", "n": n, "arity": arity}
    values = {tuple(row["args"]): row[field] for row in entries}
    return {"op": "cells", "domain": domain, "output": {"finite": n} if output is None else output,
            "values": [values[a] for a in addresses(domain)]}


def compile_scene(scene):
    kind, code = scene["substrate"], scene["code"]
    operations, relations, auxiliary = [], [], []
    def bind_operation(symbol, sort, term):
        operations.append({"symbol": symbol, "sort": sort, "term": term})
    if kind in {"raw_table", "symmetric_table"}:
        for op in code["ops"]:
            term = cells(code["n"], op["arity"], op["entries"], unordered=op["mode"] == "symmetric")
            if op["mode"] == "symmetric":
                term = {"op": "unordered", "child": term}
            bind_operation(op["symbol"], code["sort"], term)
    elif kind in {"latin_table", "translation_matching"}:
        term = {"op": "family", "children": [{"op": "matching", "digits": row} for row in code["lehmer"]]}
        bind_operation(code["operation"], code["sort"], term)
    elif kind == "product_grid":
        for op in code["ops"]:
            factors = [cells(n, op["arity"], entries) for n, entries in zip(code["dimensions"], op["factors"])]
            if op["arity"] == 0:
                # Nullary products are the same coordinate transport, with no inputs.
                factors = [cells(n, 0, entries) for n, entries in zip(code["dimensions"], op["factors"])]
            bind_operation(op["symbol"], code["sort"], {"op": "transport", "coordinates": code["coordinates"],
                                                       "child": {"op": "tensor", "children": factors}})
    elif kind == "fiber_bundle":
        p = {"op": "partition", "blocks": code["blocks"]}
        for op in code["ops"]:
            bind_operation(op["symbol"], code["sort"], {"op": "fibre", "partition": p,
                "quotient": cells(len(code["blocks"]), op["arity"], op["quotient"]),
                "residual": cells(code["n"], op["arity"], op["residuals"], "natural", field="index")})
    elif kind in {"order_hasse", "order_regions"}:
        p = {"op": "partition", "blocks": code["classes"]}
        order = ({"op": "reach", "child": {"op": "ranked_edges", "heights": code["heights"], "edges": code["edges"]}}
                 if kind == "order_hasse" else {"op": "inclusion", "child": {"op": "distinct_masks", "sites": code["site_count"], "masks": code["masks"]}})
        term = {"op": "preimage", "partition": p, "child": {"op": "upper", "order": order, "generators": code["generators"]}}
        relations.append({"symbol": code["relation"], "sorts": code["sorts"], "term": term})
        auxiliary.append({"name": "native_order", "term": order})
    elif kind == "simple_graph":
        edges = set(map(tuple, code["edges"]))
        domain = {"op": "pairs", "n": code["n"], "strict": True}
        term = {"op": "mirror", "diagonal": False, "child": {"op": "cells", "domain": domain,
                "output": "boolean", "values": [a in edges for a in addresses(domain)]}}
        relations.append({"symbol": code["relation"], "sorts": [code["sort"]] * 2, "term": term})
    elif kind in {"cut_panel", "symmetric_distance"}:
        dist = ({"op": "hamming", "child": {"op": "bit_injection", "bits": code["bits"]}} if kind == "cut_panel"
                else {"op": "mirror", "diagonal": 0, "child": cells(code["n"], 2, code["entries"], "positive", True, True)})
        relations.append({"symbol": code["relation"], "sorts": [code["sort"]] * 2,
                          "term": {"op": "equal_value", "value": 1, "child": dist}})
        auxiliary.append({"name": "native_distance", "term": dist})
    elif kind == "raw_matrix":
        relations.append({"symbol": code["relation"], "sorts": code["sorts"], "term": {
            "op": "cells", "domain": {"op": "rectangle", "sizes": [code["rows"], code["columns"]]},
            "output": "boolean", "values": [v for row in code["values"] for v in row]}})
    elif kind == "sign_rail":
        auxiliary.append({"name": "nonqualifying_diagnostic", "term": {"op": "diagnostic", "values": code["values"]}})
    else:
        raise ValueError("unknown compatibility compiler")
    return {"operations": operations, "relations": relations, "auxiliary": auxiliary}


def check_faithfulness(S, expansion):
    for binding in expansion["operations"]:
        f = interpret(binding["term"])
        raw = S["operations"][binding["symbol"]]
        require(raw["inputs"] == [binding["sort"]] * len(f["inputs"]) and raw["output"] == binding["sort"], "operation binding types")
        require(f["values"] == {tuple(row["args"]): row["value"] for row in raw["table"]}, "expanded operation is not faithful")
    for binding in expansion["relations"]:
        f = interpret(binding["term"])
        raw = S["relations"][binding["symbol"]]
        require(raw["sorts"] == binding["sorts"] and f["output"] == "boolean", "relation binding types")
        require({a for a, v in f["values"].items() if v} == set(map(tuple, raw["tuples"])), "expanded relation is not faithful")
    for binding in expansion["auxiliary"]:
        interpret(binding["term"])
    return True


def operators(value):
    result = set()
    if type(value) is dict:
        if "op" in value:
            result.add(value["op"])
        for child in value.values():
            result |= operators(child)
    elif type(value) is list:
        for child in value:
            result |= operators(child)
    return result


def law_type(kind, code, scope):
    """Parametric law signature; dimensions and symbol spellings are not fixed."""
    result = [kind]
    if "operation" in scope:
        if "ops" in code:
            op = next(o for o in code["ops"] if o["symbol"] == scope["operation"])
            result += [op["arity"]]
            if "mode" in op:
                result += [op["mode"]]
        else:
            result += [2]
    if kind == "cut_panel":
        result += [len(code["bits"]) == 2 ** len(code["bits"][0])]
    return result


def complete_ledger(scene, bank):
    kind, code, old = scene["substrate"], scene["code"], scene["ledger"]
    entries = [{"law": e["law"], "scope": e["scope"], "status": "A", "holds": e["holds"],
                "rule": e["proof_rule"]} for e in old["absorbed"]]
    for e in old["external"]:
        evidence = None
        if not e["holds"]:
            evidence = {"law": e["law"], "scope": e["scope"], "code": code, "kind": kind}
        else:
            for w in old["illegal_states"]["admitted"]:
                if w["law"] == e["law"] and w["scope"] == e["scope"]:
                    evidence = {"law": e["law"], "scope": e["scope"], "code": w["code"], "kind": kind}
                    break
        if evidence is None:
            target = law_type(kind, code, e["scope"])
            for w in bank:
                if w["law"] == e["law"] and law_type(w["kind"], w["code"], w["scope"]) == target:
                    evidence = w
                    break
        require(evidence is not None, "no certified countercode for inherited parametric law")
        counter_expansion = compile_scene({"substrate": kind, "code": evidence["code"]})
        entries.append({"law": e["law"], "scope": e["scope"], "status": "E", "holds": e["holds"],
                        "rule": "finite_countercode", "countercode": {
                            "kind": kind, "code": evidence["code"], "scope": evidence["scope"], "expansion": counter_expansion}})
    return {"entries": sorted(entries, key=lambda e: (e["law"], str(sorted(e["scope"].items())))),
            "parameter_scope": "the same primitive grammar and law signature, across finite parameter sizes",
            "qualifies": old["qualifies"], "L": []}
