#!/usr/bin/env python3
"""Independently replay a Q76 trace against a separately supplied specification."""
import argparse
import copy
import hashlib
import json
import math
import pathlib
import re
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

SAFE_INT = (1 << 53) - 1
DECIMAL = re.compile(r"0|-?[1-9][0-9]*", re.ASCII)


class Rejected(ValueError):
    def __init__(self, code, detail):
        self.witness = {"code": code, "id": detail}
        super().__init__(code, detail)


def insist(condition, code="expression", detail="evaluation"):
    if not condition:
        raise Rejected(code, detail)


def loads(raw):
    """Decode JSON, retaining exact numbers and detecting duplicate record keys."""
    def record(pairs):
        d = {}
        for key, value in pairs:
            insist(key not in d, "schema", "format")
            d[key] = value
        if "$z" in d:
            insist(len(d) == 1 and type(d["$z"]) is str and
                   DECIMAL.fullmatch(d["$z"]), "schema", "format")
            return int(d["$z"])
        return d

    def small_int(s):
        n = int(s)
        insist(abs(n) <= SAFE_INT, "schema", "format")
        return n

    def invalid_number(_):
        raise Rejected("schema", "format")

    return json.loads(raw, object_pairs_hook=record, parse_int=small_int,
                      parse_float=invalid_number, parse_constant=invalid_number)


def encode(x):
    if type(x) is int:
        return {"$z": str(x)}
    if type(x) is list:
        return [encode(y) for y in x]
    if type(x) is dict:
        return {k: encode(y) for k, y in x.items()}
    return x


def equal(x, y):
    if type(x) is not type(y):
        return False
    if type(x) is list:
        return len(x) == len(y) and all(equal(a, b) for a, b in zip(x, y))
    if type(x) is dict:
        return x.keys() == y.keys() and all(equal(x[k], y[k]) for k in x)
    return x == y


def checked(value, expected):
    insist(type(value) is expected)
    return value


def nth(xs, idx):
    insist(type(xs) is list and type(idx) is int and 0 <= idx < len(xs))
    return xs[idx]


def value_ok(x):
    if type(x) is list:
        return all(map(value_ok, x))
    if type(x) is dict:
        return "$z" not in x and all(type(k) is str and value_ok(y) for k, y in x.items())
    return x is None or type(x) in (bool, int, str)


# Arity excludes the operator head. Special forms mark names outside expression positions.
_ARITY = {}
for _min, _max, _names in [
    (0, None, "list add mul and or concat"),
    (1, 1, "lit var neg abs not len sum min max sort unique str"),
    (2, 2, "get let sub div mod eq ne lt le gt ge append in merge join"),
    (1, 2, "range"), (3, 3, "if map filter all any setat"), (5, 5, "fold"),
]:
    for _name in _names.split():
        _ARITY[_name] = (_min, _max)


def _name(x):
    return type(x) is str and len(x) > 0


def _syntax(t, scope):
    if type(t) is dict:
        insist("$z" not in t and all(type(k) is str for k in t))
        for part in t.values():
            _syntax(part, scope)
        return
    if type(t) is not list:
        insist(value_ok(t))
        return
    insist(t and type(t[0]) is str and t[0] in _ARITY)
    op, *args = t
    lo, hi = _ARITY[op]
    insist(lo <= len(args) and (hi is None or len(args) <= hi))
    if op == "lit":
        insist(value_ok(args[0]))
    elif op == "var":
        insist(_name(args[0]) and args[0] in scope)
    elif op == "let":
        binds, body = args
        local = set(scope)
        for pair in checked(binds, list):
            insist(type(pair) is list and len(pair) == 2 and _name(pair[0]))
            _syntax(pair[1], local)
            local.add(pair[0])
        _syntax(body, local)
    elif op in ("map", "filter", "all", "any"):
        key, sequence, body = args
        insist(_name(key))
        _syntax(sequence, scope)
        _syntax(body, scope | {key})
    elif op == "fold":
        acc, key, sequence, seed, body = args
        insist(_name(acc) and _name(key) and acc != key)
        _syntax(sequence, scope)
        _syntax(seed, scope)
        _syntax(body, scope | {key, acc})
    else:
        for part in args:
            _syntax(part, scope)


