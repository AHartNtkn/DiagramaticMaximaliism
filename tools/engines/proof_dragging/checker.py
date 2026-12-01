#!/usr/bin/env python3
"""Independent, standard-library-only verifier for the Q71 frozen protocol.

The calculus passed with --spec is trusted mathematical input. Certificates
cannot supply rules. Every candidate, reverse witness, page and trace hash is
recomputed. Importing this file requires no sibling files or packages.
"""

import argparse
import copy
from fractions import Fraction
import hashlib
import json
import re
import sys


# Rational numerators and denominators are arbitrary-precision decimal strings.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

MAX_INTEGER = 9007199254740991
MAX_RANGE = 10000
RESERVED = frozenset(("?facts", "?palette", "?config"))
BUILTIN_SORTS = frozenset(("$text", "$int", "$z", "$any"))
DECIMAL = re.compile(r"(?:0|-[1-9][0-9]*|[1-9][0-9]*)\Z")
BINDERS = frozenset(("map", "filter", "all", "any"))
ARITIES = {
    "get": (2, 2), "len": (1, 1), "slice": (2, 3), "concat": (0, None),
    "append": (2, 2), "set": (3, 3), "removeAt": (2, 2), "indexOf": (2, 2),
    "range": (1, 1), "sort": (1, 1), "unique": (1, 1), "flatten": (1, 1),
    "contains": (2, 2), "eq": (2, 2), "ne": (2, 2), "and": (0, None),
    "or": (0, None), "not": (1, 1), "if": (3, 3), "add": (2, 2),
    "sub": (2, 2), "mul": (2, 2), "neg": (1, 1), "lt": (2, 2),
    "le": (2, 2), "gt": (2, 2), "ge": (2, 2), "min": (1, None),
    "max": (1, None), "sum": (1, 1), "strcat": (0, None), "tag": (1, 1),
    "isq": (1, 1), "qadd": (2, 2), "qsub": (2, 2), "qmul": (2, 2),
    "qdiv": (2, 2), "qcmp": (2, 2), "walk": (1, 1),
    "map": (1, 1), "filter": (1, 1), "all": (1, 1), "any": (1, 1),
}


class CheckError(ValueError):
    """A malformed input, undefined DSL expression, or invalid certificate."""


class ResourceLimit(ValueError):
    """An explicit runtime obstruction, never an excluded rule instance."""


def _need(condition, message):
    if not condition:
        raise CheckError(message)


def _lex(value):
    """Native JavaScript strings compare UTF-16 code units."""
    try:
        return value.encode("utf-16-be")
    except (AttributeError, UnicodeError) as exc:
        raise CheckError("string has an unpaired surrogate") from exc


def _safe_integer(value):
    return type(value) is int and -MAX_INTEGER <= value <= MAX_INTEGER


def _json_tree(value, active):
    if value is None or type(value) is bool:
        return value
    if type(value) is int:
        _need(_safe_integer(value), "JSON integer is outside the safe range")
        return value
    if type(value) is str:
        _lex(value)
        return value
    _need(type(value) in (list, dict), "only JSON values without floats are permitted")
    ident = id(value)
    _need(ident not in active, "cyclic values are not JSON")
    active.add(ident)
    try:
        if type(value) is list:
            return [_json_tree(item, active) for item in value]
        _need(all(type(k) is str for k in value), "JSON property names must be strings")
        return {key: _json_tree(value[key], active) for key in sorted(value, key=_lex)}
    finally:
        active.remove(ident)


def canonical(value):
    """Canonical UTF-8 JSON text, with UTF-16-sorted property names."""
    try:
        value = _json_tree(value, set())
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except (RecursionError, OverflowError) as exc:
        raise ResourceLimit("resource limit: JSON structure exceeds this runtime's finite representation") from exc


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def _equal(left, right):
    # Python's True == 1 must never become equality in the calculus.
    return canonical(left) == canonical(right)


def _array(value):
    _need(type(value) is list, "operation requires an array")
    return value


def _integer(value):
    _need(_safe_integer(value), "operation requires a safe integer")
    return value


def _boolean(value):
    _need(type(value) is bool, "operation requires a Boolean")
    return value


def _index(value, length, endpoint=False):
    value = _integer(value)
    _need(0 <= value < length or (endpoint and value == length), "array index is out of bounds")
    return value


def _variable(value):
    return type(value) is str and len(value) > 1 and value.startswith("?")


def _operation(expr):
    _need(type(expr) is dict, "expression must be an operation")
    name = expr.get("op")
    _need(type(name) is str and name in ARITIES, "unknown operation")
    expected = {"op", "args", "bind", "body"} if name in BINDERS else {"op", "args"}
    _need(set(expr) == expected, "operation has missing or unexpected fields")
    args = _array(expr["args"])
    lower, upper = ARITIES[name]
    _need(len(args) >= lower and (upper is None or len(args) <= upper), "operation has invalid arity")
    if name in BINDERS:
        _need(_variable(expr["bind"]) and expr["bind"] not in RESERVED, "invalid or immutable binder")
    return name, args


