#!/usr/bin/env python3
"""Independent verification of round-04 compiled marks and native meanings.

This file never imports the producer. Every claimed contextual response is
checked by actual native assignment substitution and recursive evaluation.
"""
from __future__ import annotations

from itertools import combinations, product
import argparse
import hashlib
import json
from pathlib import Path

from reference_model import (FREEZE_SHA256, assignment, check_scope, digest,
                             eligible_scopes, evaluate, exact, native_model,
                             require, response, response_groups, substitute)


def decode_incidence(record, native_rows, native_columns):
    rows, columns, marks = record["rows"], record["columns"], record["marks"]
    require(type(rows) is list and all(type(row) is list and all(type(v) is str for v in row) for row in rows), "Incidence row keys are malformed")
    keys = [tuple(row) for row in rows]
    require(len(keys) == len(set(keys)) and set(keys) == set(native_rows), "Incidence rows omit, duplicate or invent a native key")
    require(type(columns) is list and all(type(v) is str for v in columns)
            and len(columns) == len(set(columns)) and set(columns) == set(native_columns), "Incidence columns omit, duplicate or invent a native key")
    require(type(marks) is list and len(marks) == len(rows), "Incidence mark matrix has the wrong row count")
    result = {}
    for key, bits in zip(keys, marks):
        require(type(bits) is list and len(bits) == len(columns)
                and all(type(bit) is int and bit in (0, 1) for bit in bits)
                and sum(bits) == 1, "A finite-map row must have exactly one marked binary site")
        result[key] = columns[bits.index(1)]
    return result


def function_id(input_sort, output_sort, values):
    return "F" + digest([input_sort, output_sort, list(values)])


def verify_primitive_tables(native, emitted):
    require(type(emitted) is list, "Primitive tables must be a list")
    seen = set()
    for table in emitted:
        exact(table, ("id", "arguments", "result", "rows", "columns", "marks"), "Wrong primitive incidence table fields")
        oid = table["id"]
        require(type(oid) is str and oid in native["operations"] and oid not in seen, "Primitive operation missing, duplicate or unknown")
        seen.add(oid)
        op = native["operations"][oid]
        require(table["arguments"] == list(op["arguments"]) and table["result"] == op["result"], "Wrong primitive-map native type")
        rows = product(*(native["sorts"][sort] for sort in op["arguments"]))
        decoded = decode_incidence(table, rows, native["sorts"][op["result"]])
        require(decoded == op["table"], "Primitive incidence marks disagree with the native law")
    require(seen == set(native["operations"]), "A native primitive operation was omitted")


def verify_polynomial_bank(native, bank):
    exact(bank, ("input_sort", "functions", "closure", "finite_map_bound"), "Wrong polynomial-bank fields")
    sid = bank["input_sort"]
    require(type(sid) is str and sid in native["sorts"], "Polynomial bank has unknown source sort")
    domain = native["sorts"][sid]
    require(type(bank["finite_map_bound"]) is int and bank["finite_map_bound"] == sum(len(values) ** len(domain) for values in native["sorts"].values()), "Wrong finite function bound")
    require(type(bank["functions"]) is list, "Function bank must be a list")
    functions, declarations = {}, {}
    typed_tables = set()
    for record in bank["functions"]:
        exact(record, ("id", "output_sort", "rows", "columns", "marks", "derivation"), "Wrong function-graph fields")
        fid, target = record["id"], record["output_sort"]
        require(type(fid) is str and fid not in functions and type(target) is str and target in native["sorts"], "Invalid typed function ID")
        graph = decode_incidence(record, ((v,) for v in domain), native["sorts"][target])
        values = tuple(graph[(v,)] for v in domain)
        require(fid == function_id(sid, target, values), "Function ID does not identify its actual typed map")
        require((target, values) not in typed_tables, "Equal typed maps have not been identified")
        typed_tables.add((target, values))
        functions[fid] = {"input_sort": sid, "output_sort": target, "values": values}
        declarations[fid] = record["derivation"]
    for target, values in native["sorts"].items():
        for value in values:
            require((target, tuple(value for _ in domain)) in typed_tables, "Missing constant generator")
    require((sid, tuple(domain)) in typed_tables, "Missing identity generator")
    visiting, proved = set(), set()

    def prove(fid):
        require(fid in functions and fid not in visiting, "Function derivation has a missing premise or a cycle")
        if fid in proved:
            return
        visiting.add(fid)
        definition = declarations[fid]
        require(type(definition) is dict and "kind" in definition, "Missing function construction witness")
        result = functions[fid]
        if definition["kind"] == "constant":
            exact(definition, ("kind", "value"), "Wrong constant derivation fields")
            value = definition["value"]
            require(type(value) is str and value in native["sorts"][result["output_sort"]], "Constant witness has wrong native type")
            expected = tuple(value for _ in domain)
        elif definition["kind"] == "identity":
            exact(definition, ("kind",), "Wrong identity derivation fields")
            require(result["output_sort"] == sid, "Identity witness changes native sort")
            expected = tuple(domain)
        else:
            exact(definition, ("kind", "operation", "arguments"), "Wrong application derivation fields")
            require(definition["kind"] == "apply" and definition["operation"] in native["operations"], "Unknown function constructor")
            op = native["operations"][definition["operation"]]
            arguments = definition["arguments"]
            require(type(arguments) is list and len(arguments) == len(op["arguments"])
                    and all(type(arg) is str and arg in functions for arg in arguments), "Invalid function derivation premises")
            for arg in arguments:
                prove(arg)
            require(tuple(functions[arg]["output_sort"] for arg in arguments) == op["arguments"]
                    and result["output_sort"] == op["result"], "Ill-typed pointwise application")
            expected = tuple(op["table"][tuple(functions[arg]["values"][i] for arg in arguments)] for i in range(len(domain)))
        require(result["values"] == expected, "Function marks contradict the construction witness")
        visiting.remove(fid)
        proved.add(fid)

    for fid in functions:
        prove(fid)
    require(type(bank["closure"]) is list, "Missing complete pointwise closure table")
    closure = {}
    for record in bank["closure"]:
        exact(record, ("operation", "arguments", "function_id"), "Wrong pointwise-closure record fields")
        require(type(record["operation"]) is str and record["operation"] in native["operations"]
                and type(record["arguments"]) is list and all(type(arg) is str for arg in record["arguments"]), "Malformed pointwise-closure argument")
        key = (record["operation"], tuple(record["arguments"]))
        require(key not in closure, "Duplicate pointwise-closure argument")
        closure[key] = record["function_id"]
    expected_closure = {}
    for oid, op in native["operations"].items():
        choices = [tuple(fid for fid, f in functions.items() if f["output_sort"] == sort) for sort in op["arguments"]]
        for args in product(*choices):
            values = tuple(op["table"][tuple(functions[arg]["values"][i] for arg in args)] for i in range(len(domain)))
            expected_id = function_id(sid, op["result"], values)
            require(expected_id in functions, "Function bank is not closed under a native operation")
            expected_closure[(oid, args)] = expected_id
    require(closure == expected_closure, "Pointwise-closure certificate is missing, extra or false")
    return functions


