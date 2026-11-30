"""Generate the declared controls in one raw, identifier-only JSON schema.

This file is fixture authoring code, not part of structural routing.  All input
identifiers are opaque.  Mathematical interpretation is recorded here and in
the separate test_inputs.json manifest, never in the raw input records.

Interpretation of first-sort elements: aa10, aa11, ... denote the integer
indices 0, 1, ... used below.  For the ring controls these indices are residues.
For the finite circle, 0 and 1 are minimal and 2 and 3 are maximal, with every
minimal point below every maximal point.  Its open columns ab00 through ab06
are [], [2], [3], [2,3], [0,2,3], [1,2,3], [0,1,2,3].  Sierpinski columns are
[], [1], [0,1].  Circle_flip removes only [aa12,ab06] from circle's incidence.

Graph vertex indices follow the listed edges: path 0-1-2-3; square 0-1-2-3-0;
diagonal square adds 0-2; K2,3 has parts {0,1} and {2,3,4}.

The c5 control uses addition modulo 5.  The loop5 control is constructed by
enumerating all reduced Latin tables of order 5 in lexicographic row order and
selecting the first nonassociative table.  A reduced table has first row and
column 0,1,2,3,4, so 0 is a two-sided identity.  Each new row is a permutation
with its prescribed first entry, and is admitted only if no column repeats a
value.  Every reduced Latin table is reached by this finite backtracking rule.
The selected table is checked independently below and in test_structural.py.
Latin_flip changes only loop5's value at (1,1) from 0 to 1; it is a literal
one-value edit, not a swap of two entries.

Run ``python fixtures.py`` to write inputs/*.json and test_inputs.json beside
this file.  Before writing, an independent evaluator checks every generated
task on every free-variable assignment against arithmetic or fixed expected
answer counts.  No synthesizer, detector, renderer, or checker is imported.
"""

import argparse
from collections import Counter, deque
from copy import deepcopy
from itertools import permutations, product
import json
from pathlib import Path


SORT = "aa00"
OTHER_SORT = "aa01"
OPERATION_IDS = ("ac00", "ac01")
RELATION = "ad00"


def _element(index):
    return f"aa{10 + index:02d}"


def _attribute(index):
    return f"ab{index:02d}"


def _var(identifier):
    return {"var": identifier}


def _operation(symbol, *args):
    return {"op": {"symbol": symbol, "args": list(args)}}


def _relation(*args):
    return {"rel": {"symbol": RELATION, "args": list(args)}}


def _different(left, right):
    return {"not": {"eq": [left, right]}}


def _absorbing_element(z):
    x = "af05"
    multiply = OPERATION_IDS[1]
    return {"forall": {"var": x, "sort": SORT, "body": {"and": [
        {"eq": [_operation(multiply, _var(z), _var(x)), _var(z)]},
        {"eq": [_operation(multiply, _var(x), _var(z)), _var(z)]},
    ]}}}


def _power(variable, exponent):
    term = _var(variable)
    for _ in range(1, exponent):
        term = _operation(OPERATION_IDS[1], term, _var(variable))
    return term


def _ring_tasks(n):
    tasks = []
    for index, symbol in enumerate(OPERATION_IDS):
        tasks.append({
            "id": f"ae{index:02d}",
            "variables": [{"id": "af00", "sort": SORT}, {"id": "af01", "sort": SORT}],
            "expression": _operation(symbol, _var("af00"), _var("af01")),
        })
    a, z, b = "af02", "af03", "af04"
    tasks.append({
        "id": "ae02",
        "variables": [{"id": a, "sort": SORT}],
        "expression": {"exists": {"var": z, "sort": SORT, "body": {"and": [
            _absorbing_element(z),
            _different(_var(a), _var(z)),
            {"exists": {"var": b, "sort": SORT, "body": {"and": [
                _different(_var(b), _var(z)),
                {"eq": [_operation(OPERATION_IDS[1], _var(a), _var(b)), _var(z)]},
            ]}}},
        ]}}},
    })
    tasks.append({
        "id": "ae03",
        "variables": [{"id": a, "sort": SORT}],
        "expression": {"exists": {"var": z, "sort": SORT, "body": {"and": [
            _absorbing_element(z),
            _different(_var(a), _var(z)),
            {"or": [{"eq": [_power(a, exponent), _var(z)]} for exponent in range(1, n + 1)]},
        ]}}},
    })
    return tasks


