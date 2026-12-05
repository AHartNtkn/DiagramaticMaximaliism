#!/usr/bin/env python3
"""Formula-driven observation synthesis for finite extension-type sources.

The input supplies a native source, variables, a first-order question, prior
facts, and an access contract.  It does not supply inspection predicates.

Formula JSON: true/false; {"eq":[s,t]}, {"neq":[s,t]}, {"leq":[s,t]},
{"not":F}, {"and":[F,...]}, {"or":[F,...]}, {"implies":[F,G]},
{"exists":["x",F]}, or {"forall":["x",F]}.
Terms use variable/constant strings and lists [operation, argument, ...].
Power-set operations are meet, join, zero, one, and semantic complement.
The access programs below require no native complement operation.

Top-level JSON: {"source":{"kind":"powerset"}, "variables":[...],
"question":F, "prior":true, "access":{"kind":"named"}}.
The vector source additionally supplies p and uses vector_adapter.py.

All procedures are exact and finite where claimed; there is no hidden cutoff.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
import json
from typing import Any, Iterable


Formula = tuple[Any, ...]
Term = Any


def _fold_term(operation: str, terms: list[Any], identity: str) -> Any:
    if not terms:
        return identity
    answer = terms[0]
    for term in terms[1:]:
        answer = [operation, answer, term]
    return answer


def parse_formula(raw: Any, variables: list[str] | tuple[str, ...] = ()) -> Formula:
    """Normalize connectives and alpha-rename bound variables, including shadowing."""
    constants = {"zero", "one", "0", "1"}
    if (not isinstance(variables, (list, tuple)) or any(not isinstance(name, str) for name in variables)
            or len(set(variables)) != len(variables) or set(variables) & constants):
        raise ValueError("Free variables must be distinct declared names, different from native constants")
    declared = set(variables)
    reserved = set(variables)
    counter = 0

    def term(value: Any, environment: dict[str, str]) -> Term:
        if isinstance(value, str):
            if value in environment:
                return environment[value]
            if value in constants:
                return "zero" if value == "0" else "one" if value == "1" else value
            if value in declared:
                return value
            raise ValueError(f"Undeclared free native variable {value!r}")
        if isinstance(value, int) and not isinstance(value, bool):
            if value == 0:
                return "zero"
            if value == 1:
                return "one"
            raise ValueError("A scalar integer must occur as the coefficient of scale")
        if not isinstance(value, (list, tuple)) or not value or not isinstance(value[0], str):
            raise ValueError(f"Invalid native term {value!r}")
        if value[0] == "scale":
            if len(value) != 3 or not isinstance(value[1], int) or isinstance(value[1], bool):
                raise ValueError("scale has the form ['scale', integer, term]")
            return ("scale", value[1], term(value[2], environment))
        if value[0] in constants:
            if len(value) != 1:
                raise ValueError(f"Native constant {value[0]!r} takes no arguments")
            return "zero" if value[0] in ("zero", "0") else "one"
        arities = {"meet": 2, "join": 2, "complement": 1, "compl": 1,
                   "difference": 2, "diff": 2, "add": 2, "sub": 2, "neg": 1}
        if value[0] not in arities:
            raise ValueError(f"Unsupported native operation {value[0]!r}")
        if len(value) != arities[value[0]] + 1:
            raise ValueError(f"Native operation {value[0]!r} has arity {arities[value[0]]}")
        return (value[0], *(term(argument, environment) for argument in value[1:]))

    def formula(value: Any, environment: dict[str, str]) -> Formula:
        nonlocal counter
        if isinstance(value, bool):
            return ("true",) if value else ("false",)
        if not isinstance(value, dict) or len(value) != 1:
            raise ValueError(f"Invalid formula {value!r}")
        name, arguments = next(iter(value.items()))
        if name in ("eq", "neq", "leq"):
            if not isinstance(arguments, (list, tuple)) or len(arguments) != 2:
                raise ValueError(f"{name} requires two terms")
            left, right = (term(argument, environment) for argument in arguments)
            result = ("eq", ("meet", left, right), left) if name == "leq" else ("eq", left, right)
            return ("not", result) if name == "neq" else result
        if name == "not":
            return ("not", formula(arguments, environment))
        if name in ("and", "or"):
            if not isinstance(arguments, (list, tuple)):
                raise ValueError(f"{name} requires a list of formulas")
            return (name, tuple(formula(argument, environment) for argument in arguments))
        if name == "implies":
            if not isinstance(arguments, (list, tuple)) or len(arguments) != 2:
                raise ValueError("implies requires two formulas")
            return ("or", (("not", formula(arguments[0], environment)), formula(arguments[1], environment)))
        if name in ("exists", "forall"):
            if not isinstance(arguments, (list, tuple)) or len(arguments) != 2 or not isinstance(arguments[0], str):
                raise ValueError(f"{name} has the form ['variable', formula]")
            original = arguments[0]
            if original in constants:
                raise ValueError("A bound variable cannot reuse a native constant name")
            fresh = f"@bound_{counter}"
            counter += 1
            while fresh in reserved:
                fresh = f"@bound_{counter}"
                counter += 1
            reserved.add(fresh)
            extended = dict(environment)
            extended[original] = fresh
            return (name, fresh, formula(arguments[1], extended))
        raise ValueError(f"Unsupported formula constructor {name!r}")

    return formula(raw, {})


def validate_formula_terms(adapter, names: tuple[str, ...], formula: Formula) -> None:
    """Validate all native terms, including atoms in Boolean dead branches."""
    kind = formula[0]
    if kind in ("true", "false"):
        return
    if kind == "eq":
        adapter.validate_term(names, formula[1])
        adapter.validate_term(names, formula[2])
        return
    if kind == "not":
        validate_formula_terms(adapter, names, formula[1])
        return
    if kind in ("and", "or"):
        for child in formula[1]:
            validate_formula_terms(adapter, names, child)
        return
    if kind in ("exists", "forall"):
        validate_formula_terms(adapter, (*names, formula[1]), formula[2])
        return
    raise ValueError(f"Unsupported normalized formula constructor {kind!r}")


def term_json(term: Term) -> Any:
    return [term_json(argument) for argument in term] if isinstance(term, tuple) else term


def formula_json(formula: Formula) -> Any:
    kind = formula[0]
    if kind in ("true", "false"):
        return kind == "true"
    if kind == "eq":
        return {"eq": [term_json(formula[1]), term_json(formula[2])]}
    if kind == "not":
        return {"not": formula_json(formula[1])}
    if kind in ("and", "or"):
        return {kind: [formula_json(child) for child in formula[1]]}
    return {kind: [formula[1], formula_json(formula[2])]}


@lru_cache(maxsize=None)
def quantifier_rank(formula: Formula) -> int:
    kind = formula[0]
    if kind in ("true", "false", "eq"):
        return 0
    if kind == "not":
        return quantifier_rank(formula[1])
    if kind in ("and", "or"):
        return max((quantifier_rank(child) for child in formula[1]), default=0)
    return 1 + quantifier_rank(formula[2])


def evidence_shape(formula: Formula, value: bool) -> dict[str, Any]:
    """Derive certificate obligations from logic, without recognizing a task name."""
    kind = formula[0]
    if kind in ("true", "false"):
        return {"rule": "logical_constant", "obtainable": value == (kind == "true")}
    if kind == "eq":
        return {"rule": "native_equality" if value else "native_disequality",
                "left": term_json(formula[1]), "right": term_json(formula[2])}
    if kind == "not":
        return evidence_shape(formula[1], not value)
    if kind in ("and", "or"):
        require_all = (kind == "and") == value
        return {"rule": "all" if require_all else "choose_one",
                "children": [evidence_shape(child, value) for child in formula[1]]}
    needs_value = (kind == "exists") == value
    return {"rule": "native_witness" if needs_value else "ambient_exhaustion",
            "variable": formula[1],
            "scope": "whole native model",
            "body": evidence_shape(formula[2], value)}


@dataclass(frozen=True)
class PowersetType:
    k: int
    q: int
    counts: tuple[int, ...]


class PowersetAdapter:
    """Exact extension types for full power-set algebras, finite or infinite.

    With no cardinality restriction, a rank-q type truncates each Boolean-cell
    cardinality at 2**q.  Every such type has a finite native realization.
    If source.universe_size=N, exact cell counts summing to N are retained.
    Retaining them is necessary for complete finite-evidence analysis when
    the known global size turns lower bounds into upper bounds elsewhere.
    """
    def __init__(self, source: dict[str, Any]):
        unknown = set(source) - {"kind", "universe_size"}
        if unknown:
            raise ValueError("Unsupported power-set class restrictions: " + ", ".join(sorted(unknown)))
        self.source = source
        self.universe_size = source.get("universe_size")
        if self.universe_size is not None:
            if not isinstance(self.universe_size, int) or isinstance(self.universe_size, bool) or self.universe_size < 0:
                raise ValueError("source.universe_size must be a nonnegative integer")

    def cap(self, q: int) -> int:
        return 2**q if self.universe_size is None else self.universe_size + 1

    def types(self, k: int, q: int) -> Iterable[PowersetType]:
        width = 1 << k
        if self.universe_size is None:
            for counts in product(range(self.cap(q) + 1), repeat=width):
                yield PowersetType(k, q, counts)
        else:
            def compositions(total: int, slots: int, prefix: tuple[int, ...]):
                if slots == 1:
                    yield prefix + (total,)
                    return
                for first in range(total + 1):
                    yield from compositions(total - first, slots - 1, prefix + (first,))
            for counts in compositions(self.universe_size, width, ()):
                yield PowersetType(k, q, counts)

    def reduce(self, tp: PowersetType, q: int) -> PowersetType:
        if q < 0 or q > tp.q:
            raise ValueError("A type can only be reduced to a smaller nonnegative rank")
        cap = self.cap(q)
        return PowersetType(tp.k, q, tuple(min(count, cap) for count in tp.counts))

    def extend(self, tp: PowersetType) -> Iterable[PowersetType]:
        if tp.q < 1:
            raise ValueError("A rank-zero type has no requested quantifier extension")
        child_cap = self.cap(tp.q - 1)
        choices = []
        for count in tp.counts:
            if self.universe_size is not None:
                choices.append([(i, count - i) for i in range(count + 1)])
                continue
            local = []
            for left, right in product(range(child_cap + 1), repeat=2):
                if count == 2 * child_cap:
                    allowed = left == child_cap or right == child_cap
                elif left < child_cap and right < child_cap:
                    allowed = left + right == count
                elif left == child_cap and right == child_cap:
                    allowed = False
                else:
                    allowed = count >= left + right
                if allowed:
                    local.append((left, right))
            choices.append(local)
        width = 1 << tp.k
        for split in product(*choices):
            counts = tuple(pair[0] for pair in split) + tuple(pair[1] for pair in split)
            assert len(counts) == 2 * width
            yield PowersetType(tp.k + 1, tp.q - 1, counts)

    @staticmethod
    @lru_cache(maxsize=None)
    def _term_mask(names: tuple[str, ...], term: Term) -> int:
        width = 1 << len(names)
        full = (1 << width) - 1
        if isinstance(term, str):
            if term in ("zero", "0"):
                return 0
            if term in ("one", "1"):
                return full
            if term not in names:
                raise ValueError(f"Unknown native set variable {term!r}")
            position = names.index(term)
            return sum(1 << cell for cell in range(width) if cell & (1 << position))
        operation, arguments = term[0], term[1:]
        values = [PowersetAdapter._term_mask(names, argument) for argument in arguments]
        if operation in ("meet", "join") and len(values) == 2:
            return values[0] & values[1] if operation == "meet" else values[0] | values[1]
        if operation in ("complement", "compl") and len(values) == 1:
            return full ^ values[0]
        if operation in ("difference", "diff") and len(values) == 2:
            return values[0] & (full ^ values[1])
        raise ValueError(f"Unsupported native power-set term {term!r}")

    def atom(self, tp: PowersetType, names: tuple[str, ...], left: Term, right: Term) -> bool:
        def freeze(term):
            return tuple(freeze(item) for item in term) if isinstance(term, (list, tuple)) else term
        occupied = sum(1 << cell for cell, count in enumerate(tp.counts) if count)
        return occupied & (self._term_mask(tuple(names), freeze(left)) ^ self._term_mask(tuple(names), freeze(right))) == 0

    def validate_term(self, names: tuple[str, ...], term: Term) -> None:
        def freeze(value):
            return tuple(freeze(item) for item in value) if isinstance(value, (list, tuple)) else value
        self._term_mask(tuple(names), freeze(term))

    def named_key(self, tp: PowersetType):
        return tuple(bool(count) for count in tp.counts)

    def type_json(self, tp: PowersetType) -> dict[str, Any]:
        return {"kind": "powerset_type", "variables": tp.k, "rank": tp.q,
                "counts": list(tp.counts), "cap": self.cap(tp.q),
                "counts_are_exact": self.universe_size is not None,
                "saturation_meaning": None if self.universe_size is not None else "cap means at least cap"}

    def native(self, tp: PowersetType, names: list[str] | tuple[str, ...]) -> dict[str, Any]:
        values = {name: 0 for name in names}
        next_point = 0
        for cell, count in enumerate(tp.counts):
            for point in range(next_point, next_point + count):
                for index, name in enumerate(names):
                    if cell & (1 << index):
                        values[name] |= 1 << point
            next_point += count
        return make_powerset_native(next_point, values)

    def features(self, k: int, q: int, names: list[str] | tuple[str, ...]) -> list[dict[str, Any]]:
        answer = []
        for cell in range(1 << k):
            positive = [name for i, name in enumerate(names) if cell & (1 << i)]
            negative = [name for i, name in enumerate(names) if not cell & (1 << i)]
            P = _fold_term("meet", positive, "one")
            N = _fold_term("join", negative, "zero")
            lower = ["meet", P, N]
            cell_name = " ∩ ".join([*positive, *("¬" + name for name in negative)]) or "U"
            for threshold in range(1, self.cap(q) + 1):
                bound = []
                for i in range(1, threshold):
                    fresh = f"@cell_{cell}_{threshold}_{i}"
                    while fresh in names or fresh in bound:
                        fresh = "_" + fresh
                    bound.append(fresh)
                sequence = [lower, *bound, P]
                conditions = []
                for left, right in zip(sequence, sequence[1:]):
                    conditions.extend([{"leq": [left, right]}, {"neq": [left, right]}])
                native_formula: Any = {"neq": [lower, P]} if threshold == 1 else {"and": conditions}
                for variable in reversed(bound):
                    native_formula = {"exists": [variable, native_formula]}
                answer.append({
                    "id": f"cell:{cell}:ge:{threshold}",
                    "label": f"|{cell_name}| ≥ {threshold}",
                    "kind": "cell_count_ge",
                    "required_access": "named" if threshold == 1 else "ambient_point_count",
                    "data": {"cell": cell, "threshold": threshold, "names": list(names),
                             "positive": positive, "negative": negative, "P": P, "N": N,
                             "lower": lower, "upper": P},
                    "native_formula": native_formula,
                    "positive_witness": {"kind": "strict_native_chain", "steps": threshold,
                                         "lower": lower, "upper": P},
                    "alternative_positive_witness": {"kind": "distinct_native_points", "count": threshold},
                    "alternative_negative_witness": {"kind": "native_singleton_cover", "strictly_fewer_than": threshold,
                                                       "cover_equation": "P ≤ N ∨ union(singleton(points))"},
                    "truth": lambda tp, c=cell, j=threshold: tp.counts[c] >= j,
                })
        return answer


def make_adapter(source: dict[str, Any]):
    if source.get("kind") == "powerset":
        return PowersetAdapter(source)
    if source.get("kind") == "vector":
        from vector_adapter import VectorAdapter
        return VectorAdapter(source)
    raise ValueError("source.kind must be powerset or vector")


def type_evaluator(adapter):
    @lru_cache(maxsize=None)
    def evaluate(tp, names: tuple[str, ...], formula: Formula) -> bool:
        rank = quantifier_rank(formula)
        if tp.q > rank:
            return evaluate(adapter.reduce(tp, rank), names, formula)
        kind = formula[0]
        if kind in ("true", "false"):
            return kind == "true"
        if kind == "eq":
            return adapter.atom(tp, names, formula[1], formula[2])
        if kind == "not":
            return not evaluate(tp, names, formula[1])
        if kind == "and":
            return all(evaluate(tp, names, child) for child in formula[1])
        if kind == "or":
            return any(evaluate(tp, names, child) for child in formula[1])
        extended_names = (*names, formula[1])
        if kind == "exists":
            return any(evaluate(child, extended_names, formula[2]) for child in adapter.extend(tp))
        return all(evaluate(child, extended_names, formula[2]) for child in adapter.extend(tp))
    return evaluate


def _bits(mask: int) -> tuple[int, ...]:
    return tuple(i for i in range(mask.bit_length()) if mask & (1 << i))


def _minimal_masks(values: Iterable[int]) -> tuple[int, ...]:
    result = []
    for value in sorted(set(values), key=lambda x: (x.bit_count(), _bits(x))):
        if not any(previous & value == previous for previous in result):
            result.append(value)
    return tuple(result)


def minimum_hitting_set(edges: Iterable[int]) -> int | None:
    edges = _minimal_masks(edges)
    if 0 in edges:
        return None

    @lru_cache(maxsize=None)
    def solve(remaining: tuple[int, ...]) -> int:
        if not remaining:
            return 0
        options = []
        for i in _bits(remaining[0]):
            bit = 1 << i
            tail = _minimal_masks(edge for edge in remaining if not edge & bit)
            options.append(bit | solve(tail))
        return min(options, key=lambda x: (x.bit_count(), _bits(x)))
    return solve(edges)


def all_minimal_hitting_sets(edges: Iterable[int]) -> list[int]:
    edges = _minimal_masks(edges)
    if 0 in edges:
        return []
    solutions = (0,)
    for edge in edges:
        extensions = []
        for solution in solutions:
            if solution & edge:
                extensions.append(solution)
            else:
                extensions.extend(solution | (1 << i) for i in _bits(edge))
        solutions = _minimal_masks(extensions)
    return list(solutions)


def _feature_selection(profiles: list[int], answers: list[bool], permitted: int,
                       already_known: int = 0) -> dict[str, Any]:
    edges = []
    for i, left in enumerate(profiles):
        for j in range(i):
            if answers[i] == answers[j] or (left ^ profiles[j]) & already_known:
                continue
            edges.append((left ^ profiles[j]) & permitted)
    selected = minimum_hitting_set(edges)
    return {"possible": selected is not None,
            "indices": list(_bits(selected)) if selected is not None else [],
            "minimum_count": selected.bit_count() if selected is not None else None}


def _certificate_guards(profiles: list[int], answers: list[bool], total: int,
                        positive_only: int, desired: bool, features: list[dict[str, Any]]) -> dict[str, Any]:
    clauses: set[tuple[tuple[int, bool], ...]] = set()
    certifiable = []
    obstructions = []
    for i, profile in enumerate(profiles):
        if answers[i] != desired:
            continue
        obtainable = total | (positive_only & profile)
        edges = []
        blocked_by = None
        for j, other in enumerate(profiles):
            if answers[j] == desired:
                continue
            difference = (profile ^ other) & obtainable
            edges.append(difference)
            if difference == 0 and blocked_by is None:
                blocked_by = j
        if blocked_by is not None:
            obstructions.append({"uncertifiable_type": i, "opposite_compatible_type": blocked_by})
            continue
        certifiable.append(i)
        for selected in all_minimal_hitting_sets(edges):
            clauses.add(tuple((index, bool(profile & (1 << index))) for index in _bits(selected)))
    kept = []
    for clause in sorted(clauses, key=lambda x: (len(x), x)):
        if not any(set(previous).issubset(clause) for previous in kept):
            kept.append(clause)
    count_desired = sum(answer == desired for answer in answers)
    return {
        "desired_answer": desired,
        "all_inclusion_minimal_nonvacuous_guards": True,
        "clauses": [[{"feature": features[i]["id"], "value": value} for i, value in clause] for clause in kept],
        "certifiable_types": certifiable,
        "complete_for_this_polarity": len(certifiable) == count_desired,
        "obstructions": obstructions,
    }


def access_polarities(features: list[dict[str, Any]], kind: str) -> tuple[int, int]:
    aliases = {"set_complete": "complete_elements", "point_singleton": "points_singletons_eq",
               "point_singleton_eq": "points_singletons_eq", "coordinate_basis": "coordinates"}
    kind = aliases.get(kind, kind)
    if kind not in {"named", "set_stream", "complete_elements", "points_singletons_eq", "coordinates"}:
        raise ValueError(f"Unknown access contract {kind!r}")
    total = positive = 0
    for index, feature in enumerate(features):
        required = feature["required_access"]
        if (required == "named" or kind == "complete_elements"
                or kind == "points_singletons_eq" and required == "ambient_point_count"
                or kind == "coordinates" and required == "coordinates"):
            total |= 1 << index
        elif kind == "set_stream":
            positive |= 1 << index
    return total, positive


def compile_spec(spec: dict[str, Any]) -> dict[str, Any]:
    source = spec.get("source", {})
    variables = spec.get("variables", spec.get("vars"))
    if not isinstance(variables, list) or any(not isinstance(name, str) for name in variables):
        raise ValueError("variables must be a list of distinct names")
    if len(set(variables)) != len(variables) or set(variables) & {"zero", "one", "0", "1"}:
        raise ValueError("Variable names must be distinct and different from native constants")
    raw_question = spec.get("question", spec.get("formula"))
    if raw_question is None:
        raise ValueError("A native first-order question is required")
    raw_prior = spec.get("prior", True)
    question, prior = parse_formula(raw_question, variables), parse_formula(raw_prior, variables)
    rank = max(quantifier_rank(question), quantifier_rank(prior))
    adapter = make_adapter(source)
    names = tuple(variables)
    validate_formula_terms(adapter, names, question)
    validate_formula_terms(adapter, names, prior)
    evaluate = type_evaluator(adapter)
    native_types = []
    examined = 0
    for tp in adapter.types(len(variables), rank):
        examined += 1
        if evaluate(tp, names, prior):
            native_types.append(tp)
    features = adapter.features(len(variables), rank, names)
    serial_features = [{key: value for key, value in feature.items() if key != "truth"} for feature in features]
    answers = [evaluate(tp, names, question) for tp in native_types]
    profiles = [sum(1 << i for i, feature in enumerate(features) if feature["truth"](tp)) for tp in native_types]
    access = spec.get("access", {"kind": "named"})
    access = {"kind": access} if isinstance(access, str) else access
    if not isinstance(access, dict) or set(access) - {"kind"}:
        raise ValueError("The implemented access contracts are specified by their documented kind only")
    kind = access.get("kind", "named")
    total, positive = access_polarities(features, kind)
    all_features = (1 << len(features)) - 1
    named = sum(1 << i for i, feature in enumerate(features) if feature["required_access"] == "named")
    result: dict[str, Any] = {
        "source": source, "variables": variables, "question": raw_question, "prior": raw_prior,
        "normalized_question": formula_json(question), "access": access,
        "statistics": {"question_rank": quantifier_rank(question), "prior_rank": quantifier_rank(prior),
                       "type_rank": rank, "source_types_examined": examined,
                       "legal_types": len(native_types), "derived_features": len(features)},
        "consistent": bool(native_types), "derived_features": serial_features,
        "logical_evidence_shapes": {"true": evidence_shape(question, True), "false": evidence_shape(question, False)},
        "types": [],
    }
    if not native_types:
        result["status"] = "inconsistent_prior"
        return result
    for index, tp in enumerate(native_types):
        result["types"].append({"id": index, "type": adapter.type_json(tp), "answer": answers[index],
                                 "feature_values": {feature["id"]: bool(profile & (1 << i))
                                                    for i, feature in enumerate(features)
                                                    for profile in [profiles[index]]},
                                 "native": adapter.native(tp, names)})
    selections = {
        "minimum_sufficient_features": _feature_selection(profiles, answers, all_features),
        "minimum_additions_after_all_named_comparisons": _feature_selection(profiles, answers, all_features ^ named, named),
        "minimum_sufficient_total_access_features": _feature_selection(profiles, answers, total),
    }
    for selection in selections.values():
        selection["features"] = [features[i]["id"] for i in selection.pop("indices")]
    result.update(selections)
    result["status"] = "forced_true" if all(answers) else "forced_false" if not any(answers) else "conditional"
    guards_true = _certificate_guards(profiles, answers, total, positive, True, features)
    guards_false = _certificate_guards(profiles, answers, total, positive, False, features)
    result["access_analysis"] = {
        "total_features": [feature["id"] for i, feature in enumerate(features) if total & (1 << i)],
        "positive_witness_only_features": [feature["id"] for i, feature in enumerate(features) if positive & (1 << i)],
        "true_certificates": guards_true, "false_certificates": guards_false,
        "decision_by_finite_certificates": guards_true["complete_for_this_polarity"] and guards_false["complete_for_this_polarity"],
        "termination_assumptions": (
            "Fair ambient-element supply; interleave the finitely many generated existential-witness searches. No END is used."
            if positive else "Each declared total primitive or certificate producer terminates under its stated access contract."
        ),
    }
    indistinguishable = []
    for i, tp in enumerate(native_types):
        for j in range(i):
            if answers[i] != answers[j] and adapter.named_key(tp) == adapter.named_key(native_types[j]):
                indistinguishable.append({"left": j, "right": i})
                break
        if indistinguishable:
            break
    result["same_named_term_diagram_counterpair"] = indistinguishable[0] if indistinguishable else None
    result["statistics"].update({"true_types": sum(answers), "false_types": len(answers) - sum(answers)})
    return result


compile_brief = compile_spec


def make_powerset_native(universe_size: int, variables: dict[str, int],
                         point_labels: list[str] | None = None,
                         rendered_points: list[list[Any]] | None = None) -> dict[str, Any]:
    native = {"kind": "powerset", "universe_size": universe_size,
              "carrier": {"kind": "all_bitsets", "universe_size": universe_size},
              "variables": variables,
              "point_labels": point_labels if point_labels is not None else [f"p{i}" for i in range(universe_size)],
              "rendered_points": rendered_points if rendered_points is not None else [[i] for i in range(universe_size)]}
    validate_powerset_native(native)
    return native


def validate_powerset_native(native: dict[str, Any], source: dict[str, Any] | None = None) -> None:
    n = native.get("universe_size")
    if native.get("kind") != "powerset" or not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("A native power set requires a nonnegative coordinate count")
    if native.get("carrier") != {"kind": "all_bitsets", "universe_size": n}:
        raise ValueError("The source must certify all bitsets on the native coordinates, not merely a closed subalgebra")
    variables = native.get("variables")
    if not isinstance(variables, dict) or any(not isinstance(v, int) or isinstance(v, bool) or v < 0 or v >= 1 << n for v in variables.values()):
        raise ValueError("Native set values must be bitsets on the declared coordinates")
    labels = native.get("point_labels", [f"p{i}" for i in range(n)])
    blocks = native.get("rendered_points", [[i] for i in range(n)])
    if len(labels) != n or len(set(labels)) != n or len(blocks) != n:
        raise ValueError("Every native point must have its own label and rendered block")
    flattened = []
    for block in blocks:
        if not isinstance(block, list) or not block:
            raise ValueError("Rendered native-point blocks must be nonempty lists")
        flattened.extend(json.dumps(item, sort_keys=True) for item in block)
    if len(flattened) != len(set(flattened)):
        raise ValueError("Rendered point blocks must be disjoint for the declared union-of-blocks interpretation")
    if source is not None and source.get("universe_size") is not None and source["universe_size"] != n:
        raise ValueError("Native coordinate count violates the intended class cardinality")


def evaluate_powerset_term(native: dict[str, Any], term: Any, environment: dict[str, int] | None = None) -> int:
    values = native["variables"] if environment is None else environment
    full = (1 << native["universe_size"]) - 1
    if isinstance(term, str):
        if term in ("zero", "0"):
            return 0
        if term in ("one", "1"):
            return full
        return values[term]
    operation = term[0]
    arguments = [evaluate_powerset_term(native, child, values) for child in term[1:]]
    if operation == "meet":
        return arguments[0] & arguments[1]
    if operation == "join":
        return arguments[0] | arguments[1]
    if operation in ("complement", "compl"):
        return full ^ arguments[0]
    if operation in ("difference", "diff"):
        return arguments[0] & (full ^ arguments[1])
    raise ValueError(f"Unknown power-set operation {operation!r}")


class _OpaquePowersetAccess:
    """A provider with opaque set handles; no point count is returned by named operations."""
    def __init__(self, native):
        validate_powerset_native(native)
        self.native = native
        self._masks: dict[str, int] = {}
        self._handles: dict[int, str] = {}
        self.inputs = {name: self._register(mask) for name, mask in native["variables"].items()}
        self.trace: list[dict[str, Any]] = []
        self.cost: dict[str, int] = {}
        self._point_cursor = 0
        self._acquired_points: set[int] = set()

    def _register(self, mask: int) -> str:
        if mask not in self._handles:
            handle = f"e{len(self._handles)}"
            self._handles[mask] = handle
            self._masks[handle] = mask
        return self._handles[mask]

    def call(self, name: str, *args):
        self.cost[name] = self.cost.get(name, 0) + 1
        if name == "zero":
            result = self._register(0)
        elif name == "one":
            result = self._register((1 << self.native["universe_size"]) - 1)
        elif name == "meet":
            result = self._register(self._masks[args[0]] & self._masks[args[1]])
        elif name == "join":
            result = self._register(self._masks[args[0]] | self._masks[args[1]])
        elif name == "eq":
            result = self._masks[args[0]] == self._masks[args[1]]
        elif name == "singleton":
            if len(args) != 1 or args[0] not in self._acquired_points:
                raise ValueError("Singleton construction requires an acquired native point")
            result = self._register(1 << args[0])
        elif name == "next_point":
            if args:
                raise ValueError("next_point does not accept a guessed point index")
            n = self.native["universe_size"]
            if not n:
                raise ValueError("No native point exists in this empty source")
            # A concrete fair provider. Its private cursor and native size are
            # not returned to the observation producer and are never an END.
            result = self._point_cursor % n
            self._point_cursor += 1
            self._acquired_points.add(result)
        else:
            raise ValueError(f"Unavailable access primitive {name!r}")
        self.trace.append({"primitive": name, "arguments": list(args), "result": result})
        return result

    def term(self, term):
        if isinstance(term, str):
            return self.inputs[term] if term in self.inputs else self.call(term)
        if term[0] not in ("meet", "join"):
            raise ValueError("This native access contract does not provide complement")
        return self.call(term[0], *(self.term(child) for child in term[1:]))

    def leq(self, left, right):
        return self.call("eq", self.call("meet", left, right), left)


def realize_powerset_feature(feature: dict[str, Any], native: dict[str, Any],
                             access_kind: str = "points_singletons_eq") -> dict[str, Any]:
    r"""Produce a selected observation from native access, without an atom shortcut.

    For C=P\N, an upper certificate is P≤N∨union(singleton(points)).
    This uses only meet, join, 0, 1, equality, a fair point stream, and singleton.
    Point enumeration has no END; the producer never uses such a marker.
    """
    if feature.get("kind") != "cell_count_ge":
        raise ValueError("Expected a derived power-set cardinality feature")
    data = feature["data"]
    threshold = data["threshold"]
    machine = _OpaquePowersetAccess(native)
    P, N = machine.term(data["P"]), machine.term(data["N"])

    def finish(kind, value, points):
        certificate = {"feature": feature["id"], "kind": kind, "value": value,
                       "points": points, "threshold": threshold,
                       "input_handles": machine.inputs, "trace": machine.trace,
                       "native_cost": machine.cost,
                       "visible_point_marks": len(points),
                       "point_semantics": "native coordinate identities, not rendered pixels or labels"}
        verify_powerset_feature_certificate(feature, native, certificate)
        return certificate

    if threshold == 1:
        return finish("named_comparison", not machine.leq(P, N), [])
    if access_kind in ("complete_elements", "set_complete"):
        value, evidence = model_check_powerset(native, feature["native_formula"])
        return {"feature": feature["id"], "kind": "complete_model_check", "value": value,
                "formula": feature["native_formula"], "evidence": evidence,
                "ambient_scope": "all native bitsets", "native_cost": evidence["native_cost"]}
    if access_kind not in ("points_singletons_eq", "point_singleton", "point_singleton_eq"):
        raise ValueError("This feature has no terminating two-sided producer under the requested access contract")
    points: list[int] = []
    seen: set[int] = set()
    singletons = machine.call("zero")
    zero = machine.call("zero")
    while True:
        if len(points) >= threshold:
            return finish("point_lower_bound", True, points)
        if machine.leq(P, machine.call("join", N, singletons)):
            return finish("point_cover", False, points)
        point = machine.call("next_point")
        if point in seen:
            continue
        seen.add(point)
        singleton = machine.call("singleton", point)
        in_P = machine.leq(singleton, P)
        outside_N = machine.call("eq", machine.call("meet", singleton, N), zero)
        if in_P and outside_N:
            points.append(point)
            singletons = machine.call("join", singletons, singleton)


def verify_powerset_feature_certificate(feature: dict[str, Any], native: dict[str, Any],
                                        certificate: dict[str, Any]) -> bool:
    validate_powerset_native(native)
    if certificate.get("feature") != feature["id"]:
        raise AssertionError("Certificate refers to another observation")
    data, kind = feature["data"], certificate["kind"]
    P = evaluate_powerset_term(native, data["P"])
    N = evaluate_powerset_term(native, data["N"])
    threshold = data["threshold"]
    points = certificate.get("points", [])
    assert len(points) == len(set(points))
    assert all(isinstance(point, int) and 0 <= point < native["universe_size"] for point in points)
    assert all(P & (1 << point) and not N & (1 << point) for point in points)
    if kind == "named_comparison":
        assert threshold == 1 and certificate["value"] == (P & N != P)
    elif kind == "point_lower_bound":
        assert certificate["value"] is True and len(points) >= threshold
    elif kind == "point_cover":
        marked = sum(1 << point for point in points)
        assert certificate["value"] is False and len(points) < threshold
        assert P & (N | marked) == P
    elif kind == "complete_model_check":
        value, evidence = model_check_powerset(native, feature["native_formula"])
        assert certificate["value"] == value
        assert certificate["formula"] == feature["native_formula"]
        assert certificate["evidence"] == evidence
        assert certificate["native_cost"] == evidence["native_cost"]
        return True
    elif kind == "native_chain":
        chain = certificate["chain"]
        samples = certificate["sample_prefix"]
        assert all(isinstance(value, int) and not isinstance(value, bool) and
                   0 <= value < 1 << native["universe_size"] for value in samples)
        receipts = certificate["chain_terms"]
        assert len(receipts) == len(chain)

        def acquired_value(receipt):
            if isinstance(receipt, str):
                return evaluate_powerset_term(native, receipt)
            assert isinstance(receipt, (list, tuple)) and receipt
            if receipt[0] == "sample":
                assert len(receipt) == 2 and type(receipt[1]) is int and 0 <= receipt[1] < len(samples)
                return samples[receipt[1]]
            assert receipt[0] in ("meet", "join") and len(receipt) == 3
            left, right = acquired_value(receipt[1]), acquired_value(receipt[2])
            return left & right if receipt[0] == "meet" else left | right

        assert [acquired_value(receipt) for receipt in receipts] == chain
        assert len(chain) == threshold + 1 and chain[0] == P & N and chain[-1] == P
        assert all(x != y and x & y == x for x, y in zip(chain, chain[1:]))
        assert certificate["value"] is True and certificate["used_END"] is False
        return True
    else:
        raise AssertionError(f"Unknown certificate rule {kind!r}")
    # Reconstruct every public native access call; no rendered-point lengths are used.
    values: dict[str, int] = {}
    acquired_points: set[int] = set()
    constructed_points: set[int] = set()
    equality_receipts: list[tuple[int, int, bool]] = []
    for name, handle in certificate.get("input_handles", {}).items():
        value = native["variables"][name]
        assert handle not in values or values[handle] == value
        values[handle] = value
    observed_cost: dict[str, int] = {}
    for step in certificate.get("trace", []):
        operation, args, result = step["primitive"], step["arguments"], step["result"]
        observed_cost[operation] = observed_cost.get(operation, 0) + 1
        if operation == "next_point":
            assert not args and type(result) is int and 0 <= result < native["universe_size"]
            acquired_points.add(result)
            continue
        if operation == "eq":
            assert result == (values[args[0]] == values[args[1]])
            equality_receipts.append((values[args[0]], values[args[1]], bool(result)))
            continue
        if operation == "singleton":
            assert len(args) == 1 and args[0] in acquired_points
            constructed_points.add(args[0])
        expected = (0 if operation == "zero" else (1 << native["universe_size"]) - 1 if operation == "one" else
                    values[args[0]] & values[args[1]] if operation == "meet" else
                    values[args[0]] | values[args[1]] if operation == "join" else
                    1 << args[0] if operation == "singleton" else None)
        assert expected is not None and (result not in values or values[result] == expected)
        values[result] = expected
    assert set(points).issubset(constructed_points)
    if kind == "named_comparison":
        expected = (P & N, P, not certificate["value"])
        assert expected in equality_receipts or (expected[1], expected[0], expected[2]) in equality_receipts
    elif kind == "point_cover":
        marked = sum(1 << point for point in points)
        expected = (P & (N | marked), P, True)
        assert expected in equality_receipts or (expected[1], expected[0], expected[2]) in equality_receipts
    assert certificate.get("native_cost") == observed_cost
    assert certificate.get("visible_point_marks") == len(points)
    return True


def search_powerset_feature(feature: dict[str, Any], native: dict[str, Any], samples: list[int]) -> dict[str, Any]:
    """Search a finite ambient-element prefix; failure returns UNKNOWN, never false."""
    validate_powerset_native(native)
    data = feature["data"]
    P, N = (evaluate_powerset_term(native, data[name]) for name in ("P", "N"))
    lower = P & N
    values = {lower, P}
    receipts = {lower: ["meet", data["P"], data["N"]], P: data["P"]}
    if any(not isinstance(sample, int) or sample < 0 or sample >= 1 << native["universe_size"] for sample in samples):
        raise ValueError("An element sample is outside the native model")
    for index, sample in enumerate(samples):
        value = lower | (sample & P)
        values.add(value)
        receipts.setdefault(value, ["join", ["meet", data["P"], data["N"]],
                                   ["meet", ["sample", index], data["P"]]])
    changed = True
    while changed:
        old = list(values)
        for left, right in product(old, repeat=2):
            for operation, value in (("meet", left & right), ("join", left | right)):
                values.add(value)
                receipts.setdefault(value, [operation, receipts[left], receipts[right]])
        changed = len(values) != len(old)
    ordered = sorted(values, key=lambda x: (sum(x & y == y for y in values), x))
    paths = {lower: [lower]}
    for value in ordered:
        if value == lower:
            continue
        candidates = [path + [value] for previous, path in paths.items() if previous != value and previous & value == previous]
        if candidates:
            paths[value] = max(candidates, key=len)
    threshold = data["threshold"]
    if P in paths and len(paths[P]) >= threshold + 1:
        path = paths[P]
        chain = [*path[:threshold], P]
        certificate = {"feature": feature["id"], "kind": "native_chain", "value": True,
                       "chain": chain, "chain_terms": [receipts[value] for value in chain],
                       "sample_prefix": samples, "used_END": False}
        verify_powerset_feature_certificate(feature, native, certificate)
        return {"status": "certified_true", "certificate": certificate}
    return {"status": "unknown", "feature": feature["id"], "sample_prefix": samples,
            "scope": "unfinished ambient-element stream; no exhaustion certificate", "used_END": False}


def model_check_powerset(native: dict[str, Any], raw_formula: Any) -> tuple[bool, dict[str, Any]]:
    """Direct native baseline with explicit whole-model quantifier coverage."""
    validate_powerset_native(native)
    formula = parse_formula(raw_formula, list(native["variables"]))
    validate_formula_terms(PowersetAdapter({"kind": "powerset"}), tuple(native["variables"]), formula)
    full_values = range(1 << native["universe_size"])
    cost = {"native_equalities": 0, "quantified_instances": 0, "complete_coverages": 0}

    def evaluate(formula, environment):
        kind = formula[0]
        if kind in ("true", "false"):
            value = kind == "true"
            return value, {"rule": "constant", "value": value}
        if kind == "eq":
            cost["native_equalities"] += 1
            left = evaluate_powerset_term(native, formula[1], environment)
            right = evaluate_powerset_term(native, formula[2], environment)
            value = left == right
            return value, {"rule": "native_equality", "left": left, "right": right, "value": value}
        if kind == "not":
            value, child = evaluate(formula[1], environment)
            return not value, {"rule": "not", "body": child, "value": not value}
        if kind in ("and", "or"):
            children = []
            wanted = kind == "or"
            for child in formula[1]:
                value, certificate = evaluate(child, environment)
                children.append(certificate)
                if value == wanted:
                    return value, {"rule": kind, "checked_prefix": children, "value": value}
            value = kind == "and"
            return value, {"rule": kind, "checked_prefix": children, "value": value}
        cases = []
        wanted = kind == "exists"
        for element in full_values:
            cost["quantified_instances"] += 1
            extended = dict(environment)
            extended[formula[1]] = element
            value, child = evaluate(formula[2], extended)
            if value == wanted:
                return value, {"rule": "native_witness", "quantifier": kind, "variable": formula[1],
                               "witness": element, "body": child, "value": value}
            cases.append({"element": element, "body": child})
        cost["complete_coverages"] += 1
        return not wanted, {"rule": "ambient_exhaustion", "quantifier": kind, "variable": formula[1],
                            "coverage": {"kind": "all_bitsets", "universe_size": native["universe_size"],
                                         "start": 0, "stop_exclusive": 1 << native["universe_size"]},
                            "cases": cases, "value": not wanted}

    value, proof = evaluate(formula, dict(native["variables"]))
    return value, {"proof": proof, "native_cost": cost, "scope": "whole model"}
