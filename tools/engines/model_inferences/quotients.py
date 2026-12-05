#!/usr/bin/env python3
"""Exact observation-relative inference synthesis for finite-generated varieties.

Input is JSON with these fields:

  generators: nonempty list of finite algebras.  Each algebra has ``name``,
    positive integer ``size``, and ``operations`` mapping operation names to
    {"arity": k, "table": ...}.  Tables may be flat or nested; flattening is
    lexicographic, with the last argument changing fastest.  A constant's
    table is an integer or a singleton list.  All generators use one signature.
  variables: a list of distinct names, disjoint from operation names.
  observations: {"eq": [[s,t],...], "neq": [[s,t],...]}.
    The optional relations ``leq`` and ``nleq`` abbreviate meet(s,t)=s and !=s.
  display: a mapping from displayed names to terms.  A term is a variable,
    a nullary operation name, a displayed alias, or [operation, argument, ...].
    Aliases are expanded before evaluation and may not form cycles.
  probes: optional list of {"id": name, "relation": "eq"|"neq"|"leq"|"nleq",
    "left": term, "right": term}.  If omitted, all equalities between pairs
    of displayed terms are offered as probes.  A brief must explicitly choose
    probes if target terms are not independently inspectable.
  candidate_relations: optional list, default ["eq","neq","leq"] when a
    binary operation named ``meet`` satisfies the semilattice laws in every
    generator, otherwise ["eq","neq"].  Order probes and observations require
    this same checked hypothesis.

The intended class is HSP(generators), not merely the supplied algebras.
Every finite algebra is nonempty.  At least one variable or constant is needed.
Output enumerates exactly the legal generated quotient algebras, every
requested relation between displayed terms, native witnesses, all
inclusion-minimal nonvacuous sufficient conjunctive guards, their weakest
disjunction on realized profiles, and optimal worst-case-depth decision trees.

No dependency beyond Python's standard library is used.  This is an exact
finite procedure, with no polynomial-time claim or implicit search cutoff.
The Python entry point is compile_brief(spec: dict) -> dict.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from typing import Any, Iterable


Term = tuple[Any, ...]


@dataclass(frozen=True)
class Operation:
    name: str
    arity: int
    table: tuple[int, ...]

    def at(self, size: int, arguments: Iterable[int]) -> int:
        index = 0
        for argument in arguments:
            index = index * size + argument
        return self.table[index]


@dataclass(frozen=True)
class Algebra:
    name: str
    size: int
    operations: dict[str, Operation]


def _flatten(value: Any) -> list[int]:
    if isinstance(value, int) and not isinstance(value, bool):
        return [value]
    if isinstance(value, list):
        result: list[int] = []
        for item in value:
            result.extend(_flatten(item))
        return result
    raise ValueError("An operation table must be an integer or a nested list of integers")


def read_algebra(data: dict[str, Any]) -> Algebra:
    size = data.get("size")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError("Each generator size must be a positive integer")
    raw_operations = data.get("operations")
    if not isinstance(raw_operations, dict):
        raise ValueError("Each generator must specify an operations mapping")
    operations: dict[str, Operation] = {}
    for name, raw in sorted(raw_operations.items()):
        arity = raw.get("arity")
        if not isinstance(arity, int) or isinstance(arity, bool) or arity < 0:
            raise ValueError(f"Invalid arity for {name!r}")
        table = tuple(_flatten(raw.get("table")))
        if len(table) != size**arity:
            raise ValueError(f"Operation {name!r} needs {size**arity} table entries")
        if any(value < 0 or value >= size for value in table):
            raise ValueError(f"Operation {name!r} has a value outside its algebra")
        operations[name] = Operation(name, arity, table)
    return Algebra(str(data.get("name", "generator")), size, operations)


def algebra_json(algebra: Algebra) -> dict[str, Any]:
    return {
        "name": algebra.name,
        "size": algebra.size,
        "operations": {
            name: {"arity": operation.arity, "table": list(operation.table)}
            for name, operation in algebra.operations.items()
        },
    }


def term_json(term: Term) -> Any:
    if term[0] == "var":
        return term[1]
    if not term[2]:
        return term[1]
    return [term[1], *(term_json(argument) for argument in term[2])]


def term_text(term: Term) -> str:
    if term[0] == "var":
        return term[1]
    name, arguments = term[1], term[2]
    if not arguments:
        return name
    if name in ("meet", "join") and len(arguments) == 2:
        symbol = "∧" if name == "meet" else "∨"
        return f"({term_text(arguments[0])} {symbol} {term_text(arguments[1])})"
    return f"{name}({', '.join(map(term_text, arguments))})"


class TermReader:
    def __init__(self, variables: list[str], signature: dict[str, int], aliases: dict[str, Any]):
        self.variables = set(variables)
        self.signature = signature
        self.aliases = aliases

    def read(self, value: Any, trail: tuple[str, ...] = ()) -> Term:
        if isinstance(value, int) and not isinstance(value, bool):
            value = str(value)
        if isinstance(value, str):
            if value in self.variables:
                return ("var", value)
            if self.signature.get(value) == 0:
                return ("op", value, ())
            if value in self.aliases:
                if value in trail:
                    raise ValueError("Cyclic displayed aliases: " + " -> ".join((*trail, value)))
                return self.read(self.aliases[value], (*trail, value))
            raise ValueError(f"Unknown term name {value!r}")
        if isinstance(value, dict) and "op" in value:
            value = [value["op"], *value.get("args", [])]
        if not isinstance(value, list) or not value or not isinstance(value[0], str):
            raise ValueError(f"Invalid term: {value!r}")
        operation = value[0]
        if operation not in self.signature:
            raise ValueError(f"Unknown operation {operation!r}")
        if len(value) - 1 != self.signature[operation]:
            raise ValueError(f"Wrong number of arguments to {operation!r}")
        return ("op", operation, tuple(self.read(argument, trail) for argument in value[1:]))


@dataclass
class FreeAlgebra:
    algebra: Algebra
    terms: list[Term]
    vectors: list[tuple[int, ...]]
    indices: dict[tuple[int, ...], int]
    variable_indices: dict[str, int]
    generator_blocks: list[dict[str, Any]]


def free_algebra(generators: list[Algebra], variables: list[str]) -> FreeAlgebra:
    """Generate the algebra of term functions on all generator valuations."""
    signature = {name: op.arity for name, op in generators[0].operations.items()}
    blocks: list[tuple[Algebra, list[tuple[int, ...]], int]] = []
    public_blocks: list[dict[str, Any]] = []
    offset = 0
    for generator in generators:
        valuations = list(product(range(generator.size), repeat=len(variables)))
        blocks.append((generator, valuations, offset))
        public_blocks.append({"generator": generator.name, "offset": offset, "length": len(valuations)})
        offset += len(valuations)
    vectors: list[tuple[int, ...]] = []
    terms: list[Term] = []
    indices: dict[tuple[int, ...], int] = {}

    def add(vector: tuple[int, ...], term: Term) -> int:
        if vector not in indices:
            indices[vector] = len(vectors)
            vectors.append(vector)
            terms.append(term)
        return indices[vector]

    variable_indices: dict[str, int] = {}
    for position, variable in enumerate(variables):
        vector = tuple(value[position] for _, valuations, _ in blocks for value in valuations)
        variable_indices[variable] = add(vector, ("var", variable))

    def apply_vector(name: str, arguments: tuple[int, ...]) -> tuple[int, ...]:
        result: list[int] = []
        for generator, valuations, start in blocks:
            operation = generator.operations[name]
            for coordinate in range(start, start + len(valuations)):
                result.append(operation.at(generator.size, (vectors[a][coordinate] for a in arguments)))
        return tuple(result)

    for name, arity in signature.items():
        if arity == 0:
            add(apply_vector(name, ()), ("op", name, ()))
    if not vectors:
        raise ValueError("At least one variable or a nullary operation is required")
    cursor = 0
    while cursor < len(vectors):
        for name, arity in signature.items():
            if arity == 0:
                continue
            for arguments in product(range(cursor + 1), repeat=arity):
                if cursor not in arguments:
                    continue
                add(apply_vector(name, arguments), ("op", name, tuple(terms[a] for a in arguments)))
        cursor += 1
    size = len(vectors)
    operations = {
        name: Operation(name, arity, tuple(
            indices[apply_vector(name, arguments)]
            for arguments in product(range(size), repeat=arity)
        ))
        for name, arity in signature.items()
    }
    return FreeAlgebra(Algebra("free", size, operations), terms, vectors, indices,
                       variable_indices, public_blocks)


def term_evaluator(algebra: Algebra, variable_values: dict[str, int]):
    @lru_cache(maxsize=None)
    def evaluate(term: Term) -> int:
        if term[0] == "var":
            return variable_values[term[1]]
        operation = algebra.operations[term[1]]
        return operation.at(algebra.size, (evaluate(argument) for argument in term[2]))
    return evaluate


def congruence_closure(algebra: Algebra, pairs: Iterable[tuple[int, int]],
                       base: tuple[int, ...] | None = None) -> tuple[int, ...]:
    """Least congruence extending base and identifying every supplied pair."""
    parent = list(range(algebra.size))

    def find(value: int) -> int:
        while value != parent[value]:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    def unite(left: int, right: int) -> bool:
        left, right = find(left), find(right)
        if left == right:
            return False
        parent[max(left, right)] = min(left, right)
        return True

    if base is not None:
        representatives: dict[int, int] = {}
        for value, block in enumerate(base):
            if block in representatives:
                unite(value, representatives[block])
            else:
                representatives[block] = value
    for left, right in pairs:
        unite(left, right)
    changed = True
    while changed:
        changed = False
        for operation in algebra.operations.values():
            outputs: dict[tuple[int, ...], int] = {}
            for arguments, output in zip(product(range(algebra.size), repeat=operation.arity), operation.table):
                key = tuple(find(argument) for argument in arguments)
                if key in outputs:
                    changed = unite(output, outputs[key]) or changed
                else:
                    outputs[key] = output
    roots = [find(value) for value in range(algebra.size)]
    numbering = {root: index for index, root in enumerate(sorted(set(roots)))}
    return tuple(numbering[root] for root in roots)


def quotient(algebra: Algebra, congruence: tuple[int, ...], name: str) -> tuple[Algebra, list[int]]:
    representatives = [congruence.index(block) for block in range(max(congruence) + 1)]
    size = len(representatives)
    operations = {
        op.name: Operation(op.name, op.arity, tuple(
            congruence[op.at(algebra.size, (representatives[a] for a in arguments))]
            for arguments in product(range(size), repeat=op.arity)
        ))
        for op in algebra.operations.values()
    }
    return Algebra(name, size, operations), representatives


def legal_congruences(algebra: Algebra, disequalities: list[tuple[int, int]]) -> list[tuple[int, ...]]:
    """Enumerate all congruences that preserve the required disequalities.

    A legal congruence theta can be reached from equality by adjoining pairs
    from theta; all intermediate congruences remain subsets of theta.  Thus
    pruning a congruence that violates a disequality loses no legal result.
    """
    if any(left == right for left, right in disequalities):
        return []
    identity = tuple(range(algebra.size))
    seen = {identity}
    pending = deque([identity])
    while pending:
        base = pending.popleft()
        representatives = [base.index(block) for block in range(max(base) + 1)]
        for left, right in combinations(representatives, 2):
            generated = congruence_closure(algebra, [(left, right)], base)
            if generated in seen or any(generated[x] == generated[y] for x, y in disequalities):
                continue
            seen.add(generated)
            pending.append(generated)
    return sorted(seen)


@dataclass(frozen=True)
class Atom:
    identifier: str
    relation: str
    left_term: Term
    right_term: Term
    left_value: int
    right_value: int
    inverted: bool

    def holds(self, congruence: tuple[int, ...]) -> bool:
        equal = congruence[self.left_value] == congruence[self.right_value]
        return not equal if self.inverted else equal

    def description(self) -> dict[str, Any]:
        return {"id": self.identifier, "relation": self.relation,
                "left": term_json(self.left_term), "right": term_json(self.right_term)}


def make_atom(identifier: str, relation: str, left: Term, right: Term,
              algebra: Algebra, evaluate) -> Atom:
    x, y = evaluate(left), evaluate(right)
    if relation in ("leq", "nleq"):
        if "meet" not in algebra.operations or algebra.operations["meet"].arity != 2:
            raise ValueError("Order atoms require a binary operation named 'meet'")
        x, y = algebra.operations["meet"].at(algebra.size, (x, y)), x
    elif relation not in ("eq", "neq"):
        raise ValueError(f"Unknown atomic relation {relation!r}")
    return Atom(identifier, relation, left, right, x, y, relation in ("neq", "nleq"))


def _bits(mask: int) -> tuple[int, ...]:
    return tuple(index for index in range(mask.bit_length()) if mask & (1 << index))


def minimal_hitting_sets(edges: Iterable[int]) -> list[int]:
    """All inclusion-minimal sets meeting every supplied nonempty edge."""
    def antichain(values: Iterable[int]) -> list[int]:
        kept: list[int] = []
        for value in sorted(set(values), key=lambda x: (x.bit_count(), _bits(x))):
            if not any(previous & value == previous for previous in kept):
                kept.append(value)
        return kept

    edge_list = antichain(edges)
    if any(edge == 0 for edge in edge_list):
        raise ValueError("An empty difference set cannot be separated")
    transversals = [0]
    for edge in edge_list:
        extended: list[int] = []
        for transversal in transversals:
            if transversal & edge:
                extended.append(transversal)
            else:
                extended.extend(transversal | (1 << position) for position in _bits(edge))
        transversals = antichain(extended)
    return transversals


def guard_and_tree(truth: int, world_count: int, probes: list[Atom],
                   probe_truths: list[int]) -> dict[str, Any]:
    """Exact guards and optimal decision tree for one Boolean candidate."""
    all_worlds = (1 << world_count) - 1
    positive = [world for world in range(world_count) if truth & (1 << world)]
    negative = [world for world in range(world_count) if not truth & (1 << world)]
    profiles: dict[tuple[bool, ...], list[int]] = {}
    for world in range(world_count):
        profile = tuple(bool(mask & (1 << world)) for mask in probe_truths)
        profiles.setdefault(profile, []).append(world)
    safe_profiles: list[tuple[bool, ...]] = []
    mixed: list[dict[str, Any]] = []
    negative_profiles: list[tuple[bool, ...]] = []
    for profile, worlds in sorted(profiles.items()):
        yes = [world for world in worlds if truth & (1 << world)]
        no = [world for world in worlds if not truth & (1 << world)]
        if no:
            negative_profiles.append(profile)
        if yes and not no:
            safe_profiles.append(profile)
        if yes and no:
            mixed.append({"profile": list(profile), "positive_world": yes[0], "negative_world": no[0]})
    clauses: set[tuple[tuple[int, bool], ...]] = set()
    for profile in safe_profiles:
        differences = [sum(1 << i for i, (x, y) in enumerate(zip(profile, other)) if x != y)
                       for other in negative_profiles]
        for selected in minimal_hitting_sets(differences):
            clauses.add(tuple((i, profile[i]) for i in _bits(selected)))
    minimal_clauses: list[tuple[tuple[int, bool], ...]] = []
    for clause in sorted(clauses, key=lambda x: (len(x), x)):
        literal_set = set(clause)
        if not any(set(previous).issubset(literal_set) for previous in minimal_clauses):
            minimal_clauses.append(clause)
    guard = {
        "interpretation": "OR of the listed AND clauses; [] is false and [[]] is true",
        "complete_on_realized_profiles": True,
        "all_inclusion_minimal_nonvacuous_conjunctions": True,
        "clauses": [[{"probe": probes[index].identifier, "value": value} for index, value in clause]
                    for clause in minimal_clauses],
        "safe_profiles": [list(profile) for profile in safe_profiles],
        "mixed_profiles": mixed,
    }
    if mixed:
        decision_tree: dict[str, Any] = {
            "possible": False, "depth": None,
            "indistinguishable_worlds": [mixed[0]["positive_world"], mixed[0]["negative_world"]],
        }
    else:
        @lru_cache(maxsize=None)
        def solve(worlds: int) -> tuple[int, dict[str, Any]]:
            if worlds & truth == 0:
                return 0, {"result": False}
            if worlds & (all_worlds ^ truth) == 0:
                return 0, {"result": True}
            choices: list[tuple[int, str, dict[str, Any]]] = []
            for index, mask in enumerate(probe_truths):
                yes, no = worlds & mask, worlds & (all_worlds ^ mask)
                if not yes or not no:
                    continue
                yes_depth, yes_tree = solve(yes)
                no_depth, no_tree = solve(no)
                choices.append((1 + max(yes_depth, no_depth), probes[index].identifier,
                                {"probe": probes[index].identifier, "false": no_tree, "true": yes_tree}))
            if not choices:
                raise AssertionError("Pure full profiles must yield a distinguishing probe")
            depth, _, tree = min(choices, key=lambda x: (x[0], x[1]))
            return depth, tree
        depth, tree = solve(all_worlds)
        decision_tree = {"possible": True, "depth": depth, "tree": tree}
    return {
        "status": "forced" if not negative else ("refuted" if not positive else "conditional"),
        "positive_worlds": positive, "negative_worlds": negative,
        "positive_witness": positive[0] if positive else None,
        "negative_witness": negative[0] if negative else None,
        "guard": guard, "decision_tree": decision_tree,
    }


def compile_brief(spec: dict[str, Any]) -> dict[str, Any]:
    raw_generators = spec.get("generators")
    if not isinstance(raw_generators, list) or not raw_generators:
        raise ValueError("A nonempty generators list is required")
    generators = [read_algebra(generator) for generator in raw_generators]
    signature = {name: op.arity for name, op in generators[0].operations.items()}
    if any({name: op.arity for name, op in generator.operations.items()} != signature for generator in generators):
        raise ValueError("All generators must have exactly the same operation names and arities")
    has_meet_order = signature.get("meet") == 2
    if has_meet_order:
        for generator in generators:
            meet = generator.operations["meet"]
            m = lambda x, y: meet.at(generator.size, (x, y))
            values = range(generator.size)
            if (any(m(x, x) != x for x in values)
                    or any(m(x, y) != m(y, x) for x, y in product(values, repeat=2))
                    or any(m(m(x, y), z) != m(x, m(y, z)) for x, y, z in product(values, repeat=3))):
                has_meet_order = False
                break
    variables = spec.get("variables")
    if not isinstance(variables, list) or any(not isinstance(v, str) for v in variables):
        raise ValueError("variables must be a list of distinct strings")
    if len(set(variables)) != len(variables) or set(variables) & set(signature):
        raise ValueError("Variable names must be distinct and disjoint from operation names")
    display = spec.get("display")
    if not isinstance(display, dict) or any(not isinstance(name, str) for name in display):
        raise ValueError("display must map displayed names to terms")
    reader = TermReader(variables, signature, display)
    displayed_terms = {name: reader.read(term) for name, term in display.items()}
    for name, term in displayed_terms.items():
        if name in variables or signature.get(name) == 0:
            if term != reader.read(name):
                raise ValueError(f"Displayed alias {name!r} conflicts with a native symbol")
    free = free_algebra(generators, variables)
    evaluate_free = term_evaluator(free.algebra, free.variable_indices)
    observations = spec.get("observations", {})
    if not isinstance(observations, dict) or set(observations) - {"eq", "neq", "leq", "nleq"}:
        raise ValueError("observations must use only eq, neq, leq, and nleq")
    if not has_meet_order and any(observations.get(relation) for relation in ("leq", "nleq")):
        raise ValueError("Order observations require 'meet' to be a semilattice operation in every generator")
    equality_pairs: list[tuple[int, int]] = []
    disequality_pairs: list[tuple[int, int]] = []
    parsed_observations: list[dict[str, Any]] = []
    for relation, pairs in observations.items():
        for index, pair in enumerate(pairs):
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("Each observation must be a pair of terms")
            atom = make_atom(f"observation:{relation}:{index}", relation, reader.read(pair[0]), reader.read(pair[1]),
                             free.algebra, evaluate_free)
            destination = disequality_pairs if atom.inverted else equality_pairs
            destination.append((atom.left_value, atom.right_value))
            parsed_observations.append(atom.description())
    premise_congruence = congruence_closure(free.algebra, equality_pairs)
    premise, premise_representatives = quotient(free.algebra, premise_congruence, "premise_quotient")
    premise_variables = {name: premise_congruence[value] for name, value in free.variable_indices.items()}
    evaluate = term_evaluator(premise, premise_variables)
    required_distinctions = [(premise_congruence[x], premise_congruence[y]) for x, y in disequality_pairs]
    congruences = legal_congruences(premise, required_distinctions)
    result: dict[str, Any] = {
        "semantics": "All models in HSP(generators), with the stated variable observations",
        "signature": signature,
        "meet_defines_partial_order": has_meet_order,
        "variables": variables,
        "observations": parsed_observations,
        "display": {name: term_json(term) for name, term in displayed_terms.items()},
        "free": {**algebra_json(free.algebra), "representative_terms": [term_json(t) for t in free.terms],
                 "generator_blocks": free.generator_blocks,
                 "coordinate_convention": "Within a block: lexicographic valuations, last variable fastest"},
        "premise_quotient": {**algebra_json(premise), "map_from_free": list(premise_congruence),
                              "representative_terms": [term_json(free.terms[i]) for i in premise_representatives],
                              "variables": premise_variables},
        "statistics": {"free_size": free.algebra.size, "premise_quotient_size": premise.size,
                       "legal_quotients": len(congruences)},
        "consistent": bool(congruences),
        "worlds": [], "probes": [], "candidates": [],
    }
    if not congruences:
        result["inconsistency"] = {"collapsed_disequalities": [
            {"left": x, "right": y} for x, y in required_distinctions if x == y
        ]}
        return result
    for index, congruence in enumerate(congruences):
        native, representatives = quotient(premise, congruence, f"world_{index}")
        result["worlds"].append({
            "id": index, "congruence": list(congruence), "native_algebra": algebra_json(native),
            "variables": {name: congruence[value] for name, value in premise_variables.items()},
            "display_values": {name: congruence[evaluate(term)] for name, term in displayed_terms.items()},
            "representative_terms": [term_json(free.terms[premise_representatives[value]]) for value in representatives],
        })
    probes: list[Atom] = []
    raw_probes = spec.get("probes")
    if raw_probes is None:
        raw_probes = [{"id": f"eq:{left}:{right}", "relation": "eq", "left": left, "right": right}
                      for left, right in combinations(displayed_terms, 2)]
    if not isinstance(raw_probes, list):
        raise ValueError("probes must be a list")
    for index, raw in enumerate(raw_probes):
        if raw.get("relation", "eq") in ("leq", "nleq") and not has_meet_order:
            raise ValueError("Order probes require 'meet' to be a semilattice operation in every generator")
        probes.append(make_atom(str(raw.get("id", f"probe_{index}")), raw.get("relation", "eq"),
                                reader.read(raw["left"]), reader.read(raw["right"]), premise, evaluate))
    if len({probe.identifier for probe in probes}) != len(probes):
        raise ValueError("Probe IDs must be distinct")
    probe_truths = [sum((1 << index) for index, congruence in enumerate(congruences) if probe.holds(congruence))
                    for probe in probes]
    result["probes"] = [probe.description() for probe in probes]
    for index, world in enumerate(result["worlds"]):
        world["probe_values"] = {probe.identifier: bool(mask & (1 << index))
                                 for probe, mask in zip(probes, probe_truths)}
    relations = spec.get("candidate_relations", ["eq", "neq", "leq"] if has_meet_order else ["eq", "neq"])
    if not isinstance(relations, list) or set(relations) - {"eq", "neq", "leq", "nleq"}:
        raise ValueError("Unknown candidate relation")
    if not has_meet_order and set(relations) & {"leq", "nleq"}:
        raise ValueError("Order candidates require 'meet' to be a semilattice operation in every generator")
    analyses: dict[int, dict[str, Any]] = {}
    for relation in relations:
        name_pairs = (combinations(displayed_terms, 2) if relation in ("eq", "neq") else
                      ((left, right) for left in displayed_terms for right in displayed_terms if left != right))
        for left_name, right_name in name_pairs:
            atom = make_atom(f"{relation}:{left_name}:{right_name}", relation,
                             displayed_terms[left_name], displayed_terms[right_name], premise, evaluate)
            truth = sum((1 << index) for index, congruence in enumerate(congruences) if atom.holds(congruence))
            if truth not in analyses:
                analyses[truth] = guard_and_tree(truth, len(congruences), probes, probe_truths)
            result["candidates"].append({**atom.description(), "display_left": left_name,
                                          "display_right": right_name, **analyses[truth]})
    result["statistics"]["candidate_count"] = len(result["candidates"])
    result["statistics"]["distinct_candidate_truth_sets"] = len(analyses)
    return result