def native_from_marks(model, state=None):
    """Decode a standalone native calculation from public incidence marks only."""
    state = model["initial_state"] if state is None else state
    sorts = {record["id"]: tuple(record["values"]) for record in model["sorts"]}
    operations = []
    for table in model["primitive_tables"]:
        decoded = decode_incidence(table, product(*(sorts[s] for s in table["arguments"])), sorts[table["result"]])
        operations.append({"id": table["id"], "arguments": table["arguments"], "result": table["result"],
                           "table": [{"arguments": list(args), "value": value} for args, value in decoded.items()]})
    source = {"schema": "q128-04.native-circuit/1", "name": "Decoded incidence model",
              "sorts": model["sorts"], "operations": operations,
              "inputs": [{**record, "value": state["assignment"][record["id"]]} for record in model["inputs"]],
              "nodes": model["nodes"], "output": model["output"], "use": model["use"]}
    return native_model(source)


def verify_state(native, model, state):
    exact(state, ("model_id", "version", "assignment", "assignment_sha256"), "Wrong retained native-state fields")
    require(state["model_id"] == model["model_id"], "State belongs to a different model")
    require(type(state["version"]) is int and state["version"] >= 0, "Invalid assignment version")
    values = assignment(native, state["assignment"])
    require(state["assignment_sha256"] == digest(values), "Assignment fingerprint is stale or false")
    return values


