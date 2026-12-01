"""Independent validation of transparent Q55 grammar expansions.

This source is concatenated after the pinned standalone checker and the Q59
checker extension.  It imports no synthesizer, kernel, compiler, or renderer.
Its public checks are x_check_expansions and x_check_expansion_ledgers.
The original scene has already passed the pinned checker's validation.
"""

import itertools
import json


_XE_OPERATION_GRAMMARS = frozenset({
    "raw_table", "symmetric_table", "latin_table", "translation_matching",
    "product_grid", "fiber_bundle",
})
_XE_RELATION_GRAMMARS = frozenset({
    "order_hasse", "order_regions", "simple_graph", "cut_panel",
    "symmetric_distance", "raw_matrix",
})
_XE_PARAMETER_SCOPE = (
    "the same primitive grammar and law signature, across finite parameter sizes"
)


def _xe_require(condition, message):
    if not condition:
        error = globals().get("CheckError", ValueError)
        raise error("expansion: " + message)


def _xe_fields(value, fields, context):
    _xe_require(type(value) is dict and set(value) == set(fields),
                context + " has incorrect fields")


def _xe_exact(first, second, context):
    a = json.dumps(first, sort_keys=True, separators=(",", ":"), allow_nan=False)
    b = json.dumps(second, sort_keys=True, separators=(",", ":"), allow_nan=False)
    _xe_require(a == b, context + " differs from independent recomputation")


def _xe_nat(value, positive=False):
    _xe_require(type(value) is int and value >= int(positive), "invalid finite cardinality or index")
    return value


def _xe_index(value, bound):
    _xe_require(type(value) is int and 0 <= value < bound, "finite index outside its type")
    return value


def _xe_array(value, context):
    _xe_require(type(value) is list, context + " must be an array")
    return value


def _xe_copy(value):
    return json.loads(json.dumps(value, allow_nan=False))


def _xe_addresses(domain):
    _xe_require(type(domain) is dict and type(domain.get("op")) is str, "invalid address expression")
    tag = domain["op"]
    if tag == "power":
        _xe_fields(domain, ("op", "n", "arity"), "power address")
        n = _xe_nat(domain["n"], True)
        arity = _xe_nat(domain["arity"])
        dims = [n] * arity
        return dims, list(itertools.product(range(n), repeat=arity))
    if tag == "rectangle":
        _xe_fields(domain, ("op", "sizes"), "rectangle address")
        dims = [_xe_nat(n, True) for n in _xe_array(domain["sizes"], "rectangle sizes")]
        return dims, list(itertools.product(*(range(n) for n in dims)))
    if tag == "pairs":
        _xe_fields(domain, ("op", "n", "strict"), "unordered address")
        n = _xe_nat(domain["n"], True)
        _xe_require(type(domain["strict"]) is bool, "strictness must be Boolean")
        start = 1 if domain["strict"] else 0
        return [n, n], [(a, b) for a in range(n) for b in range(a + start, n)]
    _xe_require(False, "unknown address constructor")


def _xe_cells(size, arity, entries, output=None, unordered=False, strict=False, field="value"):
    domain = ({"op": "pairs", "n": size, "strict": strict} if unordered else
              {"op": "power", "n": size, "arity": arity})
    values = {}
    for row in entries:
        address = tuple(row["args"])
        _xe_require(address not in values, "duplicate source cell address")
        values[address] = row[field]
    _, order = _xe_addresses(domain)
    _xe_require(set(values) == set(order), "source cells do not have the required address set")
    return {"op": "cells", "domain": domain,
            "output": {"finite": size} if output is None else output,
            "values": [_xe_copy(values[address]) for address in order]}


