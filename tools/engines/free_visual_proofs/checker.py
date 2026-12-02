#!/usr/bin/env python3
"""Q99 exact certificate kernel. Standalone; only Python standard-library imports.

This verifies the policy in SCHEMA.md. It is not a complete theorem prover.
No execution, imports, or native operations can be supplied by a certificate.
"""
import argparse
from fractions import Fraction
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys


class Invalid(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Invalid(message)


def keys(value, required, optional=()):
    need(type(value) is dict, "expected a JSON record")
    need(set(required) <= set(value) <= set(required) | set(optional),
         "record fields differ from the declared schema: " + repr(sorted(value)))


def integer(value, lower=0, upper=100000):
    need(type(value) is int and lower <= value <= upper, "integer outside the permitted range")
    return value


def rational(value):
    need(type(value) is str and len(value) <= 512 and
         re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value) is not None,
         "expected an exact rational string")
    return Fraction(value)


def rat(value):
    return str(value.numerator) if value.denominator == 1 else str(value.numerator) + "/" + str(value.denominator)


def identifier(value):
    need(type(value) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", value) is not None,
         "invalid identifier")
    return value


def sequence(value, bound=256):
    need(type(value) is list and len(value) <= bound, "expected a bounded JSON array")
    return value


def rel_ok(value, relation):
    need(relation in ("eq", "ge", "gt"), "unknown comparison")
    return value == 0 if relation == "eq" else value >= 0 if relation == "ge" else value > 0


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def bad_number(value):
    raise Invalid("floating-point and nonfinite JSON numbers are forbidden")


def load_json(text):
    need(len(text) <= 8000000, "input exceeds the kernel byte budget")
    value = json.loads(text, object_pairs_hook=unique_pairs,
                       parse_float=bad_number, parse_constant=bad_number)
    def visit(node, depth):
        need(depth <= 80, "JSON nesting exceeds the kernel depth budget")
        if type(node) is list:
            for item in node:
                visit(item, depth + 1)
        elif type(node) is dict:
            for item in node.values():
                visit(item, depth + 1)
    visit(value, 0)
    return value


class Ring:
    """Sparse rational polynomials; exponent vectors follow an explicit variable list."""
    def __init__(self, variables):
        self.variables = tuple(variables)
        self.dimension = len(variables)
        self.unit = (0,) * self.dimension

    def const(self, value):
        value = Fraction(value)
        return {} if value == 0 else {self.unit: value}

    def var(self, name):
        need(name in self.variables, "undeclared scalar variable: " + str(name))
        exponents = [0] * self.dimension
        exponents[self.variables.index(name)] = 1
        return {tuple(exponents): Fraction(1)}

    def clean(self, poly):
        result = {e: c for e, c in poly.items() if c}
        need(len(result) <= 4096 and all(sum(e) <= 32 for e in result), "polynomial budget exceeded")
        need(all(abs(c.numerator).bit_length() <= 8192 and c.denominator.bit_length() <= 8192
                 for c in result.values()), "coefficient budget exceeded")
        return result

    def add(self, a, b):
        result = dict(a)
        for e, c in b.items():
            result[e] = result.get(e, Fraction(0)) + c
        return self.clean(result)

    def scale(self, c, a):
        return self.clean({e: c * v for e, v in a.items()})

    def sub(self, a, b):
        return self.add(a, self.scale(Fraction(-1), b))

    def mul(self, a, b):
        need(len(a) * len(b) <= 1000000, "polynomial multiplication budget exceeded")
        result = {}
        for ea, ca in a.items():
            for eb, cb in b.items():
                e = tuple(x + y for x, y in zip(ea, eb))
                result[e] = result.get(e, Fraction(0)) + ca * cb
        return self.clean(result)

    def power(self, a, exponent):
        integer(exponent, 0, 16)
        result = self.const(1)
        for unused in range(exponent):
            result = self.mul(result, a)
        return result

    def evaluate(self, poly, values):
        result = Fraction(0)
        for exponents, coefficient in poly.items():
            term = coefficient
            for name, exponent in zip(self.variables, exponents):
                if exponent:
                    need(name in values, "missing variable in exact evaluation")
                    term *= values[name] ** exponent
            result += term
        return result

    def substitute(self, poly, replacements):
        result = {}
        for exponents, coefficient in poly.items():
            term = self.const(coefficient)
            for name, exponent in zip(self.variables, exponents):
                if exponent:
                    term = self.mul(term, self.power(replacements.get(name, self.var(name)), exponent))
            result = self.add(result, term)
        return result

    def used(self, poly):
        return {name for e in poly for name, power in zip(self.variables, e) if power}

    def degree(self, poly):
        return max((sum(e) for e in poly), default=0)

    def pack(self, poly):
        return [[rat(poly[e]), list(e)] for e in sorted(poly)]

    def unpack(self, data):
        result = {}
        last = None
        for term in sequence(data, 4096):
            need(type(term) is list and len(term) == 2, "invalid polynomial term")
            coefficient = rational(term[0])
            e = tuple(integer(x, 0, 32) for x in sequence(term[1], self.dimension))
            need(len(e) == self.dimension and coefficient != 0, "noncanonical polynomial")
            need(last is None or last < e, "polynomial terms must be sorted and unique")
            result[e] = coefficient
            last = e
        return self.clean(result)


