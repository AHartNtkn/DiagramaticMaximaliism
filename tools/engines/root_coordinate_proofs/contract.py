"""Exact polynomial proof requests and shared mathematical semantics."""
import ast
from fractions import Fraction
from pathlib import Path
import json
import re

import exact

RELATIONS = {"=", "!=", "<", "<=", ">", ">="}


def parse_json(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON field {key!r}")
            result[key] = value
        return result

    def invalid_number(value):
        raise ValueError(f"expected exact mathematical input: {value!r}")

    return json.loads(text, object_pairs_hook=unique, parse_float=invalid_number, parse_constant=invalid_number)


def load_json(path):
    return parse_json(Path(path).read_text(encoding="utf-8"))


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if not isinstance(value, str) or re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", value) is None:
        raise ValueError("exact integers or rational strings required")
    return Fraction(value)


def const(value, n):
    value = Fraction(value)
    return {(0,) * n: value} if value else {}


def variable(index, n):
    return {tuple(int(j == index) for j in range(n)): Fraction(1)}


def add(a, b):
    return exact.ra_mp_add(a, b)


def scale(a, k):
    return exact.ra_mp_scale(a, Fraction(k))


def mul(a, b):
    return exact.ra_mp_mul(a, b)


def power(a, exponent, n):
    out = const(1, n)
    while exponent:
        if exponent & 1:
            out = mul(out, a)
        a = mul(a, a)
        exponent >>= 1
    return out


def substitute(poly, images, n=None):
    if n is None:
        n = len(images)
    out = {}
    for exponents, coefficient in poly.items():
        term = const(coefficient, n)
        for image, exponent in zip(images, exponents):
            term = mul(term, power(image, exponent, n))
        out = add(out, term)
    return out


def parse_poly(expression, names):
    """Safe division-free polynomial AST, with rational constant division."""
    if type(expression) is int:
        return const(expression, len(names))
    if not isinstance(expression, str):
        raise ValueError("a polynomial must be an integer or a string")
    try:
        tree = ast.parse(expression.replace("^", "**"), mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid polynomial syntax") from exc
    n = len(names)

    def read(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return const(node.value, n)
        if isinstance(node, ast.Name) and node.id in names:
            return variable(names.index(node.id), n)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            return scale(read(node.operand), -1 if isinstance(node.op, ast.USub) else 1)
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                if not isinstance(node.right, ast.Constant) or type(node.right.value) is not int or node.right.value < 0:
                    raise ValueError("polynomial exponents must be nonnegative integers")
                return power(read(node.left), node.right.value, n)
            left, right = read(node.left), read(node.right)
            if isinstance(node.op, ast.Add):
                return add(left, right)
            if isinstance(node.op, ast.Sub):
                return add(left, scale(right, -1))
            if isinstance(node.op, ast.Mult):
                return mul(left, right)
            if isinstance(node.op, ast.Div):
                if set(right) != {(0,) * n} or not right[(0,) * n]:
                    raise ValueError("only division by a nonzero rational constant is permitted")
                return scale(left, 1 / right[(0,) * n])
        raise ValueError("unsupported or unsafe polynomial syntax")

    return read(tree.body)


def pjson(poly):
    return exact.ra_mp_json(poly)


def pread(poly, n):
    return exact.ra_mp_read(poly, n)


def ptext(poly, names):
    terms = []
    for exponents, coefficient in sorted(pread(poly, len(names)).items(), reverse=True):
        factors = [name if e == 1 else name + "^" + str(e)
                   for name, e in zip(names, exponents) if e]
        monomial = "*".join(factors)
        terms.append(str(coefficient) + ("*" + monomial if monomial else ""))
    return " + ".join(terms).replace("+ -", "- ") or "0"


def formula_text(formula, problem):
    op = formula["op"]
    if "poly" in formula:
        return ptext(problem["polynomials"][formula["poly"]], problem["variables"]) + " " + op + " 0"
    if op in ("true", "false"):
        return op
    children = [formula_text(f, problem) for f in formula["args"]]
    if op == "not":
        return "not (" + children[0] + ")"
    return (" " + op + " ").join("(" + s + ")" for s in children)


class Pool:
    def __init__(self, names):
        self.names = names
        self.polynomials = []

    def intern(self, poly):
        encoded = pjson(poly)
        if encoded not in self.polynomials:
            self.polynomials.append(encoded)
        return self.polynomials.index(encoded)

    def formula(self, source):
        if not isinstance(source, dict) or len(source) != 1:
            raise ValueError("formula must have exactly one operator")
        op, value = next(iter(source.items()))
        if op in RELATIONS:
            return {"op": op, "poly": self.intern(parse_poly(value, self.names))}
        if op in ("true", "false") and value is True:
            return {"op": op}
        if op in ("and", "or", "not", "implies", "iff"):
            if op == "not":
                args = [self.formula(value)]
            else:
                if not isinstance(value, list) or (op in ("implies", "iff") and len(value) != 2):
                    raise ValueError("invalid Boolean operator arity")
                args = [self.formula(a) for a in value]
            return {"op": op, "args": args}
        raise ValueError("unknown formula operator")

    def pullback(self, formula, images):
        if "poly" in formula:
            p = pread(self.polynomials[formula["poly"]], len(self.names))
            return {"op": formula["op"], "poly": self.intern(substitute(p, images))}
        return {"op": formula["op"], **({"args": [self.pullback(f, images) for f in formula["args"]]}
                                        if "args" in formula else {})}


def conjunction(*args):
    return {"op": "and", "args": list(args)}


def atom_indices(formula):
    if formula is None:
        return []
    if "poly" in formula:
        return [formula["poly"]]
    return list(dict.fromkeys(i for child in formula.get("args", []) for i in atom_indices(child)))


def normalize(request):
    if not isinstance(request, dict) or request.get("format") not in ("root-proof/1", "Q117/1"):
        raise ValueError("format root-proof/1 required")
    allowed = {"format", "name", "variables", "units", "window", "model", "hypotheses", "task", "edits", "initial"}
    if request["format"] == "Q117/1":
        allowed.add("provenance")
    if set(request) - allowed:
        raise ValueError(f"unknown request fields: {sorted(set(request) - allowed)}")
    if "name" in request and not isinstance(request["name"], str):
        raise ValueError("name must be a string")
    original = request.get("variables")
    if not isinstance(original, list) or not original or len(set(original)) != len(original) or any(
            not isinstance(v, str) or re.fullmatch(r"[A-Za-z][A-Za-z_0-9]*", v) is None for v in original):
        raise ValueError("distinct variable identifiers required")
    if request.get("units") != {v: "1" for v in original}:
        raise ValueError("this executable fragment requires explicit dimensionless normalized quantities")
    task = request.get("task", {})
    if not isinstance(task, dict):
        raise ValueError("task must be a JSON object")
    kind = task.get("kind")
    if kind not in ("prove", "value", "witness", "fiber_count"):
        raise ValueError("unsupported task kind")
    names = list(original)
    if kind == "fiber_count":
        if len(names) != 2 or task.get("parameter") not in names:
            raise ValueError("fiber_count requires two variables and a named parameter")
        names = [task["parameter"]] + [v for v in names if v != task["parameter"]]
    else:
        # Put the variable with greatest task degree last; ties retain source order.
        probe_pool = Pool(original)
        if kind == "value":
            polys = [parse_poly(task["expression"], original)]
        else:
            probe_pool.formula(task["claim"] if kind == "prove" else task["condition"])
            polys = [pread(p, len(original)) for p in probe_pool.polynomials]
        scores = [max((e[i] for p in polys for e in p), default=0) for i in range(len(original))]
        last = max(range(len(original)), key=lambda i: (scores[i], i))
        names = [v for i, v in enumerate(original) if i != last] + [original[last]]
    pool = Pool(names)
    model = pool.formula(request.get("model", {"true": True}))
    win = request.get("window")
    if not isinstance(win, dict) or set(win) != set(original):
        raise ValueError("one finite rational source window per variable required")
    windows, bounds = {}, []
    for index, name in enumerate(names):
        pair = win[name]
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("source windows are closed [lower,upper] pairs")
        lo, hi = map(rational, pair)
        if lo > hi:
            raise ValueError("reversed source window")
        windows[name] = [str(lo), str(hi)]
        p = variable(index, len(names))
        bounds += [{"op": ">=", "poly": pool.intern(add(p, const(-lo, len(names))))},
                   {"op": "<=", "poly": pool.intern(add(p, const(-hi, len(names))))}]
    source = conjunction(model, *bounds)
    hypotheses = pool.formula(request.get("hypotheses", {"true": True}))
    claim, condition, expression, classifiers = None, None, None, {}
    if kind == "prove":
        if set(task) != {"kind", "claim"}:
            raise ValueError("prove task needs exactly kind and claim")
        claim = pool.formula(task["claim"])
    elif kind == "witness":
        if set(task) != {"kind", "condition"}:
            raise ValueError("witness task needs exactly kind and condition")
        condition = pool.formula(task["condition"])
    elif kind == "value":
        if set(task) != {"kind", "expression"}:
            raise ValueError("value task needs exactly kind and expression")
        expression = pool.intern(parse_poly(task["expression"], names))
    else:
        if set(task) - {"kind", "parameter", "classifiers", "select"}:
            raise ValueError("unknown fiber_count task field")
        if not isinstance(task.get("classifiers"), dict) or not task["classifiers"]:
            raise ValueError("fiber classifiers required")
        classifiers = {name: pool.formula(f) for name, f in task["classifiers"].items()}
        select = task.get("select")
        if select is not None and (set(select) != {"class", "count"} or select["class"] not in classifiers or
                                   type(select["count"]) is not int or select["count"] < 0):
            raise ValueError("invalid count selection")
    edits, ids = [], set()
    if not isinstance(request.get("edits", []), list):
        raise ValueError("edits must be an array of action declarations")
    for edit in request.get("edits", []):
        if not isinstance(edit, dict) or not isinstance(edit.get("id"), str) or edit["id"] in ids:
            raise ValueError("distinct edit identifiers required")
        ids.add(edit["id"])
        ekind = edit.get("kind")
        allowed_edit = {"id", "kind", "when", "updates" if ekind == "map" else "values"}
        if set(edit) - allowed_edit or ekind not in ("map", "assign"):
            raise ValueError("edit must be a polynomial map or constant partial assignment")
        guard = pool.formula(edit.get("when", {"true": True}))
        entry = {"id": edit["id"], "kind": ekind, "guard": guard}
        if ekind == "map":
            updates = edit.get("updates")
            if not isinstance(updates, dict) or set(updates) != set(names):
                raise ValueError("a map must explicitly update every source variable")
            images = [parse_poly(updates[v], names) for v in names]
            entry.update(images=[pjson(p) for p in images], target_source=pool.pullback(source, images),
                         target_hypotheses=pool.pullback(hypotheses, images))
            if claim is not None:
                entry["target_claim"] = pool.pullback(claim, images)
            entry["domain"] = conjunction(source, guard, entry["target_source"])
        else:
            values = edit.get("values")
            if not isinstance(values, dict) or not values or not set(values) <= set(names):
                raise ValueError("assignment needs a nonempty subset of source coordinates")
            entry["values"] = {v: str(rational(q)) for v, q in values.items()}
        edits.append(entry)
    return {"variables": names, "original_variables": original, "units": request["units"],
            "window": windows, "polynomials": pool.polynomials, "source": source,
            "hypotheses": hypotheses, "claim": claim, "condition": condition,
            "expression": expression, "classifiers": classifiers, "task": task, "edits": edits}


def formula_value(formula, signs):
    return exact.ra_formula_eval(formula, signs)


def signs_at(problem, point):
    return [exact.ra_sgn(exact.evaluate(p, point)) for p in problem["polynomials"]]


def sample_record(problem, point):
    values = exact.serialize_sample(point)
    return dict(zip(problem["variables"], values))


def make_views(problem):
    views = {}
    for name in ("identity", "normalized", "reverse_double"):
        axes = []
        for source in problem["variables"]:
            lo, hi = map(Fraction, problem["window"][source])
            a, b = (Fraction(-2), Fraction(0)) if name == "reverse_double" else (Fraction(1), Fraction(0))
            if name == "normalized" and lo < hi:
                a, b = 2 / (hi - lo), -(hi + lo) / (hi - lo)
            lower, upper = sorted((a * lo + b, a * hi + b))
            axes.append({"source": source, "display": "z_" + source, "scale": str(a), "offset": str(b),
                         "image_window": [str(lower), str(upper)], "unit": "1"})
        views[name] = {"axes": axes, "meaning": "individual_source_state_with_full_coordinate_witness"}
    return views


def path_for(cad, leaf_id):
    cells = {c["id"]: c for c in cad["cells"]}
    path = []
    cell = cells[leaf_id]
    while cell["level"]:
        node = {"cell": cell["id"], "level": cell["level"], "kind": cell["kind"],
                "stack_index": cell["stack_index"]}
        if cell["kind"] == "section":
            node["root_index"] = cell["root_index"]
        else:
            node["sector_index"] = cell["stack_index"] // 2
        path.append(node)
        cell = cells[cell["parent"]]
    return list(reversed(path))


def task_evidence_indices(problem):
    if problem["task"]["kind"] == "value":
        return [problem["expression"]]
    formulas = ([problem["claim"]] if problem["claim"] is not None else
                [problem["condition"]] if problem["condition"] is not None else
                list(problem["classifiers"].values()))
    return list(dict.fromkeys(i for f in formulas for i in atom_indices(f)))


def assignment_slice(problem, values):
    """Algebraic specification of target completions, preserving atom indices."""
    names = problem["variables"]
    missing = [v for v in names if v not in values]
    m = len(missing)
    images = [const(Fraction(values[v]), m) if v in values else variable(missing.index(v), m)
              for v in names]
    polys = [pjson(substitute(pread(p, len(names)), images, m)) for p in problem["polynomials"]]
    return {"variables": missing, "polynomials": polys, "source": problem["source"],
            "fixed": values}