def x_compile_scene(scene):
    """Recompute the exact disclosed primitive expansion without using its compiler."""
    grammar, data = scene["substrate"], scene["code"]
    result = {"operations": [], "relations": [], "auxiliary": []}

    def operation(symbol, sort, term):
        result["operations"].append({"symbol": symbol, "sort": sort, "term": term})

    def relation(symbol, sorts, term):
        result["relations"].append({"symbol": symbol, "sorts": _xe_copy(sorts), "term": term})

    def auxiliary(name, term):
        result["auxiliary"].append({"name": name, "term": term})

    if grammar in ("raw_table", "symmetric_table"):
        for record in data["ops"]:
            symmetric = record["mode"] == "symmetric"
            expression = _xe_cells(data["n"], record["arity"], record["entries"], unordered=symmetric)
            if symmetric:
                expression = {"op": "unordered", "child": expression}
            operation(record["symbol"], data["sort"], expression)
    elif grammar in ("latin_table", "translation_matching"):
        children = [{"op": "matching", "digits": _xe_copy(digits)} for digits in data["lehmer"]]
        operation(data["operation"], data["sort"], {"op": "family", "children": children})
    elif grammar == "product_grid":
        for record in data["ops"]:
            _xe_require(len(data["dimensions"]) == len(record["factors"]) == 2,
                        "the product expansion requires exactly two coordinate factors")
            factors = [_xe_cells(n, record["arity"], rows)
                       for n, rows in zip(data["dimensions"], record["factors"])]
            operation(record["symbol"], data["sort"], {
                "op": "transport", "coordinates": _xe_copy(data["coordinates"]),
                "child": {"op": "tensor", "children": factors},
            })
    elif grammar == "fiber_bundle":
        partition = {"op": "partition", "blocks": _xe_copy(data["blocks"])}
        for record in data["ops"]:
            quotient = _xe_cells(len(data["blocks"]), record["arity"], record["quotient"])
            residual = _xe_cells(data["n"], record["arity"], record["residuals"],
                                 output="natural", field="index")
            operation(record["symbol"], data["sort"], {
                "op": "fibre", "partition": _xe_copy(partition),
                "quotient": quotient, "residual": residual,
            })
    elif grammar in ("order_hasse", "order_regions"):
        if grammar == "order_hasse":
            order = {"op": "reach", "child": {
                "op": "ranked_edges", "heights": _xe_copy(data["heights"]),
                "edges": _xe_copy(data["edges"]),
            }}
        else:
            order = {"op": "inclusion", "child": {
                "op": "distinct_masks", "sites": data["site_count"], "masks": _xe_copy(data["masks"]),
            }}
        incidence = {"op": "preimage",
                     "partition": {"op": "partition", "blocks": _xe_copy(data["classes"])},
                     "child": {"op": "upper", "order": _xe_copy(order),
                               "generators": _xe_copy(data["generators"])}}
        relation(data["relation"], data["sorts"], incidence)
        auxiliary("native_order", order)
    elif grammar == "simple_graph":
        domain = {"op": "pairs", "n": data["n"], "strict": True}
        _, addresses = _xe_addresses(domain)
        edges = set(map(tuple, data["edges"]))
        expression = {"op": "mirror", "diagonal": False, "child": {
            "op": "cells", "domain": domain, "output": "boolean",
            "values": [address in edges for address in addresses],
        }}
        relation(data["relation"], [data["sort"], data["sort"]], expression)
    elif grammar in ("cut_panel", "symmetric_distance"):
        if grammar == "cut_panel":
            distance = {"op": "hamming", "child": {
                "op": "bit_injection", "bits": _xe_copy(data["bits"]),
            }}
        else:
            distance = {"op": "mirror", "diagonal": 0,
                        "child": _xe_cells(data["n"], 2, data["entries"], output="positive",
                                           unordered=True, strict=True)}
        relation(data["relation"], [data["sort"], data["sort"]],
                 {"op": "equal_value", "value": 1, "child": _xe_copy(distance)})
        auxiliary("native_distance", distance)
    elif grammar == "raw_matrix":
        relation(data["relation"], data["sorts"], {
            "op": "cells", "domain": {"op": "rectangle", "sizes": [data["rows"], data["columns"]]},
            "output": "boolean", "values": [entry for row in data["values"] for entry in row],
        })
    elif grammar == "sign_rail":
        auxiliary("nonqualifying_diagnostic", {"op": "diagnostic", "values": _xe_copy(data["values"])})
    else:
        _xe_require(False, "unknown inherited grammar")
    return result


def _xe_function(inputs, output, values):
    return {"type": "function", "inputs": list(inputs), "output": output, "values": values}


def _xe_expect_function(value):
    _xe_require(type(value) is dict and value.get("type") == "function", "a decoded function is required")
    return value


