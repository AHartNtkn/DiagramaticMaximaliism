"""Finite carrier grammars, exact decoders, and input-independent law proofs.

``wellformed`` reads only a carrier's code.  It checks parameter types, finite
address domains, dependent output indices, and geometric/combinatorial syntax;
it never receives a raw structure or accepts a code by testing its claimed
algebraic laws.  ``decode`` gives the exact focused finite reduct.

The universal profile is a finite authored proof-rule vocabulary.  It is not
inferred by sampling configurations.  ``property_values`` separately evaluates
the registered predicates on a particular decoded configuration.  The ledger
partitions this complete predicate list and supplies concrete admitted invalid
configurations for true external predicates when the finite mutation search
finds one.  Failure to find a counterconfiguration never implies absorption.

All order predicates explicitly refer to the native order on class indices.
Equality with the decoded incidence's row-inclusion order remains external.
Generic finite typing, functionality, and totality earn no structural credit.
"""

from collections import deque
from copy import deepcopy
from itertools import combinations, product
import json


BASELINES = frozenset({"raw_table", "raw_matrix", "sign_rail"})
KINDS = frozenset({
    "raw_table", "symmetric_table", "fiber_bundle", "product_grid",
    "latin_table", "translation_matching", "order_hasse", "order_regions",
    "simple_graph", "cut_panel", "symmetric_distance", "raw_matrix", "sign_rail",
})
LAW_NAMES = tuple(sorted({
    "commutative", "associative", "idempotent", "row_bijective",
    "column_bijective", "two_sided_identity", "translation_closure",
    "congruence_compatible", "factor_independent", "reflexive",
    "antisymmetric", "transitive", "incidence_upward", "row_order_exact",
    "topology", "symmetric", "irreflexive", "connected", "bipartite",
    "coordinate_consistent", "distance_isometric", "display_triangle",
    "display_exact_distance",
}))
INPUT_OBLIGATION_LAWS = tuple(sorted(set(LAW_NAMES) | {
    "operation_translation_tables_exact", "operation_translation_compositions_exact",
    "congruence_catalogue_complete", "product_catalogue_complete",
    "nontrivial_product_exists", "direct_product_decomposition",
    "concept_catalogue_exact", "concept_covers_exact", "row_preorder_exact",
    "row_quotient_exact", "topology_obstruction", "graph_eligible",
    "shortest_distances_exact", "distance_cut_result_exact", "cut_obstruction",
}))
PROOF_RULES = {
    "unordered_arguments": "The address (min(a,b),max(a,b)) is unchanged by exchanging a and b, so every assignment to those addresses decodes a commutative operation.",
    "dependent_output_fibre": "The residual index selects a member of the quotient-selected output block. Hence pi(f(a))=q(pi(a)) for every argument tuple, and equal input classes force equal output classes.",
    "coordinatewise_product": "The coordinate map is a bijection onto the full Cartesian product. Each output coordinate is computed solely from the matching input coordinates by its factor table. Both coordinate kernels are congruences and all coordinate combinations are independent.",
    "deletion_permutation": "At step j the digit chooses one of the n-j unused values and deletes it. Induction gives n distinct selected values, hence a permutation and injective row translation for every row.",
    "strict_height_reachability": "Native order is reflexive transitive reachability. Every proper edge strictly increases integer height, so no nonempty directed cycle exists; mutual reachability therefore identifies the same class.",
    "distinct_mask_inclusion": "Native order is finite-set inclusion, which is reflexive and transitive. Mutual inclusion means equal masks; pairwise distinct masks then identify the same class.",
    "upward_generation": "If p is incident because some generator g is below class(p), and class(p) is below class(q), transitivity puts g below class(q), so q is incident too.",
    "unordered_edges": "Each edge address is a strict unordered pair u<v. Its decoded membership is unchanged by endpoint exchange, and no diagonal address exists.",
    "hamming_one_coordinates": "Each vertex has one injectively assigned global binary coordinate row. Adjacency is equality of the symmetric Hamming distance to one, excluding self-adjacency and giving a consistent value for every cut membership.",
    "hamming_parity": "A Hamming-one edge changes exactly one bit, so the parity of the sum of bits changes. The two parities partition all vertices into independent sets.",
    "complete_cube": "Injectivity and n=2^d force all binary d-tuples to occur. Flipping each differing coordinate once gives a path of Hamming length; every edge changes only one coordinate, giving the matching lower bound. Thus the graph is connected and isometric.",
    "mirrored_positive_distance": "The diagonal is fixed to zero and each strict unordered pair stores one positive distance used in both directions. Adjacency at value one is therefore symmetric and irreflexive.",
}


class CarrierError(ValueError):
    pass


def _require(condition, message):
    if not condition:
        raise CarrierError(message)


def _int(value, lower=0, upper=None):
    return type(value) is int and value >= lower and (upper is None or value < upper)


def _keys(value, names):
    _require(type(value) is dict and set(value) == set(names), "unexpected carrier record fields")


def _set_indices(values, size, nonempty=False):
    _require(type(values) is list and (bool(values) or not nonempty), "set indices must be a list")
    _require(all(_int(value, 0, size) for value in values), "set index out of range")
    _require(values == sorted(set(values)), "set indices must be strictly increasing")


def _domain(n, arity):
    return [list(args) for args in product(range(n), repeat=arity)]


def _entries(rows, addresses, output_size=None, positive=False, value_key="value"):
    _require(type(rows) is list, "table entries must be a list")
    for row in rows:
        _keys(row, ("args", value_key))
        _require(type(row["args"]) is list and all(_int(a) for a in row["args"]), "table arguments must be integer lists")
        _require(_int(row[value_key], 1 if positive else 0, output_size), "table value out of range")
    _require([row["args"] for row in rows] == addresses, "table addresses must exactly cover the sorted domain")


def _partition(blocks, n=None):
    _require(type(blocks) is list and bool(blocks), "partition must have at least one block")
    _require(all(type(block) is list and bool(block) for block in blocks), "partition blocks must be nonempty lists")
    size = sum(len(block) for block in blocks) if n is None else n
    for block in blocks:
        _set_indices(block, size, nonempty=True)
    _require(sorted(x for block in blocks for x in block) == list(range(size)), "blocks do not partition the element indices")
    return size


