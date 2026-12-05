#!/usr/bin/env python3
"""Execute strong, indexed comparison readers on the sealed round-04 tasks.

The comparison readers use public incidence marks and native references.  The
independent native evaluator is an agreement oracle, never a query implementation.
No timing result or global optimality claim follows from the declared unit tariff.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import context_synthesis as core
import reference_model as native


ROOT = Path(__file__).resolve().parent
SEALED_CORE = "f5b429e49c13c7cf3526d1e228f715d3e58a77016215bcaec0527334179aa319"
PLAN_NAMES = (
    "native_overview_affected_cache", "contextual_response_switch",
    "indexed_rich_overview", "authored_linked_response", "symbolic_response_alias",
    "symbolic_native_formula",
)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def load(name):
    return json.loads((ROOT / name).read_text())


def digest_bytes(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def utf16(text):
    return len(text.encode("utf-16-le")) // 2


def json_size(value):
    text = core.canonical(value)
    return {"canonical_utf8_bytes": len(text.encode()), "canonical_utf16_units": utf16(text)}


def native_assignments(value, names):
    """Count serialized complete assignment dictionaries, not Python identities."""
    if isinstance(value, list):
        return sum(native_assignments(item, names) for item in value)
    if not isinstance(value, dict):
        return 0
    count = len(names) if set(value) == names and all(isinstance(v, str) for v in value.values()) else 0
    return count + sum(native_assignments(item, names) for item in value.values())


def ledger(value, names):
    return {**json_size(value), "full_assignment_field_values": native_assignments(value, set(names))}


def cost(counts):
    return sum(counts.values())


def count_result(counts):
    return {"actions": dict(sorted(counts.items())), "unit_action_total": cost(counts)}


class IndexedReader:
    """Finite tables decoded from marks; all indexes have charged construction."""

    def __init__(self, model, state):
        self.model, self.state = model, state
        self.names = [r["id"] for r in model["inputs"]]
        self.inputs = {r["id"]: r for r in model["inputs"]}
        self.sorts = {r["id"]: r["values"] for r in model["sorts"]}
        self.nodes = {r["id"]: r for r in model["nodes"]}
        self.prep = Counter()
        self.primitive = {}
        for table in model["primitive_tables"]:
            self.primitive[table["id"]] = self.decode(table, self.prep)
            self.prep["index_entry_writes"] += 1
        self.dependencies = {}
        for nid in model["topological_order"]:
            deps = set()
            for ref in self.nodes[nid]["arguments"]:
                self.prep["typed_reference_reads"] += 1
                if "input" in ref:
                    deps.add(ref["input"])
                elif "node" in ref:
                    deps.update(self.dependencies[ref["node"]])
            self.dependencies[nid] = deps
            self.prep["dependency_reference_writes"] += len(deps)
        self.cache = {}
        self.current_whole = self.evaluate((), None, self.prep, build_cache=True)
        before_scopes = Counter(self.prep)
        self.eligible = self.build_scopes(self.prep)
        self.by_selected = {name: [] for name in self.names}
        for scope in self.eligible:
            for name in scope:
                self.by_selected[name].append(scope)
                self.prep["scope_index_reference_writes"] += 1
        self.scope_prep = self.prep - before_scopes
        self.native_only_prep = before_scopes

    @staticmethod
    def decode(table, counts):
        result = {}
        for row, marks in zip(table["rows"], table["marks"]):
            counts["native_key_reads"] += len(row)
            counts["binary_site_inspections"] += len(marks)
            require(len(marks) == len(table["columns"]) and sum(marks) == 1
                    and all(type(x) is int and x in (0, 1) for x in marks), "Invalid table row")
            value = table["columns"][marks.index(1)]
            counts["native_key_reads"] += 1
            counts["decoded_value_writes"] += 1
            counts["index_entry_writes"] += 1
            result[tuple(row)] = value
        return result

    def build_scopes(self, counts):
        pools = {}
        for item in self.model["inputs"]:
            counts["native_key_reads"] += 2
            if item["editable"]:
                pools.setdefault((item["sort"], self.state["assignment"][item["id"]]), []).append(item["id"])
        scopes = []
        for pool in pools.values():
            maximum = 1 if self.model["use"]["scope_permission"] == "single_only" else len(pool)
            for size in range(1, maximum + 1):
                for scope in combinations(pool, size):
                    scopes.append(scope)
                    counts["scope_member_writes"] += len(scope)
        return scopes

    def requested_scopes(self, spec, counts):
        counts["index_lookups"] += 1
        scopes = self.by_selected[spec["p"]]
        if spec["scope_mode"] == "one":
            result = [(spec["p"],)]
        elif spec["scope_mode"] == "chosen":
            result = [tuple(n for n in self.names if n in spec["scope"])]
            counts["scope_membership_checks"] += 1
            require(result[0] in scopes, "Requested scope is not currently eligible")
        else:
            result = scopes
        counts["scope_reference_reads"] += len(result)
        return result

    def evaluate(self, scope, replacement, counts, build_cache=False):
        changed = set(scope)
        calculated = {}

        def value(ref):
            counts["typed_reference_reads"] += 1
            if "input" in ref:
                name = ref["input"]
                counts["scope_membership_checks"] += 1
                counts["native_value_reads"] += 1
                return replacement if name in changed else self.state["assignment"][name]
            if "constant" in ref:
                counts["native_value_reads"] += 1
                return ref["constant"]["value"]
            nid = ref["node"]
            if nid in calculated:
                counts["cache_lookups"] += 1
                return calculated[nid]
            if not build_cache:
                counts["dependency_intersection_checks"] += 1
                if not self.dependencies[nid].intersection(changed):
                    counts["cache_lookups"] += 1
                    return self.cache[nid]
            node = self.nodes[nid]
            arguments = tuple(value(r) for r in node["arguments"])
            counts["index_lookups"] += 1
            counts["decoded_value_reads"] += 1
            result = self.primitive[node["operation"]][arguments]
            calculated[nid] = result
            counts["cache_value_writes"] += 1
            return result

        result = value(self.model["output"])
        if build_cache:
            self.cache = calculated
        return result


class Responses:
    def __init__(self, indexed, atlas, only_current=False):
        self.reader, self.atlas = indexed, atlas
        self.prep = Counter()
        self.functions = {}
        self.inverse = {}
        required = {profile["function_id"] for profile in atlas["profiles"]}
        self.supplied_definition = Counter()
        for bank in indexed.model["polynomial_banks"]:
            for table in bank["functions"]:
                if only_current and table["id"] not in required:
                    continue
                outputs = IndexedReader.decode(table, self.prep)
                self.supplied_definition["supplied_binary_site_writes"] += sum(map(len, table["marks"]))
                self.supplied_definition["supplied_native_key_writes"] += sum(map(len, table["rows"])) + len(table["columns"]) + 1
                self.functions[table["id"]] = outputs
                inverse = {}
                for row, whole in outputs.items():
                    inverse.setdefault(whole, []).append(row[0])
                    self.prep["inverse_fiber_reference_writes"] += 1
                self.inverse[table["id"]] = inverse
                self.prep["index_entry_writes"] += 2
        self.profiles = {}
        for profile in atlas["profiles"]:
            scope = tuple(profile["scope"])
            self.profiles[scope] = profile["function_id"]
            self.prep["native_key_reads"] += len(scope) + 1
            self.prep["scope_map_reference_writes"] += len(scope) + 1
            self.supplied_definition["supplied_scope_binding_writes"] += len(scope) + 1
        require(set(self.profiles) == set(indexed.eligible), "Atlas does not cover exact current scopes")

    def aliases(self):
        """Complete authored finite case definitions, with actual K bindings."""
        return {
            "functions": [{"alias": fid, "cases": [{"value": row[0], "whole": out}
                                                    for row, out in values.items()]}
                          for fid, values in self.functions.items()],
            "actual_scope_bindings": [{"scope": list(scope), "alias": fid}
                                      for scope, fid in self.profiles.items()],
        }


class SymbolicAliases:
    """Read fully supplied finite case expressions, without incidence marks."""

    def __init__(self, definitions):
        self.prep = Counter()
        self.supplied_definition = Counter()
        self.functions, self.inverse, self.profiles = {}, {}, {}
        for definition in definitions["functions"]:
            values, inverse = {}, {}
            self.supplied_definition["supplied_alias_header_writes"] += 1
            for case in definition["cases"]:
                value, whole = case["value"], case["whole"]
                require((value,) not in values, "Repeated symbolic case")
                values[(value,)] = whole
                inverse.setdefault(whole, []).append(value)
                self.prep["native_key_reads"] += 2
                self.prep["index_entry_writes"] += 1
                self.prep["decoded_value_writes"] += 1
                self.prep["inverse_fiber_reference_writes"] += 1
                self.supplied_definition["supplied_case_native_key_writes"] += 2
            self.functions[definition["alias"]] = values
            self.inverse[definition["alias"]] = inverse
            self.prep["index_entry_writes"] += 2
        for binding in definitions["actual_scope_bindings"]:
            scope, alias = tuple(binding["scope"]), binding["alias"]
            require(scope not in self.profiles and alias in self.functions, "Unbound or duplicate symbolic scope")
            self.profiles[scope] = alias
            self.prep["native_key_reads"] += len(scope) + 1
            self.prep["scope_map_reference_writes"] += len(scope) + 1
            self.supplied_definition["supplied_scope_binding_writes"] += len(scope) + 1


def plan_conventions(plan):
    common = ["typed native keys", "distinct input identity versus repeated reference",
              "assignment version", "explicit realization choice", "native patch return"]
    if plan in ("native_overview_affected_cache", "contextual_response_switch", "indexed_rich_overview", "authored_linked_response"):
        common += ["one marked result per table row", "ordered calculation ports"]
    if plan in ("contextual_response_switch", "indexed_rich_overview", "authored_linked_response", "symbolic_response_alias"):
        common += ["scope witness versus function identity"]
    return common


def enumerate_paths(network):
    adjacent = {}
    for edge in network["edges"]:
        adjacent.setdefault(edge["from"], []).append(edge)
    paths = []

    def walk(vertex, seen, path):
        if vertex == network["destination"]:
            paths.append(tuple(path))
            return
        for edge in adjacent.get(vertex, []):
            require(edge["to"] not in seen, "Path baseline requires the supplied acyclic network")
            walk(edge["to"], seen | {edge["to"]}, path + [edge["id"]])

    walk(network["source"], {network["source"]}, [])
    return paths


class Formula:
    """Supplied ordinary native expression; no context-map oracle is consulted."""

    def __init__(self, model, state, definition):
        self.model, self.state, self.definition = model, state, definition
        self.prep = Counter()
        if definition["kind"] == "path_expression":
            self.paths = definition["paths"]
            self.values = definition["category_order"]
            self.numeric = {value: i for i, value in enumerate(self.values)}
            self.prep["supplied_definition_reference_writes"] = sum(map(len, self.paths))
            self.prep["supplied_definition_operator_writes"] = sum(len(p) - 1 for p in self.paths) + len(self.paths)
            self.prep["native_translation_key_writes"] = len(self.values)
        elif definition["kind"] == "concatenation":
            self.prep["supplied_definition_reference_writes"] = len(definition["inputs"])
            self.prep["supplied_definition_operator_writes"] = len(definition["inputs"]) - 1
        elif definition["kind"] == "constant":
            self.prep["supplied_definition_value_writes"] = 1
        else:
            raise AssertionError("Missing concrete formula definition")

    def evaluate(self, scope, replacement, counts):
        changed, saved = set(scope), {}

        def read(name):
            if name not in saved:
                counts["scope_membership_checks"] += 1
                counts["native_value_reads"] += 1
                saved[name] = replacement if name in changed else self.state["assignment"][name]
                counts["cache_value_writes"] += 1
            else:
                counts["cache_lookups"] += 1
            return saved[name]

        definition = self.definition
        if definition["kind"] == "constant":
            counts["native_value_reads"] += 1
            return definition["value"]
        if definition["kind"] == "concatenation":
            letters = [read(name) for name in definition["inputs"]]
            counts["symbol_concatenations"] += max(0, len(letters) - 1)
            return "".join(letters)
        path_values = []
        for path in self.paths:
            values = []
            for name in path:
                values.append(self.numeric[read(name)])
                counts["native_numeric_translation_lookups"] += 1
            if definition["along"] == "sum":
                counts["integer_additions"] += len(values) - 1
                path_values.append(sum(values))
            else:
                counts["integer_comparisons"] += len(values) - 1
                path_values.append(max(values))
        counts["integer_comparisons"] += len(path_values)
        answer = min(len(self.values) - 1, min(path_values))
        counts["native_numeric_translation_lookups"] += 1
        return self.values[answer]


def materialize(indexed, rows, scopes, spec, counts):
    answers = []
    n = len(indexed.names)
    for scope, replacement, whole in rows:
        assignment = dict(indexed.state["assignment"])
        counts["assignment_value_reads"] += n
        counts["assignment_value_writes"] += n
        for name in scope:
            assignment[name] = replacement
            counts["native_patch_writes"] += 1
        answers.append({"scope": list(scope), "value": replacement, "whole": whole, "assignment": assignment})
        counts["answer_scope_reference_writes"] += len(scope)
        counts["answer_native_key_writes"] += 2
    successful = sorted({tuple(row["scope"]) for row in answers}, key=lambda s: (len(s), s))
    minimal = []
    for scope in successful:
        dominated = False
        for earlier in minimal:
            counts["scope_subset_checks"] += 1
            if set(earlier) < set(scope):
                dominated = True
                break
        if not dominated:
            minimal.append(scope)
    record = {"model_id": indexed.model["model_id"], "version": indexed.state["version"],
              "assignment_sha256": indexed.state["assignment_sha256"],
              "assignment": dict(indexed.state["assignment"]), "specification": deepcopy(spec),
              "scopes": [list(scope) for scope in scopes],
              "available_realizations": [{k: deepcopy(row[k]) for k in ("scope", "value", "whole")} for row in answers]}
    counts["assignment_value_reads"] += n
    counts["assignment_value_writes"] += n
    counts["record_scope_reference_writes"] += sum(map(len, scopes)) + sum(len(row["scope"]) for row in answers)
    counts["record_native_key_writes"] += 2 * len(answers) + 1 + len(spec.get("targets", [])) + int("value" in spec)
    counts["binding_checks"] += 3
    counts["minimal_scope_reference_writes"] += sum(map(len, minimal))
    return {"record": record, "realizations": answers, "minimal_scopes": [list(s) for s in minimal]}


def run_plan(indexed, responses, formula, spec, plan):
    counts = Counter(orientation_actions=1)
    if plan in ("contextual_response_switch", "authored_linked_response"):
        counts["entry_actions"] += 1
    scopes = indexed.requested_scopes(spec, counts)
    domain = indexed.sorts[indexed.inputs[spec["p"]]["sort"]]
    current = indexed.state["assignment"][spec["p"]]
    replacements = domain if spec["kind"] == "achievement" else [spec["value"]]
    targets = [value for value in indexed.sorts[indexed.model["output_sort"]] if value in spec.get("targets", [])]
    rows, fiber_cache = [], {}
    response_plan = plan in ("contextual_response_switch", "indexed_rich_overview", "authored_linked_response", "symbolic_response_alias")
    constant_formula = plan == "symbolic_native_formula" and formula.definition["kind"] == "constant"
    constant_whole = None
    if constant_formula:
        constant_whole = formula.evaluate((), None, counts)
        if spec["kind"] == "achievement":
            accepted = False
            for target in targets:
                counts["native_value_comparisons"] += 1
                if constant_whole == target:
                    accepted = True
                    break
            if not accepted:
                # A supplied constant expression proves failure before any
                # replacement evaluation. Credit this ordinary simplification.
                return materialize(indexed, [], scopes, spec, counts), counts
    for scope in scopes:
        if response_plan:
            counts["index_lookups"] += 1
            fid = responses.profiles[scope]
            if fid not in fiber_cache:
                available = []
                if spec["kind"] == "achievement":
                    for target in targets:
                        counts["index_lookups"] += 1
                        for value in responses.inverse[fid].get(target, []):
                            counts["decoded_value_reads"] += 1
                            available.append((value, target))
                else:
                    counts["index_lookups"] += 1
                    counts["decoded_value_reads"] += 1
                    available = [(spec["value"], responses.functions[fid][(spec["value"],)])]
                fiber_cache[fid] = available
                counts["cache_value_writes"] += len(available)
            else:
                counts["cache_lookups"] += 1
            for replacement, whole in fiber_cache[fid]:
                counts["native_value_comparisons"] += 1
                if not spec.get("require_change", False) or replacement != current:
                    rows.append((scope, replacement, whole))
        else:
            for replacement in replacements:
                counts["native_value_comparisons"] += 1
                if spec.get("require_change", False) and replacement == current:
                    continue
                whole = (constant_whole if constant_formula else
                         indexed.evaluate(scope, replacement, counts) if plan == "native_overview_affected_cache"
                         else formula.evaluate(scope, replacement, counts))
                accept = constant_formula or spec["kind"] == "substitution"
                if not accept:
                    for target in targets:
                        counts["native_value_comparisons"] += 1
                        if whole == target:
                            accept = True
                            break
                if accept:
                    rows.append((scope, replacement, whole))
    result = materialize(indexed, rows, scopes, spec, counts)
    return result, counts


def answer_signature(result):
    return sorted((tuple(row["scope"]), row["value"], row.get("whole", row.get("output")),
                   tuple(sorted(row["assignment"].items()))) for row in result["realizations"])


def independent_answer(source, state, spec):
    model = native.native_model(source)
    if spec["kind"] == "achievement":
        return native.achievement(model, spec["p"], spec["targets"], state["assignment"],
                                  commitment=spec["scope_mode"], scope=spec.get("scope"),
                                  genuine_change=spec.get("require_change", False))
    eligible = native.eligible_scopes(model, state["assignment"], spec["p"])
    if spec["scope_mode"] == "one":
        eligible = [(spec["p"],)]
    elif spec["scope_mode"] == "chosen":
        eligible = [native.check_scope(model, state["assignment"], spec["scope"], spec["p"])]
    rows = []
    for scope in eligible:
        if not spec.get("require_change", False) or spec["value"] != state["assignment"][spec["p"]]:
            rows.append(native.substitute(model, state["assignment"], scope, spec["value"], spec["p"]))
    return {"realizations": rows}


def exact_crossover(setup_a, use_a, setup_b, use_b):
    """Smallest positive N with A(N)<B(N); ties stay with B."""
    saving = use_b - use_a
    if saving <= 0:
        return 1 if setup_a + use_a < setup_b + use_b else None
    return max(1, (setup_a - setup_b) // saving + 1)


def commit_plan(indexed, query_result, chosen):
    """Complete native return from a trusted freshly computed comparison query.

    Unlike the sealed public API this comparison procedure has no untrusted
    deserialized receipt boundary; its retained query is the in-process value.
    Public API revalidation is reported separately and is never omitted there.
    """
    counts = Counter(return_actions=1, orientation_actions=1, binding_checks=3)
    record = query_result["record"]
    require(record["model_id"] == indexed.model["model_id"]
            and record["version"] == indexed.state["version"]
            and record["assignment_sha256"] == indexed.state["assignment_sha256"], "Stale comparison commitment")
    matches = []
    for row in query_result["realizations"]:
        counts["selected_scope_equality_checks"] += 1
        if row["scope"] == chosen["scope"]:
            counts["selected_value_equality_checks"] += 1
            if row["value"] == chosen["value"]:
                matches.append(row)
    require(len(matches) == 1, "Explicit choice has no unique native realization")
    selected = matches[0]
    assignment = dict(indexed.state["assignment"])
    for name in selected["scope"]:
        assignment[name] = selected["value"]
        counts["native_patch_writes"] += 1
    require(assignment == selected["assignment"] == chosen["assignment"], "Native return changed the chosen patch")
    state = core.make_state(indexed.model, assignment, indexed.state["version"] + 1)
    completed = deepcopy(record)
    completed["choice"] = {key: deepcopy(selected[key]) for key in ("scope", "value", "whole")}
    returned = {"state": state, "choice": deepcopy(selected), "record": completed, "whole": selected["whole"]}
    # Three serialized complete native snapshots: new state, chosen answer,
    # and retained old assignment. Python reference sharing is not subtracted.
    counts["assignment_value_reads"] += 3 * len(indexed.names)
    counts["assignment_value_writes"] += 3 * len(indexed.names)
    counts["selected_scope_reference_reads"] += len(selected["scope"])
    counts["selected_replacement_reads"] += 1
    counts["returned_whole_key_writes"] += 1
    counts["retained_scope_reference_writes"] += sum(map(len, record["scopes"])) + sum(len(r["scope"]) for r in record["available_realizations"]) + 2 * len(selected["scope"])
    counts["retained_native_key_writes"] += 2 * len(record["available_realizations"]) + 4
    return returned, counts


def compare_case(case_id, source, model, state, spec, definition, raw_query=None, raw_return=None):
    public = core.reader_projection(model)
    indexed = IndexedReader(public, state)
    is_initial = state == public["initial_state"]
    atlas = ({"profiles": public["scope_profiles"], "work": model["work"]["initial_contexts"]}
             if is_initial else core.derive_profiles(public, state))
    responses = Responses(indexed, atlas)
    authored = Responses(indexed, atlas, only_current=True)
    formula = Formula(public, state, definition)
    truth = independent_answer(source, state, spec)
    core_result = core.query(public, state, **spec)
    if raw_query is not None:
        require(core_result == raw_query, "Published mark reading changed")
    require(answer_signature(core_result) == answer_signature(truth), "Core/native answer disagreement")
    aliases = authored.aliases()
    symbolic = SymbolicAliases(aliases)
    plans, implementations = {}, {}
    for name in PLAN_NAMES:
        response_reader = authored if name == "authored_linked_response" else symbolic if name == "symbolic_response_alias" else responses
        result, actions = run_plan(indexed, response_reader, formula, spec, name)
        require(answer_signature(result) == answer_signature(truth), "Baseline answer disagreement: " + name)
        if "minimal_scopes" in truth:
            require({tuple(x) for x in result["minimal_scopes"]} == {tuple(x) for x in truth["minimal_scopes"]},
                    "Wrong inclusion-minimal scope family")
        prep = Counter(indexed.prep if name == "native_overview_affected_cache" else indexed.scope_prep)
        if name in ("contextual_response_switch", "indexed_rich_overview", "authored_linked_response", "symbolic_response_alias"):
            prep.update(response_reader.prep)
        if name in ("authored_linked_response", "symbolic_response_alias"):
            prep.update(response_reader.supplied_definition)
        if name == "symbolic_native_formula":
            prep.update(formula.prep)
        conventions = plan_conventions(name)
        prep["one_time_convention_explanations"] += len(conventions)
        plans[name] = {"warm_query": count_result(actions), "reader_preparation": count_result(prep),
                       "charged_teaching_conventions": conventions,
                       "materialized_query": ledger(result, indexed.names), "answer_agreement": True,
                       "context_construction_required": name in ("contextual_response_switch", "indexed_rich_overview"),
                       "supplied_complete_context_definitions": name in ("authored_linked_response", "symbolic_response_alias")}
        implementations[name] = result
    chosen = None
    if raw_return is not None:
        chosen = raw_return["choice"]
        expected_choice = next(row for row in core_result["realizations"]
                               if row["scope"] == chosen["scope"] and row["value"] == chosen["value"])
        require(expected_choice == chosen, "Published explicit choice changed")
        for name, item in plans.items():
            returned, return_counts = commit_plan(indexed, implementations[name], chosen)
            require(returned["state"] == raw_return["state"], "Comparison return differs from the public native return")
            item["chosen_return"] = count_result(return_counts)
            item["materialized_return"] = ledger(returned, indexed.names)
            item["warm_query_and_return_total"] = item["warm_query"]["unit_action_total"] + cost(return_counts)
            item["post_return_assignment"] = deepcopy(chosen["assignment"])
    for item in plans.values():
        item.setdefault("warm_query_and_return_total", item["warm_query"]["unit_action_total"])
    switch = plans["contextual_response_switch"]["warm_query_and_return_total"]
    restricted_names = ("native_overview_affected_cache", "symbolic_native_formula")
    strongest_names = restricted_names + ("indexed_rich_overview", "symbolic_response_alias")
    restricted = min(plans[name]["warm_query_and_return_total"] for name in restricted_names)
    strongest = min(plans[name]["warm_query_and_return_total"] for name in strongest_names)
    # Translate construction stages only into the explicitly declared unit
    # tariff, retaining raw vectors. This is not a processor-operation measure.
    discovery = model["work"]["discovery"]
    discovery_tariff = sum(discovery.values())
    atlas_tariff = sum(atlas["work"].values())
    initial_atlas_tariff = sum(model["work"]["initial_contexts"].values())
    synthesized_setup = discovery_tariff + initial_atlas_tariff + (0 if is_initial else atlas_tariff)
    crossovers = {}
    for other in strongest_names:
        a = plans["contextual_response_switch"]["reader_preparation"]["unit_action_total"] + synthesized_setup
        b = plans[other]["reader_preparation"]["unit_action_total"]
        if other == "indexed_rich_overview":
            b += synthesized_setup
        use_a = plans["contextual_response_switch"]["warm_query"]["unit_action_total"]
        use_b = plans[other]["warm_query"]["unit_action_total"]
        crossovers[other] = {"switch_setup_actions": a, "stay_setup_actions": b,
                             "switch_query_actions_per_use": use_a, "stay_query_actions_per_use": use_b,
                             "first_strict_switch_saving_use": exact_crossover(a, use_a, b, use_b)}
    # Repeated identical questions also admit an ordinary memoized answer.
    # Its warm materialization is executed rather than credited as zero work.
    memo_counts = Counter(orientation_actions=1, index_lookups=1, binding_checks=3)
    scopes = indexed.requested_scopes(spec, memo_counts)
    memo_rows = [(tuple(row["scope"]), row["value"], row["whole"]) for row in core_result["realizations"]]
    memoized = materialize(indexed, memo_rows, scopes, spec, memo_counts)
    require(answer_signature(memoized) == answer_signature(truth), "Memoized exact query changed its answer")
    result = {"id": case_id, "model_id": model["model_id"], "assignment_version": state["version"],
              "assignment": state["assignment"], "query": spec,
              "realizations": [{k: deepcopy(row[k]) for k in ("scope", "value", "whole", "assignment")} for row in core_result["realizations"]],
              "minimal_successful_scopes": core_result["minimal_successful_scopes"],
              "eligible_scopes_in_assignment": len(indexed.eligible),
              "selected_scope_count": len(core_result["record"]["scopes"]), "plans": plans,
              "restricted_warm_decision": "switch" if switch < restricted else "stay",
              "restricted_strict_saving_actions": max(0, restricted - switch),
              "strongest_warm_decision": "switch" if switch < strongest else "stay",
              "strongest_stay_plans": [name for name in strongest_names if plans[name]["warm_query_and_return_total"] == strongest],
              "cold_repeat_crossover": crossovers,
              "same_query_result_memoization": {"warm_materialization": count_result(memo_counts),
                                                 "materialized_query": ledger(memoized, indexed.names),
                                                 "retained_complete_answer": ledger(implementations["indexed_rich_overview"], indexed.names),
                                                 "validity": "Only the same model, version, native assignment and full request. Setup includes its first complete query and retention; no saving claim excludes this available stay protocol."},
              "compiled_constructor": {"discovery": discovery, "current_atlas": atlas["work"],
                                       "discovery_stage_tariff": discovery_tariff, "atlas_stage_tariff": atlas_tariff,
                                       "initial_atlas_stage_tariff": initial_atlas_tariff,
                                       "cold_constructor_stage_tariff_including_post_return_rebuild": synthesized_setup,
                                       "recomputed_after_native_return": not is_initial,
                                       "physical_cost": model["physical_cost"]},
              "retained_compiled_data": {"complete_public_model": json_size(public),
                                           "all_polynomial_marks_and_derivations": json_size(public["polynomial_banks"]),
                                           "actual_current_scope_profiles": json_size(atlas["profiles"]),
                                           "native_assignment_state": ledger(state, indexed.names),
                                           "scope_index_members": sum(map(len, indexed.eligible)),
                                           "decoded_bank_values": sum(len(table) for table in responses.functions.values()),
                                           "disclosure": "Canonical JSON sizes are retained-data measurements, not literal diagram area; baseline operation tariffs read a native key atomically."},
              "authored_context_definitions": {"function_definitions": len(aliases["functions"]),
                                              "finite_case_value_tokens": sum(len(x["cases"]) * 2 for x in aliases["functions"]),
                                              "scope_binding_reference_tokens": sum(len(x["scope"]) + 1 for x in aliases["actual_scope_bindings"]),
                                              "linked_map_definition_work": dict(authored.supplied_definition),
                                              "symbolic_alias_definition_work": dict(symbolic.supplied_definition),
                                              "definitions": aliases,
                                              **json_size(aliases)},
              "ordinary_formula_definition": definition,
              "actual_sealed_python_protocol": {"query_work": core_result["work"], "query_phase_work": core_result["phase_work"],
                                                 "query_core_scalar": core_result["scalar_use_cost"],
                                                 "query_serialized_output": ledger(core_result, indexed.names)}}
    if raw_return is not None:
        result["explicit_chosen_realization"] = {k: chosen[k] for k in ("scope", "value", "whole", "assignment")}
        result["actual_sealed_python_protocol"].update({"commit_work": raw_return["work"],
                                                       "commit_phase_work": raw_return["phase_work"],
                                                       "commit_core_scalar": raw_return["scalar_use_cost"],
                                                       "commit_serialized_output": ledger(raw_return, indexed.names),
                                                       "query_plus_commit_core_scalar": core_result["scalar_use_cost"] + raw_return["scalar_use_cost"],
                                                       "receipt_validation_materializes_query_again": True})
    return result


def write_notes(output):
    cases = {case["id"]: case for case in output["cases"]}
    chosen = ["base:q01_singleton_zero", "base:q02_discover_zero", "base:q03_retained_scope_one",
              "base:q04_discover_one", "base:q05_law_origin_command", "minimax:q06_changed_law_command",
              "minimax:q07_changed_law_retained_effect", "minimax:q08_changed_law_discover_effect",
              "control:word_discover_BBBB", "control:mask_target_0", "control:mask_target_1"]
    lines = [
        "# Executed baseline comparison",
        "",
        "Run `python baseline_costs.py` in this directory. The command checks the frozen compiler and model hashes, re-executes the sealed public query, compares six concrete readers against the independent native evaluator, executes each precommitted native return, and writes `baseline-costs.json` plus this note. It does not alter the compiler, source, model, method or late-query commitments.",
        "",
        "## What the numbers measure",
        "",
        "The unit tariff charges one action for each explicitly counted native read/write, binary site inspection, typed reference, index lookup, cached value, comparison, arithmetic step, orientation and entry/return. Dictionary lookup and set tests are atomic in this tariff; hashing, memory allocation and interpreter instructions are not measured. Native labels are atomic keys in this action count; complete canonical UTF-8 byte and UTF-16 unit sizes are reported separately. This is a declared executable reader comparison, not a human-time or global complexity claim.",
        "",
        "All six readers return every successful full native assignment, all scope/value/whole choices and the inclusion-minimal successful scopes. Every query retains the complete old native assignment. A precommitted return emits three full assignments: new state, selected realization and old commitment. Query failure is preserved. The authored map and symbolic alias alternatives receive complete definitions; the report charges their finite case values, native scope bindings, index preparation and retained bytes. It does not estimate the time needed for a person to invent them.",
        "",
        "The comparison indexes all table rows and inverse fibers. A rich overview receives the same response-map index, selection/pinning and equal-function reuse as the contextual reader. No bank scan is imposed on a warm query. Ordinary native formulas use the supplied path definitions and exact category translations, with shared native input reads cached for each candidate. The source law adapter is explicit in the output; there is no subject-name dispatch in the sealed compiler.",
        "",
        "Teaching is charged per explicit convention list: seven conventions for the native table/DAG overview, eight each for the contextual, indexed-rich and authored-linked plans, six for the symbolic response alias, and five for the native symbolic formula. All plans pay for typed native keys, input identity versus repeated reference, assignment versions, explicit realization choice and exact native return. The alias reader directly indexes its supplied finite case expressions; it does not decode binary sites. Authored and alias inputs need only the current actual whole-response functions and exact scope bindings, so unused intermediate polynomial maps are not forced on them.",
        "",
        "## Warm query actions",
        "",
        "Native returns are excluded from this first table and charged immediately below. All map readers include complete answer materialization and the old assignment snapshot.",
        "",
        "| Case | Answers | Cached native DAG | Native formula | Context switch | Indexed rich overview | Authored linked map | Symbolic alias |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    order = ("native_overview_affected_cache", "symbolic_native_formula", "contextual_response_switch",
             "indexed_rich_overview", "authored_linked_response", "symbolic_response_alias")
    for identity in chosen:
        case = cases[identity]
        prices = [str(case["plans"][name]["warm_query"]["unit_action_total"]) for name in order]
        lines.append("| " + identity + " | " + str(len(case["realizations"])) + " | " + " | ".join(prices) + " |")
    lines += [
        "",
        "The contextual transition strictly improves the two stated full-calculation readers in " + str(len(output["summary"]["strict_restricted_warm_switches"])) + " of these 15 comparison instances. This restricted fact is not the strongest-baseline conclusion. The indexed rich overview and the supplied complete symbolic aliases always use one fewer entry action than the contextual transition. The authored linked map has exactly the same warm cost as that transition. The proved constant formula wins both mask controls, including immediately ruling out the impossible target. The strongest first-use warm decision is therefore **stay in all 15 cases**. A repeated identical question additionally admits the executed ordinary answer-cache protocol reported per case; its complete answer copies are charged.",
        "",
        "The base and expanded native presentations return the same native answers. Their direct native recomputation costs differ because their DAGs differ. Their actual response-map read costs coincide. Both are retained in the JSON.",
        "",
        "## Full chosen returns and the sealed public API",
        "",
        "The optimized comparison readers operate on a trusted freshly computed in-process result and validate its model, version and assignment binding before return. They do not implement the public API's untrusted deserialized-receipt boundary. The sealed API checks and rederives every scope and answer again; its repeated work is reported separately and must not be replaced by the optimized comparison prices.",
        "",
        "| Case | Common comparison return actions | Context query + return | Indexed-rich query + return | Sealed Python query | Sealed Python commit | Sealed query + commit | Query full-assignment values | Commit full-assignment values |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for identity in ("base:q02_discover_zero", "base:q04_discover_one", "expanded:q02_discover_zero", "expanded:q04_discover_one"):
        case = cases[identity]
        context = case["plans"]["contextual_response_switch"]
        rich = case["plans"]["indexed_rich_overview"]
        actual = case["actual_sealed_python_protocol"]
        vals = [context["chosen_return"]["unit_action_total"], context["warm_query_and_return_total"],
                rich["warm_query_and_return_total"], actual["query_core_scalar"], actual["commit_core_scalar"],
                actual["query_plus_commit_core_scalar"], actual["query_serialized_output"]["full_assignment_field_values"],
                actual["commit_serialized_output"]["full_assignment_field_values"]]
        lines.append("| " + identity + " | " + " | ".join(map(str, vals)) + " |")
    lines += [
        "",
        "The sealed Python scalar is its original, separately declared tariff; it excludes several diagnostic counters included in the comparison tariff. Comparing these scalar columns numerically as if they measured the same unit would be invalid. The raw vectors, exact UTF-16 serialized sizes, retained record copies and receipt-validation phases remain in the JSON. The public API's commit recreates the complete query internally even though only its chosen realization is serialized in the return.",
        "",
        "## Cold construction, later rebuilding and finite repetition",
        "",
        "Every response map and every actual current scope derivation is retained and charged. The original source compilation and its initial atlas are charged before use. A later-state cold comparison additionally charges the full new atlas. Native table/cache preparation is charged only to readers that need it; symbolic and indexed response plans are not forced to build an unused native evaluation cache. The native formula's supplied translations and the alias's supplied case definitions are separately priced.",
        "",
        "`cold_repeat_crossover` gives exact integer thresholds for its declared linear tariff. It repeats the same displayed query without a native commit and materializes every answer each time. It includes all listed construction-stage counters, reader setup and one-time conventions. Summing the construction vector is an illustrative stage tariff: some entries are diagnostic and overlap, so the sum is not an instruction count. The comparison is restricted to the named protocols without full-answer memoization. The separately available ordinary query-result cache prevents interpreting these thresholds as a universal repeated-task advantage. Native commits invalidate the fixed-state crossover and trigger the separately charged context reconstruction.",
        "",
        "| Fixed-state case | First strict saving over cached-native protocol | First strict saving over native-formula protocol | Over indexed-rich protocol | Over complete symbolic alias |",
        "|---|---:|---:|---|---|",
    ]
    for identity in ("base:q02_discover_zero", "base:q04_discover_one", "minimax:q08_changed_law_discover_effect"):
        crosses = cases[identity]["cold_repeat_crossover"]
        vals = [crosses[name]["first_strict_switch_saving_use"] for name in ("native_overview_affected_cache", "symbolic_native_formula", "indexed_rich_overview", "symbolic_response_alias")]
        lines.append("| " + identity + " | " + " | ".join("never" if value is None else str(value) for value in vals) + " |")
    lines += [
        "",
        "## Checks and conclusion",
        "",
        "All 15 cases and all six readers agree with native semantics; the separately executed repeated-answer materialization also agrees. The 12 fresh case instances are exactly the sealed late requests across their declared models. Five fresh failures and the impossible mask target remain failures. All three ordinary path expressions match all 243 native assignments, for 729 comparisons in total. All four planned native returns match the sealed public return states and exact selected K/value patches. The source has 18 supplied primitive table rows per presentation (54 serialized across the three supplied source files).",
        "",
        "The evidence supports discovery of useful scope-bound response maps and direct fiber operations. It supports a strict warm advantage over the two explicitly executed full-calculation plans. It does not support an unconditional advantage from switching views: an already indexed rich overview, an identically authored map, a supplied contextual symbolic alias, or a simple constant expression can tie or improve the transition. Choosing stay in those cases is part of the result.",
        "",
    ]
    (ROOT / "BASELINE-NOTES.md").write_text("\n".join(lines))


def main():
    require(digest_bytes(ROOT / "context_synthesis.py") == SEALED_CORE, "Sealed compiler changed")
    seal = load("late-query-commit.json")
    late = load("late-readings.json")
    require(late["query_commit_sha256"] == digest_bytes(ROOT / "late-query-commit.json"), "Unsealed late requests")
    require(late["status"] == "all_precommitted_mark_readings_completed", "Late reading failure must be resolved")
    models, sources = {}, {}
    for item in seal["models"]:
        require(digest_bytes(ROOT / item["path"]) == item["sha256"], "Fresh model changed")
        alias = Path(item["path"]).stem.removeprefix("capped-paths-")
        models[alias] = load(item["path"])
        sources[alias] = load("fresh/" + Path(item["path"]).name)
        require(core.digest(sources[alias]) == models[alias]["source_sha256"], "Frozen native source changed")
    network = load("fresh/native-network.json")
    paths = enumerate_paths(network)
    formulas = {alias: {"kind": "path_expression", "paths": paths,
                        "category_order": network["category_order"],
                        "along": "maximum" if alias == "minimax" else "sum",
                        "supplied_translation": "Native paths plus the numeric representatives of the exact capped quotient; definitions charged."}
                for alias in models}
    formula_checks = {}
    for alias in models:
        native_model = native.native_model(sources[alias])
        checked = 0
        for assignment in native.all_assignments(native_model):
            state = core.make_state(models[alias], assignment)
            formula = Formula(models[alias], state, formulas[alias])
            require(formula.evaluate((), None, Counter()) == native.evaluate(native_model, assignment), "Native formula mistranslation")
            checked += 1
        formula_checks[alias] = {"all_native_assignments_checked": checked, "agreement": True}
    cases = []
    for event in late["queries"]:
        alias = event["model"]
        returned = next((row["result"] for row in late["returns"] if row["model"] == alias and row["query_id"] == event["id"]), None)
        cases.append(compare_case(alias + ":" + event["id"], sources[alias], models[alias], event["state"],
                                  event["specification"], formulas[alias], event["result"], returned))
    word = load("models/word.json")
    word_source = load("controls/word.json")
    word_spec = {"p": "position0", "kind": "achievement", "scope_mode": "discover", "targets": ["BBBB"], "require_change": True}
    word_formula = {"kind": "concatenation", "inputs": [r["id"] for r in word["inputs"]]}
    cases.append(compare_case("control:word_discover_BBBB", word_source, word, core.initial_state(word), word_spec, word_formula))
    mask = load("models/mask.json")
    mask_source = load("controls/mask.json")
    for target in ("0", "1"):
        spec = {"p": "x", "kind": "achievement", "scope_mode": "discover", "targets": [target], "require_change": True}
        cases.append(compare_case("control:mask_target_" + target, mask_source, mask, core.initial_state(mask), spec,
                                  {"kind": "constant", "value": "0", "proof": "Every displayed unary mask row marks native value 0."}))
    output = {
        "schema": "q128-04.strong-baseline-costs/1", "status": "all_baseline_answers_agree",
        "compiler_sha256": SEALED_CORE, "method_sha256": core.FREEZE_SHA256,
        "query_commit_sha256": digest_bytes(ROOT / "late-query-commit.json"),
        "late_readings_sha256": digest_bytes(ROOT / "late-readings.json"),
        "baseline_implementation_sha256": digest_bytes(__file__),
        "tariff": {
            "unit": "One counted typed action has unit cost. Dictionary lookup and set relation checks are explicit atomic operations; internal hashing/CPU instructions are not measured.",
            "counts": "Actual loops increment all listed table-site, typed-reference, native read/write, cache, index, comparison, arithmetic, orientation and entry/return counters.",
            "full_native_return": "Every plan materializes every successful full native assignment, retains the full old assignment and records all K/value/whole choices; supplied K choices additionally commit the identical patch.",
            "core_protocol": "Sealed Python query/commit/rebase vectors and serialized output sizes are separate; commit repeats full query validation, including answer materialization. Its scalar is a different declared tariff.",
            "constructor": "Raw discovery and atlas vectors retained. A separate illustrative stage tariff sums their entries; these overlapping stage counters are not CPU operations or human time.",
            "repeat": "Crossover repeats the displayed query without committing, with full materialization and no full-result memoization in those particular protocols. The separately executed same-query result cache is an additional stay option after the first execution. Native return invalidates the atlas and requires the separately reported rebuild; the crossover is not applicable across such changes. Cold later-state construction includes the original compiled atlas and the new atlas; it does not claim to include unrelated prior queries.",
            "ties": "Stay on equality; no minimum among all possible readers is claimed.",
        },
        "plan_definitions": {
            "native_overview_affected_cache": "Indexed decoded primitive tables, typed DAG, current node cache, and only affected ancestor recomputation. No full assignment is copied for rejected candidates.",
            "contextual_response_switch": "Complete current actual-scope atlas plus indexed decoded response maps/inverse fibers. One orientation and one entry action; equal function IDs reuse a single fiber read.",
            "indexed_rich_overview": "The same derived atlas, map index and pinning/fiber operations in the current overview. No forced scan of the bank or scope list; no separate view-entry action.",
            "authored_linked_response": "Identical complete current scope-bound whole-response definitions supplied by an author, with identical query/return work. Unused intermediate bank functions are omitted. Definition writes and decode/index construction are charged; human invention time is unmeasured.",
            "symbolic_response_alias": "Complete finite case expressions plus actual K-to-alias definitions, supplied and charged. The reader indexes these expressions directly without binary-site decoding; unused intermediate maps are omitted. The same indexed fibers are available with no graphical entry tariff.",
            "symbolic_native_formula": "Supplied ordinary native path expression, word concatenation, or proved constant simplification, with native translation and expression definitions charged. Shared native input reads are cached within a candidate evaluation.",
        },
        "formula_audit": formula_checks,
        "native_source_preparation": {"fresh_sources": 3, "total_primitive_rows_serialized": 54,
                                      "rows_per_source": 18, "editable_input_records_per_source": 5,
                                      "native_path_definitions": [list(path) for path in paths],
                                      "base_nodes": 5, "expanded_nodes": 6,
                                      "disclosure": "Graph, cost quotient, native operations, references and permissions are supplied; actual scope responses and query choices are not supplied."},
        "cases": cases,
        "actual_rebase_protocols": [{"id": row["id"], "from_model": row["from_model"], "to_model": row["to_model"],
                                     "status": row["result"]["status"], "work": row["result"].get("work", {}),
                                     "core_scalar": row["result"].get("scalar_use_cost", 0),
                                     "serialized_output": ledger(row["result"], [r["id"] for r in models[row["to_model"]]["inputs"]])}
                                    for row in late["rebases"]],
        "summary": {"cases": len(cases), "plans_per_case": len(PLAN_NAMES),
                    "strict_restricted_warm_switches": [case["id"] for case in cases if case["restricted_warm_decision"] == "switch"],
                    "strongest_stays": [case["id"] for case in cases if case["strongest_warm_decision"] == "stay"],
                    "failed_query_cases_preserved": [case["id"] for case in cases if not case["realizations"]]},
    }
    require(len(output["summary"]["strongest_stays"]) == len(cases), "Strong indexed overview unexpectedly lost; inspect rather than claim")
    (ROOT / "baseline-costs.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    write_notes(output)
    print(json.dumps({"status": output["status"], "summary": output["summary"], "formula_audit": formula_checks}, indent=2))


if __name__ == "__main__":
    main()
