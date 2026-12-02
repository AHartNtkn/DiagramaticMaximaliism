"""Exact finite synthesis across carrier choice, proof and interaction.

Public API: synthesize(spec) -> JSON-compatible certificate; main() is the CLI.
Every choice is retained, including failed realizations. See SCHEMA.md for the
input language. All point coordinates and costs in certificates are reduced
rational strings. None is the explicit infinity/undefined marker.
"""

from collections import deque
from fractions import Fraction
from itertools import combinations, product
import argparse
import json
import re
import sys


OPS = {"v", "arg", "const", "add", "sub", "mul", "div", "min", "max",
       "neg", "eq", "lt", "le", "and", "or", "not", "if"}
TIERS = {"U": 0, "E": 1, "L": 2, "A": 3}
CARRIER_CHECKS = (
    "nonempty_raw", "raw_defined", "nonempty_legal", "legal_defined",
    "construction_admission", "native_admission", "decode",
    "embedding_defined", "embedding_legal", "quotient_image", "embedding_decode",
    "quotient_task", "quotient_atoms", "quotient_operations",
    "operation_closure", "operations", "atoms")
INTERACTION_CHECKS = (
    "retraction", "normalized_laws", "view_commutation", "observation",
    "cue_warrant", "transactions", "visible_legality", "initial_premises",
    "proof_invariants", "no_leakage", "viewport_fit", "viewport_separation")


class Undefined(ValueError):
    """A well-typed expression has no value at this input."""


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if type(value) is str and re.fullmatch(r"-?[0-9]+(?:/[0-9]+)?", value):
        try:
            return Fraction(value)
        except ZeroDivisionError as exc:
            raise ValueError("zero rational denominator") from exc
    raise ValueError("expected an integer or exact rational string")


def serial(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, tuple):
        return [serial(x) for x in value]
    if isinstance(value, list):
        return [serial(x) for x in value]
    if isinstance(value, dict):
        return {k: serial(v) for k, v in value.items()}
    return value


def frozen(value):
    """JSON equality with Boolean, integer and string labels kept distinct."""
    if value is None:
        return ("null",)
    if type(value) is bool:
        return ("bool", value)
    if type(value) is int:
        return ("int", value)
    if isinstance(value, Fraction):
        return ("rational", value.numerator, value.denominator)
    if type(value) is str:
        return ("str", value)
    if isinstance(value, (list, tuple)):
        return ("list", tuple(frozen(x) for x in value))
    if isinstance(value, dict):
        return ("dict", tuple(sorted((k, frozen(v)) for k, v in value.items())))
    raise ValueError("non-JSON value or floating point value")


def no_floats(value):
    frozen(value)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def integer(value, minimum=0):
    need(type(value) is int and value >= minimum, "invalid integer bound/index")
    return value


def keys(value, required, optional=()):
    need(isinstance(value, dict), "expected a record")
    need(set(required) <= set(value), "missing fields: " + str(set(required) - set(value)))
    need(set(value) <= set(required) | set(optional),
         "unsupported fields: " + str(set(value) - set(required) - set(optional)))


def identifiers(records, label):
    ids = [r.get("id") if isinstance(r, dict) else None for r in records]
    need(all(type(x) is str and x for x in ids), label + " identifiers must be nonempty strings")
    need(len(set(ids)) == len(ids), "duplicate " + label + " identifier")
    return ids


def expr_type(expr):
    need(isinstance(expr, list) and expr and type(expr[0]) is str,
         "expression must be a nonempty opcode list")
    op = expr[0]
    need(op in OPS, "unsupported expression opcode: " + op)
    if op == "v":
        need(len(expr) == 2, "v arity")
        integer(expr[1])
        return "number"
    if op == "arg":
        need(len(expr) == 3, "arg arity")
        integer(expr[1]); integer(expr[2])
        return "number"
    if op == "const":
        need(len(expr) == 2, "const arity")
        if type(expr[1]) is bool:
            return "bool"
        rational(expr[1])
        return "number"
    count = 3 if op == "if" else 1 if op in {"neg", "not"} else 2
    need(len(expr) == count + 1, "wrong expression arity: " + op)
    types = [expr_type(x) for x in expr[1:]]
    if op == "if":
        need(types[0] == "bool", "if requires a Boolean condition")
        return types[1] if types[1] == types[2] else "scalar"
    if op in {"and", "or", "not"}:
        need(all(t == "bool" for t in types), "Boolean operands required")
        return "bool"
    if op == "eq":
        return "bool"
    need(all(t == "number" for t in types), "rational operands required")
    return "bool" if op in {"lt", "le"} else "number"


def vec_type(exprs, length=None):
    need(isinstance(exprs, list), "vector expression must be a list")
    if length is not None:
        need(len(exprs) == length, "wrong vector dimension")
    need(all(expr_type(x) == "number" for x in exprs), "rational vector required")


def eval_expr(expr, point=(), args=()):
    op = expr[0]
    if op == "v":
        if expr[1] >= len(point):
            raise Undefined("coordinate outside vector")
        return point[expr[1]]
    if op == "arg":
        if expr[1] >= len(args) or expr[2] >= len(args[expr[1]]):
            raise Undefined("argument coordinate outside vector")
        return args[expr[1]][expr[2]]
    if op == "const":
        return expr[1] if type(expr[1]) is bool else rational(expr[1])
    if op == "if":
        return eval_expr(expr[2] if eval_expr(expr[1], point, args) else expr[3], point, args)
    vals = [eval_expr(e, point, args) for e in expr[1:]]
    if op == "add": return vals[0] + vals[1]
    if op == "sub": return vals[0] - vals[1]
    if op == "mul": return vals[0] * vals[1]
    if op == "div":
        if vals[1] == 0:
            raise Undefined("division by zero")
        return vals[0] / vals[1]
    if op == "min": return min(vals)
    if op == "max": return max(vals)
    if op == "neg": return -vals[0]
    if op == "eq": return frozen(vals[0]) == frozen(vals[1])
    if op == "lt": return vals[0] < vals[1]
    if op == "le": return vals[0] <= vals[1]
    if op == "and": return vals[0] and vals[1]
    if op == "or": return vals[0] or vals[1]
    if op == "not": return not vals[0]
    raise ValueError("unknown expression")


def evaluate(expr, point=(), args=()):
    try:
        return eval_expr(expr, point, args)
    except Undefined:
        return None


def vector(exprs, point=(), args=()):
    try:
        return tuple(eval_expr(e, point, args) for e in exprs)
    except Undefined:
        return None


def admitted(expr, grammar, max_nodes):
    def walk(e):
        if e[0] not in grammar:
            return False, 1
        children = () if e[0] in {"v", "arg", "const"} else e[1:]
        parts = [walk(c) for c in children]
        return all(a for a, _ in parts), 1 + sum(n for _, n in parts)
    ok, size = walk(expr)
    return ok and size <= max_nodes


def checks(names):
    return {name: {"ok": True, "witness": None} for name in names}


def fail(records, name, witness):
    if records[name]["ok"]:
        records[name] = {"ok": False, "witness": serial(witness)}


def first_failure(records):
    return next((v["witness"] for v in records.values() if not v["ok"]), None)


def term_type(term, variables, operations):
    need(isinstance(term, list) and term, "invalid equation term")
    if term[0] == "x":
        need(len(term) == 2, "variable term arity")
        need(integer(term[1]) < variables, "equation variable index")
    elif term[0] == "op":
        need(len(term) >= 2 and term[1] in operations, "unknown equation operation")
        need(len(term) == operations[term[1]]["arity"] + 2, "operation term arity")
        for arg in term[2:]:
            term_type(arg, variables, operations)
    else:
        raise ValueError("unknown equation term opcode")


def source_operation(operation, args, size):
    i = 0
    for a in args:
        i = i * size + a
    return operation["table"][i]


def source_term(term, assignment, operations, size):
    if term[0] == "x":
        return assignment[term[1]]
    args = [source_term(t, assignment, operations, size) for t in term[2:]]
    return source_operation(operations[term[1]], args, size)


