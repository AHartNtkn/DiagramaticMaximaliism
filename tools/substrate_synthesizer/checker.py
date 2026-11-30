#!/usr/bin/env python3
"""Isolated Q55 certificate checker.

This program deliberately imports no Q55 module.  It derives finite-table
semantics, structural results, scene readings and quality costs independently.
Its only dependencies are the Python standard library.
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from collections import deque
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
    "model": "finite-probes-v1", "arithmetic": "free", "cache": False,
    "short_circuit": False, "table_cell": 1, "edge_slot": 1,
    "coordinate_bit": 1, "operation_factor_read": "arity+3",
    "concept_incidence_read": "2+c*(c-1)/2", "graph_distance_read": "n*(n-1)/2",
    "cut_distance_read": "2*d", "distance_cell": 1,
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
    return {"algebras": algebras, "incidences": incidences, "graphs": graphs}


def _address(value):
    sequence(value, "geometry address")
    require(value and all(type(item) in (str, int) for item in value), "invalid geometry address")
    return tuple(value)


def _cross(first, second, third):
    return ((second[0] - first[0]) * (third[1] - first[1])
            - (second[1] - first[1]) * (third[0] - first[0]))


def _proper_intersection(a, b, c, d):
    return _cross(a, b, c) * _cross(a, b, d) < 0 and _cross(c, d, a) * _cross(c, d, b) < 0


def _geometry(geometry):
    keys(geometry, ("nodes", "edges", "cells"), "geometry")
    nodes, cells = {}, {}
    for label, destination in (("nodes", nodes), ("cells", cells)):
        for record in sequence(geometry[label], "geometry " + label):
            required = ("key", "x", "y", "value") if label == "cells" else ("key", "x", "y")
            keys(record, required, "geometry " + label[:-1])
            address = _address(record["key"])
            require(address not in destination, "repeated semantic geometry address")
            require(integer(record["x"]) and integer(record["y"]), "geometry coordinates must be integers")
            destination[address] = record
    require(not set(nodes) & set(cells), "a semantic address labels both a node and a cell")
    edges = []
    for edge in sequence(geometry["edges"], "geometry edges"):
        keys(edge, ("a", "b"), "geometry edge")
        first, second = _address(edge["a"]), _address(edge["b"])
        require(first in nodes and second in nodes and first != second, "edge must join distinct declared nodes")
        edges.append((first, second))
    require(len(set(edges)) == len(edges), "duplicate edge")
    locations = {key: (record["x"], record["y"]) for key, record in nodes.items()}
    positions = list(locations.values()) + [(record["x"], record["y"]) for record in cells.values()]
    coincidences = sum(a == b for a, b in itertools.combinations(positions, 2))
    require(coincidences == 0, "distinct nodes/cells must have distinct centers")
    crossings = 0
    for (a, b), (c, d) in itertools.combinations(edges, 2):
        if not {a, b} & {c, d} and _proper_intersection(locations[a], locations[b], locations[c], locations[d]):
            crossings += 1
    incidents = 0
    for vertex, point in locations.items():
        for first, second in edges:
            if vertex in (first, second):
                continue
            a, b = locations[first], locations[second]
            if (_cross(a, b, point) == 0 and min(a[0], b[0]) <= point[0] <= max(a[0], b[0])
                    and min(a[1], b[1]) <= point[1] <= max(a[1], b[1])):
                incidents += 1
    statistics = {"marks": len(nodes) + len(cells) + len(edges), "cells": len(cells),
                  "crossings": crossings, "node_edge_incidents": incidents,
                  "coincidences": coincidences, "layout_minimum": None}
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


def validate_scene(normalized, structural, scene):
    """Verify primitive semantics, then build readers from verified primitives."""
    keys(scene, ("id", "substrate", "focus", "data", "geometry"), "scene")
    require(integer(scene["id"]) and scene["id"] >= 0, "scene ID must be a nonnegative integer")
    kind = scene["substrate"]
    require(type(kind) is str, "substrate must be a string")
    data = scene["data"]
    require(type(data) is dict, "scene data must be a record")
    nodes, cells, edges, statistics = _geometry(scene["geometry"])
    expected_nodes, expected_cells, expected_edges = {}, {}, []
    reader = {"operations": {}, "relations": {}, "distances": {}}
    operations = normalized["operations"]
    relations = normalized["relations"]
    algebra_kinds = {"operation_table", "product_grid", "quotient_fibres"}
    incidence_kinds = {"incidence_matrix", "bipartite", "concept_hasse"}
    graph_kinds = {"node_link", "cut_panel", "distance_panel"}
    if kind in algebra_kinds:
        if kind == "operation_table":
            require(integer(data.get("sort")), "operation table requires a sort index")
            matches = [(i, a) for i, a in enumerate(structural["algebras"]) if a["sort"] == data["sort"]]
            require(len(matches) == 1, "operation table has no discovered algebra")
            algebra_index, algebra = matches[0]
        else:
            algebra_index = data.get("algebra")
            algebra = _lookup_index(structural["algebras"], algebra_index, "algebra")
        sort, operation_indices = algebra["sort"], algebra["operations"]
        size = normalized["sizes"][sort]
        focus = {"sorts": [sort], "relations": [], "operations": operation_indices}
        if kind == "operation_table":
            expected_data = {"sort": sort, "operations": operation_indices,
                             "tables": [operations[index]["table"] for index in operation_indices]}
            for index in operation_indices:
                table = _table(operations[index])
                for arguments in _product_domains([size] * len(operations[index]["inputs"])):
                    expected_cells[("op", index) + arguments] = table.get(arguments)
                reader["operations"][index] = (lambda arguments, i=index: (cells[("op", i) + tuple(arguments)]["value"], 1))
            route = (kind, algebra_index)
        elif kind == "product_grid":
            product_index = data.get("product")
            product = _lookup_index(algebra["products"], product_index, "product")
            factors = [algebra["congruences"][product["left"]], algebra["congruences"][product["right"]]]
            expected_data = {"algebra": algebra_index, "product": product_index,
                             "coordinates": product["coordinates"], "factors": factors}
            for x, (first, second) in enumerate(product["coordinates"]):
                expected_nodes[("element", sort, x)] = (120 + 70 * first, 100 + 70 * second)
            for factor, congruence in enumerate(factors):
                expected_cells.update(_quotient_cells(("factor", factor), congruence["quotients"], len(congruence["blocks"])))
            coordinates = [(int((nodes[("element", sort, x)]["x"] - 120) // 70),
                            int((nodes[("element", sort, x)]["y"] - 100) // 70)) for x in range(size)]
            inverse = {pair: x for x, pair in enumerate(coordinates)}

            def product_read(arguments, index):
                factor_arguments = [tuple(coordinates[x][factor] for x in arguments) for factor in (0, 1)]
                values = [cells[("factor", factor, index) + factor_arguments[factor]]["value"] for factor in (0, 1)]
                value = None if None in values else inverse[tuple(values)]
                return value, len(arguments) + 3

            for index in operation_indices:
                reader["operations"][index] = lambda arguments, i=index: product_read(arguments, i)
            route = (kind, algebra_index, product_index)
        else:
            congruence_index = data.get("congruence")
            congruence = _lookup_index(algebra["congruences"], congruence_index, "congruence")
            require(1 < len(congruence["blocks"]) < size, "quotient view requires a proper nontrivial congruence")
            expected_data = {"algebra": algebra_index, "congruence": congruence_index,
                             "map": congruence["map"], "quotients": congruence["quotients"],
                             "lifts": [operations[index]["table"] for index in operation_indices]}
            for x in range(size):
                expected_nodes[("element", sort, x)] = None
                expected_edges.append((("class", congruence["map"][x]), ("element", sort, x)))
            for block in range(len(congruence["blocks"])):
                expected_nodes[("class", block)] = None
            for index in operation_indices:
                for entry in operations[index]["table"]:
                    address = ("application", index) + tuple(entry["args"])
                    expected_nodes[address] = None
                    expected_edges.append((address, ("element", sort, entry["value"])))
            expected_cells = _quotient_cells(("quotient",), congruence["quotients"], len(congruence["blocks"]))
            class_map = {b[2]: a[1] for a, b in edges if a[0] == "class" and b[0] == "element"}
            applications = {a: b[2] for a, b in edges if a[0] == "application" and b[0] == "element"}

            def quotient_read(arguments, index):
                projected = tuple(class_map[x] for x in arguments)
                quotient_value = cells[("quotient", index) + projected]["value"]
                result = applications.get(("application", index) + tuple(arguments))
                if result is not None:
                    require(class_map[result] == quotient_value, "lift disagrees with quotient observation")
                return result, len(arguments) + 3

            for index in operation_indices:
                reader["operations"][index] = lambda arguments, i=index: quotient_read(arguments, i)
            route = (kind, algebra_index, congruence_index)
    elif kind in incidence_kinds | graph_kinds:
        relation_index = data.get("relation")
        relation = _lookup_index(relations, relation_index, "relation")
        require(len(relation["sorts"]) == 2, "relation scene requires a binary relation")
        rows, columns = (normalized["sizes"][sort] for sort in relation["sorts"])
        focus = {"sorts": sorted(set(relation["sorts"])), "relations": [relation_index], "operations": []}
        route = (kind, relation_index)
        if kind in incidence_kinds:
            incidence = next(item for item in structural["incidences"] if item["relation"] == relation_index)
            require(not any(item["relation"] == relation_index for item in structural["graphs"]),
                    "eligible graph must use the graph substrate route")
            if kind in {"incidence_matrix", "bipartite"}:
                expected_data = {"relation": relation_index, "rows": rows, "columns": columns,
                                 "tuples": relation["tuples"]}
                incidence_pairs = set(map(tuple, relation["tuples"]))
                if kind == "incidence_matrix":
                    expected_cells = {("relation", relation_index, p, q): (p, q) in incidence_pairs
                                      for p in range(rows) for q in range(columns)}
                    reader["relations"][relation_index] = (lambda arguments: (cells[("relation", relation_index) + tuple(arguments)]["value"], 1))
                else:
                    for label, count, x in (("row", rows, 80), ("column", columns, 360)):
                        ranks = set()
                        for index in range(count):
                            address = (label, index)
                            expected_nodes[address] = None
                            require(address in nodes, "bipartite node is missing")
                            node = nodes[address]
                            rank, remainder = divmod(node["y"] - 60, 35)
                            require(node["x"] == x and remainder == 0 and 0 <= rank < count,
                                    "bipartite node lies outside the declared layer order")
                            ranks.add(rank)
                        require(len(ranks) == count, "bipartite layer order is not a permutation")
                    expected_edges = [(("row", p), ("column", q)) for p, q in relation["tuples"]]
                    observed_pairs = {(a[1], b[1]) for a, b in edges}
                    reader["relations"][relation_index] = lambda arguments: (tuple(arguments) in observed_pairs, 1)
                    statistics["layout_minimum"] = _layer_minimum(rows, columns, sorted(observed_pairs))
                    require(statistics["crossings"] == statistics["layout_minimum"], "bipartite layout is not crossing-minimal in the declared order class")
            else:
                concepts, covers = incidence["concepts"], incidence["covers"]
                extent_index = {tuple(concept["extent"]): index for index, concept in enumerate(concepts)}
                point_anchors = []
                for point in range(rows):
                    intent = set(incidence["object_intents"][point])
                    extent = tuple(p for p in range(rows) if intent <= set(incidence["object_intents"][p]))
                    point_anchors.append(extent_index[extent])
                column_anchors = [extent_index[tuple(extent)] for extent in incidence["attribute_extents"]]
                expected_data = {"relation": relation_index, "concepts": concepts, "covers": covers,
                                 "point_anchor": point_anchors, "column_anchor": column_anchors}
                expected_nodes = {("concept", index): None for index in range(len(concepts))}
                expected_edges = [(("concept", first), ("concept", second)) for first, second in covers]
                expected_cells = {("point_anchor", p): anchor for p, anchor in enumerate(point_anchors)}
                expected_cells.update({("column_anchor", q): anchor for q, anchor in enumerate(column_anchors)})
                adjacency = {i: set() for i in range(len(concepts))}
                for first, second in edges:
                    adjacency[first[1]].add(second[1])

                def concept_read(arguments):
                    source = cells[("point_anchor", arguments[0])]["value"]
                    target = cells[("column_anchor", arguments[1])]["value"]
                    visited, pending = {source}, [source]
                    for vertex in pending:
                        for successor in adjacency[vertex]:
                            if successor not in visited:
                                visited.add(successor)
                                pending.append(successor)
                    return target in visited, 2 + len(concepts) * (len(concepts) - 1) // 2

                reader["relations"][relation_index] = concept_read
        else:
            matches = [item for item in structural["graphs"] if item["relation"] == relation_index]
            require(len(matches) == 1, "graph scene requires an eligible detected graph")
            graph = matches[0]
            if kind == "node_link":
                expected_data = {"relation": relation_index, "vertices": rows,
                                 "edges": graph["edges"], "distances": graph["distances"]}
                ranks = set()
                for vertex in range(rows):
                    address = ("vertex", vertex)
                    expected_nodes[address] = None
                    require(address in nodes, "graph vertex is missing")
                    node = nodes[address]
                    rank, remainder = divmod(node["x"] - 60, 45)
                    require(remainder == 0 and 0 <= rank < rows and node["y"] == 60 + 6 * rank * rank,
                            "node-link vertex lies outside the declared parabola order")
                    ranks.add(rank)
                require(len(ranks) == rows, "node-link order is not a permutation")
                expected_edges = [(("vertex", first), ("vertex", second)) for first, second in graph["edges"]]
                observed_pairs = {(a[1], b[1]) for a, b in edges}
                observed_distances = _binary_distances(rows, observed_pairs)
                reader["relations"][relation_index] = lambda arguments: (tuple(sorted(arguments)) in observed_pairs, 1)
                reader["distances"][relation_index] = lambda arguments: (observed_distances[arguments[0]][arguments[1]], rows * (rows - 1) // 2)
                statistics["layout_minimum"] = _convex_minimum(rows, sorted(observed_pairs))
                require(statistics["crossings"] == statistics["layout_minimum"], "node-link layout is not crossing-minimal in the declared order class")
            elif kind == "cut_panel":
                require(graph["obstruction"] is None, "cut panel requires exact cut coordinates")
                expected_data = {"relation": relation_index, "coordinates": graph["coordinates"], "cuts": graph["cuts"]}
                dimensions = len(graph["cuts"])
                expected_cells = {("bit", vertex, dimension): graph["coordinates"][vertex][dimension]
                                  for vertex in range(rows) for dimension in range(dimensions)}

                def cut_read(arguments):
                    distance = sum(cells[("bit", arguments[0], k)]["value"] != cells[("bit", arguments[1], k)]["value"]
                                   for k in range(dimensions))
                    return distance, 2 * dimensions

                reader["distances"][relation_index] = cut_read
                reader["relations"][relation_index] = lambda arguments: (cut_read(arguments)[0] == 1, 2 * dimensions)
            else:
                require(graph["obstruction"] is not None, "distance panel is reserved for certified obstructions")
                expected_data = {"relation": relation_index, "distances": graph["distances"]}
                expected_cells = {("distance", first, second): graph["distances"][first][second]
                                  for first in range(rows) for second in range(rows)}
                reader["distances"][relation_index] = lambda arguments: (cells[("distance",) + tuple(arguments)]["value"], 1)
                reader["relations"][relation_index] = lambda arguments: (cells[("distance",) + tuple(arguments)]["value"] == 1, 1)
    else:
        raise CheckError("unknown substrate: " + kind)
    exact(data, expected_data, "scene mathematical data")
    exact(scene["focus"], focus, "scene focus")
    _check_marks(nodes, cells, edges, expected_nodes, expected_cells, expected_edges)
    grid_prefixes = {
        "operation_table": 2, "product_grid": 3, "quotient_fibres": 2,
        "incidence_matrix": 2, "distance_panel": 1, "cut_panel": 1,
    }
    if kind in grid_prefixes:
        _grid(cells, grid_prefixes[kind])
    if kind == "concept_hasse":
        for lower, upper in edges:
            require(nodes[lower]["y"] > nodes[upper]["y"],
                    "concept cover must rise from lower extent to upper extent")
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
            result.append({"task": index, "answers": None, "costs": None, "cases": cases, "unsupported": True})
            continue
        answers, costs = [], []
        for assignment in itertools.product(*domains):
            environment = {variable["id"]: value for variable, value in zip(task["variables"], assignment)}
            answer, cost = _evaluate(task["expression"], environment, reader, normalized)
            answers.append(answer)
            costs.append(cost)
        result.append({"task": index, "answers": answers, "costs": costs, "cases": cases, "unsupported": False})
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
    for index, algebra in enumerate(structural["algebras"]):
        routes.append(("operation_table", index))
        routes.extend(("product_grid", index, p) for p in range(len(algebra["products"])))
        routes.extend(("quotient_fibres", index, c) for c, congruence in enumerate(algebra["congruences"])
                      if 1 < len(congruence["blocks"]) < normalized["sizes"][algebra["sort"]])
    eligible_graphs = {item["relation"] for item in structural["graphs"]}
    for incidence in structural["incidences"]:
        if incidence["relation"] not in eligible_graphs:
            routes.extend((kind, incidence["relation"]) for kind in ("incidence_matrix", "bipartite", "concept_hasse"))
    for graph in structural["graphs"]:
        routes.append(("node_link", graph["relation"]))
        routes.append(("cut_panel" if graph["obstruction"] is None else "distance_panel", graph["relation"]))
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
    return {"scene": scene["id"], "loss": {"collapsed_pairs": 0, "omitted_entries": omitted_entries},
            **statistics, "tasks": evaluate_tasks(normalized, tasks, reader)}


def compare_quality(quality, task_count):
    result = []
    for task_index in range(task_count):
        vectors = []
        for scene in quality:
            task = scene["tasks"][task_index]
            vector = [scene["loss"]["collapsed_pairs"], scene["loss"]["omitted_entries"],
                      task["cases"] if task["unsupported"] else 0,
                      0 if task["unsupported"] else sum(task["costs"]), scene["marks"],
                      scene["crossings"], scene["node_edge_incidents"], scene["coincidences"]]
            vectors.append({"scene": scene["scene"], "costs": vector})
        dominance, all_strict = [], []
        for left in vectors:
            for right in vectors:
                if left["scene"] == right["scene"]:
                    continue
                if all(a <= b for a, b in zip(left["costs"], right["costs"])) and any(a < b for a, b in zip(left["costs"], right["costs"])):
                    dominance.append([left["scene"], right["scene"]])
                if all(a < b for a, b in zip(left["costs"], right["costs"])):
                    all_strict.append([left["scene"], right["scene"]])
        dominated = {right for _, right in dominance}
        result.append({"task": task_index,
                       "frontier": [entry["scene"] for entry in vectors if entry["scene"] not in dominated],
                       "dominance": dominance, "all_strict": all_strict, "vectors": vectors})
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
    require(len(routes) == len(required) and set(routes) == set(required),
            "generated substrate repertoire omits or repeats a required structural route")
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
