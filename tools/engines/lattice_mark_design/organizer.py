#!/usr/bin/env python3
"""Derive native threshold meanings, rails, closure contacts, and alternatives.

Input is ONLY an opaque finite carrier plus complete meet/join tables:
  labels: distinct strings; meet, join: square tables of integer state indices;
  retained: "meet" or "join"; arity_budget: positive integer;
  operations: optional [{op: "meet"|"join", left: index, right: index}, ...].

No subject name, geometry, native-element parser, or supplied message adapter
is inspected.  The optional public_order is a permutation of all state indices.

Run:
  python organizer.py --source native_sources/source_01.json --output compiled.json
  python organizer.py --source native_sources/source_07.json --helper-limit 2 --output repaired.json

The exact bounded-arity result concerns memoryless, sound, native-threshold
latches.  Feedback through these latches is allowed.  A reader with an extra
accumulator has additional state and is not subject to this arity lower bound.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Iterable, Sequence


def require(condition: bool, message: object) -> None:
    if not condition:
        raise RuntimeError(str(message))


def positions(mask: int) -> Iterable[int]:
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bitstring(mask: int, length: int) -> str:
    return "".join(str((mask >> i) & 1) for i in range(length))


class NativeLattice:
    def __init__(self, source: dict):
        if not isinstance(source, dict):
            raise ValueError("The source must be a JSON object")
        self.labels = source.get("labels")
        if (not isinstance(self.labels, list) or not self.labels or
                any(not isinstance(label, str) for label in self.labels) or
                len(set(self.labels)) != len(self.labels)):
            raise ValueError("labels must be a nonempty list of distinct opaque strings")
        self.n = len(self.labels)
        self.native_meet = self._table(source.get("meet"), "meet")
        self.native_join = self._table(source.get("join"), "join")
        self.retained = source.get("retained", "meet")
        if self.retained not in ("meet", "join"):
            raise ValueError("retained must be meet or join")
        self.arity_budget = source.get("arity_budget", 2)
        if type(self.arity_budget) is not int or self.arity_budget < 0:
            raise ValueError("arity_budget must be a nonnegative integer")
        self.public_order = source.get("public_order", list(range(self.n)))
        if (not isinstance(self.public_order, list) or
                any(type(i) is not int for i in self.public_order) or
                sorted(self.public_order) != list(range(self.n))):
            raise ValueError("public_order must permute all native state indices")
        self.law_checks = self._verify_laws()
        self.meet = self.native_meet if self.retained == "meet" else self.native_join
        self.join = self.native_join if self.retained == "meet" else self.native_meet
        self.additional = "join" if self.retained == "meet" else "meet"
        self.leq = [[self.meet[x][y] == x for y in range(self.n)] for x in range(self.n)]
        bottoms = [x for x in range(self.n) if all(self.leq[x])]
        tops = [x for x in range(self.n) if all(self.leq[y][x] for y in range(self.n))]
        require(len(bottoms) == len(tops) == 1, "Verified finite lattice lacks unique bounds")
        self.bottom, self.top = bottoms[0], tops[0]
        self.irreducibles, self.predecessors = [], {}
        for x in self.public_order:
            if x == self.bottom:
                continue
            below_join = self.bottom
            for y in range(self.n):
                if y != x and self.leq[y][x]:
                    below_join = self.join[below_join][y]
            if below_join != x:
                self.irreducibles.append(x)
                self.predecessors[x] = below_join
        require(self.irreducibles or self.n == 1, "Nontrivial lattice has no irreducibles")

    def _table(self, value: object, name: str) -> list[list[int]]:
        if (not isinstance(value, list) or len(value) != self.n or
                any(not isinstance(row, list) or len(row) != self.n for row in value)):
            raise ValueError(f"{name} must be an n by n table")
        if any(type(x) is not int or x not in range(self.n) for row in value for x in row):
            raise ValueError(f"{name} entries must be native state indices")
        return value

    def _verify_laws(self) -> dict:
        n, meet, join = self.n, self.native_meet, self.native_join
        for table, name in ((meet, "meet"), (join, "join")):
            for x in range(n):
                if table[x][x] != x:
                    raise ValueError(f"{name} is not idempotent at {x}")
                for y in range(n):
                    if table[x][y] != table[y][x]:
                        raise ValueError(f"{name} is not commutative at {x},{y}")
                    xy = table[x][y]
                    for z in range(n):
                        if table[xy][z] != table[x][table[y][z]]:
                            raise ValueError(f"{name} is not associative at {x},{y},{z}")
        for x in range(n):
            for y in range(n):
                if meet[x][join[x][y]] != x or join[x][meet[x][y]] != x:
                    raise ValueError(f"Absorption fails at {x},{y}")
        return {"idempotence_instances": 2 * n, "commutativity_instances": 2 * n * n,
                "associativity_instances": 2 * n ** 3, "absorption_instances": 2 * n * n}

    def native_join_of(self, elements: Iterable[int]) -> int:
        value = self.bottom
        for element in elements:
            value = self.join[value][element]
        return value


@dataclass(frozen=True)
class Rule:
    premises: int
    conclusions: int
    native_join: int


class ThresholdSystem:
    def __init__(self, lattice: NativeLattice, predicates: Sequence[int]):
        self.lattice = lattice
        self.predicates = tuple(predicates)
        self.m = len(self.predicates)
        if len(set(self.predicates)) != self.m or lattice.bottom in self.predicates:
            raise ValueError("Thresholds must be distinct nonbottom native elements")
        if not set(lattice.irreducibles) <= set(self.predicates):
            raise ValueError("A faithful threshold vocabulary must retain every irreducible")
        self.codes = tuple(sum(lattice.leq[a][x] << i for i, a in enumerate(self.predicates))
                           for x in range(lattice.n))
        require(len(set(self.codes)) == lattice.n, "Threshold code is not faithful")
        self.inverse_codes = {code: x for x, code in enumerate(self.codes)}
        self.rules: list[Rule] = []
        self.compiled_arity = 0
        self.premise_candidates_examined = 0
        self.antichain_premises_examined = 0
        self.saturation_guard_tests = 0
        self._closure_cache: dict[int, tuple[int, int]] = {0: (lattice.bottom, 0)}
        self._saturation_cache: dict[int, int] = {}
        self.rails, self.antichain = self._chain_cover()
        self.rail_of, self.level_of, self.rail_prefix = {}, {}, {}
        for rail, chain in enumerate(self.rails):
            prefix = 0
            for level, predicate in enumerate(chain, 1):
                prefix |= 1 << predicate
                self.rail_of[predicate], self.level_of[predicate] = rail, level
                self.rail_prefix[predicate] = prefix

    def closure(self, seed: int) -> tuple[int, int]:
        if seed not in self._closure_cache:
            low = seed & -seed
            old_native, _ = self.closure(seed ^ low)
            native = self.lattice.join[old_native][self.predicates[low.bit_length() - 1]]
            self._closure_cache[seed] = (native, self.codes[native])
        return self._closure_cache[seed]

    def _chain_cover(self) -> tuple[tuple[tuple[int, ...], ...], tuple[int, ...]]:
        edges = [[j for j, b in enumerate(self.predicates)
                  if i != j and self.lattice.leq[a][b]] for i, a in enumerate(self.predicates)]
        match_right: dict[int, int] = {}
        def augment(left: int, visited: set[int]) -> bool:
            for right in edges[left]:
                if right not in visited:
                    visited.add(right)
                    if right not in match_right or augment(match_right[right], visited):
                        match_right[right] = left
                        return True
            return False
        for left in range(self.m):
            augment(left, set())
        successor = {left: right for right, left in match_right.items()}
        rails = []
        for first in range(self.m):
            if first not in match_right:
                chain, vertex = [], first
                while True:
                    chain.append(vertex)
                    if vertex not in successor:
                        break
                    vertex = successor[vertex]
                rails.append(tuple(chain))
        require(sorted(v for chain in rails for v in chain) == list(range(self.m)), "Chain cover lost a predicate")
        left_seen = set(range(self.m)) - set(successor)
        right_seen: set[int] = set()
        queue = list(sorted(left_seen))
        for left in queue:
            for right in edges[left]:
                if successor.get(left) == right or right in right_seen:
                    continue
                right_seen.add(right)
                if right in match_right and match_right[right] not in left_seen:
                    left_seen.add(match_right[right])
                    queue.append(match_right[right])
        antichain = tuple(sorted(left_seen - right_seen))
        require(len(antichain) == len(rails), "Minimum rail count lacks a matching antichain certificate")
        require(all(not self.lattice.leq[self.predicates[a]][self.predicates[b]] and
                    not self.lattice.leq[self.predicates[b]][self.predicates[a]]
                    for a, b in combinations(antichain, 2)), "Claimed width certificate is not an antichain")
        return tuple(rails), antichain

    def compile_to(self, arity: int) -> None:
        arity = min(arity, self.m)
        while self.compiled_arity < arity:
            self.compiled_arity += 1
            k = self.compiled_arity
            for premise_tuple in combinations(range(self.m), k):
                self.premise_candidates_examined += 1
                if any(self.lattice.leq[self.predicates[a]][self.predicates[b]] or
                       self.lattice.leq[self.predicates[b]][self.predicates[a]]
                       for a, b in combinations(premise_tuple, 2)):
                    continue
                self.antichain_premises_examined += 1
                premise = sum(1 << i for i in premise_tuple)
                native, consequences = self.closure(premise)
                consequences &= ~premise
                for i in premise_tuple:
                    consequences &= ~self.closure(premise ^ (1 << i))[1]
                if consequences:
                    self.rules.append(Rule(premise, consequences, native))
            self._saturation_cache.clear()

    def saturate(self, seed: int) -> int:
        if seed in self._saturation_cache:
            return self._saturation_cache[seed]
        state = seed
        while True:
            previous = state
            for rule in self.rules:
                self.saturation_guard_tests += 1
                if rule.premises & state == rule.premises:
                    state |= rule.conclusions
            if state == previous:
                self._saturation_cache[seed] = state
                return state

    def witness(self, seed: int, actual: int, initial_native_pair: tuple[int, int] | None = None) -> dict:
        native, expected = self.closure(seed)
        require(actual != expected, "A failed closure certificate must differ from its native closure")
        require(self.saturate(actual) == actual, "Obstruction is not stable under the available gates")
        result = {"seed": bitstring(seed, self.m), "stable_available_facts": bitstring(actual, self.m),
                  "required_native_state": native, "required_native_label": self.lattice.labels[native],
                  "required_facts": bitstring(expected, self.m),
                  "missing_predicates": list(positions(expected & ~actual)),
                  "missing_native_elements": [self.predicates[i] for i in positions(expected & ~actual)]}
        if initial_native_pair is not None:
            result["native_operands"] = list(initial_native_pair)
        return result

    def check(self, all_seeds: bool = False, require_singletons: bool = True) -> tuple[bool, dict]:
        checked = 0
        if all_seeds:
            for seed in range(1 << self.m):
                actual, expected = self.saturate(seed), self.closure(seed)[1]
                checked += 1
                if actual != expected:
                    return False, {"method": "all predicate subsets", "checked": checked,
                                   "witness": self.witness(seed, actual)}
            return True, {"method": "all predicate subsets", "checked": checked}
        if require_singletons:
            for i in range(self.m):
                seed = 1 << i
                actual = self.saturate(seed)
                checked += 1
                if actual != self.closure(seed)[1]:
                    return False, {"method": "singletons and native operand pairs", "checked": checked,
                                   "witness": self.witness(seed, actual)}
        for x in range(self.lattice.n):
            for y in range(x, self.lattice.n):
                seed = self.codes[x] | self.codes[y]
                actual = self.saturate(seed)
                expected = self.codes[self.lattice.join[x][y]]
                checked += 1
                if actual != expected:
                    return False, {"method": "singletons and native operand pairs" if require_singletons else "native operand pairs",
                                   "checked": checked, "witness": self.witness(seed, actual, (x, y))}
        return True, {"method": "singletons and native operand pairs" if require_singletons else "native operand pairs",
                      "checked": checked, "all_seed_completeness_by_induction": require_singletons}

    def heights(self, code: int) -> list[int]:
        return [sum((code >> i) & 1 for i in rail) for rail in self.rails]

    def describe(self) -> dict:
        return {
            "predicate_count": self.m, "predicate_native_elements": list(self.predicates),
            "predicate_labels": [self.lattice.labels[a] for a in self.predicates],
            "predicate_meaning": "meet(a,x)=a" if self.lattice.retained == "meet" else "join(a,x)=a",
            "state_codes": [bitstring(code, self.m) for code in self.codes],
            "rails": [list(rail) for rail in self.rails],
            "rail_native_thresholds": [[self.predicates[i] for i in rail] for rail in self.rails],
            "minimum_rail_count": len(self.rails),
            "rail_state_counts": [len(rail) + 1 for rail in self.rails],
            "rail_heights_by_state": [self.heights(code) for code in self.codes],
            "maximum_antichain_certificate": list(self.antichain),
            "maximum_antichain_native_elements": [self.predicates[i] for i in self.antichain],
            "compiled_arity": self.compiled_arity,
            "rule_group_count": len(self.rules),
            "individual_conclusion_rule_count": sum(rule.conclusions.bit_count() for rule in self.rules),
            "preparation_counts": {"native_code_comparisons": self.lattice.n * self.m,
                                   "premise_candidates_examined": self.premise_candidates_examined,
                                   "antichain_premises_examined": self.antichain_premises_examined,
                                   "memoized_native_closures": len(self._closure_cache),
                                   "memoized_gate_saturations": len(self._saturation_cache),
                                   "validation_rule_guard_tests": self.saturation_guard_tests},
            "rules": [{"id": i, "premises": list(positions(rule.premises)),
                       "conclusions": list(positions(rule.conclusions)),
                       "premise_native_elements": [self.predicates[j] for j in positions(rule.premises)],
                       "conclusion_native_elements": [self.predicates[j] for j in positions(rule.conclusions)],
                       "native_join_of_premises": rule.native_join}
                      for i, rule in enumerate(self.rules)],
        }

    def run(self, operation: str, left: int, right: int, independent_added: bool) -> dict:
        lattice = self.lattice
        if operation not in ("meet", "join") or any(type(x) is not int or x not in range(lattice.n) for x in (left, right)):
            raise ValueError("An operation needs native meet/join and valid integer operands")
        target = (lattice.native_meet if operation == "meet" else lattice.native_join)[left][right]
        local = operation == lattice.retained
        initial = self.codes[left] & self.codes[right] if local else self.codes[left] | self.codes[right]
        state, trace, tests, passes = initial, [], 0, 0
        if not local and not independent_added:
            while True:
                previous = state
                passes += 1
                for rule_id, rule in enumerate(self.rules):
                    tests += 1
                    if rule.premises & state != rule.premises:
                        continue
                    for conclusion in positions(rule.conclusions & ~state):
                        old_state = state
                        # A rail movement also exposes all its lower thresholds.
                        state |= self.rail_prefix[conclusion]
                        new_facts = state ^ old_state
                        require(state & ~self.codes[target] == 0, "A rule asserted a false native fact")
                        trace.append({"step": len(trace) + 1, "rule": rule_id,
                                      "premise_predicates": list(positions(rule.premises)),
                                      "premise_native_elements": [self.predicates[i] for i in positions(rule.premises)],
                                      "raise_predicate": conclusion,
                                      "raise_native_element": self.predicates[conclusion],
                                      "rail": self.rail_of[conclusion],
                                      "old_height": self.heights(old_state)[self.rail_of[conclusion]],
                                      "new_height": self.heights(state)[self.rail_of[conclusion]],
                                      "newly_available_native_facts": [self.predicates[i] for i in positions(new_facts)],
                                      "code_after": bitstring(state, self.m)})
                if state == previous:
                    break
        require(state == self.codes[target], "The compiled operation did not restore a complete native code")
        require(self.closure(state)[0] == target, "Decoding the result disagrees with the native table")
        return {"operation": operation, "left": left, "right": right,
                "left_label": lattice.labels[left], "right_label": lattice.labels[right],
                "result": target, "result_label": lattice.labels[target],
                "left_code": bitstring(self.codes[left], self.m),
                "right_code": bitstring(self.codes[right], self.m),
                "initial_code": bitstring(initial, self.m), "result_code": bitstring(state, self.m),
                "left_heights": self.heights(self.codes[left]), "right_heights": self.heights(self.codes[right]),
                "result_heights": self.heights(state), "trace": trace,
                "costs": {"input_rail_reads": 2 * len(self.rails), "initial_coordinate_writes_upper_bound": len(self.rails),
                          "rule_guard_tests": tests, "complete_rule_scans": passes,
                          "subsequent_rail_moves": len(trace),
                          "result_full_read_rails": len(self.rails)},
                "ready_for_next_native_operation": True}


def derive_arity(lattice: NativeLattice, subset_limit: int) -> tuple[ThresholdSystem, dict]:
    system = ThresholdSystem(lattice, lattice.irreducibles)
    levels, minimum_operation = [], None
    for k in range(system.m + 1):
        system.compile_to(k)
        operation_complete, operation_check = system.check(require_singletons=False)
        if operation_complete and minimum_operation is None:
            minimum_operation = k
        complete, certificate = system.check(all_seeds=system.m <= subset_limit)
        levels.append({"arity": k, "complete_native_operation": operation_complete,
                       "complete_raw_seed_closure": complete, "rule_groups": len(system.rules),
                       "operation_check": operation_check, "closure_check": certificate})
        if complete:
            return system, {"minimum_closure_arity": k,
                            "minimum_native_operation_arity": minimum_operation,
                            "levels": levels, "independent_additional_operation": minimum_operation == 0}
    raise RuntimeError("Full finite premise set failed to generate its own native closure")


def exchange_and_basis(system: ThresholdSystem) -> dict:
    lattice = system.lattice
    checks = 0
    for flat in range(lattice.n):
        old = system.codes[flat]
        for p, a in enumerate(system.predicates):
            if old >> p & 1:
                continue
            enlarged = system.codes[lattice.join[flat][a]]
            for q in positions(enlarged & ~old):
                checks += 1
                b = system.predicates[q]
                if not system.codes[lattice.join[flat][b]] >> p & 1:
                    return {"exchange": False, "checked_implications": checks,
                            "witness": {"closed_native_state": flat, "closed_code": bitstring(old, system.m),
                                        "p_predicate": p, "q_predicate": q,
                                        "p_native_element": a, "q_native_element": b,
                                        "closure_after_p": bitstring(enlarged, system.m),
                                        "closure_after_q": bitstring(system.codes[lattice.join[flat][b]], system.m)},
                            "basis_alternative": None}
    bases = []
    for target in range(lattice.n):
        accumulated, basis = lattice.bottom, []
        for i, a in enumerate(system.predicates):
            if lattice.leq[a][target] and not lattice.leq[a][accumulated]:
                basis.append(i)
                accumulated = lattice.join[accumulated][a]
        require(accumulated == target, "Greedy basis does not denote its native state")
        for removed in basis:
            reduced = lattice.native_join_of(system.predicates[i] for i in basis if i != removed)
            require(reduced != target, "An alleged matroid basis has a redundant member")
        bases.append(basis)
    require(len({tuple(b) for b in bases}) == lattice.n, "Canonical basis code is not bijective onto its image")
    maximum_rank = max(map(len, bases), default=0)
    padded = [b + [system.m] * (maximum_rank - len(b)) for b in bases]
    conflict = None
    for slot in range(maximum_rank):
        observed: dict[tuple[int, int], tuple[int, int, int]] = {}
        for left in range(lattice.n):
            for right in range(lattice.n):
                key = (padded[left][slot], padded[right][slot])
                result = padded[lattice.meet[left][right]][slot]
                if key in observed and observed[key][2] != result:
                    old_left, old_right, old_result = observed[key]
                    conflict = {"slot": slot, "same_operand_slot_values": list(key),
                                "first_native_pair": [old_left, old_right], "first_required_slot": old_result,
                                "second_native_pair": [left, right], "second_required_slot": result}
                    break
                observed[key] = (left, right, result)
            if conflict is not None:
                break
        if conflict is not None:
            break
    return {"exchange": True, "checked_implications": checks,
            "basis_alternative": {"canonical_bases": bases,
                                  "basis_native_elements": [[system.predicates[i] for i in basis] for basis in bases],
                                  "native_state_count": lattice.n, "canonical_code_count": len(bases),
                                  "maximum_basis_length": maximum_rank,
                                  "fixed_slot_alphabet_size": system.m + 1,
                                  "fixed_slot_storage_bits": maximum_rank * system.m.bit_length(),
                                  "full_canonicalization_order_length": system.m,
                                  "basis_order_native_elements": list(system.predicates),
                                  "retained_operation_is_slot_local": conflict is None,
                                  "retained_locality_counterexample": conflict,
                                  "join_algorithm": "Close the union of the two bases, then scan the full public predicate order to form the canonical greedy basis",
                                  "retained_operation_algorithm": "Recover the two closed threshold codes, intersect them, then canonicalize the resulting native state",
                                  "canonicalization_and_membership_costs_are_not_zero": True}}


def helper_search(lattice: NativeLattice, arity_budget: int,
                  helper_limit: int | None) -> tuple[ThresholdSystem | None, dict]:
    if arity_budget < 2:
        return None, {"status": "no_threshold_helpers_can_fix_unary_nonadditivity",
                      "reason": "Unary sound native implications cannot combine information from two incomparable native facts",
                      "additional_resource": "two-input native gates, or a reader accumulator"}
    candidates = [a for a in lattice.public_order if a != lattice.bottom and a not in lattice.irreducibles]
    limit = len(candidates) if helper_limit is None else min(helper_limit, len(candidates))
    checked, failures_by_size = 0, []
    for size in range(1, limit + 1):
        failures = 0
        for helpers in combinations(candidates, size):
            candidate = ThresholdSystem(lattice, tuple(lattice.irreducibles) + helpers)
            candidate.compile_to(arity_budget)
            complete, check = candidate.check()
            checked += 1
            if complete:
                return candidate, {"status": "found", "minimum_helper_count": size,
                                   "selected_helper_native_elements": list(helpers),
                                   "selected_helper_labels": [lattice.labels[a] for a in helpers],
                                   "candidate_encodings_checked": checked,
                                   "all_smaller_helper_counts_failed": [0] + [r["helper_count"] for r in failures_by_size],
                                   "complete_failed_layers": failures_by_size,
                                   "successful_completeness_check": check,
                                   "optimality_scope": "all additional native-threshold binary coordinates, with the required irreducible coordinates and the stated sound-gate arity"}
            failures += 1
        failures_by_size.append({"helper_count": size, "all_candidates_checked_and_failed": failures})
    return None, {"status": "no_solution_within_helper_limit", "searched_through_helper_count": limit,
                  "candidate_encodings_checked": checked, "complete_failed_layers": failures_by_size,
                  "additional_resource": "increase helper budget or allow the derived native premise arity"}


def compile_source(source: dict, *, subset_limit: int = 16,
                   helper_limit: int | None = None, find_helpers: bool = True) -> dict:
    lattice = NativeLattice(source)
    complete_base, arity = derive_arity(lattice, subset_limit)
    budget_base = ThresholdSystem(lattice, lattice.irreducibles)
    budget_base.compile_to(min(lattice.arity_budget, complete_base.compiled_arity))
    budget_complete, budget_check = budget_base.check(require_singletons=False)
    selected, helper_result = budget_base if budget_complete else None, {"status": "unneeded"}
    repaired_description = None
    if not budget_complete and find_helpers:
        selected, helper_result = helper_search(lattice, lattice.arity_budget, helper_limit)
        if selected is not None:
            repaired_description = selected.describe()
    elif not budget_complete:
        helper_result = {"status": "not_requested"}
    traces = []
    for operation in source.get("operations", []):
        if not isinstance(operation, dict):
            raise ValueError("operations must be structured native operation requests")
        op, left, right = operation.get("op"), operation.get("left"), operation.get("right")
        if selected is not None:
            traces.append(selected.run(op, left, right, arity["independent_additional_operation"]))
        elif op == lattice.retained:
            traces.append(budget_base.run(op, left, right, False))
        else:
            traces.append({"operation": op, "left": left, "right": right,
                           "status": "blocked_by_declared_arity_without_additional_state"})
    base_description = complete_base.describe()
    return {
        "status": "compiled" if selected is not None else "resource_obstruction",
        "source_size": lattice.n, "source_labels": lattice.labels,
        "retained_native_operation": lattice.retained, "additional_native_operation": lattice.additional,
        "arity_budget": lattice.arity_budget, "validated_lattice_laws": lattice.law_checks,
        "oriented_bottom": lattice.bottom, "oriented_top": lattice.top,
        "mandatory_predicate_count": len(lattice.irreducibles),
        "mandatory_native_predicates": list(lattice.irreducibles),
        "mandatory_predicate_certificate": [{"native_element": j, "unique_predecessor": lattice.predecessors[j]}
                                            for j in lattice.irreducibles],
        "base_encoding": base_description,
        "arity_analysis": arity,
        "budget_operation_complete_without_helpers": budget_complete,
        "budget_completeness_check": budget_check,
        "helper_search": helper_result, "repaired_encoding": repaired_description,
        "selected_encoding": "base" if selected is budget_base else ("helpers" if selected is not None else None),
        "available_encoding": selected.describe() if selected is not None else None,
        "exchange_analysis": exchange_and_basis(complete_base),
        "operation_traces": traces,
        "preparation_summary": {
            "native_table_entries_read": 2 * lattice.n * lattice.n,
            "native_law_validation_instances": sum(lattice.law_checks.values()),
            "base_predicates": len(lattice.irreducibles),
            "base_premise_candidates_examined": complete_base.premise_candidates_examined,
            "helper_encodings_checked": helper_result.get("candidate_encodings_checked", 0),
            "complexity_parameters": "N native states, m selected predicates, R compiled rule groups, k gate arity",
            "law_validation_bound": "O(N^3) table accesses",
            "predicate_code_and_rail_bound": "O(N*m + m^3) order tests after the native lattice order is available",
            "rule_premise_bound": "at most sum(binomial(m,j), j=1..k) candidate premise sets; rejected comparable premises are counted",
            "one_naive_saturation_bound": "at most m+1 complete scans of R rules; O(m^2*R) scalar-bit work is a safe bound",
            "closure_validation_bound": "either 2^m raw seeds, or m singleton seeds plus N*(N+1)/2 native operand pairs",
            "helper_search_bound": "up to 2^(N-1-|J|) native-threshold vocabularies; no polynomial overall bound is claimed",
            "storage_note": "native tables, state codes, gate incidence, address tables, and validation caches are charged separately"},
        "cost_scope": {"preparation": "full native tables are read; closure gates, codes, rail addresses, and certificates are constructed",
                       "fresh_operand": "native operand identification and code preparation must be charged before these traces",
                       "access": "each guard test must obtain its addressed premise values; no zero-cost remote reading is assumed",
                       "feedback_scope": "arbitrary feedback through sound native-threshold latches; no uncharged reader accumulator or branch-history storage",
                       "basis_alternative": "canonicalization and retained native decoding are separately charged"},
    }
