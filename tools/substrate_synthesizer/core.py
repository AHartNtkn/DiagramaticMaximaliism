"""Uniform finite tables, canonical relabelling, and the declared reader.

There is no theory-name dispatch in this module.  Canonical data is the
lexicographically least nested integer tuple
``(sizes, relation_definitions, operation_definitions)`` over every permitted
sort and element permutation.  Relation definitions are ordered by
``(sorts, tuples)`` and operations by ``(inputs, output, table)``.  Identifiers
only provide references before normalization and display names afterward.
Among witnesses with identical canonical mathematical data, alpha-normalized
task syntax selects the least task reference tuple.  Identical mathematical
symbol definitions are ordered by first syntactic task reference.  These tie
rules leave the canonical mathematical data and structural analyses unchanged.

Task values have types Bool, Integer, Element(sort), or Subset(sort).  A
partial operation can additionally return None at its declared element type.
None propagates through operation/distance arguments; relation, row inclusion,
and adherence return False on None.  Such an application makes no own probe,
although every argument's probes are still charged.  Equality regards None as
a distinguished undefined value; comparisons involving None are False.

Scene answers are read from geometry.  Mathematical input tables are used for
raw evaluation and to check whether a distance operator is applicable, never
as a substitute for a missing scene reading.  The scene reader assumes the
standalone checker has validated the geometry's full semantics.  Probe counts
follow CONTRACT.md, with eager evaluation, exhaustive quantifiers, and no
discount for repeated reads.  Pre-indexing records changes no probe charge.
"""

from collections import deque
from itertools import combinations, permutations, product
from math import factorial, prod


MAX_SORT_SIZE = 8
MAX_CANONICAL_RELABELINGS = 250000
BOOL = ("bool",)
INTEGER = ("integer",)
SCENE_KINDS = frozenset({
    "operation_table", "product_grid", "quotient_fibres",
    "incidence_matrix", "bipartite", "concept_hasse",
    "node_link", "cut_panel", "distance_panel",
})
RELATION_KINDS = SCENE_KINDS - {"operation_table", "product_grid", "quotient_fibres"}
OPERATION_KINDS = SCENE_KINDS - RELATION_KINDS


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(value, names, label):
    _require(type(value) is dict and set(value) == set(names),
             label + " must have exactly the declared fields: " + ", ".join(names))


def _list(value, label):
    _require(type(value) is list, label + " must be a list")
    return value


def _identifier(value, label):
    _require(type(value) is str and bool(value), label + " must be a nonempty string")
    return value


def _index(value, count, label):
    _require(type(value) is int and 0 <= value < count, label + " is out of range")
    return value


def _lookup(value, names, label):
    _identifier(value, label)
    _require(value in names, "unknown " + label)
    return names[value]


def _bfs(adjacency, source):
    distances = [None] * len(adjacency)
    distances[source] = 0
    pending = deque([source])
    while pending:
        here = pending.popleft()
        for there in adjacency[here]:
            if distances[there] is None:
                distances[there] = distances[here] + 1
                pending.append(there)
    return distances


def _eligible_graph(structure, relation_index):
    relation = structure["relations"][relation_index]
    signature = relation["sorts"]
    if len(signature) != 2 or signature[0] != signature[1]:
        return False
    pairs = set(map(tuple, relation["tuples"]))
    if not pairs or any(a == b or (b, a) not in pairs for a, b in pairs):
        return False
    adjacency = [set() for _ in range(structure["sizes"][signature[0]])]
    for a, b in pairs:
        adjacency[a].add(b)
    return None not in _bfs(adjacency, 0)