def _operations(ops, fields):
    _require(type(ops) is list and bool(ops), "operational carrier requires operations")
    for op in ops:
        _keys(op, fields)
        _require(_int(op["symbol"]) and _int(op["arity"]), "operation signature indices must be nonnegative integers")
    symbols = [op["symbol"] for op in ops]
    _require(symbols == sorted(set(symbols)), "operation symbols must be strictly increasing")


def _class_map(blocks):
    result = [None] * sum(map(len, blocks))
    for block, members in enumerate(blocks):
        for element in members:
            result[element] = block
    return result


def _table(entries):
    return {tuple(row["args"]): row["value"] for row in entries}


def _lehmer_decode(digits):
    unused = list(range(len(digits)))
    return [unused.pop(digit) for digit in digits]


def _lehmer_encode(permutation):
    unused = list(range(len(permutation)))
    result = []
    for value in permutation:
        digit = unused.index(value)
        result.append(digit)
        unused.pop(digit)
    return result


def validate(kind, code):
    """Raise CarrierError on malformed syntax, without any raw-table argument."""
    _require(kind in KINDS, "unknown carrier kind")
    if kind in ("raw_table", "symmetric_table"):
        _keys(code, ("sort", "n", "ops"))
        _require(_int(code["sort"]) and _int(code["n"], 1), "invalid operation sort or size")
        n = code["n"]
        _operations(code["ops"], ("symbol", "arity", "mode", "entries"))
        for op in code["ops"]:
            _require(op["mode"] in ("full", "symmetric"), "invalid table addressing mode")
            if op["mode"] == "symmetric":
                _require(kind == "symmetric_table" and op["arity"] == 2, "symmetric addressing requires a binary symmetric-table operation")
                addresses = [[a, b] for a in range(n) for b in range(a, n)]
            else:
                addresses = _domain(n, op["arity"])
            _entries(op["entries"], addresses, n)
        if kind == "symmetric_table":
            _require(any(op["mode"] == "symmetric" for op in code["ops"]), "symmetric table requires at least one symmetric operation")
    elif kind == "fiber_bundle":
        _keys(code, ("sort", "n", "blocks", "ops"))
        _require(_int(code["sort"]) and _int(code["n"], 1), "invalid operation sort or size")
        n, blocks = code["n"], code["blocks"]
        _partition(blocks, n)
        k = len(blocks)
        _require(1 < k < n, "fibre partition must be proper and nontrivial")
        classes = _class_map(blocks)
        _operations(code["ops"], ("symbol", "arity", "quotient", "residuals"))
        for op in code["ops"]:
            _entries(op["quotient"], _domain(k, op["arity"]), k)
            _entries(op["residuals"], _domain(n, op["arity"]), value_key="index")
            quotient = _table(op["quotient"])
            for row in op["residuals"]:
                output_class = quotient[tuple(classes[a] for a in row["args"])]
                _require(row["index"] < len(blocks[output_class]), "residual index exceeds its selected output fibre")
    elif kind == "product_grid":
        _keys(code, ("sort", "n", "dimensions", "coordinates", "ops"))
        _require(_int(code["sort"]) and _int(code["n"], 1), "invalid operation sort or size")
        dims = code["dimensions"]
        _require(type(dims) is list and len(dims) == 2 and all(_int(d, 2) for d in dims), "product requires two nontrivial dimensions")
        k, l = dims
        _require(code["n"] == k * l, "product dimensions disagree with size")
        coordinates = code["coordinates"]
        _require(type(coordinates) is list and len(coordinates) == code["n"], "one coordinate pair is required per element")
        _require(all(type(pair) is list and len(pair) == 2 and _int(pair[0], 0, k) and _int(pair[1], 0, l) for pair in coordinates), "invalid coordinate pair")
        _require(len({tuple(pair) for pair in coordinates}) == k * l, "coordinates are not a full product bijection")
        _operations(code["ops"], ("symbol", "arity", "factors"))
        for op in code["ops"]:
            _require(type(op["factors"]) is list and len(op["factors"]) == 2, "operation requires two factor tables")
            for size, table in zip(dims, op["factors"]):
                _entries(table, _domain(size, op["arity"]), size)
    elif kind in ("latin_table", "translation_matching"):
        _keys(code, ("sort", "n", "operation", "lehmer"))
        _require(_int(code["sort"]) and _int(code["operation"]) and _int(code["n"], 1), "invalid permutation carrier signature")
        n, rows = code["n"], code["lehmer"]
        _require(type(rows) is list and len(rows) == n, "one permutation row is required per element")
        _require(all(type(row) is list and len(row) == n and all(_int(digit, 0, n - j) for j, digit in enumerate(row)) for row in rows), "Lehmer digit lies outside its dependent radix")
    elif kind in ("order_hasse", "order_regions"):
        extra = ("heights", "edges") if kind == "order_hasse" else ("site_count", "masks")
        _keys(code, ("relation", "sorts", "classes", "generators") + extra)
        _require(_int(code["relation"]), "invalid relation index")
        sorts = code["sorts"]
        _require(type(sorts) is list and len(sorts) == 2 and all(_int(s) for s in sorts), "binary relation requires two sort indices")
        n = _partition(code["classes"])
        k = len(code["classes"])
        generators = code["generators"]
        _require(type(generators) is list and bool(generators), "incidence requires at least one column")
        for generator in generators:
            _set_indices(generator, k)
        if sorts[0] == sorts[1]:
            _require(len(generators) == n, "homogeneous incidence dimensions disagree")
        if kind == "order_hasse":
            heights, edges = code["heights"], code["edges"]
            _require(type(heights) is list and len(heights) == k and all(type(h) is int for h in heights), "each class requires an integer height")
            _require(type(edges) is list, "order edges must be a list")
            _require(all(type(edge) is list and len(edge) == 2 and all(_int(a, 0, k) for a in edge) and heights[edge[0]] < heights[edge[1]] for edge in edges), "order edges must rise strictly in height")
            _require(edges == sorted(map(list, set(map(tuple, edges)))), "order edges must be distinct and sorted")
        else:
            _require(_int(code["site_count"], 1, 9), "region order requires between one and eight sites")
            masks = code["masks"]
            _require(type(masks) is list and len(masks) == k, "one mask is required per class")
            for mask in masks:
                _set_indices(mask, code["site_count"], nonempty=True)
            _require(len(set(map(tuple, masks))) == k, "class masks must be distinct")
    elif kind in ("simple_graph", "cut_panel", "symmetric_distance"):
        field = {"simple_graph": "edges", "cut_panel": "bits", "symmetric_distance": "entries"}[kind]
        _keys(code, ("relation", "sort", "n", field))
        _require(_int(code["relation"]) and _int(code["sort"]) and _int(code["n"], 1), "invalid graph signature")
        n = code["n"]
        if kind == "simple_graph":
            edges = code["edges"]
            _require(type(edges) is list, "edge list required")
            _require(all(type(edge) is list and len(edge) == 2 and all(_int(a, 0, n) for a in edge) and edge[0] < edge[1] for edge in edges), "edge addresses must be strict unordered pairs")
            _require(edges == sorted(map(list, set(map(tuple, edges)))), "edge addresses must be distinct and sorted")
        elif kind == "cut_panel":
            rows = code["bits"]
            _require(type(rows) is list and len(rows) == n and type(rows[0]) is list and bool(rows[0]), "binary coordinates require a positive common width")
            d = len(rows[0])
            _require(all(type(row) is list and len(row) == d and all(_int(bit, 0, 2) for bit in row) for row in rows), "coordinate rows must be binary with equal widths")
            _require(len(set(map(tuple, rows))) == n, "binary coordinate rows must be distinct")
        else:
            _entries(code["entries"], [list(pair) for pair in combinations(range(n), 2)], positive=True)
    elif kind == "raw_matrix":
        _keys(code, ("relation", "sorts", "rows", "columns", "values"))
        _require(_int(code["relation"]) and _int(code["rows"], 1) and _int(code["columns"], 1), "invalid incidence dimensions")
        _require(type(code["sorts"]) is list and len(code["sorts"]) == 2 and all(_int(s) for s in code["sorts"]), "binary relation requires two sort indices")
        if code["sorts"][0] == code["sorts"][1]:
            _require(code["rows"] == code["columns"], "homogeneous incidence dimensions disagree")
        values = code["values"]
        _require(type(values) is list and len(values) == code["rows"] and all(type(row) is list and len(row) == code["columns"] and all(type(value) is bool for value in row) for row in values), "incidence values must be a Boolean rectangular matrix")
    else:
        _keys(code, ("values",))
        _require(type(code["values"]) is list and all(type(value) is bool for value in code["values"]), "rail parameters must be Boolean")
    return True


