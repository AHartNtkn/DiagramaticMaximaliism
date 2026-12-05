#!/usr/bin/env python3
"""Finite contextual-response synthesis and readers using public incidence marks.

No subject, operation, input, or native value name is a dispatch key.  The
constructor is fixed by METHOD-FREEZE.md.  Reader functions never receive the
native operation-table source: they decode the compiled binary incidences.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys


SOURCE_SCHEMA = "q128-04.native-circuit/1"
MODEL_SCHEMA = "q128-04.context-model/1"
FREEZE_SHA256 = "1773eff4d327df03c50c4e2b54c686b2942a8592dc6ae65aea097944cdefced0"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, names, message):
    require(type(value) is dict and set(value) == set(names), message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return sha256(canonical(value).encode("utf-8")).hexdigest()


def function_identity(source_sort, result_sort, values):
    return "F" + digest([source_sort, result_sort, list(values)])


def work():
    return {key: 0 for key in (
        "primitive_site_reads", "function_site_reads", "map_row_lookups",
        "native_id_reads", "native_value_reads", "comparisons", "native_value_writes",
        "answer_value_writes", "entry_actions", "return_actions", "orientation_actions",
        "retained_records", "context_rebuilds", "scope_candidates", "pointwise_compositions",
        "function_table_decodes", "function_reference_reads", "cache_hits",
    )}


def add_work(left, right):
    for key, count in right.items():
        left[key] = left.get(key, 0) + count
    return left


def scalar_cost(counts):
    return sum(counts.get(key, 0) for key in (
        "map_row_lookups", "native_id_reads", "native_value_reads", "comparisons",
        "native_value_writes", "answer_value_writes", "entry_actions", "return_actions",
        "orientation_actions",
    ))


def validate_source(source):
    fields(source, ("schema", "name", "sorts", "operations", "inputs", "nodes", "output", "use"),
           "Wrong native source fields")
    require(source["schema"] == SOURCE_SCHEMA and type(source["name"]) is str, "Wrong source schema or name")
    require(type(source["sorts"]) is list and source["sorts"], "At least one native sort is required")
    sorts = {}
    for item in source["sorts"]:
        fields(item, ("id", "values"), "Wrong native sort fields")
        name, values = item["id"], item["values"]
        require(type(name) is str and name not in sorts, "Sort identities must be distinct strings")
        require(type(values) is list and values and all(type(x) is str for x in values) and len(set(values)) == len(values),
                "Native value alphabets must be nonempty lists of distinct strings")
        sorts[name] = tuple(values)
    require(type(source["operations"]) is list, "Operations must be a list")
    operations = {}
    for operation in source["operations"]:
        fields(operation, ("id", "arguments", "result", "table"), "Wrong operation fields")
        name, arguments, result = operation["id"], operation["arguments"], operation["result"]
        require(type(name) is str and name not in operations, "Operation identities must be distinct strings")
        require(type(arguments) is list and all(type(x) is str and x in sorts for x in arguments), "Unknown operation argument sort")
        require(type(result) is str and result in sorts and type(operation["table"]) is list, "Bad operation result or table")
        table = {}
        for row in operation["table"]:
            fields(row, ("arguments", "value"), "Wrong operation-table row fields")
            values = row["arguments"]
            require(type(values) is list and len(values) == len(arguments), "Wrong operation-table arity")
            require(all(type(x) is str and x in sorts[t] for x, t in zip(values, arguments)), "Operation argument outside its native sort")
            require(type(row["value"]) is str and row["value"] in sorts[result], "Operation value outside its native result sort")
            key = tuple(values)
            require(key not in table or table[key] == row["value"], "Operation table is not single-valued")
            table[key] = row["value"]
        require(set(table) == set(product(*(sorts[t] for t in arguments))), "Operation table is not total")
        operations[name] = {"id": name, "arguments": arguments, "result": result, "table": table}
    require(type(source["inputs"]) is list, "Inputs must be a list")
    inputs = {}
    for item in source["inputs"]:
        fields(item, ("id", "sort", "value", "editable"), "Wrong input fields")
        name, sort = item["id"], item["sort"]
        require(type(name) is str and name not in inputs, "Input identities must be distinct strings")
        require(type(sort) is str and sort in sorts and type(item["value"]) is str and item["value"] in sorts[sort], "Bad typed input value")
        require(type(item["editable"]) is bool, "Editable permission must be Boolean")
        inputs[name] = item
    require(type(source["nodes"]) is list, "Nodes must be a list")
    nodes = {}
    for node in source["nodes"]:
        fields(node, ("id", "operation", "arguments"), "Wrong calculation-node fields")
        require(type(node["id"]) is str and node["id"] not in nodes, "Calculation node identities must be distinct strings")
        require(type(node["operation"]) is str and node["operation"] in operations, "Unknown calculation operation")
        require(type(node["arguments"]) is list and len(node["arguments"]) == len(operations[node["operation"]]["arguments"]),
                "Wrong calculation-node arity")
        nodes[node["id"]] = node

    def reference(ref):
        require(type(ref) is dict and len(ref) == 1, "A reference must have exactly one typed tag")
        if "input" in ref:
            require(type(ref["input"]) is str and ref["input"] in inputs, "Unknown input reference")
        elif "node" in ref:
            require(type(ref["node"]) is str and ref["node"] in nodes, "Unknown node reference")
        elif "constant" in ref:
            item = ref["constant"]
            fields(item, ("sort", "value"), "Wrong constant-reference fields")
            require(type(item["sort"]) is str and item["sort"] in sorts and type(item["value"]) is str
                    and item["value"] in sorts[item["sort"]], "Bad native constant")
        else:
            raise ValueError("Unknown reference tag")
    for node in nodes.values():
        for ref in node["arguments"]:
            reference(ref)
    reference(source["output"])
    order, active, done = [], set(), set()

    def visit(name):
        require(name not in active, "Calculation references have a cycle")
        if name in done:
            return
        active.add(name)
        for ref in nodes[name]["arguments"]:
            if "node" in ref:
                visit(ref["node"])
        active.remove(name)
        done.add(name)
        order.append(name)
    for name in nodes:
        visit(name)

    def ref_sort(ref):
        if "input" in ref:
            return inputs[ref["input"]]["sort"]
        if "constant" in ref:
            return ref["constant"]["sort"]
        return operations[nodes[ref["node"]]["operation"]]["result"]
    for node in nodes.values():
        require([ref_sort(ref) for ref in node["arguments"]] == operations[node["operation"]]["arguments"],
                "Calculation reference types do not match operation arguments")
    fields(source["use"], ("scope_permission",), "Wrong native use fields")
    require(source["use"]["scope_permission"] in ("single_only", "uniform_equal_inputs"), "Unknown scope permission")
    return {"sorts": sorts, "operations": operations, "inputs": inputs, "nodes": nodes,
            "order": order, "output_sort": ref_sort(source["output"])}


def incidence(rows, columns, values):
    return {"rows": [list(row) for row in rows], "columns": list(columns),
            "marks": [[int(value == column) for column in columns] for value in values]}


def polynomial_banks(native, discovery):
    banks = []
    editable_sorts = {item["sort"] for item in native["inputs"].values() if item["editable"]}
    for source_sort, domain in native["sorts"].items():
        if source_sort not in editable_sorts:
            continue
        functions, vectors, by_sort, closure = [], {}, {t: [] for t in native["sorts"]}, []

        def include(result_sort, values, derivation):
            values = tuple(values)
            identity = function_identity(source_sort, result_sort, values)
            if identity in vectors:
                require(vectors[identity] == (result_sort, values), "Function-identity digest collision")
                return identity, False
            vectors[identity] = (result_sort, values)
            by_sort[result_sort].append(identity)
            functions.append({"id": identity, "output_sort": result_sort,
                              **incidence(((value,) for value in domain), native["sorts"][result_sort], values),
                              "derivation": derivation})
            discovery["polynomial_maps_created"] += 1
            return identity, True

        for result_sort, values in native["sorts"].items():
            for value in values:
                include(result_sort, (value,) * len(domain), {"kind": "constant", "value": value})
        include(source_sort, domain, {"kind": "identity"})
        attempted = set()
        while True:
            discovery["closure_rounds"] += 1
            before = len(functions)
            snapshot = {sort: tuple(ids) for sort, ids in by_sort.items()}
            for operation in native["operations"].values():
                for arguments in product(*(snapshot[t] for t in operation["arguments"])):
                    key = operation["id"], arguments
                    if key in attempted:
                        continue
                    attempted.add(key)
                    discovery["closure_candidates"] += 1
                    values = []
                    for i in range(len(domain)):
                        values.append(operation["table"][tuple(vectors[f][1][i] for f in arguments)])
                        discovery["closure_native_table_evaluations"] += 1
                    identity, _ = include(operation["result"], values,
                                          {"kind": "apply", "operation": operation["id"], "arguments": list(arguments)})
                    closure.append({"operation": operation["id"], "arguments": list(arguments), "function_id": identity})
            if len(functions) == before:
                break
        banks.append({"input_sort": source_sort, "functions": functions, "closure": closure,
                      "finite_map_bound": sum(len(values) ** len(domain) for values in native["sorts"].values())})
    return banks


def initial_state(model):
    return deepcopy(model["initial_state"])


def make_state(model, assignment, version=0):
    state = {"model_id": model["model_id"], "version": version, "assignment": deepcopy(assignment),
             "assignment_sha256": digest(assignment)}
    validate_state(model, state)
    return state


def validate_state(model, state):
    fields(state, ("model_id", "version", "assignment", "assignment_sha256"), "Wrong retained-state fields")
    require(state["model_id"] == model["model_id"], "Retained state belongs to a different model; explicit rebase is required")
    require(type(state["version"]) is int and state["version"] >= 0, "Assignment version must be a nonnegative integer")
    domains = {sort["id"]: sort["values"] for sort in model["sorts"]}
    inputs = {item["id"]: item for item in model["inputs"]}
    fields(state["assignment"], inputs, "A retained assignment must bind every input record exactly once")
    require(all(type(state["assignment"][name]) is str and state["assignment"][name] in domains[item["sort"]]
                for name, item in inputs.items()), "Retained assignment has an ill-typed value")
    require(state["assignment_sha256"] == digest(state["assignment"]), "Retained assignment fingerprint is false")
    return state


class MarkReader:
    """All primitive and response values enter this reader through binary marks."""
    def __init__(self, model, counts=None):
        require(model["schema"] == MODEL_SCHEMA, "Wrong compiled model schema")
        self.model = model
        self.work = work() if counts is None else counts
        self.domains = {sort["id"]: sort["values"] for sort in model["sorts"]}
        self.inputs = {item["id"]: item for item in model["inputs"]}
        self.nodes = {item["id"]: item for item in model["nodes"]}
        self.operations = {item["id"]: item for item in model["primitive_tables"]}
        self.functions = {f["id"]: (bank["input_sort"], f) for bank in model["polynomial_banks"] for f in bank["functions"]}
        self.decoded = {}

    def read(self, table, arguments, kind):
        self.work["map_row_lookups"] += 1
        self.work["native_value_reads"] += len(arguments)
        selected = None
        for row, marks in zip(table["rows"], table["marks"]):
            self.work["comparisons"] += 1
            if row == list(arguments):
                selected = marks
                break
        require(selected is not None, "No displayed row for the requested typed tuple")
        require(len(selected) == len(table["columns"]) and all(type(x) is int and x in (0, 1) for x in selected),
                "A displayed row has invalid binary sites")
        self.work[kind + "_site_reads"] += len(selected)
        require(sum(selected) == 1, "A displayed finite-map row must mark exactly one value")
        self.work["native_value_reads"] += 1
        return table["columns"][selected.index(1)]

    def primitive(self, identity, arguments):
        self.work["native_id_reads"] += 1
        return self.read(self.operations[identity], arguments, "primitive")

    def function_vector(self, identity):
        self.work["function_reference_reads"] += 1
        self.work["native_id_reads"] += 1
        if identity in self.decoded:
            self.work["cache_hits"] += 1
            return self.decoded[identity]
        require(identity in self.functions, "Context refers to an absent public polynomial map")
        source_sort, table = self.functions[identity]
        require(table["rows"] == [[value] for value in self.domains[source_sort]], "Function rows do not use the declared native input alphabet")
        values = tuple(self.read(table, (value,), "function") for value in self.domains[source_sort])
        require(function_identity(source_sort, table["output_sort"], values) == identity, "Function identity disagrees with its displayed incidences")
        self.decoded[identity] = values
        self.work["function_table_decodes"] += 1
        return values

    def bind_function(self, source_sort, result_sort, values):
        identity = function_identity(source_sort, result_sort, values)
        require(identity in self.functions and self.functions[identity][0] == source_sort
                and self.functions[identity][1]["output_sort"] == result_sort, "Derived context map is absent from its typed polynomial bank")
        require(self.function_vector(identity) == tuple(values), "Pointwise derivation and displayed response marks disagree")
        return identity

    def evaluate(self, assignment, cached=None, changed=None):
        """Evaluate typed DAG references through displayed primitive rows only."""
        values = {} if cached is None else dict(cached)
        dirty_inputs = set() if changed is None else set(changed)
        dirty_nodes = set()

        def value(ref):
            self.work["native_id_reads"] += 1
            if "input" in ref:
                self.work["native_value_reads"] += 1
                return assignment[ref["input"]]
            if "constant" in ref:
                self.work["native_value_reads"] += 1
                return ref["constant"]["value"]
            return values[ref["node"]]
        for identity in self.model["topological_order"]:
            node = self.nodes[identity]
            affected = cached is None or any(("input" in ref and ref["input"] in dirty_inputs) or
                                             ("node" in ref and ref["node"] in dirty_nodes) for ref in node["arguments"])
            if affected:
                values[identity] = self.primitive(node["operation"], [value(ref) for ref in node["arguments"]])
                dirty_nodes.add(identity)
            else:
                self.work["cache_hits"] += 1
        return value(self.model["output"]), values


def eligible_scopes(model, state, selected=None):
    validate_state(model, state)
    inputs = model["inputs"]
    if selected is not None:
        require(any(item["id"] == selected and item["editable"] for item in inputs), "Selected record is not editable")
    pools = {}
    for item in inputs:
        if item["editable"]:
            pools.setdefault((item["sort"], state["assignment"][item["id"]]), []).append(item["id"])
    result = []
    for pool in pools.values():
        largest = 1 if model["use"]["scope_permission"] == "single_only" else len(pool)
        for size in range(1, largest + 1):
            for scope in combinations(pool, size):
                if selected is None or selected in scope:
                    result.append(list(scope))
    return result


def normalize_scope(model, scope):
    require(type(scope) is list and scope and all(type(x) is str for x in scope) and len(set(scope)) == len(scope),
            "A scope must be a nonempty list of distinct native input identities")
    order = [item["id"] for item in model["inputs"]]
    require(all(name in order for name in scope), "Scope names an unknown native input")
    return [name for name in order if name in scope]


def derive_profile(reader, state, scope):
    model, counts = reader.model, reader.work
    scope = normalize_scope(model, scope)
    require(scope in eligible_scopes(model, state), "Scope is not permitted and homogeneous in the current assignment")
    counts["scope_candidates"] += 1
    counts["context_rebuilds"] += 1
    source_sort = reader.inputs[scope[0]]["sort"]
    domain = reader.domains[source_sort]
    count = len(domain)
    input_functions, node_functions, constant_functions = {}, {}, {}
    derivation = {"inputs": [], "constants": [], "nodes": [], "output": None}
    for item in model["inputs"]:
        name, target_sort = item["id"], item["sort"]
        counts["native_id_reads"] += 1
        counts["native_value_reads"] += 1
        values = domain if name in scope else [state["assignment"][name]] * count
        identity = reader.bind_function(source_sort, target_sort, values)
        input_functions[name] = (identity, tuple(values), target_sort)
        derivation["inputs"].append({"input": name, "function_id": identity})

    def reference(ref):
        counts["native_id_reads"] += 1
        if "input" in ref:
            return input_functions[ref["input"]]
        if "node" in ref:
            return node_functions[ref["node"]]
        item = ref["constant"]
        key = item["sort"], item["value"]
        if key not in constant_functions:
            values = (item["value"],) * count
            identity = reader.bind_function(source_sort, item["sort"], values)
            constant_functions[key] = identity, values, item["sort"]
            derivation["constants"].append({"sort": item["sort"], "value": item["value"], "function_id": identity})
        return constant_functions[key]
    for identity in model["topological_order"]:
        node = reader.nodes[identity]
        arguments = [reference(ref) for ref in node["arguments"]]
        operation = reader.operations[node["operation"]]
        counts["pointwise_compositions"] += 1
        values = tuple(reader.primitive(operation["id"], [arg[1][i] for arg in arguments]) for i in range(count))
        function_id = reader.bind_function(source_sort, operation["result"], values)
        node_functions[identity] = function_id, values, operation["result"]
        derivation["nodes"].append({"node": identity, "operation": operation["id"],
                                    "arguments": [arg[0] for arg in arguments], "function_id": function_id})
    output = reference(model["output"])
    derivation["output"] = output[0]
    return {"scope": scope, "sort": source_sort, "current_value": state["assignment"][scope[0]],
            "function_id": output[0], "derivation": derivation}


def profile_evidence(reader, profiles):
    groups = {}
    pools = {}
    for profile in profiles:
        groups.setdefault((profile["sort"], profile["function_id"]), []).append(profile["scope"])
        pools.setdefault((profile["sort"], profile["current_value"]), []).append(profile)
    group_rows = [{"sort": sort, "function_id": identity, "scopes": scopes} for (sort, identity), scopes in groups.items()]
    traces = []
    for (sort, current), pool in pools.items():
        probes = [current] + [value for value in reader.domains[sort] if value != current]
        stages, tested = [], []
        for probe in probes:
            tested.append(probe)
            signatures = {}
            for profile in pool:
                values = reader.function_vector(profile["function_id"])
                signature = tuple(values[reader.domains[sort].index(value)] for value in tested)
                signatures.setdefault(signature, []).append(profile["scope"])
            stages.append({"probe": probe, "tested_values": list(tested),
                           "classes": [{"observed_outputs": list(signature), "scopes": scopes}
                                       for signature, scopes in signatures.items()]})
        separators = []
        for left, right in combinations(pool, 2):
            if left["function_id"] == right["function_id"]:
                continue
            lv, rv = reader.function_vector(left["function_id"]), reader.function_vector(right["function_id"])
            index = next(i for i in range(len(lv)) if lv[i] != rv[i])
            separators.append({"left_scope": left["scope"], "right_scope": right["scope"],
                               "value": reader.domains[sort][index], "left_output": lv[index], "right_output": rv[index]})
        traces.append({"sort": sort, "current_value": current, "stages": stages, "separating_values": separators})
    return group_rows, traces


def derive_profiles(model, state):
    validate_state(model, state)
    reader = MarkReader(model)
    profiles = [derive_profile(reader, state, scope) for scope in eligible_scopes(model, state)]
    groups, trace = profile_evidence(reader, profiles)
    whole, _ = reader.evaluate(state["assignment"])
    return {"model_id": model["model_id"], "version": state["version"], "assignment_sha256": state["assignment_sha256"],
            "whole": whole, "profiles": profiles, "groups": groups, "refinement_trace": trace, "work": reader.work}


def compile_source(source):
    native = validate_source(source)
    discovery = {"source_operation_records": len(source["operations"]),
                 "source_operation_rows": sum(len(op["table"]) for op in source["operations"]),
                 "source_operation_native_values": sum(sum(len(row["arguments"]) + 1 for row in op["table"]) for op in source["operations"]),
                 "closure_candidates": 0, "closure_native_table_evaluations": 0,
                 "closure_rounds": 0, "polynomial_maps_created": 0}
    primitive_tables = []
    normalized_operations = []
    for op in native["operations"].values():
        rows = list(product(*(native["sorts"][sort] for sort in op["arguments"])))
        values = [op["table"][row] for row in rows]
        primitive_tables.append({"id": op["id"], "arguments": list(op["arguments"]), "result": op["result"],
                                 **incidence(rows, native["sorts"][op["result"]], values)})
        normalized_operations.append({"id": op["id"], "arguments": op["arguments"], "result": op["result"],
                                      "table": [{"arguments": list(row), "value": value} for row, value in zip(rows, values)]})
    algebra_id = digest({"sorts": source["sorts"], "operations": normalized_operations})
    inputs = [{"id": item["id"], "sort": item["sort"], "editable": item["editable"]} for item in source["inputs"]]
    model_id = digest({"algebra_id": algebra_id, "inputs": inputs, "nodes": source["nodes"],
                       "output": source["output"], "use": source["use"]})
    model = {"schema": MODEL_SCHEMA, "method_sha256": FREEZE_SHA256,
             "compiler_sha256": sha256(Path(__file__).read_bytes()).hexdigest(), "source_sha256": digest(source),
             "algebra_id": algebra_id, "model_id": model_id, "name": source["name"],
             "sorts": deepcopy(source["sorts"]), "inputs": inputs, "nodes": deepcopy(source["nodes"]),
             "output": deepcopy(source["output"]), "output_sort": native["output_sort"],
             "topological_order": native["order"], "use": deepcopy(source["use"]),
             "primitive_tables": primitive_tables, "polynomial_banks": polynomial_banks(native, discovery)}
    model["initial_state"] = make_state(model, {item["id"]: item["value"] for item in source["inputs"]})
    atlas = derive_profiles(model, model["initial_state"])
    model.update(scope_profiles=atlas["profiles"], profile_groups=atlas["groups"], refinement_trace=atlas["refinement_trace"])
    model["work"] = {"discovery": discovery, "initial_contexts": atlas["work"]}
    tables = primitive_tables + [f for bank in model["polynomial_banks"] for f in bank["functions"]]
    model["physical_cost"] = {
        "primitive_binary_sites": sum(len(table["rows"]) * len(table["columns"]) for table in primitive_tables),
        "polynomial_binary_sites": sum(len(f["rows"]) * len(f["columns"]) for bank in model["polynomial_banks"] for f in bank["functions"]),
        "table_row_keys": sum(len(table["rows"]) for table in tables),
        "table_column_keys": sum(len(table["columns"]) for table in tables),
        "native_input_records": len(inputs), "calculation_vertices": len(source["nodes"]),
        "ordered_argument_references": sum(len(node["arguments"]) for node in source["nodes"]),
        "scope_witness_records": len(atlas["profiles"]),
        "scope_member_references": sum(len(profile["scope"]) for profile in atlas["profiles"]),
        "retained_assignment_values": len(inputs),
        "taught_conventions": ["typed native keys", "one marked result per table row", "ordered calculation ports",
                               "distinct input identity versus repeated reference", "scope witness versus function identity",
                               "assignment version", "explicit realization choice", "native patch return"],
    }
    return model


def reader_projection(model):
    """Return the public marks, native keys/references, and retained-state fixture."""
    return {key: deepcopy(value) for key, value in model.items() if key not in ("work", "physical_cost", "source_sha256", "compiler_sha256")}


def _scope_request(model, state, selected, scope_mode, scope):
    require(type(selected) is str, "Selected input identity must be a string")
    eligible = eligible_scopes(model, state, selected)
    require(scope_mode in ("one", "chosen", "discover"), "Unknown scope commitment")
    if scope_mode == "one":
        require(scope is None, "A one-record commitment does not accept another scope")
        return [[selected]]
    if scope_mode == "chosen":
        normalized = normalize_scope(model, scope)
        require(selected in normalized and normalized in eligible, "Chosen scope is not eligible for the selected record")
        return [normalized]
    require(scope is None, "Discover mode does not accept a prechosen scope")
    return eligible


def _binding_schema(model):
    return {"sorts": deepcopy(model["sorts"]), "inputs": deepcopy(model["inputs"]), "output_sort": model["output_sort"]}


def _seal_record(record):
    record = deepcopy(record)
    record.pop("record_sha256", None)
    record["record_sha256"] = digest(record)
    return record


def _check_record(record):
    require(type(record) is dict, "Operation record must be a dictionary")
    fields(record, ("schema", "algebra_id", "model_id", "assignment_version", "assignment_sha256", "assignment",
                    "binding_schema", "selected_input", "sort", "current_value", "scope_mode", "scopes", "profiles",
                    "intent", "requested_value", "target_values", "require_change", "available_realizations", "choice", "record_sha256"),
           "Wrong operation-record fields")
    require(record["schema"] == "q128-04.operation-record/1", "Wrong operation-record schema")
    require(type(record["assignment_version"]) is int and record["assignment_version"] >= 0, "Bad retained assignment version")
    require(record["assignment_sha256"] == digest(record["assignment"]), "Operation record assignment fingerprint is false")
    payload = {key: value for key, value in record.items() if key != "record_sha256"}
    require(record["record_sha256"] == digest(payload), "Operation record changed inconsistently; create a new query or explicit rebase")
    return record


def _receipt(record, realizations, minima):
    return digest({"record": record, "realizations": realizations, "minimal_successful_scopes": minima})


def _profiles_for(model, state, scopes, reader, atlas):
    if atlas is None and state == model["initial_state"]:
        available = model["scope_profiles"]
        reader.work["cache_hits"] += len(scopes)
    elif atlas is not None:
        require(atlas["model_id"] == model["model_id"] and atlas["version"] == state["version"]
                and atlas["assignment_sha256"] == state["assignment_sha256"], "Stale context atlas; explicitly rebuild or rebase")
        available = atlas["profiles"]
        # An imported atlas is checked from marks. The compiler's initial atlas
        # is already public construction evidence, and identical copies reuse it.
        if state == model["initial_state"]:
            require(available == model["scope_profiles"], "Atlas differs from the compiled initial scope witnesses")
            reader.work["cache_hits"] += len(scopes)
        else:
            expected = [derive_profile(reader, state, candidate) for candidate in eligible_scopes(model, state)]
            require(available == expected, "Atlas does not follow from this assignment and the displayed operations")
    else:
        return [derive_profile(reader, state, scope) for scope in scopes]
    indexed = {tuple(profile["scope"]): profile for profile in available}
    require(len(indexed) == len(available), "Atlas repeats a scope")
    results = []
    for scope in scopes:
        require(tuple(scope) in indexed, "Atlas omitted an eligible scope witness")
        profile = indexed[tuple(scope)]
        require(profile["sort"] == reader.inputs[scope[0]]["sort"] and profile["current_value"] == state["assignment"][scope[0]],
                "Scope witness has a different current native binding")
        require(profile["derivation"]["output"] == profile["function_id"], "Scope response lost its calculation derivation")
        reader.function_vector(profile["function_id"])
        results.append(deepcopy(profile))
    return results


def query(model, state, p, kind="achievement", scope_mode="one", scope=None,
          value=None, targets=None, require_change=False, atlas=None):
    """Return every permitted native realization, retaining every actual scope.

    Initial compiled contexts are a charged reusable construction. A later
    context is composed from marks; an imported later atlas is verified from
    marks. The two regimes are distinguished by the returned work counts.
    """
    validate_state(model, state)
    require(kind in ("substitution", "achievement"), "Unknown query intent")
    require(type(require_change) is bool, "Genuine-change flag must be Boolean")
    scopes = _scope_request(model, state, p, scope_mode, scope)
    reader = MarkReader(model)
    selected = reader.inputs[p]
    sort, current = selected["sort"], state["assignment"][p]
    domain, output_domain = reader.domains[sort], reader.domains[model["output_sort"]]
    if kind == "substitution":
        require(type(value) is str and value in domain and targets is None, "Substitution needs one typed value and no target set")
        replacements, normalized_targets = [value], None
    else:
        require(value is None and type(targets) is list and all(type(x) is str and x in output_domain for x in targets),
                "Achievement needs a native target-value list and no replacement value")
        replacements = list(domain)
        normalized_targets = [x for x in output_domain if x in targets]
    reader.work["entry_actions"] += 1
    reader.work["orientation_actions"] += 1
    reader.work["native_id_reads"] += len(model["inputs"]) + 1
    reader.work["native_value_reads"] += len(model["inputs"]) + 1
    reader.work["retained_records"] += len(model["inputs"]) + sum(len(scope) for scope in scopes)
    profiles = _profiles_for(model, state, scopes, reader, atlas)
    entry_work = deepcopy(reader.work)
    realizations = []
    for profile in profiles:
        outputs = reader.function_vector(profile["function_id"])
        for replacement in replacements:
            reader.work["comparisons"] += 1
            if require_change and replacement == current:
                continue
            reader.work["native_value_reads"] += 1
            whole = outputs[domain.index(replacement)]
            if kind == "achievement":
                match = False
                for target in normalized_targets:
                    reader.work["comparisons"] += 1
                    if whole == target:
                        match = True
                        break
                if not match:
                    continue
            assignment = dict(state["assignment"])
            reader.work["native_value_reads"] += len(assignment)
            for name in profile["scope"]:
                assignment[name] = replacement
            reader.work["answer_value_writes"] += len(assignment) + len(profile["scope"]) + 1
            realizations.append({"id": "R" + str(len(realizations)).zfill(4), "scope": deepcopy(profile["scope"]),
                                 "value": replacement, "whole": whole, "assignment": assignment,
                                 "function_id": profile["function_id"]})
    successful = [scope for scope in scopes if any(item["scope"] == scope for item in realizations)]
    minima = [scope for scope in successful if not any(set(other) < set(scope) for other in successful)]
    record = _seal_record({"schema": "q128-04.operation-record/1", "algebra_id": model["algebra_id"],
                          "model_id": model["model_id"], "assignment_version": state["version"],
                          "assignment_sha256": state["assignment_sha256"], "assignment": deepcopy(state["assignment"]),
                          "binding_schema": _binding_schema(model), "selected_input": p, "sort": sort, "current_value": current,
                          "scope_mode": scope_mode, "scopes": deepcopy(scopes), "profiles": profiles,
                          "intent": kind, "requested_value": value, "target_values": normalized_targets,
                          "require_change": require_change,
                          "available_realizations": [{key: deepcopy(item[key]) for key in ("scope", "value", "whole", "function_id")} for item in realizations],
                          "choice": None})
    return {"record": record, "realizations": realizations, "minimal_successful_scopes": minima,
            "status": "no_realization" if not realizations else ("unique_realization" if len(realizations) == 1 else "choice_required"),
            "unresolved_choice": len(realizations) > 1, "work": reader.work,
            "phase_work": {"entry": entry_work, "action": {key: reader.work[key] - entry_work[key] for key in reader.work}},
            "scalar_use_cost": scalar_cost(reader.work), "receipt_sha256": _receipt(record, realizations, minima),
            "data_used": "Public primitive/function incidence marks, typed DAG references, retained assignment and actual scope witnesses."}


def commit(model, state, query_result, choice_index=None):
    """Apply one explicitly chosen realization, rejecting stale or altered receipts."""
    validate_state(model, state)
    require(type(query_result) is dict, "A commit needs a query receipt")
    record = _check_record(query_result["record"])
    require(record["choice"] is None, "A completed record cannot be committed again; issue a new query")
    require(record["model_id"] == model["model_id"] and record["algebra_id"] == model["algebra_id"],
            "Commitment belongs to a different algebra/model; explicit rebase is required")
    require(record["assignment_version"] == state["version"] and record["assignment_sha256"] == state["assignment_sha256"]
            and record["assignment"] == state["assignment"], "Stale commitment; explicitly rebase against the current assignment")
    require(record["binding_schema"] == _binding_schema(model), "Commitment native identities or types changed")
    require(query_result["receipt_sha256"] == _receipt(record, query_result["realizations"], query_result["minimal_successful_scopes"]),
            "Query realizations or scope choices changed inconsistently")
    expected = query(model, state, record["selected_input"], kind=record["intent"], scope_mode=record["scope_mode"],
                     scope=record["scopes"][0] if record["scope_mode"] == "chosen" else None,
                     value=record["requested_value"], targets=record["target_values"], require_change=record["require_change"])
    require(expected["record"] == record and expected["realizations"] == query_result["realizations"]
            and expected["minimal_successful_scopes"] == query_result["minimal_successful_scopes"],
            "Commitment does not follow from the actual typed scope and displayed marks")
    realizations = expected["realizations"]
    require(realizations, "No permitted native realization can be committed")
    if choice_index is None:
        require(len(realizations) == 1, "Several native realizations remain; supply an explicit choice index")
        choice_index = 0
    require(type(choice_index) is int and 0 <= choice_index < len(realizations), "Choice index is outside the exact realization fibre")
    chosen = deepcopy(realizations[choice_index])
    assignment = dict(state["assignment"])
    for name in chosen["scope"]:
        assignment[name] = chosen["value"]
    require(assignment == chosen["assignment"], "Chosen native patch differs from its returned assignment")
    counts = work()
    counts["return_actions"] = 1
    counts["orientation_actions"] = 1
    counts["native_id_reads"] = len(chosen["scope"])
    counts["native_value_reads"] = len(assignment) + 1
    counts["native_value_writes"] = len(chosen["scope"])
    counts["retained_records"] = len(assignment) + len(chosen["scope"])
    completed = dict(record)
    completed["choice"] = {key: deepcopy(chosen[key]) for key in ("scope", "value", "whole", "function_id")}
    completed = _seal_record(completed)
    total = add_work(deepcopy(counts), expected["work"])
    return {"state": make_state(model, assignment, state["version"] + 1), "whole": chosen["whole"], "choice": chosen,
            "record": completed, "work": total, "phase_work": {"receipt_validation": expected["work"], "return": counts},
            "scalar_use_cost": scalar_cost(total),
            "validation_note": "Receipt validation repeats the actual query from marks and is explicitly charged; no hidden source evaluator is used."}


def _same_native_bindings(model, binding):
    try:
        old_sorts = {item["id"]: set(item["values"]) for item in binding["sorts"]}
        new_sorts = {item["id"]: set(item["values"]) for item in model["sorts"]}
        old_inputs = {item["id"]: item["sort"] for item in binding["inputs"]}
        new_inputs = {item["id"]: item["sort"] for item in model["inputs"]}
        return old_sorts == new_sorts and old_inputs == new_inputs and binding["output_sort"] == model["output_sort"]
    except (TypeError, KeyError):
        return False


def rebase(model, new_state, record, preserve="command", scope_policy="retain"):
    """Recompute qualified continuations; never recycle an old function identity.

    Return `queries`, one checked continuation per retained command/effect
    branch, and explicit rejected scopes. An unresolved old command remains a
    family of branches. Effect rediscovery can use new scopes only when the
    caller explicitly requests it. Native renaming requires a separate explicit
    alignment; this API accepts only the same persistent IDs and value alphabets.
    """
    validate_state(model, new_state)
    record = _check_record(record)
    require(preserve in ("command", "effect") and scope_policy in ("retain", "rediscover"), "Unknown rebase commitment")
    require(not (preserve == "command" and scope_policy == "rediscover"), "Changing scope changes the command; rediscovery must preserve the intended effect")
    if not _same_native_bindings(model, record["binding_schema"]):
        return {"status": "alignment_required", "queries": [], "rejected_scopes": deepcopy(record["scopes"]),
                "reason": "Persistent input identities, sorts, or native value meanings differ; supply and verify an explicit native alignment before rebase.",
                "old_context_reused": False, "work": work()}
    p = record["selected_input"]
    inputs = {item["id"]: item for item in model["inputs"]}
    if not inputs[p]["editable"]:
        return {"status": "not_permitted", "queries": [], "rejected_scopes": deepcopy(record["scopes"]),
                "reason": "The selected native input is no longer editable.", "old_context_reused": False, "work": work()}
    choices = [record["choice"]] if record["choice"] is not None else record["available_realizations"]
    scopes = [record["choice"]["scope"]] if record["choice"] is not None else record["scopes"]
    eligible = eligible_scopes(model, new_state, p)
    rejected = [{"scope": deepcopy(scope), "reason": "Scope is not permitted or no longer has one sort and one current value."}
                for scope in scopes if scope not in eligible]
    queries, specifications, counts = [], [], work()
    if preserve == "command":
        if record["intent"] == "substitution" and record["choice"] is None:
            choices = [{"scope": scope, "value": record["requested_value"]} for scope in scopes]
        if not choices:
            return {"status": "no_old_command", "queries": [], "rejected_scopes": rejected,
                    "reason": "The old achievement request had no realizable command; preserve the effect to search again.",
                    "old_context_reused": False, "work": counts}
        for choice in choices:
            if choice["scope"] in eligible:
                specifications.append({"kind": "substitution", "scope_mode": "chosen", "scope": choice["scope"],
                                       "value": choice["value"], "targets": None})
    else:
        if record["intent"] == "achievement":
            targets = record["target_values"]
            if scope_policy == "rediscover":
                specifications.append({"kind": "achievement", "scope_mode": "discover", "scope": None, "value": None, "targets": targets})
            else:
                specifications.extend({"kind": "achievement", "scope_mode": "chosen", "scope": scope, "value": None, "targets": targets}
                                      for scope in scopes if scope in eligible)
        else:
            if not choices:
                return {"status": "no_old_effect", "queries": [], "rejected_scopes": rejected,
                        "reason": "The old substitution had no realized effect to preserve; state a desired target explicitly.",
                        "old_context_reused": False, "work": counts}
            for choice in choices:
                if scope_policy == "rediscover" or choice["scope"] in eligible:
                    specifications.append({"kind": "achievement", "scope_mode": "discover" if scope_policy == "rediscover" else "chosen",
                                           "scope": None if scope_policy == "rediscover" else choice["scope"],
                                           "value": None, "targets": [choice["whole"]], "origin_realization": deepcopy(choice)})
    unique = []
    for specification in specifications:
        if specification not in unique:
            unique.append(specification)
    for specification in unique:
        parameters = {key: value for key, value in specification.items() if key != "origin_realization"}
        result = query(model, new_state, p, require_change=record["require_change"], **parameters)
        if "origin_realization" in specification:
            result["rebase_origin_realization"] = specification["origin_realization"]
        queries.append(result)
        add_work(counts, result["work"])
    counts["native_id_reads"] += len(model["inputs"])
    counts["comparisons"] += len(model["sorts"]) + len(model["inputs"])
    return {"status": "rebased" if queries and not rejected else ("qualified_rebase" if queries else "not_permitted"),
            "from_model_id": record["model_id"], "from_version": record["assignment_version"],
            "to_model_id": model["model_id"], "to_version": new_state["version"],
            "preserve": preserve, "scope_policy": scope_policy, "queries": queries,
            "query": queries[0] if len(queries) == 1 else None, "rejected_scopes": rejected,
            "old_context_reused": False, "work": counts, "scalar_use_cost": scalar_cost(counts)}


def compare_query_plans(model, state, p, kind="achievement", scope_mode="one", scope=None,
                        value=None, targets=None, require_change=False):
    """Run a native overview and public-response plan on the identical query.

    The authored and rich-overview variants reuse the same actual response
    algorithm, with explicit entry/orientation tariffs. Symbolic redescription
    here is the typed calculation itself; a separately supplied simplification
    can be compared externally and must receive credit for its translation.
    """
    result = query(model, state, p, kind, scope_mode, scope, value, targets, require_change)
    scopes = _scope_request(model, state, p, scope_mode, scope)
    reader = MarkReader(model)
    domain = reader.domains[reader.inputs[p]["sort"]]
    replacements = domain if kind == "achievement" else [value]
    _, cache = reader.evaluate(state["assignment"])
    cache_build = deepcopy(reader.work)
    reader.work = work()
    reader.work["orientation_actions"] = 1
    rows = []
    for candidate in scopes:
        for replacement in replacements:
            reader.work["comparisons"] += 1
            if require_change and replacement == state["assignment"][p]:
                continue
            assignment = dict(state["assignment"])
            reader.work["native_value_reads"] += len(assignment)
            reader.work["native_id_reads"] += len(candidate)
            for name in candidate:
                assignment[name] = replacement
            whole, _ = reader.evaluate(assignment, cache, candidate)
            accepted = kind == "substitution"
            if kind == "achievement":
                for target in targets:
                    reader.work["comparisons"] += 1
                    if whole == target:
                        accepted = True
                        break
            if accepted:
                rows.append((candidate, replacement, assignment, whole))
                reader.work["answer_value_writes"] += len(assignment) + len(candidate) + 1
    expected = [(row["scope"], row["value"], row["assignment"], row["whole"]) for row in result["realizations"]]
    require(rows == expected, "The native overview and response reader disagree")
    linked = deepcopy(result["work"])
    rich = deepcopy(linked)
    rich["entry_actions"] = 0
    rich["orientation_actions"] = len(model["scope_profiles"])  # explicit scan of response-scope registrations
    symbolic = deepcopy(reader.work)
    symbolic["orientation_actions"] = 1
    plans = {"native_overview_with_unaffected_cache": reader.work, "contextual_response": linked,
             "hand_authored_identical_linked_views": deepcopy(linked), "rich_overview_all_responses": rich,
             "symbolic_native_calculation": symbolic}
    prices = {name: scalar_cost(counts) for name, counts in plans.items()}
    staying = min(prices[name] for name in ("native_overview_with_unaffected_cache", "rich_overview_all_responses", "symbolic_native_calculation"))
    switch = prices["contextual_response"] < staying
    saving = staying - prices["contextual_response"]
    return {"query_receipt_sha256": result["receipt_sha256"], "native_answers_agree": True,
            "plans": {name: {"work": counts, "scalar_use_cost": prices[name]} for name, counts in plans.items()},
            "construction": {"native_cache_build": cache_build, "model_physical_cost": deepcopy(model.get("physical_cost")),
                             "one_time_teaching_actions": 8,
                             "scope": "Compiled bank and initial scope construction are separately reported by compile_source; no human discovery time is assigned."},
            "decision": "switch" if switch else "stay", "strict_saving_per_query": max(0, saving),
            "teaching_only_crossover_queries": (8 // saving + 1) if saving > 0 else None,
            "limits": "Explicit query protocols, not globally optimal readers. Return/commit validation is separately measured by commit. A supplied simplified symbolic formula is a stronger additional baseline; this native calculation does not claim to exhaust it."}


def load_json(path):
    def unique(pairs):
        output = {}
        for key, value in pairs:
            require(key not in output, "Duplicate JSON field: " + key)
            output[key] = value
        return output
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        require(args.source.resolve() != args.output.resolve(), "Source and model paths must differ")
        model = compile_source(load_json(args.source))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(model, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"written": str(args.output), "model_id": model["model_id"],
                          "polynomial_maps": sum(len(bank["functions"]) for bank in model["polynomial_banks"]),
                          "eligible_scopes": len(model["scope_profiles"])}))
        return 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        print("Context synthesis: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