def validate(spec):
    no_floats(spec)
    keys(spec, ("version", "name", "grammar", "subject", "laws", "proof", "reader",
                "interaction", "requirements", "media"), ("transforms",))
    need(type(spec["version"]) is int and spec["version"] == 1, "unsupported version")
    need(type(spec["name"]) is str, "name must be informational text")
    for field in ("laws", "media", "transforms"):
        if field in spec: need(isinstance(spec[field], list), field + " must be a list")
    g = spec["grammar"]
    keys(g, ("native_ops", "construction_ops", "max_nodes"))
    integer(g["max_nodes"], 1)
    for k in ("native_ops", "construction_ops"):
        need(isinstance(g[k], list) and all(x in OPS for x in g[k]), "unsupported grammar opcode")
        need(len(set(g[k])) == len(g[k]), "duplicate grammar opcode")
    s = spec["subject"]
    keys(s, ("states", "task", "atoms", "operations"))
    need(isinstance(s["states"], list) and s["states"], "empty subject")
    identifiers(s["states"], "state")
    vals = []
    for state in s["states"]:
        keys(state, ("id", "values"))
        need(isinstance(state["values"], list) and state["values"], "empty state value vector")
        vals.append(tuple(rational(x) for x in state["values"]))
    need(len(set(vals)) == len(vals) and len({len(v) for v in vals}) == 1,
         "source vectors must be distinct with equal dimensions")
    n = len(vals)
    need(isinstance(s["task"], list) and len(s["task"]) == n, "task table length")
    need(isinstance(s["atoms"], dict) and all(type(k) is str and k for k in s["atoms"]), "atom map")
    for row in s["atoms"].values():
        need(isinstance(row, list) and len(row) == n and all(type(v) is bool for v in row), "atom table")
    need(isinstance(s["operations"], list), "operations must be a list")
    identifiers(s["operations"], "operation")
    operations = {o["id"]: o for o in s["operations"]}
    for o in operations.values():
        keys(o, ("id", "arity", "table"))
        integer(o["arity"])
        need(isinstance(o["table"], list) and len(o["table"]) == n ** o["arity"], "operation table length")
        need(all(type(i) is int and 0 <= i < n for i in o["table"]), "operation result index")
    identifiers(spec["laws"], "law")
    for law in spec["laws"]:
        if law.get("kind") == "predicate":
            keys(law, ("id", "kind", "atom"))
            need(law["atom"] in s["atoms"], "unknown law atom")
            need(all(s["atoms"][law["atom"]]), "declared predicate law is false in source")
        elif law.get("kind") == "equation":
            keys(law, ("id", "kind", "variables", "left", "right"))
            integer(law["variables"])
            term_type(law["left"], law["variables"], operations)
            term_type(law["right"], law["variables"], operations)
            for a in product(range(n), repeat=law["variables"]):
                need(source_term(law["left"], a, operations, n) == source_term(law["right"], a, operations, n),
                     "declared equation law is false in source")
        else:
            raise ValueError("unknown law kind")
    p = spec["proof"]
    keys(p, ("premises", "targets", "axioms"))
    need(isinstance(p["axioms"], list), "axioms must be a list")
    for field in ("premises", "targets"):
        need(isinstance(p[field], list) and (field == "premises" or len(set(p[field])) == len(p[field]))
             and all(a in s["atoms"] for a in p[field]), "invalid proof atom list")
    identifiers(p["axioms"], "axiom")
    for a in p["axioms"]:
        keys(a, ("id", "body", "head"))
        need(isinstance(a["body"], list) and all(x in s["atoms"] for x in a["body"])
             and a["head"] in s["atoms"], "unknown Horn atom")
    reader = spec["reader"]
    keys(reader, ("switch_cost",), ("switches", "modalities", "coupling_cost"))
    for field in ("switches", "modalities"):
        if field in reader: need(isinstance(reader[field], list), field + " must be a list")
    need(rational(reader["switch_cost"]) >= 0, "negative switching cost")
    need(rational(reader.get("coupling_cost", 0)) >= 0, "negative coupling cost")
    for sw in reader.get("switches", []):
        keys(sw, ("from", "to", "cost"))
        need(type(sw["from"]) is str and type(sw["to"]) is str and rational(sw["cost"]) >= 0,
             "invalid switching override")
    need(len({(x["from"], x["to"]) for x in reader.get("switches", [])}) == len(reader.get("switches", [])),
         "duplicate switching override")
    modalities = reader.get("modalities", [])
    identifiers(modalities, "modality")
    for mod in modalities:
        keys(mod, ("id", "task", "queries"))
        need(isinstance(mod["task"], list) and len(mod["task"]) == n, "modality task length")
        need(isinstance(mod["queries"], list) and all(type(q) is str for q in mod["queries"]), "modality query list")
    inter = spec["interaction"]
    keys(inter, ("gestures", "coupled_gestures", "viewport"), ("initial", "invariants", "authorized"))
    for field in ("gestures", "coupled_gestures", "initial", "invariants"):
        if field in inter: need(isinstance(inter[field], list), field + " must be a list")
    need(all(type(i) is int and 0 <= i < n for i in inter.get("initial", list(range(n)))), "initial source index")
    need(all(a in s["atoms"] for a in inter.get("invariants", [])), "unknown invariant")
    authorized = inter.get("authorized", "state")
    need(authorized in ("state", "task") if isinstance(authorized, str) else
         isinstance(authorized, list) and all(a in s["atoms"] for a in authorized), "authorized signature")
    commands = inter["gestures"] + inter["coupled_gestures"]
    identifiers(commands, "command")
    for command in commands:
        keys(command, ("id", "steps", "visible"))
        need(isinstance(command["steps"], list), "transaction step list")
        for step in command["steps"]:
            vec_type(step)
        need(isinstance(command["visible"], list) and len(set(command["visible"])) == len(command["visible"])
             and all(type(i) is int and 0 <= i < len(command["steps"]) for i in command["visible"]),
             "visible step index")
    viewport = inter["viewport"]
    keys(viewport, ("bins", "observe", "require_task_separation"))
    integer(viewport["bins"], 1)
    need(type(viewport["observe"]) is bool and type(viewport["require_task_separation"]) is bool,
         "viewport flags must be Boolean")
    req = spec["requirements"]
    keys(req, ("law_tiers", "table_free", "proof", "interaction"),
         ("max_support", "max_read_cost", "min_margin", "min_epistemic"))
    need(isinstance(req["law_tiers"], dict) and set(req["law_tiers"]) <= {l["id"] for l in spec["laws"]}
         and all(t in TIERS for t in req["law_tiers"].values()), "invalid law requirement")
    need(all(type(req[k]) is bool for k in ("table_free", "proof", "interaction")), "requirement flags")
    if "max_support" in req: integer(req["max_support"])
    if "max_read_cost" in req: need(rational(req["max_read_cost"]) >= 0, "negative budget")
    if "min_margin" in req: rational(req["min_margin"])
    if "min_epistemic" in req:
        need(isinstance(req["min_epistemic"], list) and len(req["min_epistemic"]) == 4, "four epistemic bounds required")
        for bound in req["min_epistemic"]: integer(bound)
    need(isinstance(spec["media"], list) and spec["media"], "nonempty medium catalogue required")
    medium_ids = identifiers(spec["media"], "medium")
    for medium in spec["media"]:
        keys(medium, ("id", "axes", "raw", "legal", "decode", "embedding_choices", "operations", "atoms",
                      "queries", "charts", "retractions", "views", "cues"), ("quotient",))
        for field in ("queries", "charts", "retractions", "views", "cues", "quotient"):
            if field in medium: need(isinstance(medium[field], list), field + " must be a list")
        need(isinstance(medium["axes"], list) and medium["axes"], "positive ambient dimension required")
        d = len(medium["axes"])
        for axis in medium["axes"]:
            need(isinstance(axis, list) and axis, "empty coordinate axis")
            a = [rational(x) for x in axis]
            need(len(set(a)) == len(a), "duplicate coordinate")
        need(expr_type(medium["raw"]) == expr_type(medium["legal"]) == "bool", "raw/legal predicates must be Boolean")
        vec_type(medium["decode"], len(vals[0]))
        need(isinstance(medium["embedding_choices"], list) and len(medium["embedding_choices"]) == d,
             "embedding coordinate choice count")
        for choices_ in medium["embedding_choices"]:
            need(isinstance(choices_, list) and choices_, "empty embedding choice")
            for expr in choices_: need(expr_type(expr) == "number", "embedding coordinate type")
        need(isinstance(medium["atoms"], dict) and set(medium["atoms"]) == set(s["atoms"]), "medium atom map must match source")
        for expr in medium["atoms"].values(): need(expr_type(expr) == "bool", "atom expression type")
        need(isinstance(medium["operations"], dict) and set(medium["operations"]) == set(operations), "medium operation map must match source")
        for exprs in medium["operations"].values(): vec_type(exprs, d)
        need(len(medium.get("quotient", range(n))) == n, "quotient length")
        need(medium["charts"] and medium["retractions"], "chart and retraction catalogues cannot be empty")
        identifiers(medium["charts"], "chart")
        for chart in medium["charts"]:
            keys(chart, ("id", "matrix", "offset"))
            need(len(chart["matrix"]) == d and all(len(row) == d for row in chart["matrix"])
                 and len(chart["offset"]) == d, "affine chart shape")
            for x in chart["offset"] + sum(chart["matrix"], []): rational(x)
        identifiers(medium["retractions"], "retraction")
        for repair in medium["retractions"]:
            need(("exprs" in repair) != ("table" in repair), "retraction needs exactly one implementation")
            keys(repair, ("id", "exprs") if "exprs" in repair else ("id", "table"))
            if "exprs" in repair: vec_type(repair["exprs"], d)
            else: need(isinstance(repair["table"], list) and all(type(i) is int and i >= 0 for i in repair["table"]), "retraction table indices")
        view_ids = identifiers(medium["views"], "view")
        need(not ({"@start", "@global"} & set(view_ids)), "reserved view identifier")
        all_queries = list(medium["queries"])
        for view in medium["views"]:
            keys(view, ("id", "base", "visible", "enrichments"))
            need(type(view["visible"]) is bool and isinstance(view["base"], list), "view declaration")
            for expr in view["base"]: expr_type(expr)
            need(isinstance(view["enrichments"], list) and view["enrichments"], "empty or malformed view enrichment catalogue")
            identifiers(view["enrichments"], "enrichment")
            for enrichment in view["enrichments"]:
                keys(enrichment, ("id", "extra", "queries"))
                need(isinstance(enrichment["extra"], list) and isinstance(enrichment["queries"], list),
                     "enrichment coordinates and queries must be lists")
                for expr in enrichment["extra"]: expr_type(expr)
                all_queries += enrichment["queries"]
        for query in all_queries:
            keys(query, ("id", "exprs", "cost", "view", "source"))
            need(type(query["id"]) is str and query["id"], "query identifier")
            need(query["view"] in ["@global"] + view_ids, "unknown query view")
            need(query["source"] in {"raw", "display"}, "unknown query source")
            need(rational(query["cost"]) >= 0, "query cost must be nonnegative")
            need(isinstance(query["exprs"], list), "query expression list")
            for expr in query["exprs"]: expr_type(expr)
        for enrichments in product(*(v["enrichments"] for v in medium["views"])):
            chosen = medium["queries"] + [q for e in enrichments for q in e["queries"]]
            identifiers(chosen, "simultaneously selected query")
        contexts = {"@start", "@global", *view_ids}
        need(all(x["from"] in contexts and x["to"] in contexts for x in reader.get("switches", [])),
             "switching context absent from medium")
        identifiers(medium["cues"], "cue")
        for cue in medium["cues"]:
            keys(cue, ("id", "atom", "variants"))
            need(cue["atom"] in s["atoms"] and isinstance(cue["variants"], list) and cue["variants"], "cue atom/variants")
            identifiers(cue["variants"], "cue variant")
            for variant in cue["variants"]:
                keys(variant, ("id", "expr"))
                need(expr_type(variant["expr"]) == "bool", "cue expression type")
    transforms = spec.get("transforms", [])
    identifiers(transforms, "transform")
    dimensions = {m["id"]: len(m["axes"]) for m in spec["media"]}
    for tr in transforms:
        keys(tr, ("id", "from", "to", "exprs"))
        need(tr["from"] in medium_ids and tr["to"] in medium_ids, "unknown transform medium")
        vec_type(tr["exprs"], dimensions[tr["to"]])
    return vals, operations