def wellformed(kind, code=None):
    """Return a Boolean; optionally accept {kind,code} or {substrate,code}."""
    try:
        if code is None:
            wrapper = kind
            _require(type(wrapper) is dict, "wrapped carrier must be a record")
            key = "kind" if "kind" in wrapper else "substrate"
            _keys(wrapper, (key, "code"))
            kind, code = wrapper[key], wrapper["code"]
        return validate(kind, code)
    except (CarrierError, KeyError, TypeError, IndexError, OverflowError):
        return False


def _reachability(n, edges):
    adjacency = [set() for _ in range(n)]
    for a, b in edges:
        adjacency[a].add(b)
    pairs = []
    for source in range(n):
        reached, pending = {source}, [source]
        for current in pending:
            for neighbor in sorted(adjacency[current]):
                if neighbor not in reached:
                    reached.add(neighbor)
                    pending.append(neighbor)
        pairs.extend([source, target] for target in sorted(reached))
    return pairs


def _distances(n, pairs):
    adjacency = [set() for _ in range(n)]
    for a, b in pairs:
        adjacency[a].add(b)
    result = []
    for source in range(n):
        distances = [None] * n
        distances[source] = 0
        pending = deque([source])
        while pending:
            current = pending.popleft()
            for neighbor in sorted(adjacency[current]):
                if distances[neighbor] is None:
                    distances[neighbor] = distances[current] + 1
                    pending.append(neighbor)
        result.append(distances)
    return result


def _hamming(a, b):
    return sum(x != y for x, y in zip(a, b))