class Context:
    def __init__(self, spec):
        keys(spec, ("version", "name", "family", "layout", "gram", "axioms", "construction",
                    "observations", "claim", "profile", "cover"), ("display", "induction"))
        need(spec["version"] == 1 and type(spec["version"]) is int, "unsupported schema version")
        need(type(spec["name"]) is str and len(spec["name"]) <= 300, "invalid descriptive name")
        self.spec = spec
        self.family = spec["family"]
        need(type(self.family) is dict and self.family.get("kind") in ("real", "integer"), "unsupported parameter family")
        self.kind = self.family["kind"]
        self.layout = [identifier(n) for n in sequence(spec["layout"], 4)]
        self.params = []
        if self.kind == "real":
            keys(self.family, ("kind", "parameters"))
            for parameter in sequence(self.family["parameters"], 3):
                keys(parameter, ("name", "lower", "upper", "cuts"))
                identifier(parameter["name"])
                lo = None if parameter["lower"] is None else rational(parameter["lower"])
                hi = None if parameter["upper"] is None else rational(parameter["upper"])
                need(lo is None or hi is None or lo <= hi, "empty parameter interval")
                cuts = sorted(set(rational(x) for x in sequence(parameter["cuts"], 8)))
                need(all((lo is None or lo <= x) and (hi is None or x <= hi) for x in cuts), "cut outside parameter domain")
                self.params.append({"name": parameter["name"], "lo": lo, "hi": hi, "cuts": cuts})
            need(self.params, "a real family needs at least one parameter")
        else:
            keys(self.family, ("kind", "variable", "start"))
            name = identifier(self.family["variable"])
            start = integer(self.family["start"], 0, 10000)
            self.params = [{"name": name, "lo": Fraction(start), "hi": None, "cuts": []}]
            need(not self.layout and not spec["axioms"], "integer fragment has no varying metric layout or optional axioms")
        self.names = self.layout + [p["name"] for p in self.params]
        need(len(set(self.names)) == len(self.names), "duplicate variable")
        self.ring = Ring(self.names + ["$answer"])
        self.points = {}
        self.leaks = []
        gram = sequence(spec["gram"], 3)
        need(len(gram) == 3, "a symmetric two-dimensional Gram matrix needs three entries")
        self.gram = [self.expr(x, "scalar") for x in gram]
        need(all(self.ring.used(p) <= set(self.layout) and self.ring.degree(p) <= 1 for p in self.gram),
             "Gram entries must be affine in layout variables only")
        self.axioms = []
        for ax in sequence(spec["axioms"], 6):
            keys(ax, ("id", "expr", "relation"))
            name = identifier(ax["id"])
            poly = self.expr(ax["expr"], "scalar")
            need(self.ring.used(poly) <= set(self.layout) and self.ring.degree(poly) <= 1,
                 "ambient constraints must be affine in layout variables only")
            rel_ok(Fraction(0), ax["relation"])
            need(name not in [a["id"] for a in self.axioms], "duplicate ambient axiom")
            self.axioms.append({"id": name, "poly": poly, "relation": ax["relation"]})
        for node in sequence(spec["construction"], 64):
            need(type(node) is dict, "invalid construction record")
            name = identifier(node.get("id"))
            need(name not in self.points, "duplicate constructed point")
            op = node.get("op")
            if op == "point":
                keys(node, ("id", "op", "xy"))
                xy = sequence(node["xy"], 2)
                need(len(xy) == 2, "point needs two coordinates")
                point = [self.expr(x, "coordinate") for x in xy]
            elif op == "mix":
                keys(node, ("id", "op", "terms"))
                terms = sequence(node["terms"], 32)
                need(terms, "empty affine combination")
                point = [{}, {}]
                total = Fraction(0)
                for term in terms:
                    need(type(term) is list and len(term) == 2, "invalid affine term")
                    weight = rational(term[0])
                    operand = self.point(term[1])
                    total += weight
                    point = [self.ring.add(point[i], self.ring.scale(weight, operand[i])) for i in range(2)]
                need(total == 1, "affine combination weights do not sum to one")
            elif op == "translate":
                keys(node, ("id", "op", "point", "from", "to"))
                p, a, b = self.point(node["point"]), self.point(node["from"]), self.point(node["to"])
                point = [self.ring.add(p[i], self.ring.sub(b[i], a[i])) for i in range(2)]
            else:
                raise Invalid("operation outside the frozen construction signature")
            self.points[name] = point
        need(self.points, "construction must specify at least one point")
        need(type(spec["observations"]) is dict and 1 <= len(spec["observations"]) <= 32, "invalid observations")
        self.observations = {}
        for name, term in spec["observations"].items():
            identifier(name)
            need(self.has_geometry(term), "observation has no geometric measurement")
            self.observations[name] = self.expr(term, "observation")
        self.claims = []
        for claim in sequence(spec["claim"], 16):
            keys(claim, ("expr", "relation"), ("rhs",))
            need(claim["expr"] in self.observations, "unknown claim observation")
            rhs = self.expr(claim.get("rhs", "0"), "scalar")
            rel_ok(Fraction(0), claim["relation"])
            self.claims.append((self.ring.sub(self.observations[claim["expr"]], rhs), claim["relation"]))
        need(self.claims, "empty universal claim")
        self.profile = sequence(spec["profile"], 32)
        need(len(set(self.profile)) == len(self.profile) and
             all(x in self.observations for x in self.profile), "invalid observation profile")
        need({c["expr"] for c in spec["claim"]} <= set(self.profile), "profile must include claimed observations")
        self.cells = self.make_cells() if self.kind == "real" else []
        if self.kind == "real":
            need("induction" not in spec, "induction data in a real-family specification")
            self.cover = list(range(len(self.cells))) if spec["cover"] == "all" else sequence(spec["cover"], 512)
            need(self.cover and all(type(x) is int and 0 <= x < len(self.cells) for x in self.cover), "invalid cell index")
            need(len(self.cover) == len(set(self.cover)), "duplicate or overlapping canonical cell")
            self.cover = sorted(self.cover)
        else:
            need("induction" in spec and "display" not in spec and not self.leaks, "integer family needs native induction data")
            self.prepare_induction()
        if not self.leaks:
            need("display" not in spec, "display contract without an answer-valued constructor")

    def point(self, name):
        need(type(name) is str and name in self.points, "point must reference an earlier constructed point")
        return self.points[name]

    def has_geometry(self, term):
        if type(term) is not list or not term:
            return False
        if term[0] in ("coord", "q", "orient", "area"):
            return True
        return any(self.has_geometry(x) for x in term[1:])

    def expr(self, term, mode, depth=0):
        need(depth <= 40, "expression nesting exceeds budget")
        r = self.ring
        if type(term) is str:
            if term in self.names:
                need(mode != "coordinate" or term not in self.layout, "layout choices cannot supply subject coordinates")
                return r.var(term)
            return r.const(rational(term))
        need(type(term) is list and term and type(term[0]) is str, "invalid scalar expression")
        op = term[0]
        def rec(x):
            return self.expr(x, mode, depth + 1)
        if op in ("+", "-"):
            need(len(term) == 3, "binary arithmetic arity")
            return r.add(rec(term[1]), rec(term[2])) if op == "+" else r.sub(rec(term[1]), rec(term[2]))
        if op == "scale":
            need(len(term) == 3, "scalar multiplication arity")
            return r.scale(rational(term[1]), rec(term[2]))
        if op in ("*", "pow"):
            need(mode != "coordinate", "nonlinear calculation is forbidden in construction coordinates")
            need(len(term) == 3, "polynomial arithmetic arity")
            return r.mul(rec(term[1]), rec(term[2])) if op == "*" else r.power(rec(term[1]), term[2])
        if op in ("answer_sign", "lookup_sign"):
            need(mode == "coordinate" and len(term) == (3 if op == "lookup_sign" else 2), "invalid answer constructor")
            source = self.expr(term[1], "scalar", depth + 1)
            self.leaks.append({"operation": op, "source": source})
            s = r.var("$answer")
            if op == "answer_sign":
                return s
            table = sequence(term[2], 3)
            need(len(table) == 3, "sign lookup needs exactly three rational values")
            a, b, c = [rational(v) for v in table]
            return r.add(r.const(b), r.add(r.scale((c - a) / 2, s),
                                         r.scale((a + c) / 2 - b, r.power(s, 2))))
        need(mode == "observation", "operation outside the scalar or coordinate signature")
        if op == "coord":
            need(len(term) == 3, "coordinate observation arity")
            return self.point(term[1])[integer(term[2], 0, 1)]
        if op == "q":
            need(len(term) == 3, "quadrance observation arity")
            a, b = self.point(term[1]), self.point(term[2])
            x, y = [r.sub(b[i], a[i]) for i in range(2)]
            return r.add(r.add(r.mul(self.gram[0], r.power(x, 2)),
                               r.scale(Fraction(2), r.mul(self.gram[1], r.mul(x, y)))),
                         r.mul(self.gram[2], r.power(y, 2)))
        if op == "orient":
            need(len(term) == 4, "orientation observation arity")
            a, b, c = [self.point(x) for x in term[1:]]
            return r.sub(r.mul(r.sub(b[0], a[0]), r.sub(c[1], a[1])),
                         r.mul(r.sub(b[1], a[1]), r.sub(c[0], a[0])))
        if op == "area":
            need(len(term) == 3, "rectangle observation arity")
            a, b = self.point(term[1]), self.point(term[2])
            return r.mul(r.sub(b[0], a[0]), r.sub(b[1], a[1]))
        raise Invalid("unknown observation operation")

    def make_cells(self):
        axes = []
        for p in self.params:
            cuts = set(p["cuts"])
            if p["lo"] is not None:
                cuts.add(p["lo"])
            if p["hi"] is not None:
                cuts.add(p["hi"])
            cuts = sorted(cuts)
            axis = []
            if not cuts:
                axis.append(("open", None, None))
            else:
                if p["lo"] is None:
                    axis.append(("open", None, cuts[0]))
                for i, cut in enumerate(cuts):
                    axis.append(("point", cut, cut))
                    if i + 1 < len(cuts):
                        axis.append(("open", cut, cuts[i + 1]))
                if p["hi"] is None:
                    axis.append(("open", cuts[-1], None))
            axes.append(axis)
        need(math.prod(len(a) for a in axes) <= 512, "cell budget exceeded")
        cells = []
        for indexes in itertools.product(*(range(len(a)) for a in axes)):
            bounds = [axes[i][j] for i, j in enumerate(indexes)]
            sample = {}
            assumptions = []
            for p, (kind, lo, hi) in zip(self.params, bounds):
                name = p["name"]
                v = self.ring.var(name)
                if kind == "point":
                    sample[name] = lo
                    assumptions.append({"key": "cell:" + name + ":eq", "poly": self.ring.sub(v, self.ring.const(lo)), "relation": "eq"})
                else:
                    sample[name] = Fraction(0) if lo is None and hi is None else hi - 1 if lo is None else lo + 1 if hi is None else (lo + hi) / 2
                    if lo is not None:
                        assumptions.append({"key": "cell:" + name + ":lo", "poly": self.ring.sub(v, self.ring.const(lo)), "relation": "gt"})
                    if hi is not None:
                        assumptions.append({"key": "cell:" + name + ":hi", "poly": self.ring.sub(self.ring.const(hi), v), "relation": "gt"})
            cells.append({"indexes": indexes, "bounds": bounds, "sample": sample, "assumptions": assumptions})
        return cells

    def assumptions(self, mask, cell):
        integer(mask, 0, (1 << len(self.axioms)) - 1)
        result = list(self.cells[cell]["assumptions"]) if self.kind == "real" else [
            {"key": "integer:lower", "poly": self.ring.sub(self.ring.var(self.names[0]),
                self.ring.const(self.family["start"])), "relation": "ge"}]
        for i, ax in enumerate(self.axioms):
            if mask & (1 << i):
                result.append({"key": "axiom:" + ax["id"], "poly": ax["poly"], "relation": ax["relation"]})
        return result

    def values(self, data, layout_only=False):
        names = self.layout if layout_only else self.names
        need(type(data) is dict and set(data) == set(names), "countermodel assignment has missing or additional variables")
        return {name: rational(value) for name, value in data.items()}

    def legal_values(self, values, mask):
        for p in self.params:
            v = values[p["name"]]
            need((p["lo"] is None or v >= p["lo"]) and (p["hi"] is None or v <= p["hi"]), "parameter outside its domain")
            if self.kind == "integer":
                need(v.denominator == 1, "nonintegral natural parameter")
        for i, ax in enumerate(self.axioms):
            if mask & (1 << i):
                need(rel_ok(self.ring.evaluate(ax["poly"], values), ax["relation"]), "countermodel violates a retained ambient axiom")

    def locate(self, values):
        matches = []
        for i, cell in enumerate(self.cells):
            if all(values[p["name"]] == lo if kind == "point" else
                   (lo is None or values[p["name"]] > lo) and (hi is None or values[p["name"]] < hi)
                   for p, (kind, lo, hi) in zip(self.params, cell["bounds"])):
                matches.append(i)
        need(len(matches) == 1, "parameter has no unique canonical cell")
        return matches[0]

    def countermodel(self, data, mask):
        values = self.values(data)
        self.legal_values(values, mask)
        results = [self.ring.evaluate(p, values) for p, relation in self.claims]
        need(any(not rel_ok(value, relation) for value, (p, relation) in zip(results, self.claims)), "purported countermodel does not falsify the target")
        return values, {"values": data, "universe": "R^2 with its standard affine operations",
                        "gram": [rat(self.ring.evaluate(p, values)) for p in self.gram],
                        "claim_values": [rat(v) for v in results]}

    def sound_display(self):
        need(self.kind == "real" and self.leaks and "display" in self.spec, "missing sound-display contract")
        display = self.spec["display"]
        keys(display, ("source", "relation"))
        source = self.expr(display["source"], "scalar")
        need(all(leaf["source"] == source for leaf in self.leaks), "answer leaves refer to a different target")
        need(len(self.claims) == 1, "diagnostic display fragment permits one target comparison")
        observed, comparison = self.claims[0]
        need(self.ring.used(observed) <= {"$answer"}, "display equivalence depends on unaudited variables")
        table = []
        for sign in (-1, 0, 1):
            actual = self.ring.evaluate(observed, {"$answer": Fraction(sign)})
            need(rel_ok(actual, comparison) == rel_ok(Fraction(sign), display["relation"]), "answer plot is not a sound sign display")
            table.append({"source_sign": sign, "observed_value": rat(actual)})
        return {"tainted_constructor_count": len(self.leaks), "sign_equivalence": table}

    def rectangle(self, pair):
        need(type(pair) is list and len(pair) == 2, "rectangle needs lower and upper point references")
        return [self.point(pair[0]), self.point(pair[1])]

    def area(self, rectangle):
        a, b = rectangle
        return self.ring.mul(self.ring.sub(b[0], a[0]), self.ring.sub(b[1], a[1]))

    def prepare_induction(self):
        data = self.spec["induction"]
        keys(data, ("whole", "next", "pieces", "old_index", "closed_form", "increment", "base"))
        self.whole = self.rectangle(data["whole"])
        self.next_rectangle = self.rectangle(data["next"])
        self.pieces = [self.rectangle(p) for p in sequence(data["pieces"], 16)]
        need(self.pieces, "empty inductive partition")
        self.old_index = integer(data["old_index"], 0, len(self.pieces) - 1)
        self.formula = self.expr(data["closed_form"], "scalar")
        self.increment = self.expr(data["increment"], "scalar")
        self.base = rational(data["base"])
        need(len(self.claims) == 1 and self.claims[0][1] == "eq" and
             self.claims[0][0] == self.ring.sub(self.area(self.whole), self.formula),
             "inductive claim must state rectangle count equals the declared closed form")
        for rectangle in [self.whole, self.next_rectangle] + self.pieces:
            for p in rectangle:
                for coord in p:
                    need(self.ring.degree(coord) <= 1 and all(c.denominator == 1 for c in coord.values()),
                         "integer rectangle endpoints must be integral affine expressions")
        if self.spec["cover"] != "induction":
            keys(self.spec["cover"], ("prefix_through",))
            integer(self.spec["cover"]["prefix_through"], self.family["start"], self.family["start"] + 200)