def partition(signatures, domain):
    groups = {}
    for i in domain:
        groups.setdefault(frozen(signatures[i]), []).append(i)
    return list(groups.values())


def rank_partition(blocks):
    return {x: i for i, block in enumerate(blocks) for x in block}


def value_key(value):
    return (value is None, Fraction(0) if value is None else rational(value))


def at_most(a, b):
    return b is None or (a is not None and rational(a) <= rational(b))


def better_status(old, new, lower=False):
    if old == new:
        return "equal"
    if lower:
        return "gain" if at_most(new, old) else "loss"
    return "gain" if new > old else "loss"


class Model:
    """One fully specified member of the finite Cartesian design space."""

    def __init__(self, spec, source_values, operations, choice, identifier):
        self.spec, self.source_values, self.operations = spec, source_values, operations
        self.choice = choice
        self.medium = medium = spec["media"][choice["medium"]]
        self.d = len(medium["axes"])
        self.n = len(source_values)
        self.checks = cs = checks(CARRIER_CHECKS)
        self.raw = []
        for p in product(*(sorted(rational(x) for x in axis) for axis in medium["axes"])):
            b = evaluate(medium["raw"], p)
            if b is None:
                fail(cs, "raw_defined", {"grid": p, "error": "undefined raw predicate"})
            elif b:
                self.raw.append(p)
        self.index = {p: i for i, p in enumerate(self.raw)}
        self.legal = []
        for i, p in enumerate(self.raw):
            b = evaluate(medium["legal"], p)
            if b is None:
                fail(cs, "legal_defined", {"point": i, "error": "undefined legal predicate"})
            elif b:
                self.legal.append(i)
        self.legal_set = set(self.legal)
        if not self.raw: fail(cs, "nonempty_raw", {"reason": "empty"})
        if not self.legal: fail(cs, "nonempty_legal", {"reason": "empty"})
        grammar = spec["grammar"]
        self.embed_exprs = [choices_[j] for choices_, j in zip(medium["embedding_choices"], choice["embedding"])]
        for j, expr in enumerate(self.embed_exprs):
            if not admitted(expr, grammar["construction_ops"], grammar["max_nodes"]):
                fail(cs, "construction_admission", {"path": "embedding:" + str(j)})
        native_exprs = [("raw", medium["raw"]), ("legal", medium["legal"])]
        native_exprs += [("decode:" + str(j), e) for j, e in enumerate(medium["decode"])]
        native_exprs += [("atom:" + a, e) for a, e in medium["atoms"].items()]
        native_exprs += [("operation:" + a + ":" + str(j), e)
                        for a, es in medium["operations"].items() for j, e in enumerate(es)]
        for path, expr in native_exprs:
            if not admitted(expr, grammar["native_ops"], grammar["max_nodes"]):
                fail(cs, "native_admission", {"path": path})
        source_index = {v: i for i, v in enumerate(source_values)}
        decoded_vectors = [vector(medium["decode"], p) for p in self.raw]
        self.decode = [source_index.get(p) for p in decoded_vectors]
        for i in self.legal:
            if self.decode[i] is None:
                fail(cs, "decode", {"point": i, "value": decoded_vectors[i]})
        self.embedded = [vector(self.embed_exprs, p) for p in source_values]
        self.images = [self.index.get(p) for p in self.embedded]
        for a, p in enumerate(self.embedded):
            if p is None:
                fail(cs, "embedding_defined", {"source": a})
                fail(cs, "quotient_image", {"left": a, "right": a})
            if self.images[a] not in self.legal_set:
                fail(cs, "embedding_legal", {"source": a, "value": p})
        self.quotient = [frozen(x) for x in medium.get("quotient", list(range(self.n)))]
        subject = spec["subject"]
        for a in range(self.n):
            im = self.images[a]
            dec = self.decode[im] if im is not None else None
            if dec is None or self.quotient[a] != self.quotient[dec]:
                fail(cs, "embedding_decode", {"source": a, "decoded": dec})
            for b in range(a + 1, self.n):
                same_class = self.quotient[a] == self.quotient[b]
                if self.embedded[a] is None or self.embedded[b] is None or ((self.embedded[a] == self.embedded[b]) != same_class):
                    fail(cs, "quotient_image", {"left": a, "right": b})
                if same_class:
                    if frozen(subject["task"][a]) != frozen(subject["task"][b]):
                        fail(cs, "quotient_task", {"left": a, "right": b})
                    for atom, row in subject["atoms"].items():
                        if row[a] != row[b]:
                            fail(cs, "quotient_atoms", {"atom": atom, "left": a, "right": b})
        for name, op in operations.items():
            seen = {}
            for args in product(range(self.n), repeat=op["arity"]):
                out = source_operation(op, args, self.n)
                signature = tuple(self.quotient[a] for a in args)
                if signature in seen and self.quotient[out] != self.quotient[seen[signature][1]]:
                    fail(cs, "quotient_operations", {"operation": name, "left": seen[signature][0], "right": args})
                else:
                    seen[signature] = (args, out)
        self.op_tables = {}
        for name, op in operations.items():
            table = {}
            for args in product(range(len(self.raw)), repeat=op["arity"]):
                p = vector(medium["operations"][name], (), tuple(self.raw[i] for i in args))
                out = self.index.get(p)
                table[args] = out
                if out is None:
                    fail(cs, "operation_closure", {"operation": name, "arguments": args, "value": p})
            self.op_tables[name] = table
            for args in product(range(self.n), repeat=op["arity"]):
                expected = self.images[source_operation(op, args, self.n)]
                encoded = tuple(self.images[i] for i in args)
                actual = table.get(encoded)
                if expected is None or actual is None or actual != expected:
                    fail(cs, "operations", {"operation": name, "arguments": args, "expected": expected, "actual": actual})
        self.atom_values = {a: [evaluate(expr, p) for p in self.raw] for a, expr in medium["atoms"].items()}
        for atom, row in self.atom_values.items():
            for i in self.legal:
                expected = subject["atoms"][atom][self.decode[i]] if self.decode[i] is not None else None
                if row[i] is None or expected is None or row[i] != expected:
                    fail(cs, "atoms", {"atom": atom, "point": i, "actual": row[i], "expected": expected})
        self.repair_decl = repair = medium["retractions"][choice["retraction"]]
        self.repair_native = "exprs" in repair and all(admitted(e, grammar["native_ops"], grammar["max_nodes"]) for e in repair["exprs"])
        if "table" in repair:
            need(len(repair["table"]) == len(self.raw) and all(i < len(self.raw) for i in repair["table"]),
                 "retraction table must index every raw point exactly once")
            self.repair_points = [self.raw[i] for i in repair["table"]]
            self.repair = list(repair["table"])
        else:
            self.repair_points = [vector(repair["exprs"], p) for p in self.raw]
            self.repair = [self.index.get(p) for p in self.repair_points]
        rc = checks(("total", "fixes"))
        for i, target in enumerate(self.repair):
            if target not in self.legal_set:
                fail(rc, "total", {"point": i, "target": target})
        for i in self.legal:
            if self.repair[i] != i:
                fail(rc, "fixes", {"point": i, "target": self.repair[i]})
        self.repair_report = {"native": self.repair_native, "valid": all(c["ok"] for c in rc.values()),
                              "outputs": self.repair, "checks": rc}
        self.chart = medium["charts"][choice["chart"]]
        matrix = [[rational(v) for v in row] for row in self.chart["matrix"]]
        offset = [rational(v) for v in self.chart["offset"]]
        self.display = [tuple(sum((a * x for a, x in zip(row, p)), Fraction(0)) + b
                              for row, b in zip(matrix, offset)) for p in self.raw]
        self.enrichments = [v["enrichments"][j] for v, j in zip(medium["views"], choice["views"])]
        self.view_values = {}
        self.base_view_values = {}
        for v, e in zip(medium["views"], self.enrichments):
            self.base_view_values[v["id"]] = [vector(v["base"], p) for p in self.raw]
            self.view_values[v["id"]] = [vector(v["base"] + e["extra"], p) for p in self.raw]
        self.queries = medium["queries"] + [q for e in self.enrichments for q in e["queries"]]
        self.report = {
            "id": identifier, "medium": medium["id"], "choice": choice, "dimension": self.d,
            "raw": serial(self.raw), "legal": self.legal, "images": self.images, "decode": self.decode,
            "carrier": {"valid": all(c["ok"] for c in cs.values()), "checks": cs},
            "retraction": self.repair_report,
        }
        law_checks, law_tiers = {}, {}
        for law in spec["laws"]:
            raw_ok, raw_bad = self.law(law, False)
            legal_ok, legal_bad = self.law(law, True)
            law_checks[law["id"]] = {"raw": raw_ok, "legal": legal_ok,
                                      "raw_witness": raw_bad, "legal_witness": legal_bad}
            if self.raw and self.legal and raw_ok and cs["native_admission"]["ok"] and cs["operation_closure"]["ok"]:
                tier = "A"
            elif self.legal and legal_ok and self.repair_report["valid"]:
                tier = "L" if self.repair_native and cs["native_admission"]["ok"] else "E"
            else:
                tier = "U"
            law_tiers[law["id"]] = tier
        self.report.update(law_checks=law_checks, law_tiers=law_tiers,
                           table_free=cs["construction_admission"]["ok"] and cs["native_admission"]["ok"] and self.repair_native)
        self.report["proof"] = self.proofs()
        self.report["reader"] = self.reader(self.queries, self.view_values)
        self.report["base_reader"] = self.reader(medium["queries"], self.base_view_values)
        self.report["modalities"] = self.modalities()
        self.report["interaction"] = self.interaction()
        self.report["requirements"] = self.requirements()
        self.report["feasible"] = all(self.report["requirements"].values())

    def term(self, term, assignment, normalized):
        if term[0] == "x":
            return assignment[term[1]]
        args = tuple(self.term(t, assignment, normalized) for t in term[2:])
        if None in args:
            return None
        result = self.op_tables[term[1]].get(args)
        return self.repair[result] if normalized and result is not None else result

    def law(self, law, normalized):
        domain = self.legal if normalized else range(len(self.raw))
        if not domain:
            return False, {"reason": "empty"}
        if law["kind"] == "predicate":
            for i in domain:
                value = self.atom_values[law["atom"]][i]
                if value is not True:
                    return False, {"point": i, "value": value}
        else:
            for assignment in product(domain, repeat=law["variables"]):
                left = self.term(law["left"], assignment, normalized)
                right = self.term(law["right"], assignment, normalized)
                if left is None or right is None or left != right:
                    return False, {"assignment": list(assignment), "left": left, "right": right}
        return True, None

    def proofs(self):
        policy = self.spec["proof"]
        axioms, axiom_checks = [], []
        for rule in policy["axioms"]:
            witness = None
            for i in range(len(self.raw)):
                body = [self.atom_values[a][i] for a in rule["body"]]
                head = self.atom_values[rule["head"]][i]
                if any(b is None for b in body) or head is None or (all(body) and not head):
                    witness = {"point": i, "body": body, "head": head}
                    break
            enabled = witness is None
            axiom_checks.append({"id": rule["id"], "enabled": enabled, "witness": witness})
            if enabled:
                axioms.append(rule)

        def closure(selected):
            depths = {a: 0 for a in policy["premises"]}
            derivations = {a: None for a in policy["premises"]}
            changed = True
            while changed:
                changed = False
                for rule in selected:
                    if all(a in depths for a in rule["body"]):
                        depth = 1 + max((depths[a] for a in rule["body"]), default=0)
                        if rule["head"] not in depths or depth < depths[rule["head"]]:
                            depths[rule["head"]] = depth
                            derivations[rule["head"]] = rule
                            changed = True
            return depths, derivations

        def dag(target, depths, derivations):
            nodes, references, used = [], {}, set()
            def visit(atom):
                if atom in references:
                    return references[atom]
                rule = derivations[atom]
                args = [] if rule is None else [visit(a) for a in rule["body"]]
                index = len(nodes)
                nodes.append({"atom": atom, "axiom": None if rule is None else rule["id"], "args": args})
                references[atom] = index
                if rule is not None:
                    used.add(rule["id"])
                return index
            out = visit(target)
            return {"support": [r["id"] for r in policy["axioms"] if r["id"] in used],
                    "nodes": nodes, "output": out, "depth": depths[target]}

        by_target = {a: [] for a in policy["targets"]}
        for size in range(len(axioms) + 1):
            for indices in combinations(range(len(axioms)), size):
                selected = [axioms[j] for j in indices]
                support = frozenset(r["id"] for r in selected)
                relevant = [a for a, proofs in by_target.items()
                            if not any(frozenset(d["support"]) <= support for d in proofs)]
                if not relevant:
                    continue
                depths, derivations = closure(selected)
                for target in relevant:
                    if target in depths:
                        by_target[target].append(dag(target, depths, derivations))
        all_depths, all_derivations = closure(axioms)
        targets = {}
        for target, derivations in by_target.items():
            targets[target] = {
                "supports": [d["support"] for d in derivations], "derivations": derivations,
                "min_size": min((len(d["support"]) for d in derivations), default=None),
                "min_depth": all_depths.get(target),
                "depth_derivation": dag(target, all_depths, all_derivations) if target in all_depths else None,
            }
        return {"nonvacuous": any(all(self.atom_values[a][i] is True for a in policy["premises"])
                                  for i in self.legal),
                "enabled_axioms": [r["id"] for r in axioms], "axiom_checks": axiom_checks, "targets": targets}

    def reader(self, queries, views):
        contexts = ["@start", "@global"] + [v["id"] for v in self.medium["views"]]
        context_index = {v: i for i, v in enumerate(contexts)}
        default = rational(self.spec["reader"]["switch_cost"])
        dist = [[Fraction(0) if i == j else default for j in range(len(contexts))] for i in range(len(contexts))]
        for sw in self.spec["reader"].get("switches", []):
            dist[context_index[sw["from"]]][context_index[sw["to"]]] = rational(sw["cost"])
        for i in range(len(contexts)):
            dist[i][i] = Fraction(0)
        for k in range(len(contexts)):
            for i in range(len(contexts)):
                for j in range(len(contexts)):
                    dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
        query_records = []
        query_values = []
        for q in queries:
            values = [vector(q["exprs"], self.raw[i] if q["source"] == "raw" else self.display[i]) for i in self.legal]
            witness = None
            for pos, i in enumerate(self.legal):
                if values[pos] is None:
                    witness = {"reason": "undefined", "point": i}
                    break
                if q["view"] != "@global" and views[q["view"]][i] is None:
                    witness = {"reason": "undefined_view", "point": i}
                    break
            if witness is None and q["view"] != "@global":
                for a in range(len(self.legal)):
                    for b in range(a + 1, len(self.legal)):
                        if (frozen(views[q["view"]][self.legal[a]]) == frozen(views[q["view"]][self.legal[b]])
                                and frozen(values[a]) != frozen(values[b])):
                            witness = {"reason": "not_measurable", "left": self.legal[a], "right": self.legal[b]}
                            break
                    if witness is not None: break
            query_records.append({"id": q["id"], "view": q["view"], "source": q["source"],
                                  "cost": str(rational(q["cost"])), "answers": serial(values),
                                  "available": witness is None, "witness": witness})
            query_values.append(values)
        result = {"contexts": contexts, "switches": serial(dist), "queries": query_records,
                  "cost": None, "table": [], "tree": None}
        if not self.legal or any(self.decode[i] is None for i in self.legal):
            return result
        tasks = [self.spec["subject"]["task"][self.decode[i]] for i in self.legal]
        memo, rows = {}, {}
        def fibers(mask, values):
            groups = {}
            for i, value in enumerate(values):
                if mask & (1 << i):
                    key = frozen(value)
                    if key not in groups: groups[key] = [value, 0]
                    groups[key][1] |= 1 << i
            return [{"answer": serial(v), "mask": m} for v, m in groups.values()]
        def solve(mask, context):
            if (mask, context) in memo:
                return memo[mask, context]
            indices = [i for i in range(len(tasks)) if mask & (1 << i)]
            alternatives, selected = [], None
            if all(frozen(tasks[i]) == frozen(tasks[indices[0]]) for i in indices):
                best = Fraction(0)
            else:
                best = None
                for qi, q in enumerate(queries):
                    if not query_records[qi]["available"]: continue
                    fs = fibers(mask, query_values[qi])
                    if len(fs) < 2: continue
                    w = context_index[q["view"]]
                    remaining = [solve(f["mask"], w) for f in fs]
                    cost = None if any(x is None for x in remaining) else (
                        dist[context][w] + rational(q["cost"]) + max(remaining))
                    alternatives.append({"query": q["id"], "fibres": fs,
                                         "value": None if cost is None else str(cost)})
                    if cost is not None and (best is None or cost < best):
                        best, selected = cost, q["id"]
            memo[mask, context] = best
            rows[mask, context] = {"mask": mask, "context": contexts[context],
                                   "value": None if best is None else str(best),
                                   "alternatives": alternatives, "selected": selected}
            return best
        root = (1 << len(self.legal)) - 1
        for mask in range(1, root + 1):
            for context in range(len(contexts)):
                solve(mask, context)
        def tree(mask, context):
            row = rows[mask, context]
            if row["selected"] is None:
                i = next(i for i in range(len(tasks)) if mask & (1 << i))
                return {"mask": mask, "context": contexts[context], "query": None, "answer": tasks[i]}
            q = next(q for q in queries if q["id"] == row["selected"])
            alt = next(a for a in row["alternatives"] if a["query"] == row["selected"])
            return {"mask": mask, "context": contexts[context], "query": q["id"],
                    "branches": [{"answer": f["answer"], "tree": tree(f["mask"], context_index[q["view"]])}
                                 for f in alt["fibres"]]}
        val = memo[root, 0]
        result["cost"] = None if val is None else str(val + rational(self.spec["reader"].get("coupling_cost", 0)))
        result["table"] = [rows[mask, context] for mask in range(1, root + 1) for context in range(len(contexts))]
        result["tree"] = None if val is None else tree(root, 0)
        return result

    def modalities(self):
        query = {q["id"]: q for q in self.report["reader"]["queries"]}
        out = []
        for mod in self.spec["reader"].get("modalities", []):
            witness = None
            if not self.legal:
                witness = {"reason": "empty_legal"}
            for i in self.legal:
                if self.decode[i] is None and witness is None:
                    witness = {"reason": "invalid_decoding", "point": i}
            for q in mod["queries"]:
                if (q not in query or not query[q]["available"]) and witness is None:
                    witness = {"reason": "query_unavailable", "query": q}
            if witness is None:
                positions = {p: k for k, p in enumerate(self.legal)}
                for a, image in enumerate(self.images):
                    if image not in positions:
                        witness = {"reason": "invalid_embedding", "source": a}
                        break
                if witness is None:
                    for a in range(self.n):
                        for b in range(a + 1, self.n):
                            same = all(query[q]["answers"][positions[self.images[a]]] ==
                                       query[q]["answers"][positions[self.images[b]]] for q in mod["queries"])
                            if same and frozen(mod["task"][a]) != frozen(mod["task"][b]):
                                witness = {"source_left": a, "source_right": b}
                                break
                        if witness is not None: break
            if witness is None:
                for a in range(len(self.legal)):
                    for b in range(a + 1, len(self.legal)):
                        same = all(query[q]["answers"][a] == query[q]["answers"][b] for q in mod["queries"])
                        if same and frozen(mod["task"][self.decode[self.legal[a]]]) != frozen(mod["task"][self.decode[self.legal[b]]]):
                            witness = {"left": self.legal[a], "right": self.legal[b]}
                            break
                    if witness is not None: break
            out.append({"id": mod["id"], "ok": witness is None, "witness": witness})
        return out

    def interaction(self):
        contract = self.spec["interaction"]
        cs = checks(INTERACTION_CHECKS)
        if not self.repair_report["valid"]:
            fail(cs, "retraction", first_failure(self.repair_report["checks"]))
        for law, value in self.report["law_checks"].items():
            if not value["legal"]:
                fail(cs, "normalized_laws", {"law": law, "witness": value["legal_witness"]})
        view_records = []
        for view in self.medium["views"]:
            values = self.view_values[view["id"]]
            witness, local_repair = None, []
            for i, value in enumerate(values):
                if value is None:
                    witness = {"reason": "undefined", "point": i}
                    break
            if witness is None and not self.repair_report["valid"]:
                witness = {"reason": "invalid_retraction"}
            if witness is None:
                groups = {}
                for i, value in enumerate(values):
                    key = frozen(value)
                    if key in groups:
                        j = groups[key]
                        if frozen(values[self.repair[i]]) != frozen(values[self.repair[j]]):
                            witness = {"left": j, "right": i}
                            break
                    else:
                        groups[key] = i
                if witness is None:
                    local_repair = [{"from": serial(values[i]), "to": serial(values[self.repair[i]])}
                                    for i in groups.values()]
            record = {"id": view["id"], "values": serial(values), "repair": local_repair,
                      "ok": witness is None, "witness": witness}
            view_records.append(record)
            if witness is not None:
                fail(cs, "view_commutation", {"view": view["id"], "witness": witness})
        cue_records = []
        for cue, variant_index in zip(self.medium["cues"], self.choice["cues"]):
            expr = cue["variants"][variant_index]["expr"]
            values = [evaluate(expr, p) for p in self.raw]
            witness = None
            for i in self.legal:
                expected = (self.spec["subject"]["atoms"][cue["atom"]][self.decode[i]]
                            if self.decode[i] is not None else None)
                if values[i] is None or expected is None or (values[i] and not expected):
                    witness = {"point": i, "actual": values[i], "expected": expected}
                    break
            cue_records.append({"id": cue["id"], "values": values, "ok": witness is None, "witness": witness})
            if witness is not None:
                fail(cs, "cue_warrant", {"cue": cue["id"], "witness": witness})
        viewport = contract["viewport"]
        bins = viewport["bins"]
        def cell(y):
            if y < 0 or y > 1: return None
            if y == 1: return bins - 1
            z = y * bins
            return z.numerator // z.denominator
        self.cells = [list(map(cell, p)) for p in self.display]
        self.observations = [{
            "views": [serial(self.view_values[v["id"]][i]) for v in self.medium["views"] if v["visible"]],
            "cues": [c["values"][i] for c in cue_records],
            "viewport": self.cells[i] if viewport["observe"] else None,
        } for i in range(len(self.raw))]
        for i in self.legal:
            obs = self.observations[i]
            if (any(v is None for v in obs["views"]) or any(v is None for v in obs["cues"])
                    or (obs["viewport"] is not None and any(v is None for v in obs["viewport"]))):
                fail(cs, "observation", {"point": i, "observation": obs})
            if any(c is None for c in self.cells[i]):
                fail(cs, "viewport_fit", {"point": i, "display": self.display[i]})
        margin_values = []
        for i in self.legal:
            for y in self.display[i]:
                margin_values.append(min([y, 1 - y] + [abs(y - Fraction(k, bins)) for k in range(1, bins)]))
        grid_margin = min(margin_values) if margin_values else None
        if viewport["require_task_separation"]:
            for i in self.legal:
                if any(c is None for c in self.cells[i]):
                    fail(cs, "viewport_separation", {"reason": "undefined_cell", "point": i})
                if self.decode[i] is None:
                    fail(cs, "viewport_separation", {"reason": "invalid_decoding", "point": i})
            for ai, a in enumerate(self.legal):
                for b in self.legal[ai + 1:]:
                    if self.decode[a] is not None and self.decode[b] is not None:
                        ta = self.spec["subject"]["task"][self.decode[a]]
                        tb = self.spec["subject"]["task"][self.decode[b]]
                        if frozen(ta) != frozen(tb) and self.cells[a] == self.cells[b]:
                            fail(cs, "viewport_separation", {"left": a, "right": b, "cell": self.cells[a]})
        command_specs = [("ordinary", c) for c in contract["gestures"]] + [("coupled", c) for c in contract["coupled_gestures"]]
        transactions = []
        self.transition = {}
        for kind, command in command_specs:
            for source in self.legal:
                current, path, visible, failure = source, [source], [], None
                for step, exprs in enumerate(command["steps"]):
                    value = vector(exprs, self.raw[current])
                    target = self.index.get(value)
                    if value is None or target is None:
                        failure = {"step": step, "reason": "undefined" if value is None else "outside_raw", "value": serial(value)}
                        break
                    current = target
                    path.append(current)
                    if step in command["visible"]:
                        visible.append(current)
                if failure is None:
                    target = self.repair[current]
                    if target not in self.legal_set:
                        failure = {"step": len(command["steps"]), "reason": "invalid_retraction",
                                   "value": serial(self.repair_points[current])}
                if failure is not None:
                    target = source
                path.append(target)
                visible.append(target)
                record = {"kind": kind, "id": command["id"], "source": source,
                          "status": "ok" if failure is None else "error", "target": target,
                          "path": path, "visible": visible, "failure": failure}
                transactions.append(record)
                self.transition[command["id"], source] = record
                if failure is not None:
                    fail(cs, "transactions", {"kind": kind, "command": command["id"], "source": source, "failure": failure})
                for i in visible:
                    if i not in self.legal_set:
                        fail(cs, "visible_legality", {"kind": kind, "command": command["id"], "source": source, "point": i})
        all_commands = [c["id"] for _, c in command_specs]
        ordinary_commands = [c["id"] for c in contract["gestures"]]
        initial_classes = {self.quotient[a] for a in contract.get("initial", range(self.n))}
        initial = [i for i in self.legal if self.decode[i] is not None
                   and self.quotient[self.decode[i]] in initial_classes]
        protected = list(dict.fromkeys(self.spec["proof"]["premises"] + self.spec["proof"]["targets"] + contract.get("invariants", [])))
        for i in initial:
            for atom in self.spec["proof"]["premises"]:
                value = self.atom_values[atom][i]
                if value is not True:
                    fail(cs, "initial_premises", {"point": i, "atom": atom, "value": value})
        def protect(initial_point, word, point):
            for atom in protected:
                value = self.atom_values[atom][point]
                if value is not True:
                    fail(cs, "proof_invariants", {"initial": initial_point, "word": word,
                                                   "point": point, "atom": atom, "value": value})
        for start in initial:
            protect(start, [], start)
            queue, seen = deque([(start, [])]), {start}
            while queue:
                current, word = queue.popleft()
                for command in all_commands:
                    tr = self.transition[command, current]
                    new_word = word + [command]
                    for point in tr["visible"]:
                        protect(start, new_word, point)
                    if tr["status"] == "ok" and tr["target"] not in seen:
                        seen.add(tr["target"])
                        queue.append((tr["target"], new_word))
        obs_keys = [frozen(o) for o in self.observations]
        e0 = partition(self.observations, self.legal)
        e1_signatures = {}
        for start in self.legal:
            outputs, seen, queue = {obs_keys[start]}, {start}, deque([start])
            while queue:
                i = queue.popleft()
                for command in ordinary_commands:
                    tr = self.transition[command, i]
                    if tr["status"] != "ok": continue
                    outputs.update(obs_keys[p] for p in tr["visible"])
                    if tr["target"] not in seen:
                        seen.add(tr["target"]); queue.append(tr["target"])
            e1_signatures[start] = (self.observations[start], sorted(outputs))
        e1 = partition(e1_signatures, self.legal)
        def traces(commands):
            blocks = e0
            while True:
                ranks = rank_partition(blocks)
                signatures = {}
                for i in self.legal:
                    responses = []
                    for command in commands:
                        tr = self.transition[command, i]
                        responses.append((tr["status"], [self.observations[p] for p in tr["visible"]], ranks[tr["target"]]))
                    signatures[i] = (ranks[i], responses)
                refined = partition(signatures, self.legal)
                if refined == blocks:
                    return refined
                blocks = refined
        e2, e3 = traces(ordinary_commands), traces(all_commands)
        self.raw_partitions = [e0, e1, e2, e3]
        def distinguish(left, right):
            if obs_keys[left] != obs_keys[right]:
                return []
            queue, seen = deque([(left, right, [])]), {(left, right)}
            while queue:
                a, b, word = queue.popleft()
                for command in all_commands:
                    ta, tb = self.transition[command, a], self.transition[command, b]
                    if (ta["status"] != tb["status"] or [obs_keys[p] for p in ta["visible"]] != [obs_keys[p] for p in tb["visible"]]):
                        return word + [command]
                    pair = (ta["target"], tb["target"])
                    if pair not in seen:
                        seen.add(pair); queue.append((pair[0], pair[1], word + [command]))
            return None
        authorized = contract.get("authorized", "state")
        def signature(i):
            a = self.decode[i]
            if a is None:
                return None
            if authorized == "state": return a
            if authorized == "task": return self.spec["subject"]["task"][a]
            return [self.spec["subject"]["atoms"][atom][a] for atom in authorized]
        ranks = rank_partition(e3)
        for i in self.legal:
            if self.decode[i] is None:
                fail(cs, "no_leakage", {"reason": "invalid_decoding", "point": i})
        for ai, a in enumerate(self.legal):
            for b in self.legal[ai + 1:]:
                if frozen(signature(a)) == frozen(signature(b)) and ranks[a] != ranks[b]:
                    fail(cs, "no_leakage", {"left": a, "right": b, "word": distinguish(a, b)})
        if all(i in self.legal_set for i in self.images):
            source_partitions = []
            for blocks in self.raw_partitions:
                ranks = rank_partition(blocks)
                source_partitions.append(partition([ranks[i] for i in self.images], range(self.n)))
        else:
            source_partitions = [[], [], [], []]
        defects = [name for name, result in cs.items() if not result["ok"]]
        return {"views": view_records, "cues": cue_records, "observations": self.observations,
                "transactions": transactions, "checks": cs, "defects": defects, "defect_count": len(defects),
                "partitions": source_partitions, "class_counts": list(map(len, source_partitions)),
                "grid_margin": None if grid_margin is None else str(grid_margin)}

    def requirements(self):
        req, c = self.spec["requirements"], self.report
        result = {"realization": c["carrier"]["valid"]}
        for law in self.spec["laws"]:
            name = law["id"]
            if name in req["law_tiers"]:
                result["law:" + name] = TIERS[c["law_tiers"][name]] >= TIERS[req["law_tiers"][name]]
        if req["table_free"]:
            result["table_free"] = c["table_free"]
        if req["proof"]:
            for target, proof in c["proof"]["targets"].items():
                ok = c["proof"]["nonvacuous"] and bool(proof["supports"])
                if "max_support" in req:
                    ok = ok and proof["min_size"] is not None and proof["min_size"] <= req["max_support"]
                result["proof:" + target] = ok
        cost = c["reader"]["cost"]
        result["read_cost"] = cost is not None and ("max_read_cost" not in req or rational(cost) <= rational(req["max_read_cost"]))
        for mod in c["modalities"]:
            result["modality:" + mod["id"]] = mod["ok"]
        if req["interaction"]:
            result["interaction"] = c["interaction"]["defect_count"] == 0
        if "min_margin" in req:
            margin = c["interaction"]["grid_margin"]
            result["margin"] = margin is not None and rational(margin) >= rational(req["min_margin"])
        if "min_epistemic" in req:
            for i, bound in enumerate(req["min_epistemic"]):
                result["epistemic:" + str(i)] = c["interaction"]["class_counts"][i] >= bound
        return result