def evaluate(expr, env):
    insist(type(env) is dict and value_ok(env))
    _syntax(expr, set(env))
    return _eval(expr, env)


def _eval(t, env):
    if type(t) is dict:
        return {k: _eval(v, env) for k, v in t.items()}
    if type(t) is not list:
        return t
    op, *args = t
    if op == "lit":
        return copy.deepcopy(args[0])
    if op == "var":
        return env[args[0]]
    if op == "if":
        condition = checked(_eval(args[0], env), bool)
        return _eval(args[1] if condition else args[2], env)
    if op in ("and", "or"):
        tests = (checked(_eval(arg, env), bool) for arg in args)
        return all(tests) if op == "and" else any(tests)
    if op == "let":
        binds, body = args
        local = env.copy()
        for key, term in binds:
            local[key] = _eval(term, local)
        return _eval(body, local)
    if op in ("map", "filter", "all", "any"):
        key, sequence, body = args
        items = checked(_eval(sequence, env), list)
        def mapped(x):
            return _eval(body, {**env, key: x})
        if op == "map":
            return [mapped(x) for x in items]
        if op == "filter":
            return [x for x in items if checked(mapped(x), bool)]
        tests = (checked(mapped(x), bool) for x in items)
        return all(tests) if op == "all" else any(tests)
    if op == "fold":
        acc, key, seq, seed, body = args
        items = checked(_eval(seq, env), list)
        total = _eval(seed, env)
        for x in items:
            total = _eval(body, {**env, acc: total, key: x})
        return total
    xs = [_eval(arg, env) for arg in args]
    if op == "list":
        return xs
    if op == "get":
        subject, key = xs
        if type(subject) is dict:
            insist(type(key) is str and key in subject)
            return subject[key]
        return nth(subject, key)
    if op in ("eq", "ne"):
        return equal(*xs) == (op == "eq")
    if op == "not":
        return not checked(xs[0], bool)
    if op in ("add", "mul", "sub", "neg", "abs", "div", "mod", "lt", "le", "ge", "gt", "range"):
        insist(all(type(x) is int for x in xs))
        if op == "add":
            return sum(xs)
        if op == "mul":
            return math.prod(xs)
        if op == "range":
            return list(range(*xs))
        if op == "neg":
            return -xs[0]
        if op == "abs":
            return abs(xs[0])
        x, y = xs
        if op == "sub":
            return x-y
        if op in ("div", "mod"):
            insist(y != 0)
            return x//y if op == "div" else x%y
        return {"lt": x < y, "le": x <= y, "ge": x >= y, "gt": x > y}[op]
    if op == "len":
        insist(type(xs[0]) in (str, list, dict))
        return len(xs[0])
    if op == "concat":
        return [item for sequence in xs for item in checked(sequence, list)]
    if op == "append":
        return checked(xs[0], list) + [xs[1]]
    if op in ("sum", "min", "max", "sort"):
        seq = checked(xs[0], list)
        insist(all(type(x) is int for x in seq))
        insist(op not in ("min", "max") or len(seq) > 0)
        return {"sum": sum, "min": min, "max": max, "sort": sorted}[op](seq)
    if op == "unique":
        result = []
        for item in checked(xs[0], list):
            if not any(equal(item, prev) for prev in result):
                result.append(item)
        return result
    if op == "in":
        return any(equal(xs[0], item) for item in checked(xs[1], list))
    if op == "setat":
        seq, idx, item = xs
        nth(seq, idx)
        result = seq.copy()
        result[idx] = item
        return result
    if op == "merge":
        return checked(xs[0], dict) | checked(xs[1], dict)
    if op == "str":
        val = xs[0]
        insist(val is None or type(val) in (bool, int, str))
        if val is None:
            return "null"
        if type(val) is bool:
            return "true" if val else "false"
        return str(val)
    if op == "join":
        sep, seq = xs
        insist(type(sep) is str and type(seq) is list and all(type(x) is str for x in seq))
        return sep.join(seq)
    raise Rejected("expression", "evaluation")


_SPEC_KEYS = set("format id title pre initial derived choices guards ops invariants potential terminal "
                 "certificate post work scene illegal examples".split())
