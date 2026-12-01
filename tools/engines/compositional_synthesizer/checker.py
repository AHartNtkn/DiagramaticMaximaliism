#!/usr/bin/env python3
"""Isolated Q55 revision-2 certificate checker.

This program deliberately imports no Q55 module.  It derives finite-table
semantics, structural results, scene readings and quality costs independently.
Its only dependencies are the Python standard library.
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path


class CheckError(ValueError):
    """A finite specification or its certificate is invalid."""


def require(condition, message):
    if not condition:
        raise CheckError(message)


def exact(actual, expected, context):
    """Compare JSON values without Python's True == 1 coercion."""
    left = json.dumps(actual, sort_keys=True, separators=(",", ":"), allow_nan=False)
    right = json.dumps(expected, sort_keys=True, separators=(",", ":"), allow_nan=False)
    require(left == right, context + " differs from independent recomputation")


def integer(value):
    return type(value) is int


def keys(record, required, context, optional=()):
    require(type(record) is dict, context + " must be a record")
    require(set(required) <= set(record), context + " has missing fields")
    require(set(record) <= set(required) | set(optional), context + " has undeclared fields")


def sequence(value, context):
    require(type(value) is list, context + " must be an array")
    return value


def names(records, context):
    result = []
    for item in records:
        require(type(item) is dict and type(item.get("id")) is str and item["id"],
                context + " requires nonempty string identifiers")
        result.append(item["id"])
    require(len(set(result)) == len(result), context + " identifiers must be distinct")
    return result


def validate_raw_tables(raw):
    """Validate the one signature grammar, before trusting any certificate."""
    keys(raw, ("sorts", "relations", "operations", "tasks"), "specification")
    sorts = sequence(raw["sorts"], "sorts")
    relations = sequence(raw["relations"], "relations")
    operations = sequence(raw["operations"], "operations")
    require(sequence(raw["tasks"], "tasks"), "at least one task is required")
    require(sorts, "at least one nonempty sort is required")
    sort_names = names(sorts, "sort")
    names(relations, "relation")
    names(operations, "operation")
    elements = {}
    for sort in sorts:
        keys(sort, ("id", "elements"), "sort")
        members = sequence(sort["elements"], "sort elements")
        require(members and all(type(member) is str and member for member in members),
                "sort elements must be nonempty string identifiers")
        require(len(set(members)) == len(members), "a sort has repeated element identifiers")
        elements[sort["id"]] = set(members)
    for relation in relations:
        keys(relation, ("id", "sorts", "tuples"), "relation")
        signature = sequence(relation["sorts"], "relation sorts")
        require(all(type(sort) is str and sort in elements for sort in signature),
                "relation references an unknown sort")
        tuples = sequence(relation["tuples"], "relation tuples")
        seen = set()
        for entry in tuples:
            sequence(entry, "relation tuple")
            require(len(entry) == len(signature), "relation tuple has the wrong arity")
            require(all(type(value) is str and value in elements[sort]
                        for value, sort in zip(entry, signature)),
                    "relation tuple references an element outside its declared sort")
            require(tuple(entry) not in seen, "relation table repeats a tuple")
            seen.add(tuple(entry))
    for operation in operations:
        keys(operation, ("id", "inputs", "output", "table"), "operation")
        signature = sequence(operation["inputs"], "operation inputs")
        require(all(type(sort) is str and sort in elements for sort in signature),
                "operation references an unknown input sort")
        output = operation["output"]
        require(type(output) is str and output in elements,
                "operation references an unknown output sort")
        table = sequence(operation["table"], "operation table")
        seen = set()
        for entry in table:
            keys(entry, ("args", "value"), "operation table entry")
            arguments = sequence(entry["args"], "operation arguments")
            require(len(arguments) == len(signature), "operation row has the wrong arity")
            require(all(type(value) is str and value in elements[sort]
                        for value, sort in zip(arguments, signature)),
                    "operation argument lies outside its declared sort")
            require(type(entry["value"]) is str and entry["value"] in elements[output],
                    "operation value lies outside its output sort")
            require(tuple(arguments) not in seen, "operation table repeats an argument tuple")
            seen.add(tuple(arguments))
    return {"sorts": sort_names, "elements": elements}


def validate_normalization(raw, normalized, mapping):
    """Check an explicit finite isomorphism; identifiers have no semantics."""
    validate_raw_tables(raw)
    keys(normalized, ("sizes", "relations", "operations"), "normalized tables")
    keys(mapping, ("sorts", "elements", "relations", "operations"), "normalization map")
    raw_sorts = {sort["id"]: sort for sort in raw["sorts"]}
    raw_relations = {relation["id"]: relation for relation in raw["relations"]}
    raw_operations = {operation["id"]: operation for operation in raw["operations"]}
    for label, source in (("sorts", raw_sorts), ("relations", raw_relations), ("operations", raw_operations)):
        values = sequence(mapping[label], "normalization " + label)
        require(all(type(value) is str for value in values), "normalization identifiers must be strings")
        require(len(values) == len(source) and set(values) == set(source),
                "normalization " + label + " is not a bijection")
    element_orders = sequence(mapping["elements"], "normalization elements")
    require(len(element_orders) == len(raw_sorts), "normalization element sort count differs")
    indices = {name: index for index, name in enumerate(mapping["sorts"])}
    element_indices = {}
    for sort_name, order in zip(mapping["sorts"], element_orders):
        sequence(order, "normalization element order")
        require(all(type(value) is str for value in order), "element normalization identifiers must be strings")
        members = raw_sorts[sort_name]["elements"]
        require(len(order) == len(members) and set(order) == set(members),
                "element normalization is not a bijection")
        element_indices[sort_name] = {name: index for index, name in enumerate(order)}
    expected = {"sizes": [len(order) for order in element_orders], "relations": [], "operations": []}
    for name in mapping["relations"]:
        relation = raw_relations[name]
        signature = relation["sorts"]
        expected["relations"].append({
            "sorts": [indices[sort] for sort in signature],
            "tuples": sorted([[element_indices[sort][value] for sort, value in zip(signature, entry)]
                              for entry in relation["tuples"]]),
        })
    for name in mapping["operations"]:
        operation = raw_operations[name]
        signature = operation["inputs"]
        rows = [{"args": [element_indices[sort][value] for sort, value in zip(signature, entry["args"])],
                 "value": element_indices[operation["output"]][entry["value"]]}
                for entry in operation["table"]]
        expected["operations"].append({"inputs": [indices[sort] for sort in signature],
                                        "output": indices[operation["output"]],
                                        "table": sorted(rows, key=lambda row: row["args"])})
    exact(normalized, expected, "normalized finite tables")
    return {"sorts": indices, "elements": element_indices,
            "relations": {name: index for index, name in enumerate(mapping["relations"])},
            "operations": {name: index for index, name in enumerate(mapping["operations"])}}


OBSERVATIONS = {
    "model": "finite-probes-v2",
    "arithmetic": "free",
    "cache": False,
    "short_circuit": False,
    "quantifiers": "all assignments, including after a decisive witness",
    "query_identifiers": "given; equality requires zero probes even for an omitted sort",
    "unit": "one cell, site, or edge-slot observation",
    "costs": {
        "table_cell": 1, "matrix_cell": 1, "distance_cell": 1,
        "translation_matching_operation": 2, "product_operation": "arity+3", "fibre_operation": "arity+3",
        "graph_adjacency": 1, "graph_distance": "n*(n-1)/2", "cut_adjacency_or_distance": "2*d",
        "order_hasse_incidence": "1+k+k*(k-1)/2", "order_regions_incidence": "1+k+2*k*site_count",
    },
    "unsupported": {
        "answers": None, "costs": None, "total": None, "worst": None,
        "comparison": "probe axes use zero lower bounds; unsupported_cases equals cases",
    },
    "forced_crossings": {
        "simple_graph": "exact minimum over all convex vertex orders",
        "order_hasse": "exact minimum over class permutations within each existing equal-height level's geometric slots",
        "other": "zero universal lower bound, not a template crossing minimum",
    },
    "sequential_cost_axes": ["collapsed_pairs", "omitted_entries", "unsupported_cases", "total_probes", "worst_probes"],
    "joint_cost_axes": ["collapsed_pairs", "omitted_entries", "unsupported_cases", "total_probes", "worst_probes",
                         "marks", "proper_crossings", "node_edge_hits", "coincidences", "forced_crossings"],
    "joint_benefit_axes": ["enclosure_pairs", "reflection_matches", "translation_matches", "grid_alignment_pairs",
                            "convex_regions", "compactness_sum", "crossing_free_reach_pairs"],
    "comparison": "minimize each cost; maximize each benefit; no scalar weights",
}


def normalize_tasks(raw, normalized, indices):
    """Independently check expression typing and replace opaque identifiers."""
    tasks = raw["tasks"]
    names(tasks, "task")

    def sort_index(name):
        require(type(name) is str and name in indices["sorts"], "task references an unknown sort")
        return indices["sorts"][name]

    def expression(term, environment):
        require(type(term) is dict and len(term) == 1, "expression must have one constructor")
        constructor, payload = next(iter(term.items()))
        if constructor == "var":
            require(type(payload) is str and payload in environment, "unbound task variable")
            return {"var": payload}, environment[payload]
        if constructor == "const":
            keys(payload, ("sort", "element"), "constant")
            sort = sort_index(payload["sort"])
            members = indices["elements"][payload["sort"]]
            require(type(payload["element"]) is str and payload["element"] in members,
                    "constant references an unknown element")
            return {"const": {"sort": sort, "element": members[payload["element"]]}}, ("element", sort)
        if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            keys(payload, ("symbol", "args"), constructor)
            source = "operations" if constructor == "op" else "relations"
            symbol_name = payload["symbol"]
            require(type(symbol_name) is str and symbol_name in indices[source],
                    "task references an unknown " + source + " symbol")
            symbol = indices[source][symbol_name]
            arguments = [expression(argument, environment)
                         for argument in sequence(payload["args"], "expression arguments")]
            if constructor == "op":
                operation = normalized["operations"][symbol]
                expected = [("element", sort) for sort in operation["inputs"]]
                result_type = ("element", operation["output"])
            else:
                signature = normalized["relations"][symbol]["sorts"]
                if constructor == "rel":
                    expected = [("element", sort) for sort in signature]
                else:
                    require(len(signature) == 2, constructor + " requires a binary relation")
                    if constructor == "distance":
                        require(signature[0] == signature[1], "distance requires a homogeneous relation")
                    expected = [("element", signature[0]),
                                ("set" if constructor == "adherence" else "element", signature[0])]
                result_type = "number" if constructor == "distance" else "bool"
            require([item[1] for item in arguments] == expected, constructor + " argument types do not match")
            return {constructor: {"symbol": symbol, "args": [item[0] for item in arguments]}}, result_type
        if constructor in ("eq", "leq"):
            sequence(payload, constructor + " operands")
            require(len(payload) == 2, constructor + " requires two operands")
            left, right = [expression(item, environment) for item in payload]
            require(left[1] == right[1], constructor + " requires equal operand types")
            if constructor == "leq":
                require(left[1] == "number", "leq compares numerical distance results")
            return {constructor: [left[0], right[0]]}, "bool"
        if constructor == "not":
            value, value_type = expression(payload, environment)
            require(value_type == "bool", "not requires a Boolean expression")
            return {"not": value}, "bool"
        if constructor in ("and", "or"):
            operands = [expression(item, environment) for item in sequence(payload, constructor + " operands")]
            require(all(item[1] == "bool" for item in operands), constructor + " requires Boolean expressions")
            return {constructor: [item[0] for item in operands]}, "bool"
        if constructor in ("exists", "forall"):
            keys(payload, ("var", "sort", "body"), constructor)
            variable = payload["var"]
            require(type(variable) is str and variable, "quantifier variable must be a nonempty identifier")
            sort = sort_index(payload["sort"])
            local = dict(environment)
            local[variable] = ("element", sort)
            body, body_type = expression(payload["body"], local)
            require(body_type == "bool", "quantifier requires a Boolean body")
            return {constructor: {"var": variable, "sort": sort, "body": body}}, "bool"
        raise CheckError("unknown expression constructor: " + str(constructor))

    result = []
    for task in tasks:
        keys(task, ("id", "variables", "expression"), "task")
        variables = sequence(task["variables"], "task variables")
        names(variables, "variable")
        environment = {}
        normalized_variables = []
        for variable in variables:
            require(type(variable) is dict and set(variable) in ({"id", "sort"}, {"id", "subsets"}),
                    "variable must declare exactly sort or subsets")
            mode = "sort" if "sort" in variable else "subsets"
            sort = sort_index(variable[mode])
            normalized_variables.append({"id": variable["id"], mode: sort})
            environment[variable["id"]] = ("element" if mode == "sort" else "set", sort)
        value, _ = expression(task["expression"], environment)
        result.append({"id": task["id"], "variables": normalized_variables, "expression": value})
    return result


def _partitions(size):
    """Enumerate canonical restricted-growth maps, in lexical order."""
    if size == 0:
        yield ()
        return

    def extend(prefix, high):
        if len(prefix) == size:
            yield tuple(prefix)
            return
        for value in range(high + 2):
            yield from extend(prefix + [value], max(value, high))

    yield from extend([0], 0)


def _product_domains(sizes):
    return itertools.product(*(range(size) for size in sizes))


def _table(operation):
    return {tuple(row["args"]): row["value"] for row in operation["table"]}


def _algebra(normalized, sort, operation_indices):
    size = normalized["sizes"][sort]
    require(size <= 8, "algebra sort exceeds the declared exhaustive bound of eight")
    operations = normalized["operations"]
    tables = {index: _table(operations[index]) for index in operation_indices}
    congruences = []
    examined = 0
    for projection in _partitions(size):
        examined += 1
        block_count = max(projection) + 1
        quotient_records = []
        valid = True
        for index in operation_indices:
            arity = len(operations[index]["inputs"])
            table = tables[index]
            fiber_results = {}
            for arguments in _product_domains([size] * arity):
                quotient_arguments = tuple(projection[x] for x in arguments)
                result = None if arguments not in table else projection[table[arguments]]
                if quotient_arguments in fiber_results:
                    if fiber_results[quotient_arguments] != result:
                        valid = False
                        break
                else:
                    fiber_results[quotient_arguments] = result
            if not valid:
                break
            quotient_records.append({
                "operation": index,
                "inputs": arity,
                "table": [
                    {"args": list(arguments), "value": result}
                    for arguments, result in sorted(fiber_results.items()) if result is not None
                ],
            })
        if valid:
            congruences.append({
                "blocks": [[x for x in range(size) if projection[x] == k]
                           for k in range(block_count)],
                "map": list(projection),
                "quotients": quotient_records,
            })
    products = []
    for left_index, right_index in itertools.combinations(range(len(congruences)), 2):
        left = congruences[left_index]
        right = congruences[right_index]
        left_size, right_size = len(left["blocks"]), len(right["blocks"])
        if not (1 < left_size < size and 1 < right_size < size and left_size * right_size == size):
            continue
        coordinates = [(left["map"][x], right["map"][x]) for x in range(size)]
        inverse = {pair: x for x, pair in enumerate(coordinates)}
        if len(inverse) != size:
            continue
        reconstructs = True
        for position, operation_index in enumerate(operation_indices):
            arity = len(operations[operation_index]["inputs"])
            left_table = _table(left["quotients"][position])
            right_table = _table(right["quotients"][position])
            source_table = tables[operation_index]
            for arguments in _product_domains([size] * arity):
                left_arguments = tuple(left["map"][x] for x in arguments)
                right_arguments = tuple(right["map"][x] for x in arguments)
                source_defined = arguments in source_table
                product_defined = left_arguments in left_table and right_arguments in right_table
                if source_defined != product_defined:
                    reconstructs = False
                    break
                if source_defined:
                    recovered = inverse[(left_table[left_arguments], right_table[right_arguments])]
                    if recovered != source_table[arguments]:
                        reconstructs = False
                        break
            if not reconstructs:
                break
        if reconstructs:
            products.append({"left": left_index, "right": right_index,
                             "coordinates": [list(pair) for pair in coordinates]})
    return {"sort": sort, "operations": operation_indices,
            "partitions_examined": examined, "congruences": congruences, "products": products}


def _topology_obstruction(extents, size):
    family = set(map(frozenset, extents))
    if frozenset() not in family:
        return {"type": "missing_empty", "required": []}
    full = frozenset(range(size))
    if full not in family:
        return {"type": "missing_full", "required": list(range(size))}
    ordered = sorted(family, key=lambda value: (len(value), tuple(sorted(value))))
    for operation, label in ((frozenset.union, "union_not_closed"),
                             (frozenset.intersection, "intersection_not_closed")):
        for left, right in itertools.combinations(ordered, 2):
            result = operation(left, right)
            if result not in family:
                return {"type": label, "left": sorted(left), "right": sorted(right),
                        "result": sorted(result)}
    return None


def _incidence(normalized, relation_index):
    relation = normalized["relations"][relation_index]
    point_count, attribute_count = (normalized["sizes"][s] for s in relation["sorts"])
    require(point_count <= 8, "incidence point sort exceeds the declared exhaustive bound of eight")
    table = set(map(tuple, relation["tuples"]))
    rows = [frozenset(a for a in range(attribute_count) if (p, a) in table)
            for p in range(point_count)]
    columns = [frozenset(p for p in range(point_count) if (p, a) in table)
               for a in range(attribute_count)]
    closed = set()
    for mask in range(1 << point_count):
        points = [p for p in range(point_count) if mask & (1 << p)]
        intent = frozenset(a for a in range(attribute_count)
                           if all(a in rows[p] for p in points))
        extent = frozenset(p for p in range(point_count) if intent <= rows[p])
        closed.add((tuple(sorted(extent)), tuple(sorted(intent))))
    concept_pairs = sorted(closed, key=lambda pair: (len(pair[0]), pair[0], pair[1]))
    concepts = [{"extent": list(extent), "intent": list(intent)} for extent, intent in concept_pairs]
    concept_extents = [frozenset(extent) for extent, _ in concept_pairs]
    covers = [[i, j] for i, lower in enumerate(concept_extents)
              for j, upper in enumerate(concept_extents)
              if lower < upper and not any(lower < middle < upper for middle in concept_extents)]
    preorder = [[p, q] for p in range(point_count) for q in range(point_count) if rows[p] <= rows[q]]
    classes = []
    seen_rows = set()
    for p, row in enumerate(rows):
        if row not in seen_rows:
            seen_rows.add(row)
            classes.append([q for q in range(point_count) if rows[q] == row])
    class_rows = [rows[group[0]] for group in classes]
    point_covers = [[i, j] for i, lower in enumerate(class_rows)
                    for j, upper in enumerate(class_rows)
                    if lower < upper and not any(lower < middle < upper for middle in class_rows)]
    obstruction = _topology_obstruction(columns, point_count)
    return {"relation": relation_index, "concepts": concepts, "covers": covers,
            "preorder": preorder, "point_classes": classes, "point_covers": point_covers,
            "attribute_extents": [sorted(column) for column in columns],
            "object_intents": [sorted(row) for row in rows],
            "topology": obstruction is None, "topology_obstruction": obstruction}