def verify_scope_profiles(native, model, state, profiles, banks, required_scopes=None):
    values = verify_state(native, model, state)
    require(type(profiles) is list, "Scope profiles must be a list")
    seen = set()
    for profile in profiles:
        exact(profile, ("scope", "sort", "current_value", "function_id", "derivation"), "Wrong scope-response fields")
        scope = check_scope(native, values, profile["scope"])
        require(scope not in seen, "Duplicate eligible scope profile")
        seen.add(scope)
        sid = native["inputs"][scope[0]]["sort"]
        require(profile["sort"] == sid and profile["current_value"] == values[scope[0]], "Scope profile has the wrong sort or current value")
        functions = banks[sid]
        actual = response(native, scope, values)
        expected_id = function_id(sid, native["output_sort"], actual)
        require(profile["function_id"] == expected_id and expected_id in functions, "Response graph is not this scope's actual contextual response")
        derivation = profile["derivation"]
        exact(derivation, ("inputs", "constants", "nodes", "output"), "Wrong actual-context derivation fields")
        mapped_inputs = {}
        require(type(derivation["inputs"]) is list, "Missing input-binding derivation")
        for record in derivation["inputs"]:
            exact(record, ("input", "function_id"), "Wrong input-binding witness fields")
            iid, fid = record["input"], record["function_id"]
            require(type(iid) is str and iid in native["inputs"] and iid not in mapped_inputs, "Invalid or duplicated actual input-binding witness")
            vector = tuple(native["sorts"][sid]) if iid in scope else tuple(values[iid] for _ in native["sorts"][sid])
            require(fid == function_id(sid, native["inputs"][iid]["sort"], vector) and fid in functions, "Actual scope membership was changed in a context witness")
            mapped_inputs[iid] = fid
        require(set(mapped_inputs) == set(native["inputs"]), "Actual context omits an input record")
        require(type(derivation["constants"]) is list, "Malformed literal-constant witnesses")
        constants = {}
        for record in derivation["constants"]:
            exact(record, ("sort", "value", "function_id"), "Wrong constant-binding witness fields")
            sort, value, fid = record["sort"], record["value"], record["function_id"]
            require(type(sort) is str and sort in native["sorts"] and type(value) is str and value in native["sorts"][sort], "Ill-typed literal constant witness")
            require((sort, value) not in constants, "Duplicated literal constant witness")
            require(fid == function_id(sid, sort, (value,) * len(native["sorts"][sid])) and fid in functions, "False literal-constant witness")
            constants[(sort, value)] = fid
        mapped_nodes = {}
        require(type(derivation["nodes"]) is list, "Missing calculation composition witnesses")
        for record in derivation["nodes"]:
            exact(record, ("node", "operation", "arguments", "function_id"), "Wrong node-composition witness fields")
            nid = record["node"]
            require(type(nid) is str and nid in native["nodes"] and nid not in mapped_nodes, "Invalid or duplicated native node witness")
            mapped_nodes[nid] = record
        require(set(mapped_nodes) == set(native["nodes"]), "Actual context omits a calculation vertex")

        def reference_id(ref):
            if "input" in ref:
                return mapped_inputs[ref["input"]]
            if "node" in ref:
                return mapped_nodes[ref["node"]]["function_id"]
            constant = ref["constant"]
            key = (constant["sort"], constant["value"])
            require(key in constants, "A used literal constant has no derivation")
            return constants[key]

        for nid, node in native["nodes"].items():
            proof = mapped_nodes[nid]
            require(proof["operation"] == node["operation"] and proof["arguments"] == [reference_id(ref) for ref in node["arguments"]], "Node witness changes an operation, port order, or reference identity")
            vector = []
            node_model = {**native, "output": {"node": nid}}
            for value in native["sorts"][sid]:
                patched = {iid: value if iid in scope else old for iid, old in values.items()}
                vector.append(evaluate(node_model, patched))
            expected = function_id(sid, native["node_sorts"][nid], vector)
            require(proof["function_id"] == expected and expected in functions, "A node response is not the result of native substitution")
        require(derivation["output"] == reference_id(native["output"]) == profile["function_id"], "Actual-context witness is not connected to the native output")
    required = set(eligible_scopes(native, values)) if required_scopes is None else set(required_scopes)
    require(seen == required, "Scope profiles omit or invent a promised native intervention")
    return {"scope_profiles": len(seen), "native_substitution_values": sum(len(native["sorts"][native["inputs"][scope[0]]["sort"]]) for scope in seen)}


def verify_groups_and_refinement(native, state, groups, traces):
    values = assignment(native, state["assignment"])
    expected = response_groups(native, values)
    expected_groups = {(sid, function_id(sid, native["output_sort"], vector)): frozenset(scopes)
                       for (sid, vector), scopes in expected.items()}
    actual_groups = {}
    require(type(groups) is list, "Response classes must be a list")
    for group in groups:
        exact(group, ("sort", "function_id", "scopes"), "Wrong response-equivalence class fields")
        key = (group["sort"], group["function_id"])
        require(key not in actual_groups and type(group["scopes"]) is list, "Duplicate or malformed response class")
        scopes = [check_scope(native, values, scope) for scope in group["scopes"]]
        require(len(scopes) == len(set(scopes)), "Repeated scope in one response class")
        actual_groups[key] = frozenset(scopes)
    require(actual_groups == expected_groups, "Response classes are not exactly complete typed-function equality")
    pools = {}
    native_responses = {}
    for scope in eligible_scopes(native, values):
        sid = native["inputs"][scope[0]]["sort"]
        pools.setdefault((sid, values[scope[0]]), []).append(scope)
        native_responses[scope] = response(native, scope, values)
    require(type(traces) is list, "Missing partial-sketch refinement traces")
    seen = set()
    pair_count = 0
    for trace in traces:
        exact(trace, ("sort", "current_value", "stages", "separating_values"), "Wrong refinement-trace fields")
        key = (trace["sort"], trace["current_value"])
        require(key in pools and key not in seen, "Refinement trace names a duplicate or nonexistent homogeneous pool")
        seen.add(key)
        sid, current = key
        domain = native["sorts"][sid]
        probes = (current,) + tuple(value for value in domain if value != current)
        require(type(trace["stages"]) is list and len(trace["stages"]) == len(probes), "Refinement does not test the complete replacement domain")
        for index, stage in enumerate(trace["stages"]):
            exact(stage, ("probe", "tested_values", "classes"), "Wrong partial-sketch stage fields")
            tested = probes[:index + 1]
            require(stage["probe"] == probes[index] and stage["tested_values"] == list(tested), "Partial-sketch probe order or accumulated tests are wrong")
            expected_classes = {}
            for scope in pools[key]:
                observation = tuple(native_responses[scope][domain.index(value)] for value in tested)
                expected_classes.setdefault(observation, set()).add(scope)
            actual_classes = {}
            require(type(stage["classes"]) is list, "Partial-sketch classes must be a list")
            for item in stage["classes"]:
                exact(item, ("observed_outputs", "scopes"), "Wrong partial-sketch class fields")
                require(type(item["observed_outputs"]) is list and all(type(v) is str for v in item["observed_outputs"]), "Malformed observation tuple")
                observation = tuple(item["observed_outputs"])
                require(observation not in actual_classes and type(item["scopes"]) is list, "Duplicate partial-sketch class")
                scopes = [check_scope(native, values, scope) for scope in item["scopes"]]
                require(len(scopes) == len(set(scopes)), "Duplicate scope in partial-sketch class")
                actual_classes[observation] = set(scopes)
            require(actual_classes == expected_classes, "A partial-sketch class disagrees with actual native counterfactuals")
        expected_pairs = {frozenset((left, right)) for left, right in combinations(pools[key], 2)
                          if native_responses[left] != native_responses[right]}
        actual_pairs = set()
        require(type(trace["separating_values"]) is list, "Missing separating witnesses")
        for witness in trace["separating_values"]:
            exact(witness, ("left_scope", "right_scope", "value", "left_output", "right_output"), "Wrong separating-witness fields")
            left = check_scope(native, values, witness["left_scope"])
            right = check_scope(native, values, witness["right_scope"])
            pair = frozenset((left, right))
            require(left in pools[key] and right in pools[key] and pair in expected_pairs and pair not in actual_pairs, "Wrong or repeated pair of separated scopes")
            first = next(i for i, (a, b) in enumerate(zip(native_responses[left], native_responses[right])) if a != b)
            require(witness["value"] == domain[first] and witness["left_output"] == native_responses[left][first]
                    and witness["right_output"] == native_responses[right][first], "Separating value does not witness the claimed native distinction")
            actual_pairs.add(pair)
        require(actual_pairs == expected_pairs, "Not every unequal pair has a separating native operation")
        pair_count += len(actual_pairs)
    require(seen == set(pools), "Refinement omits a homogeneous native pool")
    return {"response_classes": len(expected_groups), "refinement_pools": len(pools), "separating_pairs": pair_count}