def _validate_expr(expr):
    if type(expr) is dict:
        name, args = _operation(expr)
        for arg in args:
            _validate_expr(arg)
        if name in BINDERS:
            _validate_expr(expr["body"])
    elif type(expr) is list:
        for item in expr:
            _validate_expr(item)
    else:
        canonical(expr)


def _rational(value):
    _need(type(value) is list and len(value) == 3 and value[0] == "q", "expected a canonical rational")
    numerator, denominator = value[1:]
    _need(type(numerator) is str and type(denominator) is str and
          DECIMAL.fullmatch(numerator) is not None and DECIMAL.fullmatch(denominator) is not None,
          "rational arguments must be canonical decimal strings")
    a, b = int(numerator), int(denominator)
    _need(b > 0, "rational denominator must be positive")
    result = Fraction(a, b)
    _need(result.numerator == a and result.denominator == b, "rational is not reduced")
    return result


def _as_rational(value):
    return ["q", str(value.numerator), str(value.denominator)]


def _is_rational(value):
    try:
        _rational(value)
        return True
    except CheckError:
        return False


def _constructor(value):
    return type(value) is list and len(value) > 0 and type(value[0]) is str


def _walk(value):
    result = []
    if type(value) is list:
        if _constructor(value):
            result.append(value)
        for item in value:
            if type(item) is list:
                result.extend(_walk(item))
    return result


def evaluate(expr, env):
    """Evaluate the finite DSL without eval, imports, callbacks or mutation."""
    _need(type(env) is dict, "environment must be a dictionary")
    if type(expr) is str:
        _lex(expr)
        if expr.startswith("?"):
            _need(expr in env, "unbound expression variable: " + expr)
            canonical(env[expr])
            return copy.deepcopy(env[expr])
        return expr
    if type(expr) is list:
        return [evaluate(item, env) for item in expr]
    if type(expr) is not dict:
        canonical(expr)
        return expr
    name, args = _operation(expr)
    if name in ("and", "or"):
        for arg in args:
            value = _boolean(evaluate(arg, env))
            if name == "and" and not value:
                return False
            if name == "or" and value:
                return True
        return name == "and"
    if name == "if":
        condition = _boolean(evaluate(args[0], env))
        return evaluate(args[1] if condition else args[2], env)
    if name in BINDERS:
        source = _array(evaluate(args[0], env))
        result = []
        for item in source:
            local = dict(env)
            local[expr["bind"]] = item
            value = evaluate(expr["body"], local)
            if name == "map":
                result.append(value)
            else:
                value = _boolean(value)
                if name == "filter" and value:
                    result.append(item)
                elif name == "all" and not value:
                    return False
                elif name == "any" and value:
                    return True
        if name in ("map", "filter"):
            return result
        return name == "all"
    values = [evaluate(arg, env) for arg in args]
    if name == "get":
        source = _array(values[0])
        return source[_index(values[1], len(source))]
    if name == "len":
        return _integer(len(_array(values[0])))
    if name == "slice":
        source = _array(values[0])
        start = _index(values[1], len(source), endpoint=True)
        end = _index(values[2], len(source), endpoint=True) if len(values) == 3 else len(source)
        _need(start <= end, "slice start exceeds end")
        return source[start:end]
    if name == "concat":
        result = []
        for source in values:
            result.extend(_array(source))
        return result
    if name == "append":
        return _array(values[0]) + [values[1]]
    if name == "set":
        source = list(_array(values[0]))
        source[_index(values[1], len(source))] = values[2]
        return source
    if name == "removeAt":
        source = list(_array(values[0]))
        del source[_index(values[1], len(source))]
        return source
    if name in ("indexOf", "contains"):
        source = _array(values[0])
        found = next((i for i, item in enumerate(source) if _equal(item, values[1])), -1)
        return found if name == "indexOf" else found != -1
    if name == "range":
        size = _integer(values[0])
        _need(size >= 0, "range size must be nonnegative")
        if size > MAX_RANGE:
            raise ResourceLimit("resource limit: range length exceeds " + str(MAX_RANGE))
        return list(range(size))
    if name in ("sort", "unique"):
        source = sorted(_array(values[0]), key=lambda value: _lex(canonical(value)))
        if name == "sort":
            return source
        result = []
        for item in source:
            if not result or not _equal(result[-1], item):
                result.append(item)
        return result
    if name == "flatten":
        result = []
        for item in _array(values[0]):
            result.extend(_array(item))
        return result
    if name in ("eq", "ne"):
        equal = _equal(values[0], values[1])
        return equal if name == "eq" else not equal
    if name == "not":
        return not _boolean(values[0])
    if name in ("add", "sub", "mul", "neg", "lt", "le", "gt", "ge", "min", "max"):
        numbers = [_integer(value) for value in values]
        if name == "add":
            return _integer(numbers[0] + numbers[1])
        if name == "sub":
            return _integer(numbers[0] - numbers[1])
        if name == "mul":
            return _integer(numbers[0] * numbers[1])
        if name == "neg":
            return _integer(-numbers[0])
        if name == "lt":
            return numbers[0] < numbers[1]
        if name == "le":
            return numbers[0] <= numbers[1]
        if name == "gt":
            return numbers[0] > numbers[1]
        if name == "ge":
            return numbers[0] >= numbers[1]
        return min(numbers) if name == "min" else max(numbers)
    if name == "sum":
        total = 0
        for value in _array(values[0]):
            total = _integer(total + _integer(value))
        return total
    if name == "strcat":
        _need(all(type(value) is str for value in values), "strcat requires strings")
        return "".join(values)
    if name == "tag":
        return values[0][0] if type(values[0]) is list and values[0] else ""
    if name == "isq":
        return _is_rational(values[0])
    if name in ("qadd", "qsub", "qmul", "qdiv", "qcmp"):
        left, right = (_rational(value) for value in values)
        if name == "qcmp":
            return (left > right) - (left < right)
        if name == "qadd":
            return _as_rational(left + right)
        if name == "qsub":
            return _as_rational(left - right)
        if name == "qmul":
            return _as_rational(left * right)
        _need(right != 0, "division by zero")
        return _as_rational(left / right)
    if name == "walk":
        return _walk(values[0])
    raise CheckError("unsupported operation")