_INV_KEYS = {
    "permutation": {"field", "reference"},
    "lattice": {"field", "basis", "reference"},
    "boundary": {"field", "edges", "n", "source", "sink"},
    "predicate": {"expr"},
}
_POLICIES = ("first", "last", "min_work", "max_work")


def _shape(obj, keys):
    return type(obj) is dict and obj.keys() == set(keys)


def _validate(spec):
    try:
        return _declarations(spec)
    except Rejected as error:
        if error.witness["code"] == "expression":
            raise Rejected("schema", "format") from None
        raise


def _declarations(spec):
    """Validate declarations and lexical closure, including unexecuted branches."""
    def schema(ok):
        insist(ok, "schema", "format")
    schema(_shape(spec, _SPEC_KEYS) and spec["format"] == "q76-spec-v1")
    schema(_name(spec["id"]) and _name(spec["title"]))
    scope = {"i", "s"}
    schema(type(spec["derived"]) is list)
    for pair in spec["derived"]:
        schema(type(pair) is list and len(pair) == 2 and _name(pair[0]) and
               pair[0] not in scope | {"a", "c"})
        _syntax(pair[1], scope)
        scope.add(pair[0])
    for key in ("initial", "choices", "terminal", "potential", "certificate",
                "scene", "illegal", "ops", "work"):
        names = {"i"} if key == "initial" else scope
        if key in ("ops", "work"):
            names = scope | {"a"}
        _syntax(spec[key], names)
    for key, names in (("pre", {"i"}), ("guards", scope | {"a"}), ("post", scope | {"c"})):
        ids = set()
        schema(type(spec[key]) is list)
        for clause in spec[key]:
            schema(_shape(clause, ("id", "expr")) and _name(clause["id"]) and clause["id"] not in ids)
            ids.add(clause["id"])
            _syntax(clause["expr"], names)
    schema(type(spec["invariants"]) is list)
    owners, ids = {}, set()
    for inv in spec["invariants"]:
        schema(type(inv) is dict and _name(inv.get("kind")) and inv["kind"] in _INV_KEYS)
        kind = inv["kind"]
        schema(_shape(inv, _INV_KEYS[kind] | {"id", "kind"}) and _name(inv["id"]) and inv["id"] not in ids)
        ids.add(inv["id"])
        for key in _INV_KEYS[kind]:
            if key in ("field", "basis"):
                name = inv[key]
                schema(_name(name) and name not in owners)
                owners[name] = inv
            else:
                _syntax(inv[key], scope if key == "expr" else {"i"})
    schema(type(spec["examples"]) is list)
    for ex in spec["examples"]:
        schema(_shape(ex, ("name", "input", "policy")) and _name(ex["name"]) and
               ex["policy"] in _POLICIES and value_ok(ex["input"]))
    return owners


def _vector(x, n=None):
    return type(x) is list and (n is None or len(x) == n) and all(type(k) is int for k in x)


def _matrix(m):
    return type(m) is list and len(m) == 2 and all(_vector(row, 2) for row in m)


def _det(m):
    return m[0][0]*m[1][1] - m[1][0]*m[0][1]


def _mv(m, x):
    return [row[0]*x[0] + row[1]*x[1] for row in m]


def _edges(es):
    return type(es) is list and all(_vector(e, 3) and min(e[:2]) >= 0 for e in es)


def _graph_ok(edges, n, src, dst):
    return (_edges(edges) and type(n) is int and type(src) is int and type(dst) is int and
            0 <= src < n and 0 <= dst < n and src != dst and
            all(u < n and v < n for u, v, _ in edges))


def _same_multiset(left, right):
    if type(left) is not list or type(right) is not list or len(left) != len(right):
        return False
    unused = right.copy()
    for item in left:
        index = next((j for j, candidate in enumerate(unused) if equal(item, candidate)), None)
        if index is None:
            return False
        del unused[index]
    return True


