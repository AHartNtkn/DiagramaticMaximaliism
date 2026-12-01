"""Exact equations of all finite conjugacy-saturated permutation algebras.

An equation is [left, right]; a term is a variable string or [left, right].
The binary operation is p ▷ q = p q p^-1.  Free reduction decides universal
equations.  A nonidentity reduced difference word has a finite permutation
countermodel, constructed by a path of partial bijections and completion.

For small equations a disclosed search on permutations of two or three tokens
can produce a smaller certificate.  It does not affect the decision theorem.
`limit` bounds the number of matchings constructed during conjugacy saturation.
Exceeding it raises ResourceLimitError and supplies no validity verdict.
With limit=None the finite procedure has no imposed cardinality cutoff.
No synthesizer module is imported.
"""

import argparse
from collections import deque
from itertools import permutations, product
import json
import sys


class ResourceLimitError(RuntimeError):
    """The requested finite witness exceeded a computational budget."""


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(value, fields):
    _need(type(value) is dict and set(value) == set(fields), "incorrect record fields")


def _reduce(word):
    result = []
    for name, sign in word:
        if result and result[-1] == (name, -sign):
            result.pop()
        else:
            result.append((name, sign))
    return result


def _inverse_word(word):
    return [(name, -sign) for name, sign in reversed(word)]


def _word(term):
    stack, values, active, variables = [(term, False)], [], set(), {}
    while stack:
        node, exiting = stack.pop()
        if type(node) is str:
            variables.setdefault(node, None)
            values.append([(node, 1)])
        elif not exiting:
            _need(type(node) is list and len(node) == 2,
                  "a term is a variable string or a binary application")
            _need(id(node) not in active, "cyclic term")
            active.add(id(node))
            stack.extend(((node, True), (node[1], False), (node[0], False)))
        else:
            right, left = values.pop(), values.pop()
            active.remove(id(node))
            values.append(_reduce(left + right + _inverse_word(left)))
    _need(len(values) == 1, "term traversal failed")
    return values[0], list(variables)


def _parse(equation):
    _need(type(equation) is list and len(equation) == 2, "an equation has two terms")
    left, lv = _word(equation[0])
    right, rv = _word(equation[1])
    variables = list(dict.fromkeys(lv + rv))
    return left, right, _reduce(left + _inverse_word(right)), variables


def _compose(p, q):
    return tuple(p[q[i]] for i in range(len(p)))


def _inverse(p):
    result = [0] * len(p)
    for i, j in enumerate(p):
        result[j] = i
    return tuple(result)


def _conjugate(p, q):
    return _compose(p, _compose(q, _inverse(p)))


def _evaluate(term, assignment):
    stack, values = [(term, False)], []
    while stack:
        node, exiting = stack.pop()
        if type(node) is str:
            values.append(assignment[node])
        elif not exiting:
            stack.extend(((node, True), (node[1], False), (node[0], False)))
        else:
            right, left = values.pop(), values.pop()
            values.append(_conjugate(left, right))
    return values[0]


