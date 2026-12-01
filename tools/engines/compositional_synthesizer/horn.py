"""Complete Horn decision and finite countercodes for matching families.

A term is a variable string or [left, right].  A clause is
{"premises": [[left, right], ...], "conclusion": [left, right]}.
Variables are universally quantified over one nonempty finite set.  Its binary
operation has a permutation in every row.  With pointed=True the diagonal is
also fixed.  This module does not decide Horn validity for conjugation subtypes,
arbitrary relations, additional operation symbols, or fixed cardinalities.

The decision procedure and certificate verifier import no synthesizer modules.
The countercode uses the public family/matching/fix syntax, constructed here
directly from partial injections.  See PROOFS.md for the finite-model theorem.
"""

import argparse
import json
import sys


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(value, names):
    _need(type(value) is dict and set(value) == set(names), "incorrect record fields")


def _index(value, size):
    _need(type(value) is int and 0 <= value < size, "invalid finite index")
    return value


def _compile(clause, pointed):
    _need(type(pointed) is bool, "pointed must be Boolean")
    _fields(clause, ("premises", "conclusion"))
    _need(type(clause["premises"]) is list, "premises must be a list")
    equations = clause["premises"] + [clause["conclusion"]]
    _need(all(type(eq) is list and len(eq) == 2 for eq in equations),
          "each equation must have two terms")
    nodes, known = [], {}

    def intern(term):
        stack, values, active = [(term, False)], [], set()
        while stack:
            node, exiting = stack.pop()
            if type(node) is str:
                key = ("var", node)
            elif not exiting:
                _need(type(node) is list and len(node) == 2,
                      "a term is a variable string or a binary application")
                _need(id(node) not in active, "cyclic term")
                active.add(id(node))
                stack.extend(((node, True), (node[1], False), (node[0], False)))
                continue
            else:
                right, left = values.pop(), values.pop()
                active.remove(id(node))
                key = ("app", left, right)
            if key not in known:
                known[key] = len(nodes)
                nodes.append(list(key))
            values.append(known[key])
        _need(len(values) == 1, "term traversal failed")
        return values[0]

    roots = [[intern(left), intern(right)] for left, right in equations]
    triples = [(node[1], node[2], i) for i, node in enumerate(nodes) if node[0] == "app"]
    if pointed:
        triples.extend((i, i, i) for i in range(len(nodes)))
    return nodes, roots[:-1], roots[-1], triples


class _Equivalence:
    def __init__(self, size):
        self.parent = list(range(size))

    def find(self, value):
        while self.parent[value] != value:
            self.parent[value] = self.parent[self.parent[value]]
            value = self.parent[value]
        return value

    def merge(self, left, right):
        left, right = self.find(left), self.find(right)
        if left == right:
            return False
        lower, higher = sorted((left, right))
        self.parent[higher] = lower
        return True

    def classes(self):
        roots = [self.find(i) for i in range(len(self.parent))]
        numbering = {root: i for i, root in enumerate(sorted(set(roots)))}
        return [numbering[root] for root in roots]


def _derive(nodes, premises, triples):
    eq = _Equivalence(len(nodes))
    steps = []
    for i, (left, right) in enumerate(premises):
        if eq.merge(left, right):
            steps.append({"rule": "premise", "index": i, "merge": [left, right]})
    while True:
        changed, functional, injective = False, {}, {}
        for i, (a, b, c) in enumerate(triples):
            key = (eq.find(a), eq.find(b))
            if key in functional:
                j = functional[key]
                previous = triples[j]
                if eq.merge(previous[2], c):
                    steps.append({"rule": "functionality", "triples": [j, i],
                                  "merge": [previous[2], c]})
                    changed = True
            functional[key] = i
            key = (eq.find(a), eq.find(c))
            if key in injective:
                j = injective[key]
                previous = triples[j]
                if eq.merge(previous[1], b):
                    steps.append({"rule": "row_injectivity", "triples": [j, i],
                                  "merge": [previous[1], b]})
                    changed = True
            injective[key] = i
        if not changed:
            return eq.classes(), steps