def decode(kind, code):
    """Decode only the focused semantics, using no supplied mathematical input."""
    validate(kind, code)
    result = {"operations": [], "relations": [], "auxiliary_order": None,
              "coordinates": None, "distances": None}
    if kind in ("raw_table", "symmetric_table", "fiber_bundle", "product_grid"):
        n, sort = code["n"], code["sort"]
        for op in code["ops"]:
            rows = []
            if kind in ("raw_table", "symmetric_table"):
                values = _table(op["entries"])
                for args in _domain(n, op["arity"]):
                    address = tuple(sorted(args)) if op["mode"] == "symmetric" else tuple(args)
                    rows.append({"args": args, "value": values[address]})
            elif kind == "fiber_bundle":
                classes, blocks = _class_map(code["blocks"]), code["blocks"]
                quotient = _table(op["quotient"])
                for residual in op["residuals"]:
                    args = residual["args"]
                    output_class = quotient[tuple(classes[a] for a in args)]
                    rows.append({"args": list(args), "value": blocks[output_class][residual["index"]]})
            else:
                coordinates = code["coordinates"]
                inverse = {tuple(pair): a for a, pair in enumerate(coordinates)}
                factors = [_table(table) for table in op["factors"]]
                for args in _domain(n, op["arity"]):
                    out = tuple(factors[i][tuple(coordinates[a][i] for a in args)] for i in range(2))
                    rows.append({"args": args, "value": inverse[out]})
                result["coordinates"] = deepcopy(coordinates)
            result["operations"].append({"symbol": op["symbol"], "inputs": [sort] * op["arity"],
                                          "output": sort, "table": rows})
    elif kind in ("latin_table", "translation_matching"):
        n, sort = code["n"], code["sort"]
        table = [_lehmer_decode(row) for row in code["lehmer"]]
        result["operations"] = [{"symbol": code["operation"], "inputs": [sort, sort], "output": sort,
                                 "table": [{"args": [a, b], "value": table[a][b]} for a, b in product(range(n), repeat=2)]}]
    elif kind in ("order_hasse", "order_regions"):
        classes = _class_map(code["classes"])
        k = len(code["classes"])
        if kind == "order_hasse":
            pairs = _reachability(k, code["edges"])
        else:
            masks = list(map(set, code["masks"]))
            pairs = [[a, b] for a in range(k) for b in range(k) if masks[a] <= masks[b]]
        order = set(map(tuple, pairs))
        relation = [[p, u] for p in range(len(classes)) for u, generators in enumerate(code["generators"])
                    if any((g, classes[p]) in order for g in generators)]
        result["relations"] = [{"symbol": code["relation"], "sorts": list(code["sorts"]), "tuples": relation}]
        result["auxiliary_order"] = {"size": k, "pairs": pairs}
    elif kind in ("simple_graph", "cut_panel", "symmetric_distance"):
        n = code["n"]
        if kind == "simple_graph":
            tuples = sorted([list(pair) for a, b in code["edges"] for pair in ((a, b), (b, a))])
            result["distances"] = _distances(n, tuples)
        elif kind == "cut_panel":
            bits = code["bits"]
            result["coordinates"] = deepcopy(bits)
            result["distances"] = [[_hamming(a, b) for b in bits] for a in bits]
            tuples = [[a, b] for a in range(n) for b in range(n) if result["distances"][a][b] == 1]
        else:
            values = _table(code["entries"])
            result["distances"] = [[0 if a == b else values[tuple(sorted((a, b)))] for b in range(n)] for a in range(n)]
            tuples = [[a, b] for a in range(n) for b in range(n) if result["distances"][a][b] == 1]
        result["relations"] = [{"symbol": code["relation"], "sorts": [code["sort"], code["sort"]], "tuples": tuples}]
    elif kind == "raw_matrix":
        result["relations"] = [{"symbol": code["relation"], "sorts": list(code["sorts"]),
                                "tuples": [[p, u] for p in range(code["rows"]) for u in range(code["columns"]) if code["values"][p][u]]}]
    return result


def _key(entry):
    return entry["law"], json.dumps(entry["scope"], sort_keys=True, separators=(",", ":"))


def _record(law, scope, holds):
    return {"law": law, "scope": scope, "holds": bool(holds)}


def _congruence(table, labels):
    seen = {}
    for row in table:
        args = tuple(labels[a] for a in row["args"])
        value = labels[row["value"]]
        if args in seen and seen[args] != value:
            return False
        seen[args] = value
    return True


def _topology(n, m, tuples):
    family = {frozenset(p for p in range(n) if (p, u) in tuples) for u in range(m)}
    return (frozenset() in family and frozenset(range(n)) in family
            and all(a | b in family and a & b in family for a in family for b in family))


def _bipartite(n, pairs):
    adjacency = [set() for _ in range(n)]
    for a, b in pairs:
        adjacency[a].add(b)
        adjacency[b].add(a)
    colors = {}
    for source in range(n):
        if source in colors:
            continue
        colors[source] = 0
        pending = [source]
        for current in pending:
            for neighbor in adjacency[current]:
                if neighbor in colors:
                    if colors[neighbor] == colors[current]:
                        return False
                else:
                    colors[neighbor] = 1 - colors[current]
                    pending.append(neighbor)
    return True


def property_values(kind, code):
    """Evaluate the complete registered predicate list for this carrier kind."""
    decoded = decode(kind, code)
    records = []
    for op in decoded["operations"]:
        scope = {"operation": op["symbol"]}
        n = code["n"]
        values = _table(op["table"])
        if len(op["inputs"]) == 2:
            associative = all(values[(values[(a, b)], c)] == values[(a, values[(b, c)])]
                              for a, b, c in product(range(n), repeat=3))
            predicates = {
                "commutative": all(values[(a, b)] == values[(b, a)] for a, b in product(range(n), repeat=2)),
                "associative": associative,
                "idempotent": all(values[(a, a)] == a for a in range(n)),
                "row_bijective": all(len({values[(a, b)] for b in range(n)}) == n for a in range(n)),
                "column_bijective": all(len({values[(a, b)] for a in range(n)}) == n for b in range(n)),
                "two_sided_identity": any(all(values[(e, a)] == a == values[(a, e)] for a in range(n)) for e in range(n)),
                "translation_closure": associative,
            }
            records.extend(_record(law, scope, holds) for law, holds in predicates.items())
        if kind == "fiber_bundle":
            records.append(_record("congruence_compatible", {**scope, "partition": 0},
                                   _congruence(op["table"], _class_map(code["blocks"]))))
        elif kind == "product_grid":
            congruences = [_congruence(op["table"], [pair[i] for pair in code["coordinates"]]) for i in range(2)]
            records.extend(_record("congruence_compatible", {**scope, "partition": i}, congruences[i]) for i in range(2))
            records.append(_record("factor_independent", scope,
                                   all(congruences) and len(set(map(tuple, code["coordinates"]))) == code["dimensions"][0] * code["dimensions"][1]))
    if kind in ("order_hasse", "order_regions", "raw_matrix"):
        relation = decoded["relations"][0]
        pairs = set(map(tuple, relation["tuples"]))
        if kind == "raw_matrix":
            n, m = code["rows"], code["columns"]
        else:
            n, m = sum(map(len, code["classes"])), len(code["generators"])
            k = len(code["classes"])
            order = set(map(tuple, decoded["auxiliary_order"]["pairs"]))
            scope = {"relation": code["relation"], "domain": "native_classes"}
            rows = [{u for u in range(m) if (members[0], u) in pairs} for members in code["classes"]]
            predicates = {
                "reflexive": all((a, a) in order for a in range(k)),
                "antisymmetric": all(a == b or (b, a) not in order for a, b in order),
                "transitive": all((a, c) in order for a, b in order for bb, c in order if b == bb),
                "incidence_upward": all(rows[a] <= rows[b] for a, b in order),
                "row_order_exact": order == {(a, b) for a in range(k) for b in range(k) if rows[a] <= rows[b]},
            }
            records.extend(_record(law, scope, holds) for law, holds in predicates.items())
        records.append(_record("topology", {"relation": code["relation"]}, _topology(n, m, pairs)))
    graph_kind = kind in ("simple_graph", "cut_panel", "symmetric_distance")
    homogeneous_matrix = kind == "raw_matrix" and code["sorts"][0] == code["sorts"][1]
    if graph_kind or homogeneous_matrix:
        n = code["n"] if graph_kind else code["rows"]
        pairs = set(map(tuple, decoded["relations"][0]["tuples"]))
        graph_distances = _distances(n, pairs)
        scope = {"relation": code["relation"]}
        predicates = {
            "symmetric": all((b, a) in pairs for a, b in pairs),
            "irreflexive": all((a, a) not in pairs for a in range(n)),
            "connected": all(distance is not None for row in graph_distances for distance in row),
            "bipartite": _bipartite(n, pairs),
        }
        if kind == "cut_panel":
            bits = code["bits"]
            predicates["coordinate_consistent"] = (len(set(map(tuple, bits))) == n
                and pairs == {(a, b) for a in range(n) for b in range(n) if _hamming(bits[a], bits[b]) == 1})
            predicates["distance_isometric"] = graph_distances == decoded["distances"]
        elif kind == "symmetric_distance":
            distances = decoded["distances"]
            predicates["display_triangle"] = all(distances[a][c] <= distances[a][b] + distances[b][c]
                                                   for a, b, c in product(range(n), repeat=3))
            predicates["display_exact_distance"] = graph_distances == distances
        records.extend(_record(law, scope, holds) for law, holds in predicates.items())
    return sorted(records, key=_key)


