#!/usr/bin/env python3
"""Exact, exhaustive one-parameter dynamic proof repair. See SCHEMA.md.

No theorem names are consulted.  All bounds describe the declared finite
certificate grammar; a resource limit never produces an impossibility claim.
"""
from fractions import Fraction
from itertools import product, combinations
import argparse
import json
import sys

import arith as A


class Invalid(ValueError):
    pass


class Inconclusive(Exception):
    pass


DEFAULTS = {"max_nodes": 1, "max_branches": 1, "max_programs": 10000,
            "max_repairs": 100000, "max_cells": 1000, "max_steps": 200000}
ZERO, ONE, X = A.poly([0]), A.poly([1]), A.poly([0, 1])
RELS = {"eq", "ne", "lt", "le", "gt", "ge"}


def exact_input(value):
    if isinstance(value, float):
        raise Invalid("floating-point input is forbidden")
    if isinstance(value, dict):
        for v in value.values():
            exact_input(v)
    elif isinstance(value, list):
        for v in value:
            exact_input(v)


def rational(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise Invalid("expected an integer or rational string")
    if isinstance(value, str):
        pieces = value.split("/")
        if len(pieces) not in (1, 2) or any(not p.lstrip("+-").isdigit() for p in pieces):
            raise Invalid("rational strings must have integer numerator/denominator")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as e:
        raise Invalid("invalid rational") from e


def conj(*fs):
    fs = tuple(f for f in fs if f is not True)
    if any(f is False for f in fs):
        return False
    return True if not fs else fs[0] if len(fs) == 1 else ("and", *fs)


def rf(n, d=ONE):
    """Cancel algebraic fractions; definedness is retained by the caller."""
    n, d = A.poly(n), A.poly(d)
    if d == ZERO:
        return ZERO, ONE
    g = A.gcd_poly(n, d)
    n, _ = A.divmod_poly(n, g)
    d, _ = A.divmod_poly(d, g)
    scale = d[-1]
    return tuple(c / scale for c in n), tuple(c / scale for c in d)


def expr(e, env):
    """Return (rational function, all syntactic division obligations)."""
    if isinstance(e, (str, int)) and not isinstance(e, bool):
        return (A.poly([rational(e)]), ONE), []
    if not isinstance(e, list) or not e:
        raise Invalid("invalid expression")
    op = e[0]
    if op == "var" and len(e) == 2:
        if e[1] not in env:
            raise Invalid("undeclared variable: " + str(e[1]))
        return env[e[1]], []
    if op == "neg" and len(e) == 2:
        (n, d), conditions = expr(e[1], env)
        return (A.neg(n), d), conditions
    if op == "pow" and len(e) == 3:
        if type(e[2]) is not int or e[2] < 0:
            raise Invalid("powers must be nonnegative integers")
        (n, d), conditions = expr(e[1], env)
        return rf(A.power(n, e[2]), A.power(d, e[2])), conditions
    if op not in {"add", "sub", "mul", "div"} or len(e) != 3:
        raise Invalid("invalid expression operator")
    (n, d), left = expr(e[1], env)
    (m, f), right = expr(e[2], env)
    conditions = left + right
    if op == "add":
        return rf(A.add(A.mul(n, f), A.mul(m, d)), A.mul(d, f)), conditions
    if op == "sub":
        return rf(A.sub(A.mul(n, f), A.mul(m, d)), A.mul(d, f)), conditions
    if op == "mul":
        return rf(A.mul(n, m), A.mul(d, f)), conditions
    return rf(A.mul(n, f), A.mul(d, m)), conditions + [("ne", m)]


def formula(f, env):
    """Strict formula semantics: undefined expressions invalidate any Boolean form."""
    def rec(q):
        if type(q) is bool:
            return q, []
        if not isinstance(q, list) or not q:
            raise Invalid("invalid formula")
        op = q[0]
        if op in {"and", "or"}:
            parts = [rec(v) for v in q[1:]]
            return (op, *(p[0] for p in parts)), [d for p in parts for d in p[1]]
        if op == "not" and len(q) == 2:
            value, conditions = rec(q[1])
            return ("not", value), conditions
        if op in RELS and len(q) == 3:
            (n, d), ds = expr(["sub", q[1], q[2]], env)
            return (op, A.mul(n, d)), ds
        raise Invalid("invalid formula operator")
    f, ds = rec(f)
    return conj(*ds, f)


def hypothesis_formula(f, atoms):
    if type(f) is bool:
        return f
    if not isinstance(f, list) or not f:
        raise Invalid("unapproved hypothesis syntax")
    if f[0] == "atom" and len(f) == 2 and f[1] in atoms:
        return atoms[f[1]]
    if f[0] in {"and", "or"}:
        return [f[0], *(hypothesis_formula(p, atoms) for p in f[1:])]
    if f[0] == "not" and len(f) == 2:
        return ["not", hypothesis_formula(f[1], atoms)]
    raise Invalid("unapproved hypothesis syntax")


def polynomial_syntax(tree):
    if isinstance(tree, list):
        if tree and tree[0] == "div":
            return False
        return all(polynomial_syntax(t) for t in tree)
    return True


def collect(f):
    if type(f) is bool:
        return set()
    if f[0] in RELS:
        return {f[1]} if len(f[1]) > 1 else set()
    return set().union(*(collect(v) for v in f[1:]))


def holds(f, cad, i):
    if type(f) is bool:
        return f
    op = f[0]
    if op == "and":
        return all(holds(v, cad, i) for v in f[1:])
    if op == "or":
        return any(holds(v, cad, i) for v in f[1:])
    if op == "not":
        return not holds(f[1], cad, i)
    s = cad.sign(f[1], i)
    return {"eq": s == 0, "ne": s != 0, "lt": s < 0,
            "le": s <= 0, "gt": s > 0, "ge": s >= 0}[op]


def powerset(names):
    for n in range(len(names) + 1):
        yield from combinations(names, n)


def key(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


class Solver:
    def __init__(self, spec):
        exact_input(spec)
        if not isinstance(spec, dict) or spec.get("schema") != "q115-v1":
            raise Invalid("expected schema q115-v1")
        self.s = spec
        self.r1_candidates = spec.get("r1_candidates", "weakest")
        if self.r1_candidates not in ("weakest", "all_successful"):
            raise Invalid("r1_candidates must be weakest or all_successful")
        for field in ("axioms", "terminals", "constructors", "hypothesis_atoms", "guards", "limits"):
            value = spec.get(field, {})
            if not isinstance(value, dict) or any(not isinstance(k, str) or not k for k in value):
                raise Invalid(field + " must be a dictionary with nonempty string identifiers")
        if not isinstance(spec.get("hypotheses", []), list):
            raise Invalid("hypotheses must be a list")
        if spec.get("candidate") is not None and (not isinstance(spec["candidate"], dict)
                                                  or set(spec["candidate"]) != {"nodes"}):
            raise Invalid("candidate must be a dictionary or null")
        pars = spec.get("parameters")
        if not isinstance(pars, list) or not pars:
            raise Invalid("parameters must be a nonempty list")
        if len(pars) != 1:
            raise Inconclusive("only one real parameter is implemented")
        if not isinstance(pars[0], str) or not pars[0] or pars[0] == "out":
            raise Invalid("invalid parameter name")
        self.env = {pars[0]: (X, ONE)}
        self.limits = dict(DEFAULTS)
        for k, v in spec.get("limits", {}).items():
            if k not in self.limits or type(v) is not int or v < (0 if k == "max_branches" else 1):
                raise Invalid("invalid resource or grammar bound")
            self.limits[k] = v
        self.steps = 0
        self.base = formula(spec["base_domain"], self.env)
        self.axioms = {k: formula(v, self.env) for k, v in spec.get("axioms", {}).items()}
        self.claim = formula(spec["claim"], self.env)
        # Validate the witness contract even when no program can be generated.
        formula(spec.get("witness_condition", True), dict(self.env, out=(X, ONE)))
        self.terminals = {}
        for k, v in spec.get("terminals", {}).items():
            if not polynomial_syntax(v):
                raise Invalid("terminal expressions must be polynomial")
            self.terminals[k] = expr(v, self.env)[0]
        self.constructors = spec["constructors"]
        if not isinstance(self.constructors, dict):
            raise Invalid("constructors must be a dictionary")
        for name, c in self.constructors.items():
            if (not isinstance(name, str) or not isinstance(c, dict) or
                    not {"args", "value"} <= set(c) or not set(c) <= {"args", "value", "requires"}):
                raise Invalid("invalid constructor")
            args = c["args"]
            if not isinstance(args, list) or len(set(args)) != len(args) or any(
                    not isinstance(a, str) or not a or a in self.env or a == "out" for a in args):
                raise Invalid("invalid formal arguments")
            # Validate even unused constructor syntax without trusting a theorem label.
            dummy = dict(self.env, **{a: (X, ONE) for a in args})
            expr(c["value"], dummy)
            formula(c.get("requires", True), dummy)
        self.policies = spec["policies"]
        if not isinstance(self.policies, list) or not self.policies:
            raise Invalid("at least one policy is required")
        seen, prev = set(), None
        for p in self.policies:
            if not isinstance(p, dict) or set(p) != {"id", "constructors"}:
                raise Invalid("each policy must be a dictionary")
            ident = p["id"]
            ops = p["constructors"]
            if not isinstance(ops, list) or any(not isinstance(o, str) for o in ops):
                raise Invalid("policy constructors must be a list of identifiers")
            if not isinstance(ident, str) or not ident or ident in seen or len(set(ops)) != len(ops):
                raise Invalid("invalid policy")
            ops = set(ops)
            if not ops <= self.constructors.keys() or (prev is not None and not prev < ops):
                raise Invalid("policies must form a strict constructor-subset chain")
            prev = ops
            seen.add(ident)
        self.power = {p["id"]: set(p["constructors"]) for p in self.policies}
        self.base_policy = self.policies[0]["id"]
        self.all_ops = self.power[self.policies[-1]["id"]]
        self.guards = {}
        for k, g in spec.get("guards", {}).items():
            if not polynomial_syntax(g):
                raise Invalid("guard definitions must be polynomial")
            self.guards[k] = formula(g, self.env)
        self.hyps = []
        atom_syntax = spec.get("hypothesis_atoms", {})
        for f in atom_syntax.values():
            if not polynomial_syntax(f):
                raise Invalid("hypothesis atom definitions must be polynomial")
            formula(f, self.env)
        names = set()
        for h in spec.get("hypotheses", []):
            if not isinstance(h, dict) or set(h) != {"id", "formula"}:
                raise Invalid("each hypothesis must be a dictionary")
            if not isinstance(h.get("id"), str) or not h["id"] or h["id"] in names:
                raise Invalid("hypothesis IDs must be unique strings")
            names.add(h["id"])
            try:
                compiled = formula(hypothesis_formula(h["formula"], atom_syntax), self.env)
                self.hyps.append((h["id"], compiled))
            except (Invalid, KeyError, TypeError):
                self.hyps.append((h["id"], None))
        self.candidate = None
        if spec.get("candidate") is not None:
            self.candidate = self.compile_program(spec["candidate"]["nodes"])

    def tick(self, n=1):
        self.steps += n
        if self.steps > self.limits["max_steps"]:
            raise Inconclusive("finite search operation budget exhausted")

    def compile_program(self, nodes):
        if not isinstance(nodes, list) or not nodes:
            raise Invalid("a program must have at least one constructor node")
        values, conditions, ops = [], [], set()
        for index, node in enumerate(nodes):
            self.tick()
            if not isinstance(node, dict) or set(node) != {"op", "args"}:
                raise Invalid("each node must be a dictionary")
            op = node["op"]
            if op not in self.constructors:
                raise Invalid("unknown constructor")
            c = self.constructors[op]
            refs = node["args"]
            if not isinstance(refs, list) or len(refs) != len(c["args"]):
                raise Invalid("constructor arity mismatch")
            args = []
            for ref in refs:
                if isinstance(ref, dict) and set(ref) == {"terminal"} and ref["terminal"] in self.terminals:
                    args.append(self.terminals[ref["terminal"]])
                elif (isinstance(ref, dict) and set(ref) == {"node"} and
                      type(ref["node"]) is int and 0 <= ref["node"] < index):
                    args.append(values[ref["node"]])
                else:
                    raise Invalid("node references must point to terminals or strictly earlier nodes")
            env = dict(self.env)
            env.update(zip(c["args"], args))
            value, ds = expr(c["value"], env)
            conditions.extend(ds)
            conditions.append(formula(c.get("requires", True), env))
            values.append(value)
            ops.add(op)
        defined = conj(*conditions)
        env = dict(self.env, out=values[-1])
        valid = conj(defined, self.claim, formula(self.s.get("witness_condition", True), env))
        return {"nodes": nodes, "defined": defined, "valid": valid, "ops": ops}

    @staticmethod
    def live(nodes):
        needed = {len(nodes) - 1}
        for i in range(len(nodes) - 1, -1, -1):
            if i in needed:
                needed.update(r["node"] for r in nodes[i]["args"] if "node" in r)
        return len(needed) == len(nodes)

    def enumerate_programs(self):
        result = []
        terms = [{"terminal": t} for t in sorted(self.terminals)]
        def rec(nodes, length):
            self.tick()
            if len(nodes) == length:
                if self.live(nodes):
                    if len(result) >= self.limits["max_programs"]:
                        raise Inconclusive("max_programs exhausted before complete enumeration")
                    p = self.compile_program(nodes)
                    p["id"] = "p" + str(len(result))
                    p["policy"] = next(q["id"] for q in self.policies if p["ops"] <= set(q["constructors"]))
                    result.append(p)
                return
            refs = terms + [{"node": i} for i in range(len(nodes))]
            for op in sorted(self.all_ops):
                for args in product(refs, repeat=len(self.constructors[op]["args"])):
                    rec(nodes + [{"op": op, "args": list(args)}], length)
        for length in range(1, self.limits["max_nodes"] + 1):
            rec([], length)
        return result

    def run(self):
        self.programs = self.enumerate_programs()
        forms = [self.base, self.claim, *self.axioms.values(), *self.guards.values()]
        forms.extend(f for _, f in self.hyps if f is not None)
        for p in self.programs + ([self.candidate] if self.candidate is not None else []):
            forms.extend([p["defined"], p["valid"]])
        polys = set().union(*(collect(f) for f in forms))
        self.cad = A.CAD(sorted(polys), max_steps=self.limits["max_steps"])
        self.n = len(self.cad.cells)
        if self.n > self.limits["max_cells"]:
            raise Inconclusive("max_cells exhausted")
        self.universe = set(range(self.n))
        self.cache = {}
        def mask(f):
            if f not in self.cache:
                self.tick(self.n)
                self.cache[f] = {i for i in range(self.n) if holds(f, self.cad, i)}
            return self.cache[f]
        self.mask = mask
        self.base_mask, self.claim_mask = mask(self.base), mask(self.claim)
        self.axiom_masks = {k: mask(v) for k, v in self.axioms.items()}
        self.domain = set(self.base_mask)
        for m in self.axiom_masks.values():
            self.domain &= m
        if self.dimension(self.domain) < 1:
            raise Inconclusive("positive-dimensional premise domain required by this anti-vacuity profile")
        for p in self.programs + ([self.candidate] if self.candidate is not None else []):
            p["dm"], p["vm"] = mask(p["defined"]), mask(p["valid"])
        self.guard_masks = {k: mask(f) for k, f in self.guards.items()}
        hrecords, hmap, successful = [], {}, []
        candidate_valid = self.candidate["vm"] if self.candidate is not None else set()
        for ident, f in self.hyps:
            self.tick()
            hset = mask(f) if f is not None else set()
            retained = self.domain & hset
            reason = None
            if f is None:
                reason = "UNAPPROVED_SYNTAX"
            elif not retained:
                reason = "EMPTY"
            elif self.dimension(retained) == 0:
                reason = "ZERO_DIMENSION"
            elif self.dimension(retained) < self.dimension(self.domain):
                reason = "DIMENSION_LOSS"
            elif retained == self.domain:
                reason = "NO_RESTRICTION"
            elif (self.domain & self.claim_mask) and (self.domain - self.claim_mask) and retained == self.domain & self.claim_mask:
                reason = "CONCLUSION_EQUIVALENT"
            success = (reason is None and self.candidate is not None and
                       self.candidate["ops"] <= self.power[self.base_policy] and retained <= candidate_valid)
            record = {"id": ident, "cells": sorted(retained), "status": "ADMISSIBLE" if reason is None else "REJECTED",
                      "reason": reason, "success": success, "counterexample_cells": sorted(retained - candidate_valid)}
            hrecords.append(record)
            hmap[ident] = hset
            if success:
                successful.append(record)
        maximal = []
        for r in successful:
            for q in successful:
                self.tick()
                if set(r["cells"]) < set(q["cells"]):
                    break
            else:
                maximal.append(r)
        repairs = []
        def add_recipe(family, hyp, programs, guards, coverage, good, policy):
            for support in self.minimal_supports(good):
                if len(repairs) >= self.limits["max_repairs"]:
                    raise Inconclusive("max_repairs exhausted")
                repairs.append({"family": family, "hypothesis": hyp, "programs": programs, "guards": guards,
                                "coverage_cells": sorted(coverage), "loss_cells": sorted(self.domain - coverage),
                                "branches": len(guards), "policy": policy, "axiom_support": list(support)})
        hypothesis_candidates = successful if self.r1_candidates == "all_successful" else maximal
        for h in hypothesis_candidates:
            # Outside H the implication is vacuous, not a lost-domain support requirement.
            good = (self.universe - hmap[h["id"]]) | candidate_valid
            add_recipe("R1", h["id"], ["candidate"], [], set(h["cells"]), good, self.base_policy)
        base_programs = [p for p in self.programs if p["ops"] <= self.power[self.base_policy]]
        guard_names = sorted(self.guards)
        for count in range(1, self.limits["max_branches"] + 1):
            self.tick()
            for guards in product(guard_names, repeat=count):
                self.tick()
                rest, regions = set(self.universe), []
                for g in guards:
                    self.tick()
                    regions.append(rest & self.guard_masks[g])
                    rest -= self.guard_masks[g]
                regions.append(rest)
                if any(not (r & self.domain) for r in regions):
                    continue
                for ps in product(base_programs, repeat=count + 1):
                    self.tick()
                    good = set().union(*(r & p["vm"] for r, p in zip(regions, ps)))
                    if self.domain <= good:
                        add_recipe("R2", None, [p["id"] for p in ps], list(guards), self.domain, good, self.base_policy)
        for p in self.programs:
            if self.domain <= p["vm"]:
                add_recipe("R3", None, [p["id"]], [], self.domain, p["vm"], p["policy"])
        frontier = []
        for r in repairs:
            self.tick()
            if not any(self.dominates(q, r) for q in repairs):
                frontier.append(r)
        refutation = self.domain - self.claim_mask
        deg = self.domain - self.candidate["dm"] if self.candidate is not None else set()
        gap = self.domain & self.claim_mask & self.candidate["dm"] - candidate_valid if self.candidate is not None else set()
        valid = self.domain & candidate_valid
        semantic_obstruction = bool(refutation) and all(
            r["status"] == "REJECTED" or bool(set(r["cells"]) & refutation) for r in hrecords)
        obstruction = None if frontier else {
            "kind": "SEMANTIC_VOCABULARY" if semantic_obstruction else "FINITE_GRAMMAR",
            "scope": {"max_nodes": self.limits["max_nodes"], "max_branches": self.limits["max_branches"]}}
        drags = self.make_drags(refutation, deg, gap, valid)
        return {"schema": "q115-certificate-v1", "status": "CERTIFIED", "cells": self.cad.json_cells(),
                "domain_cells": sorted(self.domain), "claim_cells": sorted(self.claim_mask),
                "candidate": self.serialize_program(self.candidate, candidate=True) if self.candidate is not None else None,
                "programs": [self.serialize_program(p) for p in self.programs], "hypotheses": hrecords,
                "diagnosis": {"refutation_cells": sorted(refutation), "singularity_cells": sorted(deg),
                              "proof_failure_cells": sorted(gap), "valid_cells": sorted(valid),
                              "overlap_cells": sorted(refutation & deg)},
                "r1_maximal": sorted(r["id"] for r in maximal), "frontier": sorted(frontier, key=key),
                "obstruction": obstruction, "drags": drags,
                "search": {"program_count": len(self.programs), "repair_count": len(repairs)}}

    def dimension(self, mask):
        return -1 if not mask else 1 if any(i % 2 == 0 for i in mask) else 0

    def minimal_supports(self, good):
        result = []
        for support in powerset(sorted(self.axioms)):
            self.tick()
            if any(set(prev) <= set(support) for prev in result):
                continue
            domain = set(self.base_mask)
            for a in support:
                domain &= self.axiom_masks[a]
            if domain <= good:
                result.append(support)
        return result

    def dominates(self, a, b):
        self.tick()
        la, lb = set(a["loss_cells"]), set(b["loss_cells"])
        pa, pb = self.power[a["policy"]], self.power[b["policy"]]
        sa, sb = set(a["axiom_support"]), set(b["axiom_support"])
        return (la <= lb and a["branches"] <= b["branches"] and pa <= pb and sa <= sb and
                (la < lb or a["branches"] < b["branches"] or pa < pb or sa < sb))

    @staticmethod
    def serialize_program(p, candidate=False):
        out = {"nodes": p["nodes"], "defined_cells": sorted(p["dm"]), "valid_cells": sorted(p["vm"])}
        if not candidate:
            out.update(id=p["id"], policy=p["policy"])
        return out

    def locate(self, q):
        for i in range(1, self.n, 2):
            sign = self.cad.sign(A.poly([-q, 1]), i)
            if sign == 0:
                return i
            if sign > 0:
                return i - 1
        return self.n - 1

    def make_drags(self, refutation, deg, gap, valid):
        """Rational affine segments, or certified reasons this witness form cannot work.

        For irrational sections use a rational endpoint beyond the section, and
        record the exact interior event. Closed irrational domain endpoints cannot
        be reached by a rational-coefficient map at rational time 1.
        """
        supplied = self.s.get("start")
        start = rational(supplied) if supplied is not None else None
        if start is not None and self.locate(start) not in valid:
            raise Invalid("supplied start is not a valid candidate instance")
        if start is None:
            choices = [i for i in sorted(valid) if i % 2 == 0]
            if choices:
                start = Fraction(self.cad.sample(choices[0])["value"])
        records = []
        for label, cells in [("SEMANTIC_REFUTATION", refutation), ("CONSTRUCTION_FAILURE", deg), ("PROOF_FAILURE", gap)]:
            for target in sorted(cells):
                rec = {"failure": label, "target_cell": target}
                if start is None:
                    rec.update(kind="NO_VALID_GENERIC_START")
                    records.append(rec)
                    continue
                si = self.locate(start)
                if not set(range(min(si, target), max(si, target) + 1)) <= self.domain:
                    rec.update(kind="DISCONNECTED", start=str(start))
                    records.append(rec)
                    continue
                event = self.cad.sample(target)
                if target % 2 == 0:
                    endpoint = Fraction(event["value"])
                else:
                    # Rational-root extraction uses the rational-root theorem.
                    root = self.rational_section(target)
                    if root is not None:
                        endpoint = root
                        event = {"kind": "rational", "value": str(root)}
                    else:
                        beyond = target + (1 if si < target else -1)
                        if beyond not in self.domain:
                            rec.update(kind="IRRATIONAL_BOUNDARY", start=str(start), event=event)
                            records.append(rec)
                            continue
                        endpoint = Fraction(self.cad.sample(beyond)["value"])
                ei = self.locate(endpoint)
                if not set(range(min(si, ei), max(si, ei) + 1)) <= self.domain:
                    raise AssertionError("interval containment check failed")
                rec.update(kind="SEGMENT", start=str(start), end=str(endpoint),
                           coefficients=[str(start), str(endpoint - start)], event=event,
                           event_at_endpoint=(self.locate(endpoint) == target))
                records.append(rec)
        return records

    def rational_section(self, index):
        # Primitive integer polynomial; candidates p/q are finite divisors.
        from math import gcd, isqrt, lcm
        p = A.poly(self.cad.sample(index)["poly"])
        while p[0] == 0:
            if self.locate(Fraction(0)) == index:
                return Fraction(0)
            p = p[1:]
        common = 1
        for c in p:
            common = lcm(common, c.denominator)
        ints = [int(c * common) for c in p]
        divisor = 0
        for c in ints:
            divisor = gcd(divisor, abs(c))
        ints = [c // divisor for c in ints]
        def divisors(n):
            vals = set()
            for k in range(1, isqrt(abs(n)) + 1):
                self.tick()
                if n % k == 0:
                    vals.add(k)
                    vals.add(abs(n) // k)
            return sorted(vals)
        for a in divisors(ints[0]):
            for b in divisors(ints[-1]):
                for sign in (-1, 1):
                    self.tick()
                    q = Fraction(sign * a, b)
                    if A.evaluate(p, q) == 0 and self.locate(q) == index:
                        return q
        return None


def solve(spec):
    try:
        return Solver(spec).run()
    except (Inconclusive, A.LimitExceeded, RecursionError, MemoryError) as e:
        return {"schema": "q115-certificate-v1", "status": "INCONCLUSIVE", "reason": str(e)}
    except (Invalid, KeyError, TypeError, ValueError, ZeroDivisionError, AttributeError) as e:
        return {"schema": "q115-certificate-v1", "status": "INVALID_INPUT", "reason": str(e)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec")
    parser.add_argument("-o", "--output")
    args = parser.parse_args()
    with open(args.spec, encoding="utf8") as f:
        result = solve(json.load(f))
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)
    return 0 if result["status"] == "CERTIFIED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
