#!/usr/bin/env python3
"""Compile a changing subject built from two independent native constructors.

Replica(m,r,Child): a marked set of r children must each denote the parent's
initial bit; unmarked children are unrestricted and may also equal that bit.
Membership flags are scanned and consumed. Enter(j)
deletes siblings and rebases the still-sealed selected child.

StreamSelect(F,Access,Child): a consumable native stream determines which
of two children defines the parent's original answer. F and the native
access law are input; sufficient records and the action are derived.

Every child of a layer has the same remaining public type. Internal entry
never returns a payload. Only Leaf returns a bit. No previous site/path,
history, elapsed-time signal, clone or reset is available to the reader.
Python 3.10+, standard library only.
"""

from __future__ import annotations

from copy import deepcopy
import random
from typing import Any, Callable

import branch_method
import order_method
import stream_method



def native_types(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Validate raw native types without constructing any record or policy."""
    result = []
    for raw in spec["layers"]:
        if raw["kind"] == "replica":
            m, r = raw["ports"], raw["good"]
            if type(m) is not int or type(r) is not int or not 1 <= r <= m:
                raise ValueError("invalid native replication law")
            result.append({"kind": "replica", "ports": m, "good": r})
        elif raw["kind"] == "stream":
            source = deepcopy(raw["source"])
            if "medium" in source or source.get("gate_access", "end_only") != "end_only":
                raise ValueError("this native composition has one common marker and complete scans")
            syntax = deepcopy(source)
            syntax.setdefault("read_order", list(source["variables"]))
            stream_method._circuit(syntax)  # native expression validation only
            if "access" in source:
                if "read_order" in source or source["access"].get("kind") != "permutation_before_observation":
                    raise ValueError("invalid native conveyor-loading law")
                names = set(source["variables"])
                predecessors = {v: set() for v in names}
                for edge in source["access"].get("before", []):
                    if not isinstance(edge, list) or len(edge) != 2 or any(v not in names for v in edge):
                        raise ValueError("invalid native precedence")
                    predecessors[edge[1]].add(edge[0])
                seen: set[str] = set()
                while len(seen) < len(names):
                    ready = {v for v in names - seen if predecessors[v] <= seen}
                    if not ready:
                        raise ValueError("native precedence rules have no legal loaded order")
                    seen |= ready
            result.append({"kind": "stream", "ports": 2, "native_source": source})
        else:
            raise ValueError("unknown native constructor")
    return result


def synthesize(spec: dict[str, Any]) -> dict[str, Any]:
    native_types(spec)
    layers = spec["layers"]
    if not isinstance(layers, list):
        raise ValueError("layers must be a list of native constructors")
    plans, phase_states, observations = [], 1, 0
    for index, layer in enumerate(layers):
        if layer["kind"] == "replica":
            local = branch_method.replica_structure([{"ports": layer["ports"], "good": layer["good"]}])
            required = local["minimum_peak_states"]
            count = layer["ports"]
            plans.append({"kind": "replica", "public_layer": index, "ports": layer["ports"],
                          "good": layer["good"], "minimum_states": required,
                          "capture": "default 0; first good port j with 1<=j<minimum_states sets j; then hold",
                          "continuation": "enter marker port; selected child denotes the original target",
                          "structural_certificate": local})
        elif layer["kind"] == "stream":
            raw = deepcopy(layer["source"])
            if "medium" in raw or raw.get("gate_access", "end_only") != "end_only":
                raise ValueError("mixed stages use the one shared marker and compulsory complete scans")
            order_plan = order_method.synthesize(raw) if "access" in raw else None
            source = deepcopy(order_plan["stream_source"] if order_plan else raw)
            local = stream_method.compile_raw(source)
            required = local["minimum_states"]
            count = len(source["read_order"])
            plans.append({"kind": "stream", "public_layer": index, "ports": 2,
                          "minimum_states": required, "native_source": source,
                          "derived_order_certificate": order_plan, "stream_certificate": local,
                          "continuation": "enter the panel chosen by the residual truth value"})
        else:
            raise ValueError("unknown native constructor")
        phase_states += count + 1
        observations += count
    required = max([1] + [p["minimum_states"] for p in plans])
    capacity = spec.get("marker_positions", required)
    if type(capacity) is not int or capacity < 1:
        raise ValueError("marker capacity must be a positive number of positions")
    return {"source_laws": deepcopy(spec), "layers": plans,
            "status": "possible" if capacity >= required else "impossible",
            "minimum_peak_marker_states": required, "minimum_peak_data_bits": (required - 1).bit_length(),
            "physical_marker_positions": capacity,
            "public_phase_positions": phase_states,
            "binary_public_phase_counter_bits_if_used": (phase_states - 1).bit_length(),
            "phase_is_source_independent": True,
            "native_capture_observations": observations, "native_destructive_entries": len(layers),
            "public_order_loads": sum(p["kind"] == "stream" and p["derived_order_certificate"] is not None for p in plans),
            "native_leaf_reads": 1, "marker_initializations": len(layers),
            "target_invariant": "at sealed-entry boundaries: current subject initial denotation = original initial denotation; during capture: the compiled record predicate justifies the next continuation",
            "rebase_law": "same next type; no previous site, path, action log or private reader memory",
            "optimization_scope": "exact minimum peak data states for this native grammar and shared-marker medium"}


def check_plan(spec: dict[str, Any], plan: dict[str, Any]) -> None:
    native_types(spec)
    if plan.get("source_laws") != deepcopy(spec) or len(plan.get("layers", [])) != len(spec["layers"]):
        raise ValueError("compiled plan belongs to a different native subject")
    widths, phase_states, observations = [], 1, 0
    for index, (raw, local) in enumerate(zip(spec["layers"], plan["layers"])):
        if local.get("kind") != raw["kind"] or local.get("public_layer") != index:
            raise ValueError("native layer order or kind changed")
        if raw["kind"] == "replica":
            m, r = raw["ports"], raw["good"]
            if type(m) is not int or type(r) is not int or not 1 <= r <= m:
                raise ValueError("invalid native copy law")
            required, count = m - r + 1, m
            if local.get("ports") != m or local.get("good") != r:
                raise ValueError("compiled replication law changed")
            if local["structural_certificate"] != branch_method.replica_structure([{"ports": m, "good": r}]):
                raise ValueError("false structural local certificate")
        else:
            if "access" in raw["source"]:
                order_method.check_plan(raw["source"], local["derived_order_certificate"])
                expected_source = local["derived_order_certificate"]["stream_source"]
            else:
                expected_source = raw["source"]
            if local["native_source"] != expected_source:
                raise ValueError("stream native laws changed")
            stream_method.verify(local["native_source"], local["stream_certificate"])
            required = local["stream_certificate"]["minimum_states"]
            count = len(local["native_source"]["read_order"])
        if local.get("minimum_states") != required:
            raise ValueError("incorrect local memory requirement")
        widths.append(required)
        phase_states += count + 1
        observations += count
    required = max([1] + widths)
    capacity = spec.get("marker_positions", required)
    expected = {"minimum_peak_marker_states": required,
                "minimum_peak_data_bits": (required - 1).bit_length(),
                "physical_marker_positions": capacity,
                "public_phase_positions": phase_states,
                "binary_public_phase_counter_bits_if_used": (phase_states - 1).bit_length(),
                "native_capture_observations": observations,
                "native_destructive_entries": len(widths), "native_leaf_reads": 1,
                "public_order_loads": sum(raw["kind"] == "stream" and "access" in raw["source"] for raw in spec["layers"]),
                "marker_initializations": len(widths),
                "status": "possible" if capacity >= required else "impossible"}
    if any(plan.get(k) != v for k, v in expected.items()):
        raise ValueError("incorrect composition bound, capacity or resource accounting")


def _stream_value(source: dict[str, Any], assignment: dict[str, int]) -> int:
    # Only the source generator and external verifier call the raw task evaluator.
    syntax = deepcopy(source)
    syntax.setdefault("read_order", list(source["variables"]))
    circuit = stream_method._circuit(syntax)
    return circuit.evaluate_vector([assignment[v] for v in circuit.variables])


def make_instance(spec: dict[str, Any], target: int, seed: int) -> dict[str, Any]:
    if type(target) is not int or target not in (0, 1):
        raise ValueError("initial denotation must be a bit")
    layers = native_types(spec)
    rng = random.Random(seed)

    def build(level: int, value: int) -> dict[str, Any]:
        if level == len(layers):
            return {"leaf": value}
        local = layers[level]
        if local["kind"] == "replica":
            support = sorted(rng.sample(range(local["ports"]), local["good"]))
            return {"support": support,
                    "children": [build(level + 1, value if j in support else rng.randrange(2))
                                 for j in range(local["ports"])]}
        source = local["native_source"]
        word = {v: rng.randrange(2) for v in source["variables"]}
        selected = _stream_value(source, word)
        return {"word": word, "children": [build(level + 1, value if j == selected else rng.randrange(2))
                                            for j in (0, 1)]}

    return build(0, target)


def initial_denotation(spec: dict[str, Any], instance: dict[str, Any]) -> int:
    """Audit-only source validation; never passed into a fresh-reader function."""
    layers = native_types(spec)

    def value(level: int, node: dict[str, Any]) -> int:
        if level == len(layers):
            if set(node) != {"leaf"} or type(node["leaf"]) is not int or node["leaf"] not in (0, 1):
                raise ValueError("invalid native leaf")
            return node["leaf"]
        local = layers[level]
        if len(node["children"]) != local["ports"]:
            raise ValueError("native arity differs from the homogeneous type")
        child_values = [value(level + 1, child) for child in node["children"]]
        if local["kind"] == "replica":
            support = node["support"]
            if (len(support) != local["good"] or len(set(support)) != len(support)
                    or any(type(j) is not int or not 0 <= j < local["ports"] for j in support)
                    or len({child_values[j] for j in support}) != 1):
                raise ValueError("native replica incidence/equality law violated")
            return child_values[support[0]]
        source = local["native_source"]
        if set(node["word"]) != set(source["variables"]) or any(type(b) is not int or b not in (0, 1) for b in node["word"].values()):
            raise ValueError("invalid native stream word")
        return child_values[_stream_value(source, node["word"])]

    return value(0, instance)


class NativeMixedSubject:
    """Only a public phase, next flash, sealed entry and final read are exposed."""

    def __init__(self, spec: dict[str, Any], instance: dict[str, Any]):
        self.source_laws = deepcopy(spec)
        self.__types = native_types(spec)
        initial_denotation(spec, instance)
        self.__orders = {i: (None if "access" in t["native_source"] else tuple(t["native_source"]["read_order"]))
                         for i, t in enumerate(self.__types) if t["kind"] == "stream"}
        self.__current = deepcopy(instance)
        self.__layer = 0
        self.__position = 0
        self.__finished = False
        self.__leaf_read = False

    @property
    def public_layer(self) -> int:
        return self.__layer

    @property
    def public_position(self) -> int:
        return self.__position

    def load_order(self, layer: int, order: list[str]) -> None:
        """Declared native configuration operation, before every observation."""
        if self.__layer != 0 or self.__position != 0 or self.__finished or self.__leaf_read:
            raise ValueError("conveyor orders must be loaded before the first observation")
        if layer not in self.__orders or self.__orders[layer] is not None:
            raise ValueError("this layer is not an unconfigured native conveyor")
        source = self.__types[layer]["native_source"]
        if len(order) != len(source["variables"]) or set(order) != set(source["variables"]):
            raise ValueError("loaded order is not a native-variable permutation")
        index = {v: i for i, v in enumerate(order)}
        if any(index[a] >= index[b] for a, b in source["access"].get("before", [])):
            raise ValueError("loaded order violates native precedence")
        self.__orders[layer] = tuple(order)

    def read_next(self) -> int:
        if self.__finished or self.__layer == len(self.__types):
            raise ValueError("no lawful native flash at this phase")
        local = self.__types[self.__layer]
        if local["kind"] == "replica":
            if self.__position >= local["ports"]:
                raise ValueError("all membership flags were already consumed")
            result = int(self.__position in self.__current["support"])
            self.__current["support"] = [j for j in self.__current["support"] if j != self.__position]
        else:
            order = self.__orders[self.__layer]
            if order is None:
                raise ValueError("the native conveyor has not been configured")
            if self.__position >= len(order):
                raise ValueError("all stream cells were already consumed")
            result = self.__current["word"].pop(order[self.__position])
        self.__position += 1
        return result

    def finish_capture(self) -> None:
        if self.__finished or self.__layer == len(self.__types):
            raise ValueError("capture is already closed")
        local = self.__types[self.__layer]
        count = local["ports"] if local["kind"] == "replica" else len(local["native_source"]["variables"])
        if self.__position != count:
            raise ValueError("compulsory native readings remain")
        key = "support" if local["kind"] == "replica" else "word"
        del self.__current[key]
        self.__finished = True

    def enter(self, port: int) -> None:
        if self.__layer == len(self.__types) or not self.__finished:
            raise ValueError("entry is forbidden until the native handoff")
        local = self.__types[self.__layer]
        if type(port) is not int or not 0 <= port < local["ports"]:
            raise ValueError("invalid native entry")
        self.__current = self.__current["children"][port]
        self.__layer += 1
        self.__position = 0
        self.__finished = False
        # The next visible interface is canonical. No chosen-port/path value
        # or payload is returned by this destructive operation.

    def read_leaf(self) -> int:
        if self.__layer != len(self.__types) or self.__leaf_read:
            raise ValueError("only the unread terminal Leaf reveals a value")
        self.__leaf_read = True
        return self.__current["leaf"]


def fresh_action(local: dict[str, Any], record: int) -> int:
    """Fresh reader: only static stage plan and the declared surviving marker."""
    if type(record) is not int or not 0 <= record < local["minimum_states"]:
        raise ValueError("invalid surviving marker")
    if local["kind"] == "replica":
        return record
    return stream_method.final_choice(local["stream_certificate"], record)


def execute(spec: dict[str, Any], plan: dict[str, Any], native: NativeMixedSubject,
            audit_sink: Callable[[dict[str, Any]], None] | None = None) -> dict[str, Any]:
    check_plan(spec, plan)
    if plan["status"] != "possible" or native.source_laws != plan["source_laws"]:
        raise ValueError("insufficient medium or mismatched native device")
    for local in plan["layers"]:
        if local["kind"] == "stream" and local["derived_order_certificate"] is not None:
            native.load_order(local["public_layer"], local["native_source"]["read_order"])
    reads = entries = 0
    for local in plan["layers"]:
        if native.public_layer != local["public_layer"]:
            raise ValueError("native stage differs from the compiled public phase")
        record = 0
        if audit_sink is not None:
            audit_sink({"event": "initialize_marker", "public_layer": local["public_layer"], "record": 0})
        count = local["ports"] if local["kind"] == "replica" else len(local["native_source"]["read_order"])
        for position in range(count):
            flash = native.read_next()
            if local["kind"] == "replica":
                if record == 0 and 1 <= position < local["minimum_states"] and flash:
                    record = position
            else:
                record = stream_method.update_record(local["stream_certificate"], position, record, flash)
            reads += 1
            if audit_sink is not None:
                audit_sink({"event": "capture", "public_layer": local["public_layer"],
                            "public_position": position, "flash": flash, "record_after": record})
            del flash
        native.finish_capture()
        selected = fresh_action(local, record)
        if audit_sink is not None:
            audit_sink({"event": "fresh_handoff", "public_layer": local["public_layer"],
                        "record": record, "chosen_port": selected,
                        "past_flashes": "unavailable", "site": "canonical", "payload": "not yet observed"})
        native.enter(selected)
        entries += 1
        del selected
    answer = native.read_leaf()
    if audit_sink is not None:
        audit_sink({"event": "terminal_leaf", "value": answer})
    return {"answer": answer, "native_capture_reads": reads, "destructive_entries": entries,
            "leaf_reads": 1, "public_order_loads": plan["public_order_loads"],
            "marker_placements_worst_case": len(plan["layers"]) + sum(
                int(local["minimum_states"] > 1) if local["kind"] == "replica"
                else len(local["native_source"]["read_order"]) for local in plan["layers"]),
            "peak_data_states": plan["minimum_peak_marker_states"],
            "public_phase_positions": plan["public_phase_positions"],
            "audit_history_is_not_available_to_reader": True}