def check_cone(ctx, target, relation, assumptions, proof):
    keys(proof, ("equalities", "terms"))
    r = ctx.ring
    by_key = {a["key"]: a for a in assumptions}
    total = {}
    for item in sequence(proof["equalities"], 256):
        keys(item, ("assumption", "multiplier"))
        need(item["assumption"] in by_key and by_key[item["assumption"]]["relation"] == "eq", "invalid equality assumption")
        total = r.add(total, r.mul(by_key[item["assumption"]]["poly"], r.unpack(item["multiplier"])))
    positive = False
    terms = sequence(proof["terms"], 4096)
    need(relation != "eq" or not terms, "equality proof uses an inequality cone")
    for item in terms:
        keys(item, ("coefficient", "square", "factors"))
        c = rational(item["coefficient"])
        need(c > 0, "cone coefficient must be positive")
        square = r.unpack(item["square"])
        product = r.scale(c, r.power(square, 2))
        strict = bool(square) and set(square) == {r.unit}
        for key in sequence(item["factors"], 64):
            need(key in by_key and by_key[key]["relation"] in ("ge", "gt"), "invalid cone factor")
            product = r.mul(product, by_key[key]["poly"])
            strict = strict and by_key[key]["relation"] == "gt"
        total = r.add(total, product)
        positive = positive or strict
    need(total == target, "polynomial proof identity is false")
    need(relation != "gt" or positive, "strict inequality has no strictly positive term")