def x_interpret_expansion(term, depth=0):
    """Decode the generic expansion AST independently of both production decoders."""
    _xe_require(depth <= 64, "primitive expression is too deep")
    _xe_require(type(term) is dict and type(term.get("op")) is str, "malformed primitive expression")
    tag = term["op"]

    def sub(value):
        return x_interpret_expansion(value, depth + 1)

    if tag == "cells":
        _xe_fields(term, ("op", "domain", "output", "values"), "cells primitive")
        dimensions, arguments = _xe_addresses(term["domain"])
        values = _xe_array(term["values"], "cell values")
        _xe_require(len(values) == len(arguments), "one cell value is required at each address")
        output = term["output"]
        if type(output) is dict:
            _xe_fields(output, ("finite",), "finite scalar type")
            size = _xe_nat(output["finite"], True)
            for value in values:
                _xe_index(value, size)
        else:
            _xe_require(output in ("boolean", "natural", "positive"), "unknown scalar type")
            for value in values:
                if output == "boolean":
                    _xe_require(type(value) is bool, "a Boolean cell has a non-Boolean value")
                else:
                    _xe_nat(value, output == "positive")
        return _xe_function(dimensions, _xe_copy(output), dict(zip(arguments, values)))

    if tag == "matching":
        _xe_fields(term, ("op", "digits"), "matching primitive")
        digits = _xe_array(term["digits"], "deletion digits")
        available, permutation = list(range(len(digits))), []
        for digit in digits:
            permutation.append(available.pop(_xe_index(digit, len(available))))
        return {"type": "map", "values": permutation}

    if tag == "fix":
        _xe_fields(term, ("op", "point", "child"), "fixed-point insertion")
        _xe_require(term["child"].get("op") == "matching", "fixed-point insertion needs a matching")
        child = sub(term["child"])
        size = len(child["values"]) + 1
        point = _xe_index(term["point"], size)
        remaining = [i for i in range(size) if i != point]
        permutation = [point] * size
        for i, value in enumerate(child["values"]):
            permutation[remaining[i]] = remaining[value]
        return {"type": "map", "values": permutation}

    if tag == "family":
        _xe_fields(term, ("op", "children"), "matching family")
        children = _xe_array(term["children"], "family children")
        _xe_require(bool(children), "matching family must be nonempty")
        decoded = [sub(child) for child in children]
        _xe_require(all(child.get("type") == "map" for child in decoded), "family children must be maps")
        size = len(decoded[0]["values"])
        _xe_require(size > 0 and all(len(child["values"]) == size for child in decoded),
                    "matching family has unequal or empty degrees")
        forms = {child["op"] for child in children}
        _xe_require(forms == {"matching"} or
                    (forms == {"fix"} and len(children) == size
                     and all(child["point"] == i for i, child in enumerate(children))),
                    "family fixed points do not follow its argument indices")
        return _xe_function([len(children), size], {"finite": size},
                            {(a, b): child["values"][b] for a, child in enumerate(decoded) for b in range(size)})

    if tag == "unordered":
        _xe_fields(term, ("op", "child"), "unordered extension")
        function = _xe_expect_function(sub(term["child"]))
        _xe_require(len(function["inputs"]) == 2 and function["inputs"][0] == function["inputs"][1],
                    "unordered extension needs a square domain")
        n = function["inputs"][0]
        upper = {(a, b) for a in range(n) for b in range(a, n)}
        _xe_require(set(function["values"]) == upper, "unordered addresses must include exactly one half")
        return _xe_function([n, n], function["output"],
                            {(a, b): function["values"][min(a, b), max(a, b)]
                             for a in range(n) for b in range(n)})

    if tag == "tensor":
        _xe_fields(term, ("op", "children"), "coordinate tensor")
        children = _xe_array(term["children"], "tensor children")
        _xe_require(len(children) == 2, "coordinate tensor must have two factors")
        factors = [_xe_expect_function(sub(child)) for child in children]
        arity = len(factors[0]["inputs"])
        _xe_require(len(factors[1]["inputs"]) == arity, "coordinate tensor factor arities disagree")
        sizes = []
        for factor in factors:
            _xe_fields(factor["output"], ("finite",), "coordinate factor result")
            n = _xe_nat(factor["output"]["finite"], True)
            _xe_require(factor["inputs"] == [n] * arity, "coordinate factor must be homogeneous")
            _xe_require(set(factor["values"]) == set(itertools.product(range(n), repeat=arity)),
                        "coordinate factor is not total")
            sizes.append(n)
        coordinates = list(itertools.product(*(range(n) for n in sizes)))
        values = {}
        for arguments in itertools.product(coordinates, repeat=arity):
            component_args = [tuple(point[i] for point in arguments) for i in (0, 1)]
            values[arguments] = tuple(factors[i]["values"][component_args[i]] for i in (0, 1))
        return {"type": "tensor", "dimensions": sizes, "arity": arity, "values": values}

    if tag == "transport":
        _xe_fields(term, ("op", "coordinates", "child"), "coordinate transport")
        tensor = sub(term["child"])
        _xe_require(tensor.get("type") == "tensor", "coordinate transport needs a tensor")
        coordinates = _xe_array(term["coordinates"], "coordinate bijection")
        _xe_require(all(type(row) is list and all(type(x) is int for x in row) for row in coordinates),
                    "coordinate rows must be integer tuples")
        expected = list(itertools.product(*(range(n) for n in tensor["dimensions"])))
        _xe_require(sorted(map(tuple, coordinates)) == expected, "coordinate map is not a full product bijection")
        position = {tuple(row): i for i, row in enumerate(coordinates)}
        n, arity = len(coordinates), tensor["arity"]
        values = {}
        for args in itertools.product(range(n), repeat=arity):
            lifted = tuple(tuple(coordinates[a]) for a in args)
            values[args] = position[tensor["values"][lifted]]
        return _xe_function([n] * arity, {"finite": n}, values)

    if tag == "partition":
        _xe_fields(term, ("op", "blocks"), "partition primitive")
        blocks = _xe_array(term["blocks"], "partition blocks")
        _xe_require(bool(blocks) and all(type(block) is list and block for block in blocks),
                    "partition blocks must be nonempty")
        n = sum(len(block) for block in blocks)
        projection = [None] * n
        for i, block in enumerate(blocks):
            _xe_require(all(type(x) is int for x in block) and block == sorted(set(block)),
                        "partition block must have distinct sorted integer entries")
            for x in block:
                _xe_index(x, n)
                _xe_require(projection[x] is None, "partition blocks overlap")
                projection[x] = i
        _xe_require(all(x is not None for x in projection), "partition blocks miss an index")
        return {"type": "partition", "blocks": blocks, "projection": projection}

    if tag == "fibre":
        _xe_fields(term, ("op", "partition", "quotient", "residual"), "dependent fibre")
        partition = sub(term["partition"])
        _xe_require(partition.get("type") == "partition", "dependent fibre needs a partition")
        quotient = _xe_expect_function(sub(term["quotient"]))
        residual = _xe_expect_function(sub(term["residual"]))
        blocks, projection = partition["blocks"], partition["projection"]
        arity, n, k = len(residual["inputs"]), len(projection), len(blocks)
        _xe_require(quotient["inputs"] == [k] * arity and quotient["output"] == {"finite": k},
                    "quotient function has incorrect type")
        _xe_require(residual["inputs"] == [n] * arity and residual["output"] == "natural",
                    "residual function has incorrect type")
        _xe_require(set(residual["values"]) == set(itertools.product(range(n), repeat=arity)),
                    "residual function is not total")
        values = {}
        for args, residual_index in residual["values"].items():
            block_index = quotient["values"][tuple(projection[a] for a in args)]
            block = blocks[_xe_index(block_index, k)]
            values[args] = block[_xe_index(residual_index, len(block))]
        return _xe_function([n] * arity, {"finite": n}, values)

    if tag == "ranked_edges":
        _xe_fields(term, ("op", "heights", "edges"), "ranked edges")
        heights, edges = _xe_array(term["heights"], "heights"), _xe_array(term["edges"], "edges")
        _xe_require(bool(heights) and all(type(h) is int for h in heights), "integer height at every vertex required")
        pairs = []
        for edge in edges:
            _xe_require(type(edge) is list and len(edge) == 2, "edge must have two endpoints")
            a, b = (_xe_index(v, len(heights)) for v in edge)
            _xe_require(heights[a] < heights[b], "an edge does not rise strictly")
            pairs.append((a, b))
        _xe_require(pairs == sorted(set(pairs)), "edges must be distinct and lexicographically ordered")
        return {"type": "graph", "n": len(heights), "edges": pairs}

    if tag == "reach":
        _xe_fields(term, ("op", "child"), "ranked reachability")
        _xe_require(term["child"].get("op") == "ranked_edges", "reachability requires ranked edges")
        graph = sub(term["child"])
        adjacency = [set() for _ in range(graph["n"])]
        for a, b in graph["edges"]:
            adjacency[a].add(b)
        values = {}
        for start in range(graph["n"]):
            reached, pending = {start}, [start]
            while pending:
                vertex = pending.pop()
                for target in adjacency[vertex] - reached:
                    reached.add(target)
                    pending.append(target)
            for target in range(graph["n"]):
                values[start, target] = target in reached
        return _xe_function([graph["n"]] * 2, "boolean", values)

    if tag == "distinct_masks":
        _xe_fields(term, ("op", "sites", "masks"), "distinct masks")
        sites = _xe_nat(term["sites"], True)
        masks = _xe_array(term["masks"], "mask family")
        _xe_require(bool(masks), "mask family must be nonempty")
        for mask in masks:
            _xe_require(type(mask) is list and bool(mask) and all(type(x) is int for x in mask)
                        and mask == sorted(set(mask)), "mask must have sorted distinct indices")
            for x in mask:
                _xe_index(x, sites)
        _xe_require(len(set(map(tuple, masks))) == len(masks), "mask assignment is not injective")
        return {"type": "masks", "masks": list(map(frozenset, masks))}

    if tag == "inclusion":
        _xe_fields(term, ("op", "child"), "mask inclusion")
        masks = sub(term["child"])
        _xe_require(masks.get("type") == "masks", "inclusion needs distinct masks")
        sets = masks["masks"]
        return _xe_function([len(sets)] * 2, "boolean",
                            {(a, b): first <= second for a, first in enumerate(sets) for b, second in enumerate(sets)})

    if tag == "upper":
        _xe_fields(term, ("op", "order", "generators"), "upper generation")
        _xe_require(term["order"].get("op") in ("reach", "inclusion"), "upper generation requires a native order")
        order = _xe_expect_function(sub(term["order"]))
        _xe_require(len(order["inputs"]) == 2 and order["inputs"][0] == order["inputs"][1]
                    and order["output"] == "boolean", "native order has incorrect type")
        n = order["inputs"][0]
        generators = _xe_array(term["generators"], "upper generators")
        _xe_require(bool(generators), "generator family must be nonempty")
        for subset in generators:
            _xe_require(type(subset) is list and all(type(x) is int for x in subset)
                        and subset == sorted(set(subset)), "generator must be a sorted finite subset")
            for x in subset:
                _xe_index(x, n)
        return _xe_function([n, len(generators)], "boolean", {
            (x, j): any(order["values"][g, x] for g in subset)
            for x in range(n) for j, subset in enumerate(generators)
        })

    if tag == "preimage":
        _xe_fields(term, ("op", "partition", "child"), "partition preimage")
        partition = sub(term["partition"])
        _xe_require(partition.get("type") == "partition", "preimage needs a partition")
        function = _xe_expect_function(sub(term["child"]))
        _xe_require(len(function["inputs"]) == 2 and function["inputs"][0] == len(partition["blocks"]),
                    "preimage function has incorrect first argument type")
        return _xe_function([len(partition["projection"]), function["inputs"][1]], function["output"], {
            (a, b): function["values"][block, b]
            for a, block in enumerate(partition["projection"]) for b in range(function["inputs"][1])
        })

    if tag == "mirror":
        _xe_fields(term, ("op", "diagonal", "child"), "strict mirror")
        function = _xe_expect_function(sub(term["child"]))
        _xe_require(len(function["inputs"]) == 2 and function["inputs"][0] == function["inputs"][1],
                    "strict mirror requires a square domain")
        n = function["inputs"][0]
        strict = {(a, b) for a in range(n) for b in range(a + 1, n)}
        _xe_require(set(function["values"]) == strict, "strict mirror addresses are not one off-diagonal half")
        if function["output"] == "boolean":
            _xe_require(type(term["diagonal"]) is bool, "Boolean mirror diagonal must be Boolean")
            output = "boolean"
        else:
            _xe_require(function["output"] == "positive" and type(term["diagonal"]) is int
                        and term["diagonal"] == 0, "positive mirror diagonal must be zero")
            output = "natural"
        return _xe_function([n, n], output, {
            (a, b): term["diagonal"] if a == b else function["values"][min(a, b), max(a, b)]
            for a in range(n) for b in range(n)
        })

    if tag == "bit_injection":
        _xe_fields(term, ("op", "bits"), "binary injection")
        rows = _xe_array(term["bits"], "bit rows")
        _xe_require(bool(rows) and type(rows[0]) is list and bool(rows[0]), "nonempty bit coordinates required")
        width = len(rows[0])
        _xe_require(all(type(row) is list and len(row) == width
                        and all(type(x) is int and x in (0, 1) for x in row) for row in rows),
                    "binary coordinates have incorrect type")
        _xe_require(len(set(map(tuple, rows))) == len(rows), "binary coordinate map is not injective")
        return {"type": "bits", "bits": rows}

    if tag == "hamming":
        _xe_fields(term, ("op", "child"), "Hamming distance")
        bits = sub(term["child"])
        _xe_require(bits.get("type") == "bits", "Hamming distance requires binary coordinates")
        rows = bits["bits"]
        return _xe_function([len(rows)] * 2, "natural", {
            (a, b): sum(first[i] != second[i] for i in range(len(first)))
            for a, first in enumerate(rows) for b, second in enumerate(rows)
        })

    if tag == "equal_value":
        _xe_fields(term, ("op", "value", "child"), "value comparison")
        _xe_require(type(term["value"]) is int, "value comparison uses an integer constant")
        function = _xe_expect_function(sub(term["child"]))
        _xe_require(function["output"] in ("natural", "positive") or type(function["output"]) is dict,
                    "integer comparison requires an integer-valued function")
        return _xe_function(function["inputs"], "boolean",
                            {args: value == term["value"] for args, value in function["values"].items()})

    if tag == "diagnostic":
        _xe_fields(term, ("op", "values"), "unbound diagnostic")
        values = _xe_array(term["values"], "diagnostic values")
        _xe_require(all(type(value) is bool for value in values), "diagnostic values must be Boolean")
        return {"type": "unbound", "values": values}

    _xe_require(False, "unknown inherited expansion primitive: " + tag)