def _expression(expression, environment, structure, references=None):
    """Validate one expression and return its normalized syntax and type."""
    _require(type(expression) is dict and len(expression) == 1,
             "an expression must have exactly one constructor")
    constructor, value = next(iter(expression.items()))

    def sort_index(value):
        if references is None:
            return _index(value, len(structure["sizes"]), "sort reference")
        return _lookup(value, references["sorts"], "sort reference")

    def symbol_index(value, kind):
        if references is None:
            return _index(value, len(structure[kind]), kind + " reference")
        return _lookup(value, references[kind], kind + " reference")

    def sub(term, scope=environment):
        return _expression(term, scope, structure, references)

    if constructor == "var":
        _identifier(value, "variable reference")
        _require(value in environment, "unbound variable: " + value)
        return {"var": value}, environment[value]
    if constructor == "const":
        _fields(value, ("sort", "element"), "constant")
        sort = sort_index(value["sort"])
        if references is None:
            element = _index(value["element"], structure["sizes"][sort], "element reference")
        else:
            element = _lookup(value["element"], references["elements"][sort], "element reference")
        return {"const": {"sort": sort, "element": element}}, ("element", sort)
    if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
        _fields(value, ("symbol", "args"), constructor)
        kind = "operations" if constructor == "op" else "relations"
        symbol = symbol_index(value["symbol"], kind)
        args_and_types = [sub(term) for term in _list(value["args"], "arguments")]
        args = [term for term, _ in args_and_types]
        types = [typ for _, typ in args_and_types]
        declaration = structure[kind][symbol]
        if constructor == "op":
            expected = [("element", sort) for sort in declaration["inputs"]]
            result_type = ("element", declaration["output"])
        elif constructor == "rel":
            expected = [("element", sort) for sort in declaration["sorts"]]
            result_type = BOOL
        else:
            signature = declaration["sorts"]
            _require(len(signature) == 2, constructor + " requires a binary relation")
            if constructor == "distance":
                _require(signature[0] == signature[1], "distance requires a homogeneous relation")
            expected = [("element", signature[0]),
                        ("subset" if constructor == "adherence" else "element", signature[0])]
            result_type = INTEGER if constructor == "distance" else BOOL
        _require(types == expected, constructor + " argument types or arity disagree with its declaration")
        return {constructor: {"symbol": symbol, "args": args}}, result_type
    if constructor in {"eq", "leq"}:
        arguments = _list(value, constructor + " arguments")
        _require(len(arguments) == 2, constructor + " requires two arguments")
        left, left_type = sub(arguments[0])
        right, right_type = sub(arguments[1])
        _require(left_type == right_type, constructor + " requires equal argument types")
        if constructor == "leq":
            _require(left_type == INTEGER, "leq requires integer arguments")
        return {constructor: [left, right]}, BOOL
    if constructor == "not":
        term, typ = sub(value)
        _require(typ == BOOL, "not requires a Boolean argument")
        return {"not": term}, BOOL
    if constructor in {"and", "or"}:
        arguments = [sub(term) for term in _list(value, constructor + " arguments")]
        _require(all(typ == BOOL for _, typ in arguments), constructor + " requires Boolean arguments")
        return {constructor: [term for term, _ in arguments]}, BOOL
    if constructor in {"exists", "forall"}:
        _fields(value, ("var", "sort", "body"), constructor)
        name = _identifier(value["var"], "quantifier variable")
        sort = sort_index(value["sort"])
        nested = dict(environment)
        nested[name] = ("element", sort)
        body, typ = sub(value["body"], nested)
        _require(typ == BOOL, constructor + " requires a Boolean body")
        return {constructor: {"var": name, "sort": sort, "body": body}}, BOOL
    raise ValueError("unknown expression constructor: " + str(constructor))


def _tasks(tasks, structure, references=None):
    tasks = _list(tasks, "tasks")
    _require(bool(tasks), "at least one task is required")
    result = []
    task_ids = set()
    for task in tasks:
        _fields(task, ("id", "variables", "expression"), "task")
        task_id = _identifier(task["id"], "task identifier")
        _require(task_id not in task_ids, "duplicate task identifier")
        task_ids.add(task_id)
        environment = {}
        declarations = []
        for declaration in _list(task["variables"], "task variables"):
            _require(type(declaration) is dict, "variable declaration must be a dictionary")
            field = "sort" if "sort" in declaration else "subsets"
            _fields(declaration, ("id", field), "variable declaration")
            name = _identifier(declaration["id"], "variable identifier")
            _require(name not in environment, "duplicate variable in a task's variable list")
            if references is None:
                sort = _index(declaration[field], len(structure["sizes"]), "variable sort")
            else:
                sort = _lookup(declaration[field], references["sorts"], "variable sort")
            environment[name] = ("element" if field == "sort" else "subset", sort)
            declarations.append({"id": name, field: sort})
        expression, _ = _expression(task["expression"], environment, structure, references)
        result.append({"id": task_id, "variables": declarations, "expression": expression})
    return result


