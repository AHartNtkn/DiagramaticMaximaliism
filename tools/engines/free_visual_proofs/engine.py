#!/usr/bin/env python3
"""Bounded, untrusted Q99 proof search; every emitted certificate is rechecked.

The search is intentionally incomplete. Search failure is INCONCLUSIVE, never
a proof of falsehood or of ambient-axiom necessity. Candidate specifications
are data, and the only executable dependency is the adjacent frozen checker.
"""
import argparse
from fractions import Fraction
import itertools
import json
from pathlib import Path
import runpy
import sys


class Inconclusive(ValueError):
    pass


class Budget:
    def __init__(self, maximum=200000):
        self.remaining = maximum

    def tick(self, amount=1):
        self.remaining -= amount
        if self.remaining < 0:
            raise Inconclusive("bounded search budget exhausted")


class Search:
    def __init__(self, kernel, spec):
        self.kernel = kernel
        self.ctx = kernel["Context"](spec)
        self.r = self.ctx.ring
        self.budget = Budget()
        self.memo = {}
        self.base_values = [Fraction(x) for x in
                            ("0", "1", "-1", "2", "-2", "1/2", "-1/2", "3")]

    def fingerprint(self, polynomial):
        return tuple(sorted(polynomial.items()))

    def power(self, polynomial, exponent):
        result = self.r.const(1)
        for unused in range(exponent):
            result = self.r.mul(result, polynomial)
        return result

    def substitute(self, polynomial, replacements):
        result = {}
        for exponents, coefficient in polynomial.items():
            term = self.r.const(coefficient)
            for name, exponent in zip(self.r.variables, exponents):
                if exponent:
                    term = self.r.mul(
                        term, self.power(replacements.get(name, self.r.var(name)), exponent))
            result = self.r.add(result, term)
        return result

    def divide(self, target, divisors):
        """Exact lexicographic multivariate division with quotient records."""
        work = dict(target)
        remainder = {}
        quotients = [{} for unused in divisors]
        leading = [None if not d else max(d) for d in divisors]
        steps = 0
        while work:
            steps += 1
            if steps > 20000:
                raise Inconclusive("polynomial-division search budget exhausted")
            exponent = max(work)
            coefficient = work[exponent]
            reduced = False
            for i, divisor in enumerate(divisors):
                lead = leading[i]
                if lead is not None and all(a >= b for a, b in zip(exponent, lead)):
                    multiplier = {
                        tuple(a - b for a, b in zip(exponent, lead)):
                        coefficient / divisor[lead]}
                    quotients[i] = self.r.add(quotients[i], multiplier)
                    work = self.r.sub(work, self.r.mul(multiplier, divisor))
                    reduced = True
                    break
            if not reduced:
                remainder[exponent] = work.pop(exponent)
        return remainder, quotients

    def linear_generator(self, assumption):
        polynomial = assumption["reduced"]
        nonconstant = [(e, c) for e, c in polynomial.items() if e != self.r.unit]
        if len(nonconstant) != 1:
            return None
        exponent, coefficient = nonconstant[0]
        if sum(exponent) != 1:
            return None
        index = exponent.index(1)
        name = self.r.variables[index]
        constant = polynomial.get(self.r.unit, Fraction(0))
        return {
            "key": assumption["key"],
            "relation": assumption["relation"],
            "name": name,
            "scale": abs(coefficient),
            "slope": Fraction(1) if coefficient > 0 else Fraction(-1),
            "shift": -constant / coefficient,
        }

    def strict_terms(self, terms, by_key):
        for term in terms:
            square = self.r.unpack(term["square"])
            if square and set(square) == {self.r.unit} and all(
                    by_key[key]["relation"] == "gt" for key in term["factors"]):
                return True
        return False

    def monomial_cone(self, polynomial, relation, inequalities):
        if not polynomial:
            return [] if relation == "ge" else None
        names = [name for name in self.r.variables if name in self.r.used(polynomial)]
        options = {}
        for name in names:
            generators = []
            for assumption in inequalities:
                generator = self.linear_generator(assumption)
                if generator is not None and generator["name"] == name:
                    generators.append(generator)
            generators.sort(key=lambda g: (
                abs(g["shift"]), g["relation"] != "gt", g["key"]))
            options[name] = [None] + generators
        by_key = {a["key"]: a for a in inequalities}
        combinations = itertools.product(*(options[name] for name in names))
        for chosen in itertools.islice(combinations, 512):
            self.budget.tick()
            selection = dict(zip(names, chosen))
            replacements = {}
            for name, generator in selection.items():
                if generator is not None:
                    replacements[name] = self.r.add(
                        self.r.const(generator["shift"]),
                        self.r.scale(generator["slope"], self.r.var(name)))
            transformed = self.substitute(polynomial, replacements)
            terms = []
            failed = False
            for exponents, coefficient in sorted(transformed.items()):
                if coefficient <= 0:
                    failed = True
                    break
                square_exponents = [0] * self.r.dimension
                factors = []
                for i, (name, exponent) in enumerate(zip(self.r.variables, exponents)):
                    if not exponent:
                        continue
                    generator = selection.get(name)
                    if generator is not None:
                        coefficient /= generator["scale"] ** exponent
                        factors.extend([generator["key"]] * exponent)
                    elif exponent % 2:
                        failed = True
                        break
                    else:
                        square_exponents[i] = exponent // 2
                if failed:
                    break
                terms.append({
                    "coefficient": self.kernel["rat"](coefficient),
                    "square": self.r.pack({tuple(square_exponents): Fraction(1)}),
                    "factors": factors,
                })
            if not failed and (relation == "ge" or self.strict_terms(terms, by_key)):
                return terms
        return None

    def cone(self, polynomial, relation, inequalities, depth=0, seen=None):
        direct = self.monomial_cone(polynomial, relation, inequalities)
        if direct is not None:
            return direct
        if depth >= 8:
            return None
        seen = set() if seen is None else set(seen)
        signature = self.fingerprint(polynomial)
        if signature in seen:
            return None
        seen.add(signature)
        for assumption in inequalities:
            divisor = assumption["reduced"]
            if self.r.degree(divisor) != 1:
                continue
            if relation == "gt" and assumption["relation"] != "gt":
                continue
            self.budget.tick()
            remainder, quotients = self.divide(polynomial, [divisor])
            if remainder or not quotients[0]:
                continue
            if self.r.degree(quotients[0]) >= self.r.degree(polynomial):
                continue
            terms = self.cone(quotients[0], relation, inequalities, depth + 1, seen)
            if terms is not None:
                return [{
                    "coefficient": term["coefficient"],
                    "square": term["square"],
                    "factors": term["factors"] + [assumption["key"]],
                } for term in terms]
        return None

    def prove(self, target, relation, assumptions):
        cache_key = (
            self.fingerprint(target), relation,
            tuple((a["key"], a["relation"], self.fingerprint(a["poly"]))
                  for a in assumptions))
        if cache_key in self.memo:
            return self.memo[cache_key]
        equalities = [a for a in assumptions if a["relation"] == "eq"]
        divisors = [a["poly"] for a in equalities]
        remainder, quotients = self.divide(target, divisors)
        terms = []
        if relation == "eq":
            if remainder:
                self.memo[cache_key] = None
                return None
        else:
            inequalities = []
            for assumption in assumptions:
                if assumption["relation"] != "eq":
                    reduced, unused = self.divide(assumption["poly"], divisors)
                    inequalities.append(dict(assumption, reduced=reduced))
            terms = self.cone(remainder, relation, inequalities)
            if terms is None:
                self.memo[cache_key] = None
                return None
            by_key = {a["key"]: a for a in assumptions}
            cone_total = {}
            for term in terms:
                product = self.r.scale(
                    Fraction(term["coefficient"]),
                    self.r.power(self.r.unpack(term["square"]), 2))
                for key in term["factors"]:
                    product = self.r.mul(product, by_key[key]["poly"])
                cone_total = self.r.add(cone_total, product)
            remainder, quotients = self.divide(self.r.sub(target, cone_total), divisors)
            if remainder:
                self.memo[cache_key] = None
                return None
        proof = {
            "equalities": [
                {"assumption": assumption["key"], "multiplier": self.r.pack(multiplier)}
                for assumption, multiplier in zip(equalities, quotients) if multiplier],
            "terms": terms,
        }
        self.kernel["check_cone"](self.ctx, target, relation, assumptions, proof)
        if len(self.memo) < 20000:
            self.memo[cache_key] = proof
        return proof

    def cell_proofs(self, mask, indexes):
        result = []
        for index in indexes:
            assumptions = self.ctx.assumptions(mask, index)
            proofs = []
            for target, relation in self.ctx.claims:
                proof = self.prove(target, relation, assumptions)
                if proof is None:
                    return None
                proofs.append(proof)
            result.append({"cell": index, "proofs": proofs})
        return result

    def layout_assignments(self, mask):
        """RREF for retained affine equalities, then a finite rational search."""
        names = self.ctx.layout
        count = len(names)
        selected = [a for i, a in enumerate(self.ctx.axioms) if mask & (1 << i)]
        rows = []
        variable_exponents = [next(iter(self.r.var(name))) for name in names]
        for assumption in selected:
            if assumption["relation"] == "eq":
                polynomial = assumption["poly"]
                rows.append([polynomial.get(e, Fraction(0)) for e in variable_exponents]
                            + [-polynomial.get(self.r.unit, Fraction(0))])
        pivots = []
        row_index = 0
        for column in range(count):
            candidate = next((i for i in range(row_index, len(rows)) if rows[i][column]), None)
            if candidate is None:
                continue
            rows[row_index], rows[candidate] = rows[candidate], rows[row_index]
            divisor = rows[row_index][column]
            rows[row_index] = [value / divisor for value in rows[row_index]]
            for i in range(len(rows)):
                if i != row_index and rows[i][column]:
                    multiple = rows[i][column]
                    rows[i] = [a - multiple * b for a, b in zip(rows[i], rows[row_index])]
            pivots.append(column)
            row_index += 1
        if any(not any(row[:count]) and row[count] for row in rows):
            return
        free = [i for i in range(count) if i not in pivots]
        forms = {}
        for i in free:
            forms[i] = (Fraction(0), {i: Fraction(1)})
        for row, pivot in zip(rows, pivots):
            forms[pivot] = (row[count], {i: -row[i] for i in free if row[i]})
        pools = {i: list(self.base_values) for i in free}
        for assumption in selected:
            if assumption["relation"] == "eq":
                continue
            polynomial = assumption["poly"]
            constant = polynomial.get(self.r.unit, Fraction(0))
            coefficients = {i: Fraction(0) for i in free}
            for j, exponent in enumerate(variable_exponents):
                coefficient = polynomial.get(exponent, Fraction(0))
                constant += coefficient * forms[j][0]
                for i, weight in forms[j][1].items():
                    coefficients[i] += coefficient * weight
            for i, coefficient in coefficients.items():
                if coefficient:
                    boundary = -constant / coefficient
                    for value in (boundary, boundary + 1, boundary - 1):
                        if value not in pools[i] and len(pools[i]) < 24:
                            pools[i].append(value)
        products = itertools.product(*(pools[i] for i in free))
        for candidate in itertools.islice(products, 8192):
            self.budget.tick()
            values = dict(zip(free, candidate))
            assignment = {}
            for i, name in enumerate(names):
                constant, coefficients = forms[i]
                assignment[name] = constant + sum(
                    (coefficient * values[j] for j, coefficient in coefficients.items()),
                    Fraction(0))
            if all(self.kernel["rel_ok"](
                    self.r.evaluate(a["poly"], assignment), a["relation"])
                    for a in selected):
                yield assignment

    def parameter_assignments(self, indexes):
        allowed = set(indexes)
        seen = set()
        result = []
        parameter_names = [p["name"] for p in self.ctx.params]

        def add(values):
            key = tuple(values[name] for name in parameter_names)
            if key not in seen:
                seen.add(key)
                result.append(values)

        for index in indexes:
            add(dict(self.ctx.cells[index]["sample"]))
        pools = []
        for parameter in self.ctx.params:
            name = parameter["name"]
            candidates = list(self.base_values)
            candidates.extend(cell["sample"][name] for cell in self.ctx.cells)
            candidates.extend(parameter["cuts"])
            if parameter["lo"] is not None:
                candidates.append(parameter["lo"])
            if parameter["hi"] is not None:
                candidates.append(parameter["hi"])
            pool = []
            for value in candidates:
                if (parameter["lo"] is None or value >= parameter["lo"]) and (
                        parameter["hi"] is None or value <= parameter["hi"]):
                    if value not in pool:
                        pool.append(value)
            pools.append(pool[:24])
        for candidate in itertools.islice(itertools.product(*pools), 4096):
            values = dict(zip(parameter_names, candidate))
            if self.ctx.locate(values) in allowed:
                add(values)
        return result

    def countermodel(self, mask, indexes):
        parameters = self.parameter_assignments(indexes)
        for layout in self.layout_assignments(mask):
            for parameter in parameters:
                self.budget.tick()
                values = dict(layout)
                values.update(parameter)
                if any(not self.kernel["rel_ok"](self.r.evaluate(p, values), relation)
                       for p, relation in self.ctx.claims):
                    data = {name: self.kernel["rat"](values[name]) for name in self.ctx.names}
                    self.ctx.countermodel(data, mask)
                    return data
        return None

    def full_layout(self, full):
        for values in self.layout_assignments(full):
            data = {name: self.kernel["rat"](values[name]) for name in self.ctx.layout}
            self.kernel["check_layout"](self.ctx, data)
            return data
        raise Inconclusive("no rational witness for the full ambient layout was found")

    def profiles(self, full, layout):
        assignment = {name: Fraction(value) for name, value in layout.items()}
        result = []
        for index, cell in enumerate(self.ctx.cells):
            values = dict(assignment)
            values.update(cell["sample"])
            signs = []
            proofs = []
            for name in self.ctx.profile:
                polynomial = self.ctx.observations[name]
                value = self.r.evaluate(polynomial, values)
                sign = (value > 0) - (value < 0)
                target = self.r.scale(Fraction(-1), polynomial) if sign == -1 else polynomial
                proof = self.prove(
                    target, "eq" if sign == 0 else "gt", self.ctx.assumptions(full, index))
                if proof is None:
                    raise Inconclusive("no universal sign-profile proof for cell " + str(index))
                signs.append(sign)
                proofs.append(proof)
            result.append({"cell": index, "signs": signs, "proofs": proofs})
        return result

    def induction_evidence(self):
        axes = []
        orders = []
        n = self.ctx.names[0]
        exponent = next(iter(self.r.var(n)))
        for axis in range(2):
            values = []
            for rectangle in [self.ctx.next_rectangle] + self.ctx.pieces:
                for endpoint in rectangle:
                    if endpoint[axis] not in values:
                        values.append(endpoint[axis])
            values.sort(key=lambda p: (
                p.get(exponent, Fraction(0)), p.get(self.r.unit, Fraction(0))))
            proofs = []
            for left, right in zip(values, values[1:]):
                proof = self.prove(
                    self.r.sub(right, left), "ge", self.ctx.assumptions(0, 0))
                if proof is None:
                    raise Inconclusive("no uniform ordering of the symbolic rectangle endpoints")
                proofs.append(proof)
            axes.append([self.r.pack(p) for p in values])
            orders.append(proofs)
        return {"axes": axes, "order_proofs": orders}

    def integer_result(self):
        if self.ctx.spec["cover"] == "induction":
            return "CERTIFIED_FREE_THEOREM", self.induction_evidence()
        through = self.ctx.spec["cover"]["prefix_through"]
        name = self.ctx.names[0]
        for n in range(through + 1, through + 101):
            values = {name: Fraction(n)}
            if any(not self.kernel["rel_ok"](self.r.evaluate(p, values), relation)
                   for p, relation in self.ctx.claims):
                return "REJECTED_INCOMPLETE_STRATA", {"values": {name: str(n)}}
        raise Inconclusive("no refuting integer was found in the bounded continuation search")

    def result(self):
        if self.ctx.leaks:
            self.ctx.sound_display()
            return "REJECTED_POST_HOC_PLOT", {}
        if self.ctx.kind == "integer":
            return self.integer_result()
        full = (1 << len(self.ctx.axioms)) - 1
        indexes = list(range(len(self.ctx.cells)))
        layout = self.full_layout(full)
        if self.ctx.cover != indexes:
            covered = self.cell_proofs(full, self.ctx.cover)
            if covered is None:
                raise Inconclusive("the supplied covered cells lack a checked universal proof")
            missing = [i for i in indexes if i not in self.ctx.cover]
            model = self.countermodel(full, missing)
            if model is None:
                raise Inconclusive("the omitted cells have no found refuting instance")
            return "REJECTED_INCOMPLETE_STRATA", {
                "layout": layout, "covered": covered, "values": model}
        full_proofs = self.cell_proofs(full, indexes)
        if full_proofs is None:
            model = self.countermodel(full, indexes)
            if model is None:
                raise Inconclusive("neither a full-theory proof nor a countermodel was found")
            return "REJECTED_INSUFFICIENT_SUBSTRATE", {"values": model}
        subsets = []
        for mask in range(full + 1):
            proof = full_proofs if mask == full else self.cell_proofs(mask, indexes)
            if proof is not None:
                subsets.append({"mask": mask, "kind": "proof", "cells": proof})
            else:
                model = self.countermodel(mask, indexes)
                if model is None:
                    raise Inconclusive(
                        "axiom subset " + str(mask) + " lacks both proof and countermodel")
                subsets.append({"mask": mask, "kind": "model", "values": model})
        return "CERTIFIED_FREE_THEOREM", {
            "layout": layout,
            "subsets": subsets,
            "profiles": self.profiles(full, layout),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="candidate specification JSON")
    parser.add_argument("-o", "--output", required=True, help="checked certificate JSON")
    args = parser.parse_args()
    try:
        checker_path = Path(__file__).resolve().with_name("checker.py")
        kernel = runpy.run_path(str(checker_path))
        spec = kernel["load_json"](Path(args.spec).read_text())
        search = Search(kernel, spec)
        verdict, evidence = search.result()
        envelope = {"version": 1, "spec": spec, "verdict": verdict, "evidence": evidence}
        result = kernel["verify"](envelope)
        Path(args.output).write_text(json.dumps(envelope, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, sort_keys=True))
        return 0
    except (Inconclusive, ValueError, OSError, TypeError, KeyError, IndexError,
            RecursionError, OverflowError) as exc:
        print(json.dumps({"status": "INCONCLUSIVE", "reason": str(exc)}, sort_keys=True))
        return 2


if __name__ == "__main__":
    sys.exit(main())