def _graph(normalized, relation_index):
    relation = normalized["relations"][relation_index]
    if len(relation["sorts"]) != 2 or relation["sorts"][0] != relation["sorts"][1]:
        return None
    table = set(map(tuple, relation["tuples"]))
    if not table or any(x == y or (y, x) not in table for x, y in table):
        return None
    size = normalized["sizes"][relation["sorts"][0]]
    adjacency = [sorted(y for x, y in table if x == vertex) for vertex in range(size)]
    distances = []
    for start in range(size):
        values = [None] * size
        values[start] = 0
        queue = deque([start])
        while queue:
            vertex = queue.popleft()
            for neighbor in adjacency[vertex]:
                if values[neighbor] is None:
                    values[neighbor] = values[vertex] + 1
                    queue.append(neighbor)
        if None in values:
            return None
        distances.append(values)
    edges = sorted([x, y] for x, y in table if x < y)
    for x, y in edges:
        for vertex in range(size):
            if distances[vertex][x] == distances[vertex][y]:
                return {"relation": relation_index, "edges": edges, "distances": distances,
                        "cuts": [], "coordinates": [[] for _ in range(size)],
                        "obstruction": {"type": "tie", "edge": [x, y], "vertex": vertex,
                                        "distances": [distances[vertex][x], distances[vertex][y]]}}
    cut_set = set()
    for x, y in edges:
        near_x = tuple(v for v in range(size) if distances[v][x] < distances[v][y])
        near_y = tuple(v for v in range(size) if distances[v][y] < distances[v][x])
        cut_set.add(min(near_x, near_y))
    cuts = sorted(cut_set)
    coordinates = [[0 if vertex in cut else 1 for cut in cuts] for vertex in range(size)]
    obstruction = None
    for x, y in itertools.combinations(range(size), 2):
        hamming = sum(left != right for left, right in zip(coordinates[x], coordinates[y]))
        if hamming != distances[x][y]:
            obstruction = {"type": "distance_mismatch", "pair": [x, y],
                           "graph_distance": distances[x][y], "hamming_distance": hamming}
            break
    return {"relation": relation_index, "edges": edges, "distances": distances,
            "cuts": [list(cut) for cut in cuts], "coordinates": coordinates,
            "obstruction": obstruction}


def _operation_laws(normalized):
    """Check total binary laws directly, retaining every translation composite."""
    records = []
    for index, operation in enumerate(normalized["operations"]):
        sort = operation["output"]
        if operation["inputs"] != [sort, sort]:
            continue
        size = normalized["sizes"][sort]
        values = _table(operation)
        arguments = list(itertools.product(range(size), repeat=2))
        if len(values) != size * size or any(pair not in values for pair in arguments):
            continue
        left_translations = [[values[a, x] for x in range(size)] for a in range(size)]
        right_translations = [[values[x, a] for x in range(size)] for a in range(size)]
        witness = None
        for a, b, c in itertools.product(range(size), repeat=3):
            left = values[values[a, b], c]
            right = values[a, values[b, c]]
            if left != right:
                witness = {"a": a, "b": b, "c": c, "left": left, "right": right}
                break
        compositions = []
        for a, b in arguments:
            product = values[a, b]
            compositions.append({
                "a": a, "b": b, "product": product,
                "composed": [values[a, values[b, x]] for x in range(size)],
                "direct": [values[product, x] for x in range(size)],
            })
        closure_witness = (None if witness is None else {
            "a": witness["a"], "b": witness["b"], "c": witness["c"],
            "left": witness["right"], "right": witness["left"],
        })
        records.append({
            "operation": index, "sort": sort, "total": True,
            "commutative": all(values[a, b] == values[b, a] for a, b in arguments),
            "associative": witness is None,
            "idempotent": all(values[x, x] == x for x in range(size)),
            "row_bijective": all(len(set(row)) == size for row in left_translations),
            "column_bijective": all(len(set(row)) == size for row in right_translations),
            "identities": [e for e in range(size)
                           if all(values[e, x] == x and values[x, e] == x for x in range(size))],
            "left_translations": left_translations,
            "right_translations": right_translations,
            "associativity_witness": witness,
            "translation_closure": {"holds": witness is None, "witness": closure_witness,
                                    "compositions": compositions},
        })
    return records


def independent_structure(normalized):
    """Recompute every declared detector, including exhaustive negative results."""
    algebras = []
    for sort in range(len(normalized["sizes"])):
        indices = [index for index, operation in enumerate(normalized["operations"])
                   if operation["output"] == sort and all(s == sort for s in operation["inputs"])]
        if indices:
            algebras.append(_algebra(normalized, sort, indices))
    incidences = [_incidence(normalized, index)
                  for index, relation in enumerate(normalized["relations"])
                  if len(relation["sorts"]) == 2]
    graphs = []
    for index in range(len(normalized["relations"])):
        graph = _graph(normalized, index)
        if graph is not None:
            graphs.append(graph)
    return {"algebras": algebras, "incidences": incidences, "graphs": graphs,
            "operation_laws": _operation_laws(normalized)}


def _address(value):
    sequence(value, "geometry address")
    require(value and all(type(item) in (str, int) for item in value), "invalid geometry address")
    return tuple(value)


def _cross(first, second, third):
    return ((second[0] - first[0]) * (third[1] - first[1])
            - (second[1] - first[1]) * (third[0] - first[0]))


def _proper_intersection(a, b, c, d):
    return _cross(a, b, c) * _cross(a, b, d) < 0 and _cross(c, d, a) * _cross(c, d, b) < 0


def _rectangle_area(tile):
    return (tile[2] - tile[0]) * (tile[3] - tile[1])


def _rectangle_overlap(first, second):
    return (max(0, min(first[2], second[2]) - max(first[0], second[0]))
            * max(0, min(first[3], second[3]) - max(first[1], second[1])))


def _hull_twice_area(points):
    ordered = sorted(set(points))
    if len(ordered) < 3:
        return 0
    lower = []
    for point in ordered:
        while len(lower) >= 2 and _cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(ordered):
        while len(upper) >= 2 and _cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    polygon = lower[:-1] + upper[:-1]
    return abs(sum(first[0] * second[1] - first[1] * second[0]
                   for first, second in zip(polygon, polygon[1:] + polygon[:1])))


def _point_in_tiles(point, tiles):
    return any(x0 <= point[0] <= x1 and y0 <= point[1] <= y1
               for x0, y0, x1, y1 in tiles)