def universal_profile(kind, code):
    """Instantiate constructor proof rules, never testing an input law."""
    validate(kind, code)
    result = []

    def add(law, scope, proof_rule):
        result.append({"law": law, "scope": scope, "proof_rule": proof_rule})

    if kind == "symmetric_table":
        for op in code["ops"]:
            if op["mode"] == "symmetric":
                add("commutative", {"operation": op["symbol"]}, "unordered_arguments")
    elif kind == "fiber_bundle":
        for op in code["ops"]:
            add("congruence_compatible", {"operation": op["symbol"], "partition": 0}, "dependent_output_fibre")
    elif kind == "product_grid":
        for op in code["ops"]:
            for i in range(2):
                add("congruence_compatible", {"operation": op["symbol"], "partition": i}, "coordinatewise_product")
            add("factor_independent", {"operation": op["symbol"]}, "coordinatewise_product")
    elif kind in ("latin_table", "translation_matching"):
        add("row_bijective", {"operation": code["operation"]}, "deletion_permutation")
    elif kind in ("order_hasse", "order_regions"):
        scope = {"relation": code["relation"], "domain": "native_classes"}
        proof = "strict_height_reachability" if kind == "order_hasse" else "distinct_mask_inclusion"
        for law in ("reflexive", "antisymmetric", "transitive"):
            add(law, scope, proof)
        add("incidence_upward", scope, "upward_generation")
    elif kind == "simple_graph":
        for law in ("symmetric", "irreflexive"):
            add(law, {"relation": code["relation"]}, "unordered_edges")
    elif kind == "cut_panel":
        scope = {"relation": code["relation"]}
        for law in ("symmetric", "irreflexive", "coordinate_consistent"):
            add(law, scope, "hamming_one_coordinates")
        add("bipartite", scope, "hamming_parity")
        if code["n"] == 2 ** len(code["bits"][0]):
            for law in ("connected", "distance_isometric"):
                add(law, scope, "complete_cube")
    elif kind == "symmetric_distance":
        for law in ("symmetric", "irreflexive"):
            add(law, {"relation": code["relation"]}, "mirrored_positive_distance")
    return sorted(result, key=_key)


def carrier_frame(kind, code):
    """The fixed signature/dimension/partition parameters of countercodes."""
    validate(kind, code)
    if kind in ("raw_table", "symmetric_table", "fiber_bundle", "product_grid"):
        frame = {"sort": code["sort"], "n": code["n"],
                 "ops": [{key: op[key] for key in (("symbol", "arity", "mode") if "mode" in op else ("symbol", "arity"))}
                         for op in code["ops"]]}
        for key in ("blocks", "dimensions", "coordinates"):
            if key in code:
                frame[key] = deepcopy(code[key])
        return frame
    if kind in ("latin_table", "translation_matching"):
        return {key: code[key] for key in ("sort", "n", "operation")}
    if kind in ("order_hasse", "order_regions"):
        return {**{key: deepcopy(value) for key, value in code.items() if key != "generators"},
                "columns": len(code["generators"])}
    if kind in ("simple_graph", "cut_panel", "symmetric_distance"):
        frame = {key: code[key] for key in ("relation", "sort", "n")}
        if kind == "cut_panel":
            frame["width"] = len(code["bits"][0])
        return frame
    if kind == "raw_matrix":
        return {key: deepcopy(value) for key, value in code.items() if key != "values"}
    return {"length": len(code["values"])}


