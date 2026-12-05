#!/usr/bin/env python3
"""Q173: derive join residuals and algebraic certificate composition.

Only the Python standard library is required.  Run ``python q173_kernel.py
demo`` for fresh inferences, or ``python q173_kernel.py sequence request.json``
to infer from a JSON request (use ``-`` to read standard input).

The sequence compiler accepts the explicitly stated hereditary fragment:
unary predicates, adjacent-pair predicates, and predicates on every ordered
pair of positions i < j.  A request's protected vertices are a final filter,
not a condition imposed on every input fragment.  This module does not claim
to compile arbitrary proof kernels or to implement quantifier elimination.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
import json
from pathlib import Path
import sys
from typing import Iterable, Mapping, Sequence


def number(value: object) -> Fraction:
    """Read exact rational input; decimal floats are deliberately excluded."""
    if isinstance(value, bool) or isinstance(value, float):
        raise ValueError("Use integers or rational strings, not booleans/floats")
    return Fraction(value)  # type: ignore[arg-type]


def rational_json(value: Fraction) -> int | str:
    return value.numerator if value.denominator == 1 else str(value)


@dataclass(frozen=True)
class Graph:
    vertices: tuple[str, ...]
    edges: frozenset[tuple[str, str]]
    ranks: tuple[tuple[str, Fraction], ...]

    @classmethod
    def make(cls, vertices: Iterable[str], edges: Iterable[Sequence[str]],
             ranks: Mapping[str, object] | None = None,
             directed: bool = False) -> Graph:
        vs = tuple(vertices)
        if len(set(vs)) != len(vs) or any(not isinstance(v, str) for v in vs):
            raise ValueError("Vertices must be distinct strings")
        es: set[tuple[str, str]] = set()
        for edge in edges:
            if len(edge) != 2 or any(v not in vs for v in edge):
                raise ValueError("Each edge must name two graph vertices")
            u, v = edge
            es.add((u, v))
            if not directed:
                es.add((v, u))
        supplied = ranks or {v: i for i, v in enumerate(vs)}
        if set(supplied) != set(vs):
            raise ValueError("Supply exactly one rank for every vertex")
        return cls(vs, frozenset(es), tuple((v, number(supplied[v])) for v in vs))

    def atom(self, name: str, *args: str) -> bool:
        if name == "vertex" and len(args) == 1:
            return args[0] in self.vertices
        if name == "edge" and len(args) == 2:
            return (args[0], args[1]) in self.edges
        if name == "neq" and len(args) == 2:
            return args[0] != args[1]
        if name == "le" and len(args) == 2:
            rank = dict(self.ranks)
            return args[0] in rank and args[1] in rank and rank[args[0]] <= rank[args[1]]
        raise ValueError(f"Unknown predicate or arity: {name}/{len(args)}")


@dataclass(frozen=True)
class Constraint:
    scope: str
    predicate: str

    def __post_init__(self) -> None:
        arity = {"unary": 1, "adjacent": 2, "all_pairs": 2}.get(self.scope)
        atoms = {"vertex": 1, "edge": 2, "neq": 2, "le": 2}
        if arity is None or atoms.get(self.predicate) != arity:
            raise ValueError(f"Invalid constraint: {self.scope}/{self.predicate}")


@dataclass(frozen=True)
class SequenceContract:
    constraints: tuple[Constraint, ...]

    @classmethod
    def walk(cls) -> SequenceContract:
        return cls((Constraint("unary", "vertex"), Constraint("adjacent", "edge")))

    @classmethod
    def simple(cls) -> SequenceContract:
        return cls(cls.walk().constraints + (Constraint("all_pairs", "neq"),))

    @classmethod
    def monotone(cls) -> SequenceContract:
        return cls(cls.walk().constraints + (Constraint("all_pairs", "le"),))


@dataclass(frozen=True)
class Request:
    start: str
    end: str
    protected: frozenset[str] = frozenset()
    exact_trace: tuple[str, ...] | None = None


def native_sequence_check(graph: Graph, contract: SequenceContract,
                          evidence: Sequence[str], request: Request | None = None) -> bool:
    """Independent native kernel: inspect all positions of the final sequence.

    No compiled residual or derived join rule is called here.
    """
    word = tuple(evidence)
    if not word:
        return False
    for condition in contract.constraints:
        if condition.scope == "unary":
            for vertex in word:
                if not graph.atom(condition.predicate, vertex):
                    return False
        elif condition.scope == "adjacent":
            for i in range(len(word) - 1):
                if not graph.atom(condition.predicate, word[i], word[i + 1]):
                    return False
        elif condition.scope == "all_pairs":
            for i in range(len(word)):
                for j in range(i + 1, len(word)):
                    if not graph.atom(condition.predicate, word[i], word[j]):
                        return False
        else:
            raise AssertionError("Constraint validation should exclude this case")
    if request is not None:
        if word[0] != request.start or word[-1] != request.end:
            return False
        if not request.protected.issubset(set(word)):
            return False
        if request.exact_trace is not None and word != request.exact_trace:
            return False
    return True


@dataclass(frozen=True)
class Residual:
    predicate: str
    left_slice: str
    right_slice: str


@dataclass(frozen=True)
class CompiledSequenceRule:
    contract: SequenceContract
    residuals: tuple[Residual, ...]
    derivation: tuple[str, ...]

    def failure(self, graph: Graph, left: Sequence[str], right: Sequence[str]) -> dict | None:
        """Check only the derived side conditions, assuming valid inputs."""
        if not left or not right:
            return {"condition": "nonempty inputs"}
        if left[-1] != right[0]:
            return {"condition": "endpoint equality", "left_end": left[-1], "right_start": right[0]}
        for residual in self.residuals:
            for i, x in enumerate(left[:-1]):
                for j, y in enumerate(right[1:], start=1):
                    if not graph.atom(residual.predicate, x, y):
                        return {"condition": residual.predicate, "left_index": i,
                                "right_index": j, "left_vertex": x, "right_vertex": y}
        return None

    def join(self, graph: Graph, left: Sequence[str], right: Sequence[str]) -> tuple[str, ...]:
        """Use the guard to return native evidence; premise checks are charged."""
        if not native_sequence_check(graph, self.contract, left):
            raise ValueError("The left input is not accepted native fragment evidence")
        if not native_sequence_check(graph, self.contract, right):
            raise ValueError("The right input is not accepted native fragment evidence")
        failure = self.failure(graph, left, right)
        if failure is not None:
            raise ValueError("Derived guard failed: " + json.dumps(failure, sort_keys=True))
        return tuple(left) + tuple(right[1:])

    def seed_conditions(self, arity: int) -> tuple[tuple[str, tuple[int, ...]], ...]:
        """Specialize the native quantifier scopes to one or two positions."""
        if arity not in (1, 2):
            raise ValueError("This compiler emits singleton and edge seeds")
        result: list[tuple[str, tuple[int, ...]]] = []
        for condition in self.contract.constraints:
            if condition.scope == "unary":
                indices = ((i,) for i in range(arity))
            elif condition.scope == "adjacent":
                indices = ((i, i + 1) for i in range(arity - 1))
            else:
                indices = combinations(range(arity), 2)
            result.extend((condition.predicate, tuple(index)) for index in indices)
        return tuple(result)

    def seed(self, graph: Graph, vertices: Sequence[str]) -> tuple[str, ...]:
        word = tuple(vertices)
        for predicate, positions in self.seed_conditions(len(word)):
            if not graph.atom(predicate, *(word[i] for i in positions)):
                raise ValueError(f"Seed predicate failed: {predicate}{positions}")
        return word

    def describe(self) -> dict:
        return {
            "raw_splice": "partial endpoint-preserving splice: left ++ tail(right), defined only when last(left)=first(right)",
            "input_assumption": "both nonempty inputs satisfy the native fragment contract",
            "guard": ["last(left) = first(right)"] + [
                f"forall x in left[:-1], y in right[1:]: {r.predicate}(x,y)"
                for r in self.residuals],
            "derivation": list(self.derivation),
            "singleton_seed": [[p, list(i)] for p, i in self.seed_conditions(1)],
            "edge_seed": [[p, list(i)] for p, i in self.seed_conditions(2)],
            "terminal_filter": "requested endpoints; protected vertices are visited; optional exact trace",
        }


def compile_sequence(contract: SequenceContract) -> CompiledSequenceRule:
    """Derive boundary residuals by partitioning quantified positions.

    Branches depend on quantifier scopes, never on the predicate's name.
    All already-checked positions belong to the left input or the right
    input.  An ordered pair not belonging to either is precisely a pair
    from left[:-1] and right[1:].
    """
    residuals: list[Residual] = []
    derivation: list[str] = []
    for condition in contract.constraints:
        if condition.scope == "unary":
            derivation.append(f"{condition.predicate}: every output position is a left or right position; no new obligation")
        elif condition.scope == "adjacent":
            derivation.append(f"{condition.predicate}: every output adjacency is a left or right adjacency because the endpoint is identified; no new obligation")
        elif condition.scope == "all_pairs":
            residuals.append(Residual(condition.predicate, "left[:-1]", "right[1:]"))
            derivation.append(f"{condition.predicate}: partition i<j into left, right, and cross; only left[:-1] x right[1:] is new")
    return CompiledSequenceRule(contract, tuple(residuals), tuple(derivation))


def factor_sequence(graph: Graph, contract: SequenceContract,
                    evidence: Sequence[str]) -> tuple[str, ...]:
    """Construct every accepted sequence using derived singleton/edge seeds."""
    if not native_sequence_check(graph, contract, evidence):
        raise ValueError("Evidence does not satisfy the native fragment contract")
    rule = compile_sequence(contract)
    result = rule.seed(graph, evidence[:1])
    for i in range(len(evidence) - 1):
        result = rule.join(graph, result, rule.seed(graph, evidence[i:i + 2]))
    return result


Monomial = tuple[str, ...]


class Poly:
    """Exact commutative multivariate polynomials for semantic substitution."""

    def __init__(self, terms: Mapping[Monomial, Fraction | int] | None = None):
        cleaned: dict[Monomial, Fraction] = {}
        for monomial, coefficient in (terms or {}).items():
            m = tuple(sorted(monomial))
            cleaned[m] = cleaned.get(m, Fraction(0)) + Fraction(coefficient)
        self.terms = {m: c for m, c in cleaned.items() if c}

    @classmethod
    def var(cls, name: str) -> Poly:
        return cls({(name,): 1})

    @classmethod
    def constant(cls, value: Fraction | int) -> Poly:
        return cls({(): value})

    def __add__(self, other: Poly) -> Poly:
        result = dict(self.terms)
        for m, c in other.terms.items():
            result[m] = result.get(m, Fraction(0)) + c
        return Poly(result)

    def __mul__(self, other: Poly) -> Poly:
        result: dict[Monomial, Fraction] = {}
        for m, c in self.terms.items():
            for n, d in other.terms.items():
                key = tuple(sorted(m + n))
                result[key] = result.get(key, Fraction(0)) + c * d
        return Poly(result)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Poly) and self.terms == other.terms

    def substitute(self, replacements: Mapping[str, Poly]) -> Poly:
        result = Poly()
        for m, c in self.terms.items():
            term = Poly.constant(c)
            for symbol in m:
                term = term * replacements.get(symbol, Poly.var(symbol))
            result = result + term
        return result

    def collect_linear(self, basis: Sequence[str]) -> tuple[tuple[Poly, ...], Poly]:
        basis_set = set(basis)
        columns: dict[str, dict[Monomial, Fraction]] = {b: {} for b in basis}
        rest: dict[Monomial, Fraction] = {}
        for monomial, coefficient in self.terms.items():
            found = [symbol for symbol in monomial if symbol in basis_set]
            if len(found) > 1:
                raise ValueError("Polynomial is not linear in the requested basis")
            if found:
                symbol = found[0]
                remainder = list(monomial)
                remainder.remove(symbol)
                key = tuple(remainder)
                columns[symbol][key] = columns[symbol].get(key, Fraction(0)) + coefficient
            else:
                rest[monomial] = rest.get(monomial, Fraction(0)) + coefficient
        return tuple(Poly(columns[b]) for b in basis), Poly(rest)

    def evaluate(self, valuation: Mapping[str, Fraction]) -> Fraction:
        total = Fraction(0)
        for monomial, coefficient in self.terms.items():
            term = coefficient
            for symbol in monomial:
                term *= valuation[symbol]
            total += term
        return total

    def __str__(self) -> str:
        if not self.terms:
            return "0"
        terms: list[str] = []
        for m, c in sorted(self.terms.items(), key=lambda item: (len(item[0]), item[0])):
            product = "*".join(m)
            if not product:
                terms.append(str(c))
            elif c == 1:
                terms.append(product)
            else:
                terms.append(f"{c}*{product}")
        return " + ".join(terms)


def sum_poly(terms: Iterable[Poly]) -> Poly:
    result = Poly()
    for term in terms:
        result = result + term
    return result


@dataclass(frozen=True)
class Inequality:
    coefficients: tuple[Fraction, ...]
    bound: Fraction

    @classmethod
    def make(cls, coefficients: Iterable[object], bound: object) -> Inequality:
        return cls(tuple(number(c) for c in coefficients), number(bound))

    def to_json(self) -> dict:
        return {"coefficients": [rational_json(c) for c in self.coefficients],
                "bound": rational_json(self.bound)}


@dataclass(frozen=True)
class Certificate:
    weights: tuple[Fraction, ...]
    slack: Fraction

    @classmethod
    def make(cls, weights: Iterable[object], slack: object) -> Certificate:
        return cls(tuple(number(w) for w in weights), number(slack))

    def to_json(self) -> dict:
        return {"weights": [rational_json(w) for w in self.weights],
                "slack": rational_json(self.slack)}


def native_certificate_check(premises: Sequence[Inequality], target: Inequality,
                             evidence: Certificate) -> bool:
    """The independent native kernel uses only the certificate definition."""
    dimension = len(target.coefficients)
    if len(evidence.weights) != len(premises):
        return False
    if any(len(row.coefficients) != dimension for row in premises):
        return False
    if any(w < 0 for w in evidence.weights) or evidence.slack < 0:
        return False
    for j in range(dimension):
        if sum((w * row.coefficients[j] for w, row in zip(evidence.weights, premises)), Fraction(0)) != target.coefficients[j]:
            return False
    bound = sum((w * row.bound for w, row in zip(evidence.weights, premises)), Fraction(0)) + evidence.slack
    return bound == target.bound


def certificate_target(premises: Sequence[Inequality], certificate: Certificate,
                       dimension: int | None = None) -> Inequality:
    if len(certificate.weights) != len(premises):
        raise ValueError("One coefficient per ordered premise is required")
    if dimension is None:
        if not premises:
            raise ValueError("Specify dimension for an empty premise list")
        dimension = len(premises[0].coefficients)
    if any(len(row.coefficients) != dimension for row in premises):
        raise ValueError("Premise dimensions differ")
    coefficients = tuple(sum((w * row.coefficients[j] for w, row in zip(certificate.weights, premises)), Fraction(0)) for j in range(dimension))
    bound = sum((w * row.bound for w, row in zip(certificate.weights, premises)), Fraction(0)) + certificate.slack
    return Inequality(coefficients, bound)


@dataclass(frozen=True)
class DerivedCertificateRule:
    coefficients: tuple[Poly, ...]
    slack: Poly
    trace: tuple[str, ...]

    def apply_raw(self, first: Certificate, second: Certificate) -> Certificate:
        count = len(self.coefficients)
        if len(first.weights) != count or len(second.weights) != count + 1:
            raise ValueError("The second certificate must use the original premises followed by the first target")
        values = {f"lambda_{i}": first.weights[i] for i in range(count)}
        values.update({f"mu_{i}": second.weights[i] for i in range(count)})
        values.update({"beta": second.weights[-1], "s": first.slack, "r": second.slack})
        return Certificate(tuple(p.evaluate(values) for p in self.coefficients), self.slack.evaluate(values))

    def compose(self, premises: Sequence[Inequality], middle: Inequality,
                target: Inequality, first: Certificate, second: Certificate) -> Certificate:
        if not native_certificate_check(premises, middle, first):
            raise ValueError("Invalid first native certificate")
        if not native_certificate_check(tuple(premises) + (middle,), target, second):
            raise ValueError("Invalid second native certificate")
        result = self.apply_raw(first, second)
        if any(w < 0 for w in result.weights) or result.slack < 0:
            raise ValueError("Derived sign guard failed")
        return result

    def describe(self) -> dict:
        return {"weights": [str(p) for p in self.coefficients], "slack": str(self.slack),
                "sign_guard": [str(p) + " >= 0" for p in self.coefficients] + [str(self.slack) + " >= 0"],
                "derivation": list(self.trace)}


def derive_certificate_rule(premise_count: int) -> DerivedCertificateRule:
    """Derive coefficients by substitution in native defining equations.

    The output formula is not supplied as a proof combinator.  The generic
    polynomial engine expands the two native equalities, then collects the
    independent coordinates of the original ordered premise list.
    """
    if premise_count < 0:
        raise ValueError("Premise count cannot be negative")
    var = Poly.var
    xs = tuple(f"x_{i}" for i in range(premise_count))
    bs = tuple(f"b_{i}" for i in range(premise_count))
    middle_coordinate = sum_poly(var(f"lambda_{i}") * var(xs[i]) for i in range(premise_count))
    middle_bound = sum_poly(var(f"lambda_{i}") * var(bs[i]) for i in range(premise_count)) + var("s")
    target_coordinate = sum_poly(var(f"mu_{i}") * var(xs[i]) for i in range(premise_count)) + var("beta") * var("u")
    target_bound = sum_poly(var(f"mu_{i}") * var(bs[i]) for i in range(premise_count)) + var("beta") * var("v") + var("r")
    expanded_coordinate = target_coordinate.substitute({"u": middle_coordinate})
    expanded_bound = target_bound.substitute({"v": middle_bound})
    coefficients, coordinate_remainder = expanded_coordinate.collect_linear(xs)
    bound_coefficients, slack = expanded_bound.collect_linear(bs)
    if coordinate_remainder != Poly() or coefficients != bound_coefficients:
        raise ValueError("The defining equations do not yield one certificate over the original premise list")
    trace = (
        "u = " + str(middle_coordinate), "v = " + str(middle_bound),
        "target coordinate = " + str(target_coordinate), "target bound = " + str(target_bound),
        "substitute u: " + str(expanded_coordinate), "substitute v: " + str(expanded_bound),
        "collect independent original-coordinate variables x_i and b_i; their coefficient polynomials agree",
        "the remaining bound polynomial is the returned slack",
    )
    return DerivedCertificateRule(coefficients, slack, trace)


def infer_sequence(data: dict) -> dict:
    graph_data = data["graph"]
    graph = Graph.make(graph_data["vertices"], graph_data["edges"], graph_data.get("ranks"), graph_data.get("directed", False))
    names = {"walk": SequenceContract.walk, "simple": SequenceContract.simple,
             "monotone": SequenceContract.monotone}
    specification = data["contract"]
    contract = names[specification]() if isinstance(specification, str) else SequenceContract(tuple(Constraint(c["scope"], c["predicate"]) for c in specification["constraints"]))
    left, right = tuple(data["left"]), tuple(data["right"])
    rule = compile_sequence(contract)
    premises_valid = native_sequence_check(graph, contract, left) and native_sequence_check(graph, contract, right)
    output = {"derived_rule": rule.describe(), "left": list(left), "right": list(right),
              "native_premises_valid": premises_valid, "guard_failure": rule.failure(graph, left, right)}
    if premises_valid and output["guard_failure"] is None:
        evidence = rule.join(graph, left, right)
        output["returned_evidence"] = list(evidence)
        output["native_fragment_accepts"] = native_sequence_check(graph, contract, evidence)
        if "request" in data:
            req = data["request"]
            request = Request(req["start"], req["end"], frozenset(req.get("protected", [])),
                              tuple(req["exact_trace"]) if "exact_trace" in req else None)
            output["native_request_accepts"] = native_sequence_check(graph, contract, evidence, request)
    return output


def demo() -> dict:
    graph = {"vertices": ["s", "a", "b", "t"], "edges": [["s", "a"], ["a", "b"], ["a", "t"]]}
    bad = {"graph": graph, "contract": "simple", "left": ["s", "a", "b"], "right": ["b", "a", "t"],
           "request": {"start": "s", "end": "t", "protected": ["b"]}}
    extension = {**graph, "edges": graph["edges"] + [["b", "t"]]}
    fresh = {**bad, "graph": extension, "right": ["b", "t"]}
    premises = (Inequality.make([1, 0], 4), Inequality.make([0, 1], 3), Inequality.make([-1, 0], 1))
    first = Certificate.make([1, 2, 0], 1)
    middle = certificate_target(premises, first)
    second = Certificate.make([0, 0, 1, 2], 1)
    target = certificate_target(premises + (middle,), second)
    rule = derive_certificate_rule(len(premises))
    result = rule.compose(premises, middle, target, first, second)
    return {
        "walk_join": infer_sequence({**bad, "contract": "walk"}),
        "simple_join_rejected": infer_sequence(bad),
        "fresh_simple_join": infer_sequence(fresh),
        "farkas": {"premises_in_order": [p.to_json() for p in premises],
                   "first": first.to_json(), "middle": middle.to_json(),
                   "second": second.to_json(), "target": target.to_json(),
                   "derived_rule": rule.describe(), "returned_evidence": result.to_json(),
                   "native_accepts": native_certificate_check(premises, target, result)},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("demo", help="print complete fresh inferences as JSON")
    seq = commands.add_parser("sequence", help="derive and use a sequence rule")
    seq.add_argument("input", help="JSON request file, or - for standard input")
    args = parser.parse_args()
    if args.command == "demo":
        result = demo()
    else:
        data = json.load(sys.stdin) if args.input == "-" else json.loads(Path(args.input).read_text())
        result = infer_sequence(data)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