def _xe_value_rows(values):
    return [{"args": list(args), "value": values[args]} for args in sorted(values)]


def _xe_function_equal(actual, dimensions, output, expected, context):
    _xe_expect_function(actual)
    _xe_exact(actual["inputs"], dimensions, context + " argument dimensions")
    _xe_exact(actual["output"], output, context + " result type")
    _xe_exact(_xe_value_rows(actual["values"]), _xe_value_rows(expected), context + " decoded values")


def _xe_check_scene_denotation(scene, expansion):
    """Compare independent primitive values with the already-isolated legacy decoder."""
    grammar, data = scene["substrate"], scene["code"]
    _xe_fields(expansion, ("operations", "relations", "auxiliary"), "expanded scene")
    for label in ("operations", "relations", "auxiliary"):
        _xe_array(expansion[label], label + " bindings")
    if grammar in _XE_OPERATION_GRAMMARS:
        _xe_require("_decode_operation_carrier" in globals(), "pinned checker operation decoder is unavailable")
        tables, arities, extra = _decode_operation_carrier(grammar, data)
        _xe_require(not expansion["relations"] and not expansion["auxiliary"],
                    "operation expansion introduced unrelated bindings")
        _xe_require(len(expansion["operations"]) == len(tables), "operation binding count mismatch")
        seen = set()
        for binding in expansion["operations"]:
            _xe_fields(binding, ("symbol", "sort", "term"), "expanded operation binding")
            symbol = binding["symbol"]
            _xe_require(type(symbol) is int and symbol in tables and symbol not in seen,
                        "unexpected or duplicate operation binding")
            seen.add(symbol)
            _xe_exact(binding["sort"], data["sort"], "expanded operation sort")
            value = x_interpret_expansion(binding["term"])
            _xe_function_equal(value, [data["n"]] * arities[symbol], {"finite": data["n"]},
                               tables[symbol], "legacy operation expansion")
    elif grammar in _XE_RELATION_GRAMMARS:
        _xe_require("_decode_relation_carrier" in globals(), "pinned checker relation decoder is unavailable")
        original = _decode_relation_carrier(grammar, data)
        _xe_require(not expansion["operations"] and len(expansion["relations"]) == 1,
                    "relation expansion binding count mismatch")
        binding = expansion["relations"][0]
        _xe_fields(binding, ("symbol", "sorts", "term"), "expanded relation binding")
        _xe_exact(binding["symbol"], original["relation"], "expanded relation symbol")
        _xe_exact(binding["sorts"], original["sorts"], "expanded relation signature")
        dimensions = [original["rows"], original["columns"]]
        expected = {args: args in original["tuples"]
                    for args in itertools.product(*(range(n) for n in dimensions))}
        _xe_function_equal(x_interpret_expansion(binding["term"]), dimensions, "boolean", expected,
                           "legacy relation expansion")
        expected_auxiliary = {}
        if grammar in ("order_hasse", "order_regions"):
            n = len(data["classes"])
            expected_auxiliary["native_order"] = (
                [n, n], "boolean", {(a, b): (a, b) in original["order"] for a in range(n) for b in range(n)})
        elif grammar in ("cut_panel", "symmetric_distance"):
            distances = original["distances"]
            n = data["n"]
            expected_auxiliary["native_distance"] = (
                [n, n], "natural", {(a, b): distances[a][b] for a in range(n) for b in range(n)})
        _xe_require(len(expansion["auxiliary"]) == len(expected_auxiliary), "native auxiliary binding count mismatch")
        seen = set()
        for binding in expansion["auxiliary"]:
            _xe_fields(binding, ("name", "term"), "native auxiliary binding")
            name = binding["name"]
            _xe_require(name in expected_auxiliary and name not in seen, "unexpected native auxiliary binding")
            seen.add(name)
            dimensions, output, expected = expected_auxiliary[name]
            _xe_function_equal(x_interpret_expansion(binding["term"]), dimensions, output, expected,
                               "native auxiliary expansion")
    elif grammar == "sign_rail":
        _xe_require(not expansion["operations"] and not expansion["relations"] and len(expansion["auxiliary"]) == 1,
                    "diagnostic expansion must remain unbound")
        binding = expansion["auxiliary"][0]
        _xe_fields(binding, ("name", "term"), "diagnostic binding")
        _xe_exact(binding["name"], "nonqualifying_diagnostic", "diagnostic status")
        _xe_exact(x_interpret_expansion(binding["term"]),
                  {"type": "unbound", "values": data["values"]}, "unbound diagnostic")
    else:
        _xe_require(False, "unknown inherited grammar")
    return True