def _countercodes(kind, code):
    """Deterministic finite candidate search; every yielded code is checked."""
    if kind in ("raw_table", "symmetric_table"):
        for i, op in enumerate(code["ops"]):
            for j, row in enumerate(op["entries"]):
                for value in range(code["n"]):
                    if value != row["value"]:
                        candidate = deepcopy(code)
                        candidate["ops"][i]["entries"][j]["value"] = value
                        yield candidate
    elif kind == "fiber_bundle":
        blocks, classes = code["blocks"], _class_map(code["blocks"])
        for i, op in enumerate(code["ops"]):
            quotient = _table(op["quotient"])
            for j, row in enumerate(op["residuals"]):
                output = quotient[tuple(classes[a] for a in row["args"])]
                for index in range(len(blocks[output])):
                    if index != row["index"]:
                        candidate = deepcopy(code)
                        candidate["ops"][i]["residuals"][j]["index"] = index
                        yield candidate
            for j, row in enumerate(op["quotient"]):
                for value in range(len(blocks)):
                    if value != row["value"]:
                        candidate = deepcopy(code)
                        changed = candidate["ops"][i]
                        changed["quotient"][j]["value"] = value
                        for residual in changed["residuals"]:
                            if [classes[a] for a in residual["args"]] == row["args"]:
                                residual["index"] %= len(blocks[value])
                        yield candidate
    elif kind == "product_grid":
        for i, op in enumerate(code["ops"]):
            for factor, rows in enumerate(op["factors"]):
                for j, row in enumerate(rows):
                    for value in range(code["dimensions"][factor]):
                        if value != row["value"]:
                            candidate = deepcopy(code)
                            candidate["ops"][i]["factors"][factor][j]["value"] = value
                            yield candidate
    elif kind in ("latin_table", "translation_matching"):
        for i, row in enumerate(code["lehmer"]):
            for j, digit in enumerate(row):
                for value in range(code["n"] - j):
                    if value != digit:
                        candidate = deepcopy(code)
                        candidate["lehmer"][i][j] = value
                        yield candidate
    elif kind in ("order_hasse", "order_regions"):
        candidate = deepcopy(code)
        candidate["generators"] = [[] for _ in code["generators"]]
        yield candidate
        for i, generator in enumerate(code["generators"]):
            for g in range(len(code["classes"])):
                candidate = deepcopy(code)
                candidate["generators"][i] = sorted(set(generator) ^ {g})
                yield candidate
    elif kind == "simple_graph":
        candidate = deepcopy(code)
        candidate["edges"] = []
        yield candidate
        candidate = deepcopy(code)
        candidate["edges"] = [list(pair) for pair in combinations(range(code["n"]), 2)]
        yield candidate
        old = set(map(tuple, code["edges"]))
        for pair in combinations(range(code["n"]), 2):
            candidate = deepcopy(code)
            candidate["edges"] = sorted(map(list, old ^ {pair}))
            yield candidate
    elif kind == "cut_panel":
        bits = code["bits"]
        d = len(bits[0])
        occupied = set(map(tuple, bits))
        for i, row in enumerate(bits):
            for alternative in product(range(2), repeat=d):
                if alternative not in occupied:
                    candidate = deepcopy(code)
                    candidate["bits"][i] = list(alternative)
                    yield candidate
    elif kind == "symmetric_distance":
        candidate = deepcopy(code)
        for row in candidate["entries"]:
            row["value"] = 2
        yield candidate
        maximum = max((row["value"] for row in code["entries"]), default=0)
        for i, row in enumerate(code["entries"]):
            for value in sorted({1, 2, code["n"] + 1, maximum + 1}):
                if value != row["value"]:
                    candidate = deepcopy(code)
                    candidate["entries"][i]["value"] = value
                    yield candidate
    elif kind == "raw_matrix":
        for constant in (False, True):
            candidate = deepcopy(code)
            candidate["values"] = [[constant] * code["columns"] for _ in range(code["rows"])]
            yield candidate
        for p in range(code["rows"]):
            for u in range(code["columns"]):
                candidate = deepcopy(code)
                candidate["values"][p][u] = not candidate["values"][p][u]
                yield candidate


def ledger(kind, code):
    """Partition applicable predicates and emit verified admitted countercodes."""
    properties = property_values(kind, code)
    profile = {_key(entry): entry for entry in universal_profile(kind, code)}
    absorbed, external = [], []
    for entry in properties:
        proof = profile.get(_key(entry))
        if proof is None:
            external.append(entry)
        else:
            _require(entry["holds"], "universal carrier rule contradicted its decoded instance")
            absorbed.append({**entry, "proof_rule": proof["proof_rule"]})
    _require(set(profile) == {_key(entry) for entry in absorbed}, "profile names an inapplicable property")
    pending = {_key(entry): entry for entry in external if entry["holds"]}
    admitted = []
    if pending:
        frame = carrier_frame(kind, code)
        for candidate in _countercodes(kind, code):
            _require(wellformed(kind, candidate), "counterconfiguration constructor produced malformed syntax")
            _require(carrier_frame(kind, candidate) == frame, "counterconfiguration changed fixed parameters")
            observed = {_key(entry): entry for entry in property_values(kind, candidate)}
            for key in list(pending):
                if not observed[key]["holds"]:
                    entry = pending.pop(key)
                    admitted.append({"law": entry["law"], "scope": entry["scope"],
                                     "code": deepcopy(candidate), "witness": None})
            if not pending:
                break
    return {
        "qualifies": bool(absorbed),
        "absorbed": absorbed,
        "external": external,
        "illegal_states": {
            "excluded": [{"law": entry["law"], "scope": entry["scope"], "proof_rule": entry["proof_rule"]}
                         for entry in absorbed],
            "admitted": sorted(admitted, key=_key),
        },
    }


def _partition_identity(blocks):
    """The equivalence relation is independent of numeric class labels."""
    return sorted(tuple(sorted(block)) for block in blocks)


def _coordinate_partition(coordinates, dimension):
    blocks = {}
    for element, pair in enumerate(coordinates):
        blocks.setdefault(pair[dimension], []).append(element)
    return _partition_identity(blocks.values())