def _matching(values):
    unused, digits = list(range(len(values))), []
    for value in values:
        _need(value in unused, "constructed row is not a permutation")
        digits.append(unused.index(value))
        unused.remove(value)
    return {"op": "matching", "digits": digits}


def _countercode(table, pointed):
    children, n = [], len(table)
    for a, row in enumerate(table):
        if pointed:
            _need(row[a] == a, "constructed row does not fix its index")
            rest = [i for i in range(n) if i != a]
            restricted = [rest.index(row[i]) for i in rest]
            children.append({"op": "fix", "point": a, "child": _matching(restricted)})
        else:
            children.append(_matching(row))
    return {"op": "family", "children": children}


def _extend(classes, triples):
    n = max(classes) + 1
    table = [[None] * n for _ in range(n)]
    for a, b, c in triples:
        a, b, c = classes[a], classes[b], classes[c]
        _need(table[a][b] is None or table[a][b] == c,
              "equivalence closure failed functionality")
        table[a][b] = c
    for row in table:
        defined = [value for value in row if value is not None]
        _need(len(set(defined)) == len(defined), "equivalence closure failed row injectivity")
        unused_inputs = [i for i, value in enumerate(row) if value is None]
        unused_outputs = [i for i in range(n) if i not in defined]
        _need(len(unused_inputs) == len(unused_outputs), "partial injection has unequal complements")
        for argument, value in zip(unused_inputs, unused_outputs):
            row[argument] = value
    return table


def _evaluate(term, assignment, table):
    """Read the original syntax independently of the equivalence derivation."""
    stack, values = [(term, False)], []
    while stack:
        node, exiting = stack.pop()
        if type(node) is str:
            values.append(assignment[node])
        elif not exiting:
            stack.extend(((node, True), (node[1], False), (node[0], False)))
        else:
            right, left = values.pop(), values.pop()
            values.append(table[left][right])
    return values[0]


def _equation_values(clause, assignment, table):
    return [
        [_evaluate(left, assignment, table), _evaluate(right, assignment, table)]
        for left, right in clause["premises"] + [clause["conclusion"]]
    ]


def decide(clause, pointed=False):
    """Return a replayable proof or a complete finite matching countercode."""
    nodes, premises, conclusion, triples = _compile(clause, pointed)
    classes, steps = _derive(nodes, premises, triples)
    if classes[conclusion[0]] == classes[conclusion[1]]:
        result = {
            "decision": "valid", "pointed": pointed,
            "proof": {"subterms": nodes, "premises": premises, "conclusion": conclusion,
                      "classes": classes, "steps": steps},
        }
    else:
        table = _extend(classes, triples)
        assignment = {node[1]: classes[i] for i, node in enumerate(nodes) if node[0] == "var"}
        values = _equation_values(clause, assignment, table)
        _need(all(left == right for left, right in values[:-1]), "countermodel violates a premise")
        _need(values[-1][0] != values[-1][1], "countermodel does not refute the conclusion")
        result = {
            "decision": "invalid", "pointed": pointed,
            "countercode": _countercode(table, pointed), "assignment": assignment,
            "premise_values": values[:-1], "conclusion_values": values[-1],
        }
    verify(clause, result)
    return result


def _read_matching(term):
    _fields(term, ("op", "digits"))
    _need(term["op"] == "matching" and type(term["digits"]) is list,
          "countercode requires matching digits")
    unused, values = list(range(len(term["digits"]))), []
    for digit in term["digits"]:
        values.append(unused.pop(_index(digit, len(unused))))
    return values