def check_cells(ctx, mask, cells, expected):
    entries = sequence(cells, 512)
    need(len(entries) == len(expected), "incomplete cell-proof list")
    seen = []
    for entry in entries:
        keys(entry, ("cell", "proofs"))
        i = integer(entry["cell"], 0, len(ctx.cells) - 1)
        need(i in expected and i not in seen, "duplicate or unexpected proof cell")
        seen.append(i)
        proofs = sequence(entry["proofs"], 16)
        need(len(proofs) == len(ctx.claims), "missing conjunct proof")
        for (target, relation), proof in zip(ctx.claims, proofs):
            check_cone(ctx, target, relation, ctx.assumptions(mask, i), proof)
    need(set(seen) == set(expected), "missing coverage proof")


def check_layout(ctx, data):
    values = ctx.values(data, True)
    full = (1 << len(ctx.axioms)) - 1
    if ctx.kind == "real":
        values.update(ctx.cells[0]["sample"])
    else:
        values[ctx.names[0]] = Fraction(ctx.family["start"])
    ctx.legal_values(values, full)
    return {name: values[name] for name in ctx.layout}


def connected_profile_count(ctx, profiles):
    def is_face(face, cell):
        for a, b in zip(face["bounds"], cell["bounds"]):
            if a == b:
                continue
            if a[0] != "point" or b[0] != "open" or a[1] not in (b[1], b[2]):
                return False
        return True

    remaining = set(range(len(ctx.cells)))
    count = 0
    while remaining:
        count += 1
        seed = min(remaining)
        remaining.remove(seed)
        queue = [seed]
        while queue:
            i = queue.pop()
            neighbors = [j for j in remaining if profiles[j] == profiles[i] and
                         (is_face(ctx.cells[i], ctx.cells[j]) or is_face(ctx.cells[j], ctx.cells[i]))]
            for j in neighbors:
                remaining.remove(j)
                queue.append(j)
    return count