def verify_structure_and_identity(source, native, model, check_compiler=True):
    fields = ("schema", "method_sha256", "compiler_sha256", "source_sha256", "algebra_id", "model_id", "name",
              "sorts", "inputs", "nodes", "output", "output_sort", "topological_order", "use", "primitive_tables",
              "polynomial_banks", "initial_state", "scope_profiles", "profile_groups", "refinement_trace", "work", "physical_cost")
    exact(model, fields, "Wrong compiled model fields")
    require(model["schema"] == "q128-04.context-model/1" and model["method_sha256"] == FREEZE_SHA256, "Wrong model schema or frozen method")
    require(model["source_sha256"] == digest(source), "Compiled model is bound to another native source")
    if check_compiler:
        producer = Path(__file__).with_name("context_synthesis.py")
        require(producer.is_file() and model["compiler_sha256"] == hashlib.sha256(producer.read_bytes()).hexdigest(), "Producer byte hash does not match the published compiler")
    require(model["name"] == source["name"] and model["sorts"] == source["sorts"]
            and model["inputs"] == [{k: record[k] for k in ("id", "sort", "editable")} for record in source["inputs"]]
            and model["nodes"] == source["nodes"] and model["output"] == source["output"]
            and model["use"] == source["use"] and model["output_sort"] == native["output_sort"], "Compiled native structure differs from the source")
    operations = [{"id": oid, "arguments": list(op["arguments"]), "result": op["result"],
                   "table": [{"arguments": list(args), "value": op["table"][args]}
                             for args in product(*(native["sorts"][sid] for sid in op["arguments"]))]}
                  for oid, op in native["operations"].items()]
    require(model["algebra_id"] == digest({"sorts": source["sorts"], "operations": operations}), "Algebra identity does not identify the actual normalized native law")
    require(model["model_id"] == digest({key: model[key] for key in ("algebra_id", "inputs", "nodes", "output", "use")}), "Model identity omits or changes native operational data")
    order = model["topological_order"]
    require(type(order) is list and all(type(nid) is str for nid in order) and len(order) == len(set(order)) and set(order) == set(native["nodes"]), "Invalid calculation ordering")
    visited = set()
    for nid in order:
        require(all("node" not in ref or ref["node"] in visited for ref in native["nodes"][nid]["arguments"]), "A calculation is read before its argument")
        visited.add(nid)
    require(model["initial_state"]["assignment"] == native["initial_assignment"] and model["initial_state"]["version"] == 0, "Initial model state differs from native current values")


def verify_physical_counts(native, model):
    tables = model["primitive_tables"] + [f for bank in model["polynomial_banks"] for f in bank["functions"]]
    expected = {
        "primitive_binary_sites": sum(len(t["rows"]) * len(t["columns"]) for t in model["primitive_tables"]),
        "polynomial_binary_sites": sum(len(f["rows"]) * len(f["columns"]) for bank in model["polynomial_banks"] for f in bank["functions"]),
        "table_row_keys": sum(len(t["rows"]) for t in tables),
        "table_column_keys": sum(len(t["columns"]) for t in tables),
        "native_input_records": len(native["inputs"]),
        "calculation_vertices": len(native["nodes"]),
        "ordered_argument_references": sum(len(node["arguments"]) for node in native["nodes"].values()),
        "scope_witness_records": len(model["scope_profiles"]),
        "scope_member_references": sum(len(p["scope"]) for p in model["scope_profiles"]),
        "retained_assignment_values": len(native["inputs"]),
        "taught_conventions": ["typed native keys", "one marked result per table row", "ordered calculation ports",
                              "distinct input identity versus repeated reference", "scope witness versus function identity",
                              "assignment version", "explicit realization choice", "native patch return"],
    }
    require(model["physical_cost"] == expected, "Physical model counts or teaching declarations differ from the displayed data")
    work = model["work"]
    exact(work, ("discovery", "initial_contexts"), "Wrong model cost categories")
    require(all(type(section) is dict and all(type(value) is int and value >= 0 for value in section.values()) for section in work.values()), "Operation counters must be nonnegative integers")
    discovery = work["discovery"]
    require(discovery["source_operation_records"] == len(native["operations"])
            and discovery["source_operation_rows"] == sum(len(op["table"]) for op in native["source"]["operations"])
            and discovery["source_operation_native_values"] == sum(len(op["table"]) * (len(op["arguments"]) + 1) for op in native["source"]["operations"])
            and discovery["polynomial_maps_created"] == sum(len(bank["functions"]) for bank in model["polynomial_banks"]), "Native source or admitted-function counts are false")
    require(discovery["closure_candidates"] >= sum(len(bank["closure"]) for bank in model["polynomial_banks"]), "Claimed closure work cannot cover the recorded closure arguments")
    require(discovery["closure_native_table_evaluations"] >= sum(len(native["sorts"][bank["input_sort"]]) * len(bank["closure"]) for bank in model["polynomial_banks"]), "Claimed table evaluations cannot establish the closure entries")
    require(work["initial_contexts"]["scope_candidates"] == len(model["scope_profiles"])
            and work["initial_contexts"]["context_rebuilds"] == len(model["scope_profiles"])
            and work["initial_contexts"]["pointwise_compositions"] == len(model["scope_profiles"]) * len(native["nodes"]), "Scope-enumeration or context-composition counts are false")
    return expected