def _geometry(geometry):
    """Validate geometry syntax and recompute every spatial count independently."""
    keys(geometry, ("nodes", "edges", "cells", "regions", "panes"), "geometry")
    nodes, cells = {}, {}
    for label, destination in (("nodes", nodes), ("cells", cells)):
        for record in sequence(geometry[label], "geometry " + label):
            required = ("key", "x", "y", "value") if label == "cells" else ("key", "x", "y")
            keys(record, required, "geometry " + label[:-1])
            address = _address(record["key"])
            require(address not in destination, "repeated semantic geometry address")
            require(integer(record["x"]) and integer(record["y"]), "geometry coordinates must be integers")
            if label == "cells":
                require(record["value"] is None or type(record["value"]) in (str, int, float, bool),
                        "cell value must be a JSON scalar")
                json.dumps(record["value"], allow_nan=False)
            destination[address] = record
    require(not set(nodes) & set(cells), "a semantic address labels both a node and a cell")
    all_sites = dict(nodes)
    all_sites.update(cells)
    locations = {key: (record["x"], record["y"]) for key, record in all_sites.items()}
    edges = []
    edge_modes = []
    for edge in sequence(geometry["edges"], "geometry edges"):
        keys(edge, ("a", "b", "directed"), "geometry edge")
        first, second = _address(edge["a"]), _address(edge["b"])
        require(first in nodes and second in nodes and first != second,
                "edge must join distinct declared nodes")
        require(type(edge["directed"]) is bool, "edge direction must be Boolean")
        edges.append((first, second))
        edge_modes.append(edge["directed"])
    require(len(set(zip(edges, edge_modes))) == len(edges), "duplicate edge")
    regions = {}
    for region in sequence(geometry["regions"], "geometry regions"):
        keys(region, ("key", "tiles", "members"), "geometry region")
        address = _address(region["key"])
        require(address not in regions, "duplicate region address")
        tiles = sequence(region["tiles"], "region tiles")
        for tile in tiles:
            sequence(tile, "region tile")
            require(len(tile) == 4 and all(integer(value) for value in tile)
                    and tile[0] < tile[2] and tile[1] < tile[3],
                    "region tile must be a positive integer rectangle")
        require(all(_rectangle_overlap(a, b) == 0 for a, b in itertools.combinations(tiles, 2)),
                "region tiles have overlapping interiors")
        members = [_address(key) for key in sequence(region["members"], "region members")]
        require(len(set(members)) == len(members), "duplicate region member")
        require(set(members) <= set(all_sites), "region member references an undeclared site")
        actual_members = {key for key, point in locations.items() if _point_in_tiles(point, tiles)}
        require(set(members) == actual_members, "region members differ from exact closed-point containment")
        regions[address] = region
    panes = {}
    node_members, cell_members = [], []
    for pane in sequence(geometry["panes"], "geometry panes"):
        keys(pane, ("key", "nodes", "cells"), "geometry pane")
        address = _address(pane["key"])
        require(address not in panes, "duplicate pane address")
        pane_nodes = [_address(value) for value in sequence(pane["nodes"], "pane nodes")]
        pane_cells = [_address(value) for value in sequence(pane["cells"], "pane cells")]
        require(set(pane_nodes) <= set(nodes) and set(pane_cells) <= set(cells),
                "pane references an undeclared site or wrong site type")
        node_members.extend(pane_nodes)
        cell_members.extend(pane_cells)
        panes[address] = pane_nodes + pane_cells
    require(len(node_members) == len(nodes) and set(node_members) == set(nodes),
            "panes do not partition node addresses exactly once")
    require(len(cell_members) == len(cells) and set(cell_members) == set(cells),
            "panes do not partition cell addresses exactly once")

    position_counts = Counter(locations.values())
    coincidences = sum(count * (count - 1) // 2 for count in position_counts.values())
    crossings = 0
    bad_edges = set()
    for first_index, second_index in itertools.combinations(range(len(edges)), 2):
        a, b = edges[first_index]
        c, d = edges[second_index]
        if not {a, b} & {c, d} and _proper_intersection(locations[a], locations[b], locations[c], locations[d]):
            crossings += 1
            bad_edges.update((first_index, second_index))
    incidents = 0
    for vertex in nodes:
        point = locations[vertex]
        for index, (first, second) in enumerate(edges):
            if vertex in (first, second):
                continue
            a, b = locations[first], locations[second]
            if (_cross(a, b, point) == 0 and min(a[0], b[0]) <= point[0] <= max(a[0], b[0])
                    and min(a[1], b[1]) <= point[1] <= max(a[1], b[1])):
                incidents += 1
                bad_edges.add(index)
    adjacency = {node: set() for node in nodes}
    for index, (first, second) in enumerate(edges):
        if index not in bad_edges:
            adjacency[first].add(second)
            adjacency[second].add(first)
    unseen = set(nodes)
    crossing_free_reach_pairs = 0
    while unseen:
        start = next(iter(unseen))
        visited, pending = {start}, [start]
        for point in pending:
            for successor in adjacency[point]:
                if successor not in visited:
                    visited.add(successor)
                    pending.append(successor)
        unseen -= visited
        crossing_free_reach_pairs += len(visited) * (len(visited) - 1) // 2

    region_values = list(regions.values())
    areas = [sum(map(_rectangle_area, region["tiles"])) for region in region_values]
    enclosure_pairs = 0
    convex_regions = 0
    compactness_sum = Fraction(0)
    for index, region in enumerate(region_values):
        tiles = region["tiles"]
        if not tiles:
            continue
        corners = [(x, y) for x0, y0, x1, y1 in tiles for x in (x0, x1) for y in (y0, y1)]
        hull = _hull_twice_area(corners)
        require(hull > 0, "nonempty region has no area")
        convex_regions += 2 * areas[index] == hull
        compactness_sum += Fraction(2 * areas[index], hull)
        for other_index, other in enumerate(region_values):
            if 0 < areas[index] < areas[other_index]:
                intersection = sum(_rectangle_overlap(a, b) for a in tiles for b in other["tiles"])
                enclosure_pairs += intersection == areas[index]

    grid_alignment_pairs = 0
    reflection_matches = 0
    translation_matches = 0
    for addresses in panes.values():
        sites = [(locations[key][0], locations[key][1],
                  ("node", key[0]) if key in nodes else
                  ("cell", key[0], json.dumps(cells[key]["value"], sort_keys=True, separators=(",", ":"), allow_nan=False)))
                 for key in addresses]
        grid_alignment_pairs += sum(x == u or y == v
                                    for (x, y, _), (u, v, _) in itertools.combinations(sites, 2))
        if not sites:
            continue
        multiset = Counter((2 * x, 2 * y, decoration) for x, y, decoration in sites)
        xsum = min(x for x, _, _ in sites) + max(x for x, _, _ in sites)
        ysum = min(y for _, y, _ in sites) + max(y for _, y, _ in sites)
        mirrors = (
            lambda x, y: (2 * xsum - x, y),
            lambda x, y: (x, 2 * ysum - y),
            lambda x, y: (y + xsum - ysum, x + ysum - xsum),
            lambda x, y: (xsum + ysum - y, xsum + ysum - x),
        )
        reflection_matches += max(sum(min(count, multiset.get((*mirror(x, y), decoration), 0))
                                      for (x, y, decoration), count in multiset.items())
                                  for mirror in mirrors)
        vectors = {(2 * (u - x), 2 * (v - y))
                   for x, y, _ in sites for u, v, _ in sites if (x, y) != (u, v)}
        translation_matches += max((sum(min(count, multiset.get((x + dx, y + dy, decoration), 0))
                                       for (x, y, decoration), count in multiset.items())
                                   for dx, dy in vectors), default=0)
    statistics = {
        "marks": len(nodes) + len(cells) + len(edges) + sum(len(region["tiles"]) for region in region_values),
        "proper_crossings": crossings, "node_edge_hits": incidents, "coincidences": coincidences,
        "enclosure_pairs": enclosure_pairs, "convex_regions": convex_regions,
        "compactness_sum": [compactness_sum.numerator, compactness_sum.denominator],
        "grid_alignment_pairs": grid_alignment_pairs, "reflection_matches": reflection_matches,
        "translation_matches": translation_matches, "crossing_free_reach_pairs": crossing_free_reach_pairs,
    }
    return nodes, cells, edges, statistics


def _check_marks(nodes, cells, edges, expected_nodes, expected_cells, expected_edges):
    require(set(nodes) == set(expected_nodes), "scene node addresses differ from its declared semantics")
    require(set(cells) == set(expected_cells), "scene cell addresses differ from its declared semantics")
    require(set(edges) == set(expected_edges), "scene edges differ from its declared semantics")
    for address, expected_position in expected_nodes.items():
        if expected_position is not None:
            require((nodes[address]["x"], nodes[address]["y"]) == expected_position,
                    "node position violates its semantic coordinate rule")
    for address, expected_value in expected_cells.items():
        exact(cells[address]["value"], expected_value, "cell value at " + repr(address))


def _grid(cells, prefix_length):
    """Verify semantic row/column equality and distinction within every pane."""
    panes = {}
    for address, record in cells.items():
        prefix, arguments = address[:prefix_length], address[prefix_length:]
        panes.setdefault(prefix, []).append((arguments, record["x"], record["y"]))
    for pane in panes.values():
        for (left, lx, ly), (right, rx, ry) in itertools.combinations(pane, 2):
            left_row, right_row = (left[:1] or (0,)), (right[:1] or (0,))
            require((ly == ry) == (left_row == right_row), "table rows disagree with the first argument")
            require((lx == rx) == (left[1:] == right[1:]), "table columns disagree with remaining arguments")


def _quotient_cells(prefix, records, block_count):
    result = {}
    for record in records:
        table = _table(record)
        for arguments in _product_domains([block_count] * record["inputs"]):
            result[prefix + (record["operation"],) + arguments] = table.get(arguments)
    return result


def _binary_distances(size, edges):
    adjacency = [set() for _ in range(size)]
    for left, right in edges:
        adjacency[left].add(right)
        adjacency[right].add(left)
    result = []
    for source in range(size):
        row = [None] * size
        row[source] = 0
        pending = [source]
        for point in pending:
            for neighbor in adjacency[point]:
                if row[neighbor] is None:
                    row[neighbor] = row[point] + 1
                    pending.append(neighbor)
        result.append(row)
    return result


def _convex_minimum(size, edges):
    independent_pairs = [(a, b, c, d) for (a, b), (c, d) in itertools.combinations(edges, 2)
                         if len({a, b, c, d}) == 4]
    minimum = len(independent_pairs)
    for ranks in itertools.permutations(range(size)):
        count = 0
        for a, b, c, d in independent_pairs:
            low, high = sorted((ranks[a], ranks[b]))
            count += (low < ranks[c] < high) != (low < ranks[d] < high)
        minimum = min(minimum, count)
    return minimum


def _height_slot_minimum(nodes, edges):
    """Minimum crossings while each node stays among its current level's slots.

    The allowed placements keep every existing geometric slot and every node's
    y level fixed.  Only the bijection from nodes to slots at that level varies.
    This statement concerns that finite placement class, not graph planarity.
    """
    pairs = [(a, b, c, d) for (a, b), (c, d) in itertools.combinations(edges, 2)
             if not {a, b} & {c, d}]
    if not pairs:
        return 0
    levels = {}
    for address, node in nodes.items():
        levels.setdefault(node["y"], []).append(address)
    labels = [sorted(levels[y], key=repr) for y in sorted(levels)]
    slots = [[(nodes[address]["x"], nodes[address]["y"]) for address in level] for level in labels]
    minimum = len(pairs)
    for assignment in itertools.product(*(itertools.permutations(level) for level in slots)):
        positions = {address: point for level, placement in zip(labels, assignment) for address, point in zip(level, placement)}
        crossings = sum(_proper_intersection(positions[a], positions[b], positions[c], positions[d])
                        for a, b, c, d in pairs)
        if crossings < minimum:
            minimum = crossings
            if minimum == 0:
                break
    return minimum


def _layer_minimum(rows, columns, edges):
    independent_pairs = [(a, b, c, d) for (a, b), (c, d) in itertools.combinations(edges, 2)
                         if a != c and b != d]
    minimum = len(independent_pairs)
    for left_ranks in itertools.permutations(range(rows)):
        oriented = [(b, d) if left_ranks[a] < left_ranks[c] else (d, b)
                    for a, b, c, d in independent_pairs]
        for right_ranks in itertools.permutations(range(columns)):
            count = sum(right_ranks[b] > right_ranks[d] for b, d in oriented)
            minimum = min(minimum, count)
    return minimum


def _lookup_index(records, index, label):
    require(integer(index) and 0 <= index < len(records), label + " index is out of range")
    return records[index]


def _decode_lehmer(digits, size):
    """Decode one row permutation from syntactically bounded independent digits."""
    sequence(digits, "Lehmer digits")
    require(len(digits) == size, "Lehmer row length differs from its carrier size")
    unused = list(range(size))
    result = []
    for digit in digits:
        require(integer(digit) and 0 <= digit < len(unused), "Lehmer digit lies outside its dependent radix")
        result.append(unused.pop(digit))
    return result


def _reachability(size, directed_pairs):
    """Reflexive directed reachability, independent of any finite-table source."""
    successors = [set() for _ in range(size)]
    for lower, upper in directed_pairs:
        require(integer(lower) and integer(upper) and 0 <= lower < size and 0 <= upper < size,
                "order edge endpoint lies outside its carrier")
        successors[lower].add(upper)
    closure = []
    for source in range(size):
        visited, pending = {source}, [source]
        for point in pending:
            for target in successors[point]:
                if target not in visited:
                    visited.add(target)
                    pending.append(target)
        closure.append(visited)
    return closure


def _carrier_entries(entries, domains, output_size, context, symmetric=False):
    """Read a complete table grammar without access to any input table values."""
    sequence(entries, context)
    arguments = list(_product_domains(domains))
    if symmetric:
        require(len(domains) == 2 and domains[0] == domains[1], "symmetric table must be homogeneous binary")
        arguments = [args for args in arguments if args[0] <= args[1]]
    require(len(entries) == len(arguments), context + " has the wrong number of independent entries")
    table = {}
    for entry, args in zip(entries, arguments):
        keys(entry, ("args", "value"), context + " entry")
        exact(entry["args"], list(args), context + " argument address")
        value = entry["value"]
        require(integer(value) and 0 <= value < output_size, context + " output lies outside its carrier")
        table[args] = value
        if symmetric:
            table[tuple(reversed(args))] = value
    return table


def _decode_operation_carrier(kind, code):
    """Decode the operation carrier grammar before comparing any raw operation.

    This function accepts arbitrary legal choices of independent entries,
    local residual indices, factor tables or permutation digits.  It does not
    query discovered laws or the supplied mathematical structure.
    """
    fields = {
        "raw_table": ("sort", "n", "ops"),
        "symmetric_table": ("sort", "n", "ops"),
        "fiber_bundle": ("sort", "n", "blocks", "ops"),
        "product_grid": ("sort", "n", "dimensions", "coordinates", "ops"),
        "latin_table": ("sort", "n", "operation", "lehmer"),
        "translation_matching": ("sort", "n", "operation", "lehmer"),
    }
    require(kind in fields, "unknown operation carrier")
    keys(code, fields[kind], "operation carrier code")
    require(integer(code["sort"]) and code["sort"] >= 0, "carrier sort must be a nonnegative index")
    size = code["n"]
    require(integer(size) and size > 0, "carrier size must be a positive integer")
    decoded, arities = {}, {}
    extra = {}
    if kind in {"latin_table", "translation_matching"}:
        symbol = code["operation"]
        require(integer(symbol) and symbol >= 0, "operation symbol must be a nonnegative index")
        rows = sequence(code["lehmer"], "permutation rows")
        require(len(rows) == size, "number of permutation rows differs from its carrier size")
        permutations = [_decode_lehmer(digits, size) for digits in rows]
        decoded[symbol] = {(a, b): permutations[a][b] for a, b in itertools.product(range(size), repeat=2)}
        arities[symbol] = 2
        extra["permutations"] = permutations
        return decoded, arities, extra

    if kind == "fiber_bundle":
        blocks = sequence(code["blocks"], "carrier blocks")
        require(1 < len(blocks) < size and all(type(block) is list and block for block in blocks), "carrier partition requires proper nontrivial nonempty blocks")
        for block in blocks:
            _carrier_set(block, size, "operation block", True)
        members = [value for block in blocks for value in block]
        require(all(integer(value) for value in members) and len(members) == size and set(members) == set(range(size)),
                "carrier blocks do not partition the element indices")
        projection = {element: index for index, block in enumerate(blocks) for element in block}
        extra.update({"projection": projection, "quotients": {}})
    elif kind == "product_grid":
        dimensions = sequence(code["dimensions"], "factor dimensions")
        require(len(dimensions) == 2 and all(integer(value) and value > 1 for value in dimensions)
                and math.prod(dimensions) == size, "product dimensions must be nontrivial and multiply to carrier size")
        coordinates = sequence(code["coordinates"], "product coordinates")
        require(len(coordinates) == size, "product coordinate count differs from carrier size")
        for coordinate in coordinates:
            require(type(coordinate) is list and len(coordinate) == 2
                    and all(integer(value) and 0 <= value < limit for value, limit in zip(coordinate, dimensions)),
                    "product coordinate lies outside its dimensions")
        inverse = {tuple(coordinate): element for element, coordinate in enumerate(coordinates)}
        require(len(inverse) == size, "product coordinate map is not bijective")
        extra["factors"] = {}

    operations = sequence(code["ops"], "carrier operations")
    require(all(type(operation) is dict and integer(operation.get("symbol")) for operation in operations), "carrier operations require integer symbols")
    require([operation["symbol"] for operation in operations] == sorted({operation["symbol"] for operation in operations}), "carrier operations must be ordered by distinct symbol")
    require(operations, "operation carrier must encode at least one operation")
    has_symmetric = False
    for operation in operations:
        required = (("symbol", "arity", "mode", "entries") if kind in {"raw_table", "symmetric_table"}
                    else ("symbol", "arity", "quotient", "residuals") if kind == "fiber_bundle"
                    else ("symbol", "arity", "factors"))
        keys(operation, required, "carrier operation")
        symbol, arity = operation["symbol"], operation["arity"]
        require(integer(symbol) and symbol >= 0 and symbol not in decoded, "operation symbols must be distinct nonnegative indices")
        require(integer(arity) and arity >= 0, "operation arity must be a nonnegative integer")
        arities[symbol] = arity
        if kind in {"raw_table", "symmetric_table"}:
            mode = operation["mode"]
            require(mode in ("symmetric", "full"), "unknown operation-entry mode")
            require(kind != "raw_table" or mode == "full", "raw baseline has only independent full entries")
            has_symmetric |= mode == "symmetric"
            decoded[symbol] = _carrier_entries(operation["entries"], [size] * arity, size,
                                                "operation entries", mode == "symmetric")
        elif kind == "fiber_bundle":
            quotient = _carrier_entries(operation["quotient"], [len(blocks)] * arity, len(blocks), "quotient entries")
            extra["quotients"][symbol] = quotient
            arguments = list(_product_domains([size] * arity))
            residuals = sequence(operation["residuals"], "fiber residual indices")
            require(len(residuals) == len(arguments), "fiber residual count differs from the full argument domain")
            values = {}
            for residual, args in zip(residuals, arguments):
                keys(residual, ("args", "index"), "fiber residual")
                exact(residual["args"], list(args), "fiber residual argument address")
                target_block = quotient[tuple(projection[value] for value in args)]
                local = residual["index"]
                require(integer(local) and 0 <= local < len(blocks[target_block]),
                        "fiber residual lies outside the dependent quotient-output block")
                values[args] = blocks[target_block][local]
            decoded[symbol] = values
        else:
            factors = sequence(operation["factors"], "product factors")
            require(len(factors) == 2, "product operation requires exactly two factor tables")
            tables = [_carrier_entries(entries, [dimension] * arity, dimension, "factor entries")
                      for entries, dimension in zip(factors, dimensions)]
            extra["factors"][symbol] = tables
            decoded[symbol] = {
                args: inverse[tuple(tables[factor][tuple(coordinates[value][factor] for value in args)]
                                    for factor in (0, 1))]
                for args in _product_domains([size] * arity)
            }
    require(kind != "symmetric_table" or has_symmetric, "symmetric carrier requires at least one shared mirrored entry family")
    return decoded, arities, extra


def _carrier_set(value, size, context, nonempty=False):
    sequence(value, context)
    require(all(integer(item) and 0 <= item < size for item in value), context + " has an invalid index")
    require(value == sorted(set(value)), context + " must be a strictly increasing set encoding")
    require(not nonempty or value, context + " must be nonempty")
    return set(value)


def _carrier_partition(value):
    sequence(value, "point classes")
    require(value, "point classes must be nonempty")
    count = sum(len(group) if type(group) is list else 0 for group in value)
    for group in value:
        _carrier_set(group, count, "point class", True)
    flat = [point for group in value for point in group]
    require(len(flat) == count and set(flat) == set(range(count)), "point classes do not partition the point indices")
    require(len(set(flat)) == count, "point classes repeat an element")
    return count, {point: index for index, group in enumerate(value) for point in group}


def _decode_relation_carrier(kind, code):
    """Decode relations/orders solely from the declared carrier grammar."""
    if kind == "sign_rail":
        keys(code, ("values",), "sign-rail carrier")
        sequence(code["values"], "sign-rail flags")
        require(all(type(value) is bool for value in code["values"]), "sign-rail flags must be Boolean")
        return {"relation": None, "sorts": [], "tuples": set()}
    if kind in {"order_hasse", "order_regions"}:
        required = (("relation", "sorts", "classes", "heights", "edges", "generators") if kind == "order_hasse"
                    else ("relation", "sorts", "classes", "site_count", "masks", "generators"))
        keys(code, required, "order carrier")
        point_count, projection = _carrier_partition(code["classes"])
        class_count = len(code["classes"])
        generators = sequence(code["generators"], "column generators")
        require(generators, "order carrier requires a nonempty column sort")
        for generator in generators:
            _carrier_set(generator, class_count, "column generator")
        if kind == "order_hasse":
            heights = sequence(code["heights"], "class heights")
            require(len(heights) == class_count and all(integer(value) for value in heights), "class height array is invalid")
            pairs = sequence(code["edges"], "height-order edges")
            for pair in pairs:
                require(type(pair) is list and len(pair) == 2
                        and all(integer(value) and 0 <= value < class_count for value in pair), "height-order edge is invalid")
                require(heights[pair[0]] < heights[pair[1]], "order edge must rise strictly in height")
            require(pairs == sorted(set(map(tuple, pairs))) or pairs == [list(pair) for pair in sorted(set(map(tuple, pairs)))],
                    "height-order edges must be distinct and lexicographically ordered")
            reach = _reachability(class_count, pairs)
        else:
            site_count = code["site_count"]
            require(integer(site_count) and 1 <= site_count <= 8, "region site count must be between one and eight")
            masks = sequence(code["masks"], "region masks")
            require(len(masks) == class_count, "one mask is required per point class")
            sets = [_carrier_set(mask, site_count, "region mask", True) for mask in masks]
            require(len({tuple(mask) for mask in masks}) == class_count, "region masks must be distinct")
            reach = [{j for j, upper in enumerate(sets) if lower <= upper} for lower in sets]
        tuples = {(point, column) for point in range(point_count) for column, generator in enumerate(generators)
                  if any(projection[point] in reach[base] for base in generator)}
        result = {"relation": code["relation"], "sorts": code["sorts"], "rows": point_count,
                  "columns": len(generators), "tuples": tuples, "projection": projection,
                  "order": {(i, j) for i, targets in enumerate(reach) for j in targets}}
    elif kind == "raw_matrix":
        keys(code, ("relation", "sorts", "rows", "columns", "values"), "raw matrix carrier")
        rows, columns = code["rows"], code["columns"]
        require(integer(rows) and rows > 0 and integer(columns) and columns > 0, "matrix dimensions must be positive integers")
        values = sequence(code["values"], "matrix values")
        require(len(values) == rows, "matrix has an incorrect row count")
        require(all(type(row) is list and len(row) == columns and all(type(value) is bool for value in row)
                    for row in values), "matrix requires one Boolean per row/column pair")
        result = {"relation": code["relation"], "sorts": code["sorts"], "rows": rows, "columns": columns,
                  "tuples": {(i, j) for i in range(rows) for j in range(columns) if values[i][j]}}
    elif kind in {"simple_graph", "cut_panel", "symmetric_distance"}:
        extra_field = {"simple_graph": "edges", "cut_panel": "bits", "symmetric_distance": "entries"}[kind]
        keys(code, ("relation", "sort", "n", extra_field), "graph carrier")
        size = code["n"]
        require(integer(size) and size > 0, "graph carrier size must be positive")
        require(integer(code["sort"]) and code["sort"] >= 0, "graph carrier sort index is invalid")
        distances = None
        if kind == "simple_graph":
            pairs = sequence(code["edges"], "unordered edge addresses")
            require(all(type(pair) is list and len(pair) == 2 and all(integer(value) for value in pair)
                        and 0 <= pair[0] < pair[1] < size for pair in pairs), "simple edges require increasing distinct endpoints")
            require(pairs == [list(pair) for pair in sorted(set(map(tuple, pairs)))], "simple edges must be distinct and sorted")
        elif kind == "cut_panel":
            bits = sequence(code["bits"], "binary coordinates")
            require(len(bits) == size and all(type(row) is list for row in bits), "one bit row is required per vertex")
            width = len(bits[0])
            require(width > 0 and all(len(row) == width and all(integer(value) and value in (0, 1) for value in row)
                                     for row in bits), "binary coordinates require a common positive width")
            require(len({tuple(row) for row in bits}) == size, "binary coordinate rows must be distinct")
            distances = [[sum(a != b for a, b in zip(left, right)) for right in bits] for left in bits]
            pairs = [[i, j] for i in range(size) for j in range(i + 1, size) if distances[i][j] == 1]
        else:
            entries = sequence(code["entries"], "mirrored distance entries")
            arguments = list(itertools.combinations(range(size), 2))
            require(len(entries) == len(arguments), "mirrored distance half-matrix has the wrong size")
            distances = [[0] * size for _ in range(size)]
            for entry, (left, right) in zip(entries, arguments):
                keys(entry, ("args", "value"), "mirrored distance entry")
                exact(entry["args"], [left, right], "mirrored distance address")
                require(integer(entry["value"]) and entry["value"] > 0, "off-diagonal distance must be positive integer")
                distances[left][right] = distances[right][left] = entry["value"]
            pairs = [[i, j] for i in range(size) for j in range(i + 1, size) if distances[i][j] == 1]
        result = {"relation": code["relation"], "sorts": [code["sort"], code["sort"]],
                  "rows": size, "columns": size,
                  "tuples": {(a, b) for i, j in pairs for a, b in ((i, j), (j, i))},
                  "distances": distances, "edges": pairs}
    else:
        raise CheckError("unknown relation carrier: " + str(kind))
    require(integer(result["relation"]) and result["relation"] >= 0, "relation symbol must be a nonnegative integer")
    sorts = sequence(result["sorts"], "relation carrier sorts")
    require(len(sorts) == 2 and all(integer(sort) and sort >= 0 for sort in sorts), "relation carrier requires two sort indices")
    require(sorts[0] != sorts[1] or result["rows"] == result["columns"], "homogeneous relation carrier dimensions disagree")
    return result


def _law_sort(record):
    return record["law"], json.dumps(record["scope"], sort_keys=True, separators=(",", ":"))


def _congruence_holds(table, projection):
    seen = {}
    for arguments, value in table.items():
        projected = tuple(projection[argument] for argument in arguments)
        result = projection[value]
        if projected in seen and seen[projected] != result:
            return False
        seen[projected] = result
    return True


def _law_registry(kind, code):
    """Evaluate the finite predicate registry; no input law certificate is read."""
    records = []

    def law(name, scope, truth):
        records.append({"law": name, "scope": scope, "holds": bool(truth)})

    operation_kinds = {"raw_table", "symmetric_table", "fiber_bundle", "product_grid", "latin_table", "translation_matching"}
    if kind in operation_kinds:
        decoded, arities, extra = _decode_operation_carrier(kind, code)
        size = code["n"]
        for symbol, table in decoded.items():
            if arities[symbol] == 2:
                scope = {"operation": symbol}
                pairs = list(itertools.product(range(size), repeat=2))
                associative = all(table[table[a, b], c] == table[a, table[b, c]]
                                  for a, b, c in itertools.product(range(size), repeat=3))
                law("commutative", scope, all(table[a, b] == table[b, a] for a, b in pairs))
                law("associative", scope, associative)
                law("idempotent", scope, all(table[a, a] == a for a in range(size)))
                law("row_bijective", scope, all(len({table[a, b] for b in range(size)}) == size for a in range(size)))
                law("column_bijective", scope, all(len({table[a, b] for a in range(size)}) == size for b in range(size)))
                law("two_sided_identity", scope,
                    any(all(table[e, a] == a and table[a, e] == a for a in range(size)) for e in range(size)))
                law("translation_closure", scope, associative)
            if kind == "fiber_bundle":
                law("congruence_compatible", {"operation": symbol, "partition": 0},
                    _congruence_holds(table, extra["projection"]))
            elif kind == "product_grid":
                compatible = []
                for dimension in (0, 1):
                    projection = {element: coordinate[dimension] for element, coordinate in enumerate(code["coordinates"])}
                    value = _congruence_holds(table, projection)
                    compatible.append(value)
                    law("congruence_compatible", {"operation": symbol, "partition": dimension}, value)
                law("factor_independent", {"operation": symbol}, all(compatible))
    elif kind != "sign_rail":
        decoded = _decode_relation_carrier(kind, code)
        relation_scope = {"relation": decoded["relation"]}
        tuples = decoded["tuples"]
        rows, columns = decoded["rows"], decoded["columns"]
        if kind in {"order_hasse", "order_regions", "raw_matrix"}:
            extents = [[p for p in range(rows) if (p, column) in tuples] for column in range(columns)]
            law("topology", relation_scope, _topology_obstruction(extents, rows) is None)
        if kind in {"order_hasse", "order_regions"}:
            scope = {"relation": decoded["relation"], "domain": "native_classes"}
            count = len(code["classes"])
            order = decoded["order"]
            law("reflexive", scope, all((c, c) in order for c in range(count)))
            law("antisymmetric", scope, all(a == b or (b, a) not in order for a, b in order))
            law("transitive", scope, all((a, c) in order for a, b in order for d, c in order if b == d))
            class_rows = [set(column for column in range(columns) if (group[0], column) in tuples) for group in code["classes"]]
            law("incidence_upward", scope, all(class_rows[a] <= class_rows[b] for a, b in order))
            observed = {(a, b) for a in range(count) for b in range(count) if class_rows[a] <= class_rows[b]}
            law("row_order_exact", scope, observed == order)
        if kind in {"simple_graph", "cut_panel", "symmetric_distance"} or (kind == "raw_matrix" and decoded["sorts"][0] == decoded["sorts"][1]):
            size = rows
            law("symmetric", relation_scope, all((b, a) in tuples for a, b in tuples))
            law("irreflexive", relation_scope, all((a, a) not in tuples for a in range(size)))
            adjacency = [set() for _ in range(size)]
            for a, b in tuples:
                adjacency[a].add(b)
                adjacency[b].add(a)
            directed_reach = _reachability(size, tuples)
            law("connected", relation_scope, all(len(targets) == size for targets in directed_reach))
            colors = {}
            bipartite = True
            for point in range(size):
                if point in colors:
                    continue
                colors[point] = 0
                pending = [point]
                for vertex in pending:
                    for neighbor in adjacency[vertex]:
                        if neighbor not in colors:
                            colors[neighbor] = 1 - colors[vertex]
                            pending.append(neighbor)
                        elif colors[neighbor] == colors[vertex]:
                            bipartite = False
            law("bipartite", relation_scope, bipartite)
            distances = _binary_distances(size, {(min(a, b), max(a, b)) for a, b in tuples})
            if kind == "cut_panel":
                bits = code["bits"]
                law("coordinate_consistent", relation_scope,
                    all(((a, b) in tuples) == (sum(x != y for x, y in zip(bits[a], bits[b])) == 1)
                        for a in range(size) for b in range(size)))
                law("distance_isometric", relation_scope, distances == decoded["distances"])
            elif kind == "symmetric_distance":
                displayed = decoded["distances"]
                law("display_triangle", relation_scope,
                    all(displayed[a][c] <= displayed[a][b] + displayed[b][c]
                        for a, b, c in itertools.product(range(size), repeat=3)))
                law("display_exact_distance", relation_scope, displayed == distances)
    else:
        _decode_relation_carrier(kind, code)
    return sorted(records, key=_law_sort)


def _universal_profiles(kind, code):
    """The proof schemas reference carrier constructors, never passed input tests."""
    profiles = {}

    def add(law, scope, rule):
        profiles[(law, json.dumps(scope, sort_keys=True, separators=(",", ":")))] = rule

    if kind == "symmetric_table":
        for operation in code["ops"]:
            if operation["mode"] == "symmetric":
                add("commutative", {"operation": operation["symbol"]}, "unordered_arguments")
    elif kind == "fiber_bundle":
        for operation in code["ops"]:
            add("congruence_compatible", {"operation": operation["symbol"], "partition": 0}, "dependent_output_fibre")
    elif kind == "product_grid":
        for operation in code["ops"]:
            for partition in (0, 1):
                add("congruence_compatible", {"operation": operation["symbol"], "partition": partition}, "coordinatewise_product")
            add("factor_independent", {"operation": operation["symbol"]}, "coordinatewise_product")
    elif kind in {"latin_table", "translation_matching"}:
        add("row_bijective", {"operation": code["operation"]}, "deletion_permutation")
    elif kind in {"order_hasse", "order_regions"}:
        scope = {"relation": code["relation"], "domain": "native_classes"}
        for law in ("reflexive", "antisymmetric", "transitive"):
            add(law, scope, "strict_height_reachability" if kind == "order_hasse" else "distinct_mask_inclusion")
        add("incidence_upward", scope, "upward_generation")
    elif kind == "simple_graph":
        for law in ("symmetric", "irreflexive"):
            add(law, {"relation": code["relation"]}, "unordered_edges")
    elif kind == "cut_panel":
        for law in ("symmetric", "irreflexive", "coordinate_consistent"):
            add(law, {"relation": code["relation"]}, "hamming_one_coordinates")
        add("bipartite", {"relation": code["relation"]}, "hamming_parity")
        if code["n"] == 2 ** len(code["bits"][0]):
            for law in ("connected", "distance_isometric"):
                add(law, {"relation": code["relation"]}, "complete_cube")
    elif kind == "symmetric_distance":
        for law in ("symmetric", "irreflexive"):
            add(law, {"relation": code["relation"]}, "mirrored_positive_distance")
    return profiles


def _carrier_frame(kind, code):
    """Fixed dimensions/signature and selected partition/order parameters."""
    if kind in {"raw_table", "symmetric_table", "fiber_bundle", "product_grid"}:
        result = {"sort": code["sort"], "n": code["n"],
                  "ops": [{key: operation[key] for key in (("symbol", "arity", "mode")
                            if kind in {"raw_table", "symmetric_table"} else ("symbol", "arity"))}
                          for operation in code["ops"]]}
        if kind == "fiber_bundle":
            result["blocks"] = code["blocks"]
        elif kind == "product_grid":
            result.update({"dimensions": code["dimensions"], "coordinates": code["coordinates"]})
        return result
    if kind in {"latin_table", "translation_matching"}:
        return {key: code[key] for key in ("sort", "n", "operation")}
    if kind in {"order_hasse", "order_regions"}:
        fields = (("relation", "sorts", "classes", "heights", "edges") if kind == "order_hasse"
                  else ("relation", "sorts", "classes", "site_count", "masks"))
        return {**{key: code[key] for key in fields}, "columns": len(code["generators"])}
    if kind in {"simple_graph", "cut_panel", "symmetric_distance"}:
        result = {key: code[key] for key in ("relation", "sort", "n")}
        if kind == "cut_panel":
            result["width"] = len(code["bits"][0])
        return result
    if kind == "raw_matrix":
        return {key: code[key] for key in ("relation", "sorts", "rows", "columns")}
    if kind == "sign_rail":
        return {"count": len(code["values"])}
    raise CheckError("unknown carrier frame")


def validate_ledger(kind, code, ledger):
    keys(ledger, ("qualifies", "absorbed", "external", "illegal_states"), "law ledger", optional=("input_obligations",))
    laws = _law_registry(kind, code)
    profiles = _universal_profiles(kind, code)
    absorbed, external = [], []
    for record in laws:
        identity = _law_sort(record)
        if identity in profiles:
            require(record["holds"], "universal carrier schema failed its own predicate")
            absorbed.append({**record, "proof_rule": profiles[identity]})
        else:
            external.append(record)
    exact(ledger["absorbed"], absorbed, "absorbed structural laws and universal proof schemas")
    exact(ledger["external"], external, "external structural law truth values")
    exact(ledger["qualifies"], bool(absorbed), "carrier qualification")
    illegal = ledger["illegal_states"]
    keys(illegal, ("excluded", "admitted"), "illegal-state ledger")
    excluded = [{key: record[key] for key in ("law", "scope", "proof_rule")} for record in absorbed]
    exact(illegal["excluded"], excluded, "syntactically excluded illegal-state classes")
    admitted = sequence(illegal["admitted"], "admitted illegal configurations")
    positive_external = {_law_sort(record) for record in external if record["holds"]}
    identities = []
    for record in admitted:
        keys(record, ("law", "scope", "code", "witness"), "admitted illegal configuration")
        identity = _law_sort(record)
        require(identity in positive_external, "counterconfiguration must target an actual positive external input law")
        require(record["witness"] is None, "unsupported counterconfiguration witness notation")
        counterlaws = _law_registry(kind, record["code"])
        exact(_carrier_frame(kind, record["code"]), _carrier_frame(kind, code), "counterconfiguration fixed carrier parameters")
        matches = [law for law in counterlaws if _law_sort(law) == identity]
        require(len(matches) == 1 and matches[0]["holds"] is False,
                "admitted counterconfiguration does not violate its declared law")
        identities.append(identity)
    require(identities == sorted(set(identities)), "admitted counterconfiguration laws must be unique and ordered")
    return {"qualifies": bool(absorbed), "absorbed": absorbed, "external": external}


def _input_obligations(normalized, structural, scene):
    """Account for every discovered-input predicate, including omitted reducts."""
    kind, code, focus = scene["substrate"], scene["code"], scene["focus"]
    profiles = _universal_profiles(kind, code)
    retained_sorts = set(focus["sorts"])
    retained_operations = set(focus["operations"])
    retained_relations = set(focus["relations"])
    results = []

    def proof(law, scope):
        rule = profiles.get((law, json.dumps(scope, sort_keys=True, separators=(",", ":"))))
        return [] if rule is None else [rule]

    def add(law, scope, holds, active, rules=()):
        rules = sorted(set(rules)) if active and holds else []
        results.append({"law": law, "scope": scope, "holds": bool(holds),
                        "enforcement": "omitted" if not active else "absorbed" if rules else "external",
                        "proof_rules": rules})

    def relation_active(index):
        relation = normalized["relations"][index]
        return index in retained_relations and set(relation["sorts"]) <= retained_sorts

    for record in structural["operation_laws"]:
        symbol, sort = record["operation"], record["sort"]
        scope = {"operation": symbol}
        active = symbol in retained_operations and sort in retained_sorts
        predicates = {name: record[name] for name in ("commutative", "associative", "idempotent", "row_bijective", "column_bijective")}
        predicates["two_sided_identity"] = bool(record["identities"])
        predicates["translation_closure"] = record["translation_closure"]["holds"]
        for name, value in predicates.items():
            add(name, scope, value, active, proof(name, scope))
        add("operation_translation_tables_exact", scope, True, active)
        add("operation_translation_compositions_exact", scope, True, active)

    for algebra in structural["algebras"]:
        sort = algebra["sort"]
        operations = set(algebra["operations"])
        active = sort in retained_sorts and operations <= retained_operations
        covered = kind in {"fiber_bundle", "product_grid"} and code["sort"] == sort and operations <= {op["symbol"] for op in code["ops"]}
        matching_product = covered and kind == "product_grid" and any(code["coordinates"] == product["coordinates"] for product in algebra["products"])
        scope = {"sort": sort}
        add("congruence_catalogue_complete", scope, True, active)
        add("product_catalogue_complete", scope, True, active)
        add("nontrivial_product_exists", scope, bool(algebra["products"]), active,
            ["coordinatewise_product"] if matching_product else [])
        size = normalized["sizes"][sort]
        for index, congruence in enumerate(algebra["congruences"]):
            if not 1 < len(congruence["blocks"]) < size:
                continue
            rules = []
            if covered and kind == "fiber_bundle" and code["blocks"] == congruence["blocks"]:
                rules = ["dependent_output_fibre"]
            elif covered and kind == "product_grid":
                target = congruence["map"]
                if any(all((code["coordinates"][a][dimension] == code["coordinates"][b][dimension]) == (target[a] == target[b])
                           for a in range(size) for b in range(size)) for dimension in (0, 1)):
                    rules = ["coordinatewise_product"]
            add("congruence_compatible", {"sort": sort, "congruence": index}, True, active, rules)
        for index, product in enumerate(algebra["products"]):
            rules = (["coordinatewise_product"] if covered and kind == "product_grid"
                     and code["coordinates"] == product["coordinates"] else [])
            add("direct_product_decomposition", {"sort": sort, "product": index}, True, active, rules)

    graph_relations = {graph["relation"] for graph in structural["graphs"]}
    for incidence in structural["incidences"]:
        index = incidence["relation"]
        scope = {"relation": index}
        active = relation_active(index)
        for name in ("concept_catalogue_exact", "concept_covers_exact", "row_preorder_exact", "row_quotient_exact"):
            add(name, scope, True, active)
        add("topology", scope, incidence["topology"], active)
        add("topology_obstruction", scope, incidence["topology_obstruction"] is not None, active)
        full_cube = (kind == "cut_panel" and code["relation"] == index
                     and code["n"] == 2 ** len(code["bits"][0]))
        add("graph_eligible", scope, index in graph_relations, active,
            ["complete_cube", "hamming_one_coordinates"] if full_cube else [])
        native_scope = {"relation": index, "domain": "native_classes"}
        native_matches = False
        if kind in {"order_hasse", "order_regions"} and code["relation"] == index and code["classes"] == incidence["point_classes"]:
            decoded = _decode_relation_carrier(kind, code)
            reach = _reachability(len(incidence["point_classes"]), incidence["point_covers"])
            expected_order = {(a, b) for a, targets in enumerate(reach) for b in targets}
            native_matches = decoded["order"] == expected_order
        for name in ("reflexive", "antisymmetric", "transitive", "incidence_upward", "row_order_exact"):
            add(name, native_scope, True, active, proof(name, native_scope) if native_matches else [])
        relation = normalized["relations"][index]
        if relation["sorts"][0] == relation["sorts"][1]:
            size = normalized["sizes"][relation["sorts"][0]]
            pairs = set(map(tuple, relation["tuples"]))
            raw_matrix = {"relation": index, "sorts": relation["sorts"], "rows": size, "columns": size,
                          "values": [[(a, b) in pairs for b in range(size)] for a in range(size)]}
            for record in _law_registry("raw_matrix", raw_matrix):
                if record["law"] in {"symmetric", "irreflexive", "connected", "bipartite"}:
                    add(record["law"], scope, record["holds"], active, proof(record["law"], scope))

    for graph in structural["graphs"]:
        index = graph["relation"]
        scope = {"relation": index}
        active = relation_active(index)
        add("shortest_distances_exact", scope, True, active)
        add("distance_cut_result_exact", scope, True, active)
        add("distance_isometric", scope, graph["obstruction"] is None, active, proof("distance_isometric", scope))
        add("cut_obstruction", scope, graph["obstruction"] is not None, active)
    return sorted(results, key=_law_sort)


def validate_scene(normalized, structural, scene):
    """Decode the native grammar, then verify geometry and raw-table fidelity."""
    keys(scene, ("id", "substrate", "focus", "code", "geometry", "ledger"), "scene")
    require(integer(scene["id"]) and scene["id"] >= 0, "scene ID must be a nonnegative integer")
    kind, code = scene["substrate"], scene["code"]
    require(type(kind) is str, "substrate must be a string")
    operation_kinds = {"raw_table", "symmetric_table", "fiber_bundle", "product_grid", "latin_table", "translation_matching"}
    relation_kinds = {"raw_matrix", "order_hasse", "order_regions", "simple_graph", "cut_panel", "symmetric_distance"}
    nodes, cells, edges, statistics = _geometry(scene["geometry"])
    regions = {tuple(region["key"]): region for region in scene["geometry"]["regions"]}
    expected_nodes, expected_cells, expected_edges, expected_regions, expected_panes = {}, {}, [], {}, {}
    expected_region_members = {}
    reader = {"operations": {}, "relations": {}, "distances": {}}
    operations, relations = normalized["operations"], normalized["relations"]
    grid_prefixes = []

    def pane(address, node_addresses=(), cell_addresses=()):
        require(address not in expected_panes, "duplicate expected semantic pane")
        expected_panes[address] = {"nodes": set(node_addresses), "cells": set(cell_addresses)}

    def matrix(prefix, dimensions, values):
        addresses = []
        for args in _product_domains(dimensions):
            address = prefix + args
            expected_cells[address] = values[args]
            addresses.append(address)
        pane(prefix, cell_addresses=addresses)
        grid_prefixes.append((prefix, len(prefix)))

    if kind in operation_kinds:
        decoded, arities, extra = _decode_operation_carrier(kind, code)
        sort, size = code["sort"], code["n"]
        require(0 <= sort < len(normalized["sizes"]) and normalized["sizes"][sort] == size,
                "operation carrier size differs from the input sort")
        for symbol, table in decoded.items():
            operation = _lookup_index(operations, symbol, "operation")
            exact(operation["inputs"], [sort] * arities[symbol], "operation carrier input signature")
            exact(operation["output"], sort, "operation carrier output signature")
            exact([{"args": list(args), "value": value} for args, value in sorted(table.items())],
                  operation["table"], "decoded operation table")
        focus = {"sorts": [sort], "relations": [], "operations": sorted(decoded)}
        if kind in {"latin_table", "translation_matching"}:
            oi = code["operation"]
            laws = next((item for item in structural["operation_laws"] if item["operation"] == oi), None)
            require(laws is not None and laws["row_bijective"], "permutation carrier requires discovered row cancellation")
            route = (kind, oi)
        else:
            matches = [(index, value) for index, value in enumerate(structural["algebras"]) if value["sort"] == sort]
            require(len(matches) == 1, "operation carrier lacks an applicable algebra analysis")
            algebra_index, algebra = matches[0]
            exact(sorted(decoded), algebra["operations"], "operation reduct focus")
            route = (kind, algebra_index)
            if kind == "fiber_bundle":
                matches = [(index, value) for index, value in enumerate(algebra["congruences"])
                           if value["blocks"] == code["blocks"]]
                require(len(matches) == 1, "fiber partition is not a discovered congruence")
                route += (matches[0][0],)
            elif kind == "product_grid":
                matches = [(index, value) for index, value in enumerate(algebra["products"])
                           if value["coordinates"] == code["coordinates"]]
                require(len(matches) == 1, "product coordinates are not a discovered independent decomposition")
                product_index, product = matches[0]
                exact(code["dimensions"], [len(algebra["congruences"][product[side]]["blocks"]) for side in ("left", "right")],
                      "product dimensions")
                route += (product_index,)
            elif kind == "symmetric_table":
                commutative = {item["operation"] for item in structural["operation_laws"] if item["commutative"]}
                for operation in code["ops"]:
                    exact(operation["mode"], "symmetric" if operation["symbol"] in commutative else "full",
                          "commutative operation storage mode")
        if kind in {"raw_table", "symmetric_table", "latin_table"}:
            for symbol, table in decoded.items():
                matrix(("op", symbol), [size] * arities[symbol], table)
                reader["operations"][symbol] = lambda args, i=symbol: (cells[("op", i) + tuple(args)]["value"], 1)
        elif kind == "product_grid":
            for element, (first, second) in enumerate(code["coordinates"]):
                expected_nodes[("element", sort, element)] = (100 + 60 * first, 100 + 60 * second)
            pane(("coordinates",), node_addresses=expected_nodes)
            for dimension, count in enumerate(code["dimensions"]):
                for coordinate in range(count):
                    selected = [expected_nodes[("element", sort, element)] for element, values in enumerate(code["coordinates"])
                                if values[dimension] == coordinate]
                    expected_regions[("fibre", dimension, coordinate)] = [[min(x for x, _ in selected) - 12,
                        min(y for _, y in selected) - 12, max(x for x, _ in selected) + 12, max(y for _, y in selected) + 12]]
                    expected_region_members[("fibre", dimension, coordinate)] = {
                        ("element", sort, element) for element, values in enumerate(code["coordinates"])
                        if values[dimension] == coordinate}
            for factor, count in enumerate(code["dimensions"]):
                for symbol in decoded:
                    matrix(("factor", factor, symbol), [count] * arities[symbol], extra["factors"][symbol][factor])

            def product_read(args, symbol):
                coordinates = {element: ((nodes[("element", sort, element)]["x"] - 100) // 60,
                                          (nodes[("element", sort, element)]["y"] - 100) // 60)
                               for element in range(size)}
                inverse = {coordinate: element for element, coordinate in coordinates.items()}
                output = tuple(cells[("factor", factor, symbol) + tuple(coordinates[value][factor] for value in args)]["value"]
                               for factor in (0, 1))
                return inverse[output], len(args) + 3

            for symbol in decoded:
                reader["operations"][symbol] = lambda args, i=symbol: product_read(args, i)
        elif kind == "fiber_bundle":
            blocks = code["blocks"]
            for block, members in enumerate(blocks):
                expected_nodes[("class", block)] = (100 + 140 * block, 50)
                for local, element in enumerate(members):
                    expected_nodes[("element", sort, element)] = (100 + 140 * block, 100 + 35 * local)
                    expected_edges.append((("class", block), ("element", sort, element), False))
                expected_regions[("fibre", block)] = [[84 + 140 * block, 86, 116 + 140 * block, 114 + 35 * (len(members) - 1)]]
                expected_region_members[("fibre", block)] = {("element", sort, element) for element in members}
            for operation_position, symbol in enumerate(decoded):
                for row, (args, value) in enumerate(sorted(decoded[symbol].items())):
                    address = ("application", symbol) + args
                    expected_nodes[address] = (100 + 140 * len(blocks) + 180 * operation_position, 100 + 32 * row)
                    expected_edges.append((address, ("element", sort, value), False))
            pane(("fibres",), node_addresses=expected_nodes)
            for operation in code["ops"]:
                symbol, arity = operation["symbol"], operation["arity"]
                matrix(("q", symbol), [len(blocks)] * arity, extra["quotients"][symbol])
                matrix(("res", symbol), [size] * arity,
                       {tuple(record["args"]): record["index"] for record in operation["residuals"]})

            def fiber_read(args, symbol):
                membership = {element: next(block for block in range(len(blocks))
                                            if _point_in_tiles((nodes[("element", sort, element)]["x"],
                                                                nodes[("element", sort, element)]["y"]),
                                                               regions[("fibre", block)]["tiles"]))
                              for element in range(size)}
                output_block = cells[("q", symbol) + tuple(membership[element] for element in args)]["value"]
                local = cells[("res", symbol) + tuple(args)]["value"]
                candidates = sorted(element for element, block in membership.items() if block == output_block)
                return candidates[local], len(args) + 3

            for symbol in decoded:
                reader["operations"][symbol] = lambda args, i=symbol: fiber_read(args, i)
        else:
            symbol, table = code["operation"], decoded[code["operation"]]
            for left in range(size):
                addresses = []
                for stage in range(2):
                    for value in range(size):
                        address = ("L", left, stage, value)
                        expected_nodes[address] = (80 + 220 * left + 60 * stage, 80 + 28 * value)
                        addresses.append(address)
                pane(("translation", left), node_addresses=addresses)
                expected_edges.extend((("L", left, 0, value), ("L", left, 1, table[left, value]), True) for value in range(size))
            for left, right in itertools.product(range(size), repeat=2):
                addresses = []
                for stage in range(3):
                    for value in range(size):
                        address = ("C", left, right, stage, value)
                        expected_nodes[address] = (80 + 220 * right + 60 * stage, 300 + left * (28 * size + 100) + 28 * value)
                        addresses.append(address)
                pane(("compose", left, right), node_addresses=addresses)
                for value in range(size):
                    expected_edges.extend([
                        (("C", left, right, 0, value), ("C", left, right, 1, table[right, value]), True),
                        (("C", left, right, 1, value), ("C", left, right, 2, table[left, value]), True),
                        (("C", left, right, 0, value), ("C", left, right, 2, table[table[left, right], value]), True),
                    ])
            arrows = {source: target for source, target in edges if source[0] == "L"}
            reader["operations"][symbol] = lambda args: (arrows[("L", args[0], 0, args[1])][3], 2)
    elif kind in relation_kinds:
        decoded = _decode_relation_carrier(kind, code)
        ri = decoded["relation"]
        relation = _lookup_index(relations, ri, "relation")
        exact(decoded["sorts"], relation["sorts"], "relation carrier signature")
        exact([decoded["rows"], decoded["columns"]], [normalized["sizes"][sort] for sort in relation["sorts"]],
              "relation carrier dimensions")
        exact([list(pair) for pair in sorted(decoded["tuples"])], relation["tuples"], "decoded relation table")
        focus = {"sorts": sorted(set(relation["sorts"])), "relations": [ri], "operations": []}
        route = (kind, ri)
        graph = next((value for value in structural["graphs"] if value["relation"] == ri), None)
        if kind in {"raw_matrix", "order_hasse", "order_regions"}:
            require(graph is None, "eligible graph requires graph structural routing")
            incidence = next(value for value in structural["incidences"] if value["relation"] == ri)
            if kind == "raw_matrix":
                matrix(("relation", ri), [decoded["rows"], decoded["columns"]],
                       {(p, q): (p, q) in decoded["tuples"] for p in range(decoded["rows"]) for q in range(decoded["columns"])})
                reader["relations"][ri] = lambda args: (cells[("relation", ri) + tuple(args)]["value"], 1)
            else:
                exact(code["classes"], incidence["point_classes"], "row-preorder quotient classes")
                class_count = len(code["classes"])
                class_rows = [set(incidence["object_intents"][group[0]]) for group in code["classes"]]
                native_order = {(a, b) for a in range(class_count) for b in range(class_count) if class_rows[a] <= class_rows[b]}
                exact(sorted(decoded["order"]), sorted(native_order), "native order equals row-inclusion quotient")
                expected_generators = []
                for column in range(decoded["columns"]):
                    incident = {c for c, row in enumerate(class_rows) if column in row}
                    expected_generators.append(sorted(c for c in incident if not any(d != c and (d, c) in native_order for d in incident)))
                exact(code["generators"], expected_generators, "minimal upward column generators")
                if kind == "order_hasse":
                    exact(code["edges"], incidence["point_covers"], "quotient order covers")
                    exact(code["heights"], [len(row) for row in class_rows], "native class heights")
                    heights = code["heights"]
                    highest = max(heights)
                    for c, height in enumerate(heights):
                        rank = [i for i, level in enumerate(heights) if level == height].index(c)
                        expected_nodes[("class", c)] = (80 + 100 * rank, 80 + 80 * (highest - height))
                    pane(("order",), node_addresses=expected_nodes)
                    expected_edges = [(("class", a), ("class", b), True) for a, b in code["edges"]]
                else:
                    exact(code["site_count"], class_count, "canonical order site count")
                    exact(code["masks"], [[a for a in range(class_count) if (a, b) in native_order] for b in range(class_count)],
                          "canonical finite downset masks")
                    for site in range(code["site_count"]):
                        expected_nodes[("site", site)] = (60 + 40 * site, 80)
                    pane(("sites",), node_addresses=expected_nodes)
                    for c, mask in enumerate(code["masks"]):
                        width = 5 + len(mask)
                        expected_regions[("downset", c)] = [[60 + 40 * site - width, 80 - width, 60 + 40 * site + width, 80 + width]
                                                            for site in mask]
                        expected_region_members[("downset", c)] = {("site", site) for site in mask}
                anchor_addresses = []
                for point, c in decoded["projection"].items():
                    expected_cells[("class_of", point)] = c
                    anchor_addresses.append(("class_of", point))
                pane(("anchors",), cell_addresses=anchor_addresses)
                generator_values = {(column, c): c in generator for column, generator in enumerate(code["generators"])
                                    for c in range(class_count)}
                matrix(("generator",), [decoded["columns"], class_count], generator_values)
                expected_panes[("generators",)] = expected_panes.pop(("generator",))
                if kind == "order_hasse":
                    order = _reachability(class_count, [(a[1], b[1]) for a, b in edges])
                    order_cost = 1 + class_count + class_count * (class_count - 1) // 2
                    statistics["forced_crossings"] = _height_slot_minimum(nodes, edges)
                else:
                    masks = [{site for site in range(code["site_count"])
                              if _point_in_tiles((nodes[("site", site)]["x"], nodes[("site", site)]["y"]),
                                                 regions[("downset", c)]["tiles"])} for c in range(class_count)]
                    order = [{j for j, target in enumerate(masks) if source <= target} for source in masks]
                    order_cost = 1 + class_count + 2 * class_count * code["site_count"]

                def order_read(args):
                    target = cells[("class_of", args[0])]["value"]
                    return any(cells[("generator", args[1], c)]["value"] and target in order[c]
                               for c in range(class_count)), order_cost

                reader["relations"][ri] = order_read
        else:
            require(graph is not None, "graph carrier requires a discovered eligible graph")
            size = decoded["rows"]
            if kind == "simple_graph":
                ranks = set()
                for vertex in range(size):
                    address = ("vertex", vertex)
                    expected_nodes[address] = None
                    require(address in nodes, "graph vertex is missing")
                    rank, remainder = divmod(nodes[address]["x"] - 60, 45)
                    require(remainder == 0 and 0 <= rank < size and nodes[address]["y"] == 60 + 6 * rank * rank,
                            "graph vertex lies outside its convex-placement class")
                    ranks.add(rank)
                require(len(ranks) == size, "convex vertex ranks are not a permutation")
                pane(("graph",), node_addresses=expected_nodes)
                expected_edges = [(("vertex", a), ("vertex", b), False) for a, b in decoded["edges"]]
                minimum = _convex_minimum(size, decoded["edges"])
                require(statistics["proper_crossings"] == minimum, "graph layout is not crossing-minimal in its convex class")
                statistics["forced_crossings"] = minimum
                observed_edges = {(a[1], b[1]) for a, b in edges}
                distances = _binary_distances(size, observed_edges)
                reader["relations"][ri] = lambda args: (tuple(sorted(args)) in observed_edges, 1)
                reader["distances"][ri] = lambda args: (distances[args[0]][args[1]], size * (size - 1) // 2)
            elif kind == "cut_panel":
                require(graph["obstruction"] is None, "cut carrier requires certified isometric coordinates")
                exact(code["bits"], graph["coordinates"], "canonical graph cut coordinates")
                width = len(code["bits"][0])
                matrix(("bit",), [size, width], {(v, j): code["bits"][v][j] for v in range(size) for j in range(width)})
                expected_panes[("bits",)] = expected_panes.pop(("bit",))
                for vertex in range(size):
                    expected_nodes[("vertex", vertex)] = (140 + 50 * width, 80 + 40 * vertex)
                pane(("states",), node_addresses=expected_nodes)
                for j in range(width):
                    vertices = [v for v in range(size) if code["bits"][v][j] == 0]
                    halfwidth = 5 + len(vertices)
                    expected_regions[("cut", j)] = [[140 + 50 * width - halfwidth, 80 + 40 * v - halfwidth,
                                                     140 + 50 * width + halfwidth, 80 + 40 * v + halfwidth] for v in vertices]
                    expected_region_members[("cut", j)] = {("vertex", vertex) for vertex in vertices}

                def cut_read(args):
                    return sum(cells[("bit", args[0], j)]["value"] != cells[("bit", args[1], j)]["value"] for j in range(width)), 2 * width

                reader["distances"][ri] = cut_read
                reader["relations"][ri] = lambda args: (cut_read(args)[0] == 1, 2 * width)
            else:
                require(graph["obstruction"] is not None, "symmetric distance carrier is reserved for certified cut obstructions")
                exact(decoded["distances"], graph["distances"], "displayed graph shortest distances")
                matrix(("distance",), [size, size], {(a, b): decoded["distances"][a][b] for a in range(size) for b in range(size)})
                reader["distances"][ri] = lambda args: (cells[("distance",) + tuple(args)]["value"], 1)
                reader["relations"][ri] = lambda args: (cells[("distance",) + tuple(args)]["value"] == 1, 1)
    elif kind == "sign_rail":
        _decode_relation_carrier(kind, code)
        flags = ([item["associative"] for item in structural["operation_laws"]]
                 + [item["topology"] for item in structural["incidences"]]
                 + [item["obstruction"] is None for item in structural["graphs"]])
        exact(code["values"], flags, "sign rail verdict projection")
        focus = {"sorts": [], "relations": [], "operations": []}
        route = (kind,)
        expected_cells = {("flag", index): value for index, value in enumerate(flags)}
        pane(("rail",), cell_addresses=expected_cells)
    else:
        raise CheckError("unknown substrate: " + kind)

    exact(scene["focus"], focus, "scene focus")
    _check_marks(nodes, cells, edges, expected_nodes, expected_cells, [(a, b) for a, b, _ in expected_edges])
    actual_edges = [(tuple(edge["a"]), tuple(edge["b"]), edge["directed"]) for edge in scene["geometry"]["edges"]]
    require(len(actual_edges) == len(expected_edges) and set(actual_edges) == set(expected_edges), "edge directions or incidences differ from the carrier reading")
    require(set(regions) == set(expected_regions), "semantic region addresses differ from carrier requirements")
    for address, tiles in expected_regions.items():
        exact(regions[address]["tiles"], tiles, "carrier region tiles")
        require({tuple(member) for member in regions[address]["members"]} == expected_region_members[address],
                "semantic region membership includes an unrelated site or omits a required site")
    panes = {tuple(pane["key"]): pane for pane in scene["geometry"]["panes"]}
    require(set(panes) == set(expected_panes), "semantic pane addresses differ from carrier requirements")
    for address, expected in expected_panes.items():
        for label in ("nodes", "cells"):
            require({tuple(key) for key in panes[address][label]} == expected[label], "semantic pane membership differs from carrier requirements")
    for prefix, prefix_length in grid_prefixes:
        _grid({address: record for address, record in cells.items() if address[:prefix_length] == prefix}, prefix_length)
    if kind in {"order_hasse", "order_regions"}:
        anchors = [record for address, record in cells.items() if address[0] == "class_of"]
        require(len({record["y"] for record in anchors}) == 1 and len({record["x"] for record in anchors}) == len(anchors),
                "point-class anchors must be a horizontal sequence of distinct sites")
    elif kind == "cut_panel":
        for address, record in cells.items():
            require((record["x"], record["y"]) == (80 + 50 * address[2], 80 + 40 * address[1]), "cut bit alignment differs from the stated coordinate rule")
    elif kind == "sign_rail":
        for address, record in cells.items():
            require((record["x"], record["y"]) == (80 + 55 * address[1], 80 if record["value"] else 140),
                    "sign rail point differs from its Boolean rail")
    statistics.setdefault("forced_crossings", 0)
    validate_ledger(kind, code, scene["ledger"])
    require("input_obligations" in scene["ledger"], "law ledger omits the discovered-input obligation catalogue")
    exact(scene["ledger"]["input_obligations"], _input_obligations(normalized, structural, scene),
          "discovered-input law obligations and enforcement")
    reader["focus"] = focus
    return reader, statistics, route

def _task_requirements(expression):
    operations, relations, distances = set(), set(), set()

    def visit(term):
        constructor, payload = next(iter(term.items()))
        if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            (operations if constructor == "op" else relations).add(payload["symbol"])
            if constructor == "distance":
                distances.add(payload["symbol"])
            for argument in payload["args"]:
                visit(argument)
        elif constructor in ("eq", "leq", "and", "or"):
            for argument in payload:
                visit(argument)
        elif constructor == "not":
            visit(payload)
        elif constructor in ("exists", "forall"):
            visit(payload["body"])

    visit(expression)
    return operations, relations, distances


def _variable_domain(variable, sizes):
    if "sort" in variable:
        return list(range(sizes[variable["sort"]]))
    size = sizes[variable["subsets"]]
    return [[element for element in range(size) if mask & (1 << element)] for mask in range(1 << size)]


def _evaluate(expression, environment, reader, normalized):
    constructor, payload = next(iter(expression.items()))
    if constructor == "var":
        return environment[payload], 0
    if constructor == "const":
        return payload["element"], 0
    if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
        evaluated = [_evaluate(argument, environment, reader, normalized) for argument in payload["args"]]
        arguments = [result for result, _ in evaluated]
        cost = sum(probes for _, probes in evaluated)
        if any(argument is None for argument in arguments):
            return (None if constructor in ("op", "distance") else False), cost
        symbol = payload["symbol"]
        if constructor in ("op", "rel", "distance"):
            source = {"op": "operations", "rel": "relations", "distance": "distances"}[constructor]
            value, probes = reader[source][symbol](arguments)
            return value, cost + probes
        relation_read = reader["relations"][symbol]
        column_count = normalized["sizes"][normalized["relations"][symbol]["sorts"][1]]
        answers = []
        if constructor == "row_leq":
            for column in range(column_count):
                left, left_cost = relation_read([arguments[0], column])
                right, right_cost = relation_read([arguments[1], column])
                answers.append(not left or right)
                cost += left_cost + right_cost
        else:
            for column in range(column_count):
                incident, incident_cost = relation_read([arguments[0], column])
                subset_reads = [relation_read([point, column]) for point in arguments[1]]
                answers.append(not incident or any(value for value, _ in subset_reads))
                cost += incident_cost + sum(probes for _, probes in subset_reads)
        return all(answers), cost
    if constructor in ("exists", "forall"):
        values = []
        cost = 0
        for element in range(normalized["sizes"][payload["sort"]]):
            local = dict(environment)
            local[payload["var"]] = element
            value, probes = _evaluate(payload["body"], local, reader, normalized)
            values.append(value)
            cost += probes
        return (any(values) if constructor == "exists" else all(values)), cost
    if constructor == "not":
        value, cost = _evaluate(payload, environment, reader, normalized)
        return not value, cost
    evaluated = [_evaluate(argument, environment, reader, normalized) for argument in payload]
    values, cost = [item[0] for item in evaluated], sum(item[1] for item in evaluated)
    if constructor == "eq":
        return values[0] == values[1], cost
    if constructor == "leq":
        return values[0] is not None and values[1] is not None and values[0] <= values[1], cost
    if constructor == "and":
        return all(values), cost
    if constructor == "or":
        return any(values), cost
    raise CheckError("unknown expression constructor during evaluation")


def evaluate_tasks(normalized, tasks, reader):
    result = []
    for index, task in enumerate(tasks):
        domains = [_variable_domain(variable, normalized["sizes"]) for variable in task["variables"]]
        cases = math.prod(len(domain) for domain in domains)
        operation_requirements, relation_requirements, distance_requirements = _task_requirements(task["expression"])
        supported = (operation_requirements <= set(reader["operations"])
                     and relation_requirements <= set(reader["relations"])
                     and distance_requirements <= set(reader["distances"]))
        if not supported:
            result.append({"task": index, "answers": None, "costs": None, "cases": cases, "unsupported": True,
                           "total": None, "worst": None})
            continue
        answers, costs = [], []
        for assignment in itertools.product(*domains):
            environment = {variable["id"]: value for variable, value in zip(task["variables"], assignment)}
            answer, cost = _evaluate(task["expression"], environment, reader, normalized)
            answers.append(answer)
            costs.append(cost)
        result.append({"task": index, "answers": answers, "costs": costs, "cases": cases, "unsupported": False,
                       "total": sum(costs), "worst": max(costs, default=0)})
    return result


def _raw_reader(normalized, structural):
    reader = {"operations": {}, "relations": {}, "distances": {}}
    for index, operation in enumerate(normalized["operations"]):
        table = _table(operation)
        reader["operations"][index] = lambda arguments, table=table: (table.get(tuple(arguments)), 1)
    for index, relation in enumerate(normalized["relations"]):
        tuples = set(map(tuple, relation["tuples"]))
        reader["relations"][index] = lambda arguments, tuples=tuples: (tuple(arguments) in tuples, 1)
    for graph in structural["graphs"]:
        distances = graph["distances"]
        probes = len(distances) * (len(distances) - 1) // 2
        reader["distances"][graph["relation"]] = lambda arguments, table=distances, probes=probes: (table[arguments[0]][arguments[1]], probes)
    return reader


def expected_routes(normalized, structural):
    routes = []
    commutative = {record["operation"] for record in structural["operation_laws"] if record["commutative"]}
    for index, algebra in enumerate(structural["algebras"]):
        size = normalized["sizes"][algebra["sort"]]
        if not all(len(normalized["operations"][oi]["table"]) == size ** len(normalized["operations"][oi]["inputs"])
                   for oi in algebra["operations"]):
            continue
        routes.append(("raw_table", index))
        if commutative & set(algebra["operations"]):
            routes.append(("symmetric_table", index))
        routes.extend(("fiber_bundle", index, c) for c, congruence in enumerate(algebra["congruences"])
                      if 1 < len(congruence["blocks"]) < size)
        routes.extend(("product_grid", index, p) for p in range(len(algebra["products"])))
    for law in structural["operation_laws"]:
        if law["row_bijective"]:
            routes.extend((kind, law["operation"]) for kind in ("latin_table", "translation_matching"))
    eligible_graphs = {item["relation"] for item in structural["graphs"]}
    for incidence in structural["incidences"]:
        if incidence["relation"] not in eligible_graphs:
            routes.extend((kind, incidence["relation"]) for kind in ("raw_matrix", "order_hasse", "order_regions"))
    for graph in structural["graphs"]:
        routes.append(("simple_graph", graph["relation"]))
        routes.append(("cut_panel" if graph["obstruction"] is None else "symmetric_distance", graph["relation"]))
    routes.append(("sign_rail",))
    return routes


def quality_for_scene(normalized, tasks, scene, reader, statistics):
    focus = reader["focus"]
    omitted_entries = 0
    for index, operation in enumerate(normalized["operations"]):
        if index not in focus["operations"]:
            omitted_entries += math.prod(normalized["sizes"][sort] for sort in operation["inputs"])
    for index, relation in enumerate(normalized["relations"]):
        if index not in focus["relations"]:
            omitted_entries += math.prod(normalized["sizes"][sort] for sort in relation["sorts"])
    collapsed_pairs = sum(size * (size - 1) // 2 for sort, size in enumerate(normalized["sizes"]) if sort not in focus["sorts"])
    return {"scene": scene["id"], "qualifies": scene["ledger"]["qualifies"],
            "loss": {"collapsed_pairs": collapsed_pairs, "omitted_entries": omitted_entries},
            **statistics, "tasks": evaluate_tasks(normalized, tasks, reader)}


SEQUENTIAL_COST_AXES = ["collapsed_pairs", "omitted_entries", "unsupported_cases", "total_probes", "worst_probes"]
JOINT_COST_AXES = SEQUENTIAL_COST_AXES + ["marks", "proper_crossings", "node_edge_hits", "coincidences", "forced_crossings"]
BENEFIT_AXES = ["enclosure_pairs", "reflection_matches", "translation_matches", "grid_alignment_pairs",
                "convex_regions", "compactness_sum", "crossing_free_reach_pairs"]


def compare_quality(quality, task_count):
    """Compare all declared axes without scalar weights or floating arithmetic."""
    result = []
    for task_index in range(task_count):
        groups = {}
        for group_name, cost_axes, benefit_axes in (("sequential", SEQUENTIAL_COST_AXES, []),
                                                    ("joint", JOINT_COST_AXES, BENEFIT_AXES)):
            vectors = []
            for scene in quality:
                task = scene["tasks"][task_index]
                axes = dict(scene)
                axes.update(scene["loss"])
                axes.update({"unsupported_cases": task["cases"] if task["unsupported"] else 0,
                             "total_probes": 0 if task["unsupported"] else task["total"],
                             "worst_probes": 0 if task["unsupported"] else task["worst"]})
                vectors.append({"scene": scene["scene"],
                                "costs": [axes[name] for name in cost_axes],
                                "benefits": [axes[name] for name in benefit_axes]})
            dominance, all_strict = [], []
            for left in vectors:
                for right in vectors:
                    if left["scene"] == right["scene"]:
                        continue
                    cost_pairs = list(zip(left["costs"], right["costs"]))
                    benefit_pairs = [(Fraction(*a) if type(a) is list else a,
                                      Fraction(*b) if type(b) is list else b)
                                     for a, b in zip(left["benefits"], right["benefits"])]
                    weak = all(a <= b for a, b in cost_pairs) and all(a >= b for a, b in benefit_pairs)
                    strict = any(a < b for a, b in cost_pairs) or any(a > b for a, b in benefit_pairs)
                    if weak and strict:
                        dominance.append([left["scene"], right["scene"]])
                    if all(a < b for a, b in cost_pairs) and all(a > b for a, b in benefit_pairs):
                        all_strict.append([left["scene"], right["scene"]])
            dominated = {right for _, right in dominance}
            feasible = {scene["scene"] for scene in quality if not scene["tasks"][task_index]["unsupported"]}
            structural = {scene["scene"] for scene in quality if scene["qualifies"] and scene["scene"] in feasible}

            def subset_frontier(allowed):
                excluded = {right for left, right in dominance if left in allowed and right in allowed}
                return [vector["scene"] for vector in vectors if vector["scene"] in allowed and vector["scene"] not in excluded]

            groups[group_name] = {"cost_axes": list(cost_axes), "benefit_axes": list(benefit_axes),
                                  "frontier": [vector["scene"] for vector in vectors if vector["scene"] not in dominated],
                                  "feasible_frontier": subset_frontier(feasible),
                                  "structural_frontier": subset_frontier(structural),
                                  "dominance": dominance, "all_strict": all_strict, "vectors": vectors}
        result.append({"task": task_index, **groups})
    return result


def check(raw, bundle, observations=None):
    """Accept only fully recomputed structure, primitive readings and metrics."""
    keys(bundle, ("normalized", "maps", "tasks", "structural", "scenes", "observations", "quality", "comparisons"), "bundle")
    exact(bundle["observations"], OBSERVATIONS, "public observation model")
    if observations is not None:
        exact(observations, OBSERVATIONS, "separately supplied observation model")
    normalized = bundle["normalized"]
    indices = validate_normalization(raw, normalized, bundle["maps"])
    tasks = normalize_tasks(raw, normalized, indices)
    exact(bundle["tasks"], tasks, "normalized tasks")
    structural = independent_structure(normalized)
    exact(bundle["structural"], structural, "structural certificate")
    scenes = sequence(bundle["scenes"], "scenes")
    require([scene.get("id") for scene in scenes if type(scene) is dict] == list(range(len(scenes))),
            "scene IDs must be contiguous in scene order")
    raw_answers = evaluate_tasks(normalized, tasks, _raw_reader(normalized, structural))
    quality, routes = [], []
    for scene in scenes:
        reader, statistics, route = validate_scene(normalized, structural, scene)
        routes.append(route)
        scene_quality = quality_for_scene(normalized, tasks, scene, reader, statistics)
        for task, raw_task in zip(scene_quality["tasks"], raw_answers):
            if not task["unsupported"]:
                require(not raw_task["unsupported"], "scene claims a task outside raw semantic scope")
                exact(task["answers"], raw_task["answers"], "scene primitive task answers")
        quality.append(scene_quality)
    required = expected_routes(normalized, structural)
    exact(routes, required, "ordered structural substrate repertoire")
    exact(bundle["quality"], quality, "quality certificate")
    comparisons = compare_quality(quality, len(tasks))
    exact(bundle["comparisons"], comparisons, "quality comparisons")
    return {"accepted": True, "scene_count": len(scenes),
            "structural_counts": {name: len(records) for name, records in structural.items()},
            "quality": quality, "comparisons": comparisons}


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) not in (2, 3):
        print("usage: python checker.py RAW.json BUNDLE.json [OBSERVATIONS.json]", file=sys.stderr)
        return 2
    try:
        with Path(arguments[0]).open(encoding="utf-8") as handle:
            raw = json.load(handle)
        with Path(arguments[1]).open(encoding="utf-8") as handle:
            bundle = json.load(handle)
        observations = None
        if len(arguments) == 3:
            with Path(arguments[2]).open(encoding="utf-8") as handle:
                observations = json.load(handle)
        result = check(raw, bundle, observations)
    except (CheckError, ValueError, TypeError, KeyError, IndexError, OSError) as error:
        print(json.dumps({"accepted": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0




"""Independent Q59 checking code, concatenated after the standalone Q55 checker.

Only standard-library names and the preceding checker's validation/geometry
functions are used. No synthesis module or kernel is imported or executed.
"""

_X_LIMIT = 4096
_X_DEPTH = 32
_X_OPERATION_LAWS = frozenset({
    "row_bijective", "column_bijective", "idempotent", "commutative",
    "associative", "left_self_distributive", "right_self_distributive",
    "two_sided_identity",
})
_X_OPPOSITE_LAW = {
    "row_bijective": "column_bijective", "column_bijective": "row_bijective",
    "left_self_distributive": "right_self_distributive",
    "right_self_distributive": "left_self_distributive",
}


def _x_nat(value, label, positive=False):
    require(type(value) is int and value >= (1 if positive else 0), label + " is not a valid cardinality")
    return value


def _x_index(value, cardinality, label):
    require(type(value) is int and 0 <= value < cardinality, label + " is not a finite index")
    return value


def _x_term_fields(term, fields):
    keys(term, ("op",) + tuple(fields), "combinator")
    require(type(term["op"]) is str, "combinator operator must be a string")


def _x_child_operator(term, accepted):
    require(type(term) is dict and type(term.get("op")) is str and term["op"] in accepted,
            "child has an inadmissible constructor")


def _x_permutation(values, cardinality):
    sequence(values, "permutation")
    require(len(values) == cardinality, "permutation has the wrong length")
    for value in values:
        _x_index(value, cardinality, "permutation image")
    require(len(set(values)) == cardinality, "permutation repeats an image")
    return list(values)


def _x_conjugate(permutation, operand):
    """Compute p q p^-1 pointwise, without a supplied operation table."""
    positions = {image: source for source, image in enumerate(permutation)}
    return tuple(permutation[operand[positions[x]]] for x in range(len(permutation)))


def _x_category_from_functions(arrows, sizes):
    identities = {}
    indexed = {}
    for position, arrow in enumerate(arrows):
        signature = (arrow["source"], arrow["target"], tuple(arrow["values"]))
        require(signature not in indexed, "function arrows are not extensionally distinct")
        indexed[signature] = position
        if arrow["source"] == arrow["target"] and arrow["values"] == list(range(sizes[arrow["source"]])):
            identities[arrow["source"]] = position
    require(set(identities) == set(range(len(sizes))), "closed functions omit a vertex identity")
    composition = []
    for first in arrows:
        row = []
        for second in arrows:
            if first["target"] != second["source"]:
                row.append(None)
                continue
            image = tuple(second["values"][x] for x in first["values"])
            signature = (first["source"], second["target"], image)
            require(signature in indexed, "function family is not closed under composition")
            row.append(indexed[signature])
        composition.append(row)
    return {"type": "category", "vertices": len(sizes),
            "source": [arrow["source"] for arrow in arrows],
            "target": [arrow["target"] for arrow in arrows],
            "units": [identities[v] for v in range(len(sizes))],
            "table": composition, "arrows": arrows, "sizes": list(sizes)}


def x_decode(term, _depth=0):
    """Decode the exact finite syntax independently of the synthesis kernel."""
    require(_depth <= _X_DEPTH, "combinator depth exceeds the declared limit")
    require(type(term) is dict and type(term.get("op")) is str, "combinator must be an operator record")
    operator = term["op"]

    def read(child):
        return x_decode(child, _depth + 1)

    if operator == "matching":
        _x_term_fields(term, ("digits",))
        digits = sequence(term["digits"], "matching digits")
        available = list(range(len(digits)))
        output = []
        for digit in digits:
            position = _x_index(digit, len(available), "matching deletion digit")
            output.append(available[position])
            del available[position]
        return {"type": "map", "domain": len(digits), "codomain": len(digits), "values": output}

    if operator == "fix":
        _x_term_fields(term, ("point", "child"))
        _x_child_operator(term["child"], {"matching"})
        smaller = read(term["child"])
        size = smaller["domain"] + 1
        point = _x_index(term["point"], size, "fixed-point insertion")
        output = []
        for source in range(size):
            if source == point:
                output.append(point)
            else:
                smaller_source = source if source < point else source - 1
                smaller_target = smaller["values"][smaller_source]
                output.append(smaller_target if smaller_target < point else smaller_target + 1)
        return {"type": "map", "domain": size, "codomain": size, "values": output}

    if operator == "family":
        _x_term_fields(term, ("children",))
        terms = sequence(term["children"], "matching family")
        require(bool(terms), "matching family is empty")
        decoded = [read(child) for child in terms]
        require(all(value["type"] == "map" for value in decoded), "family members must be maps")
        size = decoded[0]["domain"]
        require(size > 0 and all(value["domain"] == size and value["codomain"] == size for value in decoded),
                "matching family has inconsistent degrees")
        operators = [child["op"] for child in terms]
        if operators != ["matching"] * len(terms):
            require(operators == ["fix"] * size and len(terms) == size,
                    "family must use free matchings or a full diagonal family")
            exact([child["point"] for child in terms], list(range(size)), "diagonal family fixed points")
        return {"type": "operation", "inputs": [len(terms), size], "output": size,
                "table": [list(value["values"]) for value in decoded]}

    if operator == "transpose":
        _x_term_fields(term, ("child",))
        value = read(term["child"])
        require(value["type"] == "operation", "transpose requires an operation")
        first, second = value["inputs"]
        return {"type": "operation", "inputs": [second, first], "output": value["output"],
                "table": [list(column) for column in zip(*value["table"])]}

    if operator == "overlay":
        _x_term_fields(term, ("children",))
        projections = sequence(term["children"], "overlay projections")
        require(len(projections) == 2, "overlay requires exactly two projections")
        values = [read(projection) for projection in projections]
        require(all(value["type"] == "operation" for value in values), "overlay projections must denote operations")
        keys_to_compare = ("type", "inputs", "output", "table")
        first = {key: values[0][key] for key in keys_to_compare}
        second = {key: values[1][key] for key in keys_to_compare}
        exact(first, second, "overlay projection denotations")
        return first

    if operator == "saturate":
        _x_term_fields(term, ("children",))
        terms = sequence(term["children"], "conjugation seeds")
        require(bool(terms), "conjugation saturation has no seeds")
        for child in terms:
            _x_child_operator(child, {"matching"})
        maps = [read(child) for child in terms]
        degree = maps[0]["domain"]
        require(degree > 0 and all(value["domain"] == degree for value in maps), "seed matching degrees disagree")
        seeds = {tuple(value["values"]) for value in maps}
        require(len(seeds) == len(maps), "conjugation seeds repeat a matching")
        require(len(seeds) <= _X_LIMIT, "conjugation seed count exceeds the closure limit")
        actions = set(seeds)
        for permutation in seeds:
            actions.add(tuple(permutation.index(i) for i in range(degree)))
        closed = set(seeds)
        while True:
            additions = {_x_conjugate(action, value) for action in actions for value in closed} - closed
            if not additions:
                break
            require(len(closed) + len(additions) <= _X_LIMIT, "conjugation closure exceeds the limit")
            closed.update(additions)
        return {"type": "permutation_set", "degree": degree,
                "permutations": [list(value) for value in sorted(closed)]}

    if operator == "conjugate":
        _x_term_fields(term, ("child", "order"))
        _x_child_operator(term["child"], {"saturate"})
        domain = read(term["child"])
        order = _x_permutation(term["order"], len(domain["permutations"]))
        maps = [domain["permutations"][i] for i in order]
        positions = {tuple(value): i for i, value in enumerate(maps)}
        rows = []
        for first in maps:
            row = []
            for second in maps:
                image = _x_conjugate(first, second)
                require(image in positions, "saturated domain is not stable under its own conjugations")
                row.append(positions[image])
            rows.append(row)
        size = len(maps)
        return {"type": "operation", "inputs": [size, size], "output": size, "table": rows,
                "permutations": maps, "degree": domain["degree"]}

    if operator == "quiver":
        _x_term_fields(term, ("vertices", "source", "target"))
        count = _x_nat(term["vertices"], "quiver vertex count", True)
        sources = sequence(term["source"], "quiver sources")
        targets = sequence(term["target"], "quiver targets")
        require(bool(sources) and len(sources) == len(targets), "quiver endpoint arrays disagree")
        for endpoint in sources + targets:
            _x_index(endpoint, count, "quiver endpoint")
        return {"type": "quiver", "vertices": count, "source": list(sources), "target": list(targets)}

    if operator == "pullback":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"quiver"})
        quiver = read(term["child"])
        pairs = []
        for first, target in enumerate(quiver["target"]):
            for second, source in enumerate(quiver["source"]):
                if target == source:
                    pairs.append([first, second])
        return {**quiver, "type": "domain", "pairs": pairs, "units": None, "erase": False}

    if operator == "mark_units":
        _x_term_fields(term, ("child", "arrows"))
        _x_child_operator(term["child"], {"pullback"})
        domain = read(term["child"])
        selected = sequence(term["arrows"], "unit marks")
        require(len(selected) == domain["vertices"], "unit marks do not enumerate the vertices")
        for vertex, arrow in enumerate(selected):
            _x_index(arrow, len(domain["source"]), "unit arrow")
            require(domain["source"][arrow] == vertex and domain["target"][arrow] == vertex,
                    "unit mark does not designate a loop at its vertex")
        return {**domain, "units": list(selected)}

    if operator == "erase_units":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"mark_units"})
        return {**read(term["child"]), "erase": True}

    if operator == "choose":
        _x_term_fields(term, ("child", "digits"))
        _x_child_operator(term["child"], {"pullback", "mark_units", "erase_units"})
        domain = read(term["child"])
        digits = sequence(term["digits"], "dependent choice digits")
        source, target, units = domain["source"], domain["target"], domain["units"]
        size = len(source)
        homsets = {}
        for arrow, pair in enumerate(zip(source, target)):
            homsets.setdefault(pair, []).append(arrow)
        rows = [[None] * size for _ in range(size)]
        used = 0
        for first, second in domain["pairs"]:
            if domain["erase"] and first == units[source[first]]:
                output = second
            elif domain["erase"] and second == units[target[second]]:
                output = first
            else:
                require(used < len(digits), "dependent choices omit a composable pair")
                candidates = homsets.get((source[first], target[second]), [])
                output = candidates[_x_index(digits[used], len(candidates), "dependent output selector")]
                used += 1
            rows[first][second] = output
        require(used == len(digits), "dependent choices store a noncomposable or erased argument pair")
        return {"type": "category", "vertices": domain["vertices"], "source": source,
                "target": target, "units": units, "table": rows}

    if operator == "functions":
        _x_term_fields(term, ("sizes", "generators"))
        sizes = sequence(term["sizes"], "function-domain cardinalities")
        require(bool(sizes), "function domain list is empty")
        for size in sizes:
            _x_nat(size, "function-domain cardinality", True)
        generators = sequence(term["generators"], "function generators")
        signatures = set()
        copied = []
        for arrow in generators:
            keys(arrow, ("source", "target", "values"), "function generator")
            source = _x_index(arrow["source"], len(sizes), "function source")
            target = _x_index(arrow["target"], len(sizes), "function target")
            values = sequence(arrow["values"], "function images")
            require(len(values) == sizes[source], "function image list has the wrong domain cardinality")
            for image in values:
                _x_index(image, sizes[target], "function image")
            signature = source, target, tuple(values)
            require(signature not in signatures, "function generators repeat an extensional map")
            signatures.add(signature)
            copied.append({"source": source, "target": target, "values": list(values)})
        return {"type": "generators", "sizes": list(sizes), "arrows": copied}

    if operator == "closure":
        _x_term_fields(term, ("child",))
        _x_child_operator(term["child"], {"functions"})
        generators = read(term["child"])
        sizes = generators["sizes"]
        arrows = {(arrow["source"], arrow["target"], tuple(arrow["values"])) for arrow in generators["arrows"]}
        arrows.update((vertex, vertex, tuple(range(size))) for vertex, size in enumerate(sizes))
        require(len(arrows) <= _X_LIMIT, "function seed count exceeds the closure limit")
        while True:
            by_source = {}
            for arrow in arrows:
                by_source.setdefault(arrow[0], []).append(arrow)
            additions = set()
            for source, middle, first in arrows:
                for _, target, second in by_source.get(middle, ()):
                    result = source, target, tuple(second[image] for image in first)
                    if result not in arrows:
                        additions.add(result)
            if not additions:
                break
            require(len(arrows) + len(additions) <= _X_LIMIT, "function closure exceeds the limit")
            arrows.update(additions)
        ordered = [{"source": source, "target": target, "values": list(values)}
                   for source, target, values in sorted(arrows)]
        return _x_category_from_functions(ordered, sizes)

    if operator == "reindex":
        _x_term_fields(term, ("child", "order"))
        _x_child_operator(term["child"], {"closure"})
        category = read(term["child"])
        order = _x_permutation(term["order"], len(category["arrows"]))
        arrows = [category["arrows"][i] for i in order]
        return _x_category_from_functions(arrows, category["sizes"])

    raise CheckError("unknown combinator operator: " + operator)


def _x_facts(value):
    """Evaluate registered laws from a freshly decoded finite interpretation."""
    if value["type"] == "operation":
        rows, columns = value["inputs"]
        output = value["output"]
        table = value["table"]
        images = set(range(output))
        facts = {
            "row_bijective": columns == output and all(set(row) == images for row in table),
            "column_bijective": rows == output and all({table[a][b] for a in range(rows)} == images for b in range(columns)),
        }
        if rows != columns or columns != output:
            return facts
        diagonal = all(table[a][a] == a for a in range(output))
        symmetry = all(table[a][b] == table[b][a] for a in range(output) for b in range(output))
        associative = left_distributive = right_distributive = True
        for a, b, c in itertools.product(range(output), repeat=3):
            if table[table[a][b]][c] != table[a][table[b][c]]:
                associative = False
            if table[a][table[b][c]] != table[table[a][b]][table[a][c]]:
                left_distributive = False
            if table[table[a][b]][c] != table[table[a][c]][table[b][c]]:
                right_distributive = False
        units = any(all(table[unit][a] == a and table[a][unit] == a for a in range(output))
                    for unit in range(output))
        facts.update({"idempotent": diagonal, "commutative": symmetry,
                      "associative": associative, "left_self_distributive": left_distributive,
                      "right_self_distributive": right_distributive, "two_sided_identity": units})
        return facts
    require(value["type"] == "category", "law evaluation requires a bound operation or category")
    source, target, table = value["source"], value["target"], value["table"]
    count = len(source)
    composable = endpoints = associativity = True
    for first in range(count):
        for second in range(count):
            result = table[first][second]
            if (result is not None) != (target[first] == source[second]):
                composable = False
            if result is not None and (source[result] != source[first] or target[result] != target[second]):
                endpoints = False
            if target[first] == source[second]:
                for third in range(count):
                    if target[second] == source[third]:
                        left = table[result][third]
                        right = table[first][table[second][third]]
                        if left != right:
                            associativity = False
    facts = {"composable_domain": composable, "endpoint_output": endpoints, "associative": associativity}
    if value["units"] is not None:
        facts["identities"] = all(table[value["units"][source[a]]][a] == a and
                                  table[a][value["units"][target[a]]] == a for a in range(count))
    return facts


def x_profile(term):
    """Derive universal A/E classes from syntax, never from input truth."""
    value = x_decode(term)
    operator = term["op"]
    if value["type"] == "operation":
        if operator == "overlay":
            projections = [x_profile(child) for child in term["children"]]
            schema = "overlay:" + json.dumps([projection["schema"] for projection in projections], separators=(",", ":"))
            absorbed = set().union(*(set(projection["A"]) for projection in projections))
        elif operator == "transpose":
            child = x_profile(term["child"])
            schema = "opposite:" + child["schema"]
            absorbed = {_X_OPPOSITE_LAW.get(law, law) for law in child["A"]}
        elif operator == "conjugate":
            schema = "conjugation"
            absorbed = {"row_bijective", "idempotent", "left_self_distributive"}
        else:
            require(operator == "family", "operation has no universal-rule schema")
            pointed = term["children"][0]["op"] == "fix"
            schema = "pointed_matching_family" if pointed else "matching_family"
            absorbed = {"row_bijective"}
            if pointed:
                absorbed.add("idempotent")
        applicable = (_X_OPERATION_LAWS if value["inputs"] == [value["output"], value["output"]]
                      else {"row_bijective", "column_bijective"})
    else:
        require(value["type"] == "category", "only operation and category terms have bound law profiles")
        applicable = {"composable_domain", "endpoint_output", "associative"}
        if value["units"] is not None:
            applicable.add("identities")
        absorbed = {"composable_domain", "endpoint_output"}
        if operator in {"closure", "reindex"}:
            schema = "finite_function_closure"
            absorbed.update({"associative", "identities"})
        else:
            require(operator == "choose", "category has no universal-rule schema")
            erased = term["child"]["op"] == "erase_units"
            if erased:
                schema = "unit_endpoint_choices"
                absorbed.add("identities")
            else:
                schema = "endpoint_choices" + ("_unmarked" if value["units"] is None else "")
    return {"schema": schema, "A": sorted(set(applicable) & absorbed),
            "L": [], "E": sorted(set(applicable) - absorbed)}


def x_check_ledger(term, ledger, homogeneous=True):
    """Check every universal claim and every explicit E-law countercode."""
    require(type(homogeneous) is bool, "homogeneity flag must be Boolean")
    keys(ledger, ("schema", "parameter_scope", "entries", "L", "qualifies"), "compositional law ledger")
    value = x_decode(term)
    profile = x_profile(term)
    facts = _x_facts(value)
    if value["type"] == "operation":
        if homogeneous:
            require(value["inputs"] == [value["output"], value["output"]], "homogeneous ledger has incompatible cardinalities")
            applicable = set(_X_OPERATION_LAWS)
        else:
            applicable = {"row_bijective", "column_bijective"}
    else:
        applicable = set(facts)
    exact(ledger["schema"], profile["schema"], "law-profile schema")
    exact(ledger["parameter_scope"], "all finite sizes admitted by this parametric type", "law-profile parameter scope")
    exact(ledger["L"], [], "local-rewrite classes")
    entries = sequence(ledger["entries"], "compositional law entries")
    require(all(type(entry) is dict and type(entry.get("law")) is str for entry in entries), "malformed law entry")
    exact([entry["law"] for entry in entries], sorted(applicable), "complete ordered applicable law catalogue")
    for entry in entries:
        law = entry["law"]
        absorbed = law in profile["A"]
        required = ("law", "status", "holds", "rule") + (() if absorbed else ("countercode",))
        keys(entry, required, "compositional law entry")
        require(type(entry["holds"]) is bool, "law truth must be Boolean")
        exact(entry["holds"], facts[law], "decoded truth for " + law)
        exact(entry["status"], "A" if absorbed else "E", "enforcement class for " + law)
        exact(entry["rule"], profile["schema"] if absorbed else "finite_countercode", "proof rule for " + law)
        if absorbed:
            require(facts[law], "universal law is contradicted by its decoded term")
        else:
            witness = x_decode(entry["countercode"])
            witness_profile = x_profile(entry["countercode"])
            require(witness["type"] == value["type"], "countercode changes the semantic type")
            exact(witness_profile["schema"], profile["schema"], "countercode parametric schema")
            require(law in witness_profile["E"], "countercode does not expose the declared external law")
            witness_facts = _x_facts(witness)
            require(law in witness_facts and witness_facts[law] is False,
                    "countercode does not refute its declared external law")
    require(type(ledger["qualifies"]) is bool, "qualification must be Boolean")
    exact(ledger["qualifies"], any(law in profile["A"] for law in applicable), "compositional qualification")


def _x_operators(term):
    result = {term["op"]}
    if "child" in term:
        result.update(_x_operators(term["child"]))
    for child in term.get("children", ()):
        result.update(_x_operators(child))
    return result


def _x_geometry(term):
    """Independently realize the declared finite layout from decoded syntax."""
    geometry = {"nodes": [], "cells": [], "edges": [], "regions": [], "panes": []}

    def point(address, x, y):
        return {"key": list(address), "x": x, "y": y}

    def pane(address, nodes=(), cells=()):
        geometry["panes"].append({"key": list(address), "nodes": [node["key"] for node in nodes],
                                  "cells": [cell["key"] for cell in cells]})
        geometry["nodes"].extend(nodes)
        geometry["cells"].extend(cells)

    def edge(source, target):
        geometry["edges"].append({"a": list(source), "b": list(target), "directed": True})

    if term["op"] == "transpose":
        return _x_geometry(term["child"])
    if term["op"] == "overlay":
        offset = 0
        for projection, child in enumerate(term["children"]):
            part = _x_geometry(child)

            def address(key):
                return ["projection", projection] + list(key)

            for field in ("nodes", "cells"):
                for mark in part[field]:
                    geometry[field].append({**mark, "key": address(mark["key"]), "y": mark["y"] + offset})
            for link in part["edges"]:
                edge(address(link["a"]), address(link["b"]))
            for panel in part["panes"]:
                geometry["panes"].append({"key": address(panel["key"]),
                                          "nodes": [address(key) for key in panel["nodes"]],
                                          "cells": [address(key) for key in panel["cells"]]})
            offset += max((mark["y"] for field in ("nodes", "cells") for mark in part[field]), default=0) + 100
        return geometry

    value = x_decode(term)
    if value["type"] == "operation":
        require(term["op"] in {"family", "conjugate"}, "operation layout has no declared matching expansion")
        maps = value["permutations"] if term["op"] == "conjugate" else value["table"]
        for row_index, mapping in enumerate(maps):
            nodes = []
            for stage in range(2):
                for element in range(len(mapping)):
                    nodes.append(point(("match", row_index, stage, element),
                                       70 + 220 * row_index + 100 * stage, 65 + 35 * element))
            pane(("match", row_index), nodes=nodes)
            for source, target in enumerate(mapping):
                edge(("match", row_index, 0, source), ("match", row_index, 1, target))
        return geometry

    require(value["type"] == "category", "layout requires a bound semantic type")
    vertices, arrow_count = value["vertices"], len(value["source"])
    quiver_nodes = [point(("vertex", vertex), 100 + 200 * vertex, 60) for vertex in range(vertices)]
    quiver_nodes.extend(point(("arrow", arrow), 80 + 85 * arrow, 190) for arrow in range(arrow_count))
    pane(("quiver",), nodes=quiver_nodes)
    for arrow in range(arrow_count):
        edge(("vertex", value["source"][arrow]), ("arrow", arrow))
        edge(("arrow", arrow), ("vertex", value["target"][arrow]))
    if value["units"] is not None:
        cells = []
        for vertex, unit in enumerate(value["units"]):
            cells.append({**point(("unit", vertex), 100 + 200 * vertex, 270), "value": unit})
        pane(("units",), cells=cells)
    if term["op"] in {"closure", "reindex"}:
        for arrow, mapping in enumerate(value["arrows"]):
            nodes = []
            for stage, vertex in enumerate((mapping["source"], mapping["target"])):
                for element in range(value["sizes"][vertex]):
                    nodes.append(point(("function", arrow, stage, element),
                                       60 + 190 * arrow + 80 * stage, 350 + 30 * element))
            pane(("function", arrow), nodes=nodes)
            for source, target in enumerate(mapping["values"]):
                edge(("function", arrow, 0, source), ("function", arrow, 1, target))
    else:
        erased = term["child"]["op"] == "erase_units"
        applications = []
        for first, row in enumerate(value["table"]):
            for second, result in enumerate(row):
                if result is None:
                    continue
                reserved = erased and (first == value["units"][value["source"][first]] or
                                       second == value["units"][value["target"][second]])
                if not reserved:
                    applications.append(point(("application", first, second), 70 + 85 * second, 360 + 65 * first))
                    edge(("application", first, second), ("arrow", result))
        if applications:
            pane(("applications",), nodes=applications)
    return geometry


def _x_read_geometry(term, geometry):
    """Read values from displayed ports, without using term parameter values."""
    if term["op"] == "transpose":
        child = _x_read_geometry(term["child"], geometry)
        require(child["type"] == "operation", "display transpose requires an operation")
        return {"type": "operation", "table": [list(column) for column in zip(*child["table"])],
                "cost": child["cost"]}
    if term["op"] == "overlay":
        readings = []
        for projection, child in enumerate(term["children"]):
            prefix = ["projection", projection]
            part = {"nodes": [], "cells": [], "edges": [], "regions": [], "panes": []}
            for field in ("nodes", "cells"):
                part[field] = [{**mark, "key": mark["key"][2:]} for mark in geometry[field]
                               if mark["key"][:2] == prefix]
            part["edges"] = [{**edge, "a": edge["a"][2:], "b": edge["b"][2:]}
                             for edge in geometry["edges"] if edge["a"][:2] == prefix]
            readings.append(_x_read_geometry(child, part))
        exact(readings[0]["table"], readings[1]["table"], "displayed overlay projection values")
        return {"type": "operation", "table": readings[0]["table"],
                "cost": min(reading["cost"] for reading in readings)}

    addresses = {tuple(mark["key"]) for mark in geometry["nodes"]}
    values = {tuple(mark["key"]): mark["value"] for mark in geometry["cells"]}
    outgoing, incoming = {}, {}
    for edge in geometry["edges"]:
        source, target = tuple(edge["a"]), tuple(edge["b"])
        outgoing.setdefault(source, []).append(target)
        incoming.setdefault(target, []).append(source)

    def one_target(source, prefix):
        targets = [target for target in outgoing.get(source, ()) if target[:len(prefix)] == prefix]
        require(len(targets) == 1, "displayed map port has no unique target")
        return targets[0][-1]

    if term["op"] in {"family", "conjugate"}:
        row_ids = sorted({key[1] for key in addresses if key[0] == "match"})
        maps = []
        degree = None
        for row in row_ids:
            domain = sorted(key[3] for key in addresses if key[:3] == ("match", row, 0))
            exact(domain, list(range(len(domain))), "displayed matching source indices")
            degree = len(domain) if degree is None else degree
            require(len(domain) == degree, "displayed matching degrees disagree")
            images = [one_target(("match", row, 0, element), ("match", row, 1)) for element in domain]
            _x_permutation(images, degree)
            maps.append(images)
        require(bool(maps), "displayed matching family is empty")
        if term["op"] == "family":
            return {"type": "operation", "table": maps, "cost": 2}
        lookup = {tuple(mapping): position for position, mapping in enumerate(maps)}
        require(len(lookup) == len(maps), "displayed conjugation maps are not extensionally distinct")
        table = []
        for permutation in maps:
            row = []
            for operand in maps:
                conjugated = _x_conjugate(permutation, operand)
                require(conjugated in lookup, "displayed conjugate has no matching identity")
                row.append(lookup[conjugated])
            table.append(row)
        return {"type": "operation", "table": table, "cost": 2 * degree * (len(maps) + 2)}

    arrow_ids = sorted(key[1] for key in addresses if len(key) == 2 and key[0] == "arrow")
    vertex_ids = sorted(key[1] for key in addresses if len(key) == 2 and key[0] == "vertex")
    exact(arrow_ids, list(range(len(arrow_ids))), "displayed arrow indices")
    exact(vertex_ids, list(range(len(vertex_ids))), "displayed vertex indices")
    source, target = [], []
    for arrow in arrow_ids:
        starts = [key[1] for key in incoming.get(("arrow", arrow), ()) if len(key) == 2 and key[0] == "vertex"]
        finishes = [key[1] for key in outgoing.get(("arrow", arrow), ()) if len(key) == 2 and key[0] == "vertex"]
        require(len(starts) == len(finishes) == 1, "displayed arrow has ambiguous endpoints")
        source.append(starts[0])
        target.append(finishes[0])
    units = [values[("unit", vertex)] for vertex in vertex_ids] if values else None
    table = [[None] * len(arrow_ids) for _ in arrow_ids]
    if term["op"] in {"closure", "reindex"}:
        maps = []
        for arrow in arrow_ids:
            domain = sorted(key[3] for key in addresses if key[:3] == ("function", arrow, 0))
            exact(domain, list(range(len(domain))), "displayed function domain indices")
            maps.append([one_target(("function", arrow, 0, point), ("function", arrow, 1)) for point in domain])
        lookup = {(source[a], target[a], tuple(mapping)): a for a, mapping in enumerate(maps)}
        require(len(lookup) == len(maps), "displayed typed function maps are not injective on arrows")
        for first in arrow_ids:
            for second in arrow_ids:
                if target[first] == source[second]:
                    composed = tuple(maps[second][point] for point in maps[first])
                    key = source[first], target[second], composed
                    require(key in lookup, "displayed composite function has no identified output arrow")
                    table[first][second] = lookup[key]
    else:
        erased = term["child"]["op"] == "erase_units"
        for first in arrow_ids:
            for second in arrow_ids:
                if target[first] != source[second]:
                    continue
                if erased and first == units[source[first]]:
                    table[first][second] = second
                elif erased and second == units[target[second]]:
                    table[first][second] = first
                else:
                    table[first][second] = one_target(("application", first, second), ("arrow",))
    return {"type": "category", "vertices": len(vertex_ids), "source": source, "target": target,
            "units": units, "table": table,
            "cost": len(geometry["nodes"]) + len(geometry["cells"]) + len(geometry["edges"])}


def x_check_bound(normalized, scene):
    """Check typed role faithfulness, exact geometry, and primitive readings."""
    keys(scene, ("id", "term", "binding", "focus", "geometry", "ledger"), "composed scene")
    _x_nat(scene["id"], "scene identifier")
    value = x_decode(scene["term"])
    binding = scene["binding"]
    require(type(binding) is dict and type(binding.get("mode")) is str, "malformed binding")
    operations, sizes = normalized["operations"], normalized["sizes"]

    def operation(index):
        return operations[_x_index(index, len(operations), "bound operation symbol")]

    def compare_unary(symbol, input_sort, output_sort, values, label):
        bound = operation(symbol)
        exact(bound["inputs"], [input_sort], label + " input sort")
        exact(bound["output"], output_sort, label + " output sort")
        exact(bound["table"], [{"args": [i], "value": result} for i, result in enumerate(values)], label + " full interpretation")

    homogeneous = True
    if binding["mode"] == "operation":
        keys(binding, ("mode", "symbol"), "operation binding")
        require(value["type"] == "operation", "bound binary symbol requires an operation term")
        bound = operation(binding["symbol"])
        require(len(bound["inputs"]) == 2, "operation binding must be binary")
        exact(value["inputs"], [sizes[sort] for sort in bound["inputs"]], "bound operation input cardinalities")
        exact(value["output"], sizes[bound["output"]], "bound operation output cardinality")
        expected_rows = [{"args": [first, second], "value": result}
                         for first, row in enumerate(value["table"]) for second, result in enumerate(row)]
        exact(bound["table"], expected_rows, "bound operation interpretation")
        homogeneous = bound["inputs"] == [bound["output"], bound["output"]]
        require(homogeneous or not (_x_operators(scene["term"]) & {"fix", "conjugate"}),
                "fixed-point/conjugation roles identify different raw sorts")
        focus = {"sorts": sorted(set(bound["inputs"] + [bound["output"]])),
                 "operations": [binding["symbol"]], "relations": []}
    elif binding["mode"] == "category":
        keys(binding, ("mode", "objects", "arrows", "source", "target", "composition", "identity"), "endpoint binding")
        require(value["type"] == "category", "endpoint binding requires a category-shaped term")
        vertices = _x_index(binding["objects"], len(sizes), "bound vertex sort")
        arrows = _x_index(binding["arrows"], len(sizes), "bound arrow sort")
        role_symbols = [binding[key] for key in ("source", "target", "composition")]
        if binding["identity"] is not None:
            role_symbols.append(binding["identity"])
        for symbol in role_symbols:
            operation(symbol)
        require(len(set(role_symbols)) == len(role_symbols), "distinct typed operation roles alias one symbol")
        exact(value["vertices"], sizes[vertices], "bound vertex cardinality")
        exact(len(value["source"]), sizes[arrows], "bound arrow cardinality")
        compare_unary(binding["source"], arrows, vertices, value["source"], "source role")
        compare_unary(binding["target"], arrows, vertices, value["target"], "target role")
        composition = operation(binding["composition"])
        exact(composition["inputs"], [arrows, arrows], "composition input sorts")
        exact(composition["output"], arrows, "composition output sort")
        expected_rows = [{"args": [first, second], "value": result}
                         for first, row in enumerate(value["table"])
                         for second, result in enumerate(row) if result is not None]
        exact(composition["table"], expected_rows, "partial-composition interpretation")
        if binding["identity"] is not None:
            require(value["units"] is not None, "bound unit operation has no selected geometric units")
            compare_unary(binding["identity"], vertices, arrows, value["units"], "identity role")
        focus = {"sorts": sorted({vertices, arrows}), "operations": sorted(role_symbols), "relations": []}
    else:
        raise CheckError("unknown binding mode")
    exact(scene["focus"], focus, "composed scene focus")
    x_check_ledger(scene["term"], scene["ledger"], homogeneous)
    exact(scene["geometry"], _x_geometry(scene["term"]), "compositional geometric realization")
    _, _, _, statistics = _geometry(scene["geometry"])
    statistics["forced_crossings"] = 0
    reading = _x_read_geometry(scene["term"], scene["geometry"])
    exact(reading["table"], value["table"], "geometry-derived operation/composition")
    reader = {"focus": focus, "operations": {}, "relations": {}, "distances": {}}
    if binding["mode"] == "operation":
        reader["operations"][binding["symbol"]] = lambda args, rows=reading["table"], cost=reading["cost"]: (rows[args[0]][args[1]], cost)
    else:
        for field in ("source", "target", "units", "vertices"):
            exact(reading[field], value[field], "geometry-derived " + field)
        reader["operations"][binding["source"]] = lambda args, values=reading["source"]: (values[args[0]], 2)
        reader["operations"][binding["target"]] = lambda args, values=reading["target"]: (values[args[0]], 2)
        reader["operations"][binding["composition"]] = lambda args, rows=reading["table"], cost=reading["cost"]: (rows[args[0]][args[1]], cost)
        if binding["identity"] is not None:
            reader["operations"][binding["identity"]] = lambda args, units=reading["units"]: (units[args[0]], 1)
    return reader, statistics


def _x_key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _x_encode_matching(images):
    _x_permutation(images, len(images))
    remaining = list(range(len(images)))
    digits = []
    for image in images:
        position = remaining.index(image)
        digits.append(position)
        del remaining[position]
    return {"op": "matching", "digits": digits}


def _x_encode_family(table, pointed=False):
    require(bool(table) and bool(table[0]), "operation family has an empty degree")
    degree = len(table[0])
    require(all(len(row) == degree for row in table), "operation rows have unequal lengths")
    if pointed:
        require(len(table) == degree, "diagonal insertion requires a square operation")
    children = []
    for row_index, row in enumerate(table):
        _x_permutation(row, degree)
        if pointed:
            require(row[row_index] == row_index, "operation does not fix its diagonal address")
            smaller = []
            for source, target in enumerate(row):
                if source != row_index:
                    smaller.append(target if target < row_index else target - 1)
            children.append({"op": "fix", "point": row_index, "child": _x_encode_matching(smaller)})
        else:
            children.append(_x_encode_matching(list(row)))
    return {"op": "family", "children": children}


def _x_encode_conjugation(table):
    degree = len(table)
    require(degree > 0 and all(len(row) == degree for row in table), "conjugation binding requires square translations")
    for row in table:
        _x_permutation(row, degree)
    require(len({tuple(row) for row in table}) == degree, "translation-to-matching map is not injective")
    saturation = {"op": "saturate", "children": [_x_encode_matching(list(row)) for row in table]}
    native = x_decode(saturation)["permutations"]
    require(len(native) == degree, "conjugation orbit has additional maps")
    lookup = {tuple(mapping): position for position, mapping in enumerate(native)}
    order = [lookup[tuple(row)] for row in table]
    term = {"op": "conjugate", "child": saturation, "order": order}
    exact(x_decode(term)["table"], table, "translation conjugation interpretation")
    return term


def _x_operation_terms(table, disabled):
    """Enumerate the declared grammar productions from finite row data."""
    leaves = []
    for transpose in (False, True):
        if transpose and "transpose" in disabled:
            continue
        rows = [list(column) for column in zip(*table)] if transpose else table
        generated = []
        if not ({"matching", "family"} & disabled):
            try:
                generated.append(_x_encode_family(rows))
            except CheckError:
                pass
            if "fix" not in disabled:
                try:
                    generated.append(_x_encode_family(rows, True))
                except CheckError:
                    pass
        if not ({"matching", "saturate", "conjugate"} & disabled):
            try:
                generated.append(_x_encode_conjugation(rows))
            except CheckError:
                pass
        for term in generated:
            leaves.append({"op": "transpose", "child": term} if transpose else term)
    leaves.sort(key=_x_key)
    result = list(leaves)
    if "overlay" not in disabled:
        for left_index, left in enumerate(leaves):
            left_laws = set(x_profile(left)["A"])
            for right in leaves[left_index + 1:]:
                right_laws = set(x_profile(right)["A"])
                if not left_laws <= right_laws and not right_laws <= left_laws:
                    term = {"op": "overlay", "children": [left, right]}
                    x_decode(term)
                    result.append(term)
    return sorted(result, key=_x_key)


def _x_encode_choices(source, target, table, units=None, erase=False, vertices=None):
    require(bool(source) and len(source) == len(target), "choice encoding has inconsistent arrow sets")
    vertex_count = max(source + target) + 1 if vertices is None else _x_nat(vertices, "choice vertex count", True)
    domain = {"op": "pullback", "child": {"op": "quiver", "vertices": vertex_count,
                                            "source": list(source), "target": list(target)}}
    if units is not None:
        domain = {"op": "mark_units", "child": domain, "arrows": list(units)}
    if erase:
        require(units is not None, "unit erasure lacks unit marks")
        domain = {"op": "erase_units", "child": domain}
    selections = []
    for first in range(len(source)):
        for second in range(len(source)):
            output = table[first][second]
            if target[first] != source[second]:
                require(output is None, "input stores a noncomposable product")
                continue
            if erase and (first == units[source[first]] or second == units[target[second]]):
                forced = second if first == units[source[first]] else first
                require(output == forced, "input violates syntactic unit insertion")
                continue
            choices = [arrow for arrow in range(len(source))
                       if source[arrow] == source[first] and target[arrow] == target[second]]
            require(output is not None and output in choices, "input product lacks the dependent endpoint type")
            selections.append(choices.index(output))
    term = {"op": "choose", "child": domain, "digits": selections}
    x_decode(term)
    return term


def _x_encode_regular(source, target, table, vertices=None):
    vertex_count = max(source + target) + 1 if vertices is None else _x_nat(vertices, "regular vertex count", True)
    incoming = [[arrow for arrow, endpoint in enumerate(target) if endpoint == vertex]
                for vertex in range(vertex_count)]
    require(all(incoming), "regular-function representation has an empty incoming fibre")
    local_indices = [{arrow: position for position, arrow in enumerate(fibre)} for fibre in incoming]
    maps = []
    for arrow in range(len(source)):
        images = []
        for preceding in incoming[source[arrow]]:
            composed = table[preceding][arrow]
            require(composed in local_indices[target[arrow]], "regular action leaves its target fibre")
            images.append(local_indices[target[arrow]][composed])
        maps.append({"source": source[arrow], "target": target[arrow], "values": images})
    closed = {"op": "closure", "child": {"op": "functions", "sizes": [len(fibre) for fibre in incoming],
                                            "generators": maps}}
    native = x_decode(closed)
    require(len(native["arrows"]) == len(maps), "regular closure changes the number of distinct arrows")
    lookup = {(arrow["source"], arrow["target"], tuple(arrow["values"])): position
              for position, arrow in enumerate(native["arrows"])}
    order = [lookup[(arrow["source"], arrow["target"], tuple(arrow["values"]))] for arrow in maps]
    term = {"op": "reindex", "child": closed, "order": order}
    exact(x_decode(term)["table"], table, "regular-function action faithfulness")
    return term


def x_expected_candidates(normalized, disabled=()):
    """Re-enumerate the disclosed search fragment; no synthesizer is called.

    The enclosing bundle checker validates the full disabled-name registry,
    including legacy expansion primitives. This function applies native gates.
    """
    require(type(disabled) in (list, tuple) and all(type(name) is str for name in disabled),
            "disabled combinators must be a string sequence")
    disabled = set(disabled)
    operations, sizes = normalized["operations"], normalized["sizes"]
    candidates, production_records = [], []

    def binary_rows(operation):
        stored = {tuple(row["args"]): row["value"] for row in operation["table"]}
        return [[stored.get((first, second)) for second in range(sizes[operation["inputs"][1]])]
                for first in range(sizes[operation["inputs"][0]])]

    for symbol, operation in enumerate(operations):
        if len(operation["inputs"]) != 2:
            continue
        rows = binary_rows(operation)
        if any(result is None for row in rows for result in row):
            continue
        binding = {"mode": "operation", "symbol": symbol}
        count = 0
        for term in _x_operation_terms(rows, disabled):
            value = x_decode(term)
            if value["inputs"] != [sizes[sort] for sort in operation["inputs"]] or value["output"] != sizes[operation["output"]]:
                continue
            homogeneous = operation["inputs"] == [operation["output"], operation["output"]]
            if not homogeneous and (_x_operators(term) & {"fix", "conjugate"}):
                continue
            exact(value["table"], rows, "independent operation production")
            candidates.append({"term": term, "binding": binding})
            count += 1
        production_records.append({"production": "operation_compositions", "symbol": symbol, "constructed": count})

    unary = []
    for symbol, operation in enumerate(operations):
        if len(operation["inputs"]) != 1:
            continue
        count = sizes[operation["inputs"][0]]
        stored = {tuple(row["args"]): row["value"] for row in operation["table"]}
        if len(stored) == count:
            unary.append((symbol, operation, [stored[(i,)] for i in range(count)]))

    for source_symbol, source_operation, source in unary:
        arrow_sort, vertex_sort = source_operation["inputs"][0], source_operation["output"]
        targets = [(symbol, values) for symbol, declaration, values in unary
                   if declaration["inputs"] == [arrow_sort] and declaration["output"] == vertex_sort]
        products = [(symbol, declaration) for symbol, declaration in enumerate(operations)
                    if declaration["inputs"] == [arrow_sort, arrow_sort] and declaration["output"] == arrow_sort]
        for target_symbol, target in targets:
            for composition_symbol, composition in products:
                rows = binary_rows(composition)
                try:
                    bare = _x_encode_choices(source, target, rows, vertices=sizes[vertex_sort])
                except CheckError:
                    continue
                if x_decode(bare)["vertices"] != sizes[vertex_sort]:
                    continue
                units = []
                for unit_symbol, declaration, values in unary:
                    if declaration["inputs"] == [vertex_sort] and declaration["output"] == arrow_sort:
                        if all(source[arrow] == vertex and target[arrow] == vertex for vertex, arrow in enumerate(values)):
                            units.append((unit_symbol, values))
                if not units:
                    units = [(None, None)]
                for unit_symbol, values in units:
                    role_symbols = [source_symbol, target_symbol, composition_symbol]
                    if unit_symbol is not None:
                        role_symbols.append(unit_symbol)
                    if len(set(role_symbols)) != len(role_symbols):
                        continue
                    binding = {"mode": "category", "objects": vertex_sort, "arrows": arrow_sort,
                               "source": source_symbol, "target": target_symbol,
                               "composition": composition_symbol, "identity": unit_symbol}
                    choices = []
                    if not ({"quiver", "pullback", "choose"} & disabled):
                        if unit_symbol is None:
                            choices.append(bare)
                        elif "mark_units" not in disabled:
                            choices.append(_x_encode_choices(source, target, rows, values, vertices=sizes[vertex_sort]))
                            if "erase_units" not in disabled:
                                try:
                                    choices.append(_x_encode_choices(source, target, rows, values, True, vertices=sizes[vertex_sort]))
                                except CheckError:
                                    pass
                    if not ({"functions", "closure", "reindex"} & disabled):
                        try:
                            regular = _x_encode_regular(source, target, rows, vertices=sizes[vertex_sort])
                            if unit_symbol is None or x_decode(regular)["units"] == values:
                                choices.append(regular)
                        except CheckError:
                            pass
                    candidates.extend({"term": term, "binding": binding} for term in choices)
                    production_records.append({"production": "category_compositions", "binding": binding,
                                               "constructed": len(choices)})
    indexed = {_x_key(candidate): candidate for candidate in candidates}
    return [indexed[key] for key in sorted(indexed)], sorted(production_records, key=_x_key)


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



"""Independent verifier for law-set and spatial selection; stdlib globals only."""


def x_selection(bundle):
    signatures = {}
    for old_scene in bundle["legacy"]["scenes"]:
        signatures[old_scene["id"]] = [dict(law=item["law"], scope=item["scope"])
                                      for item in old_scene["ledger"]["input_obligations"]
                                      if item["enforcement"] == "absorbed"]
    for new_scene in bundle["scenes"]:
        binding = new_scene["binding"]
        if binding["mode"] == "operation":
            scope = {"operation": binding["symbol"]}
        else:
            scope = {name: binding[name] for name in ("composition", "source", "target", "identity")}
        signatures[new_scene["id"]] = [dict(law=item["law"], scope=scope)
                                      for item in new_scene["ledger"]["entries"] if item["status"] == "A"]
    for scene_id in signatures:
        signatures[scene_id].sort(key=lambda item: json.dumps(item, sort_keys=True))
    signature_sets = {key: frozenset(json.dumps(item, sort_keys=True) for item in values)
                      for key, values in signatures.items()}
    quality = {q["scene"]: q for q in bundle["quality"]}
    result, selected = [], set()
    for comp in bundle["comparisons"]:
        task_index = comp["task"]
        candidates = [v for v in comp["joint"]["vectors"]
                      if quality[v["scene"]]["qualifies"] and
                      quality[v["scene"]]["tasks"][task_index]["unsupported"] is False]
        law_rel, both_rel = [], []
        for a, b in itertools.product(candidates, repeat=2):
            first, second = a["scene"], b["scene"]
            if first == second:
                continue
            before, after = signature_sets[first], signature_sets[second]
            if after < before:
                law_rel.append([first, second])
            if not after <= before:
                continue
            def numeric(v):
                return tuple(Fraction(*x) if type(x) is list else Fraction(x) for x in v)
            ca, cb = numeric(a["costs"]), numeric(b["costs"])
            ga, gb = numeric(a["benefits"]), numeric(b["benefits"])
            if not any(x > y for x, y in zip(ca, cb)) and not any(x < y for x, y in zip(ga, gb)):
                if before != after or ca != cb or ga != gb:
                    both_rel.append([first, second])
        law_front = [v["scene"] for v in candidates if all(v["scene"] != b for a, b in law_rel)]
        both_front = [v["scene"] for v in candidates if all(v["scene"] != b for a, b in both_rel)]
        selected.update(both_front)
        result.append({"task": task_index, "law_frontier": law_front,
                       "absorption_spatial_frontier": both_front, "law_dominance": law_rel,
                       "absorption_spatial_dominance": both_rel,
                       "features": [{"scene": v["scene"], "absorbed": signatures[v["scene"]]} for v in candidates]})
    return {"model": "set-inclusion-and-unweighted-spatial-pareto", "tasks": result,
            "selected_scene_ids": sorted(selected)}


"""Final entry point appended to the two independent verification kernels."""

Q59_COMBINATORS = (
    "matching", "fix", "family", "transpose", "saturate", "conjugate", "quiver",
    "pullback", "mark_units", "erase_units", "choose", "functions", "closure", "reindex", "overlay",
    "cells", "unordered", "tensor", "transport", "partition", "fibre", "ranked_edges", "reach",
    "distinct_masks", "inclusion", "upper", "preimage", "mirror", "bit_injection", "hamming",
    "equal_value", "diagnostic",
)


def _q59_operators(value):
    result = set()
    if type(value) is dict:
        if "op" in value:
            result.add(value["op"])
        for child in value.values():
            result.update(_q59_operators(child))
    elif type(value) is list:
        for child in value:
            result.update(_q59_operators(child))
    return result


def check_q59(raw, bundle):
    keys(bundle, ("version", "legacy", "expansions", "expansion_ledgers", "compatibility_active",
                  "scenes", "search", "quality", "comparisons", "selection"), "Q59 bundle")
    exact(bundle["version"], "Q59-1", "bundle version")
    legacy = bundle["legacy"]
    check(raw, legacy)
    normalized, tasks = legacy["normalized"], legacy["tasks"]
    x_check_expansions(normalized, legacy["scenes"], bundle["expansions"])
    x_check_expansion_ledgers(legacy["scenes"], bundle["expansion_ledgers"])
    search = bundle["search"]
    keys(search, ("disabled", "productions", "fragment"), "search certificate")
    disabled = sequence(search["disabled"], "disabled combinators")
    require(all(type(x) is str and x in Q59_COMBINATORS for x in disabled), "undeclared disabled combinator")
    exact(disabled, sorted(set(disabled)), "ablation set")
    exact(search["fragment"], "matching families and endpoints; closure depth fixed by explicit productions", "search fragment")
    active = [i for i, term in enumerate(bundle["expansions"]) if not (_q59_operators(term) & set(disabled))]
    exact(bundle["compatibility_active"], active, "active expanded compatibility terms")
    expected, attempts = x_expected_candidates(normalized, disabled)
    exact(search["productions"], attempts, "complete structural production log")
    scenes = sequence(bundle["scenes"], "new scenes")
    require(len(scenes) == len(expected), "incomplete or extra native composition roster")
    exact([scene.get("id") for scene in scenes], list(range(len(legacy["scenes"]), len(legacy["scenes"]) + len(scenes))), "new scene indices")
    exact([{k: scene.get(k) for k in ("term", "binding")} for scene in scenes], expected, "canonical native composition roster")
    quality = [legacy["quality"][i] for i in active]
    truths = evaluate_tasks(normalized, tasks, _raw_reader(normalized, legacy["structural"]))
    native_A, native_E = 0, 0
    for scene in scenes:
        reader, statistics = x_check_bound(normalized, scene)
        measured = quality_for_scene(normalized, tasks, scene, reader, statistics)
        for answer, truth in zip(measured["tasks"], truths):
            if not answer["unsupported"]:
                exact(answer["answers"], truth["answers"], "native geometric task answers")
        quality.append(measured)
        native_A += sum(entry["status"] == "A" for entry in scene["ledger"]["entries"])
        native_E += sum(entry["status"] == "E" for entry in scene["ledger"]["entries"])
    exact(bundle["quality"], quality, "Q59 exact task and spatial measurements")
    exact(bundle["comparisons"], compare_quality(quality, len(tasks)), "Q59 unweighted Pareto fronts")
    exact(bundle["selection"], x_selection(bundle), "law-inclusion and spatial selection")
    compatibility_A = sum(e["status"] == "A" for ledger in bundle["expansion_ledgers"] for e in ledger["entries"])
    compatibility_E = sum(e["status"] == "E" for ledger in bundle["expansion_ledgers"] for e in ledger["entries"])
    return {"accepted": True, "expanded_compatibility_scenes": len(legacy["scenes"]),
            "active_compatibility_scenes": len(active), "native_composed_scenes": len(scenes),
            "native_A": native_A, "native_E_with_countercodes": native_E,
            "compatibility_A": compatibility_A, "compatibility_E_with_countercodes": compatibility_E,
            "tasks": len(tasks), "native_supported_assignments": sum(t["cases"] for q in quality[len(active):]
                                                                       for t in q["tasks"] if not t["unsupported"])}


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) != 2:
        print("usage: python3 -I checker.py INPUT.json BUNDLE.json", file=sys.stderr)
        return 2
    try:
        raw = json.loads(Path(arguments[0]).read_text(encoding="utf-8"))
        bundle = json.loads(Path(arguments[1]).read_text(encoding="utf-8"))
        result = check_q59(raw, bundle)
    except (ValueError, KeyError, IndexError, TypeError, StopIteration, OSError, OverflowError) as error:
        print(json.dumps({"accepted": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