def check_induction(ctx, evidence):
    keys(evidence, ("axes", "order_proofs"))
    r = ctx.ring
    n = ctx.names[0]
    successor = {n: r.add(r.var(n), r.const(1))}
    expected_next = [[r.substitute(p, successor) for p in endpoint] for endpoint in ctx.whole]
    need(ctx.next_rectangle == expected_next, "next rectangle is not the successor of the declared construction")
    need(ctx.pieces[ctx.old_index] == ctx.whole, "old rectangle is not preserved by identity inclusion")
    axes_data = sequence(evidence["axes"], 2)
    orders = sequence(evidence["order_proofs"], 2)
    need(len(axes_data) == len(orders) == 2, "partition requires two ordered endpoint axes")
    axes = []
    for axis in range(2):
        values = [r.unpack(p) for p in sequence(axes_data[axis], 64)]
        need(values and all(values[i] != values[j] for i in range(len(values)) for j in range(i)), "duplicate symbolic endpoint")
        needed = [end[axis] for rectangle in [ctx.next_rectangle] + ctx.pieces for end in rectangle]
        need(all(p in values for p in needed) and all(p in needed for p in values), "axis omits or invents an endpoint")
        proof_list = sequence(orders[axis], 64)
        need(len(proof_list) == len(values) - 1, "missing universal endpoint order proof")
        for i, proof in enumerate(proof_list):
            check_cone(ctx, r.sub(values[i + 1], values[i]), "ge", ctx.assumptions(0, 0), proof)
        axes.append(values)
    def ranges(rectangle):
        result = [(axes[i].index(rectangle[0][i]), axes[i].index(rectangle[1][i])) for i in range(2)]
        need(all(a <= b for a, b in result), "reversed rectangle endpoints")
        return result
    whole = ranges(ctx.next_rectangle)
    parts = [ranges(p) for p in ctx.pieces]
    atoms = 0
    for i in range(len(axes[0]) - 1):
        for j in range(len(axes[1]) - 1):
            belongs = whole[0][0] <= i < whole[0][1] and whole[1][0] <= j < whole[1][1]
            multiplicity = sum(p[0][0] <= i < p[0][1] and p[1][0] <= j < p[1][1] for p in parts)
            need(multiplicity == int(belongs), "inductive pieces overlap, leave a gap, or extend outside the successor")
            if belongs:
                atoms += 1
    initial = {n: Fraction(ctx.family["start"])}
    need(r.evaluate(ctx.area(ctx.whole), initial) == ctx.base == r.evaluate(ctx.formula, initial), "false induction base")
    added = {}
    for i, rectangle in enumerate(ctx.pieces):
        if i != ctx.old_index:
            added = r.add(added, ctx.area(rectangle))
    need(added == ctx.increment, "claimed increment differs from the geometric shell count")
    need(r.sub(r.substitute(ctx.formula, successor), ctx.formula) == ctx.increment, "false universal induction step")
    return {"induction_base": ctx.family["start"], "partition_atoms": atoms,
            "preservation": "identity inclusion of the old half-open integer rectangle",
            "minimum_support_size": 0, "all_inclusion_minimal_supports": [[]],
            "target_truth_classes": 1,
            "stratum_minimality": "profile-stratum minimization is only claimed for the real-family fragment"}