def _ring(n):
    elements = [_element(index) for index in range(n)]
    return {
        "sorts": [{"id": SORT, "elements": elements}],
        "relations": [],
        "operations": [
            {
                "id": symbol,
                "inputs": [SORT, SORT],
                "output": SORT,
                "table": [
                    {"args": [elements[a], elements[b]], "value": elements[operation(a, b) % n]}
                    for a, b in product(range(n), repeat=2)
                ],
            }
            for symbol, operation in zip(OPERATION_IDS, (lambda a, b: a + b, lambda a, b: a * b))
        ],
        "tasks": _ring_tasks(n),
    }


def _incidence(n, extensions):
    points = [_element(index) for index in range(n)]
    attributes = [_attribute(index) for index in range(len(extensions))]
    return {
        "sorts": [{"id": SORT, "elements": points}, {"id": OTHER_SORT, "elements": attributes}],
        "relations": [{
            "id": RELATION,
            "sorts": [SORT, OTHER_SORT],
            "tuples": sorted([[points[p], attributes[q]] for q, extension in enumerate(extensions) for p in extension]),
        }],
        "operations": [],
        "tasks": [
            {
                "id": "ae00",
                "variables": [{"id": "af00", "sort": SORT}, {"id": "af01", "sort": OTHER_SORT}],
                "expression": _relation(_var("af00"), _var("af01")),
            },
            {
                "id": "ae01",
                "variables": [{"id": "af00", "sort": SORT}, {"id": "af01", "sort": SORT}],
                "expression": {"row_leq": {"symbol": RELATION, "args": [_var("af00"), _var("af01")]}},
            },
            {
                "id": "ae02",
                "variables": [{"id": "af00", "sort": SORT}, {"id": "af02", "subsets": SORT}],
                "expression": {"adherence": {"symbol": RELATION, "args": [_var("af00"), _var("af02")]}},
            },
        ],
    }


def _distance(left, right):
    return {"distance": {"symbol": RELATION, "args": [_var(left), _var(right)]}}


def _graph(n, edges):
    elements = [_element(index) for index in range(n)]
    pairs = sorted({(a, b) for x, y in edges for a, b in ((x, y), (y, x))})
    return {
        "sorts": [{"id": SORT, "elements": elements}],
        "relations": [{"id": RELATION, "sorts": [SORT, SORT], "tuples": [
            [elements[a], elements[b]] for a, b in pairs
        ]}],
        "operations": [],
        "tasks": [
            {
                "id": "ae00",
                "variables": [{"id": "af00", "sort": SORT}, {"id": "af01", "sort": SORT}],
                "expression": _relation(_var("af00"), _var("af01")),
            },
            {
                "id": "ae01",
                "variables": [{"id": f"af{index:02d}", "sort": SORT} for index in range(4)],
                "expression": {"leq": [_distance("af00", "af01"), _distance("af02", "af03")]},
            },
            {
                "id": "ae02",
                "variables": [{"id": "af00", "sort": SORT}, {"id": "af01", "sort": SORT}],
                "expression": _distance("af00", "af01"),
            },
        ],
    }


def _quantify(quantifier, variables, body):
    for variable in reversed(variables):
        body = {quantifier: {"var": variable, "sort": SORT, "body": body}}
    return body


def _binary_tasks():
    """Six tasks in the unchanged first-order grammar; no law constructors."""
    a, b, c, e, x = (f"af{index:02d}" for index in range(5))
    symbol = OPERATION_IDS[0]

    def operation(left, right):
        return _operation(symbol, left, right)

    row_cancellation = {"or": [
        {"not": {"eq": [operation(_var(a), _var(b)), operation(_var(a), _var(c))]}},
        {"eq": [_var(b), _var(c)]},
    ]}
    column_cancellation = {"or": [
        {"not": {"eq": [operation(_var(b), _var(a)), operation(_var(c), _var(a))]}},
        {"eq": [_var(b), _var(c)]},
    ]}
    associativity = {"eq": [
        operation(operation(_var(a), _var(b)), _var(c)),
        operation(_var(a), operation(_var(b), _var(c))),
    ]}
    identity = _quantify("exists", [e], _quantify("forall", [x], {"and": [
        {"eq": [operation(_var(e), _var(x)), _var(x)]},
        {"eq": [operation(_var(x), _var(e)), _var(x)]},
    ]}))
    return [
        {
            "id": "ae00",
            "variables": [{"id": v, "sort": SORT} for v in (a, b)],
            "expression": operation(_var(a), _var(b)),
        },
        {"id": "ae01", "variables": [],
         "expression": _quantify("forall", [a, b, c], row_cancellation)},
        {"id": "ae02", "variables": [],
         "expression": _quantify("forall", [a, b, c], column_cancellation)},
        {
            "id": "ae03",
            "variables": [{"id": v, "sort": SORT} for v in (a, b, c)],
            "expression": associativity,
        },
        {"id": "ae04", "variables": [],
         "expression": _quantify("forall", [a, b, c], deepcopy(associativity))},
        {"id": "ae05", "variables": [], "expression": identity},
    ]