def refines(left, right):
    """Every left block is included in one right block."""
    ranks = rank_partition(right)
    return all(block and all(x in ranks and ranks[x] == ranks[block[0]] for x in block) for block in left)


def weakly_dominates(left, right):
    if left["dimension"] > right["dimension"]:
        return False
    al = {k for k, t in left["law_tiers"].items() if t == "A"}
    ar = {k for k, t in right["law_tiers"].items() if t == "A"}
    if not al >= ar:
        return False
    lp, rp = left["proof"]["targets"], right["proof"]["targets"]
    pl = {k for k, t in lp.items() if t["supports"]}
    pr = {k for k, t in rp.items() if t["supports"]}
    if not pl >= pr:
        return False
    for target in lp:
        for axis in ("min_size", "min_depth"):
            if not at_most(lp[target][axis], rp[target][axis]):
                return False
    if not at_most(left["reader"]["cost"], right["reader"]["cost"]):
        return False
    li, ri = left["interaction"], right["interaction"]
    if li["defect_count"] > ri["defect_count"]:
        return False
    if any(not refines(a, b) for a, b in zip(li["partitions"], ri["partitions"])):
        return False
    lm, rm = li["grid_margin"], ri["grid_margin"]
    if lm is None or rm is None:
        return lm == rm
    return rational(lm) >= rational(rm)