def _read_countercode(term, pointed):
    _fields(term, ("op", "children"))
    _need(term["op"] == "family" and type(term["children"]) is list and term["children"],
          "countercode requires a nonempty matching family")
    n = len(term["children"])
    table = []
    for a, child in enumerate(term["children"]):
        if pointed:
            _fields(child, ("op", "point", "child"))
            _need(child["op"] == "fix" and type(child["point"]) is int and child["point"] == a,
                  "fixed row has an incorrect point")
            permutation = _read_matching(child["child"])
            _need(len(permutation) == n - 1, "fixed matching has the wrong degree")
            rest = [i for i in range(n) if i != a]
            row = [a] * n
            for position, argument in enumerate(rest):
                row[argument] = rest[permutation[position]]
        else:
            row = _read_matching(child)
            _need(len(row) == n, "matching family is not a homogeneous operation")
        table.append(row)
    return table


def verify(clause, result):
    """Replay a proof or evaluate a native countercode without rerunning decide."""
    _need(type(result) is dict and result.get("decision") in {"valid", "invalid"},
          "unknown Horn certificate decision")
    _need(type(result.get("pointed")) is bool, "certificate lacks its pointed scope")
    pointed = result["pointed"]
    nodes, premises, conclusion, triples = _compile(clause, pointed)
    if result["decision"] == "valid":
        _fields(result, ("decision", "pointed", "proof"))
        proof = result["proof"]
        _fields(proof, ("subterms", "premises", "conclusion", "classes", "steps"))
        _need(proof["subterms"] == nodes and proof["premises"] == premises
              and proof["conclusion"] == conclusion, "proof refers to a different clause")
        _need(type(proof["steps"]) is list, "proof steps must be a list")
        eq = _Equivalence(len(nodes))
        for step in proof["steps"]:
            _need(type(step) is dict, "malformed proof step")
            rule = step.get("rule")
            if rule == "premise":
                _fields(step, ("rule", "index", "merge"))
                pair = premises[_index(step["index"], len(premises))]
            elif rule in {"functionality", "row_injectivity"}:
                _fields(step, ("rule", "triples", "merge"))
                _need(type(step["triples"]) is list and len(step["triples"]) == 2,
                      "proof step needs two incidence triples")
                a, b = [triples[_index(i, len(triples))] for i in step["triples"]]
                _need(eq.find(a[0]) == eq.find(b[0]), "proof step has unequal row indices")
                if rule == "functionality":
                    _need(eq.find(a[1]) == eq.find(b[1]), "functionality arguments are unequal")
                    pair = [a[2], b[2]]
                else:
                    _need(eq.find(a[2]) == eq.find(b[2]), "cancellation outputs are unequal")
                    pair = [a[1], b[1]]
            else:
                raise ValueError("unknown Horn inference rule")
            _need(step["merge"] == pair, "proof step merges an unjustified pair")
            eq.merge(*pair)
        _need(proof["classes"] == eq.classes(), "claimed equivalence differs from the derivation")
        _need(eq.find(conclusion[0]) == eq.find(conclusion[1]), "proof does not establish the conclusion")
    else:
        _fields(result, ("decision", "pointed", "countercode", "assignment",
                         "premise_values", "conclusion_values"))
        table = _read_countercode(result["countercode"], pointed)
        assignment = result["assignment"]
        variables = {node[1] for node in nodes if node[0] == "var"}
        _need(type(assignment) is dict and set(assignment) == variables,
              "countermodel assignment has incorrect variables")
        for value in assignment.values():
            _index(value, len(table))
        values = _equation_values(clause, assignment, table)
        _need(result["premise_values"] == values[:-1] and result["conclusion_values"] == values[-1],
              "reported equation values disagree with native evaluation")
        _need(all(left == right for left, right in values[:-1]), "countercode violates a premise")
        _need(values[-1][0] != values[-1][1], "countercode satisfies the conclusion")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clause", nargs="?", help="JSON clause file; read stdin when omitted")
    parser.add_argument("--pointed", action="store_true", help="require a fixed diagonal")
    args = parser.parse_args()
    if args.clause:
        with open(args.clause, encoding="utf-8") as handle:
            clause = json.load(handle)
    else:
        clause = json.load(sys.stdin)
    print(json.dumps(decide(clause, args.pointed), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