def verify(envelope):
    keys(envelope, ("version", "spec", "verdict", "evidence"))
    need(type(envelope["version"]) is int and envelope["version"] == 1, "unsupported envelope")
    ctx = Context(envelope["spec"])
    verdict = envelope["verdict"]
    evidence = envelope["evidence"]
    need(type(verdict) is str, "invalid verdict tag")
    result = {"status": "ACCEPTED_CERTIFICATE", "verdict": verdict, "name": ctx.spec["name"]}
    if verdict == "REJECTED_POST_HOC_PLOT":
        keys(evidence, ())
        result.update(ctx.sound_display())
        return result
    need(not ctx.leaks, "oracle-derived coordinates cannot certify a native theorem or native counterprobe")
    full = (1 << len(ctx.axioms)) - 1
    if ctx.kind == "integer":
        if verdict == "CERTIFIED_FREE_THEOREM":
            need(ctx.spec["cover"] == "induction", "finite prefix is not universal induction")
            result.update(check_induction(ctx, evidence))
            return result
        need(verdict == "REJECTED_INCOMPLETE_STRATA" and type(ctx.spec["cover"]) is dict, "invalid integer verdict")
        keys(evidence, ("values",))
        through = ctx.spec["cover"]["prefix_through"]
        for n in range(ctx.family["start"], through + 1):
            values = {ctx.names[0]: Fraction(n)}
            lo, hi = ctx.whole
            need(all(ctx.ring.evaluate(ctx.ring.sub(hi[i], lo[i]), values) >= 0 for i in range(2)), "prefix has reversed rectangle")
            need(all(rel_ok(ctx.ring.evaluate(p, values), relation) for p, relation in ctx.claims), "declared valid prefix already fails")
        values, model = ctx.countermodel(evidence["values"], 0)
        n = values[ctx.names[0]]
        need(n > through, "prefix counterexample is within the checked prefix")
        need(all(ctx.ring.evaluate(ctx.ring.sub(ctx.whole[1][i], ctx.whole[0][i]), values) >= 0 for i in range(2)), "counterexample rectangle is reversed")
        result.update({"counterexample": evidence["values"],
                       "actual_count": rat(ctx.ring.evaluate(ctx.area(ctx.whole), values)),
                       "claimed_count": rat(ctx.ring.evaluate(ctx.formula, values))})
        return result
    if verdict == "REJECTED_INSUFFICIENT_SUBSTRATE":
        keys(evidence, ("values",))
        need(ctx.cover == list(range(len(ctx.cells))), "coverage defect takes precedence over substrate diagnosis")
        values, model = ctx.countermodel(evidence["values"], full)
        result.update({"countermodel": model})
        return result
    if verdict == "REJECTED_INCOMPLETE_STRATA":
        keys(evidence, ("layout", "covered", "values"))
        check_layout(ctx, evidence["layout"])
        need(len(ctx.cover) < len(ctx.cells), "no missing canonical cell")
        check_cells(ctx, full, evidence["covered"], ctx.cover)
        values, model = ctx.countermodel(evidence["values"], full)
        missing = ctx.locate(values)
        need(missing not in ctx.cover, "counterexample is not in an omitted stratum")
        result.update({"counterexample": evidence["values"], "omitted_cell": missing,
                       "claim_values": model["claim_values"]})
        return result
    need(verdict == "CERTIFIED_FREE_THEOREM", "unsupported substantive verdict")
    keys(evidence, ("layout", "subsets", "profiles"))
    need(ctx.cover == list(range(len(ctx.cells))), "universal certificate omits a canonical cell")
    layout = check_layout(ctx, evidence["layout"])
    proofs = set()
    seen = set()
    for item in sequence(evidence["subsets"], 64):
        need(type(item) is dict and item.get("kind") in ("proof", "model"), "invalid support evidence")
        mask = integer(item.get("mask"), 0, full)
        need(mask not in seen, "duplicate support subset")
        seen.add(mask)
        if item["kind"] == "proof":
            keys(item, ("mask", "kind", "cells"))
            check_cells(ctx, mask, item["cells"], list(range(len(ctx.cells))))
            proofs.add(mask)
        else:
            keys(item, ("mask", "kind", "values"))
            ctx.countermodel(item["values"], mask)
    need(seen == set(range(full + 1)) and full in proofs, "support classification is incomplete or the full theory has no proof")
    minimums = [m for m in sorted(proofs) if not any(p != m and p & m == p for p in proofs)]
    supports = [[ax["id"] for i, ax in enumerate(ctx.axioms) if m & (1 << i)] for m in minimums]
    signatures = {}
    for item in sequence(evidence["profiles"], 512):
        keys(item, ("cell", "signs", "proofs"))
        i = integer(item["cell"], 0, len(ctx.cells) - 1)
        need(i not in signatures, "duplicate profile cell")
        signs = sequence(item["signs"], 32)
        certificates = sequence(item["proofs"], 32)
        need(len(signs) == len(certificates) == len(ctx.profile), "incomplete profile")
        values = dict(layout)
        values.update(ctx.cells[i]["sample"])
        for name, sign, proof in zip(ctx.profile, signs, certificates):
            integer(sign, -1, 1)
            p = ctx.observations[name]
            actual = ctx.ring.evaluate(p, values)
            need((actual > 0) - (actual < 0) == sign, "representative disagrees with profile")
            target = ctx.ring.scale(Fraction(-1), p) if sign == -1 else p
            check_cone(ctx, target, "eq" if sign == 0 else "gt", ctx.assumptions(full, i), proof)
        signatures[i] = tuple(signs)
    need(set(signatures) == set(range(len(ctx.cells))), "profile omits a canonical cell")
    result.update({"minimum_support_size": min(len(x) for x in supports),
                   "all_inclusion_minimal_supports": supports,
                   "minimum_cardinality_supports": [x for x in supports if len(x) == min(len(y) for y in supports)],
                   "canonical_cells": len(ctx.cells),
                   "minimum_profile_classes": len(set(signatures.values())),
                   "minimum_connected_strata": connected_profile_count(ctx, signatures)})
    return result


