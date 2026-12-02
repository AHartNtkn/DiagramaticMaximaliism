#!/usr/bin/env python3
"""Exact parametric certificate producer. Python standard library only.

The input language and mathematical scope are specified in SCHEMA.md and
PROOFS.md. This module does not import the independent checker.
"""
import argparse
import ast
from fractions import Fraction
from itertools import product
import json
from pathlib import Path


class Unsupported(ValueError):
    """A well-formed request is outside a constructive proof rule's domain."""


def integer(value, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError("integer >= " + str(minimum) + " required")
    return value


def exact_json(value):
    if isinstance(value, (float, bool)):
        raise ValueError("input numbers must be integers or rational expression strings")
    if isinstance(value, dict):
        for item in value.values():
            exact_json(item)
    elif isinstance(value, list):
        for item in value:
            exact_json(item)


class Poly:
    """Sparse Q[variables], monomial = sorted tuple of (name, exponent)."""
    def __init__(self, terms=None):
        self.terms = {m: Fraction(c) for m, c in (terms or {}).items() if c}

    @staticmethod
    def const(c):
        return Poly({(): Fraction(c)})

    @staticmethod
    def var(v):
        return Poly({((v, 1),): Fraction(1)})

    def __add__(self, other):
        terms = dict(self.terms)
        for mon, coeff in other.terms.items():
            terms[mon] = terms.get(mon, Fraction(0)) + coeff
        return Poly(terms)

    def __neg__(self):
        return Poly({m: -c for m, c in self.terms.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        terms = {}
        for a, ca in self.terms.items():
            for b, cb in other.terms.items():
                exps = dict(a)
                for v, e in b:
                    exps[v] = exps.get(v, 0) + e
                mon = tuple(sorted(exps.items()))
                terms[mon] = terms.get(mon, Fraction(0)) + ca * cb
        return Poly(terms)

    def __pow__(self, power):
        integer(power)
        answer, base = Poly.const(1), self
        while power:
            if power & 1:
                answer = answer * base
            power //= 2
            if power:
                base = base * base
        return answer

    def substitute(self, replacements):
        total = Poly()
        for mon, coeff in self.terms.items():
            term = Poly.const(coeff)
            for var, power in mon:
                term = term * replacements.get(var, Poly.var(var)) ** power
            total = total + term
        return total

    def evaluate(self, values):
        result = Fraction(0)
        for mon, coeff in self.terms.items():
            term = coeff
            for var, power in mon:
                term *= Fraction(values[var]) ** power
            result += term
        return result

    def degree(self, variable):
        return max((dict(m).get(variable, 0) for m in self.terms), default=0)

    def constant(self):
        if any(m for m in self.terms):
            return None
        return self.terms.get((), Fraction(0))

    def coefficients(self):
        result = [Fraction(0)] * (self.degree("n") + 1)
        for mon, coeff in self.terms.items():
            if any(var != "n" for var, _ in mon):
                raise ValueError("univariate expression required")
            result[dict(mon).get("n", 0)] += coeff
        while len(result) > 1 and not result[-1]:
            result.pop()
        return result

    def serialize(self):
        return [{"coefficient": str(c), "powers": dict(m)}
                for m, c in sorted(self.terms.items())]


class Rational:
    """A rational expression together with all its written domain guards."""
    def __init__(self, numerator, denominator=None, guards=()):
        self.num = numerator
        self.den = denominator if denominator is not None else Poly.const(1)
        self.guards = tuple(guards)

    @staticmethod
    def const(c):
        return Rational(Poly.const(c))

    def __add__(self, other):
        return Rational(self.num * other.den + other.num * self.den,
                        self.den * other.den, self.guards + other.guards)

    def __neg__(self):
        return Rational(-self.num, self.den, self.guards)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Rational(self.num * other.num, self.den * other.den,
                        self.guards + other.guards)

    def __truediv__(self, other):
        return Rational(self.num * other.den, self.den * other.num,
                        self.guards + other.guards + (other.num,))

    def __pow__(self, power):
        return Rational(self.num ** power, self.den ** power, self.guards)

    def shift(self):
        replacement = {"n": Poly.var("n") + Poly.const(1)}
        return Rational(self.num.substitute(replacement), self.den.substitute(replacement),
                        [g.substitute(replacement) for g in self.guards])

    def evaluate(self, n):
        env = {"n": n}
        if any(g.evaluate(env) == 0 for g in self.guards):
            return None
        den = self.den.evaluate(env)
        return None if not den else self.num.evaluate(env) / den

    def polynomial(self):
        den = self.den.constant()
        if den is None or not den:
            raise Unsupported("polynomial with division by nonzero constants required")
        if any(g.constant() is None or not g.constant() for g in self.guards):
            raise Unsupported("polynomial expressions cannot have variable domain guards")
        return self.num * Poly.const(1 / den)


def parse(expression, variables=("n",), operations=None):
    if not isinstance(expression, str):
        raise ValueError("expression must be a string")
    allowed = set(variables)
    operations = operations or {}
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid expression") from exc

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return Rational.const(node.value)
        if isinstance(node, ast.Name) and node.id in allowed:
            return Rational(Poly.var(node.id))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = visit(node.operand)
            return -val if isinstance(node.op, ast.USub) else val
        if isinstance(node, ast.BinOp):
            a = visit(node.left)
            if isinstance(node.op, ast.Pow):
                if not isinstance(node.right, ast.Constant) or type(node.right.value) is not int:
                    raise ValueError("power must be a nonnegative integer literal")
                return a ** integer(node.right.value)
            b = visit(node.right)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id not in operations or node.keywords:
                raise ValueError("undeclared operation")
            arity, body = operations[node.func.id]
            if len(node.args) != arity:
                raise ValueError("wrong operation arity")
            args = [visit(a).polynomial() for a in node.args]
            return Rational(body.substitute({"x" + str(i): a for i, a in enumerate(args)}))
        raise ValueError("expression outside the exact algebraic grammar")

    return visit(tree.body)


def polynomial_input(expression, variables):
    try:
        return parse(expression, variables).polynomial()
    except Unsupported as exc:
        raise ValueError("polynomial map or native operation requires constant divisors") from exc


def ceil_fraction(q):
    return -((-q.numerator) // q.denominator)


def sign(q):
    return (q > 0) - (q < 0)


def root_cutoff(polynomial):
    cs = polynomial.coefficients()
    if len(cs) <= 1:
        return 1
    ratio = max(abs(c / cs[-1]) for c in cs[:-1])
    return 2 + ceil_fraction(ratio)


def bound(expression, start):
    return max([start] + [root_cutoff(p)
                         for p in (expression.num, expression.den) + expression.guards])


def tail_sign(expression):
    if any(not p.terms for p in expression.guards) or not expression.den.terms:
        return None
    return sign(expression.num.coefficients()[-1]) * sign(expression.den.coefficients()[-1])


OPS = {
    "eq": lambda s: s == 0, "ne": lambda s: s != 0,
    "lt": lambda s: s < 0, "le": lambda s: s <= 0,
    "gt": lambda s: s > 0, "ge": lambda s: s >= 0,
}


def ranges(prefix, tail, start, key="value"):
    rows = []
    for n, value in enumerate(prefix + [tail], start):
        end = None if n == start + len(prefix) else n
        if rows and rows[-1][key] == value:
            rows[-1]["hi"] = end
        else:
            rows.append({"lo": n, "hi": end, key: value})
    return rows


def relation_expression(difference, operator, start):
    if operator not in OPS:
        raise ValueError("unknown relation operator")
    cutoff = bound(difference, start)
    signs = []
    for n in range(start, cutoff):
        val = difference.evaluate(n)
        signs.append(None if val is None else sign(val))
    tail = tail_sign(difference)
    values = [None if s is None else OPS[operator](s) for s in signs]
    eventual = None if tail is None else OPS[operator](tail)
    intervals = ranges(values, eventual, start)
    first = next((r for r in intervals if r["value"] is not True), None)
    result = {"status": "proved" if first is None else
              ("undefined" if first["value"] is None else "refuted"),
              "least_failure": None if first is None else first["lo"],
              "intervals": intervals, "eventual_from": intervals[-1]["lo"],
              "eventual_value": eventual}
    proof = {"cutoff": cutoff, "signs": signs, "tail_sign": tail}
    return {"result": result, "proof": proof}


def relation(lhs, op, rhs, start):
    return relation_expression(parse(lhs) - parse(rhs), op, start)


def admit_polynomial(expr, minimum, start):
    polynomial = parse(expr).polynomial()
    vals = [polynomial.evaluate({"n": n})
            for n in range(start, start + polynomial.degree("n") + 1)]
    differences = []
    while vals:
        differences.append(vals[0])
        vals = [b - a for a, b in zip(vals, vals[1:])]
    if any(v.denominator != 1 for v in differences):
        raise Unsupported("length or count is not integer-valued on all integer indices")
    check = relation(expr, "ge", str(minimum), start)
    if check["result"]["status"] != "proved":
        raise Unsupported("constructive parameter does not meet its uniform lower bound")
    return {"kind": "polynomial", "forward_differences": [str(v) for v in differences],
            "minimum": minimum, "range": check}


def admit_length(expr, start):
    if isinstance(expr, str):
        return admit_polynomial(expr, 1, start)
    if not isinstance(expr, dict):
        raise ValueError("invalid length scalar")
    if set(expr) == {"exp"}:
        return {"kind": "exp", "base": integer(expr["exp"], 2)}
    if set(expr) == {"ceil_log"}:
        base, arg = expr["ceil_log"]
        return {"kind": "ceil_log", "base": integer(base, 2),
                "argument": admit_polynomial(arg, 2, start)}
    raise Unsupported("length is outside the polynomial/logarithm/exponential proof rules")


def ceil_log(base, argument):
    if argument <= 0:
        raise ValueError("positive logarithm argument required")
    power, depth = 1, 0
    while power < argument:
        power *= base
        depth += 1
    return depth


def scalar_value(expr, n):
    if isinstance(expr, str):
        val = parse(expr).evaluate(n)
        if val is None:
            raise ValueError("undefined scalar")
        return val
    if set(expr) == {"exp"}:
        return Fraction(integer(expr["exp"], 2) ** n)
    if set(expr) == {"ceil_log"}:
        base, arg = expr["ceil_log"]
        return Fraction(ceil_log(integer(base, 2), scalar_value(arg, n)))
    if set(expr) == {"ceil_div"}:
        arg, divisor = expr["ceil_div"]
        return Fraction(ceil_fraction(scalar_value(arg, n) / integer(divisor, 1)))
    raise ValueError("unknown scalar")


def growth(expr):
    if isinstance(expr, str):
        val = parse(expr)
        if not val.num.terms:
            return {"kind": "zero"}
        result = {"kind": "power", "degree": val.num.degree("n") - val.den.degree("n")}
        if tail_sign(val) == -1:
            result["sign"] = -1
        return result
    if "exp" in expr:
        return {"kind": "exp", "base": expr["exp"]}
    if "ceil_log" in expr:
        base, arg = expr["ceil_log"]
        g = growth(arg)
        if g["kind"] == "power" and g["degree"] > 0:
            return {"kind": "log"}
        return {"kind": "zero"} if scalar_value(expr, 1) == 0 else {"kind": "power", "degree": 0}
    if "ceil_div" in expr:
        g = growth(expr["ceil_div"][0])
        if g["kind"] == "power" and g["degree"] < 0:
            return {"kind": "power", "degree": 0}
        return g
    raise ValueError("unknown growth scalar")


def profile(d, cost, cp, margin, viewport, burden="0"):
    p = {"d": d, "cost": cost, "B": burden, "C_P": cp,
         "margin": margin, "viewport_min": viewport}
    return p, {key: growth(value) for key, value in p.items()}


def recurrence(claim, start):
    closed = parse(claim["closed"])
    initial = parse(claim["initial"])
    step = closed.shift() - parse(claim["multiplier"]) * closed - parse(claim["increment"])
    certificate = relation_expression(step, "eq", start)
    base, expected = closed.evaluate(start), initial.evaluate(start)
    if base is None or expected is None:
        status, failed = "undefined", start
    elif base != expected:
        status, failed = "refuted", start
    else:
        status = certificate["result"]["status"]
        f = certificate["result"]["least_failure"]
        failed = None if f is None else f + 1
    result = {"status": status, "least_failure": failed,
              "base_value": None if base is None else str(base),
              "base_expected": None if expected is None else str(expected),
              "step": certificate["result"]}
    return result, {"step": certificate["proof"]}


def left_inverse(claim, start):
    if (type(claim["forward"]) is not list or type(claim["inverse"]) is not list
            or any(type(v) is not str for v in claim["forward"] + claim["inverse"])):
        raise ValueError("forward and inverse must be lists of polynomial strings")
    k, d = len(claim["inverse"]), len(claim["forward"])
    xs = ["x" + str(i) for i in range(k)]
    ys = ["y" + str(i) for i in range(d)]
    forward = [polynomial_input(s, ["n"] + xs) for s in claim["forward"]]
    inverse = [polynomial_input(s, ["n"] + ys) for s in claim["inverse"]]
    substitutions = dict(zip(ys, forward))
    residues = [p.substitute(substitutions) - Poly.var(xs[i])
                for i, p in enumerate(inverse)]
    witness = None
    if any(p.terms for p in residues):
        degree = max(p.degree("n") for p in residues)
        for n in range(start, start + degree + 1):
            fixed = [p.substitute({"n": Poly.const(n)}) for p in residues]
            index = next((i for i, p in enumerate(fixed) if p.terms), None)
            if index is None:
                continue
            p = fixed[index]
            for values in product(*[range(p.degree(x) + 1) for x in xs]):
                val = p.evaluate(dict(zip(xs, values)))
                if val:
                    witness = {"n": n, "x": list(values), "coordinate": index, "residual": str(val)}
                    break
            if witness is not None:
                break
        if witness is None:
            raise ArithmeticError("nonzero polynomial lacks the proved finite-grid witness")
    return {"status": "proved" if witness is None else "refuted",
            "faithful": True if witness is None else None,
            "least_failure": None if witness is None else witness["n"], "witness": witness}, {
            "residuals": [p.serialize() for p in residues]}


def local_algebra(claim):
    q = integer(claim["alphabet"], 2)
    if type(claim["operations"]) is not dict or type(claim["laws"]) is not list:
        raise ValueError("operations must be a dictionary and laws a list")
    ops, values, closed = {}, {}, True
    for name, definition in claim["operations"].items():
        if not isinstance(name, str) or not name.isidentifier():
            raise ValueError("operation name must be an identifier")
        arity = integer(definition["arity"], 1)
        variables = ["x" + str(i) for i in range(arity)]
        polynomial = polynomial_input(definition["expr"], variables)
        ops[name] = (arity, polynomial)
        results = [polynomial.evaluate(dict(zip(variables, args)))
                   for args in product(range(q), repeat=arity)]
        if any(v.denominator != 1 or not 0 <= v < q for v in results):
            closed = False
        values[name] = [str(v) for v in results]
    laws, law_values, seen = [], {}, set()
    for law in claim["laws"]:
        lid, variables = law["id"], law["variables"]
        if not isinstance(lid, str) or lid in seen:
            raise ValueError("unique law identifiers required")
        seen.add(lid)
        if (type(variables) is not list or any(type(v) is not str for v in variables)
                or len(set(variables)) != len(variables)
                or any(not v.isidentifier() for v in variables)):
            raise ValueError("distinct variable identifiers required")
        def native_term(node):
            if isinstance(node, ast.Name) and node.id in variables:
                return
            if isinstance(node, ast.Constant) and type(node.value) is int and 0 <= node.value < q:
                return
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                    and node.func.id in ops and not node.keywords
                    and len(node.args) == ops[node.func.id][0]):
                for argument in node.args:
                    native_term(argument)
                return
            raise ValueError("laws must use variables, alphabet constants and declared native operations")
        for side in (law["lhs"], law["rhs"]):
            native_term(ast.parse(side.strip(), mode="eval").body)
        lhs = parse(law["lhs"], variables, ops).polynomial()
        rhs = parse(law["rhs"], variables, ops).polynomial()
        residuals, witness = [], None
        for args in product(range(q), repeat=len(variables)):
            env = dict(zip(variables, args))
            a, b = lhs.evaluate(env), rhs.evaluate(env)
            residuals.append(str(a - b))
            if witness is None and a != b:
                witness = {"arguments": env, "lhs": str(a), "rhs": str(b)}
        laws.append({"id": lid, "holds": witness is None, "witness": witness})
        law_values[lid] = residuals
    valid = closed and all(row["holds"] for row in laws)
    return {"status": "proved" if valid else "refuted", "closed": closed, "laws": laws,
            "induction": {"base_dimension": 0, "step": "append_coordinate", "all_dimensions": valid}}, {
            "operation_values": values, "law_values": law_values}


def construct(claim, start, resolved, specifications):
    kind = claim["kind"]
    if kind == "word":
        q = integer(claim["alphabet"], 2)
        parallel = integer(claim["parallel"], 1)
        length = claim["length"]
        admission = admit_length(length, start)
        absorbed = []
        rejected = []
        law_status = "not_requested"
        if "algebra" in claim:
            aid = claim["algebra"]
            if aid not in resolved or specifications[aid]["kind"] != "local_algebra":
                raise ValueError("algebra reference must precede its word construction")
            if specifications[aid]["alphabet"] != q:
                raise ValueError("alphabet differs from referenced algebra")
            if not resolved[aid]["result"].get("closed", False):
                raise Unsupported("referenced operations are not closed on the alphabet")
            absorbed = [law["id"] for law in resolved[aid]["result"]["laws"] if law["holds"]]
            rejected = [{"id": law["id"], "least_failure": start,
                         "constant_letters": law["witness"]["arguments"]}
                        for law in resolved[aid]["result"]["laws"] if not law["holds"]]
            law_status = "proved" if resolved[aid]["result"]["status"] == "proved" else "partial"
        rounds = {"ceil_div": [length, parallel]}
        p, g = profile(length, length, rounds, "1/2", str(q - 1))
        return {"status": "proved", "faithful": True, "profile": p, "growth": g,
                "absorbed_laws": absorbed, "rejected_laws": rejected, "law_status": law_status,
                "lower_bounds": {"dimension": length, "rounds": rounds}}, {
                "rule": "alphabet_capacity", "admission": {"length": admission},
                "induction": "append_coordinate", "algebra": claim.get("algebra")}
    if kind == "residue_code":
        count, slots = claim["count"], integer(claim["slots"], 1)
        admission = admit_polynomial(count, 1, start)
        check = relation(count, "le", str(slots), start)
        failed = check["result"]["least_failure"]
        witness = None if failed is None else {"n": failed, "i": 0, "j": slots, "image": 0}
        p, g = profile("1", count, "1", "1/2", str(slots - 1))
        return {"status": check["result"]["status"], "faithful": check["result"],
                "least_failure": failed, "witness": witness, "profile": p, "growth": g,
                "profile_scope": "faithful_indices",
                "growth_scope": "eventually_faithful_scheme" if check["result"]["eventual_value"]
                else "nominal_formulas_only"}, {
                "rule": "pigeonhole_residue", "admission": {"count": admission},
                "capacity": check["proof"]}
    if kind == "grid":
        side = claim["side"]
        axes = integer(claim["axes"], 1)
        parallel = integer(claim["parallel"], 1)
        width, error = claim["width"], claim["error"]
        admission = admit_polynomial(side, 2, start)
        checks = {"width": relation(width, "gt", "0", start),
                  "error": relation(error, "ge", "0", start)}
        if any(c["result"]["status"] != "proved" for c in checks.values()):
            raise Unsupported("grid width must be positive and error nonnegative at every index")
        count = "(" + side + ")**" + str(axes)
        delta = "(" + width + ")/((" + side + ")-1)"
        radius = "(" + delta + ")/2"
        margin = "(" + radius + ")-(" + error + ")"
        viewport = "2*(" + error + ")*((" + side + ")-1)"
        clearance = relation(margin, "gt", "0", start)
        failed = clearance["result"]["least_failure"]
        witness = None
        if failed is not None:
            gap = parse(delta).evaluate(failed)
            witness = {"n": failed, "first": ["0"] * axes,
                       "second": [str(gap)] + ["0"] * (axes - 1),
                       "midpoint": [str(gap / 2)] + ["0"] * (axes - 1),
                       "error": str(parse(error).evaluate(failed))}
        p, g = profile(str(axes), str(axes) + "*(" + count + ")",
                       str((axes + parallel - 1) // parallel), margin, viewport)
        return {"status": "proved", "faithful": True, "profile": p, "growth": g,
                "delta": delta, "task_radius": radius, "grid_margin": margin,
                "clearance": clearance["result"], "viewport_bound_kind": "strict_infimum",
                "count": count, "lower_bounds": {"separation": delta, "viewport_infimum": viewport},
                "packing_witness": witness}, {"rule": "linfinity_grid_packing",
                "admission": {"side": admission}, "checks": checks,
                "clearance": clearance["proof"]}
    if kind == "simplex":
        vertices, ambient = claim["vertices"], integer(claim["ambient"], 0)
        admission = admit_polynomial(vertices, 2, start)
        needed = "(" + vertices + ")-1"
        feasible = relation(needed, "le", str(ambient), start)
        failed = feasible["result"]["least_failure"]
        obstruction = None if failed is None else {"n": failed,
                      "required": int(parse(needed).evaluate(failed)), "available": ambient}
        return {"status": feasible["result"]["status"], "minimum_dimension": needed,
                "feasible": feasible["result"], "least_failure": failed, "obstruction": obstruction}, {
                "rule": "affine_rank", "admission": {"vertices": admission},
                "dimension": feasible["proof"]}
    if kind == "reversal_wiring":
        wires = claim["wires"]
        admission = admit_polynomial(wires, 1, start)
        crossings = "(" + wires + ")*((" + wires + ")-1)/2"
        zero = relation(crossings, "eq", "0", start)
        return {"status": "proved", "crossings": crossings, "zero_crossings": zero["result"],
                "growth": growth(crossings), "lower_bound": crossings}, {
                "rule": "pairwise_order_reversal", "admission": {"wires": admission},
                "zero_crossings": zero["proof"]}
    if kind == "zoom":
        count = claim["count"]
        branching, capacity = integer(claim["branching"], 2), integer(claim["leaf_capacity"], 1)
        admission = admit_polynomial(count, 1, start)
        depth = {"ceil_log": [branching, "(" + count + ")/" + str(capacity)]}
        return {"status": "proved", "depth": depth, "growth": growth(depth),
                "capacity_rule": "P*F**h", "lower_bound": depth}, {
                "rule": "branching_capacity_induction", "admission": {"count": admission},
                "base_capacity": capacity, "branching": branching}
    if kind == "product_code":
        left, right, mode = claim["left"], claim["right"], claim["mode"]
        if mode not in ("flat", "split"):
            raise ValueError("product code mode must be flat or split")
        admission = {"left": admit_polynomial(left, 1, start),
                     "right": admit_polynomial(right, 1, start)}
        count = "(" + left + ")*(" + right + ")"
        nontrivial = relation(count, "ge", "2", start)
        if nontrivial["result"]["status"] != "proved":
            raise Unsupported("pair query lower bound requires at least two states at every index")
        dimension = count if mode == "flat" else "(" + left + ")+(" + right + ")"
        p, g = profile(dimension, dimension, "1", "1/2", "1")
        return {"status": "proved", "faithful": True, "profile": p, "growth": g,
                "task": {"kind": "pair_equality", "left": left, "right": right, "parallel": 2},
                "lower_bounds": {"format_dimension": dimension, "rounds": "1"}}, {
                "rule": "one_hot_pair_query", "admission": admission, "nontrivial": nontrivial,
                "mode": mode}
    raise Unsupported("no proof rule for kind " + str(kind))


def rational_equal(a, b):
    diff = parse(a) - parse(b)
    return not diff.num.terms


def compare(comparison, start, resolved):
    names = comparison["schemes"]
    if type(names) is not list or len(names) < 2 or len(set(names)) != len(names):
        raise ValueError("at least two distinct scheme identifiers required")
    if any(name not in resolved for name in names):
        raise ValueError("unknown scheme reference")
    schemes = [resolved[name] for name in names]
    if any(s["kind"] != "product_code" or s["result"]["status"] != "proved" for s in schemes):
        raise Unsupported("comparison requires proved product-code task contracts")
    task = schemes[0]["result"]["task"]
    for scheme in schemes[1:]:
        other = scheme["result"]["task"]
        if any(not rational_equal(task[k], other[k]) for k in ("left", "right")):
            raise ValueError("cannot compare different semantic families or tasks")
    metrics = comparison["metrics"]
    if not metrics or any(sense not in ("min", "max") for sense in metrics.values()):
        raise ValueError("nonempty min/max metric map required")
    differences = {}
    cutoff = start
    for i, name_a in enumerate(names):
        for j, name_b in enumerate(names):
            if i == j:
                continue
            exprs = []
            for metric, sense in metrics.items():
                a = schemes[i]["result"]["profile"].get(metric)
                b = schemes[j]["result"]["profile"].get(metric)
                if not isinstance(a, str) or not isinstance(b, str):
                    raise Unsupported("Pareto sign kernel requires rational selected profiles")
                difference = parse(a) - parse(b) if sense == "min" else parse(b) - parse(a)
                exprs.append(difference)
                cutoff = max(cutoff, bound(difference, start))
            differences[(name_a, name_b)] = exprs

    def frontier(n):
        winners = []
        for b in names:
            dominated = False
            for a in names:
                if a == b:
                    continue
                exprs = differences[(a, b)]
                signs = [tail_sign(e) if n is None else
                         (None if e.evaluate(n) is None else sign(e.evaluate(n))) for e in exprs]
                if any(s is None for s in signs):
                    raise ValueError("undefined profile in Pareto comparison")
                if all(s <= 0 for s in signs) and any(s < 0 for s in signs):
                    dominated = True
                    break
            if not dominated:
                winners.append(b)
        return winners

    intervals = ranges([frontier(n) for n in range(start, cutoff)], frontier(None), start, "frontier")
    crossover = None
    if len(intervals) == 2 and all(len(row["frontier"]) == 1 for row in intervals):
        crossover = {"index": intervals[1]["lo"], "before": intervals[0]["frontier"][0],
                     "after": intervals[1]["frontier"][0]}
    return {"id": comparison["id"], "result": {"intervals": intervals,
            "eventual_from": intervals[-1]["lo"], "eventual_frontier": intervals[-1]["frontier"],
            "crossover": crossover}, "proof": {"cutoff": cutoff}}


def _solve(spec):
    exact_json(spec)
    if spec.get("version") != 1:
        raise ValueError("input version must be 1")
    start = integer(spec.get("start", 1), 1)
    if not isinstance(spec.get("claims"), list):
        raise ValueError("claims must be a list")
    results, resolved, specifications = [], {}, {}
    for claim in spec["claims"]:
        identifier = claim["id"]
        if not isinstance(identifier, str) or not identifier or identifier in resolved:
            raise ValueError("claim identifiers must be distinct nonempty strings")
        kind = claim["kind"]
        if type(kind) is not str:
            raise ValueError("mathematical kind must be a string")
        try:
            if kind == "relation":
                item = relation(claim["lhs"], claim["op"], claim["rhs"], start)
                result, proof = item["result"], item["proof"]
            elif kind == "recurrence":
                result, proof = recurrence(claim, start)
            elif kind == "left_inverse":
                result, proof = left_inverse(claim, start)
            elif kind == "local_algebra":
                result, proof = local_algebra(claim)
            else:
                result, proof = construct(claim, start, resolved, specifications)
        except Unsupported as exc:
            result, proof = {"status": "unsupported", "reason": str(exc)}, {}
        row = {"id": identifier, "kind": kind, "result": result, "proof": proof}
        results.append(row)
        resolved[identifier] = row
        specifications[identifier] = claim
    comparisons, seen = [], set()
    for comparison in spec.get("comparisons", []):
        cid = comparison["id"]
        if not isinstance(cid, str) or not cid or cid in seen:
            raise ValueError("comparison identifiers must be distinct nonempty strings")
        seen.add(cid)
        try:
            row = compare(comparison, start, resolved)
        except Unsupported as exc:
            row = {"id": cid, "result": {"status": "unsupported", "reason": str(exc)}, "proof": {}}
        comparisons.append(row)
    return {"version": 1, "start": start, "claims": results, "comparisons": comparisons}


def solve(spec):
    """Produce certificates, or raise ValueError for malformed specifications."""
    try:
        if type(spec) is not dict or type(spec.get("comparisons", [])) is not list:
            raise ValueError("a specification dictionary with a comparison list is required")
        return _solve(spec)
    except (KeyError, TypeError, AttributeError, SyntaxError, IndexError) as exc:
        raise ValueError("malformed specification: " + str(exc)) from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    try:
        with args.specification.open(encoding="utf-8") as stream:
            spec = json.load(stream)
        result = solve(spec)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, "invalid specification: " + str(exc) + "\n")
    encoded = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