def _parse(raw):
    _fields(raw, ("sorts", "relations", "operations", "tasks"), "input")
    raw_sorts = _list(raw["sorts"], "sorts")
    _require(bool(raw_sorts), "at least one nonempty sort is required")
    references = {"sorts": {}, "elements": [], "relations": {}, "operations": {}}
    names = {"sorts": [], "elements": [], "relations": [], "operations": []}
    structure = {"sizes": [], "relations": [], "operations": []}
    for sort in raw_sorts:
        _fields(sort, ("id", "elements"), "sort")
        name = _identifier(sort["id"], "sort identifier")
        _require(name not in references["sorts"], "duplicate sort identifier")
        elements = _list(sort["elements"], "sort elements")
        _require(1 <= len(elements) <= MAX_SORT_SIZE, "sort size must be between 1 and 8")
        element_index = {}
        for element in elements:
            _identifier(element, "element identifier")
            _require(element not in element_index, "duplicate element identifier within a sort")
            element_index[element] = len(element_index)
        references["sorts"][name] = len(names["sorts"])
        references["elements"].append(element_index)
        names["sorts"].append(name)
        names["elements"].append(list(elements))
        structure["sizes"].append(len(elements))

    def raw_sort(name):
        return _lookup(name, references["sorts"], "sort reference")

    def raw_element(sort, name):
        return _lookup(name, references["elements"][sort], "element reference")

    for relation in _list(raw["relations"], "relations"):
        _fields(relation, ("id", "sorts", "tuples"), "relation")
        name = _identifier(relation["id"], "relation identifier")
        _require(name not in references["relations"], "duplicate relation identifier")
        signature = [raw_sort(value) for value in _list(relation["sorts"], "relation signature")]
        tuples = set()
        for row in _list(relation["tuples"], "relation tuples"):
            _list(row, "relation tuple")
            _require(len(row) == len(signature), "relation tuple arity mismatch")
            indexed = tuple(raw_element(sort, value) for sort, value in zip(signature, row))
            _require(indexed not in tuples, "duplicate relation tuple")
            tuples.add(indexed)
        references["relations"][name] = len(names["relations"])
        names["relations"].append(name)
        structure["relations"].append({"sorts": signature, "tuples": [list(row) for row in sorted(tuples)]})
    for operation in _list(raw["operations"], "operations"):
        _fields(operation, ("id", "inputs", "output", "table"), "operation")
        name = _identifier(operation["id"], "operation identifier")
        _require(name not in references["operations"], "duplicate operation identifier")
        inputs = [raw_sort(value) for value in _list(operation["inputs"], "operation inputs")]
        output = raw_sort(operation["output"])
        table = {}
        for row in _list(operation["table"], "operation table"):
            _fields(row, ("args", "value"), "operation row")
            arguments = _list(row["args"], "operation arguments")
            _require(len(arguments) == len(inputs), "operation row arity mismatch")
            indexed = tuple(raw_element(sort, value) for sort, value in zip(inputs, arguments))
            _require(indexed not in table, "duplicate operation argument tuple")
            table[indexed] = raw_element(output, row["value"])
        references["operations"][name] = len(names["operations"])
        names["operations"].append(name)
        structure["operations"].append({"inputs": inputs, "output": output,
            "table": [{"args": list(args), "value": table[args]} for args in sorted(table)]})
    return structure, names, _tasks(raw["tasks"], structure, references)