def validate_term(spec, term, sort=None):
    """Return whether term satisfies a declared sort and rational normal form."""
    try:
        if sort is None:
            sort = spec["root_sort"]
        if sort == "$text":
            return type(term) is str and not term.startswith("?") and bool(_lex(term) or term == "")
        if sort == "$int":
            return _safe_integer(term)
        if sort == "$z":
            return type(term) is str and DECIMAL.fullmatch(term) is not None
        if sort == "$any" and type(term) is not list:
            return _safe_integer(term) or (type(term) is str and not term.startswith("?") and bool(_lex(term) or term == ""))
        if not _constructor(term):
            return False
        declaration = spec["signature"].get(term[0])
        if declaration is None or (sort != "$any" and declaration["result"] != sort):
            return False
        if term[0] == "q" and not _is_rational(term):
            return False
        if "args" in declaration:
            sorts = declaration["args"]
            return len(term) == len(sorts) + 1 and all(validate_term(spec, child, child_sort) for child, child_sort in zip(term[1:], sorts))
        return all(validate_term(spec, child, declaration["variadic"]) for child in term[1:])
    except ResourceLimit:
        raise
    except RecursionError as exc:
        raise ResourceLimit("resource limit: term validation exceeded Python's recursion limit") from exc
    except (KeyError, TypeError, CheckError):
        return False


def _pattern_variables(pattern):
    if _variable(pattern):
        return {pattern}
    if type(pattern) is list:
        _need(len(pattern) > 0 and type(pattern[0]) is str, "pattern arrays must be constructor patterns")
        result = set()
        for item in pattern:
            result.update(_pattern_variables(item))
        return result
    _need(type(pattern) is str or _safe_integer(pattern), "pattern is not a term or variable")
    _need(not (type(pattern) is str and pattern.startswith("?")), "empty pattern variable")
    return set()


def _named(value, message):
    _need(type(value) is str and len(value) > 0, message)
    _lex(value)