def verify_model(source, model, check_compiler=True):
    native = native_model(source)
    verify_structure_and_identity(source, native, model, check_compiler)
    verify_primitive_tables(native, model["primitive_tables"])
    require(type(model["polynomial_banks"]) is list, "Missing polynomial banks")
    banks = {}
    for bank in model["polynomial_banks"]:
        sid = bank["input_sort"]
        require(sid not in banks, "Duplicate polynomial source sort")
        banks[sid] = verify_polynomial_bank(native, bank)
    require(set(banks) == {record["sort"] for record in native["inputs"].values() if record["editable"]}, "Polynomial banks omit or invent an editable source sort")
    state = model["initial_state"]
    verify_state(native, model, state)
    statistics = verify_scope_profiles(native, model, state, model["scope_profiles"], banks)
    statistics.update(verify_groups_and_refinement(native, state, model["profile_groups"], model["refinement_trace"]))
    verify_physical_counts(native, model)
    displayed = native_from_marks(model)
    require(evaluate(displayed) == evaluate(native), "Decoded primitive marks give the wrong initial whole")
    for scope in eligible_scopes(native):
        require(response(displayed, scope) == response(native, scope), "Actual displayed primitive marks give wrong native intervention results")
    return {"status": "model_verified", "whole": evaluate(native), "polynomial_functions": sum(map(len, banks.values())),
            "closure_entries": sum(len(bank["closure"]) for bank in model["polynomial_banks"]), **statistics}


SCALAR_ACTIONS = ("map_row_lookups", "native_id_reads", "native_value_reads", "comparisons",
                  "native_value_writes", "answer_value_writes", "entry_actions", "return_actions", "orientation_actions")


def verify_work(work, scalar=None, phases=None):
    require(type(work) is dict and all(type(value) is int and value >= 0 for value in work.values()), "Work vector is not a nonnegative integer vector")
    if scalar is not None:
        require(type(scalar) is int and scalar == sum(work[key] for key in SCALAR_ACTIONS), "Scalar reader tariff does not sum its declared actions")
    if phases is not None:
        require(type(phases) is dict, "Phase work must be a map")
        total = {key: 0 for key in work}
        for vector in phases.values():
            require(type(vector) is dict and set(vector) == set(work), "Phase work uses different event types")
            verify_work(vector)
            for key, value in vector.items():
                total[key] += value
        require(total == work, "Phase work does not sum to the reported operation vector")


def decode_bank_functions(native, model):
    banks = {}
    for bank in model["polynomial_banks"]:
        sid = bank["input_sort"]
        functions = {}
        for function in bank["functions"]:
            target = function["output_sort"]
            graph = decode_incidence(function, ((v,) for v in native["sorts"][sid]), native["sorts"][target])
            vector = tuple(graph[(v,)] for v in native["sorts"][sid])
            require(function["id"] == function_id(sid, target, vector), "A displayed function ID does not describe its marks")
            functions[function["id"]] = {"input_sort": sid, "output_sort": target, "values": vector}
        banks[sid] = functions
    return banks


def verify_atlas(source, model, state, atlas):
    native = native_model(source)
    values = verify_state(native, model, state)
    exact(atlas, ("model_id", "version", "assignment_sha256", "whole", "profiles", "groups", "refinement_trace", "work"), "Wrong dynamic context-atlas fields")
    require(atlas["model_id"] == state["model_id"] and atlas["version"] == state["version"]
            and atlas["assignment_sha256"] == state["assignment_sha256"], "Dynamic response atlas is stale or belongs to another model")
    require(atlas["whole"] == evaluate(native, values), "Dynamic atlas whole is not the native current output")
    statistics = verify_scope_profiles(native, model, state, atlas["profiles"], decode_bank_functions(native, model))
    statistics.update(verify_groups_and_refinement(native, state, atlas["groups"], atlas["refinement_trace"]))
    verify_work(atlas["work"])
    return {"status": "atlas_verified", **statistics}