def check_freeze(path):
    path = Path(path).resolve()
    data = load_json(path.read_text())
    need(type(data) is dict and type(data.get("files")) is dict, "invalid freeze manifest")
    need(set(data["files"]) == {"engine.py", "checker.py", "PROOFS.md", "SCHEMA.md"}, "freeze file set differs")
    for name, expected in data["files"].items():
        actual = hashlib.sha256((path.parent / name).read_bytes()).hexdigest()
        need(actual == expected, "frozen file changed: " + name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="certificate JSON paths; stdin if omitted")
    parser.add_argument("--freeze", help="also verify the four-file SHA-256 freeze")
    args = parser.parse_args()
    try:
        if args.freeze:
            check_freeze(args.freeze)
    except (Invalid, OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"status": "INVALID_CERTIFICATE", "reason": str(exc)}, sort_keys=True))
        return 1
    failed = False
    for name in args.files or [None]:
        try:
            text = sys.stdin.read() if name is None else Path(name).read_text()
            result = verify(load_json(text))
        except (Invalid, OSError, ValueError, TypeError, KeyError, IndexError, RecursionError, OverflowError) as exc:
            failed = True
            result = {"status": "INVALID_CERTIFICATE", "reason": str(exc)}
        print(json.dumps(result, sort_keys=True))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