def path_generators(word, variables):
    """A reduced k-letter word acts from vertex 0 to vertex k."""
    _need(type(word) is list and bool(word), "path witness needs a nonempty word")
    _need(all(type(letter) in {list, tuple} and len(letter) == 2
              and type(letter[0]) is str and type(letter[1]) is int
              and letter[1] in (-1, 1) for letter in word), "invalid signed letter")
    normalized = [tuple(letter) for letter in word]
    _need(_reduce(normalized) == normalized, "path word must be freely reduced")
    _need(type(variables) is list and all(type(v) is str for v in variables)
          and len(set(variables)) == len(variables), "distinct variable names required")
    _need({name for name, _ in normalized} <= set(variables), "path variables are incomplete")
    n = len(word) + 1
    partial = {name: [None] * n for name in variables}
    # Function products act on the rightmost letter first.
    for i, (name, sign) in enumerate(reversed(normalized)):
        source, target = (i, i + 1) if sign == 1 else (i + 1, i)
        row = partial[name]
        _need(row[source] in (None, target), "reduced path has a conflicting function edge")
        _need(all(j == source or value != target for j, value in enumerate(row)),
              "reduced path has a conflicting inverse edge")
        row[source] = target
    result = {}
    for name, row in partial.items():
        arguments = [i for i, value in enumerate(row) if value is None]
        outputs = [i for i in range(n) if i not in row]
        for source, target in zip(arguments, outputs):
            row[source] = target
        _need(sorted(row) == list(range(n)), "partial bijection did not extend")
        result[name] = tuple(row)
    point = 0
    for name, sign in reversed(normalized):
        p = result[name]
        point = p[point] if sign == 1 else _inverse(p)[point]
    _need(point == n - 1, "path word does not separate its endpoints")
    return result


def _check_limit(limit):
    _need(limit is None or (type(limit) is int and limit > 0),
          "limit must be a positive integer or null")


def _saturate(seeds, limit):
    _check_limit(limit)
    found = set(seeds)
    _need(bool(found), "at least one matching seed is required")
    if limit is not None and len(found) > limit:
        raise ResourceLimitError("initial matching seeds exceed the requested limit")
    actions = sorted(found | {_inverse(p) for p in found})
    queue = deque(sorted(found))
    while queue:
        q = queue.popleft()
        for p in actions:
            r = _conjugate(p, q)
            if r not in found:
                if limit is not None and len(found) >= limit:
                    raise ResourceLimitError("conjugacy saturation exceeds the requested limit")
                found.add(r)
                queue.append(r)
    return sorted(found)


def _matching(p):
    unused, digits = list(range(len(p))), []
    for target in p:
        _need(target in unused, "invalid permutation witness")
        digits.append(unused.index(target))
        unused.remove(target)
    return {"op": "matching", "digits": digits}


def _small_assignment(equation, variables):
    if len(variables) > 4:
        return None
    for degree in (2, 3):
        choices = list(permutations(range(degree)))
        for images in product(choices, repeat=len(variables)):
            assignment = dict(zip(variables, images))
            if _evaluate(equation[0], assignment) != _evaluate(equation[1], assignment):
                return assignment
    return None


def decide(equation, limit=None):
    """Decide an equation, constructing a finite native countercode when false."""
    _check_limit(limit)
    left, right, difference, variables = _parse(equation)
    if not difference:
        result = {
            "decision": "valid", "scope": "all finite conjugacy-saturated permutation algebras",
            "proof": {"rule": "free_group_reduction",
                      "left_word": [list(x) for x in left],
                      "right_word": [list(x) for x in right]},
        }
    else:
        assignment = _small_assignment(equation, variables)
        method = "permutation_search_degree_at_most_three"
        if assignment is None:
            assignment = path_generators(difference, variables)
            method = "reduced_word_path"
        seeds = sorted(set(assignment.values()))
        universe = _saturate(seeds, limit)
        index = {p: i for i, p in enumerate(universe)}
        left_value, right_value = [_evaluate(term, assignment) for term in equation]
        _need(left_value != right_value, "permutation assignment does not refute the equation")
        result = {
            "decision": "invalid", "scope": "all finite conjugacy-saturated permutation algebras",
            "countercode": {"op": "conjugate",
                            "child": {"op": "saturate", "children": [_matching(p) for p in seeds]},
                            "order": list(range(len(universe)))},
            "assignment": {name: index[p] for name, p in assignment.items()},
            "left_value": index[left_value], "right_value": index[right_value],
            "witness": {"construction": method, "degree": len(seeds[0]),
                        "difference_word": [list(x) for x in difference]},
        }
    verify(equation, result, limit)
    return result