def _remap_expression(expression, sort_map, element_maps, relation_map, operation_map):
    constructor, value = next(iter(expression.items()))

    def sub(term):
        return _remap_expression(term, sort_map, element_maps, relation_map, operation_map)

    if constructor == "var":
        return {constructor: value}
    if constructor == "const":
        return {constructor: {"sort": sort_map[value["sort"]],
                              "element": element_maps[value["sort"]][value["element"]]}}
    if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
        symbol_map = operation_map if constructor == "op" else relation_map
        return {constructor: {"symbol": symbol_map[value["symbol"]], "args": [sub(arg) for arg in value["args"]]}}
    if constructor in {"eq", "leq", "and", "or"}:
        return {constructor: [sub(arg) for arg in value]}
    if constructor == "not":
        return {constructor: sub(value)}
    if constructor in {"exists", "forall"}:
        return {constructor: {"var": value["var"], "sort": sort_map[value["sort"]], "body": sub(value["body"])}}
    raise ValueError("unknown expression constructor")


def _symbol_reference_ranks(tasks):
    """Rank symbols by first reference, ignoring identifiers and binder names.

    Only equal mathematical definitions use these ranks.  Unreferenced equal
    definitions can retain either order: no task observes their identity, and
    their normalized mathematical records remain equal.  Multiplicity stays
    unchanged, without adding symbol permutations to the search budget.
    """
    relations = {}
    operations = {}

    def visit(expression):
        constructor, value = next(iter(expression.items()))
        if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
            ranks = operations if constructor == "op" else relations
            if value["symbol"] not in ranks:
                ranks[value["symbol"]] = len(ranks)
            for argument in value["args"]:
                visit(argument)
        elif constructor in {"eq", "leq", "and", "or"}:
            for argument in value:
                visit(argument)
        elif constructor == "not":
            visit(value)
        elif constructor in {"exists", "forall"}:
            visit(value["body"])

    for task in tasks:
        visit(task["expression"])
    return relations, operations


def _task_reference_key(tasks, sort_map, element_maps, relation_map, operation_map):
    """Ordered task syntax with lexical binder positions, never binder names."""
    def expression_key(expression, bindings, next_binding):
        constructor, value = next(iter(expression.items()))

        def sub(term):
            return expression_key(term, bindings, next_binding)

        if constructor == "var":
            return constructor, bindings[value]
        if constructor == "const":
            sort = value["sort"]
            return constructor, sort_map[sort], element_maps[sort][value["element"]]
        if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
            symbol_map = operation_map if constructor == "op" else relation_map
            return constructor, symbol_map[value["symbol"]], tuple(sub(argument) for argument in value["args"])
        if constructor in {"eq", "leq", "and", "or"}:
            return constructor, tuple(sub(argument) for argument in value)
        if constructor == "not":
            return constructor, sub(value)
        if constructor in {"exists", "forall"}:
            nested = dict(bindings)
            nested[value["var"]] = next_binding
            return (constructor, sort_map[value["sort"]],
                    expression_key(value["body"], nested, next_binding + 1))
        raise ValueError("unknown expression constructor")

    result = []
    for task in tasks:
        bindings = {declaration["id"]: index for index, declaration in enumerate(task["variables"])}
        declarations = []
        for declaration in task["variables"]:
            field = "sort" if "sort" in declaration else "subsets"
            declarations.append((field, sort_map[declaration[field]]))
        result.append((tuple(declarations), expression_key(task["expression"], bindings, len(bindings))))
    return tuple(result)