def validate_spec(spec):
    """Check the operational schema; additional documentation metadata is inert."""
    canonical(spec)
    _need(type(spec) is dict and spec.get("format") == "q71-calculus-v1", "invalid calculus format")
    for key in ("id", "name", "root_sort"):
        _named(spec.get(key), "missing or invalid calculus " + key)
    signature = spec.get("signature")
    _need(type(signature) is dict and len(signature) > 0, "signature must be a nonempty dictionary")
    result_sorts = set()
    for tag, declaration in signature.items():
        _named(tag, "invalid constructor tag")
        _need(not tag.startswith("?"), "constructor tags cannot be variables")
        _need(type(declaration) is dict, "invalid constructor declaration")
        _need(set(declaration) in ({"result", "args"}, {"result", "variadic"}), "constructor requires exactly one argument convention")
        result = declaration.get("result")
        _named(result, "invalid result sort")
        _need(not result.startswith("$"), "result sort cannot be a reserved sort")
        result_sorts.add(result)
    sorts = result_sorts | BUILTIN_SORTS
    _need(spec["root_sort"] in sorts, "unknown root sort")
    for tag, declaration in signature.items():
        if "args" in declaration:
            args = _array(declaration["args"])
            _need(all(type(arg) is str and arg in sorts for arg in args), "unknown argument sort")
        else:
            _need(type(declaration["variadic"]) is str and declaration["variadic"] in sorts, "unknown variadic sort")
        if tag == "q":
            _need(declaration.get("args") == ["$z", "$z"], "q requires two decimal-string arguments")
    rules = _array(spec.get("rules"))
    by_id = {}
    required = {"id", "lhs", "rhs", "params", "guards", "handle", "semantic", "search", "inverse"}
    for rule in rules:
        _need(type(rule) is dict and required <= set(rule), "rule is missing required fields")
        _named(rule["id"], "invalid rule id")
        _need(rule["id"] not in by_id, "duplicate rule id")
        by_id[rule["id"]] = rule
        _need(rule["semantic"] in ("equivalence", "refinement", "consequence"), "invalid semantic classification")
        _need(rule["search"] in ("invertible", "choice", "forward"), "invalid search classification")
        _need(rule["inverse"] is None or type(rule["inverse"]) is str, "invalid inverse id")
        variables = _pattern_variables(rule["lhs"])
        _need(not variables & RESERVED, "lhs cannot bind immutable problem data")
        for param in _array(rule["params"]):
            _need(type(param) is dict and set(param) == {"name", "values"}, "invalid parameter declaration")
            name = param["name"]
            _need(_variable(name) and name not in RESERVED and name not in variables, "parameter rebinds a variable or immutable input")
            variables.add(name)
            _validate_expr(param["values"])
        for guard in _array(rule["guards"]):
            _validate_expr(guard)
        for key in ("rhs", "handle", "evidence"):
            if key in rule:
                _validate_expr(rule[key])
    for rule in rules:
        if rule["inverse"] is not None:
            reverse = by_id.get(rule["inverse"])
            _need(reverse is not None and reverse["inverse"] == rule["id"], "inverse declarations must be reciprocal")
            _need(rule["semantic"] == reverse["semantic"] == "equivalence", "inverse rules must declare equivalence")
    ids = set()
    for problem in _array(spec.get("problems")):
        _need(type(problem) is dict and {"id", "name", "initial", "facts", "palette", "config"} <= set(problem), "problem is missing required fields")
        _named(problem["id"], "invalid problem id")
        _named(problem["name"], "invalid problem name")
        _need(problem["id"] not in ids, "duplicate problem id")
        ids.add(problem["id"])
        _need(validate_term(spec, problem["initial"]), "initial term fails the grammar")
        _need(("goal" in problem) != ("goal_test" in problem), "problem must have exactly one goal convention")
        if "goal" in problem:
            _need(validate_term(spec, problem["goal"]), "goal term fails the grammar")
        else:
            _validate_expr(problem["goal_test"])
        _array(problem["facts"])
        _array(problem["palette"])
        if "replay" in problem:
            _array(problem["replay"])
        if "description" in problem:
            _need(type(problem["description"]) is str, "problem description must be text")
    if "view" in spec:
        view = spec["view"]
        _need(type(view) is dict and view.get("kind") in ("tree", "rectangles"), "invalid declarative view")
        if view["kind"] == "rectangles":
            _need("items" in view, "rectangle view requires items")
            _validate_expr(view["items"])
        for key in ("width", "height"):
            if key in view:
                _need(_safe_integer(view[key]) and view[key] > 0, "view dimensions must be positive integers")
    return True


def _problem(spec, problem):
    problem_id = problem.get("id") if type(problem) is dict else problem
    _need(type(problem_id) is str, "problem must be an id or its trusted declaration")
    found = next((item for item in spec["problems"] if item["id"] == problem_id), None)
    _need(found is not None, "unknown problem id")
    if type(problem) is dict:
        _need(_equal(problem, found), "problem differs from the trusted calculus")
    return found


def _environment(problem):
    return {"?facts": problem["facts"], "?palette": problem["palette"], "?config": problem["config"]}


def _addresses(term, path=()):
    if _constructor(term):
        yield list(path), term
        for index, child in enumerate(term[1:], 1):
            yield from _addresses(child, path + (index,))


def _path(path):
    _need(type(path) is list and all(_safe_integer(index) and index >= 1 for index in path), "address must be an array of positive child indices")
    return path


def _at(term, path):
    for index in _path(path):
        _need(_constructor(term) and index < len(term), "address does not resolve")
        term = term[index]
    _need(_constructor(term), "handle must address a constructor subterm")
    return term


def _replace(term, path, replacement):
    if not path:
        return replacement
    result = list(term)
    result[path[0]] = _replace(term[path[0]], path[1:], replacement)
    return result


def _match(pattern, term, env):
    if _variable(pattern):
        if pattern in env:
            return _equal(env[pattern], term)
        env[pattern] = term
        return True
    if type(pattern) is list:
        return type(term) is list and len(pattern) == len(term) and all(_match(p, t, env) for p, t in zip(pattern, term))
    return _equal(pattern, term)


def _parameter_environments(params, env, values=(), selected=None):
    if selected is None:
        selected = {}
    if not params:
        yield env, list(values), selected
        return
    current = params[0]
    try:
        choices = _array(evaluate(current["values"], env))
    except CheckError:
        return
    for value in choices:
        updated = dict(env)
        updated[current["name"]] = value
        yield from _parameter_environments(params[1:], updated, values + (value,), {**selected, current["name"]: value})