def _invariant(inv, env):
    kind, s = inv["kind"], env["s"]
    if kind == "predicate":
        return checked(_eval(inv["expr"], env), bool)
    field = s.get(inv["field"])
    def binding(name):
        return _eval(inv[name], {"i": env["i"]})
    if kind == "permutation":
        return _same_multiset(field, binding("reference"))
    if kind == "lattice":
        m, ref = s.get(inv["basis"]), binding("reference")
        return (_matrix(m) and _vector(ref, 2) and _vector(field, 2) and
                abs(_det(m)) == 1 and field == _mv(m, ref))
    edges, n, src, dst = map(binding, ("edges", "n", "source", "sink"))
    if not _graph_ok(edges, n, src, dst) or not _vector(field, len(edges)):
        return False
    # Isolated vertices contribute identically zero without enumerating [0,n).
    boundary = {}
    for (u, v, _), flow in zip(edges, field):
        boundary[u] = boundary.get(u, 0) - flow
        boundary[v] = boundary.get(v, 0) + flow
    return all(val == 0 for v, val in boundary.items() if v not in (src, dst))


def _ops(old, ops, owners, inp):
    def native(ok):
        insist(ok, "native", "operation")
    s = copy.deepcopy(old)
    native(type(ops) is list)
    for edit in ops:
        native(type(edit) is dict and type(edit.get("op")) is str)
        op = edit["op"]
        if op == "assign":
            native(_shape(edit, ("op", "values")) and type(edit["values"]) is dict)
            changes = edit["values"]
            native(all(k in s and k not in owners for k in changes))
            s.update(copy.deepcopy(changes))
            continue
        f = edit.get("field")
        native(type(f) is str and f in s)
        inv = owners.get(f)
        if op == "swap":
            native(_shape(edit, ("op", "field", "i", "j")) and
                   (inv is None or inv["kind"] == "permutation"))
            a, b, seq = edit["i"], edit["j"], s[f]
            native(type(seq) is list and all(type(j) is int and 0 <= j < len(seq) for j in (a, b)))
            # Replacing the field keeps value semantics even for aliased Python input.
            seq = seq.copy()
            seq[a], seq[b] = seq[b], seq[a]
            s[f] = seq
        elif op == "unimodular":
            native(_shape(edit, ("op", "field", "basis", "matrix")))
            basis, m = edit["basis"], edit["matrix"]
            native(type(basis) is str and basis != f and basis in s)
            basis_inv = owners.get(basis)
            native((inv is None and basis_inv is None) or
                   (inv is not None and inv is basis_inv and inv["kind"] == "lattice" and
                    inv["field"] == f and inv["basis"] == basis))
            native(_matrix(m) and abs(_det(m)) == 1 and _vector(s[f], 2) and _matrix(s[basis]))
            columns = zip(*s[basis])
            new_basis = [list(row) for row in zip(*[_mv(m, col) for col in columns])]
            s[f], s[basis] = _mv(m, s[f]), new_basis
        elif op == "chain_add":
            native(_shape(edit, ("op", "field", "edges", "source", "sink", "path", "amount")))
            edges, src, dst = (edit[k] for k in ("edges", "source", "sink"))
            path, delta = edit["path"], edit["amount"]
            native(_edges(edges) and type(src) is int and type(dst) is int and
                   min(src, dst) >= 0 and src != dst and _vector(path) and
                   _vector(s[f], len(edges)) and type(delta) is int)
            if inv is not None:
                native(inv["kind"] == "boundary" and all(equal(edit[k], _eval(inv[k], {"i": inp}))
                       for k in ("edges", "source", "sink")))
            flow = s[f].copy()
            vertex, used = src, {src}
            for signed in path:
                native(0 < abs(signed) <= len(edges))
                j = abs(signed)-1
                u, v, _ = edges[j]
                if signed < 0:
                    u, v = v, u
                native(vertex == u and v not in used)
                flow[j] += delta if signed > 0 else -delta
                used.add(v)
                vertex = v
            native(vertex == dst)
            s[f] = flow
        else:
            raise Rejected("native", "operation")
    return s


_NUMERIC_ATTR = {"x", "y", "width", "height", "x1", "y1", "x2", "y2", "cx",
                 "cy", "r", "rx", "ry", "stroke-width", "font-size"}
_ATTRS = _NUMERIC_ATTR | {"fill", "stroke", "opacity", "font-family", "font-weight",
                          "text-anchor", "dominant-baseline", "points", "d", "transform",
                          "stroke-dasharray", "class", "id", "viewBox"}
_TAGS = {"rect", "line", "circle", "text", "polyline", "polygon", "path", "g"}
_INERT = re.compile(r"[<>&\\]|url\s*\(|(?:javascript|https?|data)\s*:|on[a-z]+\s*=", re.I)