def greedy_and_joint(candidates):
    valid = [c for c in candidates if c["carrier"]["valid"]]
    def retain(choices, key):
        if not choices:
            return []
        best = min(key(c) for c in choices)
        return [c for c in choices if key(c) == best]
    first = retain(valid, lambda c: (c["dimension"], -sum(t == "A" for t in c["law_tiers"].values()),
                                    value_key(c["base_reader"]["cost"])))
    def proof_score(c):
        proofs = list(c["proof"]["targets"].values())
        def total(field):
            return (True, 0) if any(p[field] is None for p in proofs) else (False, sum(p[field] for p in proofs))
        return (-sum(bool(p["supports"]) for p in proofs), total("min_size"), total("min_depth"))
    second = retain(first, proof_score)
    def interaction_score(c):
        inter = c["interaction"]
        margin = inter["grid_margin"]
        return (inter["defect_count"], -inter["class_counts"][3],
                (margin is None, Fraction(0) if margin is None else -rational(margin)))
    third = retain(second, interaction_score)
    greedy = {"stage1": [c["id"] for c in first], "stage2": [c["id"] for c in second],
              "stage3": [c["id"] for c in third], "feasible": [c["id"] for c in third if c["feasible"]]}
    dominance = []
    for left in valid:
        for right in valid:
            if left["id"] != right["id"] and weakly_dominates(left, right) and not weakly_dominates(right, left):
                dominance.append([left["id"], right["id"]])
    dominated = {b for _, b in dominance}
    feasible = [c for c in valid if c["feasible"]]
    feasible_ids = {c["id"] for c in feasible}
    feasible_dominated = {b for a, b in dominance if a in feasible_ids and b in feasible_ids}
    names = list(candidates[0]["requirements"]) if candidates else []
    def stage(name):
        if name.startswith("proof:"):
            return "proof"
        if name == "interaction" or name == "margin" or name.startswith("epistemic:"):
            return "interaction"
        return "carrier"
    local = {group: [c["id"] for c in valid if all(c["requirements"][n] for n in names if stage(n) == group)]
             for group in ("carrier", "proof", "interaction")}
    cores = []
    if valid and not feasible:
        for size in range(1, len(names) + 1):
            for indices in combinations(range(len(names)), size):
                core = [names[i] for i in indices]
                if any(set(c["requirements"]) <= set(core) for c in cores):
                    continue
                if any(all(c["requirements"][n] for n in core) for c in valid):
                    continue
                cover = [{"candidate": c["id"], "fails": next(n for n in core if not c["requirements"][n])} for c in valid]
                deletions = []
                for removed in core:
                    witness = next(c["id"] for c in valid if all(c["requirements"][n] for n in core if n != removed))
                    deletions.append({"removed": removed, "candidate": witness})
                cores.append({"requirements": core, "cover": cover, "deletions": deletions})
    strict = not greedy["feasible"] and bool(feasible)
    joint = {
        "dominance": dominance, "frontier": [c["id"] for c in valid if c["id"] not in dominated],
        "feasible": [c["id"] for c in feasible],
        "feasible_frontier": [c["id"] for c in feasible if c["id"] not in feasible_dominated],
        "local_feasibility": local, "cores": cores,
        "empty_universe": None if valid else {"candidates": [{"candidate": c["id"], "witness": c["carrier"]["checks"]} for c in candidates]},
        "separation": {"greedy_feasible": bool(greedy["feasible"]), "joint_feasible": bool(feasible),
                       "strict": strict, "witness": {"greedy": greedy["stage3"], "joint": [c["id"] for c in feasible]} if strict else None},
    }
    return greedy, joint