def _raw_candidates(spec, problem, state, only_path=None, only_rule=None):
    result = []
    ids = set()
    if only_path is None:
        addresses = _addresses(state)
    else:
        try:
            addresses = [(only_path, _at(state, only_path))]
        except CheckError:
            return []
    rules = [rule for rule in spec["rules"] if only_rule is None or rule["id"] == only_rule]
    for path, before in addresses:
        for rule in rules:
            matched = _environment(problem)
            if not _match(rule["lhs"], before, matched):
                continue
            for env, values, parameters in _parameter_environments(rule["params"], matched):
                try:
                    if not all(_boolean(evaluate(guard, env)) for guard in rule["guards"]):
                        continue
                    after = evaluate(rule["rhs"], env)
                    successor = _replace(state, path, after)
                    if _equal(before, after) or not validate_term(spec, successor):
                        continue
                    relative = evaluate(rule["handle"], env)
                    _at(before, relative)
                    evidence = evaluate(rule.get("evidence", []), env)
                    ident = canonical([rule["id"], path, parameters])
                    target = {"id": ident, "rule": rule["id"], "path": path,
                              "handle": path + relative, "params": parameters,
                              "before": before, "after": after, "state": successor,
                              "semantic": rule["semantic"], "search": rule["search"],
                              "bidirectional": False, "evidence": evidence}
                    canonical(target)
                except CheckError:
                    continue
                _need(ident not in ids, "duplicate legal rule instance id")
                ids.add(ident)
                result.append(copy.deepcopy(target))
    return sorted(result, key=lambda target: _lex(target["id"]))


def _candidates(spec, problem, state):
    _need(validate_term(spec, state), "source term fails the grammar")
    result = _raw_candidates(spec, problem, state)
    rule_map = {rule["id"]: rule for rule in spec["rules"]}
    reverse_cache = {}
    for target in result:
        inverse = rule_map[target["rule"]]["inverse"]
        if inverse is None:
            continue
        reverse_key = canonical([target["state"], target["path"], inverse])
        if reverse_key not in reverse_cache:
            reverse_cache[reverse_key] = _raw_candidates(spec, problem, target["state"],
                                                         only_path=target["path"], only_rule=inverse)
        target["bidirectional"] = any(
            reverse["rule"] == inverse and reverse["path"] == target["path"] and
            _equal(reverse["before"], target["after"]) and
            _equal(reverse["after"], target["before"]) and _equal(reverse["state"], state)
            for reverse in reverse_cache[reverse_key]
        )
    return result


def candidates(spec, problem, state):
    validate_spec(spec)
    return _candidates(spec, _problem(spec, problem), state)


