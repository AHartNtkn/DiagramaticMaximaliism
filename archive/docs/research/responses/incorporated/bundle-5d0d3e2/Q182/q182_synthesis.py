#!/usr/bin/env python3
"""Exact prospective proof-and-figure synthesis for finite prenex relations.

The only native leaves are supplied atomic tables.  The planner exhausts the
fixed CASE / JOIN / PRODUCT / EXISTS / FORALL / VACUOUS grammar and the charged
cost in Q182-05-procedure.md.  It has no theorem-specific recognizers.

Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
import hashlib
import json
from pathlib import Path
from typing import Any


SCHEMA = "q182-05-native-v1"
PROCEDURE_HASH = "09f69f25c3c307240e1304bac1b4d63dc91c82cc95b097fe268c531d25e8691e"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def value_key(value: Any) -> tuple[type, Any]:
    require(type(value) in (int, str), "Domain values must be integers or strings, not Booleans")
    return type(value), value


@dataclass(frozen=True)
class Relation:
    scope: tuple[int, ...]
    rows: frozenset[tuple[int, ...]]

    @property
    def charge(self) -> int:
        return (len(self.scope) + 1) * max(1, len(self.rows))


@dataclass(frozen=True)
class Choice:
    op: str
    params: tuple[Any, ...]
    children: tuple[Any, ...]
    values: tuple[int, ...] = ()


@dataclass(frozen=True)
class Record:
    truth: bool
    cost: int
    nodes: int
    code: str
    choice: Choice
    card_cost: int = 0

    @property
    def score(self) -> tuple[int, int, str]:
        return self.cost, self.nodes, self.code


class Native:
    def __init__(self, source: dict[str, Any]):
        require(isinstance(source, dict), "Native source must be an object")
        require(set(source) <= {"schema", "id", "title", "domains", "prefix", "atoms"}, "Unknown native fields")
        require(source.get("schema") == SCHEMA, "Unsupported native schema")
        for field in ("id", "title"):
            require(field not in source or isinstance(source[field], str), field + " must be text")
        domains = source.get("domains")
        prefix = source.get("prefix")
        atoms = source.get("atoms")
        require(isinstance(domains, dict), "domains must be an object")
        require(isinstance(prefix, list) and len(prefix) <= 4, "prefix must have at most four variables")
        require(isinstance(atoms, list) and len(atoms) <= 5, "atoms must have at most five entries")
        names: list[str] = []
        quantifiers: list[str] = []
        for entry in prefix:
            require(isinstance(entry, dict) and set(entry) == {"q", "var"}, "Invalid quantifier record")
            require(entry["q"] in ("forall", "exists"), "Unknown quantifier")
            require(isinstance(entry["var"], str) and entry["var"], "Variable names must be nonempty strings")
            require(entry["var"] not in names, "A variable is bound more than once")
            names.append(entry["var"])
            quantifiers.append(entry["q"])
        require(set(domains) == set(names), "Domain names must equal bound variable names")
        self.names = tuple(names)
        self.quantifiers = tuple(quantifiers)
        self.n = len(names)
        values: list[tuple[Any, ...]] = []
        indices: list[dict[tuple[type, Any], int]] = []
        for name in names:
            domain = domains[name]
            require(isinstance(domain, list) and 1 <= len(domain) <= 3, "Each domain must have one to three values")
            keys = [value_key(value) for value in domain]
            require(len(keys) == len(set(keys)), "Domain values must be distinct under typed equality")
            values.append(tuple(domain))
            indices.append({key: index for index, key in enumerate(keys)})
        self.values = tuple(values)
        self.sizes = tuple(map(len, values))
        self.name_index = {name: index for index, name in enumerate(names)}
        self.atom_ids: list[str] = []
        self.atoms: list[Relation] = []
        normalized_atoms = []
        for atom in atoms:
            require(isinstance(atom, dict) and set(atom) == {"id", "vars", "rows"}, "Invalid atom record")
            atom_id = atom["id"]
            require(isinstance(atom_id, str) and atom_id and atom_id not in self.atom_ids, "Atom IDs must be nonempty and distinct")
            scope_names = atom["vars"]
            rows = atom["rows"]
            require(isinstance(scope_names, list) and all(isinstance(x, str) for x in scope_names), "Atom vars must be names")
            require(len(set(scope_names)) == len(scope_names) and set(scope_names) <= set(names), "Invalid or repeated atom variable")
            require(isinstance(rows, list), "Atom rows must be a list")
            supplied_scope = tuple(self.name_index[x] for x in scope_names)
            scope = tuple(sorted(supplied_scope))
            reorder = tuple(supplied_scope.index(x) for x in scope)
            converted: set[tuple[int, ...]] = set()
            for row in rows:
                require(isinstance(row, list) and len(row) == len(supplied_scope), "Atom row has the wrong arity")
                row_indices = []
                for var, value in zip(supplied_scope, row):
                    key = value_key(value)
                    require(key in indices[var], "Atom value is outside its declared domain")
                    row_indices.append(indices[var][key])
                result = tuple(row_indices[i] for i in reorder)
                require(result not in converted, "Duplicate native atom row")
                converted.add(result)
            relation = Relation(scope, frozenset(converted))
            self.atom_ids.append(atom_id)
            self.atoms.append(relation)
            normalized_atoms.append({"id": atom_id, "vars": [names[x] for x in scope], "rows": [self.decode_tuple(scope, row) for row in sorted(converted)]})
        self.k = len(self.atoms)
        self.support = tuple(sum(1 << i for i, atom in enumerate(self.atoms) if x in atom.scope) for x in range(self.n))
        self.source = {
            "schema": SCHEMA,
            "id": source.get("id", "native-claim"),
            "title": source.get("title", "Finite quantified native claim"),
            "domains": {name: list(self.values[i]) for i, name in enumerate(names)},
            "prefix": [{"q": quantifiers[i], "var": name} for i, name in enumerate(names)],
            "atoms": normalized_atoms,
        }

    def decode_tuple(self, scope: tuple[int, ...], row: tuple[int, ...]) -> list[Any]:
        return [self.values[var][value] for var, value in zip(scope, row)]

    def assignments(self, scope: tuple[int, ...]):
        return product(*(range(self.sizes[x]) for x in scope))

    def membership(self, relation: Relation, env: dict[int, int]) -> bool:
        return tuple(env[x] for x in relation.scope) in relation.rows

    def evaluate_atoms(self, env: dict[int, int]) -> list[bool]:
        return [self.membership(atom, env) for atom in self.atoms]

    def direct_truth(self) -> bool:
        """Independent native game evaluator; never called by planner recurrence."""
        def go(index: int, env: dict[int, int]) -> bool:
            if index == self.n:
                return all(self.evaluate_atoms(env))
            answers = [go(index + 1, {**env, index: value}) for value in range(self.sizes[index])]
            return all(answers) if self.quantifiers[index] == "forall" else any(answers)
        return go(0, {})


def join_relations(left: Relation, right: Relation) -> Relation:
    scope = tuple(sorted(set(left.scope) | set(right.scope)))
    overlap = tuple(sorted(set(left.scope) & set(right.scope)))
    lp = {x: i for i, x in enumerate(left.scope)}
    rp = {x: i for i, x in enumerate(right.scope)}
    rows = set()
    for a in left.rows:
        for b in right.rows:
            if all(a[lp[x]] == b[rp[x]] for x in overlap):
                rows.add(tuple(a[lp[x]] if x in lp else b[rp[x]] for x in scope))
    return Relation(scope, frozenset(rows))


def quantify(native: Native, relation: Relation, variable: int) -> Relation:
    require(variable in relation.scope, "Cannot quantify an absent relation coordinate")
    position = relation.scope.index(variable)
    scope = tuple(x for x in relation.scope if x != variable)
    rows = set()
    for row in native.assignments(scope):
        present = [row[:position] + (value,) + row[position:] in relation.rows for value in range(native.sizes[variable])]
        if (all(present) if native.quantifiers[variable] == "forall" else any(present)):
            rows.add(row)
    return Relation(scope, frozenset(rows))


class Planner:
    def __init__(self, native: Native):
        self.native = native
        self.root = ((), 0, tuple(1 << i for i in range(native.k)))
        self.records: dict[Any, Record] = {}
        self.alternatives: dict[Any, list[Record]] = {}
        self.relation_cache: dict[Any, Relation] = {}
        self.fallback_records: dict[Any, Record] = {}
        self.initial_charge = sum(atom.charge for atom in native.atoms)

    def bag_ids(self, bag: int) -> list[str]:
        return [self.native.atom_ids[i] for i in range(self.native.k) if bag >> i & 1]

    def valid_state(self, state) -> bool:
        alpha, e, partition = state
        if len(alpha) + e > self.native.n:
            return False
        if any(not 0 <= value < self.native.sizes[i] for i, value in enumerate(alpha)):
            return False
        if tuple(sorted(partition)) != partition or any(bag <= 0 for bag in partition):
            return False
        union = 0
        for bag in partition:
            if union & bag:
                return False
            union |= bag
        if union != (1 << self.native.k) - 1:
            return False
        for x in range(self.native.n - e, self.native.n):
            support = self.native.support[x]
            if support and not any(support & bag == support for bag in partition):
                return False
        return True

    def relation(self, bag: int, alpha: tuple[int, ...], e: int) -> Relation:
        key = bag, alpha, e
        if key in self.relation_cache:
            return self.relation_cache[key]
        atoms = [self.native.atoms[i] for i in range(self.native.k) if bag >> i & 1]
        original_scope = tuple(sorted({x for atom in atoms for x in atom.scope}))
        scope = tuple(x for x in original_scope if x >= len(alpha))
        fixed = dict(enumerate(alpha))
        rows = set()
        for row in self.native.assignments(scope):
            env = {**fixed, **dict(zip(scope, row))}
            if all(self.native.membership(atom, env) for atom in atoms):
                rows.add(row)
        result = Relation(scope, frozenset(rows))
        for x in reversed(range(self.native.n - e, self.native.n)):
            if x in result.scope:
                result = quantify(self.native, result, x)
        self.relation_cache[key] = result
        return result

    def factors(self, state) -> dict[int, Relation]:
        alpha, e, partition = state
        return {bag: self.relation(bag, alpha, e) for bag in partition}

    def terminal(self, state) -> Record | None:
        alpha, e, partition = state
        if len(alpha) + e != self.native.n or len(partition) > 1:
            return None
        truth = True if not partition else () in self.relation(partition[0], alpha, e).rows
        return Record(truth, 0, 0, canonical(["CLOSED", truth]), Choice("CLOSED", (), ()))

    def unary(self, state, op: str, params: tuple[Any, ...], child, card_cost: int, fallback: bool = False) -> Record:
        record = self.fallback(child) if fallback else self.solve(child)
        code = '[' + canonical(op) + ',' + canonical(list(params)) + ',' + record.code + ']'
        return Record(record.truth, card_cost + record.cost, 1 + record.nodes, code, Choice(op, params, (child,)), card_cost)

    def merge_move(self, state, a: int, b: int, fallback: bool = False) -> Record:
        alpha, e, partition = state
        child = alpha, e, tuple(sorted([bag for bag in partition if bag not in (a, b)] + [a | b]))
        left, right = self.relation(a, alpha, e), self.relation(b, alpha, e)
        joined = self.relation(a | b, alpha, e)
        require(join_relations(left, right) == joined, "Invalid local join equality")
        shared = set(left.scope) & set(right.scope)
        cost = 1 + left.charge + right.charge + joined.charge + 2 * len(joined.rows) + len(shared)
        return self.unary(state, "JOIN" if shared else "PRODUCT", (a, b), child, cost, fallback)

    def inner_move(self, state, fallback: bool = False) -> Record | None:
        alpha, e, partition = state
        if len(alpha) + e == self.native.n:
            return None
        variable = self.native.n - e - 1
        factors = self.factors(state)
        mentioning = [bag for bag, relation in factors.items() if variable in relation.scope]
        if len(mentioning) > 1:
            return None
        child = alpha, e + 1, partition
        if not mentioning:
            return self.unary(state, "VACUOUS", (variable,), child, 1 + self.native.sizes[variable], fallback)
        bag = mentioning[0]
        before = factors[bag]
        after = self.relation(bag, alpha, e + 1)
        require(quantify(self.native, before, variable) == after, "Invalid local quantifier equality")
        grid_size = self.native.sizes[variable]
        for x in after.scope:
            grid_size *= self.native.sizes[x]
        cost = 1 + before.charge + after.charge + grid_size + self.native.sizes[variable]
        return self.unary(state, "FORALL" if self.native.quantifiers[variable] == "forall" else "EXISTS", (variable, bag), child, cost, fallback)

    def case_move(self, state) -> Record:
        alpha, e, partition = state
        variable = len(alpha)
        require(variable < self.native.n - e, "No variable remains for a case split")
        child_states = [(alpha + (value,), e, partition) for value in range(self.native.sizes[variable])]
        child_records = [self.solve(child) for child in child_states]
        is_forall = self.native.quantifiers[variable] == "forall"
        truth = all(record.truth for record in child_records) if is_forall else any(record.truth for record in child_records)
        branch_charges = [sum(relation.charge for relation in self.factors(child).values()) for child in child_states]
        all_required = (is_forall and truth) or (not is_forall and not truth)
        if all_required:
            values = tuple(range(self.native.sizes[variable]))
        else:
            decisive = [i for i, record in enumerate(child_records) if record.truth == truth]
            values = (min(decisive, key=lambda i: (branch_charges[i] + child_records[i].cost, child_records[i].nodes, canonical([i]) + child_records[i].code)),)
        children = tuple(child_states[value] for value in values)
        card_cost = 1 + self.native.sizes[variable] + sum(branch_charges[value] for value in values)
        cost = card_cost + sum(child_records[value].cost for value in values)
        nodes = 1 + sum(child_records[value].nodes for value in values)
        code = '["CASE",' + canonical(variable) + ',[' + ','.join('[' + canonical(value) + ',' + child_records[value].code + ']' for value in values) + ']]'
        return Record(truth, cost, nodes, code, Choice("CASE", (variable,), children, values), card_cost)

    def solve(self, state=None) -> Record:
        if state is None:
            state = self.root
        if state in self.records:
            return self.records[state]
        require(self.valid_state(state), "Planner reached an invalid state")
        terminal = self.terminal(state)
        if terminal is not None:
            self.records[state] = terminal
            self.alternatives[state] = []
            return terminal
        alpha, e, partition = state
        candidates = [self.merge_move(state, a, b) for a, b in combinations(partition, 2)]
        inner = self.inner_move(state)
        if inner is not None:
            candidates.append(inner)
        if len(alpha) + e < self.native.n:
            candidates.append(self.case_move(state))
        require(bool(candidates), "No complete move was available")
        require(len({record.truth for record in candidates}) == 1, "Sound local rules disagree on truth")
        answer = min(candidates, key=lambda record: record.score)
        self.records[state] = answer
        self.alternatives[state] = candidates
        return answer

    def fallback(self, state=None) -> Record:
        if state is None:
            state = self.root
        if state in self.fallback_records:
            return self.fallback_records[state]
        terminal = self.terminal(state)
        if terminal is not None:
            answer = terminal
        elif len(state[2]) > 1:
            answer = self.merge_move(state, state[2][0], state[2][1], True)
        else:
            answer = self.inner_move(state, True)
            require(answer is not None, "Fallback could not eliminate a variable")
        self.fallback_records[state] = answer
        return answer

    def export_relation(self, relation: Relation, bag: int | None = None) -> dict[str, Any]:
        result = {"scope": [self.native.names[x] for x in relation.scope], "rows": [self.native.decode_tuple(relation.scope, row) for row in sorted(relation.rows)]}
        if bag is not None:
            result["bag"] = self.bag_ids(bag)
        return result

    def export_state(self, state) -> dict[str, Any]:
        alpha, e, partition = state
        return {
            "alpha": {self.native.names[i]: self.native.values[i][value] for i, value in enumerate(alpha)},
            "live_prefix": self.native.source["prefix"][len(alpha):self.native.n - e],
            "factors": [self.export_relation(self.relation(bag, alpha, e), bag) for bag in partition],
        }

    def export_plan(self, state=None, path: str = "root", fallback: bool = False) -> dict[str, Any]:
        if state is None:
            state = self.root
        record = self.fallback(state) if fallback else self.solve(state)
        choice = record.choice
        alpha, e, partition = state
        result: dict[str, Any] = {"id": path, "op": choice.op, "state": self.export_state(state)}
        if choice.op == "CLOSED":
            result.update({"truth": record.truth, "empty_conjunction": not partition, "factor": None if not partition else self.export_relation(self.relation(partition[0], alpha, e), partition[0])})
            return result
        if choice.op in ("JOIN", "PRODUCT"):
            a, b = choice.params
            left, right = self.relation(a, alpha, e), self.relation(b, alpha, e)
            joined = self.relation(a | b, alpha, e)
            shared = tuple(sorted(set(left.scope) & set(right.scope)))
            left_rows, right_rows, out_rows = sorted(left.rows), sorted(right.rows), sorted(joined.rows)
            out_index = {row: i for i, row in enumerate(out_rows)}
            lp, rp = {x: i for i, x in enumerate(left.scope)}, {x: i for i, x in enumerate(right.scope)}
            keys = sorted({tuple(row[lp[x]] for x in shared) for row in left_rows} | {tuple(row[rp[x]] for x in shared) for row in right_rows})
            groups = []
            for key in keys:
                li = [i for i, row in enumerate(left_rows) if tuple(row[lp[x]] for x in shared) == key]
                ri = [i for i, row in enumerate(right_rows) if tuple(row[rp[x]] for x in shared) == key]
                pairs = []
                for i in li:
                    for j in ri:
                        row = tuple(left_rows[i][lp[x]] if x in lp else right_rows[j][rp[x]] for x in joined.scope)
                        pairs.append({"left": i, "right": j, "output": out_index[row]})
                groups.append({"key": self.native.decode_tuple(shared, key), "left_rows": li, "right_rows": ri, "pairs": pairs})
            result.update({"op": "MERGE", "merge_kind": choice.op, "inputs": [self.export_relation(left, a), self.export_relation(right, b)], "output": self.export_relation(joined, a | b), "shared": [self.native.names[x] for x in shared], "groups": groups})
        elif choice.op in ("EXISTS", "FORALL"):
            variable, bag = choice.params
            before, after = self.relation(bag, alpha, e), self.relation(bag, alpha, e + 1)
            position = before.scope.index(variable)
            input_index = {row: i for i, row in enumerate(sorted(before.rows))}
            output_index = {row: i for i, row in enumerate(sorted(after.rows))}
            grid = []
            for row in self.native.assignments(after.scope):
                cells = []
                for value in range(self.native.sizes[variable]):
                    full = row[:position] + (value,) + row[position:]
                    cells.append({"value": self.native.values[variable][value], "present": full in before.rows, "input_row": input_index.get(full)})
                grid.append({"surviving": self.native.decode_tuple(after.scope, row), "cells": cells, "output_row": output_index.get(row)})
            result.update({"op": "ELIM", "quantifier": self.native.quantifiers[variable], "variable": self.native.names[variable], "domain": list(self.native.values[variable]), "input": self.export_relation(before, bag), "output": self.export_relation(after, bag), "grid": grid})
        elif choice.op == "VACUOUS":
            variable = choice.params[0]
            result.update({"quantifier": self.native.quantifiers[variable], "variable": self.native.names[variable], "domain": list(self.native.values[variable]), "default": self.native.values[variable][0]})
        elif choice.op == "CASE":
            variable = choice.params[0]
            result.update({"quantifier": self.native.quantifiers[variable], "variable": self.native.names[variable], "domain": list(self.native.values[variable]), "branches": [{"value": self.native.values[variable][value], "proof": self.export_plan(child, path + ".branch" + str(value), fallback)} for value, child in zip(choice.values, choice.children)]})
            return result
        else:
            raise AssertionError(choice.op)
        result["next"] = self.export_plan(choice.children[0], path + ".next", fallback)
        return result

    def readback(self, opponent: dict[int, int], state=None) -> tuple[dict[int, int], int | None]:
        """Decode the selected local certificate; no native-game search is used."""
        if state is None:
            state = self.root
        record = self.solve(state)
        choice = record.choice
        alpha, e, partition = state
        if choice.op == "CLOSED":
            return dict(enumerate(alpha)), None if record.truth else partition[0]
        if choice.op == "CASE":
            x = choice.params[0]
            winner_owns = (self.native.quantifiers[x] == "exists") == record.truth
            value = choice.values[0] if winner_owns else opponent[x]
            require(value in choice.values, "Opponent branch was omitted from the certificate")
            child = choice.children[choice.values.index(value)]
            return self.readback(opponent, child)
        env, bad_bag = self.readback(opponent, choice.children[0])
        if choice.op in ("JOIN", "PRODUCT"):
            a, b = choice.params
            if not record.truth and bad_bag == a | b:
                left = self.relation(a, alpha, e)
                bad_bag = a if not self.native.membership(left, env) else b
                require(not self.native.membership(self.relation(bad_bag, alpha, e), env), "Failed join has no failed conjunct")
            return env, bad_bag
        x = choice.params[0]
        winner_owns = (self.native.quantifiers[x] == "exists") == record.truth
        if choice.op == "VACUOUS":
            env[x] = 0 if winner_owns else opponent[x]
            return env, bad_bag
        bag = choice.params[1]
        before = self.relation(bag, alpha, e)
        affected = record.truth or bad_bag == bag
        if winner_owns and affected:
            choices = [value for value in range(self.native.sizes[x]) if self.native.membership(before, {**env, x: value}) == record.truth]
            require(bool(choices), "Local quantifier card has no supporting winner move")
            env[x] = choices[0]
        else:
            env[x] = 0 if winner_owns else opponent[x]
        if affected:
            require(self.native.membership(before, env) == record.truth, "Quantifier readback failed its local relation")
        return env, bad_bag

    def strategy(self) -> dict[str, Any]:
        result = self.solve()
        winner_quantifier = "exists" if result.truth else "forall"
        opponent_vars = tuple(i for i, q in enumerate(self.native.quantifiers) if q != winner_quantifier)
        policy: dict[tuple[int, tuple[int, ...]], int] = {}
        plays = []
        for values in self.native.assignments(opponent_vars):
            opponent = dict(zip(opponent_vars, values))
            env, bad_bag = self.readback(opponent)
            require(set(env) == set(range(self.native.n)), "Readback omitted a quantified variable")
            require(all(env[x] == value for x, value in opponent.items()), "Readback changed an opponent move")
            atoms = self.native.evaluate_atoms(env)
            require(all(atoms) == result.truth, "Readback does not win the native play")
            for x, q in enumerate(self.native.quantifiers):
                if q == winner_quantifier:
                    observed = tuple(env[y] for y in opponent_vars if y < x)
                    key = x, observed
                    require(key not in policy or policy[key] == env[x], "Winner choice depends on a later opponent value")
                    policy[key] = env[x]
            failed = [self.native.atom_ids[i] for i, answer in enumerate(atoms) if not answer]
            if not result.truth:
                require(bad_bag is not None and any((bad_bag >> i) & 1 and not atoms[i] for i in range(self.native.k)), "Refutation provenance omitted its failed atom")
            plays.append({"opponent": {self.native.names[x]: self.native.values[x][value] for x, value in opponent.items()}, "assignment": {self.native.names[x]: self.native.values[x][env[x]] for x in range(self.native.n)}, "atom_truths": {self.native.atom_ids[i]: answer for i, answer in enumerate(atoms)}, "failed_atoms": failed})
        decisions = []
        for (x, observed), value in sorted(policy.items()):
            before = tuple(y for y in opponent_vars if y < x)
            decisions.append({"variable": self.native.names[x], "observed": {self.native.names[y]: self.native.values[y][v] for y, v in zip(before, observed)}, "choice": self.native.values[x][value]})
        return {"winner": winner_quantifier, "method": "local readback of selected join, fibre, case and vacuity cards", "respects_original_prefix": True, "decisions": decisions, "plays": plays, "checked_opponent_plays": len(plays)}

    def reader(self) -> dict[str, Any]:
        self.solve()
        return {"schema": "q182-05-reader-v1", "id": self.native.source["id"], "title": self.native.source["title"], "native": self.native.source, "leaves": [{"id": self.native.atom_ids[i], **self.export_relation(atom, 1 << i)} for i, atom in enumerate(self.native.atoms)], "proof": self.export_plan()}

    def summary(self, record: Record) -> dict[str, Any]:
        return {"op": record.choice.op, "parameters": list(record.choice.params), "retained_value_indices": list(record.choice.values), "truth": record.truth, "card_cost": record.card_cost, "additional_certificate_cost": record.cost, "total_cost": self.initial_charge + record.cost, "operation_nodes": record.nodes, "canonical_control": record.code}

    def compile(self, include_repair: bool = False) -> dict[str, Any]:
        result, fallback = self.solve(), self.fallback()
        require(result.truth == fallback.truth and result.score <= fallback.score, "Selected plan fails fallback comparison")
        answer = {"schema": "q182-05-compiled-v1", "native": self.native.source, "native_sha256": hashlib.sha256(canonical(self.native.source).encode()).hexdigest(), "truth": result.truth, "initial_leaf_cost": self.initial_charge, "selected": self.summary(result), "first_moves": [self.summary(item) for item in sorted(self.alternatives[self.root], key=lambda record: record.score)], "fallback": {**self.summary(fallback), "proof": self.export_plan(fallback=True)}, "reader": self.reader(), "strategy": self.strategy(), "search": {"evaluated_states": len(self.records), "relation_tables": len(self.relation_cache), "generic_upper_bound": 9308, "truth_oracle_used": False}}
        answer["certificate_cost_audit"] = audit_reader_cost(answer["reader"])
        require(answer["certificate_cost_audit"]["total_cost"] == self.initial_charge + result.cost, "Exported selected cards have a different charged cost")
        require(answer["certificate_cost_audit"]["operation_nodes"] == result.nodes, "Exported selected operation count differs")
        if include_repair:
            answer["observation_release"] = observation_repair(self.native)
        return answer


def observation_repair(native: Native) -> dict[str, Any]:
    universals = [i for i, q in enumerate(native.quantifiers) if q == "forall"]
    existentials = [i for i, q in enumerate(native.quantifiers) if q == "exists"]
    candidates = []
    for positions in combinations(range(native.n), len(universals)):
        places = set(positions)
        ui = ei = 0
        order = []
        for i in range(native.n):
            if i in places:
                order.append(universals[ui]); ui += 1
            else:
                order.append(existentials[ei]); ei += 1
        rank = {old: new for new, old in enumerate(order)}
        if any(u < x and rank[u] > rank[x] for u in universals for x in existentials):
            continue
        released = [(x, u) for x in existentials for u in universals if x < u and rank[u] < rank[x]]
        source = json.loads(json.dumps(native.source))
        source["prefix"] = [native.source["prefix"][i] for i in order]
        planner = Planner(Native(source))
        record = planner.solve()
        candidates.append({"prefix": source["prefix"], "released_pairs": [[native.names[x], native.names[u]] for x, u in released], "release_cost": len(released), "truth": record.truth, "diagram_cost": planner.initial_charge + record.cost, "reader": planner.reader() if record.truth else None, "strategy": planner.strategy()})
    candidates.sort(key=lambda item: (item["release_cost"], item["diagram_cost"], canonical(item["prefix"])))
    successful = [item for item in candidates if item["truth"]]
    return {"repair_class": "move universal observations earlier than existential choices, preserving within-sort orders", "candidates": candidates, "selected": successful[0] if successful else None, "all_observations_available_still_false": not successful}


def make_source(prefix, atoms, domains=None, source_id="generic"):
    return {"schema": SCHEMA, "id": source_id, "domains": domains if domains is not None else {name: [0, 1] for _, name in prefix}, "prefix": [{"q": q, "var": name} for q, name in prefix], "atoms": atoms}


def audit_reader_cost(reader: dict[str, Any]) -> dict[str, Any]:
    """Recount actual exported panels; this does not import a plan or re-synthesize."""
    native = Native(reader["native"])
    require(reader.get("schema") == "q182-05-reader-v1", "Wrong reader schema")
    def charge(relation):
        return (len(relation["scope"]) + 1) * max(1, len(relation["rows"]))
    initial = sum(charge(leaf) for leaf in reader["leaves"])
    require(initial == sum(atom.charge for atom in native.atoms), "Native leaf charges differ")
    counts: dict[str, int] = {}
    def visit(node):
        op = node["op"]
        if op == "CLOSED":
            return 0, 0
        label = node["merge_kind"] if op == "MERGE" else node["quantifier"].upper() if op == "ELIM" else op
        counts[label] = counts.get(label, 0) + 1
        if op == "MERGE":
            pairs = [pair for group in node["groups"] for pair in group["pairs"]]
            require(sorted(pair["output"] for pair in pairs) == list(range(len(node["output"]["rows"]))), "Join pair records do not account for output rows exactly once")
            card = 1 + sum(charge(item) for item in node["inputs"]) + charge(node["output"]) + 2 * len(pairs) + len(node["shared"])
        elif op == "ELIM":
            cells = sum(len(row["cells"]) for row in node["grid"])
            expected = len(node["domain"])
            for variable in node["output"]["scope"]:
                expected *= len(native.source["domains"][variable])
            require(cells == expected, "Quantifier card does not show its charged full grid")
            card = 1 + charge(node["input"]) + charge(node["output"]) + cells + len(node["domain"])
        elif op == "VACUOUS":
            card = 1 + len(node["domain"])
        elif op == "CASE":
            card = 1 + len(node["domain"])
            nodes = 1
            for branch in node["branches"]:
                card += sum(charge(factor) for factor in branch["proof"]["state"]["factors"])
                subcost, subnodes = visit(branch["proof"])
                card += subcost
                nodes += subnodes
            return card, nodes
        else:
            raise ValueError("Unknown reader operation")
        subcost, subnodes = visit(node["next"])
        return card + subcost, 1 + subnodes
    cards, nodes = visit(reader["proof"])
    return {"initial_leaf_cost": initial, "operation_card_cost": cards, "total_cost": initial + cards, "operation_nodes": nodes, "operation_counts": counts, "method": "independent recount from exported table rows, coordinate positions, pairing records, fibre grids and retained branches"}


def self_test() -> dict[str, Any]:
    """Native game enumeration independently audits the generic planner."""
    counts = {"single_relation_games": 0, "two_relation_games": 0, "overlapping_three_variable_games": 0, "typed_and_boundary_games": 0, "strategy_plays": 0, "states": 0, "maximum_states_for_one_input": 0}
    operation_counts: dict[str, int] = {}
    def check(source):
        native = Native(source)
        planner = Planner(native)
        selected = planner.solve()
        require(selected.truth == native.direct_truth(), "Planner differs from native quantified-game enumeration")
        fallback = planner.fallback()
        require(selected.truth == fallback.truth and selected.cost <= fallback.cost, "Fallback audit failed")
        strategy = planner.strategy()
        rendered_cost = audit_reader_cost(planner.reader())
        require(rendered_cost["total_cost"] == planner.initial_charge + selected.cost and rendered_cost["operation_nodes"] == selected.nodes, "Exported certificate cost audit failed")
        counts["strategy_plays"] += strategy["checked_opponent_plays"]
        counts["states"] += len(planner.records)
        counts["maximum_states_for_one_input"] = max(counts["maximum_states_for_one_input"], len(planner.records))
        require(len(planner.records) <= 9308, "Prospective state bound was exceeded")
        def walk(state):
            record = planner.solve(state)
            operation_counts[record.choice.op] = operation_counts.get(record.choice.op, 0) + 1
            for child in record.choice.children:
                walk(child)
        walk(planner.root)
        return planner
    for n in range(4):
        names = ["x" + str(i) for i in range(n)]
        tuples = list(product(range(2), repeat=n))
        for mask in range(1 << len(tuples)):
            rows = [list(row) for i, row in enumerate(tuples) if mask >> i & 1]
            for quantifiers in product(("forall", "exists"), repeat=n):
                check(make_source(list(zip(quantifiers, names)), [{"id": "R", "vars": names, "rows": rows}]))
                counts["single_relation_games"] += 1
    pairs = list(product(range(2), repeat=2))
    for a in range(16):
        for b in range(16):
            atoms = [{"id": "A", "vars": ["x", "y"], "rows": [list(row) for i, row in enumerate(pairs) if a >> i & 1]}, {"id": "B", "vars": ["x", "y"], "rows": [list(row) for i, row in enumerate(pairs) if b >> i & 1]}]
            for quantifiers in product(("forall", "exists"), repeat=2):
                check(make_source(list(zip(quantifiers, ("x", "y"))), atoms))
                counts["two_relation_games"] += 1
    for a in range(16):
        for b in range(16):
            atoms = [{"id": "A", "vars": ["x", "y"], "rows": [list(row) for i, row in enumerate(pairs) if a >> i & 1]}, {"id": "B", "vars": ["y", "z"], "rows": [list(row) for i, row in enumerate(pairs) if b >> i & 1]}]
            for quantifiers in product(("forall", "exists"), repeat=3):
                check(make_source(list(zip(quantifiers, ("x", "y", "z"))), atoms))
                counts["overlapping_three_variable_games"] += 1
    fixtures = [
        make_source([], []),
        make_source([], [{"id": "false", "vars": [], "rows": []}]),
        make_source([("exists", "x"), ("forall", "y")], []),
        make_source([("exists", "x"), ("forall", "y")], [{"id": "true", "vars": [], "rows": [[]]}]),
        make_source([("forall", "x"), ("exists", "y")], [{"id": "R", "vars": ["y", "x"], "rows": [["a", 0], ["b", "0"]]}], {"x": [0, "0"], "y": ["a", "b"]}),
        make_source([("forall", "a"), ("exists", "b"), ("forall", "c"), ("exists", "d")], [{"id": "P", "vars": ["a", "b"], "rows": [[0, 0], [1, 1]]}, {"id": "Q", "vars": ["c", "d"], "rows": [[0, 1], [1, 0]]}]),
        make_source([("forall", "x"), ("exists", "y")], [{"id": "T", "vars": ["x", "y"], "rows": [[0, "a"], [1, "b"], [2, "c"]]}], {"x": [0, 1, 2], "y": ["a", "b", "c"]}),
    ]
    for source in fixtures:
        check(source); counts["typed_and_boundary_games"] += 1
    maximum = make_source([("forall", "a"), ("exists", "b"), ("forall", "c"), ("exists", "d")], [{"id": "A" + str(i), "vars": ["a", "b", "c", "d"], "rows": [list(row) for row in product(range(3), repeat=4)]} for i in range(5)], {name: [0, 1, 2] for name in "abcd"}, "maximum-recognized-bound")
    maximum_plan = check(maximum)
    counts["maximum_bound_case_states"] = len(maximum_plan.records)
    counts["typed_and_boundary_games"] += 1
    uniform = Native(make_source([("exists", "w"), ("forall", "u")], [{"id": "equal", "vars": ["w", "u"], "rows": [[0, 0], [1, 1]]}]))
    repaired = observation_repair(uniform)
    require(repaired["selected"] is not None and repaired["selected"]["release_cost"] == 1, "Observation release failed")
    require(repaired["selected"]["prefix"] == [{"q": "forall", "var": "u"}, {"q": "exists", "var": "w"}], "Observation release changed the wrong dependency")
    invalid = []
    base = make_source([("forall", "x")], [{"id": "A", "vars": ["x"], "rows": [[0]]}])
    def mutate(fn):
        value = json.loads(json.dumps(base)); fn(value); invalid.append(value)
    mutate(lambda s: s["domains"].update(x=[]))
    mutate(lambda s: s["domains"].update(x=[0, 0]))
    mutate(lambda s: s["domains"].update(x=[False, 1]))
    mutate(lambda s: s["domains"].update(x=[0, 1, 2, 3]))
    mutate(lambda s: s["domains"].update(z=[0]))
    mutate(lambda s: s["prefix"].append({"q": "exists", "var": "x"}))
    mutate(lambda s: s["prefix"][0].update(q="choose"))
    mutate(lambda s: s["atoms"][0].update(vars=["x", "x"]))
    mutate(lambda s: s["atoms"][0].update(rows=[[2]]))
    mutate(lambda s: s["atoms"][0].update(rows=[[0], [0]]))
    mutate(lambda s: s["atoms"].append(s["atoms"][0]))
    mutate(lambda s: s.update(solver="matching"))
    for source in invalid:
        try:
            Native(source)
        except ValueError:
            continue
        raise AssertionError("Invalid native input was accepted")
    return {"schema": "q182-05-generic-checks-v1", "status": "PASS", "engine_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), **counts, "selected_operation_counts": operation_counts, "invalid_inputs_rejected": len(invalid), "observation_release": "PASS", "native_oracle_is_audit_only": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile", type=Path)
    parser.add_argument("--output", type=Path, default=Path("compiled.json"))
    parser.add_argument("--reader", type=Path, default=Path("reader-data.json"))
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--checks", type=Path, default=Path("generic-checks.json"))
    args = parser.parse_args()
    if args.self_test:
        checks = self_test()
        args.checks.write_text(json.dumps(checks, indent=2) + "\n")
        print(json.dumps(checks, indent=2))
    if args.compile:
        source = json.loads(args.compile.read_text())
        native = Native(source)
        planner = Planner(native)
        result = planner.compile(args.repair)
        result["source_file_sha256"] = hashlib.sha256(args.compile.read_bytes()).hexdigest()
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        args.reader.write_text(json.dumps(result["reader"], indent=2) + "\n")
        print(json.dumps({"id": native.source["id"], "truth": result["truth"], "selected_cost": result["selected"]["total_cost"], "fallback_cost": result["fallback"]["total_cost"], "states": result["search"]["evaluated_states"], "reader": str(args.reader)}, indent=2))
    if not args.self_test and not args.compile:
        parser.error("Choose --self-test or --compile")


if __name__ == "__main__":
    main()