def x_check_expansions(S, legacy_scenes, expansions):
    """Validate canonical primitive ASTs, all decoded raw symbols, and native auxiliary data."""
    _xe_array(legacy_scenes, "legacy scenes")
    _xe_array(expansions, "scene expansions")
    _xe_require(len(legacy_scenes) == len(expansions), "one expansion is required for every inherited scene")
    for scene, expansion in zip(legacy_scenes, expansions):
        canonical = x_compile_scene(scene)
        _xe_exact(expansion, canonical, "primitive lowering of inherited scene")
        _xe_check_scene_denotation(scene, expansion)
        for binding in expansion["operations"]:
            symbol = _xe_index(binding["symbol"], len(S["operations"]))
            sort = _xe_index(binding["sort"], len(S["sizes"]))
            raw = S["operations"][symbol]
            function = x_interpret_expansion(binding["term"])
            _xe_exact(raw["inputs"], [sort] * len(function["inputs"]), "raw operation input signature")
            _xe_exact(raw["output"], sort, "raw operation result sort")
            table = {tuple(row["args"]): row["value"] for row in raw["table"]}
            _xe_function_equal(function, [S["sizes"][sort]] * len(raw["inputs"]),
                               {"finite": S["sizes"][sort]}, table, "raw operation")
        for binding in expansion["relations"]:
            symbol = _xe_index(binding["symbol"], len(S["relations"]))
            raw = S["relations"][symbol]
            sorts = [_xe_index(sort, len(S["sizes"])) for sort in binding["sorts"]]
            _xe_exact(raw["sorts"], sorts, "raw relation signature")
            dimensions = [S["sizes"][sort] for sort in sorts]
            extension = set(map(tuple, raw["tuples"]))
            expected = {args: args in extension for args in itertools.product(*(range(n) for n in dimensions))}
            _xe_function_equal(x_interpret_expansion(binding["term"]), dimensions, "boolean", expected,
                               "raw relation")
    return True


