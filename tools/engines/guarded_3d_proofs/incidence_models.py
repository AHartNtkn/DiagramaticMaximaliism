"""Finite, many-sorted first-order evaluation and incidence countermodel audit.

The implementation has no theorem-specific cases. A countermodel receipt is
valid only after exhaustive plane-axiom checks and evaluation of the supplied
premise/conclusion formulas. Coordinates are deliberately absent from this
model class; Cartesian geometry and arbitrary incidence planes are distinct.
"""
from itertools import combinations


class InvalidCertificate(ValueError):
    """Malformed input, failed model axiom, or absent counterexample."""


def _require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def _identifier(value):
    return type(value) in (str, int)


class FiniteModel:
    """Validated finite relational structure with explicitly declared sorts."""

    def __init__(self, data):
        _require(isinstance(data, dict), "model must be a dictionary")
        sorts = data.get("sorts")
        relations = data.get("relations")
        _require(isinstance(sorts, dict) and bool(sorts), "nonempty sort dictionary required")
        _require(isinstance(relations, dict), "relation dictionary required")
        self.sorts = {}
        self.domains = {}
        for name, values in sorts.items():
            _require(isinstance(name, str) and bool(name), "sort names must be nonempty strings")
            _require(isinstance(values, list) and bool(values), "sorts must be nonempty finite lists")
            _require(all(_identifier(v) for v in values), "sort identifiers must be integers or strings")
            _require(len(set(values)) == len(values), "duplicate sort identifier")
            self.sorts[name] = tuple(values)
            self.domains[name] = frozenset(values)
        self.relations = {}
        self.signatures = {}
        for name, relation in relations.items():
            _require(isinstance(name, str) and bool(name), "relation names must be nonempty strings")
            _require(isinstance(relation, dict), "relation specification must be a dictionary")
            signature, rows = relation.get("sorts"), relation.get("tuples")
            _require(isinstance(signature, list) and all(s in self.sorts for s in signature),
                     "relation signature references an unknown sort")
            _require(isinstance(rows, list), "relation tuples must be a list")
            verified = set()
            for row in rows:
                _require(isinstance(row, list) and len(row) == len(signature), "relation tuple arity mismatch")
                _require(all(_identifier(v) and v in self.domains[s] for v, s in zip(row, signature)),
                         "relation tuple lies outside its declared sorts")
                pair = tuple(row)
                _require(pair not in verified, "duplicate relation tuple")
                verified.add(pair)
            self.signatures[name] = tuple(signature)
            self.relations[name] = frozenset(verified)

    def _term_sort(self, term, variables):
        if isinstance(term, str):
            _require(term in variables, "undeclared variable: " + term)
            return variables[term]
        _require(isinstance(term, list) and len(term) == 3 and term[0] == "const",
                 "terms must be variable names or ['const', sort, identifier]")
        _, sort, value = term
        _require(isinstance(sort, str) and sort in self.domains, "constant has unknown sort")
        _require(_identifier(value) and value in self.domains[sort], "constant lies outside its sort")
        return sort

    @staticmethod
    def _term_value(term, assignment):
        return assignment[term] if isinstance(term, str) else term[2]

    def validate_formula(self, formula, variables, geometry=None):
        _require(isinstance(formula, list) and bool(formula) and isinstance(formula[0], str),
                 "formula must be a nonempty prefix list")
        op, args = formula[0], formula[1:]
        if op in ("true", "false"):
            _require(not args, "Boolean constants take no arguments")
        elif op in ("and", "or"):
            for argument in args:
                self.validate_formula(argument, variables, geometry)
        elif op == "not":
            _require(len(args) == 1, "not takes one formula")
            self.validate_formula(args[0], variables, geometry)
        elif op == "implies":
            _require(len(args) == 2, "implies takes two formulas")
            for argument in args:
                self.validate_formula(argument, variables, geometry)
        elif op in ("forall", "exists"):
            _require(len(args) == 3, "quantifier takes variable, sort, and body")
            name, sort, body = args
            _require(isinstance(name, str) and bool(name), "quantified variable must have a name")
            _require(isinstance(sort, str) and sort in self.sorts, "quantifier has unknown sort")
            nested = dict(variables)
            nested[name] = sort
            self.validate_formula(body, nested, geometry)
        elif op == "eq":
            _require(len(args) == 2, "eq takes two terms")
            _require(self._term_sort(args[0], variables) == self._term_sort(args[1], variables),
                     "equality requires terms of the same sort")
        elif op in ("rel", "incidence"):
            if op == "incidence":
                _require(isinstance(geometry, dict), "incidence requires a geometry declaration")
                relation, terms = geometry.get("incidence_relation"), args
            else:
                _require(bool(args), "rel requires a relation name")
                relation, terms = args[0], args[1:]
            _require(isinstance(relation, str) and relation in self.signatures, "unknown relation")
            signature = self.signatures[relation]
            _require(len(terms) == len(signature), "formula relation arity mismatch")
            _require(tuple(self._term_sort(t, variables) for t in terms) == signature,
                     "formula relation argument sort mismatch")
        else:
            raise InvalidCertificate("unknown formula operator: " + op)

    def _evaluate(self, formula, assignment, geometry):
        op, args = formula[0], formula[1:]
        if op == "true":
            return True
        if op == "false":
            return False
        if op == "and":
            return all(self._evaluate(arg, assignment, geometry) for arg in args)
        if op == "or":
            return any(self._evaluate(arg, assignment, geometry) for arg in args)
        if op == "not":
            return not self._evaluate(args[0], assignment, geometry)
        if op == "implies":
            return not self._evaluate(args[0], assignment, geometry) or self._evaluate(args[1], assignment, geometry)
        if op in ("forall", "exists"):
            name, sort, body = args
            values = (self._evaluate(body, dict(assignment, **{name: value}), geometry)
                      for value in self.sorts[sort])
            return all(values) if op == "forall" else any(values)
        if op == "eq":
            return self._term_value(args[0], assignment) == self._term_value(args[1], assignment)
        relation, terms = (geometry["incidence_relation"], args) if op == "incidence" else (args[0], args[1:])
        return tuple(self._term_value(term, assignment) for term in terms) in self.relations[relation]

    def evaluate(self, formula, assignment, variables, geometry=None):
        _require(isinstance(variables, dict) and isinstance(assignment, dict),
                 "variables and assignment must be dictionaries")
        _require(set(variables) == set(assignment), "assignment names must exactly match free-variable declarations")
        for name, sort in variables.items():
            _require(isinstance(name, str) and bool(name), "variable names must be nonempty strings")
            _require(isinstance(sort, str) and sort in self.sorts, "variable has unknown sort")
            _require(_identifier(assignment[name]) and assignment[name] in self.domains[sort],
                     "variable assignment lies outside its declared sort")
        self.validate_formula(formula, variables, geometry)
        return self._evaluate(formula, assignment, geometry)