def _scene(scene):
    def check(ok):
        insist(ok, "schema", "format")
    def node(n):
        check(type(n) is dict and {"tag", "attrs"} <= n.keys() <= {"tag", "attrs", "text", "children"})
        check(type(n["tag"]) is str and n["tag"] in _TAGS and type(n["attrs"]) is dict)
        for k, value in n["attrs"].items():
            check(k in _ATTRS)
            if k in _NUMERIC_ATTR:
                check(type(value) is int)
            else:
                check(type(value) is int or (type(value) is str and not _INERT.search(value)))
        if "text" in n:
            check(type(n["text"]) is str)
        if "children" in n:
            check(n["tag"] == "g" and type(n["children"]) is list)
            for child in n["children"]:
                node(child)
    check(_shape(scene, ("width", "height", "nodes")))
    check(all(type(scene[k]) is int and scene[k] > 0 for k in ("width", "height")))
    check(type(scene["nodes"]) is list)
    for n in scene["nodes"]:
        node(n)
    return scene


def _assertions(clauses, env, code):
    for clause in clauses:
        insist(checked(_eval(clause["expr"], env), bool), code, clause["id"])


def _start(spec, inp):
    insist(value_ok(inp), "schema", "format")
    _assertions(spec["pre"], {"i": inp}, "precondition")
    s = _eval(spec["initial"], {"i": inp})
    insist(type(s) is dict, "schema", "format")
    return s


def _view(spec, inp, s):
    insist(type(s) is dict and value_ok(s) and value_ok(inp), "schema", "format")
    env = {"i": inp, "s": s}
    for k, expr in spec["derived"]:
        env[k] = _eval(expr, env)
    ledger = []
    for inv in spec["invariants"]:
        try:
            holds = _invariant(inv, env)
        except Rejected:
            holds = False
        insist(holds, "invariant", inv["id"])
        ledger.append({"id": inv["id"], "tier": "E" if inv["kind"] == "predicate" else "A",
                       "holds": True})
    potential = _eval(spec["potential"], env)
    insist(type(potential) is int and potential >= 0, "potential", "rank")
    choices = checked(_eval(spec["choices"], env), list)
    for idx, move in enumerate(choices):
        insist(all(not equal(move, choices[j]) for j in range(idx)), "schema", "format")
    terminal = checked(_eval(spec["terminal"], env), bool)
    insist(terminal == (len(choices) == 0), "stuck", "terminal_choices")
    scene = _scene(_eval(spec["scene"], env))
    return env, {"state": s, "potential": potential, "ledger": ledger, "choices": choices,
                 "terminal": terminal, "scene": scene}


def _advance(spec, owners, env, before, action):
    action_env = env | {"a": action}
    _assertions(spec["guards"], action_env, "guard")
    insist(any(equal(action, opt) for opt in before["choices"]), "not_offered", "membership")
    raw = _eval(spec["ops"], action_env)
    s = _ops(env["s"], raw, owners, env["i"])
    next_env, after = _view(spec, env["i"], s)
    insist(after["potential"] < before["potential"], "potential", "rank")
    return next_env, after


def _probe(spec, owners, env, before, action):
    try:
        _, after = _advance(spec, owners, env, before, action)
    except Rejected as e:
        return {"accepted": False, "witness": e.witness}
    return {"accepted": True, "state": after["state"]}


def initial(spec, input):
    _validate(spec)
    state = _start(spec, input)
    _view(spec, input, state)
    return state


def snapshot(spec, input, state):
    _validate(spec)
    return _view(spec, input, state)[1]


def step(spec, input, state, action):
    owners = _validate(spec)
    env, before = _view(spec, input, state)
    return _advance(spec, owners, env, before, action)[1]["state"]


def attempt(spec, input, state, action):
    try:
        next_state = step(spec, input, state, action)
    except Rejected as e:
        return {"accepted": False, "witness": e.witness}
    return {"accepted": True, "state": next_state}


def _cost(spec, env, action):
    value = _eval(spec["work"], env | {"a": action})
    insist(type(value) is int and value >= 0, "schema", "format")
    return value


_UNSUPPLIED = object()


