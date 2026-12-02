#!/usr/bin/env python3
"""Independent mathematical checker for the finite composition language.

This file imports neither the synthesizer nor the probe generator.  It derives
Horn supports by enumerating axiom subsets and taking ordinary Horn closure,
and derives decision costs by increasing subset cardinality.  Certificates are
checked against the finite semantics, including alternatives that lose every
optimization objective.
"""

from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import itertools
import json
import re
import sys


class Undefined(ValueError):
    """A well-formed expression is undefined at the specified argument."""


_NUMERAL = re.compile(r"-?[0-9]+(?:/[0-9]+)?\Z")
_ARITIES = {
    "v": 1, "arg": 2, "const": 1, "add": 2, "sub": 2,
    "mul": 2, "div": 2, "min": 2, "max": 2, "neg": 1,
    "eq": 2, "lt": 2, "le": 2, "and": 2, "or": 2,
    "not": 1, "if": 3,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if type(value) is str and _NUMERAL.fullmatch(value):
        try:
            return Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError("invalid rational " + repr(value)) from exc
    raise ValueError("expected an exact integer or rational string, got " + repr(value))


def number(value):
    if type(value) is not Fraction:
        raise Undefined("arithmetic requires a rational")
    return value


def boolean(value):
    if type(value) is not bool:
        raise Undefined("a Boolean expression is required")
    return value


def integer(value, minimum=0):
    require(type(value) is int and value >= minimum,
            "expected integer >= " + str(minimum))
    return value


def array(value, label):
    require(type(value) is list, label + " must be a list")
    return value


def mapping(value, label):
    require(type(value) is dict, label + " must be a mapping")
    return value


def identifier(value, label="identifier"):
    require(type(value) is str and value != "", label + " must be a nonempty string")
    return value


def no_floats(value):
    require(type(value) is not float, "floating point numbers are not permitted")
    if type(value) is list:
        for item in value:
            no_floats(item)
    elif type(value) is dict:
        for item in value.values():
            no_floats(item)


def key(value):
    """JSON-label equality, preserving the Boolean/integer distinction."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def exact_key(value):
    if isinstance(value, Fraction):
        return ("r", value.numerator, value.denominator)
    if type(value) is bool:
        return ("b", value)
    if isinstance(value, (tuple, list)):
        return tuple(exact_key(x) for x in value)
    return ("j", key(value))


def same_scalar_tuple(left, right):
    return exact_key(left) == exact_key(right)


def serial(value):
    if type(value) is Fraction:
        return str(value)
    if isinstance(value, (tuple, list)):
        return [serial(x) for x in value]
    if isinstance(value, dict):
        return {k: serial(v) for k, v in value.items()}
    return value


def expression(expr, expected=None):
    require(type(expr) is list and expr and type(expr[0]) is str,
            "an expression must be a nonempty opcode list")
    op = expr[0]
    require(op in _ARITIES and len(expr) == _ARITIES[op] + 1,
            "unknown opcode or wrong arity: " + repr(expr))
    if op in ("v", "arg"):
        for index in expr[1:]:
            integer(index)
        result = "rational"
    elif op == "const":
        if type(expr[1]) is bool:
            result = "boolean"
        else:
            rational(expr[1])
            result = "rational"
    elif op == "if":
        expression(expr[1], "boolean")
        yes, no = expression(expr[2]), expression(expr[3])
        result = yes if yes == no else "scalar"
    elif op == "eq":
        expression(expr[1])
        expression(expr[2])
        result = "boolean"
    else:
        operand = "boolean" if op in ("and", "or", "not") else "rational"
        for child in expr[1:]:
            expression(child, operand)
        result = "boolean" if op in ("lt", "le") else operand
    require(expected is None or result == expected,
            f"{op} produces {result}, expected {expected}")
    return result


def vector_expression(exprs, length=None, expected=None):
    array(exprs, "vector expression")
    if length is not None:
        require(len(exprs) == length, "wrong vector expression dimension")
    for expr in exprs:
        expression(expr, expected)
    return exprs


def fields(record, label, required, optional=""):
    mapping(record, label)
    required = set(required.split())
    allowed = required | set(optional.split())
    require(required <= record.keys(), f"{label}: missing fields {sorted(required - record.keys())}")
    require(record.keys() <= allowed, f"{label}: unsupported fields {sorted(record.keys() - allowed)}")


def evaluate(expr, point=(), args=()):
    op = expr[0]
    if op == "v":
        if expr[1] >= len(point):
            raise Undefined("coordinate index is out of bounds")
        return point[expr[1]]
    if op == "arg":
        if expr[1] >= len(args) or expr[2] >= len(args[expr[1]]):
            raise Undefined("operation argument index is out of bounds")
        return args[expr[1]][expr[2]]
    if op == "const":
        return expr[1] if type(expr[1]) is bool else rational(expr[1])
    if op == "if":
        test = boolean(evaluate(expr[1], point, args))
        return evaluate(expr[2] if test else expr[3], point, args)
    if op == "not":
        return not boolean(evaluate(expr[1], point, args))
    if op == "neg":
        return -number(evaluate(expr[1], point, args))
    a = evaluate(expr[1], point, args)
    b = evaluate(expr[2], point, args)
    if op == "and":
        return boolean(a) & boolean(b)
    if op == "or":
        return boolean(a) | boolean(b)
    if op == "eq":
        if type(a) is not type(b):
            return False
        return a == b
    a = number(a); b = number(b)
    if op == "add": return a + b
    if op == "sub": return a - b
    if op == "mul": return a * b
    if op == "div":
        if b == 0: raise Undefined("division by zero")
        return a / b
    if op == "min": return min(a, b)
    if op == "max": return max(a, b)
    if op == "lt": return a < b
    if op == "le": return a <= b
    raise ValueError("invalid expression opcode")


def evaluate_vector(exprs, point=(), args=()):
    return tuple(number(evaluate(e, point, args)) for e in exprs)


def admitted(expr, allowed, max_nodes):
    count = 0
    stack = [expr]
    while stack:
        e = stack.pop()
        count += 1
        if e[0] not in allowed or count > max_nodes:
            return False
        if e[0] not in ("v", "arg", "const"):
            stack.extend(e[1:])
    return True


def partition(signatures):
    representatives = []
    labels = []
    for signature in signatures:
        try:
            label = representatives.index(signature)
        except ValueError:
            label = len(representatives)
            representatives.append(signature)
        labels.append(label)
    return labels


def refines(finer, coarser):
    return all(finer[i] != finer[j] or coarser[i] == coarser[j]
               for i in range(len(finer)) for j in range(i))


def unique_records(records, name):
    array(records, name)
    found = set()
    for record in records:
        mapping(record, name + " record")
        rid = identifier(record.get("id"), name + " id")
        require(rid not in found, "duplicate " + name + " id " + rid)
        found.add(rid)
    return records


class Specification:
    """Validated input declarations and their source algebra."""

    def __init__(self, spec):
        no_floats(spec)
        fields(spec, "specification", "version name grammar subject laws proof reader interaction requirements media", "transforms")
        require(type(spec["name"]) is str, "name must be text")
        require(type(spec.get("version")) is int and spec["version"] == 1,
                "unsupported specification version")
        self.spec = spec
        self.grammar = mapping(spec["grammar"], "grammar")
        fields(self.grammar, "grammar", "native_ops construction_ops max_nodes")
        self.max_nodes = integer(self.grammar["max_nodes"], 1)
        for field in ("native_ops", "construction_ops"):
            array(self.grammar[field], field)
            require(all(op in _ARITIES for op in self.grammar[field]),
                    "unknown grammar opcode")
            require(len(set(self.grammar[field])) == len(self.grammar[field]),
                    "duplicate grammar opcode")
        self.native = set(self.grammar["native_ops"])
        self.construct = set(self.grammar["construction_ops"])
        self.subject = mapping(spec["subject"], "subject")
        states = unique_records(self.subject["states"], "state")
        require(states, "the source state set is empty")
        fields(self.subject, "subject", "states task atoms operations")
        self.states = []
        for s in states:
            fields(s, "state", "id values")
            array(s["values"], "state values")
            self.states.append(tuple(rational(x) for x in s["values"]))
        self.n = len(self.states)
        self.dim = len(self.states[0])
        require(self.dim > 0 and all(len(v) == self.dim for v in self.states),
                "source vectors have inconsistent dimensions")
        require(len(set(self.states)) == self.n, "duplicate source value vectors")
        self.state_index = {s: i for i, s in enumerate(self.states)}
        self.task = array(self.subject["task"], "task")
        require(len(self.task) == self.n, "wrong task table length")
        self.task_keys = [key(x) for x in self.task]
        self.atoms = mapping(self.subject["atoms"], "subject atoms")
        for a, vals in self.atoms.items():
            identifier(a, "atom identifier")
            array(vals, "atom table")
            require(len(vals) == self.n and all(type(x) is bool for x in vals),
                    "invalid Boolean atom table " + a)
        self.operations = unique_records(self.subject["operations"], "operation")
        self.op_by_id = {op["id"]: op for op in self.operations}
        for op in self.operations:
            fields(op, "operation", "id arity table")
            arity = integer(op["arity"])
            table = array(op["table"], "operation table")
            require(len(table) == self.n ** arity, "operation table is not total")
            require(all(type(x) is int and 0 <= x < self.n for x in table),
                    "operation table has an invalid source index")
        self.laws = unique_records(spec["laws"], "law")
        self.law_by_id = {law["id"]: law for law in self.laws}
        for law in self.laws:
            if law["kind"] == "predicate":
                fields(law, "predicate law", "id kind atom")
                self.atom_name(law["atom"])
                require(all(self.atoms[law["atom"]]),
                        "declared source predicate law is false: " + law["id"])
            else:
                require(law["kind"] == "equation", "unknown law kind")
                fields(law, "equation", "id kind variables left right")
                nvars = integer(law["variables"])
                self.term(law["left"], nvars); self.term(law["right"], nvars)
                for args in itertools.product(range(self.n), repeat=nvars):
                    require(self.source_term(law["left"], args) ==
                            self.source_term(law["right"], args),
                            "declared source equation is false: " + law["id"])
        self.proof = mapping(spec["proof"], "proof")
        fields(self.proof, "proof", "premises targets axioms")
        for field in ("premises", "targets"):
            self.atom_list(self.proof[field], "proof " + field, unique=(field == "targets"))
        self.axioms = unique_records(self.proof["axioms"], "axiom")
        for ax in self.axioms:
            fields(ax, "axiom", "id body head")
            self.atom_list(ax["body"], "axiom body", unique=False)
            self.atom_name(ax["head"])
        self.reader = mapping(spec["reader"], "reader")
        fields(self.reader, "reader", "switch_cost", "switches modalities coupling_cost")
        require(rational(self.reader["switch_cost"]) >= 0, "negative switching cost")
        require(rational(self.reader.get("coupling_cost", 0)) >= 0, "negative reader coupling cost")
        edges = set()
        for switch in array(self.reader.get("switches", []), "switches"):
            fields(switch, "switch", "from to cost")
            identifier(switch["from"]); identifier(switch["to"])
            edge = (switch["from"], switch["to"])
            require(edge not in edges, "duplicate switching override")
            edges.add(edge)
            require(rational(switch["cost"]) >= 0, "negative switching override")
        self.modalities = unique_records(self.reader.get("modalities", []), "modality")
        for mod in self.modalities:
            fields(mod, "modality", "id task queries")
            require(len(array(mod["task"], "modality task")) == self.n,
                    "wrong modality task table length")
            array(mod["queries"], "modality queries")
            require(all(type(q) is str for q in mod["queries"]), "invalid modality query id")
        self.interaction = mapping(spec["interaction"], "interaction")
        fields(self.interaction, "interaction", "gestures coupled_gestures viewport", "initial invariants authorized")
        self.initial = self.interaction.get("initial", list(range(self.n)))
        require(all(type(i) is int and 0 <= i < self.n
                    for i in array(self.initial, "initial source states")),
                "invalid initial source index")
        self.atom_list(self.interaction.get("invariants", []), "invariants", unique=False)
        authorized = self.interaction.get("authorized", "state")
        if isinstance(authorized, list):
            self.atom_list(authorized, "authorized atoms", unique=False)
        else:
            require(authorized in ("state", "task"), "invalid authorized signature")
        for field in ("gestures", "coupled_gestures"):
            for gesture in unique_records(self.interaction.get(field, []), field):
                fields(gesture, "gesture", "id steps visible")
                for step in array(gesture["steps"], "gesture steps"):
                    vector_expression(step, expected="rational")
                visible = array(gesture["visible"], "visible step indices")
                require(len(set(visible)) == len(visible), "duplicate visible step index")
                require(all(type(i) is int and 0 <= i < len(gesture["steps"])
                            for i in visible), "invalid visible step index")
        gesture_ids = [g["id"] for f in ("gestures", "coupled_gestures")
                       for g in self.interaction.get(f, [])]
        require(len(gesture_ids) == len(set(gesture_ids)), "duplicate command identifier")
        viewport = mapping(self.interaction["viewport"], "viewport")
        fields(viewport, "viewport", "bins observe require_task_separation")
        integer(viewport["bins"], 1)
        for flag in ("observe", "require_task_separation"):
            require(type(viewport[flag]) is bool, "viewport flag must be Boolean")
        self.requirements = mapping(spec["requirements"], "requirements")
        fields(self.requirements, "requirements", "law_tiers table_free proof interaction",
               "max_support max_read_cost min_margin min_epistemic")
        for law, tier in mapping(self.requirements["law_tiers"], "law tier requirements").items():
            require(law in self.law_by_id and tier in ("A", "L", "E", "U"),
                    "invalid law tier requirement")
        for flag in ("table_free", "proof", "interaction"):
            require(type(self.requirements[flag]) is bool, "requirement flag must be Boolean")
        if "max_support" in self.requirements:
            integer(self.requirements["max_support"])
        if "max_read_cost" in self.requirements:
            require(rational(self.requirements["max_read_cost"]) >= 0,
                    "negative read-cost bound")
        if "min_margin" in self.requirements:
            rational(self.requirements["min_margin"])
        if "min_epistemic" in self.requirements:
            ep = array(self.requirements["min_epistemic"], "epistemic bounds")
            require(len(ep) == 4, "four epistemic bounds are required")
            for x in ep: integer(x)
        self.media = unique_records(spec["media"], "medium")
        require(self.media, "nonempty medium catalogue required")
        self.medium_by_id = {m["id"]: m for m in self.media}
        for medium in self.media:
            self.validate_medium(medium)
        self.transforms = unique_records(spec.get("transforms", []), "transform")
        for transform in self.transforms:
            fields(transform, "transform", "id from to exprs")
            require(transform["from"] in self.medium_by_id and
                    transform["to"] in self.medium_by_id, "unknown transform medium")
            vector_expression(transform["exprs"], len(self.medium_by_id[transform["to"]]["axes"]), "rational")

    def atom_name(self, a):
        require(a in self.atoms, "unknown atom " + repr(a))

    def atom_list(self, values, name, unique=True):
        array(values, name)
        if unique:
            require(len(set(values)) == len(values), name + " has duplicates")
        for atom in values: self.atom_name(atom)

    def source_operation(self, opid, args):
        op = self.op_by_id[opid]
        index = 0
        for arg in args:
            index = index * self.n + arg
        return op["table"][index]

    def term(self, term, variables):
        require(type(term) is list and term, "invalid equation term")
        if term[0] == "x":
            require(len(term) == 2 and type(term[1]) is int and
                    0 <= term[1] < variables, "invalid equation variable")
        else:
            require(term[0] == "op" and len(term) >= 2 and term[1] in self.op_by_id,
                    "invalid equation operation")
            require(len(term) == 2 + self.op_by_id[term[1]]["arity"],
                    "wrong equation operation arity")
            for t in term[2:]: self.term(t, variables)

    def source_term(self, term, args):
        if term[0] == "x": return args[term[1]]
        return self.source_operation(term[1], [self.source_term(t, args) for t in term[2:]])

    def validate_query(self, q, views):
        fields(q, "query", "id exprs cost view source")
        identifier(q["id"], "query id")
        vector_expression(q["exprs"])
        require(rational(q["cost"]) >= 0, "query cost must be nonnegative")
        require(q["view"] in views | {"@global"}, "unknown query view")
        require(q["source"] in ("raw", "display"), "invalid query coordinate source")

    def validate_medium(self, m):
        fields(m, "medium", "id axes raw legal decode embedding_choices operations atoms queries charts retractions views cues", "quotient")
        axes = array(m["axes"], "medium axes")
        require(axes, "a medium needs at least one axis")
        d = len(axes)
        for axis in axes:
            vals = [rational(x) for x in array(axis, "axis")]
            require(vals and len(set(vals)) == len(vals), "empty axis or duplicate coordinate")
        expression(m["raw"], "boolean")
        expression(m["legal"], "boolean")
        vector_expression(m["decode"], self.dim, "rational")
        quotient = m.get("quotient", list(range(self.n)))
        require(len(array(quotient, "quotient labels")) == self.n, "wrong quotient length")
        choices = array(m["embedding_choices"], "embedding choices")
        require(len(choices) == d, "wrong embedding dimension")
        for choices_i in choices:
            require(array(choices_i, "embedding coordinate choices"), "empty embedding alternatives")
            for expr in choices_i: expression(expr, "rational")
        ops = mapping(m["operations"], "native operations")
        require(set(ops) == set(self.op_by_id), "native operation identifiers do not match source")
        for exprs in ops.values(): vector_expression(exprs, d, "rational")
        atoms = mapping(m["atoms"], "medium atoms")
        require(set(atoms) == set(self.atoms), "medium atom identifiers do not match source")
        for expr in atoms.values(): expression(expr, "boolean")
        charts = unique_records(m["charts"], "chart")
        require(charts, "empty chart alternatives")
        for chart in charts:
            fields(chart, "chart", "id matrix offset")
            matrix = array(chart["matrix"], "chart matrix")
            require(len(matrix) == d and all(type(row) is list and len(row) == d for row in matrix),
                    "chart matrix is not square")
            for row in matrix:
                for x in row: rational(x)
            require(len(array(chart["offset"], "chart offset")) == d, "wrong chart offset dimension")
            for x in chart["offset"]: rational(x)
        retractions = unique_records(m["retractions"], "retraction")
        require(retractions, "empty retraction alternatives")
        for r in retractions:
            require(("exprs" in r) != ("table" in r), "a retraction needs exactly one implementation")
            fields(r, "retraction", "id exprs" if "exprs" in r else "id table")
            if "exprs" in r: vector_expression(r["exprs"], d, "rational")
            else:
                for x in array(r["table"], "retraction table"): integer(x)
        views = unique_records(m["views"], "view")
        view_ids = {v["id"] for v in views}
        require(not ({"@global", "@start"} & view_ids), "reserved view name")
        contexts = view_ids | {"@global", "@start"}
        require(all(sw["from"] in contexts and sw["to"] in contexts for sw in self.reader.get("switches", [])),
                "switching context absent from medium")
        for view in views:
            fields(view, "view", "id base visible enrichments")
            vector_expression(view["base"])
            require(type(view["visible"]) is bool, "view visibility must be Boolean")
            enrichments = unique_records(view["enrichments"], "view enrichment")
            require(enrichments, "empty view enrichment alternatives")
            for enrichment in enrichments:
                fields(enrichment, "enrichment", "id extra queries")
                vector_expression(enrichment["extra"])
                for q in unique_records(enrichment["queries"], "enrichment query"):
                    self.validate_query(q, view_ids)
        for q in unique_records(m["queries"], "query"):
            self.validate_query(q, view_ids)
        cues = unique_records(m["cues"], "cue")
        for cue in cues:
            fields(cue, "cue", "id atom variants")
            self.atom_name(cue["atom"])
            variants = unique_records(cue["variants"], "cue variant")
            require(variants, "empty cue alternatives")
            for v in variants:
                fields(v, "cue variant", "id expr")
                expression(v["expr"], "boolean")


def candidate_choices(model):
    for mi, m in enumerate(model.media):
        for embedding in itertools.product(*(range(len(x)) for x in m["embedding_choices"])):
            for chart in range(len(m["charts"])):
                for retraction in range(len(m["retractions"])):
                    for views in itertools.product(*(range(len(v["enrichments"])) for v in m["views"])):
                        for cues in itertools.product(*(range(len(c["variants"])) for c in m["cues"])):
                            yield {"medium": mi, "embedding": list(embedding),
                                   "chart": chart, "retraction": retraction,
                                   "views": list(views), "cues": list(cues)}


class Candidate:
    """Finite interpretation independently reconstructed from one choice."""

    def __init__(self, model, cid, choice):
        self.model = model
        self.id = cid
        self.choice = choice
        self.medium = m = model.media[choice["medium"]]
        self.dimension = len(m["axes"])
        self.grid = list(itertools.product(*[sorted(rational(x) for x in axis) for axis in m["axes"]]))
        self.raw = []
        self.raw_error = None
        for i, point in enumerate(self.grid):
            try:
                if boolean(evaluate(m["raw"], point)):
                    self.raw.append(point)
            except Undefined:
                if self.raw_error is None: self.raw_error = i
        self.index = {p: i for i, p in enumerate(self.raw)}
        self.legal = []
        self.legal_error = None
        for i, point in enumerate(self.raw):
            try:
                if boolean(evaluate(m["legal"], point)):
                    self.legal.append(i)
            except Undefined:
                if self.legal_error is None: self.legal_error = i
        self.legal_set = set(self.legal)
        self.decode = []
        for point in self.raw:
            try:
                decoded = evaluate_vector(m["decode"], point)
                self.decode.append(model.state_index.get(decoded))
            except Undefined:
                self.decode.append(None)
        self.embedding = [alts[i] for alts, i in zip(m["embedding_choices"], choice["embedding"])]
        self.images = []
        self.image_points = []
        for source in model.states:
            try:
                p = evaluate_vector(self.embedding, source)
                self.image_points.append(p)
                self.images.append(self.index.get(p))
            except Undefined:
                self.image_points.append(None)
                self.images.append(None)
        self.quotient = [key(x) for x in m.get("quotient", list(range(model.n)))]
        self.atom_values = {a: [] for a in model.atoms}
        for atom, expr in m["atoms"].items():
            for point in self.raw:
                try: value = boolean(evaluate(expr, point))
                except Undefined: value = None
                self.atom_values[atom].append(value)
        self.operation_values = {}
        for op in model.operations:
            values = {}
            for args in itertools.product(range(len(self.raw)), repeat=op["arity"]):
                try:
                    p = evaluate_vector(m["operations"][op["id"]], (),
                                        tuple(self.raw[i] for i in args))
                    values[args] = self.index.get(p)
                except Undefined:
                    values[args] = None
            self.operation_values[op["id"]] = values
        self.construction_native = all(admitted(e, model.construct, model.max_nodes)
                                       for e in self.embedding)
        interface = [m["raw"], m["legal"]] + m["decode"] + list(m["atoms"].values())
        interface += [e for exprs in m["operations"].values() for e in exprs]
        self.interface_native = all(admitted(e, model.native, model.max_nodes) for e in interface)
        self.retraction_spec = ret = m["retractions"][choice["retraction"]]
        self.retraction_native = "exprs" in ret and all(
            admitted(e, model.native, model.max_nodes) for e in ret.get("exprs", []))
        self.retraction_outputs = []
        if "table" in ret:
            require(len(ret["table"]) == len(self.raw), "retraction table has wrong raw-set length")
            require(all(i < len(self.raw) for i in ret["table"]), "retraction table index out of range")
            self.retraction_outputs = list(ret["table"])
        else:
            for p in self.raw:
                try: value = self.index.get(evaluate_vector(ret["exprs"], p))
                except Undefined: value = None
                self.retraction_outputs.append(value)
        self.retraction_total = all(i in self.legal_set for i in self.retraction_outputs)
        self.retraction_fixes = all(self.retraction_outputs[i] == i for i in self.legal)
        self.retraction_valid = self.retraction_total and self.retraction_fixes
        self.table_free = self.construction_native and self.interface_native and self.retraction_native
        self.chart = m["charts"][choice["chart"]]
        matrix = [[rational(x) for x in row] for row in self.chart["matrix"]]
        offset = [rational(x) for x in self.chart["offset"]]
        self.display = [tuple(sum((x*y for x, y in zip(row, p)), Fraction(0)) + b
                              for row, b in zip(matrix, offset)) for p in self.raw]
        self.views = []
        self.base_views = []
        self.full_queries = list(m["queries"])
        for v, ei in zip(m["views"], choice["views"]):
            enrichment = v["enrichments"][ei]
            self.base_views.append((v["id"], self.scalar_table(v["base"]), v["visible"]))
            self.views.append((v["id"], self.scalar_table(v["base"] + enrichment["extra"]), v["visible"]))
            self.full_queries.extend(enrichment["queries"])
        ids = [q["id"] for q in self.full_queries]
        require(len(ids) == len(set(ids)), "duplicate query identifier in a generated choice")
        self.cues = []
        for cue, vi in zip(m["cues"], choice["cues"]):
            expr = cue["variants"][vi]["expr"]
            vals = []
            for p in self.raw:
                try: vals.append(boolean(evaluate(expr, p)))
                except Undefined: vals.append(None)
            self.cues.append((cue["id"], cue["atom"], vals))

    def scalar_table(self, exprs, display=False):
        values = []
        for p in self.display if display else self.raw:
            try: values.append(tuple(evaluate(e, p) for e in exprs))
            except Undefined: values.append(None)
        return values

    def law_holds(self, law, normalized=False):
        domain = self.legal if normalized else range(len(self.raw))
        if not domain: return False, "empty"
        if law["kind"] == "predicate":
            for i in domain:
                if self.atom_values[law["atom"]][i] is not True:
                    return False, i
            return True, None
        for args in itertools.product(domain, repeat=law["variables"]):
            left = self.ambient_term(law["left"], args, normalized)
            right = self.ambient_term(law["right"], args, normalized)
            if left is None or right is None or left != right:
                return False, list(args)
        return True, None

    def ambient_term(self, term, args, normalized=False):
        if term[0] == "x": return args[term[1]]
        children = [self.ambient_term(t, args, normalized) for t in term[2:]]
        if any(i is None for i in children): return None
        result = self.operation_values[term[1]].get(tuple(children))
        if normalized and result is not None:
            result = self.retraction_outputs[result]
        return result

    def horn(self):
        """Exhaust all axiom subsets; independently derive their least models."""
        enabled = []
        failures = {}
        for ax in self.model.axioms:
            first = None
            for i in range(len(self.raw)):
                values = [self.atom_values[a][i] for a in ax["body"] + [ax["head"]]]
                if None in values or (all(values[:-1]) and not values[-1]):
                    first = i
                    break
            if first is None: enabled.append(ax)
            else: failures[ax["id"]] = first
        reachable_subsets = {target: [] for target in self.model.proof["targets"]}
        depths = {target: None for target in self.model.proof["targets"]}
        premises = set(self.model.proof["premises"])
        for size in range(len(enabled) + 1):
            for subset in itertools.combinations(enabled, size):
                ids = frozenset(ax["id"] for ax in subset)
                known = set(premises)
                distance = {atom: 0 for atom in premises}
                changed = True
                while changed:
                    changed = False
                    for ax in subset:
                        if set(ax["body"]) <= known:
                            d = 1 + max((distance[a] for a in ax["body"]), default=0)
                            if ax["head"] not in known or d < distance[ax["head"]]:
                                known.add(ax["head"])
                                distance[ax["head"]] = d
                                changed = True
                for target in self.model.proof["targets"]:
                    if target in known:
                        if depths[target] is None or distance[target] < depths[target]:
                            depths[target] = distance[target]
                        if not any(old <= ids for old in reachable_subsets[target]):
                            reachable_subsets[target].append(ids)
        self.enabled = [a["id"] for a in enabled]
        self.axiom_failures = failures
        self.supports = reachable_subsets
        self.support_sizes = {t: min(map(len, ss), default=None) for t, ss in reachable_subsets.items()}
        self.proof_depths = depths
        self.proved = {t for t, ss in reachable_subsets.items() if ss}
        self.nonvacuous = any(all(self.atom_values[a][i] is True for a in premises) for i in self.legal)

    def reader_values(self, queries, views):
        """Subset-size dynamic program; no recursive Bellman calls are used."""
        contexts = ["@start", "@global"] + [v["id"] for v in self.medium["views"]]
        default = rational(self.model.reader.get("switch_cost", 0))
        dist = [[Fraction(0) if i == j else default for j in range(len(contexts))]
                for i in range(len(contexts))]
        for override in self.model.reader.get("switches", []):
            require(override["from"] in contexts and override["to"] in contexts,
                    "switch override names an unavailable context")
            i = contexts.index(override["from"]); j = contexts.index(override["to"])
            if i != j: dist[i][j] = rational(override["cost"])
        for k in range(len(contexts)):
            for i in range(len(contexts)):
                for j in range(len(contexts)):
                    dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
        view_by_id = {vid: vals for vid, vals, _ in views}
        qresults = []
        for query in queries:
            vals = self.scalar_table(query["exprs"], query["source"] == "display")
            answers = [vals[i] for i in self.legal]
            available = all(a is not None for a in answers)
            witness = None
            for i, ans in zip(self.legal, answers):
                if ans is None:
                    witness = ("undefined", i)
                    break
            if available and query["view"] != "@global":
                vv = view_by_id[query["view"]]
                for i in self.legal:
                    if vv[i] is None:
                        available = False; witness = ("undefined_view", i); break
                if available:
                    for ii, i in enumerate(self.legal):
                        for j in self.legal[ii + 1:]:
                            if same_scalar_tuple(vv[i], vv[j]) and not same_scalar_tuple(vals[i], vals[j]):
                                available = False; witness = ("view_fibre", i, j); break
                        if not available: break
            qresults.append({"query": query, "answers": answers,
                             "available": available, "witness": witness})
        if not self.legal or any(self.decode[i] is None for i in self.legal):
            return {"contexts": contexts, "dist": dist, "queries": qresults,
                    "cost": None, "values": {}, "alternatives": {}, "selected": {}, "labels": [],
                    "view_tables": views}
        labels = [self.model.task_keys[self.decode[i]] for i in self.legal]
        n = len(self.legal)
        values = {}; alternatives = {}; selected = {}
        for size in range(1, n + 1):
            for positions in itertools.combinations(range(n), size):
                mask = sum(1 << i for i in positions)
                constant = len({labels[i] for i in positions}) == 1
                for vi, context in enumerate(contexts):
                    if constant:
                        values[mask, context] = Fraction(0)
                        alternatives[mask, context] = []
                        selected[mask, context] = None
                        continue
                    options = []
                    for q in qresults:
                        if not q["available"]: continue
                        groups = []
                        for p in positions:
                            answer = q["answers"][p]
                            found = next((g for g in groups if same_scalar_tuple(g[0], answer)), None)
                            if found is None: groups.append([answer, 1 << p])
                            else: found[1] |= 1 << p
                        if len(groups) == 1: continue
                        query = q["query"]
                        child_values = [values[gmask, query["view"]] for _, gmask in groups]
                        val = None if None in child_values else (
                            rational(query["cost"]) + dist[vi][contexts.index(query["view"])] + max(child_values))
                        options.append((query["id"], groups, val))
                    finite = [(val, qi) for qi, _, val in options if val is not None]
                    optimum = min((val for val, _ in finite), default=None)
                    values[mask, context] = optimum
                    alternatives[mask, context] = options
                    selected[mask, context] = next((qi for qi, _, val in options
                                                   if val is not None and val == optimum), None)
        return {"contexts": contexts, "dist": dist, "queries": qresults,
                "cost": (None if values[(1 << n) - 1, "@start"] is None else
                         values[(1 << n) - 1, "@start"] + rational(self.model.reader.get("coupling_cost", 0))),
                "values": values,
                "alternatives": alternatives, "selected": selected, "labels": labels,
                "view_tables": views}

    def carrier_facts(self):
        m = self.model
        q = self.quotient
        facts = {
            "nonempty_raw": bool(self.raw), "raw_defined": self.raw_error is None,
            "nonempty_legal": bool(self.legal), "legal_defined": self.legal_error is None,
            "construction_admission": self.construction_native,
            "native_admission": self.interface_native,
            "decode": all(self.decode[i] is not None for i in self.legal),
            "embedding_defined": all(i is not None for i in self.image_points),
            "embedding_legal": all(i in self.legal_set for i in self.images),
            "quotient_image": all(p is not None for p in self.image_points) and
                              all((self.image_points[i] == self.image_points[j]) == (q[i] == q[j])
                                  for i in range(m.n) for j in range(i)),
            "embedding_decode": all(i is not None and self.decode[i] is not None and
                                    q[self.decode[i]] == q[s] for s, i in enumerate(self.images)),
            "quotient_task": all(q[i] != q[j] or m.task_keys[i] == m.task_keys[j]
                                 for i in range(m.n) for j in range(i)),
            "quotient_atoms": all(q[i] != q[j] or all(vals[i] == vals[j] for vals in m.atoms.values())
                                  for i in range(m.n) for j in range(i)),
            "operation_closure": all(v is not None for vals in self.operation_values.values()
                                     for v in vals.values()),
        }
        quotient_operations = True
        operations = True
        for op in m.operations:
            classes = {}
            for args in itertools.product(range(m.n), repeat=op["arity"]):
                result = m.source_operation(op["id"], args)
                signature = tuple(q[i] for i in args)
                if signature in classes and classes[signature] != q[result]:
                    quotient_operations = False
                classes[signature] = q[result]
                image_args = tuple(self.images[i] for i in args)
                if None in image_args or self.images[result] is None or (
                    self.operation_values[op["id"]].get(image_args) != self.images[result]):
                    operations = False
        facts["quotient_operations"] = quotient_operations
        facts["operations"] = operations
        facts["atoms"] = all(self.decode[i] is not None and
                             self.atom_values[a][i] is not None and
                             self.atom_values[a][i] == vals[self.decode[i]]
                             for a, vals in m.atoms.items() for i in self.legal)
        self.carrier_checks = facts
        self.valid = all(facts.values())
        self.law_checks = {}
        self.law_tiers = {}
        for law in m.laws:
            raw, raw_w = self.law_holds(law)
            legal, legal_w = self.law_holds(law, True)
            self.law_checks[law["id"]] = (raw, legal, raw_w, legal_w)
            if self.raw and self.legal and raw and self.interface_native and facts["operation_closure"]:
                tier = "A"
            elif self.legal and legal and self.retraction_valid:
                tier = "L" if self.interface_native and self.retraction_native else "E"
            else:
                tier = "U"
            self.law_tiers[law["id"]] = tier
        self.absorbed = {a for a, t in self.law_tiers.items() if t == "A"}

    def interaction_facts(self):
        contract = self.model.interaction
        bins = contract["viewport"]["bins"]
        self.cells = []
        for p in self.display:
            cells = []
            for x in p:
                if x < 0 or x > 1: cells.append(None)
                elif x == 1: cells.append(bins - 1)
                else: cells.append((bins * x).numerator // (bins * x).denominator)
            self.cells.append(cells)
        self.observations = []
        for i in range(len(self.raw)):
            self.observations.append({
                "views": [serial(vals[i]) for _, vals, visible in self.views if visible],
                "cues": [vals[i] for _, _, vals in self.cues],
                "viewport": self.cells[i] if contract["viewport"]["observe"] else None,
            })
        self.observation_keys = [key(o) for o in self.observations]
        self.view_repairs = []
        for vid, vals, _ in self.views:
            mapping_items = []
            ok = self.retraction_valid
            for i in range(len(self.raw)):
                ri = self.retraction_outputs[i]
                if vals[i] is None or ri is None or vals[ri] is None:
                    ok = False
                    continue
                existing = next((item for item in mapping_items if same_scalar_tuple(item[0], vals[i])), None)
                if existing is None:
                    mapping_items.append((vals[i], vals[ri]))
                elif not same_scalar_tuple(existing[1], vals[ri]):
                    ok = False
            self.view_repairs.append((vid, mapping_items, ok))
        self.cue_ok = []
        for cid, atom, vals in self.cues:
            ok = all(vals[i] is not None and self.decode[i] is not None and
                     (not vals[i] or self.model.atoms[atom][self.decode[i]] is True)
                     for i in self.legal)
            self.cue_ok.append((cid, ok))
        self.transactions = []
        self.edges = {}
        self.commands = []
        for kind, field in (("ordinary", "gestures"), ("coupled", "coupled_gestures")):
            for gesture in contract.get(field, []):
                command = (kind, gesture["id"])
                self.commands.append(command)
                for source in self.legal:
                    point = source
                    path = [source]
                    visible = []
                    failure = None
                    for step_i, step in enumerate(gesture["steps"]):
                        try:
                            result = evaluate_vector(step, self.raw[point])
                            next_point = self.index.get(result)
                            if next_point is None:
                                failure = ("outside_raw", step_i)
                                break
                            point = next_point
                            path.append(point)
                            if step_i in gesture["visible"]: visible.append(point)
                        except Undefined:
                            failure = ("undefined", step_i)
                            break
                    if failure is None:
                        repaired = self.retraction_outputs[point]
                        if repaired not in self.legal_set:
                            failure = ("bad_repair", point)
                        else:
                            point = repaired
                            path.append(point)
                            visible.append(point)
                    if failure is not None:
                        point = source
                        path.append(source)
                        visible.append(source)
                    record = {"kind": kind, "id": gesture["id"], "source": source,
                              "status": "error" if failure else "ok", "target": point,
                              "path": path, "visible": visible, "failure": failure}
                    self.transactions.append(record)
                    self.edges[source, command] = record
        checks = {}
        checks["retraction"] = self.retraction_valid
        checks["normalized_laws"] = all(values[1] for values in self.law_checks.values())
        checks["view_commutation"] = all(ok for _, _, ok in self.view_repairs)
        checks["observation"] = all(all(v is not None for v in self.observations[i]["views"]) and
                                    all(v is not None for v in self.observations[i]["cues"]) and
                                    (self.observations[i]["viewport"] is None or
                                     None not in self.observations[i]["viewport"])
                                    for i in self.legal)
        checks["cue_warrant"] = all(ok for _, ok in self.cue_ok)
        checks["transactions"] = all(t["status"] == "ok" for t in self.transactions)
        checks["visible_legality"] = all(i in self.legal_set for t in self.transactions for i in t["visible"])
        initial_classes = {self.quotient[i] for i in self.model.initial}
        self.initial_raw = [i for i in self.legal if self.decode[i] is not None and
                            self.quotient[self.decode[i]] in initial_classes]
        checks["initial_premises"] = all(self.atom_values[a][i] is True
                                         for i in self.initial_raw for a in self.model.proof["premises"])
        protected = set(contract.get("invariants", [])) | set(self.model.proof["premises"]) | set(self.model.proof["targets"])
        reached = set(self.initial_raw)
        queue = deque(self.initial_raw)
        protected_points = set(self.initial_raw)
        self.reach_words = {i: [] for i in self.initial_raw}
        while queue:
            source = queue.popleft()
            for command in self.commands:
                tr = self.edges[source, command]
                protected_points.update(tr["visible"])
                if tr["status"] == "ok" and tr["target"] not in reached:
                    reached.add(tr["target"])
                    self.reach_words[tr["target"]] = self.reach_words[source] + [command]
                    queue.append(tr["target"])
        checks["proof_invariants"] = all(all(self.atom_values[a][i] is True for a in protected)
                                         for i in protected_points)
        auth = contract.get("authorized", "state")
        signatures = {}
        for i in self.legal:
            decoded = self.decode[i]
            if decoded is None:
                signatures[i] = ("invalid", i)
            elif auth == "state": signatures[i] = (decoded,)
            elif auth == "task": signatures[i] = self.model.task_keys[decoded]
            else: signatures[i] = tuple(self.model.atoms[a][decoded] for a in auth)
        self.leak_pair = None
        self.leak_word = None
        for pos, i in enumerate(self.legal):
            for j in self.legal[pos + 1:]:
                if signatures[i] == signatures[j]:
                    word = self.distinguishing_word(i, j, self.commands)
                    if word is not None:
                        self.leak_pair = (i, j); self.leak_word = word
                        break
            if self.leak_pair is not None: break
        checks["no_leakage"] = self.leak_pair is None and all(self.decode[i] is not None for i in self.legal)
        checks["viewport_fit"] = all(None not in self.cells[i] for i in self.legal)
        checks["viewport_separation"] = True
        if contract["viewport"]["require_task_separation"]:
            if any(None in self.cells[i] or self.decode[i] is None for i in self.legal):
                checks["viewport_separation"] = False
            for pos, i in enumerate(self.legal):
                for j in self.legal[pos + 1:]:
                    if self.decode[i] is None or self.decode[j] is None:
                        checks["viewport_separation"] = False
                    elif self.model.task_keys[self.decode[i]] != self.model.task_keys[self.decode[j]] and self.cells[i] == self.cells[j]:
                        checks["viewport_separation"] = False
        self.interaction_checks = checks
        self.defects = [name for name, ok in checks.items() if not ok]
        self.margin = min((min([x, 1-x] + [abs(x - Fraction(k, bins)) for k in range(1, bins)])
                           for i in self.legal for x in self.display[i]), default=None)
        if any(i not in self.legal_set for i in self.images):
            self.partitions = [[], [], [], []]
        else:
            ordinary = [c for c in self.commands if c[0] == "ordinary"]
            e0 = [self.observation_keys[i] for i in self.images]
            reachable_obs = {}
            for source in self.legal:
                pending = [source]
                seen = {source}
                obs = {self.observation_keys[source]}
                while pending:
                    here = pending.pop()
                    for command in ordinary:
                        tr = self.edges[here, command]
                        if tr["status"] == "ok":
                            obs.update(self.observation_keys[j] for j in tr["visible"])
                            if tr["target"] not in seen:
                                seen.add(tr["target"]); pending.append(tr["target"])
                reachable_obs[source] = frozenset(obs)
            e1 = [(self.observation_keys[i], reachable_obs[i]) for i in self.images]
            e2_labels = self.machine_partition(ordinary)
            e3_labels = self.machine_partition(self.commands)
            signatures_list = [e0, e1, [e2_labels[i] for i in self.images], [e3_labels[i] for i in self.images]]
            self.partitions = [blocks(partition(sigs)) for sigs in signatures_list]
        self.class_counts = list(map(len, self.partitions))

    def emitted(self, transition):
        return (transition["status"], tuple(self.observation_keys[i] for i in transition["visible"]))

    def distinguishing_word(self, left, right, commands):
        """Product-state breadth-first search gives a shortest distinguishing word."""
        if self.observation_keys[left] != self.observation_keys[right]: return []
        queue = deque([(left, right, [])])
        seen = {(left, right)}
        while queue:
            i, j, prefix = queue.popleft()
            for command in commands:
                a = self.edges[i, command]; b = self.edges[j, command]
                word = prefix + [command]
                if self.emitted(a) != self.emitted(b): return word
                target = (a["target"], b["target"])
                if target not in seen:
                    seen.add(target); queue.append((*target, word))
        return None

    def machine_partition(self, commands):
        """Refine the Moore/Mealy observation equivalence to its finite fixed point."""
        current = dict(zip(self.legal, partition([self.observation_keys[i] for i in self.legal])))
        while True:
            sigs = []
            for i in self.legal:
                sigs.append((current[i], tuple((self.emitted(self.edges[i, c]),
                                               current[self.edges[i, c]["target"]]) for c in commands)))
            refined = dict(zip(self.legal, partition(sigs)))
            if refined == current: return current
            current = refined


def blocks(labels):
    out = []
    for i, label in enumerate(labels):
        while len(out) <= label: out.append([])
        out[label].append(i)
    return out


def block_labels(parts, n):
    require(type(parts) is list, "epistemic partition must be a list")
    labels = [None] * n
    for block_i, block in enumerate(parts):
        require(type(block) is list and block, "empty partition block")
        for i in block:
            require(type(i) is int and 0 <= i < n and labels[i] is None,
                    "invalid or repeated source index in partition")
            labels[i] = block_i
    require(all(x is not None for x in labels), "partition omits source states")
    return labels


def equal(actual, expected, path):
    require(key(actual) == key(serial(expected)),
            path + ": expected " + repr(serial(expected))[:700] + ", got " + repr(actual)[:700])


def flags(actual, expected, path):
    mapping(actual, path)
    equal(sorted(actual), sorted(expected), path + " obligation names")
    for name, expected_value in expected.items():
        record = mapping(actual[name], path + "." + name)
        equal(record.get("ok"), expected_value, path + "." + name + ".ok")
        require("witness" in record, path + "." + name + " has no witness field")
        if expected_value:
            equal(record["witness"], None, path + "." + name + ".witness")
        else:
            require(record["witness"] is not None, path + "." + name + " omits its counterexample")


def family(value, path):
    array(value, path)
    out = []
    for support in value:
        array(support, path + " support")
        require(all(type(a) is str for a in support), path + " has a nonidentifier axiom")
        require(len(support) == len(set(support)), path + " repeats an axiom")
        out.append(frozenset(support))
    require(len(out) == len(set(out)), path + " repeats a support")
    return set(out)


def verify_dag(candidate, target, derivation, path, minimal=True):
    mapping(derivation, path)
    declared = family([derivation["support"]], path + ".support").pop()
    if minimal:
        require(declared in candidate.supports[target], path + " support is not inclusion-minimal")
    else:
        require(declared <= set(candidate.enabled), path + " depth proof uses disabled axioms")
    nodes = array(derivation["nodes"], path + ".nodes")
    require(nodes, path + " has no proof nodes")
    axiom_by_id = {a["id"]: a for a in candidate.model.axioms}
    support_at = []; depth_at = []
    for i, node in enumerate(nodes):
        mapping(node, path + ".node")
        candidate.model.atom_name(node["atom"])
        args = array(node["args"], "proof node arguments")
        require(all(type(j) is int and 0 <= j < i for j in args),
                path + " proof DAG is not topologically ordered")
        axid = node["axiom"]
        if axid is None:
            require(node["atom"] in candidate.model.proof["premises"] and not args,
                    path + " has an unlicensed unlabelled proof leaf")
            support_at.append(frozenset()); depth_at.append(0)
        else:
            require(axid in candidate.enabled, path + " uses a disabled ambient axiom")
            ax = axiom_by_id[axid]
            require(ax["head"] == node["atom"] and [nodes[j]["atom"] for j in args] == ax["body"],
                    path + " axiom application has incorrect premises or conclusion")
            support_at.append(frozenset({axid}).union(*(support_at[j] for j in args)))
            depth_at.append(1 + max((depth_at[j] for j in args), default=0))
    output = derivation["output"]
    require(type(output) is int and 0 <= output < len(nodes), path + " invalid proof output index")
    require(nodes[output]["atom"] == target, path + " proof concludes the wrong atom")
    reachable = set()
    pending = [output]
    while pending:
        index = pending.pop()
        if index not in reachable:
            reachable.add(index)
            pending.extend(nodes[index]["args"])
    require(len(reachable) == len(nodes), path + " proof DAG includes nodes unrelated to its output")
    require(support_at[output] == declared, path + " support differs from the actual DAG support")
    equal(derivation["depth"], depth_at[output], path + ".depth")
    return declared, depth_at[output]


def verify_proof(candidate, report, path):
    mapping(report, path)
    equal(report["nonvacuous"], candidate.nonvacuous, path + ".nonvacuous")
    equal(report["enabled_axioms"], candidate.enabled, path + ".enabled_axioms")
    checks = array(report["axiom_checks"], path + ".axiom_checks")
    equal(len(checks), len(candidate.model.axioms), path + ".axiom_checks length")
    for ax, certificate in zip(candidate.model.axioms, checks):
        equal(certificate["id"], ax["id"], path + ".axiom id")
        enabled = ax["id"] in candidate.enabled
        equal(certificate["enabled"], enabled, path + ".axiom enabled")
        if enabled:
            equal(certificate["witness"], None, path + ".axiom witness")
        else:
            w = mapping(certificate["witness"], path + ".axiom counterexample")
            i = raw_index(candidate, w["point"])
            body = [candidate.atom_values[a][i] for a in ax["body"]]
            head = candidate.atom_values[ax["head"]][i]
            equal(w["body"], body, path + ".axiom body")
            equal(w["head"], head, path + ".axiom head")
            require(None in body + [head] or (all(body) and head is False),
                    path + " axiom counterexample does not refute its implication")
    equal(sorted(report["targets"]), sorted(candidate.model.proof["targets"]), path + ".targets")
    for target in candidate.model.proof["targets"]:
        result = report["targets"][target]
        actual = family(result["supports"], path + ".targets." + target)
        require(actual == set(candidate.supports[target]), path + " incorrect support antichain for " + target)
        equal(result["min_size"], candidate.support_sizes[target], path + ".min_size." + target)
        equal(result["min_depth"], candidate.proof_depths[target], path + ".min_depth." + target)
        derivations = array(result["derivations"], path + ".derivations")
        observed = []
        for i, derivation in enumerate(derivations):
            observed.append(verify_dag(candidate, target, derivation, path + ".derivation[" + str(i) + "]"))
        require(len(observed) == len(actual) and {x[0] for x in observed} == actual,
                path + " needs exactly one DAG for every minimal support")
        if candidate.proof_depths[target] is None:
            equal(result["depth_derivation"], None, path + ".depth_derivation")
        else:
            _, depth = verify_dag(candidate, target, result["depth_derivation"],
                                  path + ".depth_derivation", minimal=False)
            equal(depth, candidate.proof_depths[target], path + " minimum-depth witness")


def verify_reader(candidate, report, expected, path):
    mapping(report, path)
    equal(report["contexts"], expected["contexts"], path + ".contexts")
    equal(report["switches"], expected["dist"], path + ".switches")
    equal(report["cost"], expected["cost"], path + ".cost")
    qreports = array(report["queries"], path + ".queries")
    equal(len(qreports), len(expected["queries"]), path + ".queries length")
    for qreport, q in zip(qreports, expected["queries"]):
        query = q["query"]
        for field in ("id", "view", "source"):
            equal(qreport[field], query[field], path + ".query." + field)
        equal(qreport["cost"], rational(query["cost"]), path + ".query.cost")
        equal(qreport["answers"], q["answers"], path + ".query.answers")
        equal(qreport["available"], q["available"], path + ".query.available")
        if q["available"]:
            equal(qreport["witness"], None, path + ".query.witness")
        else:
            w = mapping(qreport["witness"], path + ".query witness")
            if w["reason"] == "undefined":
                i = raw_index(candidate, w["point"])
                require(i in candidate.legal_set, path + " query witness is not legal")
                pos = candidate.legal.index(i)
                require(q["answers"][pos] is None, path + " query is defined at its counterexample")
            elif w["reason"] == "undefined_view":
                i = raw_index(candidate, w["point"])
                require(i in candidate.legal_set and query["view"] != "@global",
                        path + " undefined-view witness has invalid point or view")
                view_values = dict((vid, vals) for vid, vals, _ in expected["view_tables"])[query["view"]]
                require(view_values[i] is None, path + " query's view is defined at its counterexample")
            elif w["reason"] == "not_measurable":
                i = raw_index(candidate, w["left"]); j = raw_index(candidate, w["right"])
                require(i in candidate.legal_set and j in candidate.legal_set,
                        path + " measurability witness uses an illegal point")
                view_values = dict((vid, vals) for vid, vals, _ in expected["view_tables"])[query["view"]]
                require(same_scalar_tuple(view_values[i], view_values[j]) and
                        not same_scalar_tuple(q["answers"][candidate.legal.index(i)], q["answers"][candidate.legal.index(j)]),
                        path + " query witness does not violate measurability")
            else:
                raise ValueError(path + " unknown query failure reason")
    rows = array(report["table"], path + ".table")
    equal(len(rows), len(expected["values"]), path + ".table length")
    keys = [(mask, context) for mask in range(1, 1 << len(candidate.legal))
            for context in expected["contexts"]] if expected["values"] else []
    for row, (mask, context) in zip(rows, keys):
        equal(row["mask"], mask, path + ".mask")
        equal(row["context"], context, path + ".context")
        equal(row["value"], expected["values"][mask, context], path + ".value")
        equal(row["selected"], expected["selected"][mask, context], path + ".selected")
        alternatives = []
        for qid, groups, value in expected["alternatives"][mask, context]:
            alternatives.append({"query": qid, "fibres": [{"answer": a, "mask": m} for a, m in groups],
                                 "value": value})
        equal(row["alternatives"], alternatives, path + ".alternatives")
    if expected["cost"] is None:
        equal(report["tree"], None, path + ".tree")
    else:
        verify_reader_tree(candidate, report["tree"], expected,
                           (1 << len(candidate.legal)) - 1, "@start", path + ".tree")


def verify_reader_tree(candidate, node, expected, mask, context, path):
    mapping(node, path)
    equal(node["mask"], mask, path + ".mask")
    equal(node["context"], context, path + ".context")
    positions = [i for i in range(len(candidate.legal)) if mask & (1 << i)]
    labels = {expected["labels"][i] for i in positions}
    if len(labels) == 1:
        equal(node["query"], None, path + ".query")
        source = candidate.decode[candidate.legal[positions[0]]]
        equal(node["answer"], candidate.model.task[source], path + ".answer")
        return Fraction(0)
    qid = node["query"]
    option = next((o for o in expected["alternatives"][mask, context] if o[0] == qid), None)
    require(option is not None and option[2] is not None, path + " uses an unavailable or uninformative query")
    query = next(q["query"] for q in expected["queries"] if q["query"]["id"] == qid)
    branches = array(node["branches"], path + ".branches")
    equal(len(branches), len(option[1]), path + ".branches length")
    costs = []
    for branch, (answer, child_mask) in zip(branches, option[1]):
        equal(branch["answer"], answer, path + ".branch.answer")
        costs.append(verify_reader_tree(candidate, branch["tree"], expected, child_mask,
                                        query["view"], path + ".branch.tree"))
    cost = rational(query["cost"]) + expected["dist"][expected["contexts"].index(context)][expected["contexts"].index(query["view"])] + max(costs)
    equal(serial(cost), expected["values"][mask, context], path + " upper bound")
    return cost


def raw_index(candidate, index):
    require(type(index) is int and 0 <= index < len(candidate.raw), "invalid raw-point witness index")
    return index


def source_index(candidate, index):
    require(type(index) is int and 0 <= index < candidate.model.n, "invalid source-state witness index")
    return index


def argument_indices(candidate, value, operation, source=False):
    require(operation in candidate.model.op_by_id, "unknown operation in counterexample")
    array(value, "counterexample arguments")
    require(len(value) == candidate.model.op_by_id[operation]["arity"], "wrong counterexample argument count")
    for index in value:
        (source_index if source else raw_index)(candidate, index)
    return tuple(value)


def optional_vector(exprs, point=(), args=()):
    try: return evaluate_vector(exprs, point, args)
    except Undefined: return None


def verify_carrier_witness(candidate, name, w):
    c = candidate; m = c.model
    mapping(w, "carrier " + name + " witness")
    if name in ("nonempty_raw", "nonempty_legal"):
        equal(w.get("reason"), "empty", "empty-domain witness")
        require(not (c.raw if name == "nonempty_raw" else c.legal), "nonempty domain in empty-domain witness")
    elif name in ("raw_defined", "legal_defined"):
        if name == "raw_defined":
            point = tuple(rational(x) for x in array(w["grid"], "grid witness"))
            require(point in c.grid, "raw-predicate witness is outside the declared grid")
            expr = c.medium["raw"]
        else:
            point = c.raw[raw_index(c, w["point"])]
            expr = c.medium["legal"]
        failed = False
        try: boolean(evaluate(expr, point))
        except Undefined: failed = True
        require(failed, "predicate is defined at its purported counterexample")
        require(type(w.get("error")) is str, "predicate failure requires a diagnostic string")
    elif name in ("construction_admission", "native_admission"):
        require(type(w.get("path")) is str and w["path"], "grammar witness needs an expression path")
        paths = {}
        if name == "construction_admission":
            paths = {"embedding:" + str(i): e for i, e in enumerate(c.embedding)}
            grammar = m.construct
        else:
            paths = {"raw": c.medium["raw"], "legal": c.medium["legal"]}
            paths.update({"decode:" + str(i): e for i, e in enumerate(c.medium["decode"])})
            paths.update({"atom:" + a: e for a, e in c.medium["atoms"].items()})
            paths.update({"operation:" + op + ":" + str(i): e
                          for op, es in c.medium["operations"].items() for i, e in enumerate(es)})
            grammar = m.native
        require(w["path"] in paths and not admitted(paths[w["path"]], grammar, m.max_nodes),
                "grammar witness does not identify an inadmissible expression")
    elif name == "decode":
        i = raw_index(c, w["point"])
        require(i in c.legal_set and c.decode[i] is None, "decoder witness is not a legal decoding failure")
        equal(w["value"], optional_vector(c.medium["decode"], c.raw[i]), "decoder witness value")
    elif name == "embedding_defined":
        i = source_index(c, w["source"])
        require(c.image_points[i] is None, "embedding is defined at its purported counterexample")
    elif name == "embedding_legal":
        i = source_index(c, w["source"])
        require(c.images[i] not in c.legal_set, "embedding witness is legal")
        equal(w["value"], c.image_points[i], "embedding witness value")
    elif name == "quotient_image":
        i = source_index(c, w["left"]); j = source_index(c, w["right"])
        require(c.image_points[i] is None or c.image_points[j] is None or
                (c.image_points[i] == c.image_points[j]) != (c.quotient[i] == c.quotient[j]),
                "quotient-image witness satisfies the equivalence")
    elif name == "embedding_decode":
        i = source_index(c, w["source"])
        decoded = c.decode[c.images[i]] if c.images[i] is not None else None
        equal(w["decoded"], decoded, "embedding decoder witness")
        require(decoded is None or c.quotient[decoded] != c.quotient[i],
                "embedding decoder witness preserves its quotient class")
    elif name in ("quotient_task", "quotient_atoms"):
        i = source_index(c, w["left"]); j = source_index(c, w["right"])
        require(c.quotient[i] == c.quotient[j], "quotient witness uses different classes")
        if name == "quotient_task":
            require(m.task_keys[i] != m.task_keys[j], "quotient witness has equal tasks")
        else:
            m.atom_name(w["atom"])
            require(m.atoms[w["atom"]][i] != m.atoms[w["atom"]][j], "quotient witness has equal atom values")
    elif name == "quotient_operations":
        op = w["operation"]
        left = argument_indices(c, w["left"], op, True)
        right = argument_indices(c, w["right"], op, True)
        require(all(c.quotient[i] == c.quotient[j] for i, j in zip(left, right)),
                "quotient operation witness uses inequivalent arguments")
        require(c.quotient[m.source_operation(op, left)] != c.quotient[m.source_operation(op, right)],
                "quotient operation witness has equivalent outputs")
    elif name == "operation_closure":
        op = w["operation"]
        args = argument_indices(c, w["arguments"], op)
        value = optional_vector(c.medium["operations"][op], (), tuple(c.raw[i] for i in args))
        equal(w["value"], value, "operation closure witness value")
        require(value not in c.index, "operation closure witness lies in the raw set")
    elif name == "operations":
        op = w["operation"]
        args = argument_indices(c, w["arguments"], op, True)
        expected = c.images[m.source_operation(op, args)]
        actual = c.operation_values[op].get(tuple(c.images[i] for i in args))
        equal(w["expected"], expected, "realization witness expected")
        equal(w["actual"], actual, "realization witness actual")
        require(actual is None or expected is None or actual != expected,
                "operation realization equation holds at its witness")
    elif name == "atoms":
        atom = w["atom"]; m.atom_name(atom)
        i = raw_index(c, w["point"])
        require(i in c.legal_set, "atom realization witness is not legal")
        actual = c.atom_values[atom][i]
        expected = None if c.decode[i] is None else m.atoms[atom][c.decode[i]]
        equal(w["actual"], actual, "atom realization actual")
        equal(w["expected"], expected, "atom realization expected")
        require(actual is None or expected is None or actual != expected,
                "atom realization equation holds at its witness")
    else:
        raise ValueError("unknown carrier witness category " + name)


def verify_retraction_witness(candidate, name, w):
    mapping(w, "retraction witness")
    i = raw_index(candidate, w["point"])
    target = candidate.retraction_outputs[i]
    equal(w["target"], target, "retraction witness target")
    if name == "total":
        require(target not in candidate.legal_set, "retraction witness is a legal image")
    else:
        require(i in candidate.legal_set and target != i, "retraction fixes its witness")


def verify_law_witness(candidate, law, normalized, w):
    mapping(w, "law counterexample")
    domain = candidate.legal_set if normalized else set(range(len(candidate.raw)))
    if not domain:
        equal(w.get("reason"), "empty", "empty law domain witness")
        return
    if law["kind"] == "predicate":
        i = raw_index(candidate, w["point"])
        require(i in domain, "law witness is outside its quantified domain")
        value = candidate.atom_values[law["atom"]][i]
        equal(w["value"], value, "predicate law witness value")
        require(value is not True, "predicate law holds at its counterexample")
    else:
        assignment = array(w["assignment"], "equation assignment")
        require(len(assignment) == law["variables"], "wrong equation assignment length")
        require(all(type(i) is int and i in domain for i in assignment), "equation variable outside domain")
        left = candidate.ambient_term(law["left"], assignment, normalized)
        right = candidate.ambient_term(law["right"], assignment, normalized)
        equal(w["left"], left, "equation witness left")
        equal(w["right"], right, "equation witness right")
        require(left is None or right is None or left != right, "equation holds at its counterexample")


def verify_view_witness(candidate, view_id, w):
    mapping(w, "view counterexample")
    vals = next(vals for vid, vals, _ in candidate.views if vid == view_id)
    if w.get("reason") == "undefined":
        i = raw_index(candidate, w["point"])
        require(vals[i] is None, "view is defined at its counterexample")
    elif w.get("reason") == "invalid_retraction":
        require(not candidate.retraction_valid, "view counterexample cites a valid retraction")
    else:
        i = raw_index(candidate, w["left"]); j = raw_index(candidate, w["right"])
        ri = candidate.retraction_outputs[i]; rj = candidate.retraction_outputs[j]
        require(same_scalar_tuple(vals[i], vals[j]) and ri is not None and rj is not None and not same_scalar_tuple(vals[ri], vals[rj]),
                "view counterexample does not split a projection fibre")


def verify_cue_witness(candidate, cue_id, w):
    mapping(w, "cue counterexample")
    _, atom, vals = next(c for c in candidate.cues if c[0] == cue_id)
    i = raw_index(candidate, w["point"])
    require(i in candidate.legal_set, "cue witness is not a legal point")
    actual = vals[i]
    expected = None if candidate.decode[i] is None else candidate.model.atoms[atom][candidate.decode[i]]
    equal(w["actual"], actual, "cue actual")
    equal(w["expected"], expected, "cue expected")
    require(actual is None or expected is None or (actual is True and expected is not True),
            "cue witness does not refute its warrant")


def verify_transaction_failure(candidate, transaction, reported):
    expected = transaction["failure"]
    if expected is None:
        equal(reported, None, "transaction failure")
        return
    mapping(reported, "transaction failure")
    kind, ident = transaction["kind"], transaction["id"]
    field = "gestures" if kind == "ordinary" else "coupled_gestures"
    gesture = next(g for g in candidate.model.interaction.get(field, []) if g["id"] == ident)
    reason, step = expected
    if reason == "bad_repair":
        step = len(gesture["steps"])
        before = transaction["path"][-2]
        if "exprs" in candidate.retraction_spec:
            value = optional_vector(candidate.retraction_spec["exprs"], candidate.raw[before])
        else:
            value = candidate.raw[candidate.retraction_outputs[before]]
        reason = "invalid_retraction"
    elif reason == "undefined":
        value = None
    else:
        before = transaction["path"][-2]
        value = optional_vector(gesture["steps"][step], candidate.raw[before])
    equal(reported["step"], step, "transaction failure step")
    equal(reported["reason"], reason, "transaction failure reason")
    equal(reported["value"], value, "transaction failure value")


def command_word(candidate, value):
    array(value, "command word")
    by_name = {c[1]: c for c in candidate.commands}
    require(all(type(name) is str and name in by_name for name in value), "unknown command in witness word")
    return [by_name[name] for name in value]


def authorized_signature(candidate, i):
    decoded = candidate.decode[i]
    if decoded is None: return ("invalid", i)
    auth = candidate.model.interaction.get("authorized", "state")
    if auth == "state": return decoded
    if auth == "task": return candidate.model.task_keys[decoded]
    return tuple(candidate.model.atoms[a][decoded] for a in auth)


def verify_interaction_witness(candidate, category, w, report):
    c = candidate
    mapping(w, "interaction " + category + " witness")
    if category == "retraction":
        i = raw_index(c, w["point"])
        equal(w["target"], c.retraction_outputs[i], "interactive retraction witness")
        require(c.retraction_outputs[i] not in c.legal_set or
                (i in c.legal_set and c.retraction_outputs[i] != i),
                "interactive retraction witness satisfies both obligations")
    elif category == "normalized_laws":
        require(w["law"] in c.model.law_by_id, "unknown normalized-law witness")
        verify_law_witness(c, c.model.law_by_id[w["law"]], True, w["witness"])
    elif category == "view_commutation":
        require(w["view"] in [v[0] for v in c.views], "unknown witnessed view")
        verify_view_witness(c, w["view"], w["witness"])
    elif category == "observation":
        i = raw_index(c, w["point"])
        require(i in c.legal_set, "observation witness is illegal")
        equal(w["observation"], c.observations[i], "observation witness")
        o = c.observations[i]
        require(any(v is None for v in o["views"]) or any(v is None for v in o["cues"]) or
                (o["viewport"] is not None and None in o["viewport"]),
                "observation is completely defined at its witness")
    elif category == "cue_warrant":
        require(w["cue"] in [v[0] for v in c.cues], "unknown witnessed cue")
        verify_cue_witness(c, w["cue"], w["witness"])
    elif category in ("transactions", "visible_legality"):
        i = raw_index(c, w["source"])
        command = (w["kind"], w["command"])
        require((i, command) in c.edges, "unknown witnessed transaction")
        tr = c.edges[i, command]
        if category == "transactions":
            require(tr["status"] == "error", "transaction succeeds at its failure witness")
            verify_transaction_failure(c, tr, w["failure"])
        else:
            point = raw_index(c, w["point"])
            require(point in tr["visible"] and point not in c.legal_set,
                    "visible-legality witness is either hidden or legal")
    elif category == "initial_premises":
        i = raw_index(c, w["point"])
        atom = w["atom"]
        require(i in c.initial_raw and atom in c.model.proof["premises"], "invalid initial premise witness")
        equal(w["value"], c.atom_values[atom][i], "initial premise value")
        require(c.atom_values[atom][i] is not True, "premise holds at its witness")
    elif category == "proof_invariants":
        initial = raw_index(c, w["initial"])
        require(initial in c.initial_raw, "proof-invariant trace does not start initially")
        word = command_word(c, w["word"])
        visible = [initial]
        current = initial
        for command in word:
            tr = c.edges[current, command]
            visible.extend(tr["visible"])
            current = tr["target"]
        i = raw_index(c, w["point"])
        atom = w["atom"]
        protected = set(c.model.interaction.get("invariants", [])) | set(c.model.proof["premises"]) | set(c.model.proof["targets"])
        require(i in visible and atom in protected, "invalid proof-invariant witness location or atom")
        equal(w["value"], c.atom_values[atom][i], "proof-invariant value")
        require(c.atom_values[atom][i] is not True, "protected atom holds at its witness")
    elif category == "no_leakage":
        if w.get("reason") == "invalid_decoding":
            i = raw_index(c, w["point"])
            require(i in c.legal_set and c.decode[i] is None, "invalid leakage decoder counterexample")
            return
        i = raw_index(c, w["left"]); j = raw_index(c, w["right"])
        require(i in c.legal_set and j in c.legal_set and authorized_signature(c, i) == authorized_signature(c, j),
                "leakage witness does not compare equal authorized signatures")
        word = command_word(c, w["word"])
        shortest = c.distinguishing_word(i, j, c.commands)
        require(shortest is not None and len(word) == len(shortest), "leakage witness is not shortest")
        distinguished = c.observation_keys[i] != c.observation_keys[j]
        for command in word:
            a = c.edges[i, command]; b = c.edges[j, command]
            distinguished |= c.emitted(a) != c.emitted(b)
            i = a["target"]; j = b["target"]
        require(distinguished, "reported command word does not distinguish observations")
    elif category == "viewport_fit":
        i = raw_index(c, w["point"])
        require(i in c.legal_set and None in c.cells[i], "viewport-fit witness is within range")
        equal(w["display"], c.display[i], "viewport-fit display")
    elif category == "viewport_separation":
        if w.get("reason") == "undefined_cell":
            i = raw_index(c, w["point"])
            require(i in c.legal_set and None in c.cells[i], "viewport cell is defined")
            return
        if w.get("reason") == "invalid_decoding":
            i = raw_index(c, w["point"])
            require(i in c.legal_set and c.decode[i] is None, "viewport decoding is defined")
            return
        i = raw_index(c, w["left"]); j = raw_index(c, w["right"])
        require(i in c.legal_set and j in c.legal_set and c.decode[i] is not None and c.decode[j] is not None,
                "viewport-separation witness does not have valid legal decodings")
        require(c.model.task_keys[c.decode[i]] != c.model.task_keys[c.decode[j]] and c.cells[i] == c.cells[j],
                "viewport witness does not identify a task collision")
        equal(w["cell"], c.cells[i], "viewport collision cell")
    else:
        raise ValueError("unknown interactive obligation " + category)


def verify_interaction(candidate, report, path):
    c = candidate
    mapping(report, path)
    views = array(report["views"], path + ".views")
    equal(len(views), len(c.views), path + ".views length")
    for actual, (vid, vals, _), (_, repair, ok) in zip(views, c.views, c.view_repairs):
        equal(actual["id"], vid, path + ".view id")
        equal(actual["values"], vals, path + ".view values")
        equal(actual["ok"], ok, path + ".view validity")
        equal(actual["repair"], [{"from": a, "to": b} for a, b in repair] if ok else [],
              path + ".induced local retraction")
        if ok: equal(actual["witness"], None, path + ".view witness")
        else: verify_view_witness(c, vid, actual["witness"])
    cues = array(report["cues"], path + ".cues")
    equal(len(cues), len(c.cues), path + ".cues length")
    for actual, (cid, _, vals), (_, ok) in zip(cues, c.cues, c.cue_ok):
        equal(actual["id"], cid, path + ".cue id")
        equal(actual["values"], vals, path + ".cue values")
        equal(actual["ok"], ok, path + ".cue validity")
        if ok: equal(actual["witness"], None, path + ".cue witness")
        else: verify_cue_witness(c, cid, actual["witness"])
    equal(report["observations"], c.observations, path + ".observations")
    transactions = array(report["transactions"], path + ".transactions")
    equal(len(transactions), len(c.transactions), path + ".transactions length")
    for actual, expected in zip(transactions, c.transactions):
        for field in ("kind", "id", "source", "status", "target", "path", "visible"):
            equal(actual[field], expected[field], path + ".transaction." + field)
        verify_transaction_failure(c, expected, actual["failure"])
    flags(report["checks"], c.interaction_checks, path + ".checks")
    for category, ok in c.interaction_checks.items():
        if not ok:
            verify_interaction_witness(c, category, report["checks"][category]["witness"], report)
    equal(report["defects"], c.defects, path + ".defects")
    equal(report["defect_count"], len(c.defects), path + ".defect_count")
    equal(report["partitions"], c.partitions, path + ".partitions")
    equal(report["class_counts"], c.class_counts, path + ".class_counts")
    equal(report["grid_margin"], c.margin, path + ".grid_margin")


def modality_facts(candidate):
    c = candidate
    qmap = {q["query"]["id"]: q for q in c.reader_result["queries"]}
    out = {}
    for mod in c.model.modalities:
        ok = bool(c.legal)
        if any(q not in qmap or not qmap[q]["available"] for q in mod["queries"]):
            ok = False
        if any(c.decode[i] is None for i in c.legal):
            ok = False
        if any(i not in c.legal_set for i in c.images):
            ok = False
        if ok:
            for i in range(c.model.n):
                for j in range(i + 1, c.model.n):
                    pi = c.legal.index(c.images[i]); pj = c.legal.index(c.images[j])
                    if all(same_scalar_tuple(qmap[q]["answers"][pi], qmap[q]["answers"][pj]) for q in mod["queries"]) and key(mod["task"][i]) != key(mod["task"][j]):
                        ok = False
        if ok:
            for pi, i in enumerate(c.legal):
                for pj in range(pi + 1, len(c.legal)):
                    j = c.legal[pj]
                    same = all(same_scalar_tuple(qmap[q]["answers"][pi], qmap[q]["answers"][pj]) for q in mod["queries"])
                    if same and key(mod["task"][c.decode[i]]) != key(mod["task"][c.decode[j]]):
                        ok = False
        out[mod["id"]] = ok
    c.modality_checks = out


def verify_modalities(candidate, actual, path):
    c = candidate
    qmap = {q["query"]["id"]: q for q in c.reader_result["queries"]}
    array(actual, path)
    equal(len(actual), len(c.model.modalities), path + " length")
    for result, mod in zip(actual, c.model.modalities):
        equal(result["id"], mod["id"], path + ".id")
        ok = c.modality_checks[mod["id"]]
        equal(result["ok"], ok, path + ".ok")
        if ok:
            equal(result["witness"], None, path + ".witness")
            continue
        w = mapping(result["witness"], path + ".witness")
        if w.get("reason") == "query_unavailable":
            q = w["query"]
            require(q in mod["queries"] and (q not in qmap or not qmap[q]["available"]),
                    "modality witness cites an available query")
        elif w.get("reason") == "invalid_decoding":
            i = raw_index(c, w["point"])
            require(i in c.legal_set and c.decode[i] is None, "modality witness decoder is defined")
        elif w.get("reason") == "empty_legal":
            require(not c.legal, "modality legal set is nonempty")
        elif w.get("reason") == "invalid_embedding":
            i = source_index(c, w["source"])
            require(c.images[i] not in c.legal_set, "modality canonical image is legal")
        elif "source_left" in w:
            i = source_index(c, w["source_left"]); j = source_index(c, w["source_right"])
            require(c.images[i] in c.legal_set and c.images[j] in c.legal_set, "modality source pair has invalid images")
            require(all(q in qmap and qmap[q]["available"] for q in mod["queries"]), "modality source pair uses unavailable queries")
            pi = c.legal.index(c.images[i]); pj = c.legal.index(c.images[j])
            require(all(same_scalar_tuple(qmap[q]["answers"][pi], qmap[q]["answers"][pj]) for q in mod["queries"]) and
                    key(mod["task"][i]) != key(mod["task"][j]),
                    "source modality pair does not violate separation")
        else:
            i = raw_index(c, w["left"]); j = raw_index(c, w["right"])
            require(i in c.legal_set and j in c.legal_set and c.decode[i] is not None and c.decode[j] is not None,
                    "invalid modality pair")
            require(all(q in qmap and qmap[q]["available"] for q in mod["queries"]),
                    "modality pair references unavailable query")
            pi = c.legal.index(i); pj = c.legal.index(j)
            require(all(same_scalar_tuple(qmap[q]["answers"][pi], qmap[q]["answers"][pj]) for q in mod["queries"]) and
                    key(mod["task"][c.decode[i]]) != key(mod["task"][c.decode[j]]),
                    "modality witness does not violate kernel inclusion")


def requirement_facts(candidate):
    c = candidate; req = c.model.requirements
    tiers = {"U": 0, "E": 1, "L": 2, "A": 3}
    values = {"realization": c.valid}
    for law in c.model.laws:
        if law["id"] in req["law_tiers"]:
            values["law:" + law["id"]] = tiers[c.law_tiers[law["id"]]] >= tiers[req["law_tiers"][law["id"]]]
    if req["table_free"]:
        values["table_free"] = c.table_free
    if req["proof"]:
        for target in c.model.proof["targets"]:
            size = c.support_sizes[target]
            values["proof:" + target] = c.nonvacuous and size is not None and (
                "max_support" not in req or size <= req["max_support"])
    cost = c.reader_result["cost"]
    values["read_cost"] = cost is not None and ("max_read_cost" not in req or cost <= rational(req["max_read_cost"]))
    for mod in c.model.modalities:
        values["modality:" + mod["id"]] = c.modality_checks[mod["id"]]
    if req["interaction"]:
        values["interaction"] = not c.defects
    if "min_margin" in req:
        values["margin"] = c.margin is not None and c.margin >= rational(req["min_margin"])
    if "min_epistemic" in req:
        for level, minimum in enumerate(req["min_epistemic"]):
            values["epistemic:" + str(level)] = c.class_counts[level] >= minimum
    c.requirement_values = values
    c.feasible = all(values.values())


def verify_candidate(candidate, actual):
    c = candidate
    path = "candidate[" + str(c.id) + "]"
    mapping(actual, path)
    equal(actual["id"], c.id, path + ".id")
    equal(actual["medium"], c.medium["id"], path + ".medium")
    equal(actual["choice"], c.choice, path + ".choice")
    equal(actual["dimension"], c.dimension, path + ".dimension")
    equal(actual["raw"], c.raw, path + ".raw")
    equal(actual["legal"], c.legal, path + ".legal")
    equal(actual["images"], c.images, path + ".images")
    equal(actual["decode"], c.decode, path + ".decode")
    c.carrier_facts()
    flags(actual["carrier"]["checks"], c.carrier_checks, path + ".carrier")
    equal(actual["carrier"]["valid"], c.valid, path + ".carrier.valid")
    for name, ok in c.carrier_checks.items():
        if not ok: verify_carrier_witness(c, name, actual["carrier"]["checks"][name]["witness"])
    ret = actual["retraction"]
    equal(ret["native"], c.retraction_native, path + ".retraction.native")
    equal(ret["valid"], c.retraction_valid, path + ".retraction.valid")
    equal(ret["outputs"], c.retraction_outputs, path + ".retraction.outputs")
    ret_flags = {"total": c.retraction_total, "fixes": c.retraction_fixes}
    flags(ret["checks"], ret_flags, path + ".retraction")
    for name, ok in ret_flags.items():
        if not ok: verify_retraction_witness(c, name, ret["checks"][name]["witness"])
    equal(actual["law_tiers"], c.law_tiers, path + ".law_tiers")
    equal(sorted(actual["law_checks"]), sorted(c.law_checks), path + ".law_checks names")
    for law in c.model.laws:
        values = actual["law_checks"][law["id"]]
        raw, legal, _, _ = c.law_checks[law["id"]]
        equal(values["raw"], raw, path + ".law raw")
        equal(values["legal"], legal, path + ".law legal")
        for field, ok, normalized in (("raw_witness", raw, False), ("legal_witness", legal, True)):
            if ok: equal(values[field], None, path + ".law " + field)
            else: verify_law_witness(c, law, normalized, values[field])
    equal(actual["table_free"], c.table_free, path + ".table_free")
    c.horn()
    verify_proof(c, actual["proof"], path + ".proof")
    c.reader_result = c.reader_values(c.full_queries, c.views)
    c.base_reader_result = c.reader_values(c.medium["queries"], c.base_views)
    verify_reader(c, actual["reader"], c.reader_result, path + ".reader")
    verify_reader(c, actual["base_reader"], c.base_reader_result, path + ".base_reader")
    modality_facts(c)
    verify_modalities(c, actual["modalities"], path + ".modalities")
    c.interaction_facts()
    verify_interaction(c, actual["interaction"], path + ".interaction")
    requirement_facts(c)
    equal(actual["requirements"], c.requirement_values, path + ".requirements")
    equal(actual["feasible"], c.feasible, path + ".feasible")


def infinite_order(value):
    return (1, Fraction(0)) if value is None else (0, value)


def margin_order(value):
    return (1, Fraction(0)) if value is None else (0, -value)


def sum_or_infinity(values):
    values = list(values)
    return None if None in values else sum(values)


def dominates(left, right):
    # Every criterion is compared separately; there is no scalar score.
    weak = [left.dimension <= right.dimension,
            left.absorbed >= right.absorbed, left.proved >= right.proved,
            infinite_order(left.reader_result["cost"]) <= infinite_order(right.reader_result["cost"]),
            len(left.defects) <= len(right.defects), margin_order(left.margin) <= margin_order(right.margin)]
    strict = [left.dimension < right.dimension,
              left.absorbed > right.absorbed, left.proved > right.proved,
              infinite_order(left.reader_result["cost"]) < infinite_order(right.reader_result["cost"]),
              len(left.defects) < len(right.defects), margin_order(left.margin) < margin_order(right.margin)]
    for target in left.model.proof["targets"]:
        for lvalue, rvalue in ((left.support_sizes[target], right.support_sizes[target]),
                              (left.proof_depths[target], right.proof_depths[target])):
            weak.append(infinite_order(lvalue) <= infinite_order(rvalue))
            strict.append(infinite_order(lvalue) < infinite_order(rvalue))
    for lp, rp in zip(left.partitions, right.partitions):
        ll = block_labels(lp, left.model.n); rr = block_labels(rp, left.model.n)
        weak.append(refines(ll, rr))
        strict.append(not refines(rr, ll))
    return all(weak) and any(strict)


def minimize_ties(candidates, scoring):
    if not candidates: return []
    optimum = min(scoring(c) for c in candidates)
    return [c for c in candidates if scoring(c) == optimum]


def verify_optimization(model, candidates, report):
    valid = [c for c in candidates if c.valid]
    first = minimize_ties(valid, lambda c: (c.dimension, -len(c.absorbed),
                                            infinite_order(c.base_reader_result["cost"])))
    second = minimize_ties(first, lambda c: (-len(c.proved),
                                             infinite_order(sum_or_infinity(c.support_sizes.values())),
                                             infinite_order(sum_or_infinity(c.proof_depths.values()))))
    third = minimize_ties(second, lambda c: (len(c.defects), -c.class_counts[3], margin_order(c.margin)))
    expected_greedy = {"stage1": [c.id for c in first], "stage2": [c.id for c in second],
                       "stage3": [c.id for c in third], "feasible": [c.id for c in third if c.feasible]}
    equal(report["greedy"], expected_greedy, "greedy")
    joint = mapping(report["joint"], "joint")
    relations = [(a.id, b.id) for a in valid for b in valid if a.id != b.id and dominates(a, b)]
    equal(joint["dominance"], relations, "joint.dominance")
    frontier = [c.id for c in valid if not any(b == c.id for _, b in relations)]
    feasible = [c for c in valid if c.feasible]
    feasible_ids = {c.id for c in feasible}
    feasible_frontier = [c.id for c in feasible if not any(a in feasible_ids and b == c.id for a, b in relations)]
    equal(joint["frontier"], frontier, "joint.frontier")
    equal(joint["feasible"], [c.id for c in feasible], "joint.feasible")
    equal(joint["feasible_frontier"], feasible_frontier, "joint.feasible_frontier")
    groups = {"carrier": lambda name: name in ("realization", "table_free", "read_cost") or
              name.startswith("law:") or name.startswith("modality:"),
              "proof": lambda name: name.startswith("proof:"),
              "interaction": lambda name: name in ("interaction", "margin") or name.startswith("epistemic:")}
    local = {group: [c.id for c in valid if all(value for name, value in c.requirement_values.items() if pred(name))]
             for group, pred in groups.items()}
    equal(joint["local_feasibility"], local, "joint.local_feasibility")
    strict = bool(feasible) and not expected_greedy["feasible"]
    expected_separation = {"greedy_feasible": bool(expected_greedy["feasible"]),
                           "joint_feasible": bool(feasible), "strict": strict,
                           "witness": {"greedy": expected_greedy["stage3"], "joint": [c.id for c in feasible]} if strict else None}
    equal(joint["separation"], expected_separation, "joint.separation")
    if not valid:
        equal(joint["cores"], [], "joint.cores for empty realization universe")
        empty = mapping(joint["empty_universe"], "joint.empty_universe")
        entries = array(empty["candidates"], "empty-universe candidates")
        equal(len(entries), len(candidates), "empty-universe certificate size")
        for entry, c, candidate_report in zip(entries, candidates, report["candidates"]):
            equal(entry["candidate"], c.id, "empty-universe candidate")
            equal(entry["witness"], candidate_report["carrier"]["checks"], "empty-universe carrier evidence")
        return
    equal(joint["empty_universe"], None, "joint.empty_universe")
    if feasible:
        equal(joint["cores"], [], "joint.cores of feasible problem")
        return
    names = list(valid[0].requirement_values)
    minimal_cores = []
    for size in range(1, len(names) + 1):
        for members in itertools.combinations(names, size):
            core = frozenset(members)
            if any(previous <= core for previous in minimal_cores): continue
            if all(any(not c.requirement_values[name] for name in core) for c in valid):
                minimal_cores.append(core)
    actual_cores = array(joint["cores"], "joint.cores")
    require(len(actual_cores) == len(minimal_cores), "joint.cores omits or repeats a minimal conflict")
    observed = set()
    by_id = {c.id: c for c in valid}
    for certificate in actual_cores:
        reqs = array(certificate["requirements"], "core requirements")
        require(len(reqs) == len(set(reqs)), "core repeats a requirement")
        core = frozenset(reqs)
        require(core in minimal_cores and core not in observed, "reported core is not a new inclusion-minimal conflict")
        observed.add(core)
        cover = array(certificate["cover"], "core cover")
        require(len(cover) == len(valid), "core cover omits finite alternatives")
        covered = set()
        for entry in cover:
            cid = entry["candidate"]
            require(type(cid) is int and cid in by_id and cid not in covered, "invalid core-cover choice")
            covered.add(cid)
            require(entry["fails"] in core and not by_id[cid].requirement_values[entry["fails"]],
                    "core-cover requirement is satisfied")
        deletions = array(certificate["deletions"], "core deletions")
        require(len(deletions) == len(core), "core minimality certificate omits a deletion")
        removed = set()
        for entry in deletions:
            req = entry["removed"]; cid = entry["candidate"]
            require(req in core and req not in removed and type(cid) is int and cid in by_id,
                    "invalid core-deletion witness")
            removed.add(req)
            require(all(by_id[cid].requirement_values[r] for r in core if r != req),
                    "core-deletion choice does not satisfy the remaining requirements")


def adjacent_choices(left, right):
    if left.medium["id"] != right.medium["id"]: return False
    a = left.choice; b = right.choice
    changes = sum(a[k] != b[k] for k in ("embedding", "chart", "retraction"))
    changes += sum(x != y for x, y in zip(a["views"], b["views"]))
    changes += sum(x != y for x, y in zip(a["cues"], b["cues"]))
    return changes == 1


def ledger_alternatives(model, candidates):
    for source in candidates:
        for target in candidates:
            if adjacent_choices(source, target):
                yield "automatic", None, source, target, [["v", i] for i in range(source.dimension)]
    for transform in model.transforms:
        for source in candidates:
            if source.medium["id"] != transform["from"]: continue
            for target in candidates:
                if target.medium["id"] == transform["to"]:
                    yield "declared", transform["id"], source, target, transform["exprs"]


def ledger_semantics(source, target, expressions):
    values = [optional_vector(expressions, p) for p in source.raw]
    image = [target.index.get(p) for p in values]
    names = ("raw_total", "legal", "embedding", "task", "operations", "atoms", "repair", "gestures")
    checks = dict.fromkeys(names, False)
    checks["raw_total"] = None not in image
    if not checks["raw_total"]:
        return image, values, checks
    checks["legal"] = all(image[i] in target.legal_set for i in source.legal)
    checks["embedding"] = all(si is not None and ti is not None and image[si] == ti
                               for si, ti in zip(source.images, target.images))
    checks["task"] = all(image[i] in target.legal_set and source.decode[i] is not None and target.decode[image[i]] is not None and
                         source.model.task_keys[source.decode[i]] == source.model.task_keys[target.decode[image[i]]]
                         for i in source.legal)
    checks["operations"] = True
    for op in source.model.operations:
        for args, result in source.operation_values[op["id"]].items():
            left = image[result] if result is not None else None
            right = target.operation_values[op["id"]][tuple(image[i] for i in args)]
            if left is None or right is None or left != right:
                checks["operations"] = False
    checks["atoms"] = all(source.atom_values[a][i] is not None and target.atom_values[a][image[i]] is not None and
                          source.atom_values[a][i] == target.atom_values[a][image[i]]
                          for a in source.model.atoms for i in range(len(source.raw)))
    checks["repair"] = all(source.retraction_outputs[i] is not None and
                           target.retraction_outputs[image[i]] is not None and
                           image[source.retraction_outputs[i]] == target.retraction_outputs[image[i]]
                           for i in range(len(source.raw)))
    checks["gestures"] = True
    for command in source.commands:
        for i in source.legal:
            left, right = mapped_transaction_pair(source, target, image, i, command)
            if left is None or right is None or left != right:
                checks["gestures"] = False
    return image, values, checks


def mapped_transaction_pair(source, target, image, point, command):
    first = source.edges.get((point, command))
    second = target.edges.get((image[point], command))
    left = None if first is None else {
        "status": first["status"], "target": image[first["target"]],
        "visible": [image[i] for i in first["visible"]]}
    right = None if second is None else {
        "status": second["status"], "target": second["target"], "visible": second["visible"]}
    return left, right


def verify_ledger_witness(source, target, image, values, checks, name, w):
    mapping(w, "ledger " + name + " witness")
    if name != "raw_total" and not checks["raw_total"]:
        equal(w.get("reason"), "map_not_total", "non-total-map precondition witness")
        return
    if name == "raw_total":
        i = raw_index(source, w["point"])
        equal(w["value"], values[i], "raw-map witness value")
        require(image[i] is None, "map is raw-total at its witness")
    elif name == "legal":
        i = raw_index(source, w["point"])
        equal(w["image"], image[i], "legal-map witness image")
        require(i in source.legal_set and image[i] not in target.legal_set,
                "map preserves legality at its counterexample")
    elif name == "embedding":
        i = source_index(source, w["source"])
        left = None if source.images[i] is None else image[source.images[i]]
        right = target.images[i]
        equal(w["left"], left, "embedding transport left")
        equal(w["right"], right, "embedding transport right")
        require(left is None or right is None or left != right, "embedding transport equation holds")
    elif name == "task":
        i = raw_index(source, w["point"])
        equal(w["image"], image[i], "task transport image")
        require(i in source.legal_set, "task transport witness is not legal")
        a = source.decode[i]; b = target.decode[image[i]]
        require(image[i] not in target.legal_set or a is None or b is None or source.model.task_keys[a] != source.model.task_keys[b],
                "task transport equation holds")
    elif name == "operations":
        op = w["operation"]
        args = argument_indices(source, w["arguments"], op)
        result = source.operation_values[op][args]
        left = None if result is None else image[result]
        right = target.operation_values[op][tuple(image[i] for i in args)]
        equal(w["left"], left, "operation transport left")
        equal(w["right"], right, "operation transport right")
        require(left is None or right is None or left != right, "operation transport equation holds")
    elif name == "atoms":
        atom = w["atom"]; source.model.atom_name(atom)
        i = raw_index(source, w["point"])
        equal(w["image"], image[i], "atom transport image")
        left = source.atom_values[atom][i]; right = target.atom_values[atom][image[i]]
        equal(w["left"], left, "atom transport left")
        equal(w["right"], right, "atom transport right")
        require(left is None or right is None or left != right, "atom transport equation holds")
    elif name == "repair":
        i = raw_index(source, w["point"])
        result = source.retraction_outputs[i]
        left = None if result is None else image[result]
        right = target.retraction_outputs[image[i]]
        equal(w["left"], left, "retraction transport left")
        equal(w["right"], right, "retraction transport right")
        require(left is None or right is None or left != right, "retraction transport equation holds")
    elif name == "gestures":
        i = raw_index(source, w["point"])
        command = (w["kind"], w["command"])
        require(i in source.legal_set and command in source.commands, "invalid gesture transport witness")
        left, right = mapped_transaction_pair(source, target, image, i, command)
        equal(w["left"], left, "gesture transport left")
        equal(w["right"], right, "gesture transport right")
        require(left is None or right is None or left != right, "gesture transport equation holds")
    else:
        raise ValueError("unknown ledger check " + name)


def change_status(left, right):
    return "equal" if left == right else ("gain" if right > left else "loss")


def verify_ledger(model, candidates, actual):
    entries = list(ledger_alternatives(model, candidates))
    array(actual, "ledger")
    equal(len(actual), len(entries), "ledger completeness")
    tiers = {"U": 0, "E": 1, "L": 2, "A": 3}
    for eid, (entry, (kind, transform, source, target, expressions)) in enumerate(zip(actual, entries)):
        path = "ledger[" + str(eid) + "]"
        mapping(entry, path)
        equal(entry["id"], eid, path + ".id")
        equal(entry["kind"], kind, path + ".kind")
        equal(entry["transform"], transform, path + ".transform")
        equal(entry["from"], source.id, path + ".from")
        equal(entry["to"], target.id, path + ".to")
        image, values, checks = ledger_semantics(source, target, expressions)
        equal(entry["map"], image, path + ".map")
        flags(entry["checks"], checks, path + ".checks")
        for name, ok in checks.items():
            if not ok: verify_ledger_witness(source, target, image, values, checks, name, entry["checks"][name]["witness"])
        equal(entry["morphism"], all(checks.values()), path + ".morphism")
        law_changes = {}
        for law in model.laws:
            a = source.law_tiers[law["id"]]; b = target.law_tiers[law["id"]]
            law_changes[law["id"]] = {"from": a, "to": b, "status": change_status(tiers[a], tiers[b])}
        equal(entry["law_tiers"], law_changes, path + ".law_tiers")
        equal(sorted(entry["proof_supports"]), sorted(model.proof["targets"]), path + ".proof target names")
        for atom in model.proof["targets"]:
            a = set(source.supports[atom]); b = set(target.supports[atom])
            result = entry["proof_supports"][atom]
            equal(result["equal"], a == b, path + ".proof_supports equality")
            require(family(result["lost"], path + ".lost supports") == a - b, path + " incorrect lost proof supports")
            require(family(result["gained"], path + ".gained supports") == b - a, path + " incorrect gained proof supports")
        ca = source.reader_result["cost"]; cb = target.reader_result["cost"]
        status = "equal" if ca == cb else ("gain" if infinite_order(cb) < infinite_order(ca) else "loss")
        equal(entry["read_cost"], {"from": ca, "to": cb, "status": status}, path + ".read_cost")
        equal(entry["table_free"], {"from": source.table_free, "to": target.table_free,
                                   "status": change_status(source.table_free, target.table_free)}, path + ".table_free")
        interaction_changes = {}
        for name, a in source.interaction_checks.items():
            b = target.interaction_checks[name]
            interaction_changes[name] = {"from": a, "to": b, "status": change_status(a, b)}
        equal(entry["interactive"], interaction_changes, path + ".interactive")


def check(spec, report):
    """Verify every finite mathematical claim; return True or raise ValueError."""
    try:
        no_floats(report)
        model = Specification(spec)
        mapping(report, "report")
        equal(report["version"], 1, "report.version")
        equal(report["name"], spec["name"], "report.name")
        declared = array(report["candidates"], "report.candidates")
        choices = list(candidate_choices(model))
        equal(len(declared), len(choices), "complete candidate enumeration")
        candidates = []
        for cid, (choice, actual) in enumerate(zip(choices, declared)):
            candidate = Candidate(model, cid, choice)
            verify_candidate(candidate, actual)
            candidates.append(candidate)
        verify_optimization(model, candidates, report)
        verify_ledger(model, candidates, report["ledger"])
        return True
    except ValueError:
        raise
    except (KeyError, TypeError, IndexError, ZeroDivisionError, StopIteration, OverflowError, RecursionError) as exc:
        raise ValueError("malformed specification or certificate: " + str(exc)) from exc


def _load(path):
    def rejected_float(value):
        raise ValueError("floating point JSON number is forbidden: " + value)
    with open(path, "r", encoding="utf-8") as stream:
        return json.load(stream, parse_float=rejected_float, parse_constant=rejected_float)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", help="finite unified specification JSON")
    parser.add_argument("certificate", help="synthesis report JSON")
    args = parser.parse_args(argv)
    try:
        check(_load(args.specification), _load(args.certificate))
    except (ValueError, OSError) as exc:
        print("Mathematical verification failed: " + str(exc), file=sys.stderr)
        return 1
    print("Mathematical verification succeeded: every finite alternative and certificate checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