def normalize(raw):
    """Return canonical mathematical data, identity maps, and typed tasks.

    Sort permutations preserve the ascending order of sort sizes and enumerate
    all reorderings within each equal-size class.  Every within-sort element
    permutation is tried.  More than 250000 total trials is rejected before
    materializing permutation pools.  Mathematical data is minimized first;
    only ties are resolved by alpha-normalized task syntax.  Remaining ties
    select an arbitrary witness that fixes both normalized data and tasks.
    This witness is a disclosed symmetry-breaking choice, not an intrinsic
    label.  Changing tasks cannot change the canonical mathematical data.
    """
    original, names, tasks = _parse(raw)
    sizes = original["sizes"]
    groups = [[i for i, size in enumerate(sizes) if size == n] for n in sorted(set(sizes))]
    trials = prod(factorial(n) for n in sizes) * prod(factorial(len(group)) for group in groups)
    _require(trials <= MAX_CANONICAL_RELABELINGS,
             "canonical relabelling search exceeds 250000 trials")
    relation_ranks, operation_ranks = _symbol_reference_ranks(tasks)
    element_pools = {}
    for n in set(sizes):
        pool = []
        for ordering in permutations(range(n)):
            inverse = [0] * n
            for new, old in enumerate(ordering):
                inverse[old] = new
            pool.append((ordering, tuple(inverse)))
        element_pools[n] = pool
    best_key = None
    best_task_key = None
    best_witness = None
    for block_orders in product(*(tuple(permutations(group)) for group in groups)):
        sort_order = tuple(old for block in block_orders for old in block)
        sort_map = [0] * len(sizes)
        for new, old in enumerate(sort_order):
            sort_map[old] = new
        canonical_sizes = tuple(sizes[old] for old in sort_order)
        for choices in product(*(element_pools[sizes[old]] for old in sort_order)):
            element_maps = [None] * len(sizes)
            for old, (_, inverse) in zip(sort_order, choices):
                element_maps[old] = inverse
            relation_definitions = []
            for i, relation in enumerate(original["relations"]):
                signature = tuple(sort_map[s] for s in relation["sorts"])
                rows = tuple(sorted(tuple(element_maps[s][a] for s, a in zip(relation["sorts"], row))
                                    for row in relation["tuples"]))
                relation_definitions.append(((signature, rows), i))
            relation_definitions.sort(key=lambda entry: (entry[0], relation_ranks.get(entry[1], len(relation_ranks))))
            operation_definitions = []
            for i, operation in enumerate(original["operations"]):
                signature = tuple(sort_map[s] for s in operation["inputs"])
                output = sort_map[operation["output"]]
                rows = tuple(sorted((tuple(element_maps[s][a] for s, a in zip(operation["inputs"], row["args"])),
                                     element_maps[operation["output"]][row["value"]])
                                    for row in operation["table"]))
                operation_definitions.append(((signature, output, rows), i))
            operation_definitions.sort(key=lambda entry: (entry[0], operation_ranks.get(entry[1], len(operation_ranks))))
            key = (canonical_sizes, tuple(entry[0] for entry in relation_definitions),
                   tuple(entry[0] for entry in operation_definitions))
            if best_key is None or key <= best_key:
                relation_map = {old: new for new, (_, old) in enumerate(relation_definitions)}
                operation_map = {old: new for new, (_, old) in enumerate(operation_definitions)}
                task_key = _task_reference_key(tasks, sort_map, element_maps, relation_map, operation_map)
                if best_key is None or key < best_key or task_key < best_task_key:
                    best_key = key
                    best_task_key = task_key
                    best_witness = (sort_order, tuple(choice[0] for choice in choices),
                                    tuple(entry[1] for entry in relation_definitions),
                                    tuple(entry[1] for entry in operation_definitions))
    canonical_sizes, relations, operations = best_key
    structure = {
        "sizes": list(canonical_sizes),
        "relations": [{"sorts": list(signature), "tuples": [list(row) for row in rows]}
                      for signature, rows in relations],
        "operations": [{"inputs": list(signature), "output": output,
                        "table": [{"args": list(args), "value": value} for args, value in rows]}
                       for signature, output, rows in operations],
    }
    sort_order, element_orders, relation_order, operation_order = best_witness
    maps = {
        "sorts": [names["sorts"][old] for old in sort_order],
        "elements": [[names["elements"][old][element] for element in ordering]
                     for old, ordering in zip(sort_order, element_orders)],
        "relations": [names["relations"][old] for old in relation_order],
        "operations": [names["operations"][old] for old in operation_order],
    }
    sort_map = {old: new for new, old in enumerate(sort_order)}
    element_maps = {old: {element: new for new, element in enumerate(ordering)}
                    for old, ordering in zip(sort_order, element_orders)}
    relation_map = {old: new for new, old in enumerate(relation_order)}
    operation_map = {old: new for new, old in enumerate(operation_order)}
    normalized_tasks = []
    for task in tasks:
        variables = []
        for declaration in task["variables"]:
            field = "sort" if "sort" in declaration else "subsets"
            variables.append({"id": declaration["id"], field: sort_map[declaration[field]]})
        normalized_tasks.append({"id": task["id"], "variables": variables,
            "expression": _remap_expression(task["expression"], sort_map, element_maps, relation_map, operation_map)})
    return structure, maps, normalized_tasks