def transform_entry(source, target, exprs, kind, transform, identifier):
    s, t = source, target
    coords = [vector(exprs, p) for p in s.raw]
    mapping = [t.index.get(p) for p in coords]
    cs = checks(("raw_total", "legal", "embedding", "task", "operations", "atoms", "repair", "gestures"))
    for i, image in enumerate(mapping):
        if image is None:
            fail(cs, "raw_total", {"point": i, "value": coords[i]})
    if not cs["raw_total"]["ok"]:
        for name in list(cs)[1:]:
            fail(cs, name, {"reason": "map_not_total"})
    else:
        for i in s.legal:
            image = mapping[i]
            if image not in t.legal_set:
                fail(cs, "legal", {"point": i, "image": image})
            a, b = s.decode[i], t.decode[image]
            if a is None or b is None or image not in t.legal_set or frozen(s.spec["subject"]["task"][a]) != frozen(t.spec["subject"]["task"][b]):
                fail(cs, "task", {"point": i, "image": image})
        for a, image in enumerate(s.images):
            left = mapping[image] if image is not None else None
            right = t.images[a]
            if left is None or right is None or left != right:
                fail(cs, "embedding", {"source": a, "left": left, "right": right})
        for name, operation in s.operations.items():
            for args in product(range(len(s.raw)), repeat=operation["arity"]):
                result = s.op_tables[name].get(args)
                left = mapping[result] if result is not None else None
                right = t.op_tables[name].get(tuple(mapping[i] for i in args))
                if left is None or right is None or left != right:
                    fail(cs, "operations", {"operation": name, "arguments": args, "left": left, "right": right})
        for atom in s.atom_values:
            for i, image in enumerate(mapping):
                left, right = s.atom_values[atom][i], t.atom_values[atom][image]
                if left is None or right is None or left != right:
                    fail(cs, "atoms", {"atom": atom, "point": i, "image": image, "left": left, "right": right})
        for i, image in enumerate(mapping):
            left = mapping[s.repair[i]] if s.repair[i] is not None else None
            right = t.repair[image]
            if left is None or right is None or left != right:
                fail(cs, "repair", {"point": i, "left": left, "right": right})
        for (command, i), st in s.transition.items():
            image = mapping[i]
            tt = t.transition.get((command, image))
            left = {"status": st["status"], "target": mapping[st["target"]], "visible": [mapping[p] for p in st["visible"]]}
            right = None if tt is None else {"status": tt["status"], "target": tt["target"], "visible": tt["visible"]}
            if right is None or left != right:
                fail(cs, "gestures", {"kind": st["kind"], "command": command, "point": i, "left": left, "right": right})
    a, b = s.report, t.report
    laws = {name: {"from": tier, "to": b["law_tiers"][name],
                   "status": better_status(TIERS[tier], TIERS[b["law_tiers"][name]])}
            for name, tier in a["law_tiers"].items()}
    proof_supports = {}
    for name, proof in a["proof"]["targets"].items():
        old, new = proof["supports"], b["proof"]["targets"][name]["supports"]
        oldsets, newsets = {frozenset(s_) for s_ in old}, {frozenset(s_) for s_ in new}
        proof_supports[name] = {"equal": oldsets == newsets,
                                "lost": [s_ for s_ in old if frozenset(s_) not in newsets],
                                "gained": [s_ for s_ in new if frozenset(s_) not in oldsets]}
    cost_a, cost_b = a["reader"]["cost"], b["reader"]["cost"]
    return {
        "id": identifier, "kind": kind, "transform": transform, "from": a["id"], "to": b["id"],
        "map": mapping, "checks": cs, "morphism": all(c["ok"] for c in cs.values()),
        "law_tiers": laws, "proof_supports": proof_supports,
        "read_cost": {"from": cost_a, "to": cost_b, "status": better_status(cost_a, cost_b, lower=True)},
        "table_free": {"from": a["table_free"], "to": b["table_free"], "status": better_status(a["table_free"], b["table_free"])},
        "interactive": {name: {"from": value["ok"], "to": b["interaction"]["checks"][name]["ok"],
                               "status": better_status(value["ok"], b["interaction"]["checks"][name]["ok"])}
                        for name, value in a["interaction"]["checks"].items()},
    }