def _reduced_latin_tables(n):
    """Enumerate all reduced Latin tables once, using finite row backtracking.

    A candidate row is a permutation, starts with its row index, and has no
    value already present in any of its columns.  These are precisely the
    finite defining conditions after fixing row 0 and column 0.  Every legal
    completed table therefore follows exactly one path through this search.
    """
    rows = [tuple(range(n))]
    choices = {
        a: [row for row in permutations(range(n)) if row[0] == a]
        for a in range(1, n)
    }

    def extend():
        if len(rows) == n:
            yield [list(row) for row in rows]
            return
        for row in choices[len(rows)]:
            if all(all(previous[column] != row[column] for previous in rows)
                   for column in range(n)):
                rows.append(row)
                yield from extend()
                rows.pop()

    yield from extend()


def _nonassociative_loop5_table():
    """Select by finite arithmetic tests, without consulting structural.py."""
    for table in _reduced_latin_tables(5):
        if any(table[table[a][b]][c] != table[a][table[b][c]]
               for a, b, c in product(range(5), repeat=3)):
            return table
    raise AssertionError("The finite search found no nonassociative reduced Latin table of order 5.")


def _binary_algebra(table):
    n = len(table)
    elements = [_element(index) for index in range(n)]
    return {
        "sorts": [{"id": SORT, "elements": elements}],
        "relations": [],
        "operations": [{
            "id": OPERATION_IDS[0], "inputs": [SORT, SORT], "output": SORT,
            "table": [{"args": [elements[a], elements[b]], "value": elements[table[a][b]]}
                      for a, b in product(range(n), repeat=2)],
        }],
        "tasks": _binary_tasks(),
    }


def fixture_suite():
    """Return the old nine controls, two order-5 controls, and one value edit."""
    circle = _incidence(4, [[], [2], [3], [2, 3], [0, 2, 3], [1, 2, 3], [0, 1, 2, 3]])
    circle_flip = deepcopy(circle)
    circle_flip["relations"][0]["tuples"].remove([_element(2), _attribute(6)])
    loop5 = _binary_algebra(_nonassociative_loop5_table())
    latin_flip = deepcopy(loop5)
    edited = next(row for row in latin_flip["operations"][0]["table"]
                  if row["args"] == [_element(1), _element(1)])
    edited["value"] = _element(1)
    return {
        "z6": _ring(6),
        "z4": _ring(4),
        "sierpinski": _incidence(2, [[], [1], [0, 1]]),
        "circle": circle,
        "path4": _graph(4, [(0, 1), (1, 2), (2, 3)]),
        "square4": _graph(4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
        "diagonal4": _graph(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]),
        "k23": _graph(5, list(product(range(2), range(2, 5)))),
        "circle_flip": circle_flip,
        "c5": _binary_algebra([[(a + b) % 5 for b in range(5)] for a in range(5)]),
        "loop5": loop5,
        "latin_flip": latin_flip,
    }


def _histogram(values):
    counts = Counter(values)
    return [{"value": value, "count": counts[value]} for value in sorted(counts, key=lambda item: json.dumps(item, sort_keys=True))]


def _expectation(task, description, values):
    values = list(values)
    return {"task": task, "description": description, "cases": len(values), "answer_counts": _histogram(values)}


