"""Exhaustive structural discovery from normalized finite tables.

``discover`` accepts the integer-indexed schema documented by the public
synthesizer.  It neither reads identifiers nor infers a theory from identifiers.
Its three authored analyses are strong operation congruences and exact binary
products; Galois closures of binary incidences and row inclusion; and distance
cuts of nonempty connected undirected simple graphs.

Algebra analysis is deliberately restricted to sorts of at most eight elements.
Only a sort's nonempty set of closed homogeneous operations is analyzed.  A
congruence for a partial operation requires its domain to be a union of input
block fibers, in addition to equality of output classes.  This is the strong,
definedness-preserving convention, not a convention that ignores undefined
inputs.  Other operations remain available to the caller but do not enter that
sort's algebra analysis.

The input is already normalized and validated by the caller: sorts are nonempty,
all indices are in range, and operation input tuples have unique values.  Every
output uses JSON-compatible values and deterministic finite enumeration.
"""

from collections import deque
from itertools import combinations
from math import prod


MAX_ALGEBRA_SIZE = 8


def _restricted_growth_maps(n):
    """Yield every set partition once, in lexicographic label-tuple order."""
    labels = [0] * n

    def extend(position, maximum):
        if position == n:
            yield tuple(labels)
            return
        for label in range(maximum + 2):
            labels[position] = label
            yield from extend(position + 1, max(maximum, label))

    yield from extend(1, 0)


def _blocks(labels):
    result = [[] for _ in range(max(labels) + 1)]
    for element, label in enumerate(labels):
        result[label].append(element)
    return result


def _quotient_operation(operation_index, operation, rows, labels, blocks):
    """Return a strong quotient, or None with a failed fiber obligation.

    Counting the defined tuples in each observed fiber checks definedness
    without enumerating undefined input tuples.  A fiber has the product of its
    input block sizes; fibers not observed have zero defined tuples.
    """
    quotient_values = {}
    fiber_counts = {}
    for args, value in rows.items():
        quotient_args = tuple(labels[element] for element in args)
        quotient_value = labels[value]
        if quotient_args in quotient_values and quotient_values[quotient_args] != quotient_value:
            return None
        quotient_values[quotient_args] = quotient_value
        fiber_counts[quotient_args] = fiber_counts.get(quotient_args, 0) + 1
    for quotient_args, count in fiber_counts.items():
        if count != prod(len(blocks[label]) for label in quotient_args):
            return None
    return {
        "operation": operation_index,
        "inputs": len(operation["inputs"]),
        "table": [
            {"args": list(args), "value": quotient_values[args]}
            for args in sorted(quotient_values)
        ],
    }


def _exact_product(left, right, operation_rows, n):
    """Check the coordinate bijection and equality of complete partial graphs."""
    left_count, right_count = len(left["blocks"]), len(right["blocks"])
    if not (1 < left_count < n and 1 < right_count < n and left_count * right_count == n):
        return None
    coordinates = [(left["map"][element], right["map"][element]) for element in range(n)]
    inverse = {coordinate: element for element, coordinate in enumerate(coordinates)}
    if len(inverse) != n:
        return None

    for left_quotient, right_quotient in zip(left["quotients"], right["quotients"]):
        reconstructed = {}
        for left_row in left_quotient["table"]:
            for right_row in right_quotient["table"]:
                args = tuple(inverse[(a, b)] for a, b in zip(left_row["args"], right_row["args"]))
                value = inverse[(left_row["value"], right_row["value"])]
                reconstructed[args] = value
        if reconstructed != operation_rows[left_quotient["operation"]]:
            return None
    return [list(coordinate) for coordinate in coordinates]


def _algebra(sort, n, operation_indices, operations):
    if n > MAX_ALGEBRA_SIZE:
        raise ValueError(
            "Exhaustive operational congruences require at most "
            f"{MAX_ALGEBRA_SIZE} elements per analyzed sort; sort {sort} has {n}."
        )
    operation_rows = {
        index: {tuple(row["args"]): row["value"] for row in operations[index]["table"]}
        for index in operation_indices
    }
    congruences = []
    partitions_examined = 0
    for labels in _restricted_growth_maps(n):
        partitions_examined += 1
        blocks = _blocks(labels)
        quotients = []
        for index in operation_indices:
            quotient = _quotient_operation(index, operations[index], operation_rows[index], labels, blocks)
            if quotient is None:
                break
            quotients.append(quotient)
        else:
            congruences.append({"blocks": blocks, "map": list(labels), "quotients": quotients})

    products = []
    for left, right in combinations(range(len(congruences)), 2):
        coordinates = _exact_product(congruences[left], congruences[right], operation_rows, n)
        if coordinates is not None:
            products.append({"left": left, "right": right, "coordinates": coordinates})
    return {
        "sort": sort,
        "operations": list(operation_indices),
        "partitions_examined": partitions_examined,
        "congruences": congruences,
        "products": products,
    }


def _inclusion_covers(sets):
    """Directed Hasse edges for distinct sets ordered by strict inclusion."""
    return [
        [lower, upper]
        for lower, lower_set in enumerate(sets)
        for upper, upper_set in enumerate(sets)
        if lower_set < upper_set
        and not any(lower_set < middle < upper_set for middle in sets)
    ]


def _topology_obstruction(extents, n):
    family = {frozenset(extent) for extent in extents}
    if frozenset() not in family:
        return {"type": "missing_empty", "required": []}
    full = frozenset(range(n))
    if full not in family:
        return {"type": "missing_full", "required": list(range(n))}
    ordered = sorted(family, key=lambda extent: (len(extent), tuple(sorted(extent))))
    for kind in ("union_not_closed", "intersection_not_closed"):
        for left, right in combinations(ordered, 2):
            result = left | right if kind == "union_not_closed" else left & right
            if result not in family:
                return {
                    "type": kind,
                    "left": sorted(left),
                    "right": sorted(right),
                    "result": sorted(result),
                }
    return None