def _compile(spec, problem, state, handle, page):
    _need(validate_term(spec, state), "source term fails the grammar")
    _at(state, handle)
    _need(_safe_integer(page) and page >= 0, "page must be a nonnegative safe integer")
    matching = [target for target in _candidates(spec, problem, state) if _equal(target["handle"], handle)]
    pages = max(1, (len(matching) + 3) // 4)
    _need(page < pages, "page is out of range")
    visible = [{**target, "slot": slot, "point": [140 + 270 * slot, 490]}
               for slot, target in enumerate(matching[4 * page:4 * page + 4])]
    return {"format": "q71-targets-v1", "spec_digest": digest(spec),
            "problem": problem["id"], "state": copy.deepcopy(state),
            "handle": list(handle), "page": page, "total": len(matching),
            "pages": pages, "radius": 36, "targets": visible,
            "navigation": {"previous": page > 0, "next": page + 1 < pages}}


def compile_targets(spec, problem, state, handle, page=0):
    validate_spec(spec)
    return _compile(spec, _problem(spec, problem), state, handle, page)


def _independent(first, second):
    common = min(len(first), len(second))
    return first[:common] != second[:common]


def _canonical_derivation(spec, transitions):
    rules = {rule["id"]: rule for rule in spec["rules"]}
    letters = []
    for transition in _array(transitions):
        _need(type(transition) is dict and {"path", "before", "after", "rule", "bidirectional"} <= set(transition), "invalid canonical transition")
        path = _path(transition["path"])
        rule_id = transition["rule"]
        _need(type(rule_id) is str and rule_id in rules, "canonical transition has unknown rule")
        reversible = _boolean(transition["bidirectional"])
        before, after = transition["before"], transition["after"]
        _need(not _equal(before, after), "identity transitions are not letters")
        if reversible:
            inverse = rules[rule_id]["inverse"]
            _need(inverse is not None, "bidirectional transition has no declared inverse")
            if _lex(canonical(before)) < _lex(canonical(after)):
                key = canonical([path, [before, after], [rule_id, inverse]])
                sign = 1
            else:
                key = canonical([path, [after, before], [inverse, rule_id]])
                sign = -1
        else:
            key = canonical([path, before, after, rule_id])
            sign = 0
        letters.append({"key": key, "sign": sign, "path": list(path)})
    # A letter can pass precisely the independent letters preceding its inverse.
    changed = True
    while changed:
        changed = False
        for left in range(len(letters)):
            if not letters[left]["sign"]:
                continue
            for right in range(left + 1, len(letters)):
                a, b = letters[left], letters[right]
                if a["key"] == b["key"] and a["sign"] == -b["sign"]:
                    del letters[right]
                    del letters[left]
                    changed = True
                    break
                if not _independent(a["path"], b["path"]):
                    break
            if changed:
                break
    # The least available label at each step gives the least topological word.
    successors = [[] for _ in letters]
    incoming = [0 for _ in letters]
    for left, first in enumerate(letters):
        for right in range(left + 1, len(letters)):
            if not _independent(first["path"], letters[right]["path"]):
                successors[left].append(right)
                incoming[right] += 1
    ready = [index for index, count in enumerate(incoming) if count == 0]
    result = []
    while ready:
        selected = min(ready, key=lambda index: (_lex(canonical(letters[index])), index))
        ready.remove(selected)
        result.append(letters[selected])
        for successor in successors[selected]:
            incoming[successor] -= 1
            if incoming[successor] == 0:
                ready.append(successor)
    _need(len(result) == len(letters), "invalid dependence graph")
    return result


def canonical_derivation(spec, transitions):
    """Normalize regenerated transitions; this helper does not certify a replay."""
    validate_spec(spec)
    return _canonical_derivation(spec, transitions)


def _goal(problem, state):
    if "goal" in problem:
        return _equal(state, problem["goal"])
    return _boolean(evaluate(problem["goal_test"], {**_environment(problem), "?state": state}))


def check_targets(spec, problem, packet):
    validate_spec(spec)
    problem = _problem(spec, problem)
    canonical(packet)
    expected_keys = {"format", "spec_digest", "problem", "state", "handle", "page", "total", "pages", "radius", "targets", "navigation"}
    _need(type(packet) is dict and set(packet) == expected_keys, "target packet has missing or unexpected fields")
    rebuilt = _compile(spec, problem, packet["state"], packet["handle"], packet["page"])
    _need(_equal(packet, rebuilt), "target packet differs from the complete regenerated packet")
    return {"status": "ok", "kind": "targets", "problem": problem["id"],
            "total": rebuilt["total"], "page": rebuilt["page"], "visible": len(rebuilt["targets"])}


def check_history(spec, problem, certificate, require_goal=False):
    validate_spec(spec)
    problem = _problem(spec, problem)
    _boolean(require_goal)
    canonical(certificate)
    expected_keys = {"format", "spec_digest", "problem", "initial", "steps", "final", "goal_reached", "goal_key", "canonical", "derivation_key"}
    _need(type(certificate) is dict and set(certificate) == expected_keys, "history has missing or unexpected fields")
    _need(certificate["format"] == "q71-history-v1", "invalid history format")
    _need(certificate["spec_digest"] == digest(spec), "history calculus digest mismatch")
    _need(certificate["problem"] == problem["id"], "history problem mismatch")
    _need(_equal(certificate["initial"], problem["initial"]), "history initial term mismatch")
    state = copy.deepcopy(problem["initial"])
    transitions = []
    for index, step in enumerate(_array(certificate["steps"])):
        _need(type(step) is dict and set(step) == {"handle", "page", "target"}, "history step has missing or unexpected fields")
        _need(type(step["target"]) is str, "history target id must be a string")
        packet = _compile(spec, problem, state, step["handle"], step["page"])
        selected = next((target for target in packet["targets"] if target["id"] == step["target"]), None)
        _need(selected is not None, "history step " + str(index) + " does not select a visible legal target")
        transitions.append(selected)
        state = selected["state"]
    reached = _goal(problem, state)
    letters = _canonical_derivation(spec, transitions)
    rebuilt = {"format": "q71-history-v1", "spec_digest": digest(spec),
               "problem": problem["id"], "initial": problem["initial"],
               "steps": certificate["steps"], "final": state, "goal_reached": reached,
               "goal_key": digest(state), "canonical": letters, "derivation_key": digest(letters)}
    _need(_equal(certificate, rebuilt), "history differs from its independently regenerated certificate")
    _need(not require_goal or reached, "history is valid but has not reached its goal")
    return {"status": "ok", "kind": "history", "problem": problem["id"],
            "steps": len(transitions), "goal_reached": reached,
            "goal_key": rebuilt["goal_key"], "derivation_key": rebuilt["derivation_key"]}


def check_canonical(spec, problem, certificate, require_goal=False):
    """Replay a canonical proof without raw drag events or parameter choices."""
    validate_spec(spec)
    problem = _problem(spec, problem)
    _boolean(require_goal)
    canonical(certificate)
    expected_keys = {"format", "spec_digest", "problem", "initial", "canonical",
                     "final", "goal_reached", "goal_key", "derivation_key"}
    _need(type(certificate) is dict and set(certificate) == expected_keys,
          "canonical certificate has missing or unexpected fields")
    _need(certificate["format"] == "q71-canonical-v1", "invalid canonical certificate format")
    _need(certificate["spec_digest"] == digest(spec), "canonical certificate calculus digest mismatch")
    _need(certificate["problem"] == problem["id"], "canonical certificate problem mismatch")
    _need(_equal(certificate["initial"], problem["initial"]), "canonical certificate initial term mismatch")
    state = copy.deepcopy(problem["initial"])
    transitions = []
    for index, letter in enumerate(_array(certificate["canonical"])):
        selected = next((target for target in _candidates(spec, problem, state)
                         if _equal(_canonical_derivation(spec, [target]), [letter])), None)
        _need(selected is not None, "canonical letter " + str(index) + " has no legal inference at the current state")
        transitions.append(selected)
        state = selected["state"]
    normalized = _canonical_derivation(spec, transitions)
    _need(_equal(certificate["canonical"], normalized),
          "canonical certificate letters are not in reduced trace normal form")
    reached = _goal(problem, state)
    rebuilt = {"format": "q71-canonical-v1", "spec_digest": digest(spec),
               "problem": problem["id"], "initial": problem["initial"],
               "canonical": normalized, "final": state, "goal_reached": reached,
               "goal_key": digest(state), "derivation_key": digest(normalized)}
    _need(_equal(certificate, rebuilt), "canonical certificate differs from its independently replayed proof")
    _need(not require_goal or reached, "canonical proof is valid but has not reached its goal")
    return {"status": "ok", "kind": "canonical", "problem": problem["id"],
            "letters": len(normalized), "goal_reached": reached,
            "goal_key": rebuilt["goal_key"], "derivation_key": rebuilt["derivation_key"]}


def _flatten_obligations(state, declaration):
    if _equal(state, declaration["closed"]):
        return []
    _need(_constructor(state), "obligation state must be a constructor term")
    if state[0] == declaration["and_tag"]:
        _need(len(state) == 3, "obligation conjunction must be binary")
        return (_flatten_obligations(state[1], declaration) +
                _flatten_obligations(state[2], declaration))
    _need(state[0] == declaration["atom_tag"], "state is neither closed, a conjunction, nor an atomic obligation")
    return [state]


def _validate_obligations(spec, problem):
    """Check the syntactic conditions making conjunction decomposition exact."""
    declaration = spec.get("analysis")
    _need(type(declaration) is dict and declaration.get("mode") == "obligations" and
          {"atom_tag", "and_tag", "closed"} <= set(declaration),
          "calculus must explicitly declare mode obligations")
    atom, conjunction, closed = declaration["atom_tag"], declaration["and_tag"], declaration["closed"]
    _named(atom, "invalid atomic obligation tag")
    _named(conjunction, "invalid obligation conjunction tag")
    _need(_constructor(closed) and len(closed) == 1, "closed obligation must be a nullary constructor")
    _need(validate_term(spec, closed), "declared closed obligation fails the grammar")
    root_sort = spec["root_sort"]
    tags = {atom, conjunction, closed[0]}
    _need(len(tags) == 3, "obligation constructor tags must be distinct")
    signature = spec["signature"]
    actual_root_tags = {tag for tag, entry in signature.items() if entry["result"] == root_sort}
    _need(actual_root_tags == tags, "root-sort constructors must be exactly atom, conjunction, and closed")
    _need(signature[conjunction].get("args") == [root_sort, root_sort], "obligation conjunction must have exactly two root-sort arguments")
    _need(signature[closed[0]].get("args") == [], "closed obligation declaration must be nullary")
    for tag, entry in signature.items():
        arguments = entry["args"] if "args" in entry else [entry["variadic"]]
        _need("$any" not in arguments, "obligation signatures cannot accept $any arguments")
        _need(tag == conjunction or root_sort not in arguments,
              "only the conjunction constructor may accept the root sort")
    close_found = False
    for rule in spec["rules"]:
        lhs = rule["lhs"]
        if _constructor(lhs) and lhs[0] == atom:
            continue
        structural = (rule["params"] == [] and rule["guards"] == [] and
                      rule["handle"] == [] and rule.get("evidence", []) == [])
        closes = (structural and _equal(lhs, [conjunction, closed, closed]) and
                  _equal(rule["rhs"], closed) and rule["semantic"] == "refinement" and
                  rule["search"] == "invertible" and rule["inverse"] is None)
        if closes:
            close_found = True
            continue
        swaps = (structural and _constructor(lhs) and len(lhs) == 3 and lhs[0] == conjunction and
                 _variable(lhs[1]) and _variable(lhs[2]) and lhs[1] != lhs[2] and
                 _equal(rule["rhs"], [conjunction, lhs[2], lhs[1]]) and
                 rule["semantic"] == "equivalence" and rule["search"] == "invertible" and
                 rule["inverse"] == rule["id"])
        _need(swaps, "obligation rules must be atomic-headed or exact close-pair/swap rules")
    _need(close_found, "obligation analysis requires a close-pair rule")
    _need("goal" in problem and _equal(problem["goal"], closed),
          "obligation analysis requires the declared closed state as the exact problem goal")
    return declaration


def _analysis(spec, problem, state, budget, method):
    _need(_safe_integer(budget) and budget > 0, "analysis budget must be a positive safe integer")
    _need(method in ("graph", "obligations"), "unknown analysis method")
    _need(validate_term(spec, state), "analysis source term fails the grammar")
    declaration = None
    if method == "obligations":
        declaration = _validate_obligations(spec, problem)
        starting = _flatten_obligations(state, declaration)
    else:
        starting = [state]
    _need(len({canonical(term) for term in starting}) <= budget, "analysis budget is smaller than the distinct initial obligations")
    nodes = []
    positions = {}

    def admit(term):
        key = canonical(term)
        if key in positions:
            return positions[key]
        if len(nodes) >= budget:
            return -1
        position = len(nodes)
        positions[key] = position
        nodes.append(copy.deepcopy(term))
        return position

    roots = [admit(term) for term in starting]
    # Store independently computed successor terms, then resolve all references
    # against the completed discovery map. Supplied report edges are never read.
    successor_terms = []
    cursor = 0
    while cursor < len(nodes):
        targets = _candidates(spec, problem, nodes[cursor])
        if method == "obligations":
            _need(all(target["path"] == [] for target in targets), "obligation analysis cannot omit nonroot legal moves")
        outgoing = []
        for target in targets:
            children = (_flatten_obligations(target["state"], declaration)
                        if method == "obligations" else [target["state"]])
            outgoing.append((target["id"], children))
            for child in children:
                admit(child)
        successor_terms.append(outgoing)
        cursor += 1
    edges = []
    truncated = False
    for outgoing in successor_terms:
        reconstructed = []
        for target_id, terms in outgoing:
            indices = [positions.get(canonical(term), -1) for term in terms]
            edge = {"target": target_id, "children": indices}
            missing = [term for term, position in zip(terms, indices) if position == -1]
            if missing:
                truncated = True
                edge["boundary"] = copy.deepcopy(missing if method == "obligations" else missing[0])
            reconstructed.append(edge)
        edges.append(reconstructed)
    winning = [0 if method == "graph" and _goal(problem, term) else -1 for term in nodes]
    round_number = 1
    while True:
        newly_winning = []
        for position, rank in enumerate(winning):
            if rank != -1:
                continue
            if any(all(child != -1 and 0 <= winning[child] < round_number
                       for child in edge["children"]) for edge in edges[position]):
                newly_winning.append(position)
        if not newly_winning:
            break
        for position in newly_winning:
            winning[position] = round_number
        round_number += 1
    if all(winning[root] != -1 for root in roots):
        status = "reachable"
    elif truncated:
        status = "unknown"
    else:
        status = "dead"
    return {"format": "q71-analysis-v1", "spec_digest": digest(spec),
            "problem": problem["id"], "state": copy.deepcopy(state),
            "method": method, "budget": budget, "status": status,
            "nodes": nodes, "edges": edges, "roots": roots,
            "winning": winning, "truncated": truncated}


def check_analysis(spec, problem, report):
    """Certify exact finite graph/hypergraph analysis, including unknown results."""
    validate_spec(spec)
    problem = _problem(spec, problem)
    canonical(report)
    expected_keys = {"format", "spec_digest", "problem", "state", "method", "budget",
                     "status", "nodes", "edges", "roots", "winning", "truncated"}
    _need(type(report) is dict and set(report) == expected_keys, "analysis report has missing or unexpected fields")
    _need(report["format"] == "q71-analysis-v1", "invalid analysis report format")
    _need(report["spec_digest"] == digest(spec), "analysis calculus digest mismatch")
    _need(report["problem"] == problem["id"], "analysis problem mismatch")
    reconstructed = _analysis(spec, problem, report["state"], report["budget"], report["method"])
    _need(_equal(report, reconstructed), "analysis differs from its independently regenerated graph and ranks")
    return {"status": "ok", "kind": "analysis", "problem": problem["id"],
            "analysis_status": reconstructed["status"], "nodes": len(reconstructed["nodes"]),
            "truncated": reconstructed["truncated"]}


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        _need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def _invalid_number(text):
    raise CheckError("JSON floats and non-finite numbers are forbidden: " + text)


def load_json(path):
    with open(path, "r", encoding="utf-8") as stream:
        result = json.load(stream, object_pairs_hook=_pairs,
                           parse_float=_invalid_number, parse_constant=_invalid_number)
    canonical(result)
    return result


class _ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise CheckError(message)


def main(argv=None):
    try:
        parser = _ArgumentParser(description=__doc__)
        parser.add_argument("--spec", required=True)
        parser.add_argument("--problem", required=True)
        kind = parser.add_mutually_exclusive_group(required=True)
        kind.add_argument("--targets")
        kind.add_argument("--history")
        kind.add_argument("--analysis")
        kind.add_argument("--canonical")
        parser.add_argument("--require-goal", action="store_true")
        args = parser.parse_args(argv)
        _need(not (args.require_goal and not (args.history or args.canonical)),
              "--require-goal applies only to history or canonical certificates")
        spec = load_json(args.spec)
        if args.targets:
            result = check_targets(spec, args.problem, load_json(args.targets))
        elif args.history:
            result = check_history(spec, args.problem, load_json(args.history), args.require_goal)
        elif args.canonical:
            result = check_canonical(spec, args.problem, load_json(args.canonical), args.require_goal)
        else:
            result = check_analysis(spec, args.problem, load_json(args.analysis))
        print(canonical(result))
        return 0
    except (ValueError, TypeError, KeyError, IndexError, OSError, RecursionError, OverflowError) as exc:
        print(json.dumps({"status": "error", "error": str(exc)}, ensure_ascii=True, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    sys.exit(main())
