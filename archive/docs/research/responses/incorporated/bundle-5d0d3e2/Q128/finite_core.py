#!/usr/bin/env python3
"""Complete finite native grounding and evidence operations for Q128-06.

No diagram kind, account alignment, identity policy, or fresh subject is built in.
Relation domains and native task referents must come from the original brief.
The finite Boolean constraint language below is structurally total. An optional
Python callback is a convenience, explicitly outside automatic totality admission.
A shape warrant records the caller's native justification; a string is not a proof.

Belief/residual minimization and guaranteed-observation fixed points reuse the
downstream constructions credited to the supplied Q198 result. The upstream
addition is exhaustive enumeration of the admitted native interpretation tables.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import permutations, product
import json
from math import comb, factorial, prod
from types import MappingProxyType
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

Atom = str
Relation = frozenset[tuple[Atom, ...]]
Belief = frozenset[str]


def value_key(value: Any) -> tuple:
    """Injective typed key for finite ordinary Python values; no float coercion."""
    if value is None:
        return ("null",)
    if type(value) is bool:
        return ("bool", value)
    if type(value) is int:
        return ("int", value)
    if type(value) is str:
        return ("str", value)
    if type(value) is tuple:
        return ("tuple", tuple(value_key(item) for item in value))
    if type(value) is list:
        return ("list", tuple(value_key(item) for item in value))
    if type(value) in (set, frozenset):
        return ("set", tuple(sorted(value_key(item) for item in value)))
    if isinstance(value, Mapping):
        if any(type(key) is not str for key in value):
            raise TypeError("Finite answer dictionaries require string field names")
        return ("map", tuple((key, value_key(value[key])) for key in sorted(value)))
    raise TypeError("An exact finite answer needs a declared finite-value encoding: " + type(value).__name__)


def json_value(value: Any) -> Any:
    """JSON serialization preserving native tuple/set/map distinctions."""
    value_key(value)
    if value is None or type(value) in (bool, int, str):
        return value
    if type(value) is list:
        return [json_value(item) for item in value]
    if type(value) is tuple:
        return {"$tuple": [json_value(item) for item in value]}
    if type(value) in (set, frozenset):
        return {"$set": [json_value(item) for item in sorted(value, key=value_key)]}
    return {"$map": [[key, json_value(value[key])] for key in sorted(value)]}


def _distinct_strings(values: Iterable[str], label: str) -> tuple[str, ...]:
    result = tuple(values)
    if any(type(value) is not str for value in result) or len(result) != len(set(result)):
        raise ValueError(label + " must consist of distinct strings")
    return result


@dataclass(frozen=True)
class RelationSpec:
    name: str
    domains: tuple[tuple[Atom, ...], ...]
    shape: str = "relation"
    warrant: str | None = None

    def __post_init__(self):
        if type(self.name) is not str or not self.name:
            raise ValueError("A relation needs a nonempty role name")
        object.__setattr__(self, "domains", tuple(_distinct_strings(domain, "A native role domain") for domain in self.domains))
        shapes = {"relation", "partial_function", "function", "partial_injection", "injection", "bijection", "total_relation"}
        if self.shape not in shapes:
            raise ValueError("Unknown relation shape")
        if self.shape != "relation":
            if len(self.domains) != 2:
                raise ValueError("A function/injection/total-relation shape requires two domains")
            if type(self.warrant) is not str or not self.warrant.strip():
                raise ValueError("Shape pruning requires a recorded native warrant; its truth is not inferred from this string")


def relation_count(spec: RelationSpec) -> int:
    if spec.shape == "relation":
        return 1 << prod(map(len, spec.domains))
    n, m = map(len, spec.domains)
    if spec.shape == "partial_function":
        return (m + 1) ** n
    if spec.shape == "function":
        return m ** n
    if spec.shape == "total_relation":
        return ((1 << m) - 1) ** n
    if spec.shape == "partial_injection":
        return sum(comb(n, k) * factorial(m) // factorial(m - k) for k in range(min(n, m) + 1))
    if spec.shape == "injection":
        return factorial(m) // factorial(m - n) if n <= m else 0
    return factorial(n) if n == m else 0


def enumerate_relations(spec: RelationSpec) -> Iterator[Relation]:
    """Every relation satisfying the declared shape, exactly once."""
    if spec.shape == "relation":
        positions = tuple(product(*spec.domains))
        for mask in range(1 << len(positions)):
            yield frozenset(position for index, position in enumerate(positions) if mask & (1 << index))
        return
    left, right = spec.domains
    if spec.shape == "total_relation":
        choices = [tuple(right[j] for j in range(len(right)) if mask & (1 << j))
                   for mask in range(1, 1 << len(right))]
        for row_images in product(choices, repeat=len(left)):
            yield frozenset((x, y) for x, images in zip(left, row_images) for y in images)
        return
    if spec.shape in {"injection", "bijection"}:
        if spec.shape == "bijection" and len(left) != len(right):
            return
        for images in permutations(right, len(left)):
            yield frozenset(zip(left, images))
        return
    absent = object()
    choices = right if spec.shape == "function" else (absent, *right)
    for images in product(choices, repeat=len(left)):
        present = [y for y in images if y is not absent]
        if spec.shape == "partial_injection" and len(present) != len(set(present)):
            continue
        yield frozenset((x, y) for x, y in zip(left, images) if y is not absent)


def interpretation_key(relations: Mapping[str, Relation]) -> tuple:
    return tuple((name, tuple(sorted(relations[name]))) for name in sorted(relations))


class FiniteConstraint:
    """Finite propositional/cardinality constraints over typed incidence tables.

    Expressions are dictionaries with exact fields:
      {"op":"true"} or {"op":"false"}
      {"op":"member", "relation":name, "tuple":[native atoms]}
      {"op":"not", "arg":expression}
      {"op":"and"|"or", "args":[expressions]}
      {"op":"implies", "left":expression, "right":expression}
      {"op":"cardinality", "relation":name, "min":integer, "max":integer}
    Empty conjunction/disjunction mean true/false. Every expression is finite and
    every membership or cardinality test has an explicitly finite native support.
    """

    def __init__(self, specifications: Sequence[RelationSpec], expression: Mapping[str, Any]):
        self.specifications = {spec.name: spec for spec in specifications}
        if len(self.specifications) != len(specifications):
            raise ValueError("Relation role names must be distinct")
        # A JSON copy forbids cyclic host-language graphs and retained mutable aliases.
        self.expression = json.loads(json.dumps(expression, allow_nan=False))
        self._validate(self.expression)

    def _validate(self, node):
        if type(node) is not dict or type(node.get("op")) is not str:
            raise ValueError("A finite constraint needs an explicit operation")
        op = node["op"]
        fields = {"true": {"op"}, "false": {"op"}, "member": {"op", "relation", "tuple"},
                  "not": {"op", "arg"}, "and": {"op", "args"}, "or": {"op", "args"},
                  "implies": {"op", "left", "right"}, "cardinality": {"op", "relation", "min", "max"}}
        if op not in fields or set(node) != fields[op]:
            raise ValueError("Unknown or malformed finite constraint")
        if op in {"member", "cardinality"}:
            if node["relation"] not in self.specifications:
                raise ValueError("Constraint references an undeclared native role")
            spec = self.specifications[node["relation"]]
            if op == "member":
                values = node["tuple"]
                if type(values) is not list or len(values) != len(spec.domains):
                    raise ValueError("Constraint incidence has the wrong arity")
                if any(type(value) is not str or value not in domain for value, domain in zip(values, spec.domains)):
                    raise ValueError("Constraint incidence uses a value outside its native domain")
            elif type(node["min"]) is not int or type(node["max"]) is not int or not 0 <= node["min"] <= node["max"]:
                raise ValueError("Cardinality bounds must be nonnegative ordered integers")
        elif op == "not":
            self._validate(node["arg"])
        elif op in {"and", "or"}:
            if type(node["args"]) is not list:
                raise ValueError("A Boolean connective requires a finite list")
            for arg in node["args"]:
                self._validate(arg)
        elif op == "implies":
            self._validate(node["left"])
            self._validate(node["right"])

    def __call__(self, relations: Mapping[str, Relation]) -> bool:
        if set(relations) != set(self.specifications):
            raise ValueError("A grounding must assign every declared role exactly once")

        def go(node):
            op = node["op"]
            if op == "true":
                return True
            if op == "false":
                return False
            if op == "member":
                return tuple(node["tuple"]) in relations[node["relation"]]
            if op == "cardinality":
                return node["min"] <= len(relations[node["relation"]]) <= node["max"]
            if op == "not":
                return not go(node["arg"])
            if op == "and":
                return all(go(arg) for arg in node["args"])
            if op == "or":
                return any(go(arg) for arg in node["args"])
            return not go(node["left"]) or go(node["right"])

        return go(self.expression)


@dataclass(frozen=True)
class Interpretation:
    id: str
    tables: tuple[tuple[str, Relation], ...]

    @property
    def relations(self) -> dict[str, Relation]:
        return dict(self.tables)

    def __getitem__(self, name: str) -> Relation:
        return self.relations[name]


@dataclass(frozen=True)
class GroundingResult:
    status: str
    candidates: tuple[Interpretation, ...]
    examined: int
    total_after_declared_shapes: int
    total_before_declared_shapes: int
    role_counts: Mapping[str, int]
    structurally_total_constraint_filter: bool
    shape_warrants: Mapping[str, str]


def enumerate_groundings(specifications: Sequence[RelationSpec], constraint: FiniteConstraint | None = None,
                         native_ok: Callable[[Mapping[str, Relation]], bool] | None = None,
                         max_candidates: int | None = None) -> GroundingResult:
    """Exhaust every joint typed relation assignment and retain native-valid ones.

    The optional native_ok callback does not receive automatic totality admission.
    Prefer FiniteConstraint for the theorem's directly checked implementation.
    A budget returns status='incomplete'; accepted-so-far candidates then prove no
    completeness or impossibility claim. Shape warrants are recorded, not proved.
    """
    specs = tuple(specifications)
    names = _distinct_strings((spec.name for spec in specs), "Native role names")
    if constraint is None:
        constraint = FiniteConstraint(specs, {"op": "true"})
    if set(constraint.specifications) != set(names):
        raise ValueError("Constraint and candidate domains disagree")
    for spec in specs:
        if constraint.specifications[spec.name] != spec:
            raise ValueError("Constraint uses a different native role specification")
    if max_candidates is not None and (type(max_candidates) is not int or max_candidates < 0):
        raise ValueError("A candidate budget must be a nonnegative integer")
    counts = {spec.name: relation_count(spec) for spec in specs}
    total = prod(counts.values())
    unpruned = prod(1 << prod(map(len, spec.domains)) for spec in specs)
    accepted, examined = [], 0

    def candidates(index, values):
        if index == len(specs):
            yield dict(values)
            return
        spec = specs[index]
        for table in enumerate_relations(spec):
            values[spec.name] = table
            yield from candidates(index + 1, values)
        values.pop(spec.name, None)

    for values in candidates(0, {}):
        if max_candidates is not None and examined == max_candidates:
            break
        identity = "h" + str(examined)
        examined += 1
        if constraint(values) and (native_ok is None or native_ok(values)):
            accepted.append(Interpretation(identity, tuple((name, values[name]) for name in names)))
    return GroundingResult("complete" if examined == total else "incomplete", tuple(accepted), examined, total,
                           unpruned, MappingProxyType(counts), native_ok is None,
                           MappingProxyType({spec.name: spec.warrant for spec in specs if spec.shape != "relation"}))


@dataclass(frozen=True)
class NativeSystem:
    states: tuple[str, ...]
    actions: tuple[str, ...]
    reports: tuple[str, ...]
    steps: Mapping[tuple[str, str], frozenset[tuple[str, str]]]

    def __post_init__(self):
        object.__setattr__(self, "states", _distinct_strings(self.states, "Native states"))
        object.__setattr__(self, "actions", _distinct_strings(self.actions, "Native actions"))
        object.__setattr__(self, "reports", _distinct_strings(self.reports, "Native report values"))
        copied = {}
        for key, edges in self.steps.items():
            if type(key) is not tuple or len(key) != 2 or key[0] not in self.states or key[1] not in self.actions:
                raise ValueError("A native step key uses an undeclared state or action")
            frozen = frozenset(edges)
            if any(type(edge) is not tuple or len(edge) != 2 or edge[0] not in self.reports or edge[1] not in self.states for edge in frozen):
                raise ValueError("A native step uses an undeclared report or successor")
            copied[key] = frozen
        object.__setattr__(self, "steps", MappingProxyType(copied))


def checked_belief(system: NativeSystem, states: Iterable[str]) -> Belief:
    result = frozenset(states)
    if not result <= set(system.states):
        raise ValueError("Evidence references a state outside the native universe")
    return result


def advance(system: NativeSystem, belief: Iterable[str], action: str, report: str) -> Belief:
    prior = checked_belief(system, belief)
    if action not in system.actions or report not in system.reports:
        raise ValueError("Action or report is outside the native contract")
    return frozenset(target for source in prior for observed, target in system.steps.get((source, action), ()) if observed == report)


def successors(system: NativeSystem, belief: Iterable[str], action: str) -> dict[str, Belief]:
    prior = checked_belief(system, belief)
    if action not in system.actions:
        raise ValueError("Unknown native action")
    return {report: result for report in system.reports if (result := advance(system, prior, action, report))}


def trace_witnesses(system: NativeSystem, initial: Iterable[str], path: Sequence[tuple[str, str]]) -> tuple[tuple[str, ...], ...]:
    """All native state sequences for a recorded action/report path; none chosen actual."""
    traces = [(state,) for state in sorted(checked_belief(system, initial))]
    for action, report in path:
        if action not in system.actions or report not in system.reports:
            raise ValueError("A path uses an undeclared native action or report")
        traces = [(*trace, target) for trace in traces
                  for observed, target in sorted(system.steps.get((trace[-1], action), ())) if observed == report]
    return tuple(traces)


def _reading(rows, source_id, commitment):
    groups = {}
    for row in rows:
        key = value_key(row["findings"])
        if key not in groups:
            groups[key] = {"findings": row["findings"], "witnesses": []}
        groups[key]["witnesses"].append(row["native_witness"])
    alternatives = [groups[key] for key in sorted(groups)]
    if commitment == "actual":
        status = "inconsistent_evidence" if not rows else "determined" if len(alternatives) == 1 else "underdetermined"
    else:
        status = "no_witness" if not rows else "possible_witness_relation"
    return {"schema": "q128-06.joint-native-reading/1", "native_source_id": source_id, "commitment": commitment,
            "status": status, "rows": rows, "alternatives": alternatives, "native_witness_count": len(rows)}


def read_joint(belief: Iterable[str], readers: Mapping[str, Callable[[str], Any] | Mapping[str, Any]],
               source_id: str, commitment: str = "actual") -> dict[str, Any]:
    """Evaluate every finding under one complete native-scenario witness.

    Callables are integration conveniences; totality of arbitrary Python is not
    inferred. Finite dictionaries offer direct table admission. A reader returning
    a witness relation must return its complete relation as one value or augment
    the native scenario with the relevant shared assignment before calling this.
    """
    if type(source_id) is not str or not source_id:
        raise ValueError("A reading needs an exact native source identity")
    if commitment not in {"actual", "possible"}:
        raise ValueError("State the actual-evidence or possible-witness commitment")
    states = _distinct_strings(sorted(frozenset(belief)), "Native witnesses")
    _distinct_strings(readers.keys(), "Finding names")
    rows = []
    for state in states:
        findings = {name: reader(state) if callable(reader) else reader[state] for name, reader in readers.items()}
        value_key(findings)
        rows.append({"native_witness": state, "findings": findings})
    return _reading(rows, source_id, commitment)


def join_readings(readings: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    if not readings:
        raise ValueError("A zero-reading join needs an explicit native witness universe")
    source, commitment = readings[0]["native_source_id"], readings[0]["commitment"]
    indexes = []
    for reading in readings:
        if reading["native_source_id"] != source or reading["commitment"] != commitment:
            raise ValueError("Different sources or commitments require an explicit native relation")
        index = {row["native_witness"]: row["findings"] for row in reading["rows"]}
        if len(index) != len(reading["rows"]):
            raise ValueError("A complete native witness has duplicate, ambiguously scoped rows")
        indexes.append(index)
    common = set(indexes[0])
    for index in indexes[1:]:
        common.intersection_update(index)
    rows = [{"native_witness": witness, "findings": {str(i): index[witness] for i, index in enumerate(indexes)}}
            for witness in sorted(common)]
    result = _reading(rows, source, commitment)
    result["join_basis"] = "The same complete native scenario, not separately possible output values"
    return result


@dataclass(frozen=True)
class FiniteMachine:
    states: tuple[Any, ...]
    symbols: tuple[Any, ...]
    outputs: Mapping[Any, Any]
    delta: Mapping[tuple[Any, Any], Any]

    def __post_init__(self):
        if len(self.states) != len(set(self.states)) or len(self.symbols) != len(set(self.symbols)):
            raise ValueError("Machine states and symbols must be distinct hashable values")
        if set(self.outputs) != set(self.states):
            raise ValueError("Every finite state needs exactly one complete task output")
        expected = {(state, symbol) for state in self.states for symbol in self.symbols}
        if set(self.delta) != expected or any(target not in self.states for target in self.delta.values()):
            raise ValueError("The finite work machine must have a total transition table")
        for answer in self.outputs.values():
            value_key(answer)
        object.__setattr__(self, "outputs", MappingProxyType(dict(self.outputs)))
        object.__setattr__(self, "delta", MappingProxyType(dict(self.delta)))


def build_belief_machine(system: NativeSystem, initial_beliefs: Iterable[Iterable[str]],
                         output: Callable[[Belief], Any]) -> FiniteMachine:
    """Complete reachable belief machine; report feasibility is an explicit output."""
    starts = sorted({checked_belief(system, belief) for belief in initial_beliefs}, key=lambda value: tuple(sorted(value)))
    if not starts:
        raise ValueError("Specify at least one admitted initial evidence state")
    symbols = tuple(product(system.actions, system.reports))
    states, seen, delta = list(starts), set(starts), {}
    queue = deque(starts)
    while queue:
        belief = queue.popleft()
        for symbol in symbols:
            target = advance(system, belief, *symbol)
            delta[belief, symbol] = target
            if target not in seen:
                states.append(target)
                seen.add(target)
                queue.append(target)
    outputs = {belief: {"feasible": bool(belief), "native_answers": output(belief) if belief else None} for belief in states}
    return FiniteMachine(tuple(states), symbols, outputs, delta)


@dataclass(frozen=True)
class ResidualQuotient:
    blocks: tuple[tuple[Any, ...], ...]
    block_of: Mapping[Any, int]
    outputs: tuple[Any, ...]
    transitions: Mapping[tuple[int, Any], int]
    refinement_rounds: int


def minimize_machine(machine: FiniteMachine) -> ResidualQuotient:
    """Coarsest exact future-answer equivalence; the prior Q198 residual theorem."""
    def partition(signatures):
        numbers, blocks, result = {}, [], {}
        for state in machine.states:
            signature = signatures[state]
            if signature not in numbers:
                numbers[signature] = len(blocks)
                blocks.append([])
            number = numbers[signature]
            result[state] = number
            blocks[number].append(state)
        return result, blocks

    block_of, blocks = partition({state: value_key(machine.outputs[state]) for state in machine.states})
    rounds = 0
    while True:
        refined, next_blocks = partition({state: (value_key(machine.outputs[state]),
                                                   tuple(block_of[machine.delta[state, symbol]] for symbol in machine.symbols))
                                          for state in machine.states})
        rounds += 1
        if refined == block_of:
            break
        block_of, blocks = refined, next_blocks
    transitions = {(i, symbol): block_of[machine.delta[block[0], symbol]]
                   for i, block in enumerate(blocks) for symbol in machine.symbols}
    return ResidualQuotient(tuple(tuple(block) for block in blocks), MappingProxyType(block_of),
                            tuple(machine.outputs[block[0]] for block in blocks), MappingProxyType(transitions), rounds)


def distinguishing_suffix(machine: FiniteMachine, left: Any, right: Any) -> tuple[Any, ...] | None:
    """A shortest future experiment/report suffix separating two decision states."""
    if left not in machine.outputs or right not in machine.outputs:
        raise ValueError("Unknown machine state")
    queue = deque([(left, right, ())])
    seen = {(left, right)}
    while queue:
        a, b, word = queue.popleft()
        if value_key(machine.outputs[a]) != value_key(machine.outputs[b]):
            return word
        for symbol in machine.symbols:
            pair = (machine.delta[a, symbol], machine.delta[b, symbol])
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair, (*word, symbol)))
    return None


def resolving_policy(system: NativeSystem, initial_belief: Iterable[str],
                     answer: Callable[[str], Any] | Mapping[str, Any], observation_actions: Sequence[str]) -> dict[str, Any]:
    """Optimal finite guaranteed observation policy, or a fixed-point obstruction.

    Every admitted observation must preserve the original target answer along all
    its native edges. If observing also changes the subject, augment native states
    with the original target datum first. An intervention forcing a new answer is
    not silently counted as learning the old one. Nondeterminism is adversarial;
    no fairness or probabilistic eventual-resolution assumption is introduced.
    """
    initial = checked_belief(system, initial_belief)
    actions = _distinct_strings(observation_actions, "Observation actions")
    if not set(actions) <= set(system.actions):
        raise ValueError("An observation is outside the native action domain")
    answers = {state: answer(state) if callable(answer) else answer[state] for state in system.states}
    keys = {state: value_key(value) for state, value in answers.items()}
    for state in system.states:
        for action in actions:
            if any(keys[state] != keys[target] for _, target in system.steps.get((state, action), ())):
                raise ValueError("The claimed observation changes the original target answer")
    if not initial:
        return {"status": "inconsistent_evidence", "guaranteed_steps": None, "policy": [], "obstruction": []}
    states, seen, queue, edges = [initial], {initial}, deque([initial]), {}
    enabled = {}
    while queue:
        belief = queue.popleft()
        for action in actions:
            enabled[belief, action] = all(system.steps.get((state, action)) for state in belief)
            if not enabled[belief, action]:
                continue
            next_by_report = successors(system, belief, action)
            edges[belief, action] = next_by_report
            for target in next_by_report.values():
                if target not in seen:
                    seen.add(target)
                    states.append(target)
                    queue.append(target)
    rank = {belief: 0 for belief in states if len({keys[state] for state in belief}) == 1}
    chosen = {}
    while True:
        new = {}
        for belief in states:
            if belief in rank:
                continue
            possible = []
            for action in actions:
                branches = edges.get((belief, action))
                if branches and all(target in rank for target in branches.values()):
                    possible.append((1 + max(rank[target] for target in branches.values()), actions.index(action), action))
            if possible:
                cost, _, action = min(possible)
                new[belief] = cost
                chosen[belief] = action
        if not new:
            break
        rank.update(new)
    policy = []
    obstruction = []
    for belief in sorted(states, key=lambda value: (len(value), tuple(sorted(value)))):
        if belief in rank:
            row = {"belief": sorted(belief), "rank": rank[belief]}
            if rank[belief] == 0:
                row["answer"] = json_value(answers[next(iter(belief))])
            else:
                action = chosen[belief]
                row.update(action=action, branches=[{"report": report, "belief": sorted(target), "rank": rank[target]}
                                                   for report, target in edges[belief, action].items()])
            policy.append(row)
        else:
            choices = []
            for action in actions:
                if not enabled[belief, action]:
                    choices.append({"action": action, "reason": "not enabled for every compatible native state",
                                    "native_witnesses": sorted(state for state in belief if not system.steps.get((state, action)))})
                else:
                    adverse = [(report, target) for report, target in edges[belief, action].items() if target not in rank]
                    if not adverse:
                        raise AssertionError("Nonwinning set is not closed under an adversarial report")
                    report, target = adverse[0]
                    choices.append({"action": action, "report": report, "remaining_belief": sorted(target)})
            obstruction.append({"belief": sorted(belief), "incompatible_answer_witnesses":
                                [{"state": state, "answer": json_value(answers[state])} for state in sorted(belief)],
                                "for_every_observation": choices})
    return {"schema": "q128-06.guaranteed-native-observation/1",
            "status": "guaranteed_resolution" if initial in rank else "no_guaranteed_resolving_policy",
            "guaranteed_steps": rank.get(initial), "initial_belief": sorted(initial),
            "reachable_beliefs": len(states), "target_preservation_checked": True,
            "policy": policy, "obstruction": obstruction,
            "qualification": "Finite guaranteed resolution under all native outcomes; no fairness assumption"}


def rename_system(system: NativeSystem, states: Mapping[str, str], actions: Mapping[str, str],
                  reports: Mapping[str, str]) -> NativeSystem:
    """Exact presentation isomorphism, with every law and record value renamed."""
    for original, rename, label in ((system.states, states, "states"), (system.actions, actions, "actions"),
                                    (system.reports, reports, "reports")):
        if set(rename) != set(original) or len(set(rename.values())) != len(original) or any(type(v) is not str for v in rename.values()):
            raise ValueError("A native presentation isomorphism requires a bijection on " + label)
    return NativeSystem(tuple(states[state] for state in system.states), tuple(actions[action] for action in system.actions),
                        tuple(reports[report] for report in system.reports),
                        {(states[state], actions[action]): frozenset((reports[report], states[target]) for report, target in edges)
                         for (state, action), edges in system.steps.items()})