def _read_matching(term):
    _fields(term, ("op", "digits"))
    _need(term["op"] == "matching" and type(term["digits"]) is list, "matching digits required")
    unused, values = list(range(len(term["digits"]))), []
    for digit in term["digits"]:
        _need(type(digit) is int and 0 <= digit < len(unused), "invalid matching digit")
        values.append(unused.pop(digit))
    return tuple(values)


def _read_countercode(term, limit):
    _fields(term, ("op", "child", "order"))
    _need(term["op"] == "conjugate", "conjugation countercode required")
    child = term["child"]
    _fields(child, ("op", "children"))
    _need(child["op"] == "saturate" and type(child["children"]) is list and child["children"],
          "nonempty saturation seeds required")
    seeds = [_read_matching(t) for t in child["children"]]
    degree = len(seeds[0])
    _need(degree > 0 and all(len(p) == degree for p in seeds)
          and len(set(seeds)) == len(seeds), "seed degrees or identities disagree")
    universe = _saturate(seeds, limit)
    order = term["order"]
    _need(type(order) is list and all(type(i) is int for i in order)
          and sorted(order) == list(range(len(universe))), "invalid matching-set order")
    return [universe[i] for i in order], degree


def verify(equation, result, limit=None):
    """Verify free reduction or reconstruct the finite matching counterexample."""
    _check_limit(limit)
    left, right, difference, variables = _parse(equation)
    _need(type(result) is dict and type(result.get("decision")) is str
          and result["decision"] in {"valid", "invalid"}, "unknown equation certificate")
    _need(result.get("scope") == "all finite conjugacy-saturated permutation algebras",
          "incorrect universal scope")
    if result["decision"] == "valid":
        _fields(result, ("decision", "scope", "proof"))
        proof = result["proof"]
        _fields(proof, ("rule", "left_word", "right_word"))
        _need(proof["rule"] == "free_group_reduction"
              and proof["left_word"] == [list(x) for x in left]
              and proof["right_word"] == [list(x) for x in right]
              and not difference, "free group reduction does not establish the equation")
    else:
        _fields(result, ("decision", "scope", "countercode", "assignment",
                         "left_value", "right_value", "witness"))
        universe, degree = _read_countercode(result["countercode"], limit)
        assignment = result["assignment"]
        _need(type(assignment) is dict and set(assignment) == set(variables), "incorrect variables")
        _need(all(type(i) is int and 0 <= i < len(universe) for i in assignment.values()),
              "assignment is not in the native universe")
        images = {name: universe[i] for name, i in assignment.items()}
        values = [_evaluate(term, images) for term in equation]
        _need(type(result["left_value"]) is int and type(result["right_value"]) is int
              and result["left_value"] == universe.index(values[0])
              and result["right_value"] == universe.index(values[1])
              and values[0] != values[1], "native evaluation does not refute the equation")
        witness = result["witness"]
        _fields(witness, ("construction", "degree", "difference_word"))
        _need(type(witness["degree"]) is int and witness["degree"] == degree
              and witness["difference_word"] == [list(x) for x in difference],
              "witness data disagree with the equation")
        if witness["construction"] == "reduced_word_path":
            _need(images == path_generators(difference, variables), "path witness has different generators")
        elif witness["construction"] == "permutation_search_degree_at_most_three":
            _need(degree in (2, 3) and len(variables) <= 4, "small-witness scope exceeded")
        else:
            raise ValueError("unknown counterexample construction")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("equation", nargs="?", help="JSON equation file; stdin when omitted")
    parser.add_argument("--limit", type=int, help="maximum saturated matchings; no limit when omitted")
    args = parser.parse_args()
    if args.equation:
        with open(args.equation, encoding="utf-8") as handle:
            equation = json.load(handle)
    else:
        equation = json.load(sys.stdin)
    try:
        result = decide(equation, args.limit)
    except ResourceLimitError as error:
        print(json.dumps({"status": "resource_limit", "reason": str(error), "decision": None}))
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
