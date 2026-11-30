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


if __name__ == "__main__":
    raise SystemExit(main())