def input_obligations(structure, discovery, scene):
    """Bind the complete discovery catalogue to this scene's exact scope.

    This is deliberately separate from the input-independent native ledger.
    An obligation can be absorbed only when a native constructor proof applies
    to its exact operation/relation index or its selected input partition.
    Catalogue completeness, exact discovery tables, and obstruction validity
    remain independent external checks.  An obligation whose full signature
    is absent from focus is recorded as omitted, never silently dropped.

    Native class-order obligations refer to the discovered auxiliary quotient
    order, whose classes and order pairs are checked when binding a native
    proof.  The assertion that this order also equals the decoded incidence's
    row-inclusion order remains a separate external obligation.
    """
    kind, code, focus = scene["substrate"], scene["code"], scene["focus"]
    decoded = decode(kind, code)
    profile = {_key(record): record["proof_rule"] for record in universal_profile(kind, code)}
    focused_sorts = set(focus["sorts"])
    focused_operations = set(focus["operations"])
    focused_relations = set(focus["relations"])
    code_operations = {operation["symbol"] for operation in decoded["operations"]}
    code_relations = {relation["symbol"]: relation for relation in decoded["relations"]}
    result = []

    def local_rule(law, scope):
        rule = profile.get(_key({"law": law, "scope": scope}))
        return [] if rule is None else [rule]

    def add(law, scope, holds, active, rules=()):
        rules = sorted(set(rules)) if active and holds else []
        enforcement = "omitted" if not active else ("absorbed" if rules else "external")
        result.append({"law": law, "scope": scope, "holds": bool(holds),
                       "enforcement": enforcement, "proof_rules": rules})

    def operation_active(index):
        operation = structure["operations"][index]
        sorts = set(operation["inputs"]) | {operation["output"]}
        return index in focused_operations and sorts <= focused_sorts

    def relation_active(index):
        return (index in focused_relations
                and set(structure["relations"][index]["sorts"]) <= focused_sorts)

    for laws in discovery["operation_laws"]:
        index = laws["operation"]
        scope = {"operation": index}
        active = operation_active(index)
        truths = {law: laws[law] for law in (
            "commutative", "associative", "idempotent", "row_bijective", "column_bijective")}
        truths["two_sided_identity"] = bool(laws["identities"])
        truths["translation_closure"] = laws["translation_closure"]["holds"]
        for law, holds in truths.items():
            add(law, scope, holds, active, local_rule(law, scope) if index in code_operations else [])
        add("operation_translation_tables_exact", scope, True, active)
        add("operation_translation_compositions_exact", scope, True, active)

    for algebra in discovery["algebras"]:
        sort, indices = algebra["sort"], algebra["operations"]
        scope = {"sort": sort}
        active = sort in focused_sorts and set(indices) <= focused_operations
        same_operational_scope = (kind in ("fiber_bundle", "product_grid")
                                  and code["sort"] == sort and set(indices) <= code_operations)
        matching_products = set()
        if kind == "product_grid" and same_operational_scope:
            for index, decomposition in enumerate(algebra["products"]):
                dimensions = [len(algebra["congruences"][decomposition[side]]["blocks"])
                              for side in ("left", "right")]
                if (code["coordinates"] == decomposition["coordinates"]
                        and code["dimensions"] == dimensions):
                    matching_products.add(index)
        add("congruence_catalogue_complete", scope, True, active)
        add("product_catalogue_complete", scope, True, active)
        add("nontrivial_product_exists", scope, bool(algebra["products"]), active,
            ["coordinatewise_product"] if matching_products else [])
        n = structure["sizes"][sort]
        for index, congruence in enumerate(algebra["congruences"]):
            if not 1 < len(congruence["blocks"]) < n:
                continue
            wanted = _partition_identity(congruence["blocks"])
            rules = []
            if same_operational_scope:
                if kind == "fiber_bundle" and _partition_identity(code["blocks"]) == wanted:
                    rules = ["dependent_output_fibre"]
                elif kind == "product_grid" and any(_coordinate_partition(code["coordinates"], i) == wanted for i in (0, 1)):
                    rules = ["coordinatewise_product"]
            add("congruence_compatible", {"sort": sort, "congruence": index}, True, active, rules)
        for index, _ in enumerate(algebra["products"]):
            add("direct_product_decomposition", {"sort": sort, "product": index}, True, active,
                ["coordinatewise_product"] if index in matching_products else [])

    graphs = {graph["relation"]: graph for graph in discovery["graphs"]}
    for incidence in discovery["incidences"]:
        index = incidence["relation"]
        relation = structure["relations"][index]
        scope = {"relation": index}
        active = relation_active(index)
        for law in ("concept_catalogue_exact", "concept_covers_exact", "row_preorder_exact", "row_quotient_exact"):
            add(law, scope, True, active)
        add("topology", scope, incidence["topology"], active)
        add("topology_obstruction", scope, incidence["topology_obstruction"] is not None, active)
        full_cube = (kind == "cut_panel" and code["relation"] == index
                     and code["n"] == 2 ** len(code["bits"][0]))
        add("graph_eligible", scope, index in graphs, active,
            ["complete_cube", "hamming_one_coordinates"] if full_cube else [])

        native_scope = {"relation": index, "domain": "native_classes"}
        classes = incidence["point_classes"]
        preorder = set(map(tuple, incidence["preorder"]))
        class_order = [[a, b] for a, left in enumerate(classes) for b, right in enumerate(classes)
                       if (left[0], right[0]) in preorder]
        same_native_order = (kind in ("order_hasse", "order_regions")
                             and code["relation"] == index and code["sorts"] == relation["sorts"]
                             and code["classes"] == classes
                             and decoded["auxiliary_order"] == {"size": len(classes), "pairs": class_order})
        for law in ("reflexive", "antisymmetric", "transitive", "incidence_upward"):
            add(law, native_scope, True, active, local_rule(law, native_scope) if same_native_order else [])
        add("row_order_exact", native_scope, True, active)

        if relation["sorts"][0] == relation["sorts"][1]:
            n = structure["sizes"][relation["sorts"][0]]
            pairs = set(map(tuple, relation["tuples"]))
            distances = _distances(n, pairs)
            truths = {
                "symmetric": all((b, a) in pairs for a, b in pairs),
                "irreflexive": all((a, a) not in pairs for a in range(n)),
                "connected": all(value is not None for row in distances for value in row),
                "bipartite": _bipartite(n, pairs),
            }
            matches_signature = (index in code_relations
                                 and code_relations[index]["sorts"] == relation["sorts"])
            for law, holds in truths.items():
                add(law, scope, holds, active, local_rule(law, scope) if matches_signature else [])

    for graph in discovery["graphs"]:
        index = graph["relation"]
        scope, active = {"relation": index}, relation_active(index)
        add("shortest_distances_exact", scope, True, active)
        add("distance_cut_result_exact", scope, True, active)
        add("distance_isometric", scope, graph["obstruction"] is None, active,
            local_rule("distance_isometric", scope))
        add("cut_obstruction", scope, graph["obstruction"] is not None, active)

    result.sort(key=_key)
    _require(len({_key(record) for record in result}) == len(result), "input obligation identities must be unique")
    return result


