#!/usr/bin/env python3
"""Generate fresh, replacement, membership-edit, and relation-edit evidence."""

from __future__ import annotations

import json
import sys

from fanout import load, ProbeDevice, Reader


def json_bytes(value):
    return len(json.dumps(value, separators=(",", ":")).encode())


def host_bytes(value, seen=None):
    """CPython object-size receipt; repeated references are counted once."""
    seen = set() if seen is None else seen
    if id(value) in seen:
        return 0
    seen.add(id(value))
    size = sys.getsizeof(value)
    if isinstance(value, dict):
        size += sum(host_bytes(k, seen) + host_bytes(v, seen) for k, v in value.items())
    elif isinstance(value, (list, tuple)):
        size += sum(host_bytes(item, seen) for item in value)
    return size


class Replay:
    def __init__(self):
        self.scenes = {}
        self.readers = {}

    def scene(self, name, c, source_relation, a, b, *, left=None, right=None,
              previous=None, reused_side="right", raw_reuse=False,
              transition=None, operations=None):
        if name in self.scenes:
            raise ValueError("duplicate scene")
        work = {}
        if left is None:
            lw = {}
            left = load(c, "left", a, lw)
            work.update({"left_" + k: v for k, v in lw.items()})
        if right is None:
            rw = {}
            right = load(c, "right", b, rw)
            work.update({"right_" + k: v for k, v in rw.items()})
        device = ProbeDevice(c, left, right)
        if previous is None:
            reader = Reader(c, device)
        else:
            old = self.scenes[previous]
            cache = old["operations"][-1]["evidence_after"][reused_side]
            if raw_reuse:
                if reused_side != "right":
                    raise ValueError("raw strip reuse is available only on the right")
                cache = {address: bit for address, bit in cache.items()
                         if c["tree_cells"] <= address < c["data_cells"]}
            cache_input = {"left": {}, "right": {}}
            cache_input[reused_side] = cache
            reader = Reader(c, device, cache_input)
            if raw_reuse:
                reader.prepare_warm()
            elif reused_side == "right" and self.readers[previous].warm is not None:
                reader.warm = self.readers[previous].warm
                reader.work["reused_warm_index_bits"] = reader.warm_bits()
        work.update({"setup_" + k: v for k, v in reader.work.items()})
        work["probe_device_snapshot_binary_bits"] = device.snapshot_binary_bits
        record = {"name": name, "convention": c, "left": left, "right": right,
                  "sources": {"left": list(a), "right": list(b)},
                  "source_relation": source_relation, "load_work": work, "operations": []}
        if previous is not None:
            record.update({"reuse_from": {"scene": previous,
                                         "operation": len(self.scenes[previous]["operations"]) - 1},
                           "reused_side": reused_side})
            if raw_reuse:
                record["reuse_addresses"] = list(range(c["tree_cells"], c["data_cells"]))
        if transition is not None:
            record["transition"] = transition
        for opname, task, pair in (operations or [("locate", "find", None)]):
            record["operations"].append(reader.operation(opname, task, pair))
        record["artifact_costs"] = {
            "packed_layer_state_bits": left["metrics"]["serialized_layer_binary_bits"] +
                                       right["metrics"]["serialized_layer_binary_bits"],
            "public_relation_bits": c["relation_code"]["storage_bits"],
            "public_convention_json_bytes": json_bytes(c),
            "public_convention_python_bytes": host_bytes(c),
            "layer_python_bytes": host_bytes([left, right]),
            "reader_cache_python_bytes": host_bytes(reader.cache),
            "reader_warm_index_python_bytes": host_bytes(reader.warm),
            "reader_work_counter_python_bytes": host_bytes(reader.work),
            "transcript_json_bytes": json_bytes(record["operations"]),
            "audit_source_membership_bits": 2 * c["n"],
            "audit_source_relation_bits": c["n"] ** 2,
        }
        self.scenes[name], self.readers[name] = record, reader
        return record