def evaluate_formula(formula, model, assignment, variables, geometry=None):
    """Type-check the complete formula, then evaluate it in the finite model."""
    return FiniteModel(model).evaluate(formula, assignment, variables, geometry)


def validate_projective_plane(model, geometry):
    """Check unique joins, unique meets, and existence of a quadrangle exactly."""
    structure = model if isinstance(model, FiniteModel) else FiniteModel(model)
    _require(isinstance(geometry, dict), "geometry declaration required")
    p_sort, l_sort, relation = (geometry.get("point_sort"), geometry.get("line_sort"),
                              geometry.get("incidence_relation"))
    _require(p_sort in structure.sorts and l_sort in structure.sorts and p_sort != l_sort,
             "distinct point and line sorts required")
    _require(relation in structure.signatures and structure.signatures[relation] == (p_sort, l_sort),
             "incidence relation must have point-line signature")
    points, lines = structure.sorts[p_sort], structure.sorts[l_sort]
    incident_lines = {p: set() for p in points}
    incident_points = {l: set() for l in lines}
    for p, l in structure.relations[relation]:
        incident_lines[p].add(l)
        incident_points[l].add(p)
    joins = {}
    point_pairs_checked = 0
    for p, q in combinations(points, 2):
        candidates = incident_lines[p] & incident_lines[q]
        _require(len(candidates) == 1, "two distinct points do not have exactly one joining line")
        joins[frozenset((p, q))] = next(iter(candidates))
        point_pairs_checked += 1
    line_pairs_checked = 0
    for l, m in combinations(lines, 2):
        _require(len(incident_points[l] & incident_points[m]) == 1,
                 "two distinct lines do not have exactly one meeting point")
        line_pairs_checked += 1
    quadrangle = None
    for p, q, r in combinations(points, 3):
        pq = joins[frozenset((p, q))]
        if r in incident_points[pq]:
            continue
        pr = joins[frozenset((p, r))]
        qr = joins[frozenset((q, r))]
        excluded = incident_points[pq] | incident_points[pr] | incident_points[qr]
        fourth = next((s for s in points if s not in excluded), None)
        if fourth is not None:
            quadrangle = [p, q, r, fourth]
            break
    _require(quadrangle is not None, "plane requires four points with no three collinear")
    return {"point_count": len(points), "line_count": len(lines),
            "point_pairs_checked": point_pairs_checked,
            "line_pairs_checked": line_pairs_checked, "quadrangle": quadrangle}


def verify_countermodel(spec, model, assignment):
    """Return a receipt only for a genuine finite projective-plane countermodel.

    Optional spec['axioms'] are closed many-sorted formulas. The supplied
    variables declare the theorem's free variables. All extra axioms and the
    premise must be true; the conclusion must be false under the assignment.
    This checks a supplied finite candidate, not existence of arbitrary models.
    """
    _require(isinstance(spec, dict) and spec.get("mode") == "incidence_countermodel",
             "incidence_countermodel specification required")
    structure = FiniteModel(model)
    geometry = spec.get("geometry")
    receipt = validate_projective_plane(structure, geometry)
    axioms = spec.get("axioms", [])
    _require(isinstance(axioms, list), "axioms must be a list of closed formulas")
    for index, axiom in enumerate(axioms):
        _require(structure.evaluate(axiom, {}, {}, geometry), "declared axiom is false: " + str(index))
    variables = spec.get("variables")
    _require("premises" in spec and "conclusion" in spec, "premises and conclusion are required")
    premise = structure.evaluate(spec["premises"], assignment, variables, geometry)
    conclusion = structure.evaluate(spec["conclusion"], assignment, variables, geometry)
    _require(premise, "supplied assignment does not satisfy the premises")
    _require(not conclusion, "supplied assignment does not refute the conclusion")
    return dict(receipt, valid=True, premises=True, conclusion=False,
                axioms_checked=len(axioms), scope="supplied_finite_projective_plane")