class _Reader:
    def __init__(self, structure):
        self.structure = structure

    def supports(self, constructor, symbol):
        if constructor == "distance":
            return self.has_relation(symbol) and _eligible_graph(self.structure, symbol)
        return self.has_operation(symbol) if constructor == "op" else self.has_relation(symbol)

    def distance(self, symbol, first, second):
        n = self.structure["sizes"][self.structure["relations"][symbol]["sorts"][0]]
        adjacency = [set() for _ in range(n)]
        cost = 0
        for a, b in combinations(range(n), 2):
            adjacent, charge = self.relation(symbol, (a, b))
            cost += charge
            if adjacent:
                adjacency[a].add(b)
                adjacency[b].add(a)
        return _bfs(adjacency, first)[second], cost


class _RawReader(_Reader):
    def __init__(self, structure):
        super().__init__(structure)
        self.relations = [set(map(tuple, relation["tuples"])) for relation in structure["relations"]]
        self.operations = [{tuple(row["args"]): row["value"] for row in operation["table"]}
                           for operation in structure["operations"]]

    def has_relation(self, symbol):
        return 0 <= symbol < len(self.relations)

    def has_operation(self, symbol):
        return 0 <= symbol < len(self.operations)

    def relation(self, symbol, arguments):
        return tuple(arguments) in self.relations[symbol], 1

    def operation(self, symbol, arguments):
        return self.operations[symbol].get(tuple(arguments)), 1


