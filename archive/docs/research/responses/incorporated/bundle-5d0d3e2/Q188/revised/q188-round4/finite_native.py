#!/usr/bin/env python3
"""Exact discovery and assertion histories for finite relational structures.

Python 3.10+; standard library only.  Run --help for the complete CLI.
Domain identifiers are record keys.  Only source.constants creates formula
constants.  No question list, action list, vertex order, or target is an input.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import itertools
import json
import math
import re
from pathlib import Path
from typing import Any, Iterable, Iterator

VERSION = "finite-native-1.0"
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RESERVED = {"true", "false", "not", "and", "or", "implies", "exists", "forall"}


class NativeError(ValueError):
    """A source, formula, or witness violates the stated finite native schema."""


def canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def exact_json_equal(left: Any, right: Any) -> bool:
    """JSON booleans and numbers are distinct, unlike Python True == 1."""
    return canonical(left) == canonical(right)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise NativeError(message)


def keys(value: Any, expected: set[str], context: str) -> None:
    require(isinstance(value, dict), f"{context} must be a JSON object")
    require(set(value) == expected, f"{context} requires exactly {sorted(expected)}; got {sorted(value)}")


def identifier(value: Any, context: str) -> str:
    require(isinstance(value, str) and bool(IDENT.fullmatch(value)) and value not in RESERVED,
            f"{context} must be an identifier and cannot be a formula keyword")
    return value


def term_var(name: str) -> dict:
    return {"var": name}


def term_const(name: str) -> dict:
    return {"const": name}


def conjunction(args: Iterable[dict]) -> dict:
    values = list(args)
    return {"op": "true"} if not values else values[0] if len(values) == 1 else {"op": "and", "args": values}


def disjunction(args: Iterable[dict]) -> dict:
    values = list(args)
    return {"op": "false"} if not values else values[0] if len(values) == 1 else {"op": "or", "args": values}


class FormulaParser:
    TOKEN = re.compile(r"\s+|!=|->|[A-Za-z_][A-Za-z0-9_]*|[=(),.]|[¬∧∨→≠∃∀]")
    SYMBOLS = {"¬": "not", "∧": "and", "∨": "or", "→": "implies", "->": "implies",
               "≠": "!=", "∃": "exists", "∀": "forall"}

    def __init__(self, model: "NativeModel", text: str):
        self.model, self.text, self.pos = model, text, 0
        self.tokens: list[str] = []
        end = 0
        for match in self.TOKEN.finditer(text):
            require(match.start() == end, f"Unexpected formula character at offset {end}: {text[end:end+20]!r}")
            token, end = match.group(), match.end()
            if not token.isspace():
                self.tokens.append(self.SYMBOLS.get(token, token))
        require(end == len(text), f"Unexpected formula character at offset {end}: {text[end:end+20]!r}")
        require(bool(self.tokens), "The formula is empty")

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self, token: str | None = None) -> str:
        found = self.peek()
        require(found is not None, f"Expected {token or 'a token'}, reached end of formula")
        require(token is None or found == token, f"Expected {token!r}, found {found!r} at token {self.pos}")
        self.pos += 1
        return found  # type: ignore[return-value]

    def parse(self) -> dict:
        result = self.implication(set(self.model.variables))
        require(self.peek() is None, f"Unexpected token {self.peek()!r} after the formula")
        return self.model.validate_formula(result)

    def implication(self, scope: set[str]) -> dict:
        left = self.disjunction(scope)
        if self.peek() == "implies":
            self.take()
            return {"op": "implies", "left": left, "right": self.implication(scope)}
        return left

    def disjunction(self, scope: set[str]) -> dict:
        args = [self.conjunction(scope)]
        while self.peek() == "or":
            self.take()
            args.append(self.conjunction(scope))
        return disjunction(args)

    def conjunction(self, scope: set[str]) -> dict:
        args = [self.unary(scope)]
        while self.peek() == "and":
            self.take()
            args.append(self.unary(scope))
        return conjunction(args)

    def unary(self, scope: set[str]) -> dict:
        token = self.peek()
        if token == "not":
            self.take()
            return {"op": "not", "arg": self.unary(scope)}
        if token in {"exists", "forall"}:
            op, variables = self.take(), []
            while True:
                name = identifier(self.take(), "A bound variable")
                require(name not in self.model.constants, f"Bound variable {name!r} conflicts with a native constant")
                require(name not in variables, f"Repeated variable {name!r} in one quantifier list")
                variables.append(name)
                if self.peek() != ",":
                    break
                self.take()
            self.take(".")
            body = self.implication(scope | set(variables))
            for name in reversed(variables):
                body = {"op": op, "var": name, "body": body}
            return body
        if token == "(":
            self.take()
            result = self.implication(scope)
            self.take(")")
            return result
        if token in {"true", "false"}:
            return {"op": self.take()}
        name = self.take()
        if self.peek() == "(":
            self.take()
            args = []
            if self.peek() != ")":
                while True:
                    args.append(self.term(scope))
                    if self.peek() != ",":
                        break
                    self.take()
            self.take(")")
            return {"op": "rel", "name": name, "args": args}
        left = self.named_term(name, scope)
        equality = self.take()
        require(equality in {"=", "!="}, f"Expected = or != after term {name!r}, found {equality!r}")
        return {"op": "eq" if equality == "=" else "neq", "left": left, "right": self.term(scope)}

    def named_term(self, name: str, scope: set[str]) -> dict:
        if name in scope:
            return term_var(name)
        if name in self.model.constants:
            return term_const(name)
        raise NativeError(f"Unknown term {name!r}. Only tuple/bound variables and genuine source.constants are allowed; domain record IDs are not formula constants.")

    def term(self, scope: set[str]) -> dict:
        return self.named_term(self.take(), scope)


def formula_text(formula: dict) -> str:
    def term(value: dict) -> str:
        return value.get("var", value.get("const"))
    op = formula["op"]
    if op in {"true", "false"}:
        return op
    if op == "rel":
        return formula["name"] + "(" + ", ".join(map(term, formula["args"])) + ")"
    if op in {"eq", "neq"}:
        return f"{term(formula['left'])} {'=' if op == 'eq' else '!='} {term(formula['right'])}"
    if op == "not":
        return "not (" + formula_text(formula["arg"]) + ")"
    if op in {"and", "or"}:
        if not formula["args"]:
            return "true" if op == "and" else "false"
        return "(" + (" " + op + " ").join(formula_text(arg) for arg in formula["args"]) + ")"
    if op == "implies":
        return "(" + formula_text(formula["left"]) + " implies " + formula_text(formula["right"]) + ")"
    return f"({op} {formula['var']}. {formula_text(formula['body'])})"


class NativeModel:
    def __init__(self, source: dict):
        require(isinstance(source, dict), "The native source must be a JSON object")
        required = {"domain", "relations", "constants", "tuple_variables", "legality"}
        allowed = required | {"name", "description", "display_labels"}
        require(required <= set(source) <= allowed, f"Native source requires {sorted(required)}; only optional {sorted(allowed-required)} are allowed")
        self.domain = source["domain"]
        require(isinstance(self.domain, list) and all(isinstance(x, str) and x for x in self.domain), "domain must be a list of nonempty string record IDs")
        require(len(set(self.domain)) == len(self.domain), "Domain record IDs must be distinct")
        self.domain = list(self.domain)
        self.index = {value: i for i, value in enumerate(self.domain)}
        require(isinstance(source["constants"], dict), "constants must map genuine native names to domain record IDs")
        self.constants = {}
        for name, value in sorted(source["constants"].items()):
            identifier(name, "A native constant name")
            require(isinstance(value, str) and value in self.index, f"Constant {name!r} does not denote a domain record")
            self.constants[name] = value
        self.variables = source["tuple_variables"]
        require(isinstance(self.variables, list), "tuple_variables must be a list")
        for variable in self.variables:
            identifier(variable, "A tuple variable")
        require(len(set(self.variables)) == len(self.variables), "Tuple variables must be distinct")
        require(not set(self.variables) & set(self.constants), "Tuple variables and native constants must have different names")
        self.variables = list(self.variables)
        require(isinstance(source["relations"], dict), "relations must map native names to arities and tuples")
        self.relations = {}
        normalized_relations = {}
        for name, specification in sorted(source["relations"].items()):
            identifier(name, "A native relation name")
            keys(specification, {"arity", "tuples"}, f"Relation {name}")
            arity = specification["arity"]
            require(type(arity) is int and arity >= 0, f"Relation {name} must have nonnegative integer arity")
            facts = specification["tuples"]
            require(isinstance(facts, list), f"Relation {name} tuples must be a list")
            for fact in facts:
                require(isinstance(fact, list) and len(fact) == arity and all(isinstance(x, str) and x in self.index for x in fact), f"Invalid native fact in relation {name}: {fact!r}")
            rows = {tuple(fact) for fact in facts}
            require(len(rows) == len(facts), f"Relation {name} repeats a fact")
            self.relations[name] = (arity, rows)
            normalized_relations[name] = {"arity": arity, "tuples": [list(row) for row in sorted(rows, key=lambda row: tuple(self.index[x] for x in row))]}
        labels = source.get("display_labels", {})
        require(isinstance(labels, dict) and set(labels) <= set(self.domain) and all(isinstance(v, str) for v in labels.values()), "display_labels must map existing domain IDs to strings")
        for field in ("name", "description"):
            require(field not in source or isinstance(source[field], str), f"{field} must be a string")
        self.legality = self.parse(source["legality"])
        self.source = {"name": source.get("name", "Finite native investigation"), "description": source.get("description", ""),
                       "domain": self.domain, "relations": normalized_relations, "constants": self.constants,
                       "tuple_variables": self.variables, "legality": self.legality, "display_labels": dict(labels)}
        self.source = copy.deepcopy(self.source)

    def parse(self, formula: str | dict | bool) -> dict:
        if isinstance(formula, str):
            if formula.lstrip().startswith("{"):
                try:
                    formula = json.loads(formula)
                except json.JSONDecodeError as exc:
                    raise NativeError(f"Invalid formula JSON: {exc}") from exc
            else:
                return FormulaParser(self, formula).parse()
        if type(formula) is bool:
            formula = {"op": "true" if formula else "false"}
        return self.validate_formula(formula)

    def validate_formula(self, formula: Any, scope: set[str] | None = None) -> dict:
        scope = set(self.variables) if scope is None else scope
        require(isinstance(formula, dict) and isinstance(formula.get("op"), str), "A formula AST requires a string op")
        op = formula["op"]
        def term(value: Any) -> dict:
            require(isinstance(value, dict) and len(value) == 1, "A term must be {var: name} or {const: nativeName}")
            if "var" in value:
                require(isinstance(value["var"], str) and value["var"] in scope, f"Unbound variable {value.get('var')!r}")
            elif "const" in value:
                require(isinstance(value["const"], str) and value["const"] in self.constants, f"Invented constant {value.get('const')!r}; only genuine source.constants are permitted")
            else:
                raise NativeError("A term must use var or const; domain record IDs are not constant terms")
            return copy.deepcopy(value)
        if op in {"true", "false"}:
            keys(formula, {"op"}, op)
        elif op == "rel":
            keys(formula, {"op", "name", "args"}, "Relation formula")
            require(isinstance(formula["name"], str) and formula["name"] in self.relations, f"Unknown native relation {formula.get('name')!r}")
            require(isinstance(formula["args"], list) and len(formula["args"]) == self.relations[formula["name"]][0], f"Wrong arity for relation {formula['name']}")
            for arg in formula["args"]:
                term(arg)
        elif op in {"eq", "neq"}:
            keys(formula, {"op", "left", "right"}, op)
            term(formula["left"]); term(formula["right"])
        elif op == "not":
            keys(formula, {"op", "arg"}, op)
            self.validate_formula(formula["arg"], scope)
        elif op in {"and", "or"}:
            keys(formula, {"op", "args"}, op)
            require(isinstance(formula["args"], list), f"{op} args must be a list")
            for arg in formula["args"]:
                self.validate_formula(arg, scope)
        elif op == "implies":
            keys(formula, {"op", "left", "right"}, op)
            self.validate_formula(formula["left"], scope); self.validate_formula(formula["right"], scope)
        elif op in {"exists", "forall"}:
            keys(formula, {"op", "var", "body"}, op)
            variable = identifier(formula["var"], "A bound variable")
            require(variable not in self.constants, f"Bound variable {variable!r} conflicts with a native constant")
            self.validate_formula(formula["body"], scope | {variable})
        else:
            raise NativeError(f"Unknown formula operator {op!r}")
        return copy.deepcopy(formula)

    def evaluate(self, formula: dict | str, values: Iterable[str], trace: bool = False) -> bool | dict:
        formula = self.parse(formula)
        values = list(values)
        require(len(values) == len(self.variables) and all(value in self.index for value in values), "Evaluation needs one domain value for each tuple variable")
        return self._evaluate(formula, dict(zip(self.variables, values)), trace)

    def _evaluate(self, formula: dict, env: dict, trace: bool = False) -> bool | dict:
        op = formula["op"]
        def term(value: dict) -> str:
            return env[value["var"]] if "var" in value else self.constants[value["const"]]
        record: dict[str, Any] = {"op": op}
        if op in {"true", "false"}:
            result = op == "true"
        elif op == "rel":
            arguments = [term(value) for value in formula["args"]]
            result = tuple(arguments) in self.relations[formula["name"]][1]
            record.update(name=formula["name"], arguments=arguments)
        elif op in {"eq", "neq"}:
            left, right = term(formula["left"]), term(formula["right"])
            result = (left == right) == (op == "eq")
            record.update(left=left, right=right)
        elif op in {"exists", "forall"}:
            if trace:
                instances = [{"value": value, "evaluation": self._evaluate(formula["body"], {**env, formula["var"]: value}, True)} for value in self.domain]
                results = [item["evaluation"]["truth"] for item in instances]
                record.update(variable=formula["var"], instances=instances)
                result = any(results) if op == "exists" else all(results)
            else:
                results = (self._evaluate(formula["body"], {**env, formula["var"]: value}, False) for value in self.domain)
                result = any(results) if op == "exists" else all(results)
        else:
            operands = [formula["arg"]] if op == "not" else [formula["left"], formula["right"]] if op == "implies" else formula["args"]
            if trace:
                evaluations = [self._evaluate(arg, env, True) for arg in operands]
                results = [evaluation["truth"] for evaluation in evaluations]
                record["operands"] = evaluations
            else:
                if op == "and":
                    return all(self._evaluate(arg, env, False) for arg in operands)
                if op == "or":
                    return any(self._evaluate(arg, env, False) for arg in operands)
                if op == "implies":
                    return not self._evaluate(operands[0], env, False) or bool(self._evaluate(operands[1], env, False))
                results = [self._evaluate(arg, env, False) for arg in operands]
            result = not results[0] if op == "not" else (not results[0] or results[1]) if op == "implies" else all(results) if op == "and" else any(results)
        return {**record, "truth": bool(result)} if trace else bool(result)

    def legal_values(self) -> list[tuple[str, ...]]:
        return [values for values in itertools.product(self.domain, repeat=len(self.variables)) if self._evaluate(self.legality, dict(zip(self.variables, values)))]

    def automorphisms(self) -> list[tuple[str, ...]]:
        """All relation-preserving bijections fixing constants, without a size cap."""
        fixed = set(self.constants.values())
        groups: dict[tuple, list[str]] = {}
        for value in self.domain:
            signature = tuple(sum(fact[position] == value for fact in facts) for arity, facts in self.relations.values() for position in range(arity))
            key = ("fixed", value) if value in fixed else ("free", signature)
            groups.setdefault(key, []).append(value)
        classes = list(groups.values())
        result = []
        for images in itertools.product(*(itertools.permutations(group) for group in classes)):
            mapping = {value: image for group, image_group in zip(classes, images) for value, image in zip(group, image_group)}
            if all({tuple(mapping[value] for value in fact) for fact in facts} == facts for _, facts in self.relations.values()):
                result.append(tuple(mapping[value] for value in self.domain))
        return sorted(result, key=lambda row: tuple(self.index[x] for x in row))

    def orbit_formula(self, representative: Iterable[str]) -> dict:
        """A complete finite relational diagram, with no new named parameters."""
        used = set(self.variables) | set(self.constants) | set(self.relations) | RESERVED
        def fresh(prefix: str) -> str:
            i = 0
            while prefix + str(i) in used:
                i += 1
            name = prefix + str(i)
            used.add(name)
            return name
        names = [fresh("d") for _ in self.domain]
        terms = [term_var(name) for name in names]
        cover = fresh("cover")
        # Evaluate each conjunct as soon as every bound variable it uses has
        # been assigned. This is an equivalent nested existential full diagram,
        # not a special evaluator or an orbit lookup disguised as evaluation.
        # It prunes impossible partial enumerations before trying later values.
        stages: dict[int, list[dict]] = {i: [] for i in range(-1, len(terms))}
        for variable, value in zip(self.variables, representative):
            stages[self.index[value]].append({"op": "eq", "left": term_var(variable), "right": terms[self.index[value]]})
        for name, value in self.constants.items():
            stages[self.index[value]].append({"op": "eq", "left": term_const(name), "right": terms[self.index[value]]})
        for i in range(len(terms)):
            for j in range(i+1, len(terms)):
                stages[j].append({"op": "neq", "left": terms[i], "right": terms[j]})
        stages[len(terms)-1].append({"op": "forall", "var": cover, "body": disjunction({"op": "eq", "left": term_var(cover), "right": value} for value in terms)})
        for name, (arity, facts) in self.relations.items():
            for values in itertools.product(self.domain, repeat=arity):
                atom = {"op": "rel", "name": name, "args": [terms[self.index[value]] for value in values]}
                stages[max((self.index[value] for value in values), default=-1)].append(atom if values in facts else {"op": "not", "arg": atom})
        formula = None
        for index in reversed(range(len(names))):
            body = conjunction(stages[index] + ([formula] if formula is not None else []))
            formula = {"op": "exists", "var": names[index], "body": body}
        formula = conjunction(stages[-1] + ([formula] if formula is not None else []))
        return self.validate_formula(formula)


def compile_native(source: dict) -> dict:
    model = NativeModel(source)
    legal = model.legal_values()
    permutations = model.automorphisms()
    lookup = {values: index for index, values in enumerate(legal)}
    orbit_of: dict[int, int] = {}
    orbits = []
    for index, values in enumerate(legal):
        if index in orbit_of:
            continue
        members = sorted({lookup[tuple(permutation[model.index[value]] for value in values)] for permutation in permutations})
        orbit_id = len(orbits)
        for member in members:
            orbit_of[member] = orbit_id
        formula = model.orbit_formula(values)
        orbits.append({"id": f"o{orbit_id}", "index": orbit_id, "representative": list(values),
                       "tuple_ids": [f"t{member}" for member in members], "formula": formula, "text": formula_text(formula)})
    return {"format": VERSION, "source": model.source, "source_sha256": digest(model.source),
            "domain_tuple_count": str(len(model.domain) ** len(model.variables)),
            "legal_tuples": [{"id": f"t{i}", "values": list(values), "orbit": f"o{orbit_of[i]}"} for i, values in enumerate(legal)],
            "automorphisms": [{"id": f"a{i}", "images": list(permutation)} for i, permutation in enumerate(permutations)],
            "orbits": orbits, "native_test_family": {"kind": "all-unions-of-orbits", "orbit_count": len(orbits),
            "number_of_distinct_truth_sets": str(1 << len(orbits)), "mask_convention": "Bit i selects orbit oi; 0 is false; all bits is true on legal tuples."}}


def union_formula(compiled: dict, mask: int) -> dict:
    require(type(mask) is int and 0 <= mask < 1 << len(compiled["orbits"]), "Union mask is outside the generated orbit family")
    return disjunction(copy.deepcopy(orbit["formula"]) for orbit in compiled["orbits"] if mask & (1 << orbit["index"]))


def all_native_tests(compiled: dict) -> Iterator[dict]:
    for mask in range(1 << len(compiled["orbits"])):
        formula = union_formula(compiled, mask)
        yield {"mask": str(mask), "formula": formula, "text": formula_text(formula),
               "tuple_ids": [row["id"] for row in compiled["legal_tuples"] if mask & (1 << int(row["orbit"][1:]))]}


def forced_report(compiled: dict, retained: list[dict]) -> dict:
    active = sorted({int(row["orbit"][1:]) for row in retained})
    live_mask = sum(1 << index for index in active)
    k = len(compiled["orbits"])
    count = 1 << (k-len(active))
    return {"compatible_count": len(retained), "incompatible": not bool(retained),
            "vacuous_consequence": not bool(retained), "live_orbits": [f"o{i}" for i in active], "live_mask": str(live_mask),
            "basis": [{"orbit": orbit["id"], "forced_true": all(row["orbit"] == orbit["id"] for row in retained),
                       "forced_false": all(row["orbit"] != orbit["id"] for row in retained)} for orbit in compiled["orbits"]],
            "all_generated_predicates": {"encoding": "Every integer mask in [0, 2^orbit_count) denotes the disjunction of its selected full-diagram orbit formulas.",
                "orbit_count": k, "total": str(1 << k),
                "forced_true": {"mask_condition": "(mask & live_mask) == live_mask", "count": str(count)},
                "forced_false": {"mask_condition": "(mask & live_mask) == 0", "count": str(count)},
                "both_true_and_false": {"count": str((1 << k) if not retained else 0)},
                "undetermined": {"count": str(0 if not retained else (1 << k)-2*count)}}}


class AssertionSession:
    """C is the exact compatible family, including the empty family."""
    def __init__(self, compiled: dict):
        self.compiled = copy.deepcopy(compiled)
        self.model = NativeModel(compiled["source"])
        self.retained = copy.deepcopy(compiled["legal_tuples"])
        self.assertions: list[dict] = []
        self.revision = 0
        self.events: list[dict] = []
        self.pending: dict | None = None

    def state(self) -> dict:
        return copy.deepcopy({"revision": self.revision, "C": self.retained, "assertions": self.assertions,
                              "forced": forced_report(self.compiled, self.retained), "preview": self.pending})

    def _event(self, value: dict) -> dict:
        result = {"event_index": len(self.events), "source": copy.deepcopy(self.model.source), **copy.deepcopy(value)}
        self.events.append(result)
        return copy.deepcopy(result)

    def _candidate(self, input_formula: str | dict) -> dict:
        ast = self.model.parse(input_formula)
        return {"input": copy.deepcopy(input_formula), "ast": ast, "text": formula_text(ast)}

    def _evaluate_candidate(self, candidate: dict) -> dict:
        truth = [{"tuple": copy.deepcopy(row), "truth": bool(self.model._evaluate(candidate["ast"], dict(zip(self.model.variables, row["values"]))))} for row in self.compiled["legal_tuples"]]
        true_ids = {row["tuple"]["id"] for row in truth if row["truth"]}
        after = [copy.deepcopy(row) for row in self.retained if row["id"] in true_ids]
        evidence = None
        if not after:
            evidence = {"kind": "exhaustive-finite-incompatibility", "claim": "No legal native tuple satisfies every retained assertion together with the candidate.",
                        "legal_tuple_count": len(self.compiled["legal_tuples"]), "rows": [
                            {"tuple": copy.deepcopy(row["tuple"]),
                             "retained_assertion_truths": [bool(self.model._evaluate(assertion["ast"], dict(zip(self.model.variables, row["tuple"]["values"])))) for assertion in self.assertions],
                             "candidate_truth": row["truth"], "compatible_before": row["tuple"]["id"] in {r["id"] for r in self.retained},
                             "compatible_after": False} for row in truth]}
        return {"candidate": candidate, "before": copy.deepcopy(self.retained), "after": after, "truth_evaluation": truth,
                "forced_before": forced_report(self.compiled, self.retained), "forced_after": forced_report(self.compiled, after), "incompatibility_witness": evidence,
                "candidate_consequence_before": {"forced_true": all(row["truth"] for row in truth if row["tuple"]["id"] in {r["id"] for r in self.retained}),
                                                 "forced_false": all(not row["truth"] for row in truth if row["tuple"]["id"] in {r["id"] for r in self.retained})}}

    def preview(self, input_formula: str | dict, expected_revision: int | None = None) -> dict:
        require(expected_revision is None or type(expected_revision) is int and 0 <= expected_revision <= 9007199254740991,
                "expected_revision must be null or a nonnegative safe integer")
        if expected_revision is not None and expected_revision != self.revision:
            return self._event({"kind": "refused", "reason": "stale-revision", "action": "preview", "input": input_formula,
                                "expected_revision": expected_revision, "revision": self.revision, "before": self.retained, "after": self.retained, "ok": False})
        evaluation = self._evaluate_candidate(self._candidate(input_formula))
        self.pending = {"preview_event_index": len(self.events), "revision": self.revision, **evaluation}
        return self._event({"kind": "preview", "ok": True, "expected_revision": expected_revision, "revision": self.revision,
                            "asserted_before": self.assertions, **evaluation})

    def commit(self, expected_revision: int | None = None) -> dict:
        require(expected_revision is None or type(expected_revision) is int and 0 <= expected_revision <= 9007199254740991,
                "expected_revision must be null or a nonnegative safe integer")
        if expected_revision is not None and expected_revision != self.revision:
            return self._event({"kind": "refused", "reason": "stale-revision", "action": "commit", "expected_revision": expected_revision,
                                "revision": self.revision, "before": self.retained, "after": self.retained, "ok": False})
        if self.pending is None:
            return self._event({"kind": "refused", "reason": "no-preview", "action": "commit", "expected_revision": expected_revision,
                                "revision": self.revision, "before": self.retained, "after": self.retained, "ok": False})
        require(type(self.pending["revision"]) is int and self.pending["revision"] == self.revision and exact_json_equal(self.pending["before"], self.retained), "The preview is not bound to the actual current family")
        evaluation = self._evaluate_candidate(self.pending["candidate"])
        require(exact_json_equal(evaluation, {k: v for k, v in self.pending.items() if k not in {"preview_event_index", "revision"}}), "Candidate truth changed between preview and commit")
        before_assertions, previous_revision, preview_event = copy.deepcopy(self.assertions), self.revision, self.pending["preview_event_index"]
        self.assertions.append(copy.deepcopy(self.pending["candidate"]))
        self.retained = copy.deepcopy(evaluation["after"])
        self.revision += 1
        self.pending = None
        return self._event({"kind": "commit", "ok": True, "expected_revision": expected_revision, "revision_before": previous_revision,
                            "revision_after": self.revision, "preview_event_index": preview_event, "asserted_before": before_assertions,
                            "asserted_after": self.assertions, **evaluation})

    def cancel(self) -> dict:
        previous = self.pending["preview_event_index"] if self.pending else None
        self.pending = None
        return self._event({"kind": "cancel-preview", "revision": self.revision, "cancelled_preview_event_index": previous,
                            "before": self.retained, "after": self.retained, "ok": True})

    def export(self) -> dict:
        return {"format": VERSION + "-witness", "source": copy.deepcopy(self.model.source), "source_sha256": digest(self.model.source),
                "compiled": copy.deepcopy(self.compiled), "initial_C": copy.deepcopy(self.compiled["legal_tuples"]),
                "events": copy.deepcopy(self.events), "current": self.state()}


def replay_witness(witness: dict, verify_orbit_formulas: bool = False) -> dict:
    require(witness.get("format") == VERSION + "-witness", "Unsupported witness format")
    compiled = compile_native(witness["source"])
    require(witness["source_sha256"] == digest(compiled["source"]), "Witness source digest differs from its actual source")
    require(exact_json_equal(compiled, witness["compiled"]), "Compiled witness data is not derived from the native source")
    require(exact_json_equal(witness["initial_C"], compiled["legal_tuples"]), "Initial family discards or invents a legal tuple")
    session = AssertionSession(compiled)
    for index, event in enumerate(witness["events"]):
        require(exact_json_equal(event.get("source"), compiled["source"]), f"Event {index} changes the native source")
        if event["kind"] == "preview":
            actual = session.preview(event["candidate"]["input"], event["expected_revision"])
        elif event["kind"] == "commit":
            actual = session.commit(event["expected_revision"])
        elif event["kind"] == "cancel-preview":
            actual = session.cancel()
        elif event["kind"] == "refused" and event["action"] == "preview":
            actual = session.preview(event["input"], event["expected_revision"])
        elif event["kind"] == "refused" and event["action"] == "commit":
            actual = session.commit(event["expected_revision"])
        else:
            raise NativeError(f"Unknown witness event at {index}")
        require(exact_json_equal(actual, event), f"Witness event {index} differs from exact replay")
    require(exact_json_equal(session.state(), witness["current"]), "Exported final state differs from native replay")
    verification = verify_compiled(compiled, exhaustive_unions=False) if verify_orbit_formulas else None
    return {"status": "PASS", "source_sha256": digest(compiled["source"]), "events": len(session.events), "commits": session.revision,
            "compatible_count": len(session.retained), "incompatible": not bool(session.retained), "verification": verification}


def verify_compiled(compiled: dict, exhaustive_unions: bool = True) -> dict:
    model = NativeModel(compiled["source"])
    require(exact_json_equal(compile_native(compiled["source"]), compiled), "Compilation is not a deterministic derivation of the native source")
    rows = compiled["legal_tuples"]
    for orbit in compiled["orbits"]:
        require(model.parse(orbit["text"]) == orbit["formula"], f"Orbit {orbit['id']} readable syntax does not round-trip")
        truth_ids = [row["id"] for row in rows if model._evaluate(orbit["formula"], dict(zip(model.variables, row["values"]))) ]
        require(truth_ids == orbit["tuple_ids"], f"Full native diagram does not define orbit {orbit['id']}")
    union_count = 0
    if exhaustive_unions:
        # Basis truth was evaluated above. Boolean disjunction now proves every
        # union truth vector exactly, without reevaluating identical diagrams.
        for predicate in all_native_tests(compiled):
            expected = set(predicate["tuple_ids"])
            union_ids = {row for orbit in compiled["orbits"] if int(predicate["mask"]) & (1 << orbit["index"]) for row in orbit["tuple_ids"]}
            require(expected == union_ids, "Generated union omitted or invented a tuple")
            union_count += 1
    return {"status": "PASS", "domain_size": len(model.domain), "legal_tuple_count": len(rows),
            "automorphism_count": len(compiled["automorphisms"]), "orbit_count": len(compiled["orbits"]),
            "orbit_formulas_evaluated_on_every_legal_tuple": True, "distinct_definable_truth_sets": str(1 << len(compiled["orbits"])),
            "unions_checked": union_count, "union_check": "exhaustive Boolean disjunction of exactly evaluated orbit truth vectors" if exhaustive_unions else "not requested"}


def render_html(compiled: dict) -> str:
    directory = Path(__file__).resolve().parent
    template = (directory / "native-figure-template.html").read_text(encoding="utf-8")
    runtime = (directory / "native-runtime.js").read_text(encoding="utf-8")
    # Parse JSON rather than embedding an object literal: a genuine relation
    # named __proto__ must remain an own key, not set a JavaScript prototype.
    payload = json.dumps(json.dumps(compiled, ensure_ascii=False, separators=(",", ":")), ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    require("@@NATIVE_RUNTIME@@" in template, "Figure template has no runtime insertion point")
    return template.replace("@@NATIVE_RUNTIME@@", "const COMPILED = JSON.parse(" + payload + ");\n" + runtime)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="Derive native tests and write an offline figure")
    build.add_argument("source", type=Path); build.add_argument("--html", type=Path, required=True); build.add_argument("--compiled", type=Path, required=True)
    verify = sub.add_parser("verify", help="Verify full-diagram orbit formulas and all native truth sets")
    verify.add_argument("compiled", type=Path); verify.add_argument("--skip-unions", action="store_true")
    evaluate = sub.add_parser("evaluate", help="Evaluate a newly supplied native formula on all legal tuples")
    evaluate.add_argument("source", type=Path); evaluate.add_argument("formula")
    replay = sub.add_parser("replay", help="Rederive the source and replay every exported act")
    replay.add_argument("witness", type=Path); replay.add_argument("--verify-orbits", action="store_true")
    args = parser.parse_args()
    def read(path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8"))
    if args.command == "build":
        compiled = compile_native(read(args.source))
        args.compiled.write_text(json.dumps(compiled, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        args.html.write_text(render_html(compiled), encoding="utf-8")
        result = {"status": "BUILT", "source_sha256": compiled["source_sha256"], "legal_tuples": len(compiled["legal_tuples"]), "automorphisms": len(compiled["automorphisms"]), "orbits": len(compiled["orbits"]), "html": str(args.html)}
    elif args.command == "verify":
        result = verify_compiled(read(args.compiled), exhaustive_unions=not args.skip_unions)
    elif args.command == "evaluate":
        session = AssertionSession(compile_native(read(args.source)))
        result = session.preview(args.formula)
    else:
        result = replay_witness(read(args.witness), args.verify_orbits)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