def expected_suite():
    """Answer counts obtained independently of the authored expression trees."""
    expected = {}
    for name, n in (("z6", 6), ("z4", 4)):
        expected[name] = [
            _expectation("ae00", "Read the first binary operation.", (_element((a + b) % n) for a, b in product(range(n), repeat=2))),
            _expectation("ae01", "Read the second binary operation.", (_element((a * b) % n) for a, b in product(range(n), repeat=2))),
            _expectation("ae02", "Nonzero zero divisor, using a quantified two-sided multiplicative absorber.", (
                a != 0 and any(b != 0 and (a * b) % n == 0 for b in range(n)) for a in range(n)
            )),
            _expectation("ae03", "Nonzero nilpotent, using the same absorber and powers one through the sort size.", (
                a != 0 and any(pow(a, exponent, n) == 0 for exponent in range(1, n + 1)) for a in range(n)
            )),
        ]
    for name, cases, true_counts in (
        ("sierpinski", [6, 4, 8], [3, 3, 5]),
        ("circle", [28, 16, 64], [14, 8, 44]),
        ("circle_flip", [28, 16, 64], [13, 6, 42]),
    ):
        expected[name] = [
            _expectation(f"ae{index:02d}", description, [False] * (count - true_count) + [True] * true_count)
            for index, (description, count, true_count) in enumerate(zip(
                ("Incidence membership.", "Inclusion of incidence rows.", "Every incident column meets the selected subset."), cases, true_counts
            ))
        ]
    for name, n, edge_count, distance_counts in (
        ("path4", 4, 3, {0: 4, 1: 6, 2: 4, 3: 2}),
        ("square4", 4, 4, {0: 4, 1: 8, 2: 4}),
        ("diagonal4", 4, 5, {0: 4, 1: 10, 2: 2}),
        ("k23", 5, 6, {0: 5, 1: 12, 2: 8}),
    ):
        # For two ordered pairs drawn independently from the same distribution,
        # the <= count is half of all comparisons plus half of the tie count.
        comparison_true = (n ** 4 + sum(count ** 2 for count in distance_counts.values())) // 2
        expected[name] = [
            _expectation("ae00", "Next-step membership.", [False] * (n * n - 2 * edge_count) + [True] * (2 * edge_count)),
            _expectation("ae01", "Compare two shortest-path distances with four free variables.", [False] * (n ** 4 - comparison_true) + [True] * comparison_true),
            _expectation("ae02", "Read a shortest-path distance.", (distance for distance, count in distance_counts.items() for _ in range(count))),
        ]
    for name, symbol_counts, associative_true in (
        ("c5", [5, 5, 5, 5, 5], 125),
        ("loop5", [5, 5, 5, 5, 5], 74),
        ("latin_flip", [4, 6, 5, 5, 5], 71),
    ):
        expected[name] = [
            _expectation("ae00", "Read the binary operation.",
                         (_element(value) for value, count in enumerate(symbol_counts) for _ in range(count))),
            _expectation("ae01", "Universal row cancellation: a*b=a*c implies b=c.", [name != "latin_flip"]),
            _expectation("ae02", "Universal column cancellation: b*a=c*a implies b=c.", [name != "latin_flip"]),
            _expectation("ae03", "Compare (a*b)*c with a*(b*c) on every free triple.",
                         [False] * (125 - associative_true) + [True] * associative_true),
            _expectation("ae04", "Universal associativity.", [name == "c5"]),
            _expectation("ae05", "Existence of a two-sided identity, using one existential and one universal quantifier.", [True]),
        ]
    return expected