def expected_query(native, state, request):
    values = assignment(native, state["assignment"])
    require(type(request) is dict and "p" in request and set(request) <= {"p", "kind", "scope_mode", "scope", "value", "targets", "require_change"}, "Invalid external native query specification")
    p = request["p"]
    kind, mode = request.get("kind", "achievement"), request.get("scope_mode", "discover")
    genuine = request.get("require_change", False)
    require(kind in ("substitution", "achievement") and mode in ("one", "chosen", "discover") and type(genuine) is bool, "Unknown query kind, scope commitment, or change requirement")
    scopes = eligible_scopes(native, values, p)
    if mode == "one":
        require(request.get("scope") is None, "One commitment supplies a second scope")
        scopes = ((p,),)
    elif mode == "chosen":
        scopes = (check_scope(native, values, request.get("scope"), p),)
    else:
        require(request.get("scope") is None, "Discovery query supplied its useful grouping")
    sid = native["inputs"][p]["sort"]
    if kind == "substitution":
        value = request.get("value")
        require(type(value) is str and value in native["sorts"][sid] and request.get("targets") is None, "Ill-typed substitution request")
        candidate_values = (value,)
        targets = None
    else:
        require(request.get("value") is None and type(request.get("targets")) in (list, tuple, set, frozenset), "Achievement query lacks an explicit target set")
        targets = frozenset(request["targets"])
        require(all(type(v) is str and v in native["sorts"][native["output_sort"]] for v in targets), "Target set is outside the native output sort")
        candidate_values = native["sorts"][sid]
    realizations = []
    for scope in scopes:
        function = function_id(sid, native["output_sort"], response(native, scope, values))
        for value in candidate_values:
            if genuine and value == values[p]:
                continue
            answer = substitute(native, values, scope, value, p)
            if targets is not None and answer["output"] not in targets:
                continue
            realizations.append({"scope": list(scope), "value": value, "whole": answer["output"],
                                 "assignment": answer["assignment"], "function_id": function})
    successful = {tuple(r["scope"]) for r in realizations}
    minimal = {scope for scope in successful if not any(set(other) < set(scope) for other in successful)}
    return {"p": p, "kind": kind, "mode": mode, "genuine": genuine, "sort": sid,
            "scopes": scopes, "targets": targets, "realizations": realizations, "minimal": minimal}


def verify_query(source, model, state, request, result):
    """Check against the separately retained external request, not a rewritten record."""
    native = native_model(source)
    values = verify_state(native, model, state)
    expected = expected_query(native, state, request)
    require(type(result) is dict and set(result) in (
        {"record", "realizations", "minimal_successful_scopes", "status", "unresolved_choice", "work", "phase_work", "scalar_use_cost", "receipt_sha256", "data_used"},
        {"record", "realizations", "minimal_successful_scopes", "status", "unresolved_choice", "work", "phase_work", "scalar_use_cost", "receipt_sha256", "data_used", "rebase_origin_realization"}), "Wrong query-result fields")
    record = result["record"]
    exact(record, ("schema", "algebra_id", "model_id", "assignment_version", "assignment_sha256", "assignment", "binding_schema",
                   "selected_input", "sort", "current_value", "scope_mode", "scopes", "profiles", "intent", "requested_value",
                   "target_values", "require_change", "available_realizations", "choice", "record_sha256"), "Wrong operation-commitment fields")
    require(record["schema"] == "q128-04.operation-record/1" and record["algebra_id"] == model["algebra_id"]
            and record["model_id"] == model["model_id"] and record["assignment_version"] == state["version"]
            and record["assignment_sha256"] == state["assignment_sha256"] and record["assignment"] == values, "Operation record lost its exact origin/model/version")
    require(record["binding_schema"] == {"sorts": model["sorts"], "inputs": model["inputs"], "output_sort": model["output_sort"]}, "Operation record silently changes native identity or type conventions")
    require(record["selected_input"] == expected["p"] and record["sort"] == expected["sort"]
            and record["current_value"] == values[expected["p"]] and record["scope_mode"] == expected["mode"]
            and type(record["scopes"]) is list
            and len(record["scopes"]) == len(expected["scopes"])
            and {check_scope(native, values, scope, expected["p"]) for scope in record["scopes"]} == set(expected["scopes"]), "View switch changed the selected native record or scope commitment")
    require(record["intent"] == expected["kind"] and type(record["require_change"]) is bool
            and record["require_change"] == expected["genuine"] and record["choice"] is None, "View switch changed intention or silently made a choice")
    if expected["kind"] == "substitution":
        require(record["requested_value"] == request["value"] and record["target_values"] is None, "Substitution became another command or an effect request")
    else:
        require(record["requested_value"] is None and type(record["target_values"]) is list
                and len(record["target_values"]) == len(set(record["target_values"]))
                and set(record["target_values"]) == expected["targets"], "Desired effect predicate changed at the handoff")
    verify_scope_profiles(native, model, state, record["profiles"], decode_bank_functions(native, model), expected["scopes"])
    require(type(result["realizations"]) is list, "Realization fiber must be explicit")
    actual = []
    for i, answer in enumerate(result["realizations"]):
        exact(answer, ("id", "scope", "value", "whole", "assignment", "function_id"), "Wrong native-realization fields")
        require(answer["id"] == f"R{i:04d}", "Ambiguous realization identity")
        actual.append({key: value for key, value in answer.items() if key != "id"})
    def keyed(answers):
        result = {}
        for answer in answers:
            scope = check_scope(native, values, answer["scope"], expected["p"])
            key = (scope, answer["value"])
            require(key not in result, "Realization fiber repeats one native intervention")
            result[key] = {**answer, "scope": list(scope)}
        return result
    require(keyed(actual) == keyed(expected["realizations"]), "Realization fiber omits, invents, or changes a native update")
    summaries = [{key: answer[key] for key in ("scope", "value", "whole", "function_id")} for answer in actual]
    require(record["available_realizations"] == summaries, "Retained choices are not the returned native realization fiber")
    minimal = result["minimal_successful_scopes"]
    require(type(minimal) is list and len(minimal) == len({frozenset(scope) for scope in minimal})
            and {check_scope(native, values, scope, expected["p"]) for scope in minimal} == expected["minimal"], "Reported minimal successful scopes are incomplete or false")
    count = len(actual)
    require(result["status"] == ("no_realization" if count == 0 else "unique_realization" if count == 1 else "choice_required")
            and type(result["unresolved_choice"]) is bool and result["unresolved_choice"] == (count > 1), "Result hides a native impossibility or unresolved choice")
    require(record["record_sha256"] == digest({key: value for key, value in record.items() if key != "record_sha256"}), "Operation commitment fingerprint is inconsistent")
    require(result["receipt_sha256"] == digest({key: result[key] for key in ("record", "realizations", "minimal_successful_scopes")}), "Query receipt does not bind the native choices")
    verify_work(result["work"], result["scalar_use_cost"], result["phase_work"])
    require(set(result["phase_work"]) == {"entry", "action"}, "Query omits entry or action costs")
    return {"status": "query_verified", "realizations": count, "minimal_scopes": len(expected["minimal"])}