class _SceneReader(_Reader):
    def __init__(self, structure, scene):
        super().__init__(structure)
        self.kind = scene["substrate"]
        _require(self.kind in SCENE_KINDS, "unknown scene substrate")
        self.focus = scene["focus"]
        geometry = scene["geometry"]
        self.nodes = {}
        self.cells = {}
        for node in geometry["nodes"]:
            key = tuple(node["key"])
            _require(key not in self.nodes, "duplicate scene node key")
            self.nodes[key] = node
        for cell in geometry["cells"]:
            key = tuple(cell["key"])
            _require(key not in self.cells, "duplicate scene cell key")
            self.cells[key] = cell["value"]
        self.edges = {(tuple(edge["a"]), tuple(edge["b"])) for edge in geometry["edges"]}
        self.dimensions = sorted({key[2] for key in self.cells if len(key) == 3 and key[0] == "bit"})
        self.concepts = sorted(key[1] for key in self.nodes if len(key) == 2 and key[0] == "concept")

    def _cell(self, key):
        _require(key in self.cells, "missing scene cell: " + repr(key))
        return self.cells[key]

    def _adjacent(self, a, b):
        return (a, b) in self.edges or (b, a) in self.edges

    def has_relation(self, symbol):
        return self.kind in RELATION_KINDS and symbol in self.focus["relations"]

    def has_operation(self, symbol):
        return self.kind in OPERATION_KINDS and symbol in self.focus["operations"]

    def _bits_distance(self, first, second):
        left = [self._cell(("bit", first, dimension)) for dimension in self.dimensions]
        right = [self._cell(("bit", second, dimension)) for dimension in self.dimensions]
        return sum(a != b for a, b in zip(left, right)), 2 * len(self.dimensions)

    def relation(self, symbol, arguments):
        _require(len(arguments) == 2, "scene relation readings require binary symbols")
        first, second = arguments
        if self.kind == "incidence_matrix":
            return self._cell(("relation", symbol, first, second)), 1
        if self.kind == "bipartite":
            return self._adjacent(("row", first), ("column", second)), 1
        if self.kind == "node_link":
            return self._adjacent(("vertex", first), ("vertex", second)), 1
        if self.kind == "cut_panel":
            distance, cost = self._bits_distance(first, second)
            return distance == 1, cost
        if self.kind == "distance_panel":
            return self._cell(("distance", first, second)) == 1, 1
        if self.kind == "concept_hasse":
            start = self._cell(("point_anchor", first))
            end = self._cell(("column_anchor", second))
            adjacency = {concept: set() for concept in self.concepts}
            for a, b in combinations(self.concepts, 2):
                if (("concept", a), ("concept", b)) in self.edges:
                    adjacency[a].add(b)
                if (("concept", b), ("concept", a)) in self.edges:
                    adjacency[b].add(a)
            reached = {start}
            pending = [start]
            while pending:
                for other in adjacency[pending.pop()]:
                    if other not in reached:
                        reached.add(other)
                        pending.append(other)
            count = len(self.concepts)
            return end in reached, 2 + count * (count - 1) // 2
        raise ValueError("this scene has no relation primitive")

    def distance(self, symbol, first, second):
        if self.kind == "cut_panel":
            return self._bits_distance(first, second)
        if self.kind == "distance_panel":
            return self._cell(("distance", first, second)), 1
        return super().distance(symbol, first, second)

    def _coordinates(self, sort, element):
        key = ("element", sort, element)
        _require(key in self.nodes, "missing element node")
        point = self.nodes[key]
        dx, dy = point["x"] - 120, point["y"] - 100
        _require(dx % 70 == 0 and dy % 70 == 0, "invalid product-grid coordinates")
        return dx // 70, dy // 70

    def operation(self, symbol, arguments):
        if self.kind == "operation_table":
            return self._cell(("op", symbol, *arguments)), 1
        arity = len(arguments)
        sort = self.structure["operations"][symbol]["output"]
        if self.kind == "product_grid":
            coordinates = [self._coordinates(sort, value) for value in arguments]
            outputs = [self._cell(("factor", factor, symbol, *(coordinate[factor] for coordinate in coordinates)))
                       for factor in range(2)]
            if any(value is None for value in outputs):
                return None, arity + 3
            matches = [key[2] for key in self.nodes if len(key) == 3 and key[:2] == ("element", sort)
                       and self._coordinates(sort, key[2]) == tuple(outputs)]
            _require(len(matches) == 1, "factor outputs must have a unique inverse coordinate")
            return matches[0], arity + 3
        if self.kind == "quotient_fibres":
            quotient_args = []
            for element in arguments:
                classes = [a[1] for a, b in self.edges
                           if len(a) == 2 and a[0] == "class" and b == ("element", sort, element)]
                _require(len(classes) == 1, "element must have exactly one displayed quotient class")
                quotient_args.append(classes[0])
            self._cell(("quotient", symbol, *quotient_args))
            application = ("application", symbol, *arguments)
            if application not in self.nodes:
                return None, arity + 3
            outputs = [b[2] for a, b in self.edges
                       if a == application and len(b) == 3 and b[:2] == ("element", sort)]
            _require(len(outputs) == 1, "application must have exactly one output edge")
            return outputs[0], arity + 3
        raise ValueError("this scene has no operation primitive")


def _supported(expression, reader):
    constructor, value = next(iter(expression.items()))
    if constructor in {"var", "const"}:
        return True
    if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
        children = [_supported(arg, reader) for arg in value["args"]]
        return reader.supports(constructor, value["symbol"]) and all(children)
    if constructor in {"eq", "leq", "and", "or"}:
        return all([_supported(arg, reader) for arg in value])
    if constructor == "not":
        return _supported(value, reader)
    return _supported(value["body"], reader)