def _certify(spec, env, supplied_certificate):
    cert = _eval(spec["certificate"], env)
    if supplied_certificate is _UNSUPPLIED:
        supplied_certificate = cert
    else:
        insist(equal(supplied_certificate, cert), "postcondition", "certificate")
    _assertions(spec["post"], env | {"c": supplied_certificate}, "postcondition")
    return cert


def execute(spec, input, policy="first", actions=None):
    return _replay(spec, input, policy, actions, _UNSUPPLIED)


def _replay(spec, input, policy, actions, supplied_certificate):
    owners = _validate(spec)
    insist(policy in _POLICIES and (actions is None or type(actions) is list), "schema", "format")
    env, view = _view(spec, input, _start(spec, input))
    moves, history, probes = [], [], []
    total = 0
    while True:
        k = len(moves)
        history.append(view)
        for trial in checked(_eval(spec["illegal"], env), list):
            result = _probe(spec, owners, env, view, trial)
            insist(not result["accepted"], "schema", "format")
            probes.append({"at": k, "action": trial, "result": result})
        if view["terminal"]:
            break
        choices = view["choices"]
        if actions is not None:
            insist(k < len(actions), "stuck", "terminal_choices")
            move = actions[k]
        elif policy in ("min_work", "max_work"):
            choose = min if policy == "min_work" else max
            move = choose(choices, key=lambda c: _cost(spec, env, c))
        else:
            move = choices[0 if policy == "first" else -1]
        next_env, next_view = _advance(spec, owners, env, view, move)
        total += _cost(spec, env, move)
        moves.append(move)
        env, view = next_env, next_view
    insist(actions is None or len(moves) == len(actions), "stuck", "terminal_choices")
    cert = _certify(spec, env, supplied_certificate)
    return {"format": "q76-run-v1", "input": input, "actions": moves, "snapshots": history,
            "certificate": cert, "attempts": probes, "summary": {"steps": len(moves),
            "work": total, "initial_potential": history[0]["potential"], "final_potential": view["potential"]}}


_RUN_KEYS = {"format", "input", "actions", "snapshots", "certificate", "attempts", "summary", "spec_sha256"}


def verify(spec_bytes, run_bytes, certificate_only=False):
    spec, run = loads(spec_bytes), loads(run_bytes)
    digest = hashlib.sha256(spec_bytes).hexdigest()
    insist(_shape(run, _RUN_KEYS) and run["format"] == "q76-run-v1" and
           run["spec_sha256"] == digest, "schema", "format")
    if certificate_only:
        _validate(spec)
        inp = run["input"]
        _assertions(spec["pre"], {"i": inp}, "precondition")
        history = run["snapshots"]
        insist(type(history) is list and len(history) > 0, "schema", "format")
        last = history[-1]
        insist(type(last) is dict and "state" in last, "schema", "format")
        env, endpoint = _view(spec, inp, last["state"])
        insist(endpoint["terminal"], "stuck", "terminal_choices")
        insist(equal(last, endpoint), "schema", "format")
        _certify(spec, env, run["certificate"])
        return {"ok": True, "mode": "certificate_only", "spec_sha256": digest,
                "invariants": len(endpoint["ledger"]), "postconditions": len(spec["post"])}
    insist(type(run["actions"]) is list, "schema", "format")
    replay = _replay(spec, run["input"], "first", run["actions"], run["certificate"])
    replay["spec_sha256"] = digest
    insist(equal(replay, run), "schema", "format")
    return {"ok": True, "steps": len(replay["actions"]), "snapshots": len(replay["snapshots"]),
            "attempts": len(replay["attempts"]), "spec_sha256": digest}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--spec", type=pathlib.Path, required=True)
    p.add_argument("--run", type=pathlib.Path, required=True)
    p.add_argument("--certificate-only", action="store_true",
                   help="check the final state and its postcondition certificate independently of the claimed history")
    args = p.parse_args()
    try:
        result = verify(args.spec.read_bytes(), args.run.read_bytes(), args.certificate_only)
    except Rejected as e:
        result = {"ok": False, "witness": e.witness}
    except (UnicodeError, json.JSONDecodeError):
        result = {"ok": False, "witness": {"code": "schema", "id": "format"}}
    except (OSError, RecursionError, OverflowError, MemoryError) as e:
        print(json.dumps({"ok": False, "operational_error": type(e).__name__}))
        return 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