def bind_input_obligations(structure, discovery, scene):
    """Append exact source obligations after constructing the native ledger."""
    scene["ledger"]["input_obligations"] = input_obligations(structure, discovery, scene)
    return scene


def generate_codes(structure, discovery):
    """Apply only the structural routes declared in CONTRACT.md."""
    scenes = []
    operations, sizes = structure["operations"], structure["sizes"]
    laws = {entry["operation"]: entry for entry in discovery["operation_laws"]}

    def emit(kind, focus, code):
        validate(kind, code)
        scenes.append({"substrate": kind, "focus": focus, "code": code})

    for algebra in discovery["algebras"]:
        sort, indices = algebra["sort"], algebra["operations"]
        n = sizes[sort]
        if not all(len(operations[i]["table"]) == n ** len(operations[i]["inputs"]) for i in indices):
            continue
        focus = {"sorts": [sort], "operations": list(indices), "relations": []}
        raw = {"sort": sort, "n": n, "ops": [
            {"symbol": i, "arity": len(operations[i]["inputs"]), "mode": "full",
             "entries": deepcopy(operations[i]["table"])} for i in indices]}
        emit("raw_table", focus, raw)
        symmetric = deepcopy(raw)
        for op in symmetric["ops"]:
            if laws.get(op["symbol"], {}).get("commutative"):
                op["mode"] = "symmetric"
                op["entries"] = [row for row in op["entries"] if row["args"][0] <= row["args"][1]]
        if any(op["mode"] == "symmetric" for op in symmetric["ops"]):
            emit("symmetric_table", focus, symmetric)
        for congruence in algebra["congruences"]:
            blocks = congruence["blocks"]
            if not 1 < len(blocks) < n:
                continue
            quotient = {op["operation"]: op for op in congruence["quotients"]}
            classes = congruence["map"]
            code = {"sort": sort, "n": n, "blocks": deepcopy(blocks), "ops": []}
            for i in indices:
                code["ops"].append({"symbol": i, "arity": len(operations[i]["inputs"]),
                                    "quotient": deepcopy(quotient[i]["table"]),
                                    "residuals": [{"args": list(row["args"]), "index": blocks[classes[row["value"]]].index(row["value"])}
                                                  for row in operations[i]["table"]]})
            emit("fiber_bundle", focus, code)
        for decomposition in algebra["products"]:
            factors = [algebra["congruences"][decomposition[key]] for key in ("left", "right")]
            quotients = [{op["operation"]: op["table"] for op in factor["quotients"]} for factor in factors]
            code = {"sort": sort, "n": n, "dimensions": [len(factor["blocks"]) for factor in factors],
                    "coordinates": deepcopy(decomposition["coordinates"]),
                    "ops": [{"symbol": i, "arity": len(operations[i]["inputs"]),
                             "factors": [deepcopy(quotient[i]) for quotient in quotients]} for i in indices]}
            emit("product_grid", focus, code)
    for law in discovery["operation_laws"]:
        if not law["row_bijective"]:
            continue
        sort, i = law["sort"], law["operation"]
        focus = {"sorts": [sort], "operations": [i], "relations": []}
        code = {"sort": sort, "n": sizes[sort], "operation": i,
                "lehmer": [_lehmer_encode(row) for row in law["left_translations"]]}
        emit("latin_table", focus, deepcopy(code))
        emit("translation_matching", focus, deepcopy(code))
    graph_relations = {graph["relation"] for graph in discovery["graphs"]}
    for incidence in discovery["incidences"]:
        ri = incidence["relation"]
        if ri in graph_relations:
            continue
        relation = structure["relations"][ri]
        ps, os = relation["sorts"]
        n, m = sizes[ps], sizes[os]
        pairs = set(map(tuple, relation["tuples"]))
        focus = {"sorts": sorted({ps, os}), "operations": [], "relations": [ri]}
        emit("raw_matrix", focus, {"relation": ri, "sorts": [ps, os], "rows": n, "columns": m,
                                    "values": [[(p, u) in pairs for u in range(m)] for p in range(n)]})
        classes = incidence["point_classes"]
        k = len(classes)
        intents = [set(incidence["object_intents"][block[0]]) for block in classes]
        order = {(a, b) for a in range(k) for b in range(k) if intents[a] <= intents[b]}
        generators = []
        for u in range(m):
            members = [c for c in range(k) if u in intents[c]]
            generators.append([c for c in members if not any(other != c and (other, c) in order for other in members)])
        base = {"relation": ri, "sorts": [ps, os], "classes": deepcopy(classes), "generators": generators}
        emit("order_hasse", focus, {**deepcopy(base), "heights": [len(intent) for intent in intents],
                                     "edges": deepcopy(incidence["point_covers"])})
        emit("order_regions", focus, {**deepcopy(base), "site_count": k,
                                       "masks": [[a for a in range(k) if (a, c) in order] for c in range(k)]})
    for graph in discovery["graphs"]:
        ri = graph["relation"]
        sort = structure["relations"][ri]["sorts"][0]
        n = sizes[sort]
        focus = {"sorts": [sort], "operations": [], "relations": [ri]}
        base = {"relation": ri, "sort": sort, "n": n}
        emit("simple_graph", focus, {**base, "edges": deepcopy(graph["edges"])})
        if graph["obstruction"] is None:
            emit("cut_panel", focus, {**base, "bits": deepcopy(graph["coordinates"])})
        else:
            emit("symmetric_distance", focus, {**base, "entries": [
                {"args": [a, b], "value": graph["distances"][a][b]} for a, b in combinations(range(n), 2)]})
    flags = ([law["associative"] for law in discovery["operation_laws"]]
             + [incidence["topology"] for incidence in discovery["incidences"]]
             + [graph["obstruction"] is None for graph in discovery["graphs"]])
    emit("sign_rail", {"sorts": [], "operations": [], "relations": []}, {"values": flags})
    return scenes