def x_expansion_law_type(grammar, code, scope):
    """Independently compute the declared parametric grammar/law signature."""
    result = [grammar]
    if "operation" in scope:
        if "ops" in code:
            candidates = [record for record in code["ops"] if record["symbol"] == scope["operation"]]
            _xe_require(len(candidates) == 1, "law operation is not a unique declared operation")
            operation = candidates[0]
            result.append(operation["arity"])
            if "mode" in operation:
                result.append(operation["mode"])
        else:
            result.append(2)
    if grammar == "cut_panel":
        _xe_require(type(code["bits"]) is list and bool(code["bits"]), "cut law type has no bit rows")
        result.append(len(code["bits"]) == 2 ** len(code["bits"][0]))
    return result


def _xe_law_identity(law, scope):
    return law, json.dumps(scope, sort_keys=True, separators=(",", ":"), allow_nan=False)


def x_check_expansion_ledgers(legacy_scenes, expansion_ledgers):
    """Check every inherited A/E entry, including an admissible native E countercode."""
    _xe_array(legacy_scenes, "legacy scenes")
    _xe_array(expansion_ledgers, "expansion ledgers")
    _xe_require(len(legacy_scenes) == len(expansion_ledgers),
                "one complete expansion ledger is required per inherited scene")
    _xe_require("_law_registry" in globals() and "_universal_profiles" in globals(),
                "pinned checker law registry is unavailable")
    for scene, supplied in zip(legacy_scenes, expansion_ledgers):
        _xe_fields(supplied, ("entries", "parameter_scope", "qualifies", "L"), "expansion ledger")
        _xe_exact(supplied["parameter_scope"], _XE_PARAMETER_SCOPE, "parametric proof scope")
        _xe_exact(supplied["L"], [], "local-rewrite ledger")
        grammar, code = scene["substrate"], scene["code"]
        laws = _law_registry(grammar, code)
        schemas = _universal_profiles(grammar, code)
        expected = []
        for fact in laws:
            identity = _xe_law_identity(fact["law"], fact["scope"])
            absorbed = identity in schemas
            if absorbed:
                _xe_require(fact["holds"] is True, "a universal inherited law fails on its source code")
            expected.append({
                "law": fact["law"], "scope": fact["scope"], "holds": fact["holds"],
                "status": "A" if absorbed else "E",
                "rule": schemas[identity] if absorbed else "finite_countercode",
            })
        expected.sort(key=lambda entry: (entry["law"], str(sorted(entry["scope"].items()))))
        entries = _xe_array(supplied["entries"], "completed law entries")
        _xe_require(len(entries) == len(expected), "completed ledger omits or invents a law entry")
        qualifies = any(entry["status"] == "A" for entry in expected)
        _xe_exact(supplied["qualifies"], qualifies, "expanded qualification")
        _xe_exact(scene["ledger"]["qualifies"], qualifies, "inherited qualification")
        old_A = [{"law": item["law"], "scope": item["scope"], "holds": item["holds"],
                  "proof_rule": item["rule"]} for item in expected if item["status"] == "A"]
        old_E = [{"law": item["law"], "scope": item["scope"], "holds": item["holds"]}
                 for item in expected if item["status"] == "E"]
        old_key = lambda entry: _xe_law_identity(entry["law"], entry["scope"])
        _xe_exact(sorted(scene["ledger"]["absorbed"], key=old_key), sorted(old_A, key=old_key),
                  "inherited absorbed-law projection")
        _xe_exact(sorted(scene["ledger"]["external"], key=old_key), sorted(old_E, key=old_key),
                  "inherited external-law projection")
        for entry, target in zip(entries, expected):
            base_fields = ("law", "scope", "status", "holds", "rule")
            fields = base_fields + (("countercode",) if target["status"] == "E" else ())
            _xe_fields(entry, fields, "completed law entry")
            _xe_exact({name: entry[name] for name in base_fields}, target, "completed law entry")
            if target["status"] == "A":
                continue
            witness = entry["countercode"]
            _xe_fields(witness, ("kind", "code", "scope", "expansion"), "external countercode")
            _xe_exact(witness["kind"], grammar, "countercode primitive grammar")
            counterlaws = _law_registry(witness["kind"], witness["code"])
            _xe_exact(x_expansion_law_type(grammar, code, entry["scope"]),
                      x_expansion_law_type(witness["kind"], witness["code"], witness["scope"]),
                      "countercode parametric law signature")
            identity = _xe_law_identity(entry["law"], witness["scope"])
            refutations = [fact for fact in counterlaws
                          if _xe_law_identity(fact["law"], fact["scope"]) == identity]
            _xe_require(len(refutations) == 1 and refutations[0]["holds"] is False,
                        "external countercode does not refute the declared law")
            counter_scene = {"substrate": witness["kind"], "code": witness["code"]}
            _xe_exact(witness["expansion"], x_compile_scene(counter_scene), "countercode primitive lowering")
            _xe_check_scene_denotation(counter_scene, witness["expansion"])
    return True