def verify_commit(source, model, state, request, query_result, committed, choice_index=None):
    verify_query(source, model, state, request, query_result)
    count = len(query_result["realizations"])
    require(count > 0 and (choice_index is not None or count == 1), "A native realization must be explicitly chosen before return")
    index = 0 if choice_index is None else choice_index
    require(type(index) is int and 0 <= index < count, "Native choice index is invalid")
    exact(committed, ("state", "whole", "choice", "record", "work", "phase_work", "scalar_use_cost", "validation_note"), "Wrong native-return fields")
    chosen = query_result["realizations"][index]
    native = native_model(source)
    verify_state(native, model, committed["state"])
    require(committed["state"]["version"] == state["version"] + 1 and committed["state"]["assignment"] == chosen["assignment"]
            and committed["whole"] == chosen["whole"] == evaluate(native, chosen["assignment"])
            and committed["choice"] == chosen, "Return changed something other than the selected native intervention")
    expected_record = dict(query_result["record"])
    expected_record["choice"] = {key: chosen[key] for key in ("scope", "value", "whole", "function_id")}
    expected_record["record_sha256"] = digest({key: value for key, value in expected_record.items() if key != "record_sha256"})
    require(committed["record"] == expected_record, "Return erased or reinterpreted the original operation commitment")
    verify_work(committed["work"], committed["scalar_use_cost"], committed["phase_work"])
    require(committed["work"]["native_value_writes"] == len(chosen["scope"]), "Return does not charge exactly its native record writes")
    return {"status": "commit_verified", "native_records_updated": len(chosen["scope"]), "whole": committed["whole"]}


def request_from_record(record):
    request = {"p": record["selected_input"], "kind": record["intent"], "scope_mode": record["scope_mode"],
               "require_change": record["require_change"]}
    if record["scope_mode"] == "chosen":
        require(len(record["scopes"]) == 1, "Chosen operation record names more than one scope")
        request["scope"] = record["scopes"][0]
    if record["intent"] == "substitution":
        request["value"] = record["requested_value"]
    else:
        request["targets"] = record["target_values"]
    return request