def _incidence(relation_index, relation, sizes):
    n, m = (sizes[sort] for sort in relation["sorts"])
    rows = [set() for _ in range(n)]
    columns = [set() for _ in range(m)]
    for point, attribute in relation["tuples"]:
        rows[point].add(attribute)
        columns[attribute].add(point)

    concept_pairs = set()
    for mask in range(1 << n):
        intent = set(range(m))
        for point in range(n):
            if mask & (1 << point):
                intent.intersection_update(rows[point])
        extent = tuple(point for point in range(n) if intent <= rows[point])
        concept_pairs.add((extent, tuple(sorted(intent))))
    ordered_concepts = sorted(concept_pairs, key=lambda pair: (len(pair[0]), pair[0], pair[1]))
    concepts = [{"extent": list(extent), "intent": list(intent)} for extent, intent in ordered_concepts]
    covers = _inclusion_covers([frozenset(extent) for extent, _ in ordered_concepts])

    preorder = [[point, other] for point in range(n) for other in range(n) if rows[point] <= rows[other]]
    row_class = {}
    point_classes = []
    class_intents = []
    for point, intent in enumerate(rows):
        key = frozenset(intent)
        if key not in row_class:
            row_class[key] = len(point_classes)
            point_classes.append([])
            class_intents.append(key)
        point_classes[row_class[key]].append(point)
    point_covers = _inclusion_covers(class_intents)
    attribute_extents = [sorted(extent) for extent in columns]
    obstruction = _topology_obstruction(attribute_extents, n)
    return {
        "relation": relation_index,
        "attribute_extents": attribute_extents,
        "object_intents": [sorted(intent) for intent in rows],
        "concepts": concepts,
        "covers": covers,
        "preorder": preorder,
        "point_classes": point_classes,
        "point_covers": point_covers,
        "topology": obstruction is None,
        "topology_obstruction": obstruction,
    }


def _bfs(adjacency, source):
    distances = [-1] * len(adjacency)
    distances[source] = 0
    pending = deque([source])
    while pending:
        point = pending.popleft()
        for neighbor in adjacency[point]:
            if distances[neighbor] == -1:
                distances[neighbor] = distances[point] + 1
                pending.append(neighbor)
    return distances


def _graph(relation_index, relation, sizes):
    if relation["sorts"][0] != relation["sorts"][1]:
        return None
    n = sizes[relation["sorts"][0]]
    pairs = {tuple(pair) for pair in relation["tuples"]}
    if not pairs or any(a == b or (b, a) not in pairs for a, b in pairs):
        return None
    edges = sorted((a, b) for a, b in pairs if a < b)
    adjacency = [set() for _ in range(n)]
    for a, b in edges:
        adjacency[a].add(b)
        adjacency[b].add(a)
    first_distances = _bfs(adjacency, 0)
    if -1 in first_distances:
        return None
    distances = [first_distances] + [_bfs(adjacency, point) for point in range(1, n)]
    output = {
        "relation": relation_index,
        "edges": [list(edge) for edge in edges],
        "distances": distances,
        "cuts": [],
        "coordinates": [[] for _ in range(n)],
        "obstruction": None,
    }
    cuts = set()
    for a, b in edges:
        left = []
        right = []
        for point in range(n):
            distance_a, distance_b = distances[point][a], distances[point][b]
            if distance_a == distance_b:
                output["obstruction"] = {
                    "type": "tie",
                    "edge": [a, b],
                    "vertex": point,
                    "distances": [distance_a, distance_b],
                }
                return output
            (left if distance_a < distance_b else right).append(point)
        cuts.add(min(tuple(left), tuple(right)))
    ordered_cuts = sorted(cuts)
    cut_sets = [frozenset(cut) for cut in ordered_cuts]
    coordinates = [[int(point not in cut) for cut in cut_sets] for point in range(n)]
    output["cuts"] = [list(cut) for cut in ordered_cuts]
    output["coordinates"] = coordinates
    for a, b in combinations(range(n), 2):
        hamming = sum(left != right for left, right in zip(coordinates[a], coordinates[b]))
        if distances[a][b] != hamming:
            output["obstruction"] = {
                "type": "distance_mismatch",
                "pair": [a, b],
                "graph_distance": distances[a][b],
                "hamming_distance": hamming,
            }
            break
    return output


def discover(structure):
    """Return every applicable analysis of the normalized finite structure.

    Output keys are ``algebras``, ``incidences``, and ``graphs``.  Their records
    follow original sort/relation order.  Incidence analysis applies to every
    binary relation, including a binary relation also analyzed as a graph.
    Empty, asymmetric, reflexive, heterogeneous, and disconnected relations do
    not receive a graph record.  This ineligibility does not affect FCA routing.
    """
    sizes = structure["sizes"]
    operations = structure["operations"]
    relations = structure["relations"]
    algebras = []
    for sort, n in enumerate(sizes):
        operation_indices = [
            index for index, operation in enumerate(operations)
            if operation["output"] == sort and all(input_sort == sort for input_sort in operation["inputs"])
        ]
        if operation_indices:
            algebras.append(_algebra(sort, n, operation_indices, operations))
    incidences = []
    graphs = []
    for relation_index, relation in enumerate(relations):
        if len(relation["sorts"]) == 2:
            incidences.append(_incidence(relation_index, relation, sizes))
            graph = _graph(relation_index, relation, sizes)
            if graph is not None:
                graphs.append(graph)
    return {"algebras": algebras, "incidences": incidences, "graphs": graphs}
