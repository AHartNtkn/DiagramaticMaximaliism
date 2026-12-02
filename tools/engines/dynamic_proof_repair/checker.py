#!/usr/bin/env python3
"""Independent exact verifier for q115-v1 certificates.

This module deliberately imports no code from the search engine.  Polynomial
coefficients are ascending tuples of Fraction; the zero polynomial is ().
All semantic decisions use rational arithmetic and Sturm root counts.
"""
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from math import gcd, isqrt, lcm
import re
import sys


class InputError(ValueError):
    pass


class Unsupported(ValueError):
    pass


class VerificationError(ValueError):
    pass


def rational(value):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, Fraction):
        return value
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value):
        return Fraction(value)
    raise InputError("Expected an integer or rational string")


def polynomial(coefficients):
    a = list(map(rational, coefficients))
    while a and not a[-1]:
        a.pop()
    return tuple(a)


ONE = (Fraction(1),)
VARIABLE = (Fraction(0), Fraction(1))


def padd(a, b):
    n = max(len(a), len(b))
    return polynomial((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                      for i in range(n))


def pneg(a):
    return tuple(-v for v in a)


def psubtract(a, b):
    return padd(a, pneg(b))


def pmultiply(a, b):
    if not a or not b:
        return ()
    c = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return polynomial(c)


def ppow(p, n):
    result = ONE
    while n:
        if n % 2:
            result = pmultiply(result, p)
        p = pmultiply(p, p)
        n //= 2
    return result


def pdivide(a, b):
    a, b = polynomial(a), polynomial(b)
    if not b:
        raise ZeroDivisionError("Polynomial division by zero")
    if len(a) < len(b):
        return (), a
    quotient = [Fraction(0)] * (len(a) - len(b) + 1)
    remainder = list(a)
    while len(remainder) >= len(b):
        shift = len(remainder) - len(b)
        scale = remainder[-1] / b[-1]
        quotient[shift] += scale
        for i, coefficient in enumerate(b):
            remainder[shift + i] -= scale * coefficient
        while remainder and not remainder[-1]:
            remainder.pop()
    return polynomial(quotient), tuple(remainder)


def monic(p):
    p = polynomial(p)
    return tuple(v / p[-1] for v in p) if p else ()


def pgcd(a, b):
    a, b = polynomial(a), polynomial(b)
    while b:
        a, b = b, pdivide(a, b)[1]
    return monic(a)


def derivative(p):
    return polynomial(i * p[i] for i in range(1, len(p)))


def squarefree(p):
    p = monic(p)
    if len(p) <= 1:
        return p
    return monic(pdivide(p, pgcd(p, derivative(p)))[0])


def peval(p, x):
    result = Fraction(0)
    for coefficient in reversed(p):
        result = result * x + coefficient
    return result


def sgn(x):
    return (x > 0) - (x < 0)


@lru_cache(maxsize=20000)
def sturm(p):
    p = squarefree(p)
    if not p:
        return ()
    chain = [p]
    q = derivative(p)
    while q:
        chain.append(q)
        p, q = q, pneg(pdivide(p, q)[1])
        if q:
            scale = abs(q[-1])
            q = tuple(c / scale for c in q)
    return tuple(chain)


def variations(chain, x, infinity=0):
    signs = []
    for p in chain:
        if infinity:
            value = sgn(p[-1])
            if infinity < 0 and (len(p) - 1) % 2:
                value = -value
        else:
            value = sgn(peval(p, x))
        if value:
            signs.append(value)
    return sum(a != b for a, b in zip(signs, signs[1:]))


def root_count(p, lower, upper):
    """Count distinct roots in (lower, upper), with nonroot finite endpoints."""
    p = polynomial(p)
    if not p:
        raise ValueError("Zero polynomial has no finite root count")
    if lower is not None and peval(p, lower) == 0:
        raise ValueError("Root-count lower endpoint is a root")
    if upper is not None and peval(p, upper) == 0:
        raise ValueError("Root-count upper endpoint is a root")
    if lower is not None and upper is not None and lower >= upper:
        raise ValueError("Root interval is not increasing")
    chain = sturm(p)
    left = variations(chain, lower, -1 if lower is None else 0)
    right = variations(chain, upper, 1 if upper is None else 0)
    return left - right


def unique_polynomials(items):
    # Multiplying a nonzero polynomial by a rational does not change its zeros.
    return tuple(sorted(set(monic(p) for p in items), key=lambda p: (len(p), p)))


@dataclass(frozen=True)
class Expression:
    numerator: tuple
    denominator: tuple
    obligations: tuple = ()


def expression(numerator, denominator=ONE, obligations=()):
    numerator, denominator = polynomial(numerator), polynomial(denominator)
    obligations = list(obligations)
    if not denominator:
        obligations.append(())
        return Expression((), ONE, unique_polynomials(obligations))
    d = pgcd(numerator, denominator)
    numerator = pdivide(numerator, d)[0]
    denominator = pdivide(denominator, d)[0]
    scale = denominator[-1]
    return Expression(tuple(v / scale for v in numerator),
                      tuple(v / scale for v in denominator),
                      unique_polynomials(obligations))


def parameter():
    return Expression(VARIABLE, ONE)


def compile_expression(source, environment, polynomial_only=False):
    if not isinstance(source, list):
        return expression((rational(source),))
    if not source or not isinstance(source[0], str):
        raise InputError("Malformed expression")
    op = source[0]
    if op == "var" and len(source) == 2:
        name = source[1]
        if not isinstance(name, str) or name not in environment:
            raise InputError("Unknown expression variable")
        return environment[name]
    arities = {"neg": 1, "add": 2, "sub": 2, "mul": 2, "div": 2, "pow": 2}
    if op not in arities or len(source) != arities[op] + 1:
        raise InputError("Unknown expression operator or arity")
    if polynomial_only and op == "div":
        raise InputError("Division is forbidden in polynomial expressions")
    a = compile_expression(source[1], environment, polynomial_only)
    if op == "neg":
        return expression(pneg(a.numerator), a.denominator, a.obligations)
    if op == "pow":
        n = source[2]
        if type(n) is not int or n < 0:
            raise InputError("Polynomial exponent must be a nonnegative integer")
        return expression(ppow(a.numerator, n), ppow(a.denominator, n), a.obligations)
    b = compile_expression(source[2], environment, polynomial_only)
    requirements = a.obligations + b.obligations
    if op == "mul":
        return expression(pmultiply(a.numerator, b.numerator),
                          pmultiply(a.denominator, b.denominator), requirements)
    if op == "div":
        return expression(pmultiply(a.numerator, b.denominator),
                          pmultiply(a.denominator, b.numerator), requirements + (b.numerator,))
    cross_a = pmultiply(a.numerator, b.denominator)
    cross_b = pmultiply(b.numerator, a.denominator)
    n = padd(cross_a, cross_b) if op == "add" else psubtract(cross_a, cross_b)
    return expression(n, pmultiply(a.denominator, b.denominator), requirements)


RELATIONS = frozenset(("eq", "ne", "lt", "le", "gt", "ge"))


@dataclass(frozen=True)
class Formula:
    body: object
    obligations: tuple = ()


def compile_formula(source, environment, polynomial_only=False):
    if type(source) is bool:
        return Formula(source)
    if not isinstance(source, list) or not source or not isinstance(source[0], str):
        raise InputError("Malformed formula")
    op = source[0]
    if op in ("and", "or"):
        children = [compile_formula(s, environment, polynomial_only) for s in source[1:]]
        return Formula((op,) + tuple(c.body for c in children),
                       unique_polynomials(p for c in children for p in c.obligations))
    if op == "not" and len(source) == 2:
        child = compile_formula(source[1], environment, polynomial_only)
        return Formula(("not", child.body), child.obligations)
    if op in RELATIONS and len(source) == 3:
        a = compile_expression(source[1], environment, polynomial_only)
        b = compile_expression(source[2], environment, polynomial_only)
        numerator = psubtract(pmultiply(a.numerator, b.denominator),
                              pmultiply(b.numerator, a.denominator))
        denominator = pmultiply(a.denominator, b.denominator)
        sign_polynomial = pmultiply(numerator, denominator)
        return Formula((op, sign_polynomial), unique_polynomials(a.obligations + b.obligations))
    raise InputError("Unknown formula operator or arity")


def evaluate_body(body, sign):
    if type(body) is bool:
        return body
    op = body[0]
    if op == "and":
        return all(evaluate_body(child, sign) for child in body[1:])
    if op == "or":
        return any(evaluate_body(child, sign) for child in body[1:])
    if op == "not":
        return not evaluate_body(body[1], sign)
    value = sign(body[1])
    return {"eq": value == 0, "ne": value != 0, "lt": value < 0,
            "le": value <= 0, "gt": value > 0, "ge": value >= 0}[op]


def formula_truth(formula, sign):
    return all(sign(p) != 0 for p in formula.obligations) and evaluate_body(formula.body, sign)


def evaluate_expression(expr, point):
    if any(peval(p, point) == 0 for p in expr.obligations):
        return None
    denominator = peval(expr.denominator, point)
    return peval(expr.numerator, point) / denominator if denominator else None


def evaluate_formula(formula, point):
    return formula_truth(formula, lambda p: sgn(peval(p, point)))


def formula_polynomials(formula):
    result = list(formula.obligations)

    def visit(body):
        if type(body) is bool:
            return
        if body[0] in ("and", "or", "not"):
            for child in body[1:]:
                visit(child)
        else:
            result.append(body[1])

    visit(formula.body)
    return result


def conjunction(*formulas):
    return Formula(("and",) + tuple(f.body for f in formulas),
                   unique_polynomials(p for f in formulas for p in f.obligations))


def expression_defined(expr):
    return Formula(("and",) + tuple(("ne", p) for p in expr.obligations))


def name(value, description):
    if not isinstance(value, str) or not value:
        raise InputError(description + " must be a nonempty string")
    return value


def named_dictionary(value, description):
    if not isinstance(value, dict):
        raise InputError(description + " must be a dictionary")
    for key in value:
        name(key, description + " identifier")
    return value


def reject_floats(value):
    """The exact-input contract applies to every JSON field, including metadata."""
    pending = [value]
    while pending:
        current = pending.pop()
        if isinstance(current, float):
            raise InputError("Floating-point input is forbidden")
        if isinstance(current, dict):
            pending.extend(current.keys())
            pending.extend(current.values())
        elif isinstance(current, (list, tuple)):
            pending.extend(current)


DEFAULT_LIMITS = {"max_nodes": 1, "max_branches": 1, "max_programs": 10000,
                  "max_repairs": 100000, "max_cells": 1000, "max_steps": 200000}


@dataclass
class Program:
    nodes: list
    output: Expression
    defined: Formula
    valid: Formula
    operations: frozenset


class Problem:
    """Independent parser, instantiator, and exhaustive ordered DAG grammar."""

    def __init__(self, spec):
        if not isinstance(spec, dict) or spec.get("schema") != "q115-v1":
            raise InputError("Unknown input schema")
        reject_floats(spec)
        self.r1_candidates = spec.get("r1_candidates", "weakest")
        if self.r1_candidates not in ("weakest", "all_successful"):
            raise InputError("Unknown hypothesis candidate policy")
        for required in ("base_domain", "claim"):
            if required not in spec:
                raise InputError("Missing required input field: " + required)
        parameters = spec.get("parameters")
        if not isinstance(parameters, list) or not parameters:
            raise InputError("parameters must be a nonempty list")
        for p in parameters:
            name(p, "Parameter")
        if len(set(parameters)) != len(parameters) or "out" in parameters:
            raise InputError("Parameter names must be distinct and different from out")
        if len(parameters) != 1:
            raise Unsupported("Only one real parameter is supported")
        self.parameter = parameters[0]
        self.environment = {self.parameter: parameter()}
        self.limits = dict(DEFAULT_LIMITS)
        provided_limits = spec.get("limits", {})
        if not isinstance(provided_limits, dict):
            raise InputError("limits must be a dictionary")
        for key, value in provided_limits.items():
            if key not in DEFAULT_LIMITS:
                raise InputError("Unknown limit")
            if type(value) is not int or value < (0 if key == "max_branches" else 1):
                raise InputError("Invalid limit " + key)
            self.limits[key] = value
        self.base = compile_formula(spec["base_domain"], self.environment)
        raw_axioms = named_dictionary(spec.get("axioms", {}), "axioms")
        self.axioms = {key: compile_formula(raw_axioms[key], self.environment)
                       for key in sorted(raw_axioms)}
        self.domain = conjunction(self.base, *self.axioms.values())
        self.claim = compile_formula(spec["claim"], self.environment)
        self.witness_source = spec.get("witness_condition", True)
        compile_formula(self.witness_source, dict(self.environment, out=parameter()))
        raw_terminals = named_dictionary(spec.get("terminals", {}), "terminals")
        self.terminals = {key: compile_expression(raw_terminals[key], self.environment, True)
                          for key in sorted(raw_terminals)}
        self.constructors = named_dictionary(spec.get("constructors", {}), "constructors")
        for key, definition in self.constructors.items():
            if (not isinstance(definition, dict) or not {"args", "value"} <= set(definition)
                    or not set(definition) <= {"args", "value", "requires"}):
                raise InputError("Malformed constructor " + key)
            args = definition["args"]
            if not isinstance(args, list):
                raise InputError("Constructor args must be a list")
            for arg in args:
                name(arg, "Formal argument")
            if len(set(args)) != len(args) or any(a in (self.parameter, "out") for a in args):
                raise InputError("Formal arguments must be distinct and not reserved")
            environment = dict(self.environment)
            environment.update((a, parameter()) for a in args)
            compile_expression(definition["value"], environment)
            compile_formula(definition.get("requires", True), environment)
        raw_policies = spec.get("policies")
        if not isinstance(raw_policies, list) or not raw_policies:
            raise InputError("At least one policy is required")
        self.policies = []
        previous = None
        policy_ids = set()
        for raw in raw_policies:
            if not isinstance(raw, dict) or set(raw) != {"id", "constructors"}:
                raise InputError("Malformed policy")
            policy_id = name(raw["id"], "Policy identifier")
            operations = raw["constructors"]
            if not isinstance(operations, list) or any(not isinstance(op, str) for op in operations):
                raise InputError("Policy constructors must be a list of names")
            allowed = frozenset(operations)
            if len(allowed) != len(operations) or not allowed <= self.constructors.keys():
                raise InputError("Policy constructors must be distinct and declared")
            if policy_id in policy_ids or (previous is not None and not previous < allowed):
                raise InputError("Policies must be a strictly increasing hierarchy")
            self.policies.append((policy_id, allowed))
            previous = allowed
            policy_ids.add(policy_id)
        raw_atoms = named_dictionary(spec.get("hypothesis_atoms", {}), "hypothesis_atoms")
        self.atoms = {key: compile_formula(raw_atoms[key], self.environment, True)
                      for key in sorted(raw_atoms)}
        raw_hypotheses = spec.get("hypotheses", [])
        if not isinstance(raw_hypotheses, list):
            raise InputError("hypotheses must be a list")
        self.hypotheses = []
        hypothesis_ids = set()
        for raw in raw_hypotheses:
            if not isinstance(raw, dict) or set(raw) != {"id", "formula"}:
                raise InputError("Malformed hypothesis record")
            hid = name(raw["id"], "Hypothesis identifier")
            if hid in hypothesis_ids:
                raise InputError("Duplicate hypothesis identifier")
            hypothesis_ids.add(hid)
            try:
                formula = self.compile_hypothesis(raw["formula"])
            except InputError:
                formula = None
            self.hypotheses.append((hid, formula))
        raw_guards = named_dictionary(spec.get("guards", {}), "guards")
        self.guards = {key: compile_formula(raw_guards[key], self.environment, True)
                       for key in sorted(raw_guards)}
        self.candidate = None
        if "candidate" in spec and spec["candidate"] is not None:
            self.candidate = self.compile_program(spec["candidate"], require_live=False)
        self.start = rational(spec["start"]) if "start" in spec else None
        if self.start is not None and (self.candidate is None
                                       or not evaluate_formula(self.domain, self.start)
                                       or not evaluate_formula(self.candidate.valid, self.start)):
            raise InputError("Supplied start must satisfy D and candidate validity")
        self.programs = list(self.enumerate_programs())

    def compile_hypothesis(self, source):
        if type(source) is bool:
            return Formula(source)
        if not isinstance(source, list) or not source or not isinstance(source[0], str):
            raise InputError("Unapproved hypothesis syntax")
        op = source[0]
        if op == "atom" and len(source) == 2 and isinstance(source[1], str) and source[1] in self.atoms:
            return self.atoms[source[1]]
        if op in ("and", "or"):
            children = [self.compile_hypothesis(s) for s in source[1:]]
            return Formula((op,) + tuple(c.body for c in children),
                           unique_polynomials(p for c in children for p in c.obligations))
        if op == "not" and len(source) == 2:
            child = self.compile_hypothesis(source[1])
            return Formula((op, child.body), child.obligations)
        raise InputError("Unapproved hypothesis syntax")

    @staticmethod
    def live(nodes):
        used = {len(nodes) - 1}
        for index in range(len(nodes) - 1, -1, -1):
            if index in used:
                used.update(ref["node"] for ref in nodes[index]["args"] if "node" in ref)
        return len(used) == len(nodes)

    def compile_program(self, source, require_live=True):
        if not isinstance(source, dict) or set(source) != {"nodes"} or not isinstance(source["nodes"], list):
            raise InputError("Malformed program")
        nodes = source["nodes"]
        if not nodes:
            raise InputError("Programs must have at least one node")
        outputs, requirements, operations = [], [], set()
        for index, node in enumerate(nodes):
            if not isinstance(node, dict) or set(node) != {"op", "args"}:
                raise InputError("Malformed program node")
            op, references = node["op"], node["args"]
            if not isinstance(op, str) or op not in self.constructors:
                raise InputError("Unknown constructor")
            definition = self.constructors[op]
            if not isinstance(references, list) or len(references) != len(definition["args"]):
                raise InputError("Constructor argument count does not match")
            args = []
            for reference in references:
                if not isinstance(reference, dict):
                    raise InputError("Malformed reference")
                if set(reference) == {"terminal"}:
                    target = reference["terminal"]
                    if not isinstance(target, str) or target not in self.terminals:
                        raise InputError("Undeclared terminal")
                    args.append(self.terminals[target])
                elif set(reference) == {"node"}:
                    target = reference["node"]
                    if type(target) is not int or not 0 <= target < index:
                        raise InputError("Node reference must point strictly backwards")
                    args.append(outputs[target])
                else:
                    raise InputError("Malformed reference")
            environment = dict(self.environment)
            environment.update(zip(definition["args"], args))
            out = compile_expression(definition["value"], environment)
            requirements.append(compile_formula(definition.get("requires", True), environment))
            requirements.append(expression_defined(out))
            outputs.append(out)
            operations.add(op)
        if require_live and not self.live(nodes):
            raise InputError("Program has a node not ancestral to its output")
        defined = conjunction(*requirements)
        witness = compile_formula(self.witness_source, dict(self.environment, out=outputs[-1]))
        valid = conjunction(defined, self.claim, witness)
        return Program(nodes, outputs[-1], defined, valid, frozenset(operations))

    def enumerate_programs(self):
        allowed = sorted(self.policies[-1][1])
        emitted = 0
        visited = 0

        def extend(nodes, length):
            nonlocal visited
            if len(nodes) == length:
                visited += 1
                # This independent bound prevents unbounded grammar materialization;
                # success never follows a truncated enumeration.
                if visited > max(self.limits["max_steps"] * 20, self.limits["max_programs"] * 20):
                    raise Unsupported("Independent grammar verification budget exhausted")
                if self.live(nodes):
                    yield self.compile_program({"nodes": list(nodes)})
                return
            references = [{"terminal": key} for key in self.terminals]
            references += [{"node": i} for i in range(len(nodes))]
            for operation in allowed:
                arity = len(self.constructors[operation]["args"])
                for arguments in product(references, repeat=arity):
                    node = {"op": operation, "args": list(arguments)}
                    yield from extend(nodes + [node], length)

        for length in range(1, self.limits["max_nodes"] + 1):
            for program in extend([], length):
                emitted += 1
                if emitted > self.limits["max_programs"]:
                    raise Unsupported("Program limit exhausted")
                yield program

    def all_formulas(self):
        yield self.base
        yield from self.axioms.values()
        yield self.claim
        yield from self.guards.values()
        for _, hypothesis in self.hypotheses:
            if hypothesis is not None:
                yield hypothesis
        if self.candidate is not None:
            yield self.candidate.defined
            yield self.candidate.valid
        for program in self.programs:
            yield program.defined
            yield program.valid


class Cells:
    """Validate a proposed exact decomposition, then provide independent signs."""

    def __init__(self, descriptors, polynomials, limit):
        if not isinstance(descriptors, list) or not descriptors or len(descriptors) % 2 != 1:
            raise VerificationError("Cells must alternate sector, section, ..., sector")
        if len(descriptors) > limit:
            raise VerificationError("Cell limit exceeded")
        self.descriptors = descriptors
        self.sections = []
        self.rationals = []
        self.master = None
        for index, cell in enumerate(descriptors):
            if not isinstance(cell, dict) or type(cell.get("id")) is not int or cell["id"] != index:
                raise VerificationError("Cell IDs must be contiguous in order")
            expected = "section" if index % 2 else "sector"
            if cell.get("kind") != expected or not isinstance(cell.get("sample"), dict):
                raise VerificationError("Invalid cell kind or sample")
            sample = cell["sample"]
            if expected == "sector":
                if sample.get("kind") != "rational":
                    raise VerificationError("Sector sample must be rational")
                q = rational(sample.get("value"))
                if str(q) != sample["value"]:
                    raise VerificationError("Rational samples must be canonical strings")
                self.rationals.append(q)
            else:
                if sample.get("kind") != "algebraic" or not isinstance(sample.get("poly"), list):
                    raise VerificationError("Section sample must give an algebraic root")
                p = polynomial(sample["poly"])
                lower, upper = rational(sample.get("lo")), rational(sample.get("hi"))
                if len(p) < 2 or p != monic(p) or p != squarefree(p):
                    raise VerificationError("Section polynomial must be monic, nonconstant, and squarefree")
                if self.master is None:
                    self.master = p
                if p != self.master:
                    raise VerificationError("Section samples must use the same polynomial")
                if root_count(p, lower, upper) != 1:
                    raise VerificationError("Section interval does not isolate exactly one root")
                if self.sections and self.sections[-1][1] > lower:
                    raise VerificationError("Section intervals overlap or are unordered")
                self.sections.append((lower, upper))
        if self.master is not None:
            if root_count(self.master, None, None) != len(self.sections):
                raise VerificationError("Section list omits real roots of its defining polynomial")
            for index, q in enumerate(self.rationals):
                if index > 0 and self.compare_rational_to_root(q, index - 1) <= 0:
                    raise VerificationError("Sector sample is not right of its preceding root")
                if index < len(self.sections) and self.compare_rational_to_root(q, index) >= 0:
                    raise VerificationError("Sector sample is not left of its following root")
        self.signs = {}
        for p in set(polynomial(p) for p in polynomials):
            if not p:
                self.signs[p] = tuple(0 for _ in descriptors)
                continue
            if len(p) == 1:
                self.signs[p] = tuple(sgn(p[0]) for _ in descriptors)
                continue
            total_roots = root_count(p, None, None)
            common = pgcd(p, self.master) if self.master is not None else ONE
            matching = [root_count(common, lo, hi) for lo, hi in self.sections]
            if sum(matching) != total_roots:
                raise VerificationError("Decomposition omits a root of a semantic polynomial")
            values = []
            for index, q in enumerate(self.rationals):
                values.append(sgn(peval(p, q)))
                if index < len(self.sections):
                    values.append(0 if matching[index] else sgn(peval(p, self.sections[index][0])))
            self.signs[p] = tuple(values)
        self.universe = frozenset(range(len(descriptors)))

    def compare_rational_to_root(self, q, root_index):
        lower, upper = self.sections[root_index]
        if q <= lower:
            return -1
        if q >= upper:
            return 1
        if peval(self.master, q) == 0:
            return 0
        return 1 if root_count(self.master, lower, q) == 1 else -1

    def mask(self, formula):
        return frozenset(i for i in self.universe
                         if formula_truth(formula, lambda p, i=i: self.signs[polynomial(p)][i]))

    @staticmethod
    def dimension(mask):
        if not mask:
            return -1
        return 1 if any(i % 2 == 0 for i in mask) else 0


def minimal_supports(problem, cells, repair_valid, restriction=None):
    """All inclusion-minimal axiom sets proving validity on their own domains."""
    names = list(problem.axioms)
    base = cells.mask(problem.base)
    axiom_masks = {key: cells.mask(value) for key, value in problem.axioms.items()}
    minimal = []
    for length in range(len(names) + 1):
        for selected in combinations(names, length):
            selected_set = frozenset(selected)
            if any(prior <= selected_set for prior in minimal):
                continue
            domain = base
            for key in selected:
                domain &= axiom_masks[key]
            if restriction is not None:
                domain &= restriction
            if domain <= repair_valid:
                minimal.append(selected_set)
    return [sorted(support) for support in minimal]


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def reconstruct(problem, cells):
    domain = cells.mask(problem.domain)
    if cells.dimension(domain) < 1:
        raise Unsupported("The implemented profile requires a positive-dimensional domain")
    claim = cells.mask(problem.claim)
    base_policy, base_operations = problem.policies[0]
    policies = dict(problem.policies)
    candidate = problem.candidate
    candidate_defined = cells.mask(candidate.defined) if candidate else frozenset()
    candidate_valid = cells.mask(candidate.valid) if candidate else frozenset()
    candidate_record = ({"nodes": candidate.nodes, "defined_cells": sorted(candidate_defined),
                         "valid_cells": sorted(candidate_valid)} if candidate else None)
    program_records, program_valid = [], {}
    for index, program in enumerate(problem.programs):
        pid = "p" + str(index)
        policy = next(key for key, operations in problem.policies if program.operations <= operations)
        valid = cells.mask(program.valid)
        program_valid[pid] = valid
        program_records.append({"id": pid, "nodes": program.nodes, "policy": policy,
                                "defined_cells": sorted(cells.mask(program.defined)), "valid_cells": sorted(valid)})
    refutation = domain - claim
    singularity = domain - candidate_defined if candidate else frozenset()
    diagnosis = {"refutation_cells": sorted(refutation), "singularity_cells": sorted(singularity),
                 "proof_failure_cells": sorted(domain & claim & candidate_defined - candidate_valid) if candidate else [],
                 "valid_cells": sorted(domain & candidate_valid) if candidate else [],
                 "overlap_cells": sorted(refutation & singularity) if candidate else []}
    hypothesis_records = []
    hypothesis_masks = {}
    original_dimension = cells.dimension(domain)
    conclusion = domain & claim
    for hid, hypothesis in problem.hypotheses:
        mask = domain & cells.mask(hypothesis) if hypothesis is not None else frozenset()
        reason = None
        if hypothesis is None:
            reason = "UNAPPROVED_SYNTAX"
        elif not mask:
            reason = "EMPTY"
        elif cells.dimension(mask) == 0:
            reason = "ZERO_DIMENSION"
        elif cells.dimension(mask) < original_dimension:
            reason = "DIMENSION_LOSS"
        elif mask == domain:
            reason = "NO_RESTRICTION"
        elif conclusion and conclusion != domain and mask == conclusion:
            reason = "CONCLUSION_EQUIVALENT"
        success = bool(reason is None and candidate is not None
                       and candidate.operations <= base_operations and mask <= candidate_valid)
        hypothesis_records.append({"id": hid, "cells": sorted(mask),
                                   "status": "ADMISSIBLE" if reason is None else "REJECTED",
                                   "reason": reason, "success": success,
                                   "counterexample_cells": sorted(mask - candidate_valid) if hypothesis is not None else []})
        hypothesis_masks[hid] = mask
    successful = [record["id"] for record in hypothesis_records if record["success"]]
    maximal = sorted(hid for hid in successful
                     if not any(hypothesis_masks[hid] < hypothesis_masks[other] for other in successful))
    repairs = []

    def add_recipe(family, hypothesis, programs, guards, coverage, branches, policy, repair_valid, restriction=None):
        for support in minimal_supports(problem, cells, repair_valid, restriction):
            repairs.append({"family": family, "hypothesis": hypothesis, "programs": list(programs),
                            "guards": list(guards), "coverage_cells": sorted(coverage),
                            "loss_cells": sorted(domain - coverage), "branches": branches,
                            "policy": policy, "axiom_support": support})
            if len(repairs) > problem.limits["max_repairs"]:
                raise Unsupported("Repair limit exhausted during independent verification")

    hypotheses = dict(problem.hypotheses)
    for hid in (successful if problem.r1_candidates == "all_successful" else maximal):
        add_recipe("R1", hid, ["candidate"], [], hypothesis_masks[hid], 0, base_policy,
                   candidate_valid, cells.mask(hypotheses[hid]))
    base_programs = [record["id"] for record in program_records if record["policy"] == base_policy]
    guard_masks = {key: cells.mask(value) for key, value in problem.guards.items()}
    for branches in range(1, problem.limits["max_branches"] + 1):
        for guards in product(problem.guards, repeat=branches):
            remaining = cells.universe
            regions = []
            for guard in guards:
                regions.append(remaining & guard_masks[guard])
                remaining -= guard_masks[guard]
            regions.append(remaining)
            if any(not (region & domain) for region in regions):
                continue
            choices = [[pid for pid in base_programs if (region & domain) <= program_valid[pid]]
                       for region in regions]
            for programs in product(*choices):
                valid_union = frozenset().union(*(region & program_valid[pid]
                                                 for region, pid in zip(regions, programs)))
                add_recipe("R2", None, programs, guards, domain, branches, base_policy, valid_union)
    for record in program_records:
        pid = record["id"]
        if domain <= program_valid[pid]:
            add_recipe("R3", None, [pid], [], domain, 0, record["policy"], program_valid[pid])

    def dominates(a, b):
        a_loss, b_loss = frozenset(a["loss_cells"]), frozenset(b["loss_cells"])
        a_support, b_support = frozenset(a["axiom_support"]), frozenset(b["axiom_support"])
        a_policy, b_policy = policies[a["policy"]], policies[b["policy"]]
        return (a_loss <= b_loss and a["branches"] <= b["branches"]
                and a_support <= b_support and a_policy <= b_policy
                and (a_loss < b_loss or a["branches"] < b["branches"]
                     or a_support < b_support or a_policy < b_policy))

    frontier = sorted([repair for repair in repairs if not any(dominates(other, repair) for other in repairs)],
                      key=canonical_json)
    obstruction = None
    if not frontier:
        vocabulary_failure = bool(refutation) and all(
            bool(frozenset(record["cells"]) & refutation)
            for record in hypothesis_records if record["status"] == "ADMISSIBLE")
        obstruction = {"kind": "SEMANTIC_VOCABULARY" if vocabulary_failure else "FINITE_GRAMMAR",
                       "scope": {"max_nodes": problem.limits["max_nodes"],
                                 "max_branches": problem.limits["max_branches"]}}
    expected = {"domain_cells": sorted(domain), "claim_cells": sorted(claim), "candidate": candidate_record,
                "programs": program_records, "hypotheses": hypothesis_records, "diagnosis": diagnosis,
                "r1_maximal": maximal, "frontier": frontier, "obstruction": obstruction,
                "search": {"program_count": len(program_records), "repair_count": len(repairs)}}
    return expected


def compare_records(expected, supplied, path, errors):
    """Compare required mathematical fields while ignoring unknown metadata."""
    if isinstance(expected, dict):
        if not isinstance(supplied, dict):
            errors.append(path + ": expected a dictionary")
            return
        for key, value in expected.items():
            if key not in supplied:
                errors.append(path + "." + key + ": missing required field")
            else:
                compare_records(value, supplied[key], path + "." + key, errors)
    elif isinstance(expected, list):
        if not isinstance(supplied, list) or len(expected) != len(supplied):
            errors.append(path + ": list length or type differs from exhaustive recomputation")
            return
        for index, (left, right) in enumerate(zip(expected, supplied)):
            compare_records(left, right, path + "[" + str(index) + "]", errors)
    elif type(expected) is not type(supplied) or expected != supplied:
        errors.append(path + ": differs from exact independent recomputation")


def parse_point(source):
    if not isinstance(source, dict):
        raise VerificationError("Point descriptor must be a dictionary")
    if source.get("kind") == "rational":
        value = rational(source.get("value"))
        if source["value"] != str(value):
            raise VerificationError("Rational point must use a canonical string")
        return ("rational", value)
    if source.get("kind") == "algebraic" and isinstance(source.get("poly"), list):
        p = polynomial(source["poly"])
        lower, upper = rational(source.get("lo")), rational(source.get("hi"))
        if len(p) < 2 or root_count(p, lower, upper) != 1:
            raise VerificationError("Algebraic point interval must isolate exactly one root")
        return ("algebraic", p, lower, upper)
    raise VerificationError("Unknown point descriptor")


def compare_rational_algebraic(q, point):
    _, p, lower, upper = point
    if q <= lower:
        return -1
    if q >= upper:
        return 1
    if peval(p, q) == 0:
        return 0
    return 1 if root_count(p, lower, q) == 1 else -1


def refine_point(point):
    _, p, lower, upper = point
    middle = (lower + upper) / 2
    if peval(p, middle) == 0:
        return ("rational", middle)
    if root_count(p, lower, middle):
        return ("algebraic", p, lower, middle)
    return ("algebraic", p, middle, upper)


def compare_points(left, right):
    if left[0] == "rational":
        return sgn(left[1] - right[1]) if right[0] == "rational" else compare_rational_algebraic(left[1], right)
    if right[0] == "rational":
        return -compare_rational_algebraic(right[1], left)
    lower, upper = max(left[2], right[2]), min(left[3], right[3])
    if lower < upper and root_count(pgcd(left[1], right[1]), lower, upper):
        return 0
    while True:
        if left[0] == "rational" or right[0] == "rational":
            return compare_points(left, right)
        if left[3] <= right[2]:
            return -1
        if right[3] <= left[2]:
            return 1
        if left[3] - left[2] >= right[3] - right[2]:
            left = refine_point(left)
        else:
            right = refine_point(right)


def point_cell(cells, point):
    for index, (lower, upper) in enumerate(cells.sections):
        relation = compare_points(point, ("algebraic", cells.master, lower, upper))
        if relation < 0:
            return 2 * index
        if relation == 0:
            return 2 * index + 1
    return 2 * len(cells.sections)


def positive_divisors(n):
    n = abs(n)
    if not n:
        raise ValueError("Divisor enumeration needs a nonzero integer")
    smaller, larger = [], []
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            smaller.append(d)
            if d * d != n:
                larger.append(n // d)
    return smaller + larger[::-1]


def rational_root(point):
    """Return the isolated root when rational, else None, by the root theorem."""
    if point[0] == "rational":
        return point[1]
    _, p, lower, upper = point
    if not p[0]:
        if lower < 0 < upper:
            return Fraction(0)
        while p and not p[0]:
            p = p[1:]
    if len(p) == 2:
        candidate = -p[0] / p[1]
        return candidate if lower < candidate < upper else None
    denominator_lcm = 1
    for coefficient in p:
        denominator_lcm = lcm(denominator_lcm, coefficient.denominator)
    coefficients = [int(coefficient * denominator_lcm) for coefficient in p]
    content = 0
    for coefficient in coefficients:
        content = gcd(content, coefficient)
    coefficients = [coefficient // content for coefficient in coefficients]
    for numerator in positive_divisors(coefficients[0]):
        for denominator in positive_divisors(coefficients[-1]):
            candidate = Fraction(numerator, denominator)
            for signed in (candidate, -candidate):
                if lower < signed < upper and peval(p, signed) == 0:
                    return signed
    return None


def verify_drags(problem, cells, expected, supplied):
    if not isinstance(supplied, list):
        raise VerificationError("drags must be a list")
    failure_fields = {"SEMANTIC_REFUTATION": "refutation_cells",
                      "CONSTRUCTION_FAILURE": "singularity_cells", "PROOF_FAILURE": "proof_failure_cells"}
    required = {(failure, target) for failure, field in failure_fields.items()
                for target in expected["diagnosis"][field]}
    seen = set()
    domain = frozenset(expected["domain_cells"])
    valid = frozenset(expected["diagnosis"]["valid_cells"])
    generic_start_exists = any(index % 2 == 0 for index in valid)
    for drag in supplied:
        if not isinstance(drag, dict):
            raise VerificationError("Drag record must be a dictionary")
        failure, target = drag.get("failure"), drag.get("target_cell")
        if type(target) is not int or not isinstance(failure, str):
            raise VerificationError("Malformed drag target")
        key = (failure, target)
        if key not in required or key in seen:
            raise VerificationError("Unexpected or duplicate drag target")
        seen.add(key)
        kind = drag.get("kind")
        if kind == "NO_VALID_GENERIC_START":
            if problem.start is not None or generic_start_exists:
                raise VerificationError("A valid generic start exists or a start was supplied")
            continue
        start = rational(drag.get("start"))
        if drag["start"] != str(start):
            raise VerificationError("Drag start must be a canonical rational string")
        if problem.start is not None and start != problem.start:
            raise VerificationError("Drag start differs from supplied start")
        start_point = ("rational", start)
        start_cell = point_cell(cells, start_point)
        if start_cell not in valid or (problem.start is None and start_cell % 2):
            raise VerificationError("Drag must start at a valid point, generic unless supplied")
        interval_to_target = range(min(start_cell, target), max(start_cell, target) + 1)
        reaches_target = all(index in domain for index in interval_to_target)
        if kind == "DISCONNECTED":
            if reaches_target:
                raise VerificationError("DISCONNECTED claim is false")
            continue
        if not reaches_target:
            raise VerificationError("Claimed drag crosses a cell excluded from D")
        if kind == "IRRATIONAL_BOUNDARY":
            if target % 2 != 1:
                raise VerificationError("An irrational boundary must be a section")
            event = parse_point(drag.get("event"))
            if point_cell(cells, event) != target or rational_root(event) is not None:
                raise VerificationError("Boundary event is not the declared irrational root")
            direction = sgn(target - start_cell)
            if not direction or target + direction in domain:
                raise VerificationError("D continues beyond the alleged terminal boundary")
            continue
        if kind != "SEGMENT":
            raise VerificationError("Unknown drag kind")
        end = rational(drag.get("end"))
        if drag["end"] != str(end):
            raise VerificationError("Drag end must be a canonical rational string")
        coefficients = drag.get("coefficients")
        if not isinstance(coefficients, list) or coefficients != [str(start), str(end - start)]:
            raise VerificationError("Segment coefficients do not equal start and end-start")
        end_point = ("rational", end)
        end_cell = point_cell(cells, end_point)
        if any(index not in domain for index in range(min(start_cell, end_cell), max(start_cell, end_cell) + 1)):
            raise VerificationError("Segment leaves D")
        event = parse_point(drag.get("event"))
        if point_cell(cells, event) != target:
            raise VerificationError("Segment event lies in the wrong failure cell")
        lower_point, upper_point = (start_point, end_point) if start <= end else (end_point, start_point)
        if compare_points(event, lower_point) < 0 or compare_points(event, upper_point) > 0:
            raise VerificationError("Segment does not reach its event")
        endpoint = compare_points(event, end_point) == 0
        if type(drag.get("event_at_endpoint")) is not bool or drag["event_at_endpoint"] != endpoint:
            raise VerificationError("Event endpoint flag is incorrect")
    if seen != required:
        raise VerificationError("Drag list omits a failure cell")


def check(spec, certificate):
    errors = []
    if not isinstance(certificate, dict) or certificate.get("schema") != "q115-certificate-v1":
        return {"valid": False, "status": "REJECTED", "claims_verified": False,
                "errors": ["Unknown certificate schema"]}
    status = certificate.get("status")
    if status in ("INCONCLUSIVE", "INVALID_INPUT"):
        forbidden = ("frontier", "obstruction", "domain_cells", "claim_cells", "candidate", "programs",
                     "hypotheses", "diagnosis", "r1_maximal", "drags", "cells", "search")
        if any(key in certificate for key in forbidden):
            errors.append("Incomplete or invalid-input certificate must not assert mathematical conclusions")
        if not isinstance(certificate.get("reason"), str) or not certificate["reason"]:
            errors.append("Incomplete certificate requires a nonempty reason")
        if status == "INVALID_INPUT":
            try:
                Problem(spec)
            except InputError:
                pass
            except (Unsupported, RecursionError, MemoryError):
                errors.append("INVALID_INPUT is not independently established")
            except (ValueError, TypeError, KeyError, ZeroDivisionError):
                pass
            else:
                errors.append("Input is valid in the implemented fragment")
        verification_status = "REJECTED" if errors else ("INCONCLUSIVE" if status == "INCONCLUSIVE" else "VERIFIED")
        return {"valid": not errors, "status": verification_status, "claims_verified": False, "errors": errors}
    if status != "CERTIFIED":
        return {"valid": False, "status": "REJECTED", "claims_verified": False,
                "errors": ["Unknown certificate status"]}
    try:
        problem = Problem(spec)
        formulas = list(problem.all_formulas())
        polynomials = [p for formula in formulas for p in formula_polynomials(formula)]
        cells = Cells(certificate.get("cells"), polynomials, problem.limits["max_cells"])
        expected = reconstruct(problem, cells)
        compare_records(expected, certificate, "certificate", errors)
        verify_drags(problem, cells, expected, certificate.get("drags"))
    except (Unsupported, RecursionError, MemoryError) as exc:
        errors.append(type(exc).__name__ + ": " + str(exc))
        return {"valid": False, "status": "INCONCLUSIVE", "claims_verified": False, "errors": errors}
    except (InputError, VerificationError, ValueError, TypeError, KeyError,
            IndexError, ZeroDivisionError) as exc:
        errors.append(type(exc).__name__ + ": " + str(exc))
    return {"valid": not errors, "status": "REJECTED" if errors else "VERIFIED",
            "claims_verified": not errors, "errors": errors}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("usage: checker.py SPEC.json CERTIFICATE.json", file=sys.stderr)
        return 2
    try:
        with open(argv[0], encoding="utf-8") as stream:
            spec = json.load(stream)
        with open(argv[1], encoding="utf-8") as stream:
            certificate = json.load(stream)
        result = check(spec, certificate)
    except (OSError, ValueError) as exc:
        result = {"valid": False, "status": "REJECTED", "claims_verified": False, "errors": [str(exc)]}
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
