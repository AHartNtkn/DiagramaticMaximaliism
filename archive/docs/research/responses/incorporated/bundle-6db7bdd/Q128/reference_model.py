#!/usr/bin/env python3
"""Independent native semantics for the round-04 frozen finite circuit class.

This module does not import the producer. Native results are obtained by direct
recursive circuit evaluation after actual input-record substitutions; they do
not use polynomial banks, scope profiles, or reader result caches.
"""
from __future__ import annotations

from itertools import combinations, product
import hashlib
import json


FREEZE_SHA256 = "1773eff4d327df03c50c4e2b54c686b2942a8592dc6ae65aea097944cdefced0"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def exact(value, fields, message):
    require(type(value) is dict and set(value) == set(fields), message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def native_model(source):
    exact(source, ("schema", "name", "sorts", "operations", "inputs", "nodes", "output", "use"), "Wrong native top-level fields")
    require(source["schema"] == "q128-04.native-circuit/1", "Wrong native schema")
    require(type(source["name"]) is str, "Native name must be a string")
    require(type(source["sorts"]) is list and source["sorts"], "Sorts must be a nonempty list")
    sorts = {}
    for record in source["sorts"]:
        exact(record, ("id", "values"), "Wrong native sort fields")
        sid, values = record["id"], record["values"]
        require(type(sid) is str and sid not in sorts, "Duplicate or nonstring sort ID")
        require(type(values) is list and values and all(type(v) is str for v in values)
                and len(values) == len(set(values)), "Bad native domain")
        sorts[sid] = tuple(values)
    require(type(source["operations"]) is list, "Operations must be a list")
    operations = {}
    for record in source["operations"]:
        exact(record, ("id", "arguments", "result", "table"), "Wrong native operation fields")
        oid, args, out, rows = record["id"], record["arguments"], record["result"], record["table"]
        require(type(oid) is str and oid not in operations, "Duplicate or nonstring operation ID")
        require(type(args) is list and all(type(s) is str and s in sorts for s in args)
                and type(out) is str and out in sorts, "Ill-typed operation declaration")
        require(type(rows) is list, "Operation table must be a list")
        table = {}
        for row in rows:
            exact(row, ("arguments", "value"), "Wrong operation row fields")
            values, value = row["arguments"], row["value"]
            require(type(values) is list and len(values) == len(args)
                    and all(type(v) is str and v in sorts[s] for s, v in zip(args, values)), "Ill-typed operation argument tuple")
            require(type(value) is str and value in sorts[out], "Ill-typed operation result")
            key = tuple(values)
            require(key not in table or table[key] == value, "Operation is not single-valued")
            table[key] = value
        require(set(table) == set(product(*(sorts[s] for s in args))), "Native operation is not total")
        operations[oid] = {"arguments": tuple(args), "result": out, "table": table}
    require(type(source["inputs"]) is list, "Inputs must be a list")
    inputs = {}
    for record in source["inputs"]:
        exact(record, ("id", "sort", "value", "editable"), "Wrong native input fields")
        iid, sort, value = record["id"], record["sort"], record["value"]
        require(type(iid) is str and iid not in inputs, "Duplicate or nonstring native input ID")
        require(type(sort) is str and sort in sorts and type(value) is str and value in sorts[sort], "Ill-typed input record")
        require(type(record["editable"]) is bool, "Editable must be Boolean")
        inputs[iid] = {"sort": sort, "value": value, "editable": record["editable"]}
    require(type(source["nodes"]) is list, "Nodes must be a list")
    nodes = {}
    for record in source["nodes"]:
        exact(record, ("id", "operation", "arguments"), "Wrong native node fields")
        nid, oid = record["id"], record["operation"]
        require(type(nid) is str and nid not in nodes, "Duplicate or nonstring node ID")
        require(type(oid) is str and oid in operations and type(record["arguments"]) is list, "Bad node operation")
        nodes[nid] = {"operation": oid, "arguments": record["arguments"]}
    visiting, completed, order, node_sorts = set(), set(), [], {}

    def ref_sort(ref):
        require(type(ref) is dict and len(ref) == 1, "A reference must have exactly one tag")
        if "input" in ref:
            require(type(ref["input"]) is str and ref["input"] in inputs, "Unknown native input reference")
            return inputs[ref["input"]]["sort"]
        if "node" in ref:
            require(type(ref["node"]) is str and ref["node"] in nodes, "Unknown calculation reference")
            return visit(ref["node"])
        require("constant" in ref, "Unknown reference tag")
        constant = ref["constant"]
        exact(constant, ("sort", "value"), "Wrong constant-reference fields")
        sort, value = constant["sort"], constant["value"]
        require(type(sort) is str and sort in sorts and type(value) is str and value in sorts[sort], "Ill-typed constant")
        return sort

    def visit(nid):
        require(nid not in visiting, "Native calculation has a cycle")
        if nid in completed:
            return node_sorts[nid]
        visiting.add(nid)
        node = nodes[nid]
        op = operations[node["operation"]]
        require(len(node["arguments"]) == len(op["arguments"]), "Wrong native operation arity")
        require(tuple(ref_sort(ref) for ref in node["arguments"]) == op["arguments"], "Ill-typed native calculation edge")
        visiting.remove(nid)
        completed.add(nid)
        node_sorts[nid] = op["result"]
        order.append(nid)
        return op["result"]

    for nid in nodes:
        visit(nid)
    output_sort = ref_sort(source["output"])
    exact(source["use"], ("scope_permission",), "Wrong native use fields")
    permission = source["use"]["scope_permission"]
    require(permission in ("single_only", "uniform_equal_inputs"), "Unknown uniform-edit permission")
    return {"source": source, "sorts": sorts, "operations": operations,
            "inputs": inputs, "nodes": nodes, "output": source["output"],
            "output_sort": output_sort, "node_sorts": node_sorts,
            "topological_order": tuple(order), "permission": permission,
            "initial_assignment": {iid: record["value"] for iid, record in inputs.items()}}


def assignment(model, values=None):
    values = model["initial_assignment"] if values is None else values
    require(type(values) is dict and set(values) == set(model["inputs"]), "Assignment must name every native input exactly once")
    require(all(type(value) is str and value in model["sorts"][model["inputs"][iid]["sort"]]
                for iid, value in values.items()), "Assignment has an ill-typed value")
    return dict(values)


def evaluate(model, values=None, with_trace=False):
    values = assignment(model, values)
    trace = {}

    def read(ref):
        if "input" in ref:
            return values[ref["input"]]
        if "constant" in ref:
            return ref["constant"]["value"]
        nid = ref["node"]
        if nid not in trace:
            node = model["nodes"][nid]
            op = model["operations"][node["operation"]]
            args = tuple(read(ref) for ref in node["arguments"])
            trace[nid] = op["table"][args]
        return trace[nid]

    result = read(model["output"])
    return (result, trace) if with_trace else result


def all_assignments(model):
    ids = tuple(model["inputs"])
    for values in product(*(model["sorts"][model["inputs"][iid]["sort"]] for iid in ids)):
        yield dict(zip(ids, values))


def eligible_scopes(model, values=None, selected=None):
    values = assignment(model, values)
    if selected is not None:
        require(type(selected) is str and selected in model["inputs"] and model["inputs"][selected]["editable"], "Selected input is not editable")
    editable = [iid for iid, record in model["inputs"].items() if record["editable"]]
    scopes = []
    for size in range(1, (1 if model["permission"] == "single_only" else len(editable)) + 1):
        for scope in combinations(editable, size):
            if selected is not None and selected not in scope:
                continue
            first = scope[0]
            if all(model["inputs"][iid]["sort"] == model["inputs"][first]["sort"] and values[iid] == values[first] for iid in scope):
                scopes.append(scope)
    return tuple(scopes)


def check_scope(model, values, scope, selected=None):
    require(type(scope) in (list, tuple) and all(type(iid) is str for iid in scope)
            and len(scope) == len(set(scope)), "Scope must give distinct native input IDs")
    supplied = frozenset(scope)
    canonical = next((s for s in eligible_scopes(model, values, selected) if frozenset(s) == supplied), None)
    require(canonical is not None, "Scope is not eligible in this native assignment")
    return canonical


def substitute(model, values, scope, value, selected=None):
    values = assignment(model, values)
    scope = check_scope(model, values, scope, selected)
    sort = model["inputs"][scope[0]]["sort"]
    require(type(value) is str and value in model["sorts"][sort], "Replacement value has wrong native sort")
    changed = dict(values)
    for iid in scope:
        changed[iid] = value
    return {"scope": scope, "value": value, "assignment": changed, "output": evaluate(model, changed)}


def response(model, scope, values=None):
    values = assignment(model, values)
    scope = check_scope(model, values, scope)
    sort = model["inputs"][scope[0]]["sort"]
    return tuple(substitute(model, values, scope, value)["output"] for value in model["sorts"][sort])


def response_groups(model, values=None):
    values = assignment(model, values)
    groups = {}
    for scope in eligible_scopes(model, values):
        sort = model["inputs"][scope[0]]["sort"]
        groups.setdefault((sort, response(model, scope, values)), []).append(scope)
    return {key: tuple(scopes) for key, scopes in groups.items()}


def achievement(model, selected, targets, values=None, commitment="discover", scope=None, genuine_change=False):
    values = assignment(model, values)
    require(type(genuine_change) is bool, "Genuine-change flag must be Boolean")
    require(type(targets) in (list, tuple, set, frozenset) and all(type(v) is str and v in model["sorts"][model["output_sort"]] for v in targets), "Target contains a value of the wrong output sort")
    require(commitment in ("one", "chosen", "discover"), "Unknown scope commitment")
    scopes = eligible_scopes(model, values, selected)
    if commitment == "one":
        require(scope is None, "One commitment does not take another scope")
        scopes = ((selected,),)
    elif commitment == "chosen":
        scopes = (check_scope(model, values, scope, selected),)
    else:
        require(scope is None, "Discover commitment must not supply the useful scope")
    targets = frozenset(targets)
    realizations = []
    for k in scopes:
        sort = model["inputs"][k[0]]["sort"]
        for value in model["sorts"][sort]:
            if genuine_change and value == values[k[0]]:
                continue
            candidate = substitute(model, values, k, value, selected)
            if candidate["output"] in targets:
                realizations.append(candidate)
    successful = sorted({r["scope"] for r in realizations}, key=lambda k: (len(k), k))
    minimal = [k for k in successful if not any(set(j) < set(k) for j in successful)]
    return {"realizations": realizations, "minimal_scopes": minimal}


def target_sets(model):
    values = model["sorts"][model["output_sort"]]
    for bits in product((False, True), repeat=len(values)):
        yield tuple(v for v, keep in zip(values, bits) if keep)


def polynomial_tables(model, source_sort):
    """Small-domain reference: saturation by all existing typed function tuples."""
    require(source_sort in model["sorts"], "Unknown source sort")
    domain = model["sorts"][source_sort]
    known = {sort: {tuple(value for _ in domain) for value in values}
             for sort, values in model["sorts"].items()}
    known[source_sort].add(tuple(domain))
    changed = True
    while changed:
        changed = False
        staged = {sort: set(rows) for sort, rows in known.items()}
        for op in model["operations"].values():
            for arguments in product(*(tuple(known[sort]) for sort in op["arguments"])):
                result = tuple(op["table"][tuple(function[j] for function in arguments)]
                               for j in range(len(domain)))
                staged[op["result"]].add(result)
        for sort in known:
            if staged[sort] != known[sort]:
                changed = True
        known = staged
    return {sort: frozenset(rows) for sort, rows in known.items()}


def distinguish(model, scope_a, scope_b, values=None):
    values = assignment(model, values)
    a, b = response(model, scope_a, values), response(model, scope_b, values)
    sort_a = model["inputs"][scope_a[0]]["sort"]
    sort_b = model["inputs"][scope_b[0]]["sort"]
    require(sort_a == sort_b, "Response equality requires the same native source sort")
    return tuple({"value": value, "left": left, "right": right}
                 for value, left, right in zip(model["sorts"][sort_a], a, b) if left != right)