class _RawTaskEvaluator:
    """Small independent evaluator used only to test fixture authoring."""

    def __init__(self, raw):
        self.sorts = {sort["id"]: sort["elements"] for sort in raw["sorts"]}
        self.operations = {operation["id"]: {tuple(row["args"]): row["value"] for row in operation["table"]} for operation in raw["operations"]}
        self.relation_signatures = {relation["id"]: relation["sorts"] for relation in raw["relations"]}
        self.relations = {relation["id"]: {tuple(row) for row in relation["tuples"]} for relation in raw["relations"]}
        self.distances = {}

    def _distance(self, symbol, source, target):
        if (symbol, source) not in self.distances:
            distances = {source: 0}
            pending = deque([source])
            pairs = self.relations[symbol]
            while pending:
                point = pending.popleft()
                for candidate in self.sorts[self.relation_signatures[symbol][0]]:
                    if (point, candidate) in pairs and candidate not in distances:
                        distances[candidate] = distances[point] + 1
                        pending.append(candidate)
            self.distances[(symbol, source)] = distances
        return self.distances[(symbol, source)].get(target)

    def evaluate(self, expression, environment):
        if len(expression) != 1:
            raise AssertionError(f"Expression must have one constructor: {expression!r}")
        constructor, payload = next(iter(expression.items()))
        if constructor == "var":
            return environment[payload]
        if constructor == "const":
            if payload["element"] not in self.sorts[payload["sort"]]:
                raise AssertionError("Constant is not an element of its declared sort.")
            return payload["element"]
        if constructor in ("eq", "leq", "and", "or"):
            values = [self.evaluate(term, environment) for term in payload]
            if constructor == "eq":
                return values[0] == values[1]
            if constructor == "leq":
                return None not in values and values[0] <= values[1]
            return all(values) if constructor == "and" else any(values)
        if constructor == "not":
            return not self.evaluate(payload, environment)
        if constructor in ("exists", "forall"):
            values = [self.evaluate(payload["body"], {**environment, payload["var"]: element}) for element in self.sorts[payload["sort"]]]
            return any(values) if constructor == "exists" else all(values)
        if constructor in ("op", "rel", "distance", "row_leq", "adherence"):
            args = [self.evaluate(term, environment) for term in payload["args"]]
            symbol = payload["symbol"]
            if constructor == "op":
                return None if None in args else self.operations[symbol].get(tuple(args))
            if constructor == "rel":
                return tuple(args) in self.relations[symbol]
            if constructor == "distance":
                return self._distance(symbol, *args)
            pairs = self.relations[symbol]
            attributes = self.sorts[self.relation_signatures[symbol][1]]
            if constructor == "row_leq":
                left = {attribute for attribute in attributes if (args[0], attribute) in pairs}
                right = {attribute for attribute in attributes if (args[1], attribute) in pairs}
                return left <= right
            point, subset = args
            return all((point, attribute) not in pairs or any((candidate, attribute) in pairs for candidate in subset) for attribute in attributes)
        raise AssertionError(f"Unsupported fixture expression constructor: {constructor}")

    def answers(self, task):
        domains = []
        for variable in task["variables"]:
            if "sort" in variable:
                domains.append(self.sorts[variable["sort"]])
            else:
                elements = self.sorts[variable["subsets"]]
                domains.append([frozenset(element for index, element in enumerate(elements) if mask & (1 << index)) for mask in range(1 << len(elements))])
        return [self.evaluate(task["expression"], dict(zip((variable["id"] for variable in task["variables"]), values))) for values in product(*domains)]


def _check_raw_tables(raw):
    assert set(raw) == {"sorts", "relations", "operations", "tasks"}
    sorts = {sort["id"]: set(sort["elements"]) for sort in raw["sorts"]}
    assert len(sorts) == len(raw["sorts"])
    for sort in raw["sorts"]:
        assert set(sort) == {"id", "elements"}
        assert sort["id"] and sort["elements"] and len(sort["elements"]) == len(sorts[sort["id"]])
        assert all(isinstance(element, str) and element for element in sort["elements"])
    for relation in raw["relations"]:
        assert set(relation) == {"id", "sorts", "tuples"}
        assert len({tuple(row) for row in relation["tuples"]}) == len(relation["tuples"])
        for row in relation["tuples"]:
            assert len(row) == len(relation["sorts"])
            assert all(element in sorts[sort] for element, sort in zip(row, relation["sorts"]))
    for operation in raw["operations"]:
        assert set(operation) == {"id", "inputs", "output", "table"}
        tuples = {tuple(row["args"]) for row in operation["table"]}
        assert len(tuples) == len(operation["table"])
        assert tuples == set(product(*(sorts[sort] for sort in operation["inputs"])))
        for row in operation["table"]:
            assert set(row) == {"args", "value"} and row["value"] in sorts[operation["output"]]
    for task in raw["tasks"]:
        assert set(task) == {"id", "variables", "expression"}
        assert len({variable["id"] for variable in task["variables"]}) == len(task["variables"])
        for variable in task["variables"]:
            assert set(variable) in ({"id", "sort"}, {"id", "subsets"})
            assert variable.get("sort", variable.get("subsets")) in sorts