def _evaluate(expression, environment, reader):
    constructor, value = next(iter(expression.items()))

    def sub(term, scope=environment):
        return _evaluate(term, scope, reader)

    if constructor == "var":
        return environment[value], 0
    if constructor == "const":
        return value["element"], 0
    if constructor in {"op", "rel", "distance", "row_leq", "adherence"}:
        evaluated = [sub(term) for term in value["args"]]
        arguments = [answer for answer, _ in evaluated]
        cost = sum(charge for _, charge in evaluated)
        if any(argument is None for argument in arguments):
            return (None if constructor in {"op", "distance"} else False), cost
        symbol = value["symbol"]
        if constructor == "op":
            answer, charge = reader.operation(symbol, arguments)
            return answer, cost + charge
        if constructor == "rel":
            answer, charge = reader.relation(symbol, arguments)
            return answer, cost + charge
        if constructor == "distance":
            answer, charge = reader.distance(symbol, *arguments)
            return answer, cost + charge
        column_sort = reader.structure["relations"][symbol]["sorts"][1]
        tests = []
        if constructor == "row_leq":
            for column in range(reader.structure["sizes"][column_sort]):
                left, left_cost = reader.relation(symbol, (arguments[0], column))
                right, right_cost = reader.relation(symbol, (arguments[1], column))
                cost += left_cost + right_cost
                tests.append(not left or right)
        else:
            for column in range(reader.structure["sizes"][column_sort]):
                point_incident, charge = reader.relation(symbol, (arguments[0], column))
                cost += charge
                member_incidence = [reader.relation(symbol, (member, column)) for member in arguments[1]]
                cost += sum(charge for _, charge in member_incidence)
                tests.append(not point_incident or any(answer for answer, _ in member_incidence))
        return all(tests), cost
    if constructor in {"eq", "leq", "and", "or"}:
        evaluated = [sub(term) for term in value]
        arguments = [answer for answer, _ in evaluated]
        cost = sum(charge for _, charge in evaluated)
        if constructor == "eq":
            return arguments[0] == arguments[1], cost
        if constructor == "leq":
            return all(argument is not None for argument in arguments) and arguments[0] <= arguments[1], cost
        if constructor == "and":
            return all(arguments), cost
        return any(arguments), cost
    if constructor == "not":
        answer, cost = sub(value)
        return not answer, cost
    if constructor in {"exists", "forall"}:
        evaluations = []
        for element in range(reader.structure["sizes"][value["sort"]]):
            nested = dict(environment)
            nested[value["var"]] = element
            evaluations.append(sub(value["body"], nested))
        answers = [answer for answer, _ in evaluations]
        cost = sum(charge for _, charge in evaluations)
        return (any(answers) if constructor == "exists" else all(answers)), cost
    raise ValueError("unknown expression constructor")


def evaluate_tasks(structure, tasks, scene=None):
    """Evaluate every task assignment, returning answers and exact probe counts.

    A symbol outside scene focus makes its whole task unsupported, including
    references in a branch whose truth might otherwise be predetermined.
    Distance on an ineligible relation is similarly unsupported even in raw
    evaluation.  Cases still counts the full Cartesian assignment set.
    """
    tasks = _tasks(tasks, structure)
    reader = _RawReader(structure) if scene is None else _SceneReader(structure, scene)
    result = []
    for task_index, task in enumerate(tasks):
        ranges = []
        for declaration in task["variables"]:
            if "sort" in declaration:
                ranges.append(range(structure["sizes"][declaration["sort"]]))
            else:
                n = structure["sizes"][declaration["subsets"]]
                ranges.append([[element for element in range(n) if mask & (1 << element)]
                               for mask in range(1 << n)])
        cases = prod(len(values) for values in ranges)
        if not _supported(task["expression"], reader):
            result.append({"task": task_index, "answers": None, "costs": None,
                           "cases": cases, "unsupported": True})
            continue
        answers = []
        costs = []
        for values in product(*ranges):
            environment = {declaration["id"]: value for declaration, value in zip(task["variables"], values)}
            answer, cost = _evaluate(task["expression"], environment, reader)
            answers.append(answer)
            costs.append(cost)
        result.append({"task": task_index, "answers": answers, "costs": costs,
                       "cases": cases, "unsupported": False})
    return result