def ledger(spec, models):
    result = []
    for source in models:
        for target in models:
            a, b = source.choice, target.choice
            if a["medium"] != b["medium"]:
                continue
            differences = sum(a[k] != b[k] for k in ("embedding", "chart", "retraction"))
            differences += sum(x != y for x, y in zip(a["views"], b["views"]))
            differences += sum(x != y for x, y in zip(a["cues"], b["cues"]))
            if differences == 1:
                result.append(transform_entry(source, target, [["v", j] for j in range(source.d)],
                                              "automatic", None, len(result)))
    for tr in spec.get("transforms", []):
        for source in models:
            if source.medium["id"] != tr["from"]: continue
            for target in models:
                if target.medium["id"] != tr["to"]: continue
                result.append(transform_entry(source, target, tr["exprs"], "declared", tr["id"], len(result)))
    return result


def synthesize(spec):
    """Enumerate all declared designs; return independently checkable evidence.

    Malformed declarations raise ValueError. Resource exhaustion propagates as
    an exception and can never be reported as finite infeasibility.
    """
    try:
        source_values, operations = validate(spec)
    except (TypeError, KeyError, IndexError, AttributeError) as exc:
        raise ValueError("malformed specification: " + str(exc)) from exc
    models = []
    for mi, medium in enumerate(spec["media"]):
        embeddings = product(*(range(len(c)) for c in medium["embedding_choices"]))
        for embedding in embeddings:
            for chart, repair in product(range(len(medium["charts"])), range(len(medium["retractions"]))):
                for views in product(*(range(len(v["enrichments"])) for v in medium["views"])):
                    for cues in product(*(range(len(c["variants"])) for c in medium["cues"])):
                        choice = {"medium": mi, "embedding": list(embedding), "chart": chart,
                                  "retraction": repair, "views": list(views), "cues": list(cues)}
                        models.append(Model(spec, source_values, operations, choice, len(models)))
    candidates = [m.report for m in models]
    greedy, joint = greedy_and_joint(candidates)
    return {"version": 1, "name": spec["name"], "candidates": candidates,
            "greedy": greedy, "joint": joint, "ledger": ledger(spec, models)}


def reject_numeric(text):
    raise ValueError("floating-point and nonfinite JSON numbers are unsupported: " + text)


def load_json(path):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream, parse_float=reject_numeric, parse_constant=reject_numeric)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="unified finite specification JSON")
    parser.add_argument("--output", "-o", help="write the complete certificate to this path")
    args = parser.parse_args(argv)
    try:
        report = synthesize(load_json(args.spec))
        text = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output:
            with open(args.output, "w", encoding="utf-8") as stream:
                stream.write(text)
        else:
            sys.stdout.write(text)
    except (ValueError, OSError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
