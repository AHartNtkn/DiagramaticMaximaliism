#!/usr/bin/env python3
"""Discover and check grouped, source-warranted exchanges between two legal objects."""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import sys
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path

VERSION = "fact-exchange/1"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def save(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read(path):
    def unique_fields(pairs):
        fields = {}
        for key, value in pairs:
            require(key not in fields, f"repeated field {key!r}")
            fields[key] = value
        return fields

    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def plus(terms):
    return {"add": terms}


def fact(name):
    return {"fact": name}


def times(c, expr):
    return {"mul": [c, expr]}


def equation(terms, rhs=0):
    return {"eq": [plus([times(c, fact(i)) for i, c in terms]), rhs]}


def eval_arith(expr, values):
    if type(expr) is int:
        return expr
    require(isinstance(expr, dict) and len(expr) == 1, "bad arithmetic syntax")
    op, arg = next(iter(expr.items()))
    if op == "fact":
        require(arg in values, "unknown fact " + str(arg))
        return values[arg]
    if op == "indicator":
        return int(eval_formula(arg, values))
    if op == "add":
        require(isinstance(arg, list), "add expects a list")
        return sum(eval_arith(a, values) for a in arg)
    if op == "mul":
        require(isinstance(arg, list) and len(arg) == 2 and type(arg[0]) is int,
                "mul expects an integer scalar and expression")
        return arg[0] * eval_arith(arg[1], values)
    raise ValueError("unknown arithmetic operator " + op)


def eval_formula(expr, values):
    if type(expr) is bool:
        return expr
    require(isinstance(expr, dict) and len(expr) == 1, "bad formula syntax")
    op, arg = next(iter(expr.items()))
    if op in ("eq", "le"):
        require(isinstance(arg, list) and len(arg) == 2, "comparison expects two terms")
        a, b = (eval_arith(t, values) for t in arg)
        return a == b if op == "eq" else a <= b
    if op == "same":
        require(isinstance(arg, list) and len(arg) == 2, "same expects two named individuals")
        return arg[0] == arg[1]
    if op == "not":
        return not eval_formula(arg, values)
    if op == "and":
        return all(eval_formula(t, values) for t in arg)
    if op == "or":
        return any(eval_formula(t, values) for t in arg)
    raise ValueError("unknown formula operator " + op)



def validate_syntax(expr, ids, sorts, boolean=True):
    if boolean and type(expr) is bool:
        return
    if not boolean and type(expr) is int:
        return
    require(isinstance(expr, dict) and len(expr) == 1, "malformed syntax node")
    op, arg = next(iter(expr.items()))
    if boolean:
        if op in ("eq", "le"):
            require(isinstance(arg, list) and len(arg) == 2, "comparison needs two terms")
            for sub in arg:
                validate_syntax(sub, ids, sorts, False)
        elif op == "same":
            require(isinstance(arg, list) and len(arg) == 2, "same needs two individuals")
            for individual in arg:
                require(isinstance(individual, list) and len(individual) == 2,
                        "named individual must be [sort, name]")
                sort, name = individual
                require(sort in sorts and name in sorts[sort], "undeclared named individual")
            require(arg[0][0] == arg[1][0], "same requires one declared sort")
        elif op == "not":
            validate_syntax(arg, ids, sorts, True)
        elif op in ("and", "or"):
            require(isinstance(arg, list), "Boolean connective expects a list")
            for sub in arg:
                validate_syntax(sub, ids, sorts, True)
        else:
            raise ValueError("unsupported Boolean operator " + str(op))
    elif op == "fact":
        require(isinstance(arg, str) and arg in ids, "undeclared native fact")
    elif op == "indicator":
        validate_syntax(arg, ids, sorts, True)
    elif op == "add":
        require(isinstance(arg, list), "add expects a list")
        for sub in arg:
            validate_syntax(sub, ids, sorts, False)
    elif op == "mul":
        require(isinstance(arg, list) and len(arg) == 2 and type(arg[0]) is int,
                "mul needs an integer scalar and arithmetic expression")
        validate_syntax(arg[1], ids, sorts, False)
    else:
        raise ValueError("unsupported arithmetic operator " + str(op))


def affine(expr):
    """Return (constant, fact->coefficient), or None for a nonlinear expression."""
    if type(expr) is int:
        return expr, {}
    if not isinstance(expr, dict) or len(expr) != 1:
        return None
    op, arg = next(iter(expr.items()))
    if op == "fact":
        return 0, {arg: 1}
    if op == "mul" and type(arg[0]) is int:
        answer = affine(arg[1])
        if answer is None:
            return None
        a, c = answer
        return arg[0] * a, {k: arg[0] * v for k, v in c.items()}
    if op == "add":
        constant, coeff = 0, defaultdict(int)
        for sub in arg:
            answer = affine(sub)
            if answer is None:
                return None
            a, c = answer
            constant += a
            for k, v in c.items():
                coeff[k] += v
        return constant, {k: v for k, v in coeff.items() if v}
    return None


def linear_laws(expr, law_id):
    """Flatten conjunctions; no semantic recognition disguised as parsing."""
    if expr is True:
        return []
    if isinstance(expr, dict) and set(expr) == {"and"}:
        out = []
        for i, sub in enumerate(expr["and"]):
            rows = linear_laws(sub, f"{law_id}.{i + 1}")
            if rows is None:
                return None
            out.extend(rows)
        return out
    if isinstance(expr, dict) and set(expr) == {"eq"}:
        left, right = map(affine, expr["eq"])
        if left is None or right is None:
            return None
        const = left[0] - right[0]
        coeff = defaultdict(int, left[1])
        for k, v in right[1].items():
            coeff[k] -= v
        return [(law_id, const, dict(coeff))]
    return None


def native_laws(spec):
    """Declare function graphs by their ordinary exactly-one-output equations."""
    laws = copy.deepcopy(spec["laws"])
    facts = spec["facts"]
    ids_in_use = {law["id"] for law in laws}
    for rel, declaration in spec["relations"].items():
        if declaration.get("function"):
            sorts = declaration["sorts"]
            require(sorts, "a function graph needs an output sort")
            for args in itertools.product(*(spec["sorts"][s] for s in sorts[:-1])):
                ids = [f["id"] for f in facts
                       if f["relation"] == rel and tuple(f["args"][:-1]) == args]
                label = "function:" + rel + ":" + canonical(args)
                while label in ids_in_use:
                    label = "~" + label
                ids_in_use.add(label)
                laws.append({"id": label,
                             "formula": equation([(i, 1) for i in ids], 1)})
    return laws


def validate_spec(spec):
    require(isinstance(spec, dict) and spec.get("version") in (VERSION, "Q142/1"),
            "expected a fact-exchange source")
    require(set(spec) <= {"version", "sorts", "relations", "facts", "u", "v", "laws", "name", "metadata"},
            "unknown source field")
    require(isinstance(spec.get("facts"), list) and isinstance(spec.get("laws"), list),
            "facts and laws must be lists")
    require(all(isinstance(spec.get(key), dict) for key in ("u", "v")), "missing valuations")
    require(isinstance(spec.get("sorts"), dict) and isinstance(spec.get("relations"), dict),
            "missing typed declarations")
    for sort, names in spec["sorts"].items():
        require(isinstance(names, list), "sort must list its individuals")
        require(len(names) == len(set(names)), "duplicate individual in " + sort)
        require(all(isinstance(x, str) for x in names), "individual names must be strings")
    for decl in spec["relations"].values():
        require(isinstance(decl, dict) and set(decl) <= {"sorts", "function"}
                and isinstance(decl.get("sorts"), list)
                and all(sort in spec["sorts"] for sort in decl["sorts"])
                and type(decl.get("function", False)) is bool, "invalid relation declaration")
    ids, tuples = set(), set()
    for f in spec["facts"]:
        require(set(f) == {"id", "relation", "args"} and isinstance(f["args"], list), "invalid fact declaration")
        require(isinstance(f["id"], str) and f["id"] not in ids, "duplicate/bad fact id")
        ids.add(f["id"])
        decl = spec["relations"][f["relation"]]
        require(len(decl["sorts"]) == len(f["args"]), "wrong tuple arity")
        for s, a in zip(decl["sorts"], f["args"]):
            require(a in spec["sorts"][s], "ill-sorted native fact")
        key = (f["relation"], tuple(f["args"]))
        require(key not in tuples, "one fact id per native tuple required")
        tuples.add(key)
    for rel, declaration in spec["relations"].items():
        for s in declaration["sorts"]:
            require(s in spec["sorts"], "undeclared sort")
        for args in itertools.product(*(spec["sorts"][s] for s in declaration["sorts"])):
            require((rel, args) in tuples, "relation truth table must list all tuples")
    for endpoint in ("u", "v"):
        require(set(spec[endpoint]) == ids, "endpoint domain mismatch")
        require(all(type(x) is int and x in (0, 1) for x in spec[endpoint].values()),
                "Boolean native facts required")
    laws = native_laws(spec)
    law_ids = [law["id"] for law in laws]
    require(len(law_ids) == len(set(law_ids)), "duplicate law id")
    for law in laws:
        require(set(law) == {"id", "formula"}, "invalid law declaration")
        require(isinstance(law["id"], str), "law IDs must be strings")
        validate_syntax(law["formula"], ids, spec["sorts"])
    for endpoint in ("u", "v"):
        for law in laws:
            require(eval_formula(law["formula"], spec[endpoint]),
                    endpoint + " violates " + law["id"])
    return laws


def restricted(spec):
    laws = validate_spec(spec)
    disputed = sorted(k for k in spec["u"] if spec["u"][k] != spec["v"][k])
    rows, names = [], []
    for law in laws:
        row_id = law["id"].replace("~", "~0").replace(".", "~1")
        parsed = linear_laws(law["formula"], row_id)
        if parsed is None:
            return laws, disputed, None, None
        for name, const, coefficients in parsed:
            require(all(k in spec["u"] for k in coefficients), "unknown linear fact")
            require(const + sum(c * spec["u"][k] for k, c in coefficients.items()) == 0,
                    "invalid affine base")
            row = [coefficients.get(k, 0) * (spec["v"][k] - spec["u"][k])
                   for k in disputed]
            rows.append(row)
            names.append(name)
    return laws, disputed, rows, names


def decode(spec, disputed, switch):
    require(len(switch) == len(disputed) and all(type(x) is int and x in (0, 1) for x in switch),
            "invalid switch vector")
    out = dict(spec["u"])
    for k, h in zip(disputed, switch):
        out[k] = spec["u"][k] + (spec["v"][k] - spec["u"][k]) * h
    return out


def violations(laws, valuation):
    return [law["id"] for law in laws if not eval_formula(law["formula"], valuation)]


def native_readback(spec, valuation):
    out = {}
    for rel, declaration in spec["relations"].items():
        true_tuples = sorted([f["args"] for f in spec["facts"]
                              if f["relation"] == rel and valuation[f["id"]]])
        if declaration.get("function"):
            out[rel] = [{"input": t[:-1], "output": t[-1]} for t in true_tuples]
        else:
            out[rel] = true_tuples
    return out


def rref_with_witness(matrix, width):
    """Exact RREF and lambda rows with R_i = lambda_i * matrix."""
    m = len(matrix)
    rows = [[F(x) for x in r] for r in matrix]
    witnesses = [[F(int(i == j)) for j in range(m)] for i in range(m)]
    at, pivots = 0, []
    for col in range(width):
        pivot = next((i for i in range(at, m) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[at], rows[pivot] = rows[pivot], rows[at]
        witnesses[at], witnesses[pivot] = witnesses[pivot], witnesses[at]
        scale = rows[at][col]
        rows[at] = [x / scale for x in rows[at]]
        witnesses[at] = [x / scale for x in witnesses[at]]
        for i in range(m):
            if i != at and rows[i][col]:
                c = rows[i][col]
                rows[i] = [a - c * b for a, b in zip(rows[i], rows[at])]
                witnesses[i] = [a - c * b for a, b in zip(witnesses[i], witnesses[at])]
        pivots.append(col)
        at += 1
        if at == m:
            break
    return rows[:at], witnesses[:at], pivots


def row_combination(target, rows, witnesses, pivots, original_count):
    residual = list(map(F, target))
    proof = [F(0)] * original_count
    for row, witness, pivot in zip(rows, witnesses, pivots):
        c = residual[pivot]
        if c:
            residual = [a - c * b for a, b in zip(residual, row)]
            proof = [a + c * b for a, b in zip(proof, witness)]
    return proof if not any(residual) else None


class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, i):
        while self.parent[i] != i:
            self.parent[i] = self.parent[self.parent[i]]
            i = self.parent[i]
        return i

    def union(self, i, j):
        self.parent[self.find(j)] = self.find(i)

    def blocks(self):
        groups = defaultdict(list)
        for i in range(len(self.parent)):
            groups[self.find(i)].append(i)
        return sorted(groups.values(), key=lambda g: g[0])


def exact_factors(tuples, arity):
    """Finest independent coordinate partition of a nonempty finite relation.

    Split whenever R = pi_A(R) x pi_B(R); recursively split each projection.
    No unproved graphical factorization heuristic is used.
    """
    tuples = set(map(tuple, tuples))
    require(bool(tuples), "relation is empty")

    def split(indices, relation):
        n = len(indices)
        if n <= 1:
            return [indices] if n else []
        for size in range(1, n):
            for a in itertools.combinations(range(n), size):
                if 0 not in a:
                    continue
                b = tuple(i for i in range(n) if i not in a)
                pa = {tuple(t[i] for i in a) for t in relation}
                pb = {tuple(t[i] for i in b) for t in relation}
                if len(pa) * len(pb) == len(relation):
                    return (split([indices[i] for i in a], pa)
                            + split([indices[i] for i in b], pb))
        return [indices]

    return sorted(split(list(range(arity)), tuples), key=lambda g: g[0])


def produce(spec, mode="auto"):
    laws, disputed, matrix, row_names = restricted(spec)
    if mode == "auto":
        mode = "linear" if matrix is not None else "exact"
    require(mode in ("linear", "exact"), "unknown discovery mode")
    cert = {"version": VERSION, "mode": mode,
            "disputed": disputed, "equalities": []}
    d = len(disputed)
    uf = UnionFind(d)
    if mode == "linear":
        require(matrix is not None, "unsupported by linear mode: a law is not a linear equality")
        reduced, witnesses, pivots = rref_with_witness(matrix, d)
        # Each coordinate is a linear functional on the rational kernel.
        # Equal signatures discover all rational equalities without O(d^2)
        # separate membership calculations.  Emit only a spanning forest.
        free = [i for i in range(d) if i not in set(pivots)]
        signatures = {}
        for t, i in enumerate(free):
            signatures[i] = tuple(F(int(t == s)) for s in range(len(free)))
        for row, pivot in zip(reduced, pivots):
            signatures[pivot] = tuple(-row[i] for i in free)
        first = {}
        for j in range(d):
            signature = signatures[j]
            if signature not in first:
                first[signature] = j
                continue
            i = first[signature]
            target = [0] * d
            target[i], target[j] = 1, -1
            proof = row_combination(target, reduced, witnesses, pivots, len(matrix))
            require(proof is not None, "kernel-signature invariant failed")
            mark = "E" + str(len(cert["equalities"]) + 1)
            cert["equalities"].append({"mark": mark, "left": disputed[i],
                                      "right": disputed[j],
                                      "lambda": [str(x) for x in proof]})
            uf.union(i, j)
        blocks = uf.blocks()
        cert["blocks"] = [[disputed[i] for i in group] for group in blocks]
        quotient = [[sum(row[i] for i in group) for group in blocks] for row in matrix]
        cert["row_names"] = row_names
        cert["quotient"] = quotient
        gate_rows, gate_proofs, _ = rref_with_witness(quotient, len(blocks))
        cert["residual_gates"] = [{"mark": "J" + str(j + 1),
                                   "coefficients": [str(x) for x in row],
                                   "lambda": [str(x) for x in witness]}
                                  for j, (row, witness) in enumerate(zip(gate_rows, gate_proofs))]
        cert["independent"] = all(not any(row) for row in quotient)
        cert["semantic_maximality"] = "not claimed; equality is proved over the rational kernel"
        if not cert["independent"]:
            bad = next(j for j in range(len(blocks)) if any(row[j] for row in quotient))
            h = [int(i in blocks[bad]) for i in range(d)]
            native = decode(spec, disputed, h)
            cert["failed_free_switch"] = {"block": bad, "switch": h,
                                          "violated_laws": violations(laws, native),
                                          "native_facts": native}
    else:
        legal = [h for h in itertools.product((0, 1), repeat=d)
                 if not violations(laws, decode(spec, disputed, h))]
        for i in range(d):
            for j in range(i + 1, d):
                if uf.find(i) != uf.find(j) and all(h[i] == h[j] for h in legal):
                    cert["equalities"].append({"mark": "E" + str(len(cert["equalities"]) + 1),
                                              "left": disputed[i], "right": disputed[j],
                                              "proof": "exhaustive-table"})
                    uf.union(i, j)
        blocks = uf.blocks()
        quotient_relation = sorted({tuple(h[g[0]] for g in blocks) for h in legal})
        cert["blocks"] = [[disputed[i] for i in g] for g in blocks]
        cert["legal_switches"] = [list(h) for h in legal]
        cert["quotient_relation"] = [list(q) for q in quotient_relation]
        cert["factors"] = exact_factors(quotient_relation, len(blocks))
        cert["independent"] = len(quotient_relation) == 2 ** len(blocks)
        cert["semantic_maximality"] = "complete finite enumeration"
        if not cert["independent"]:
            legal_q = set(quotient_relation)
            badq = next(q for q in itertools.product((0, 1), repeat=len(blocks)) if q not in legal_q)
            h = [0] * d
            for group, value in zip(blocks, badq):
                for i in group:
                    h[i] = value
            native = decode(spec, disputed, h)
            cert["failed_free_switch"] = {"quotient": list(badq), "switch": h,
                                          "violated_laws": violations(laws, native),
                                          "native_facts": native}
    cert["block_marks"] = ["B" + str(i + 1) for i in range(len(cert["blocks"]))]
    cert["independence_scope"] = "the currently certified equality classes; semantic maximality is a separate field"
    return cert


def check_certificate(spec, cert):
    """Checks certificates using original laws, not producer output equality."""
    laws, disputed, matrix, row_names = restricted(spec)
    require(cert.get("version") == VERSION, "unknown certificate version")
    common = {"version", "mode", "disputed", "equalities", "blocks", "block_marks", "independent",
              "independence_scope", "semantic_maximality"}
    specific = {"linear": {"row_names", "quotient", "residual_gates"},
                "exact": {"legal_switches", "quotient_relation", "factors"}}
    require(cert["mode"] in specific, "unknown discovery mode")
    required = common | specific[cert["mode"]]
    if cert["independent"] is False:
        required.add("failed_free_switch")
    require(set(cert) == required, "incorrect certificate fields for this mode")
    require(cert["disputed"] == disputed, "wrong disputed native facts")
    expected_maximality = ("complete finite enumeration" if cert["mode"] == "exact"
                          else "not claimed; equality is proved over the rational kernel")
    require(cert["semantic_maximality"] == expected_maximality, "false semantic maximality claim")
    require(cert["independence_scope"] == "the currently certified equality classes; semantic maximality is a separate field",
            "wrong scope of the free-class claim")
    d = len(disputed)
    pos = {x: i for i, x in enumerate(disputed)}
    flat = sum(cert["blocks"], [])
    require(sorted(flat) == disputed and len(flat) == len(set(flat)), "blocks are not a partition")
    uf = UnionFind(d)
    if cert["mode"] == "exact":
        legal = []
        for h in itertools.product((0, 1), repeat=d):
            if not violations(laws, decode(spec, disputed, h)):
                legal.append(list(h))
        require(cert["legal_switches"] == legal, "exhaustive relation is incorrect")
    else:
        require(cert["mode"] == "linear" and matrix is not None, "linear proof cannot check these laws")
        require(cert["row_names"] == row_names, "row name binding is incorrect")
    for edge_no, edge in enumerate(cert["equalities"], 1):
        require(edge["mark"] == "E" + str(edge_no), "duplicate/misordered equality mark")
        i, j = pos[edge["left"]], pos[edge["right"]]
        require(i != j, "trivial equality edge")
        if cert["mode"] == "linear":
            weights = list(map(F, edge["lambda"]))
            require(len(weights) == len(matrix), "wrong row witness length")
            actual = [sum(w * row[k] for w, row in zip(weights, matrix)) for k in range(d)]
            desired = [F(int(k == i) - int(k == j)) for k in range(d)]
            require(actual == desired, "false native-row equality witness")
        else:
            require(edge.get("proof") == "exhaustive-table", "missing semantic equality proof")
            require(all(h[i] == h[j] for h in legal), "false semantic equality")
        uf.union(i, j)
    expected_blocks = [[disputed[i] for i in g] for g in uf.blocks()]
    require(cert["blocks"] == expected_blocks, "blocks differ from proved equality paths")
    require(cert["block_marks"] == ["B" + str(i + 1) for i in range(len(expected_blocks))],
            "wrong block marks")
    groups = [[pos[x] for x in g] for g in expected_blocks]
    if cert["mode"] == "linear":
        quotient = [[sum(row[i] for i in g) for g in groups] for row in matrix]
        require(cert["quotient"] == quotient, "wrong residual coefficients")
        gate_rows = []
        for j, gate in enumerate(cert["residual_gates"], 1):
            require(gate["mark"] == "J" + str(j), "wrong residual gate mark")
            weights = list(map(F, gate["lambda"]))
            require(len(weights) == len(quotient), "wrong residual gate witness length")
            actual = [sum(w * row[k] for w, row in zip(weights, quotient)) for k in range(len(groups))]
            claimed = list(map(F, gate["coefficients"]))
            require(actual == claimed, "residual gate lacks native law warrant")
            gate_rows.append(claimed)
        original_rref, _, pivots = rref_with_witness(quotient, len(groups))
        free = [i for i in range(len(groups)) if i not in pivots]
        coordinates = {pivot: tuple(-row[i] for i in free) for pivot, row in zip(pivots, original_rref)}
        coordinates.update({i: tuple(int(i == j) for j in free) for i in free})
        require(len(set(coordinates.values())) == len(groups), "omitted rational equality between groups")
        require(gate_rows == original_rref, "residual gates do not form the complete canonical row basis")
        independent = all(not any(row) for row in quotient)
    else:
        for i in range(d):
            for j in range(i + 1, d):
                if all(h[i] == h[j] for h in legal):
                    require(uf.find(i) == uf.find(j), "semantic equality omitted")
        qr = sorted({tuple(h[g[0]] for g in groups) for h in legal})
        require(cert["quotient_relation"] == list(map(list, qr)), "wrong residual relation")
        require(cert["factors"] == exact_factors(qr, len(groups)), "wrong independent factors")
        independent = len(qr) == 2 ** len(groups)
    require(cert["independent"] is independent, "wrong independent-switch claim")
    if not independent:
        failure = cert["failed_free_switch"]
        if cert["mode"] == "linear":
            group = failure["block"]
            require(type(group) is int and 0 <= group < len(groups), "unknown failed group")
            claimed_q = [int(i == group) for i in range(len(groups))]
        else:
            claimed_q = failure["quotient"]
            require(len(claimed_q) == len(groups) and all(type(v) is int and v in (0, 1) for v in claimed_q),
                    "invalid claimed counterexample")
        require(failure["switch"] == expand_classes(cert, claimed_q), "failed toggle names the wrong source move")
        native = decode(spec, disputed, failure["switch"])
        require(failure["native_facts"] == native, "wrong native counterexample")
        bad = violations(laws, native)
        require(bool(bad) and failure["violated_laws"] == bad, "no native failed step")
        require(all(len({failure["switch"][i] for i in g}) == 1 for g in groups),
                "counterexample does not preserve learned equalities")
    return {"checked": True, "disputed_facts": d, "blocks": len(groups),
            "independent": independent, "mode": cert["mode"]}


RULES = [
    {"id": "P1", "rule": "RESTRICT", "premises": ["two legal native valuations"],
     "conclusion": "x_i = u_i + (v_i-u_i) h_i; agreed facts fixed"},
    {"id": "P2", "rule": "EQUALITY_PATH", "premises": ["every E edge proves h_i=h_j"],
     "action": "follow E edges", "intermediate": "one chosen bit reaches every endpoint on path",
     "conclusion": "a legal switch is constant on each B class"},
    {"id": "P3", "rule": "SUBSTITUTE_CLASSES", "premises": ["P1", "P2"],
     "action": "assign one bit z_B to each class", "intermediate": "h_i=z_B for i in B",
     "conclusion": "remaining obligation is the displayed residual relation"},
    {"id": "P4", "rule": "ZERO_RESIDUAL", "premises": ["P3", "residual relation is the full cube"],
     "action": "toggle any selected classes", "conclusion": "every such selection is legal"},
    {"id": "P5", "rule": "DECODE", "premises": ["P1", "P3", "chosen bits satisfy the residual relation"],
     "action": "read selected native facts", "conclusion": "a legal native interpretation"}
]


def build_lesson(spec, cert):
    check_certificate(spec, cert)
    require(cert["independent"], "source lesson requires a full-cube residual")
    return {"version": VERSION, "rules": copy.deepcopy(RULES), "source": spec, "source_certificate": cert,
            "source_bindings": {"P1": cert["disputed"], "P2": cert["equalities"],
                                "P3": cert["blocks"], "P4": {"residual": "full cube"}}}


def transport(lesson, spec, cert):
    require(lesson.get("version") == VERSION and lesson.get("rules") == RULES,
            "unsupported lesson: primitive proof vocabulary differs")
    source_lesson = build_lesson(lesson["source"], lesson["source_certificate"])
    require(lesson["source_bindings"] == source_lesson["source_bindings"],
            "lesson steps do not bind the proved source roles")
    check_certificate(spec, cert)
    bindings = {"P1": {"native_fact_ids": cert["disputed"]},
                "P2": {"edge_marks": [e["mark"] for e in cert["equalities"]]},
                "P3": {"classes": dict(zip(cert["block_marks"], cert["blocks"]))},
                "P5": {"native_map": spec["facts"], "decoding": "x=u+(v-u)h"}}
    if cert["independent"]:
        bindings["P4"] = {"status": "applies", "residual": "full cube"}
    else:
        bindings["P4"] = {"status": "premise fails", "native_witness": cert["failed_free_switch"]}
        bindings["replacement"] = {"rule": "CHECK_RESIDUAL", "premise":
                                   cert.get("quotient", cert.get("quotient_relation")),
                                   "conclusion": "P5 applies exactly when this relation is satisfied"}
    return {"version": VERSION, "bindings": bindings,
            "nontrivial_equality_in_both": bool(source_lesson["source_bindings"]["P2"] and cert["equalities"]),
            "literal_reused_steps": ["P1", "P2", "P3", "P5"]
            + (["P4"] if cert["independent"] else [])}


def normalize_request(spec, cert, pins):
    require(isinstance(pins, dict), "pins must be native fact->Boolean value")
    pos = {x: i for i, x in enumerate(cert["disputed"])}
    block_of = {x: j for j, g in enumerate(cert["blocks"]) for x in g}
    fixed = {}
    first_pin = {}
    conflicts = []
    for k, value in sorted(pins.items()):
        require(k in spec["u"] and type(value) is int and value in (0, 1), "bad native pin")
        if k not in pos:
            if value != spec["u"][k]:
                conflicts.append({"kind": "agreed_fact", "fact": k})
        else:
            h = int(value == spec["v"][k])
            b = block_of[k]
            if b in fixed and fixed[b] != h:
                conflicts.append({"kind": "equality_path", "block": cert["block_marks"][b],
                                  "first_fact": first_pin[b], "first_switch_value": fixed[b],
                                  "fact": k, "requested_switch_value": h})
            fixed[b] = h
            first_pin[b] = k
    return fixed, conflicts


def quotient_allowed(cert, q):
    if cert["mode"] == "linear":
        return all(sum(a * b for a, b in zip(row, q)) == 0 for row in cert["quotient"])
    return list(q) in cert["quotient_relation"]


def expand_classes(cert, q):
    bits = {x: q[j] for j, group in enumerate(cert["blocks"]) for x in group}
    return [bits[x] for x in cert["disputed"]]



def read_from_marks(spec, cert, pins):
    """A local reader, run before search. No source solving or enumeration.

    It uses P2, zero residuals, and one-unknown/bounds arithmetic at displayed J
    gates. Unsupported coupled decisions return undetermined, never a guess.
    """
    fixed, conflicts = normalize_request(spec, cert, pins)
    trace = [{"rule": "P2", "fixed_classes": {cert["block_marks"][i]: value
                                              for i, value in sorted(fixed.items())}}]
    if conflicts:
        trace.append({"rule": "P2-conflict", "conflicts": conflicts})
        return {"status": "unsat", "trace": trace}
    gates = cert.get("residual_gates", [])
    if cert["mode"] != "linear" and not cert["independent"]:
        return {"status": "undetermined", "trace": trace,
                "reason": "this reader has no local instruction for a non-cube finite relation"}
    changed = True
    while changed:
        changed = False
        for gate in gates:
            row = list(map(F, gate["coefficients"]))
            constant = sum(row[i] * value for i, value in fixed.items())
            unknown = [(i, a) for i, a in enumerate(row) if a and i not in fixed]
            lower = constant + sum(min(F(0), a) for i, a in unknown)
            upper = constant + sum(max(F(0), a) for i, a in unknown)
            if not (lower <= 0 <= upper):
                trace.append({"rule": "J-bounds-contradiction", "mark": gate["mark"],
                              "lower": str(lower), "upper": str(upper)})
                return {"status": "unsat", "trace": trace}
            if len(unknown) == 1:
                i, coefficient = unknown[0]
                value = -constant / coefficient
                if value not in (0, 1):
                    trace.append({"rule": "J-nonboolean", "mark": gate["mark"],
                                  "class": cert["block_marks"][i], "required": str(value)})
                    return {"status": "unsat", "trace": trace}
                fixed[i] = int(value)
                trace.append({"rule": "J-one-unknown", "mark": gate["mark"],
                              "constant": str(constant), "coefficient": str(coefficient),
                              "class": cert["block_marks"][i], "value": int(value)})
                changed = True
    q = [fixed.get(i, 0) for i in range(len(cert["blocks"]))]
    # A proposed assignment is checked; no alternative assignment is searched.
    if not quotient_allowed(cert, q):
        return {"status": "undetermined", "trace": trace,
                "reason": "multiple unresolved coupled choices need another local instruction"}
    trace.append({"rule": "P4" if cert["independent"] else "J-satisfied", "quotient": q})
    native = decode(spec, cert["disputed"], expand_classes(cert, q))
    trace.append({"rule": "P5", "native_fact_count": len(native)})
    return {"status": "sat", "trace": trace, "quotient": q, "native_facts": native,
            "native_object": native_readback(spec, native)}


def check_reading(spec, cert, pins, reading):
    """Replay local reader proof; this function neither searches nor solves."""
    check_certificate(spec, cert)
    fixed, conflicts = normalize_request(spec, cert, pins)
    trace = reading["trace"]
    require(bool(trace) and trace[0] == {"rule": "P2", "fixed_classes":
                                      {cert["block_marks"][i]: value for i, value in sorted(fixed.items())}},
            "incorrect initial propagation")
    block_no = {mark: i for i, mark in enumerate(cert["block_marks"])}
    gate_by_mark = {g["mark"]: list(map(F, g["coefficients"])) for g in cert.get("residual_gates", [])}
    contradiction, selected, decoded = False, False, False
    for step in trace[1:]:
        rule = step["rule"]
        require(not contradiction and not decoded, "steps after terminal inference")
        require(not selected or rule == "P5", "selection must be followed by native readback")
        if rule == "P2-conflict":
            require(bool(conflicts) and step["conflicts"] == conflicts, "false path conflict")
            contradiction = True
        elif rule.startswith("J-") and rule != "J-satisfied":
            require(not conflicts, "ignored pin conflict")
            row = gate_by_mark[step["mark"]]
            constant = sum(row[i] * value for i, value in fixed.items())
            unknown = [(i, a) for i, a in enumerate(row) if a and i not in fixed]
            if rule == "J-bounds-contradiction":
                lower = constant + sum(min(F(0), a) for i, a in unknown)
                upper = constant + sum(max(F(0), a) for i, a in unknown)
                require(step["lower"] == str(lower) and step["upper"] == str(upper)
                        and not (lower <= 0 <= upper), "false gate interval contradiction")
                contradiction = True
            else:
                require(len(unknown) == 1, "single-unknown rule needs one unknown")
                i, coefficient = unknown[0]
                value = -constant / coefficient
                require(block_no[step["class"]] == i, "wrong gate coordinate")
                if rule == "J-nonboolean":
                    require(value not in (0, 1) and step["required"] == str(value), "false Boolean impossibility")
                    contradiction = True
                else:
                    require(rule == "J-one-unknown" and value in (0, 1)
                            and step["value"] == value and step["constant"] == str(constant)
                            and step["coefficient"] == str(coefficient), "false one-unknown inference")
                    fixed[i] = int(value)
        elif rule in ("P4", "J-satisfied"):
            require(not conflicts and not selected, "invalid selection order")
            require(rule != "P4" or cert["independent"], "P4 lacks its full-cube premise")
            q = step["quotient"]
            require(len(q) == len(cert["blocks"]) and all(type(x) is int and x in (0, 1) for x in q),
                    "bad reader selection")
            require(all(q[i] == value for i, value in fixed.items()) and quotient_allowed(cert, q),
                    "reader selection fails a residual obligation")
            require(reading.get("quotient") == q, "reader quotient differs from selected bits")
            selected = True
        elif rule == "P5":
            require(selected, "decode precedes a justified selection")
            native = decode(spec, cert["disputed"], expand_classes(cert, reading["quotient"]))
            require(reading["native_facts"] == native and step["native_fact_count"] == len(native),
                    "reader native readback is false")
            require(reading["native_object"] == native_readback(spec, native)
                    and not violations(native_laws(spec), native), "reader recovered illegal native interpretation")
            decoded = True
        else:
            raise ValueError("unsupported reader proof rule " + rule)
    require((reading["status"] == "unsat" and contradiction)
            or (reading["status"] == "sat" and decoded)
            or (reading["status"] == "undetermined" and not contradiction and not selected),
            "reader terminal status lacks a proof")
    return {"checked": True, "status": reading["status"], "proof_steps": len(trace)}


def solve_request(spec, cert, pins):
    """Generic quotient search; independent case uses direct propagation only."""
    check_certificate(spec, cert)
    fixed, conflicts = normalize_request(spec, cert, pins)
    decision = {"version": VERSION, "pins": pins}
    if conflicts:
        decision.update(status="unsat", reason="pin conflict", conflicts=conflicts)
        return decision
    k = len(cert["blocks"])
    q = [fixed.get(i, 0) for i in range(k)]
    if not cert["independent"]:
        free = [i for i in range(k) if i not in fixed]
        examined = 0
        answer = None
        for bits in itertools.product((0, 1), repeat=len(free)):
            examined += 1
            trial = q.copy()
            for i, bit in zip(free, bits):
                trial[i] = bit
            if quotient_allowed(cert, trial):
                answer = trial
                break
        if answer is None:
            decision.update(status="unsat", reason="exhausted quotient", free_blocks=free,
                            checked_completions=examined)
            return decision
        q = answer
    h = expand_classes(cert, q)
    native = decode(spec, cert["disputed"], h)
    decision.update(status="sat", quotient=q, switch=h, native_facts=native,
                    native_object=native_readback(spec, native))
    return decision


def check_decision(spec, cert, decision):
    check_certificate(spec, cert)
    require(decision["version"] == VERSION, "unknown decision version")
    fixed, conflicts = normalize_request(spec, cert, decision["pins"])
    if decision["status"] == "sat":
        q = decision["quotient"]
        require(len(q) == len(cert["blocks"]) and all(type(v) is int and v in (0, 1) for v in q),
                "bad quotient assignment")
        require(all(q[i] == value for i, value in fixed.items()) and not conflicts, "pins not met")
        require(quotient_allowed(cert, q), "residual obligation fails")
        h = expand_classes(cert, q)
        native = decode(spec, cert["disputed"], h)
        require(decision["switch"] == h and decision["native_facts"] == native,
                "incorrect native recovery")
        require(not violations(native_laws(spec), native), "recovered interpretation violates a law")
        require(decision["native_object"] == native_readback(spec, native), "wrong readback")
    elif decision["status"] == "unsat":
        if decision["reason"] == "pin conflict":
            require(bool(conflicts) and decision["conflicts"] == conflicts, "false pin conflict")
        else:
            require(decision["reason"] == "exhausted quotient" and not conflicts, "bad failure reason")
            free = [i for i in range(len(cert["blocks"])) if i not in fixed]
            require(decision["free_blocks"] == free
                    and decision["checked_completions"] == 2 ** len(free), "incomplete exhaustion")
            for bits in itertools.product((0, 1), repeat=len(free)):
                q = [fixed.get(i, 0) for i in range(len(cert["blocks"]))]
                for i, bit in zip(free, bits):
                    q[i] = bit
                require(not quotient_allowed(cert, q), "a native completion exists")
    else:
        raise ValueError("unknown decision status")
    return {"checked": True, "status": decision["status"]}



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("produce", help="derive and check an exchange diagram")
    build.add_argument("source")
    build.add_argument("certificate")
    build.add_argument("--mode", choices=("auto", "linear", "exact"), default="auto")
    build.add_argument("--html", help="write an interactive diagram")
    build.add_argument("--lesson", help="bind a checked donor lesson to the recipient")
    lesson = commands.add_parser("lesson", help="record a source interpretation of the exchange rules")
    lesson.add_argument("source")
    lesson.add_argument("certificate")
    lesson.add_argument("output")
    check = commands.add_parser("check", help="check the certificate against the source laws")
    check.add_argument("source")
    check.add_argument("certificate")
    check.add_argument("--decision")
    check.add_argument("--lesson", help="source lesson for checking a transport")
    check.add_argument("--transport", help="recipient's interpretation of the lesson")
    for name in ("solve", "read-pins", "check-reading"):
        command = commands.add_parser(name)
        command.add_argument("source")
        command.add_argument("certificate")
        command.add_argument("pins")
        command.add_argument("result")
    cut = commands.add_parser("interfaces", help="find lossless splits and test dropping a boundary bit")
    cut.add_argument("source")
    cut.add_argument("output")

    args = parser.parse_args()
    spec = read(args.source)
    if args.command == "interfaces":
        from interfaces import discover
        result = discover(spec)
        save(args.output, result)
        return {"separators": len(result["complete_separator_search"])}
    if args.command == "produce":
        cert = produce(spec, args.mode)
        report = check_certificate(spec, cert)
        binding = transport(read(args.lesson), spec, cert) if args.lesson else None
        if args.html:
            from drawing import write_diagram
            write_diagram(spec, cert, args.html, binding)
        save(args.certificate, cert)
        if binding is not None:
            save(args.certificate + ".transport.json", binding)
        return report
    cert = read(args.certificate)
    if args.command == "lesson":
        save(args.output, build_lesson(spec, cert))
        return {"lesson": args.output}
    if args.command == "check":
        report = check_certificate(spec, cert)
        if args.decision:
            report["decision"] = check_decision(spec, cert, read(args.decision))
        require(bool(args.lesson) == bool(args.transport), "supply both a lesson and its transport")
        if args.lesson:
            require(read(args.transport) == transport(read(args.lesson), spec, cert),
                    "transport does not justify these roles in the recipient")
            report["transport"] = "valid"
        return report
    pins = read(args.pins)
    if args.command == "check-reading":
        return check_reading(spec, cert, pins, read(args.result))
    if args.command == "read-pins":
        check_certificate(spec, cert)
        reading = read_from_marks(spec, cert, pins)
        report = check_reading(spec, cert, pins, reading)
        save(args.result, reading)
        return report
    decision = solve_request(spec, cert, pins)
    report = check_decision(spec, cert, decision)
    save(args.result, decision)
    return report


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError, OSError) as error:
        sys.exit(str(error))