def verify_rebase(old_source, old_model, old_record, new_source, new_model, new_state, result,
                  preserve="command", scope_policy="retain"):
    """Check qualified continuations of a previously retained native commitment."""
    require(preserve in ("command", "effect") and scope_policy in ("retain", "rediscover"), "Unknown rebase policy")
    require(not (preserve == "command" and scope_policy == "rediscover"), "Changing the scope cannot preserve the same command")
    old_native, new_native = native_model(old_source), native_model(new_source)
    old_state = {"model_id": old_record["model_id"], "version": old_record["assignment_version"],
                 "assignment": old_record["assignment"], "assignment_sha256": old_record["assignment_sha256"]}
    verify_state(old_native, old_model, old_state)
    new_values = verify_state(new_native, new_model, new_state)
    require(old_record["record_sha256"] == digest({key: value for key, value in old_record.items() if key != "record_sha256"}), "Rebase input has an inconsistent retained-commitment fingerprint")
    original = expected_query(old_native, old_state, request_from_record(old_record))
    verify_scope_profiles(old_native, old_model, old_state, old_record["profiles"], decode_bank_functions(old_native, old_model), original["scopes"])
    def summary_key(answer):
        return (frozenset(answer["scope"]), answer["value"], answer["whole"], answer["function_id"])
    expected_summaries = [{key: answer[key] for key in ("scope", "value", "whole", "function_id")} for answer in original["realizations"]]
    require(len(old_record["available_realizations"]) == len(expected_summaries)
            and {summary_key(a) for a in old_record["available_realizations"]} == {summary_key(a) for a in expected_summaries}, "Retained origin choices no longer denote the original native query")
    chosen = old_record["choice"]
    if chosen is not None:
        require(summary_key(chosen) in {summary_key(a) for a in expected_summaries}, "Retained choice was not an original native realization")
    p = old_record["selected_input"]
    genuine = old_record["require_change"]
    entries = []
    no_choice_status = None
    if preserve == "command":
        if chosen is not None:
            commands = [chosen]
        elif old_record["intent"] == "substitution":
            commands = [{"scope": scope, "value": old_record["requested_value"]} for scope in old_record["scopes"]]
        else:
            commands = old_record["available_realizations"]
        if not commands:
            no_choice_status = "no_old_command"
        for command in commands:
            entries.append(({"p": p, "kind": "substitution", "scope_mode": "chosen", "scope": command["scope"],
                             "value": command["value"], "require_change": genuine}, None))
    elif old_record["intent"] == "achievement":
        scopes = [chosen["scope"]] if chosen is not None else old_record["scopes"]
        scopes = [None] if scope_policy == "rediscover" else scopes
        for scope in scopes:
            request = {"p": p, "kind": "achievement", "scope_mode": "discover" if scope is None else "chosen",
                       "targets": old_record["target_values"], "require_change": genuine}
            if scope is not None:
                request["scope"] = scope
            entries.append((request, None))
    else:
        origins = [chosen] if chosen is not None else old_record["available_realizations"]
        if not origins:
            no_choice_status = "no_old_effect"
        for origin in origins:
            request = {"p": p, "kind": "achievement", "scope_mode": "discover" if scope_policy == "rediscover" else "chosen",
                       "targets": [origin["whole"]], "require_change": genuine}
            if scope_policy == "retain":
                request["scope"] = origin["scope"]
            entries.append((request, origin))
    if no_choice_status is not None:
        require(result.get("status") == no_choice_status and result.get("old_context_reused") is False
                and not result.get("queries") and not result.get("query"), "A nonexistent old command/effect was silently invented")
        return {"status": "rebase_verified", "branches": 0, "qualified_limit": no_choice_status}
    valid, rejected, seen_entries = [], set(), set()
    for request, origin in entries:
        if request["scope_mode"] == "chosen":
            try:
                check_scope(new_native, new_values, request["scope"], p)
            except ValueError:
                rejected.add(frozenset(request["scope"]))
                continue
        key = digest([request, origin])
        if key not in seen_entries:
            valid.append((request, origin))
            seen_entries.add(key)
    exact(result, ("status", "from_model_id", "from_version", "to_model_id", "to_version", "preserve", "scope_policy",
                   "queries", "query", "rejected_scopes", "old_context_reused", "work", "scalar_use_cost"), "Wrong rebase-result fields")
    require(result["from_model_id"] == old_model["model_id"] and result["from_version"] == old_state["version"]
            and result["to_model_id"] == new_model["model_id"] and result["to_version"] == new_state["version"]
            and result["preserve"] == preserve and result["scope_policy"] == scope_policy
            and result["old_context_reused"] is False, "Rebase changed its declared law/assignment/intent transport")
    require(result["status"] == ("rebased" if valid else "not_permitted") and type(result["queries"]) is list
            and len(result["queries"]) == len(valid), "Rebase lost or invented a qualified continuation")
    remaining = list(result["queries"])
    total = {key: 0 for key in result["work"]}
    for request, origin in valid:
        found = None
        for i, branch in enumerate(remaining):
            record = branch["record"]
            if record["intent"] != request["kind"] or record["scope_mode"] != request["scope_mode"]:
                continue
            if request["scope_mode"] == "chosen" and {frozenset(k) for k in record["scopes"]} != {frozenset(request["scope"])}:
                continue
            if request["kind"] == "substitution" and record["requested_value"] != request["value"]:
                continue
            if request["kind"] == "achievement" and set(record["target_values"]) != set(request["targets"]):
                continue
            actual_origin = branch.get("rebase_origin_realization")
            if (origin is None) != (actual_origin is None) or (origin is not None and summary_key(origin) != summary_key(actual_origin)):
                continue
            found = i
            break
        require(found is not None, "Rebase merged origins or silently changed a pending command/effect")
        branch = remaining.pop(found)
        verify_query(new_source, new_model, new_state, request, branch)
        for key, value in branch["work"].items():
            total[key] += value
    require(not remaining, "Rebase emitted an unqualified extra branch")
    require(result["query"] == (result["queries"][0] if len(valid) == 1 else None), "Rebase silently chose among multiple continuations")
    actual_rejected = set()
    for item in result["rejected_scopes"]:
        exact(item, ("scope", "reason"), "Wrong rejected-scope evidence")
        require(type(item["reason"]) is str and item["reason"], "Rejected native scope lacks an explanation")
        actual_rejected.add(frozenset(item["scope"]))
    require(actual_rejected == rejected, "Rebase hides a scope that ceased to be permitted")
    verify_work(result["work"], result["scalar_use_cost"])
    require(all(result["work"][key] >= value for key, value in total.items()), "Rebase does not charge all emitted continuation queries")
    return {"status": "rebase_verified", "branches": len(valid), "rejected_scopes": len(rejected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("model")
    args = parser.parse_args()
    source = json.loads(Path(args.source).read_text())
    model = json.loads(Path(args.model).read_text())
    print(json.dumps(verify_model(source, model), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