def self_check(fixtures=None):
    """Check all task assignments, both literal edits, and the loop directly."""
    fixtures = fixture_suite() if fixtures is None else fixtures
    expected = expected_suite()
    assignment_count = 0
    for name, raw in fixtures.items():
        _check_raw_tables(raw)
        evaluator = _RawTaskEvaluator(raw)
        assert len(raw["tasks"]) == len(expected[name]), name
        for task, specification in zip(raw["tasks"], expected[name]):
            answers = evaluator.answers(task)
            assert task["id"] == specification["task"], (name, task["id"])
            assert len(answers) == specification["cases"], (name, task["id"])
            assert _histogram(answers) == specification["answer_counts"], (name, task["id"], _histogram(answers))
            assignment_count += len(answers)
    original = deepcopy(fixtures["circle"])
    original["relations"][0]["tuples"].remove([_element(2), _attribute(6)])
    assert original == fixtures["circle_flip"]
    original = deepcopy(fixtures["loop5"])
    edited = next(row for row in original["operations"][0]["table"]
                  if row["args"] == [_element(1), _element(1)])
    assert edited["value"] == _element(0)
    edited["value"] = _element(1)
    assert original == fixtures["latin_flip"]
    for name in ("c5", "loop5"):
        raw = fixtures[name]
        elements = raw["sorts"][0]["elements"]
        values = {tuple(row["args"]): row["value"] for row in raw["operations"][0]["table"]}
        target = set(elements)
        for element in elements:
            assert {values[(element, other)] for other in elements} == target
            assert {values[(other, element)] for other in elements} == target
            assert values[(_element(0), element)] == element
            assert values[(element, _element(0))] == element
        if name == "c5":
            assert all(values[(_element(a), _element(b))] == _element((a + b) % 5)
                       for a, b in product(range(5), repeat=2))
        else:
            a, b, c = _element(1), _element(1), _element(2)
            assert values[(values[(a, b)], c)] == _element(2)
            assert values[(a, values[(b, c)])] == _element(4)
    return {"fixtures": len(fixtures), "tasks": sum(len(raw["tasks"]) for raw in fixtures.values()), "assignments": assignment_count}


def main():
    parser = argparse.ArgumentParser(description="Write the twelve declared uniform-schema Q55 request-02 control inputs.")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent, help="Destination for inputs/ and test_inputs.json.")
    parser.add_argument("--check", action="store_true", help="Check all fixture tasks without writing files.")
    arguments = parser.parse_args()
    fixtures = fixture_suite()
    checked = self_check(fixtures)
    if not arguments.check:
        destination = arguments.out.resolve()
        input_directory = destination / "inputs"
        input_directory.mkdir(parents=True, exist_ok=True)
        for name, raw in fixtures.items():
            (input_directory / f"{name}.json").write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        expectations = expected_suite()
        manifest = {
            "interpretation": {
                "elements": "First-sort aa10, aa11, ... denote fixture indices 0, 1, ...; for z6 and z4 these are residues.",
                "circle": "Points 0 and 1 are minimal; points 2 and 3 are maximal; each minimal point is below each maximal point.",
                "circle_columns": [[], [2], [3], [2, 3], [0, 2, 3], [1, 2, 3], [0, 1, 2, 3]],
                "sierpinski_columns": [[], [1], [0, 1]],
                "circle_flip": "Remove exactly [aa12,ab06], the maximal point indexed 2 from the full column; all declarations and tasks remain identical.",
                "graphs": "path4 uses 0-1-2-3; square4 closes 3-0; diagonal4 adds 0-2; k23 has parts {0,1} and {2,3,4}.",
                "c5": "The single operation is addition modulo 5, encoded only as a finite table.",
                "loop5_construction": "Enumerate reduced Latin tables of order 5 in lexicographic permutation-row order, beginning with row 0 = [0,1,2,3,4] and requiring row a to begin with a. Reject a row if any column repeats a value. Select the first completed table with an associativity failure. This finite search enumerates every reduced Latin table once.",
                "loop5_table": _nonassociative_loop5_table(),
                "loop5_associativity_witness": {"a": 1, "b": 1, "c": 2, "left": 2, "right": 4},
                "latin_flip": "Change exactly one operation value in loop5: args [aa11,aa11] changes from aa10 to aa11. Every other declaration, argument tuple, value, and task remains identical.",
                "translation_closure": "L_a(x)=a*x. L_a composed with L_b equals L_(a*b) for all a,b exactly when a*(b*x)=(a*b)*x for every a,b,x. This is a finite function equality test, not a general Reidemeister theorem.",
            },
            "fixtures": [{"input": f"inputs/{name}.json", "tasks": expectations[name]} for name in fixtures],
            "checked": checked,
        }
        (destination / "test_inputs.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(checked, sort_keys=True))


if __name__ == "__main__":
    main()
