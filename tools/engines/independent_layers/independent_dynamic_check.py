#!/usr/bin/env python3
"""Independently audit fanout drawings, private indexes, and reader evidence.

No production drawing, relation codec, loader, or reader is imported. Audit
rows reconstruct the submitted marks only. Evidence sufficiency is a separate
calculation over all source rows consistent with recorded two-bit probes.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path
import sys
from typing import Any


SIDES = ("left", "right")


class AuditError(ValueError):
    """A drawing or transcript violates the stated public convention."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AuditError(message)


def integer(value: Any, description: str, minimum: int = 0) -> int:
    require(type(value) is int and value >= minimum,
            f"{description} must be an integer >= {minimum}")
    return value


def bits(value: Any, length: int, description: str) -> list[int]:
    require(isinstance(value, list) and len(value) == length,
            f"{description} has the wrong length")
    require(all(type(bit) is int and bit in (0, 1) for bit in value),
            f"{description} must have only binary integers")
    return value


def relation_audit(code: Any, n: int, source: Any, context: str) -> list[list[int]]:
    """Decode both public formats independently and check their packed charges."""
    require(isinstance(code, dict), f"{context}: relation_code must be a dictionary")
    common = {"format", "mode", "n", "exception_count", "key_bits", "word_bits",
              "header_bits", "payload_bits", "storage_bits", "construction_work"}
    mode = code.get("mode")
    require(mode in ("successor_xor", "dense"), f"{context}: unknown relation codec mode")
    expected_keys = common | ({"row_exceptions", "column_exceptions"}
                              if mode == "successor_xor" else {"words"})
    require(set(code) == expected_keys,
            f"{context}: relation codec has missing or unexpected fields")
    require(code["format"] == "independent-layers-relation-v1", f"{context}: unknown relation codec format")
    require(type(code["n"]) is int and code["n"] == n,
            f"{context}: relation codec n does not match the drawing")
    total = n * n
    key_width = max(1, (total - 1).bit_length())
    word_width = max(64, (total + 1).bit_length())
    header = 9 + 2 * n.bit_length() - 1 + max(1, total.bit_length())
    for key, expected in (("key_bits", key_width), ("word_bits", word_width),
                          ("header_bits", header)):
        require(type(code[key]) is int and code[key] == expected,
                f"{context}: relation codec {key} is incorrect")
    count = integer(code["exception_count"], f"{context}: relation exception count")
    require(count <= total, f"{context}: too many relation exceptions")
    work = code["construction_work"]
    require(isinstance(work, dict) and all(isinstance(key, str) and key for key in work),
            f"{context}: relation construction_work must list named counters")
    work_keys = {"source_entry_reads", "source_entry_validations", "base_tests",
                 "key_comparisons", "exception_keys_read", "exception_keys_written",
                 "dense_word_reads", "dense_word_writes", "bit_tests", "candidate_names_tested",
                 "result_names_written", "snapshot_keys_copied", "snapshot_words_copied",
                 "list_items_shifted", "rebuild_entry_tests", "representation_switches",
                 "temporary_peak_bits"}
    require(set(work) <= work_keys, f"{context}: relation construction_work has unexpected fields")
    for key, value in work.items():
        integer(value, f"{context}: relation construction_work {key}")
    if mode == "successor_xor":
        rows, columns = code["row_exceptions"], code["column_exceptions"]
        for values, label in ((rows, "row"), (columns, "column")):
            require(isinstance(values, list) and len(values) == count,
                    f"{context}: relation {label} exception index has the wrong length")
            require(all(type(value) is int and 0 <= value < total for value in values),
                    f"{context}: relation {label} exception key is out of range")
            require(values == sorted(set(values)),
                    f"{context}: relation {label} exceptions must be sorted and unique")
        transposed = sorted((key % n) * n + key // n for key in rows)
        require(columns == transposed,
                f"{context}: relation column exception index is not the row index transpose")
        exception_keys = set(rows)
        decoded = [[int(b == a or b == a + 1) ^ int(a * n + b in exception_keys)
                    for b in range(n)] for a in range(n)]
        payload = 2 * count * key_width
    else:
        words = code["words"]
        require(isinstance(words, list) and len(words) == (total + word_width - 1) // word_width,
                f"{context}: dense relation word count is incorrect")
        require(all(type(word) is int and 0 <= word < (1 << word_width) for word in words),
                f"{context}: dense relation word exceeds its charged width")
        used_last = total - word_width * (len(words) - 1)
        require(words[-1] >> used_last == 0, f"{context}: dense relation high padding must be zero")
        decoded = [[(words[(a * n + b) // word_width] >> ((a * n + b) % word_width)) & 1
                    for b in range(n)] for a in range(n)]
        payload = len(words) * word_width
    actual_count = sum(decoded[a][b] != int(b == a or b == a + 1)
                       for a in range(n) for b in range(n))
    require(count == actual_count, f"{context}: relation exception_count is false")
    for key, expected in (("payload_bits", payload), ("storage_bits", header + payload)):
        require(type(code[key]) is int and code[key] == expected,
                f"{context}: relation codec {key} undercounts or miscounts public storage")
    require(isinstance(source, list) and len(source) == n,
            f"{context}: source_relation must provide n audit rows")
    for a, row in enumerate(source):
        bits(row, n, f"{context}: source_relation row {a + 1}")
    require(decoded == source,
            f"{context}: decoded public relation codec differs from source_relation")
    return decoded


def convention_audit(convention: Any, source_relation: Any, context: str) -> dict[str, Any]:
    require(isinstance(convention, dict), f"{context}: convention must be a dictionary")
    fields = {"format", "n", "mode", "mode_id", "k", "requested_height", "height",
              "branch", "levels", "tree_cells", "data_cells", "relation_code",
              "header_width", "header_bits", "columns", "inner_rows", "footprint"}
    require(set(convention) == fields, f"{context}: convention has missing or unexpected fields")
    require(convention["format"] == "independent-layers-dynamic-v2" and convention["mode"] == "fanout",
            f"{context}: unsupported dynamic convention")
    require(type(convention["mode_id"]) is int and convention["mode_id"] == 5,
            f"{context}: fanout mode_id must be five")
    require(convention["k"] is None, f"{context}: fanout declares no run promise")
    n = integer(convention["n"], f"{context}: n", 1)
    h = integer(convention["requested_height"], f"{context}: requested_height", 1)
    require(h <= max(1, (n - 1).bit_length()),
            f"{context}: requested_height exceeds ceil(log2 n)")
    low, high = 2, max(2, n)
    while low < high:
        middle = (low + high) // 2
        if middle ** h >= n:
            high = middle
        else:
            low = middle + 1
    branch = low
    actual_height, top_capacity = 1, branch
    while top_capacity < n:
        top_capacity *= branch
        actual_height += 1
    expected_levels = []
    start, counter_start = 0, 0
    for level in range(actual_height):
        size = branch ** level
        count = (n + size - 1) // size
        expected_levels.append({"level": level, "block_size": size, "count": count,
                                "start": start, "counter_start": counter_start if level else None,
                                "counter_width": min(n, size).bit_length() if level else 0})
        start += count
        counter_start += count if level else 0
    levels = convention["levels"]
    require(isinstance(levels, list) and levels == expected_levels,
            f"{context}: fanout levels do not follow the public partition rule")
    # Equality alone would identify True with 1; metadata is strictly integral.
    for level in levels:
        for key, value in level.items():
            if key != "counter_start" or value is not None:
                integer(value, f"{context}: level {key}")
    data_cells = start + n
    width = max(1, max(n, data_cells, 5, h).bit_length())
    header_bits = 4 * width + 1
    cells = data_cells + header_bits
    columns = math.isqrt(cells)
    columns += int(columns * columns < cells)
    inner_rows = (cells + columns - 1) // columns
    footprint = (columns + 2) * (inner_rows + 2)
    expected = {"height": actual_height, "branch": branch, "tree_cells": start,
                "data_cells": data_cells, "header_width": width, "header_bits": header_bits,
                "columns": columns, "inner_rows": inner_rows, "footprint": footprint}
    for key, value in expected.items():
        require(type(convention[key]) is int and convention[key] == value,
                f"{context}: {key} disagrees with independently derived grid geometry")
    relation = relation_audit(convention["relation_code"], n, source_relation, context)
    return {**convention, "relation": relation}


def audit_layers(scene: dict[str, Any], c: dict[str, Any], context: str
                 ) -> dict[str, list[frozenset[int]]]:
    source = scene.get("sources")
    require(isinstance(source, dict) and set(source) == set(SIDES),
            f"{context}: sources must give exactly the two raw membership rows")
    supports = {}
    for side in SIDES:
        row = bits(source[side], c["n"], f"{context}: {side} audit source")
        layer = scene.get(side)
        require(isinstance(layer, dict) and set(layer) == {"side", "data", "grid", "update_index", "metrics"},
                f"{context}: {side} layer has missing or unexpected fields")
        require(layer["side"] == side, f"{context}: {side} layer has the wrong side label")
        supports[side] = supports_for_layout(c, side)
        expected_data = reconstruct_data(row, c, side, supports[side])
        data = bits(layer["data"], c["data_cells"], f"{context}: {side} data")
        require(data == expected_data, f"{context}: {side} data marks disagree with independent reconstruction")
        grid = bits(layer["grid"], c["footprint"], f"{context}: {side} grid")
        require(grid == reconstruct_grid(data, c, side),
                f"{context}: {side} grid marks, requested-height header, padding, or registration are incorrect")
        expected_index = reconstruct_update_index(row, c, side)
        index = layer["update_index"]
        require(isinstance(index, dict) and set(index) == {"gray", "parity", "bit_capacity"},
                f"{context}: {side} update_index has incorrect fields")
        require(isinstance(index["gray"], list) and all(type(value) is int and value >= 0 for value in index["gray"]),
                f"{context}: {side} private counter Gray states must be nonnegative integers")
        bits(index["parity"], len(expected_index["parity"]), f"{context}: {side} private counter parity")
        integer(index["bit_capacity"], f"{context}: {side} private counter capacity")
        require(index == expected_index,
                f"{context}: {side} private counter update_index disagrees with reconstructed counts or capacity")
        capacity = expected_index["bit_capacity"]
        accounting = len(data).bit_length() + len(grid).bit_length() + capacity.bit_length()
        metric_values = {
            "occupied_payload": sum(data), "occupied_grid": sum(grid),
            "addressable_footprint": len(grid), "private_update_index_bits": capacity,
            "private_update_index_occupied_bits": sum(value.bit_count() for value in index["gray"]) + sum(index["parity"]),
            "retained_accounting_bits": accounting,
            "source_dependent_storage_bits": len(data) + len(grid) + capacity + accounting,
            "retained_payload_mirror_bits": len(data),
            "serialized_layer_binary_bits": len(data) + len(grid) + capacity + accounting,
            "probe_device_snapshot_bits": len(grid), "source_bits_read": c["n"],
        }
        metrics = layer["metrics"]
        require(isinstance(metrics, dict) and set(metrics) == set(metric_values),
                f"{context}: {side} metrics have missing or unexpected fields")
        for key, expected in metric_values.items():
            require(type(metrics.get(key)) is int and metrics[key] == expected,
                    f"{context}: {side} metric {key} is incorrect or missing")
    return supports


def supports_for_layout(c: dict[str, Any], side: str) -> list[frozenset[int]]:
    """Return the exact set of raw membership indices ORed at every address."""
    require(side in SIDES, "Unknown layer side")
    n = c["n"]
    neighbors = [frozenset(b for b, bit in enumerate(row) if bit)
                 for row in c["relation"]]
    result: list[frozenset[int]] = []
    for level in c["levels"]:
        size = level["block_size"]
        for lo in range(0, n, size):
            interval = range(lo, min(n, lo + size))
            if side == "left":
                result.append(frozenset(interval))
            else:
                result.append(frozenset().union(*(neighbors[a] for a in interval)))
    result.extend(frozenset() if side == "left" else frozenset((b,))
                  for b in range(n))
    return result


def reconstruct_data(row: list[int], c: dict[str, Any], side: str,
                     supports: list[frozenset[int]] | None = None) -> list[int]:
    if supports is None:
        supports = supports_for_layout(c, side)
    return [int(any(row[index] for index in support)) for support in supports]


def reconstruct_update_index(row: list[int], c: dict[str, Any], side: str) -> dict[str, Any]:
    """Recompute true counts; do not trust either serialized ORs or counters."""
    leaves = (row if side == "left" else
              [int(any(bit and row[b] for b, bit in enumerate(neighbors)))
               for neighbors in c["relation"]])
    gray, parity = [], []
    capacity = 0
    for level in c["levels"][1:]:
        size = level["block_size"]
        for lo in range(0, c["n"], size):
            count = sum(leaves[lo:lo + size])
            gray.append(count ^ (count >> 1))
            parity.append(count & 1)
            capacity += level["counter_width"] + 1
    return {"gray": gray, "parity": parity, "bit_capacity": capacity}


def reconstruct_grid(data: list[int], c: dict[str, Any], side: str) -> list[int]:
    values = (c["n"], c["data_cells"], 5, c["requested_height"])
    header = [(value >> shift) & 1 for value in values
              for shift in range(c["header_width"])] + [int(side == "right")]
    interior = header + data
    interior += [0] * (c["columns"] * c["inner_rows"] - len(interior))
    pitch = c["columns"] + 2
    grid = [1] * c["footprint"]
    for address, bit in enumerate(interior):
        y, x = divmod(address, c["columns"])
        grid[(y + 1) * pitch + x + 1] = bit
    return grid


def normalize_cache(cache: Any, data_cells: int, context: str) -> dict[str, dict[int, int]]:
    require(isinstance(cache, dict) and set(cache) == set(SIDES),
            f"{context}: cache must have exactly left and right dictionaries")
    normalized = {}
    for side in SIDES:
        require(isinstance(cache[side], dict), f"{context}: {side} cache must be a dictionary")
        entries = {}
        for key, value in cache[side].items():
            if type(key) is int:
                address = key
            else:
                require(isinstance(key, str) and key.isascii() and key.isdigit(),
                        f"{context}: invalid cache address {key!r}")
                address = int(key)
                require(str(address) == key, f"{context}: noncanonical cache address")
            require(0 <= address < data_cells, f"{context}: cached address is outside the data layout")
            require(address not in entries, f"{context}: duplicate normalized cache address")
            require(type(value) is int and value in (0, 1), f"{context}: cache value must be binary")
            entries[address] = value
        normalized[side] = entries
    return normalized


def pair_indices(pair: Any, n: int, context: str) -> tuple[int, int]:
    require(isinstance(pair, list) and len(pair) == 2 and
            all(type(value) is int and 1 <= value <= n for value in pair),
            f"{context}: pair must give two in-range names")
    return pair[0] - 1, pair[1] - 1


def validate_result_shape(operation: dict[str, Any], n: int, context: str) -> None:
    task, result = operation.get("task"), operation.get("result")
    require(task in ("find", "verify", "acquire_right"), f"{context}: unknown task")
    require(isinstance(result, dict), f"{context}: result must be a dictionary")
    if task == "acquire_right":
        require(result == {"kind": "acquired", "side": "right"},
                f"{context}: acquisition requires the acquired-right result")
    elif task == "verify":
        pair_indices(operation.get("pair"), n, context)
        require(set(result) == {"kind", "value"} and result["kind"] == "verified"
                and type(result["value"]) is bool,
                f"{context}: verification requires a Boolean verified result")
    else:
        require(result.get("kind") in ("witness", "negative"),
                f"{context}: find requires a witness or negative result")
        if result["kind"] == "witness":
            require(set(result) == {"kind", "pair"}, f"{context}: invalid witness fields")
            pair_indices(result.get("pair"), n, context)
        else:
            require(set(result) == {"kind"}, f"{context}: invalid negative-result fields")


def result_is_correct(operation: dict[str, Any], left: list[int], right: list[int],
                      relation: list[list[int]]) -> bool:
    result = operation["result"]
    if operation["task"] == "acquire_right":
        return True
    if operation["task"] == "verify":
        a, b = operation["pair"][0] - 1, operation["pair"][1] - 1
        return result["value"] == bool(left[a] and right[b] and relation[a][b])
    if result["kind"] == "witness":
        a, b = result["pair"][0] - 1, result["pair"][1] - 1
        return bool(left[a] and right[b] and relation[a][b])
    return not any(left[a] and right[b] and bit
                   for a, row in enumerate(relation) for b, bit in enumerate(row))


def candidate_encodings(c: dict[str, Any], supports: dict[str, list[frozenset[int]]]
                        ) -> dict[str, list[tuple[list[int], list[int]]]]:
    rows = [list(values) for values in itertools.product((0, 1), repeat=c["n"])]
    return {side: [(row, reconstruct_data(row, c, side, supports[side])) for row in rows]
            for side in SIDES}


def exhaustive_evidence(operation: dict[str, Any], evidence: dict[str, dict[int, int]],
                        c: dict[str, Any], encodings: dict[str, Any], context: str) -> dict[str, Any]:
    candidates = {
        side: [row for row, data in encodings[side]
               if all(data[address] == bit for address, bit in evidence[side].items())]
        for side in SIDES
    }
    require(all(candidates.values()), f"{context}: no legal rows agree with the evidence")
    checked = 0
    for left in candidates["left"]:
        for right in candidates["right"]:
            checked += 1
            require(result_is_correct(operation, left, right, c["relation"]),
                    f"{context}: evidence does not establish {operation['result']['kind']}; "
                    "a consistent legal scene changes the answer")
    return {"method": "exhaustive_legal_rows", "enumeration_performed": True,
            "left_rows": len(candidates["left"]), "right_rows": len(candidates["right"]),
            "consistent_scene_pairs_checked": checked}


def structural_evidence(operation: dict[str, Any], evidence: dict[str, dict[int, int]],
                        c: dict[str, Any], supports: dict[str, list[frozenset[int]]],
                        context: str) -> dict[str, Any]:
    """Exact inference for positive OR clauses and zero-forced memberships.

    Once observed zeros remove their indices, every remaining variable can
    equal one in a consistent row. A variable is forced to one exactly when
    some residual positive clause is its singleton. The two rows vary
    independently, so these facts decide every specified witness, named-pair
    verification, and negative relation query without using audit sources.
    """
    forced, possible = {}, {}
    for side in SIDES:
        zero = set().union(*(supports[side][address]
                             for address, bit in evidence[side].items() if bit == 0))
        clauses = [supports[side][address] - zero
                   for address, bit in evidence[side].items() if bit == 1]
        require(all(clauses), f"{context}: OR evidence has an impossible positive clause")
        forced[side] = set().union(*(clause for clause in clauses if len(clause) == 1))
        possible[side] = set(range(c["n"])) - zero
    result, relation = operation["result"], c["relation"]
    if operation["task"] == "acquire_right":
        proved = True
    elif operation["task"] == "verify":
        a, b = pair_indices(operation["pair"], c["n"], context)
        proved = (bool(relation[a][b]) and a in forced["left"] and b in forced["right"]
                  if result["value"] else
                  not relation[a][b] or a not in possible["left"] or b not in possible["right"])
    elif result["kind"] == "witness":
        a, b = pair_indices(result["pair"], c["n"], context)
        proved = bool(relation[a][b]) and a in forced["left"] and b in forced["right"]
    else:
        proved = not any(relation[a][b] for a in possible["left"] for b in possible["right"])
    require(proved, f"{context}: structural evidence does not establish {result['kind']}")
    return {"method": "exact_monotone_or_certificate", "enumeration_performed": False,
            "forced_one_counts": {side: len(forced[side]) for side in SIDES},
            "possible_one_counts": {side: len(possible[side]) for side in SIDES},
            "consistent_scene_pairs_checked": 0}


def parse_reuse(scene: dict[str, Any], context: str) -> tuple[str, int, str] | None:
    reference = scene.get("reuse_from")
    if reference is None:
        require(scene.get("reused_side") is None and scene.get("reuse_addresses") is None,
                f"{context}: reuse metadata has no predecessor")
        return None
    require(isinstance(reference, dict) and set(reference) == {"scene", "operation"},
            f"{context}: reuse_from must name a scene and operation index")
    name = reference["scene"]
    require(isinstance(name, str) and name, f"{context}: invalid reused scene name")
    index = integer(reference["operation"], f"{context}: reused operation")
    side = scene.get("reused_side")
    require(side in SIDES, f"{context}: reused_side must name one unchanged side")
    return name, index, side


def data_grid_index(c: dict[str, Any], address: int) -> int:
    y, x = divmod(c["header_bits"] + address, c["columns"])
    return (y + 1) * (c["columns"] + 2) + x + 1


def audit_transition(scene: dict[str, Any], previous: dict[str, Any],
                     c: dict[str, Any], old_c: dict[str, Any], context: str) -> dict[str, Any]:
    """Check the edit named by audit metadata and independently recount net writes."""
    transition = scene["transition"]
    kind = transition.get("kind")
    require(kind in ("bit_flip", "flip", "relation_edit"), f"{context}: unknown transition kind")
    require(all(c[key] == old_c[key] for key in c if key not in {"relation", "relation_code"}),
            f"{context}: transition changed public grid geometry")
    if kind in ("bit_flip", "flip"):
        side = transition.get("side")
        require(side in SIDES, f"{context}: bit-flip transition has an invalid side")
        name = integer(transition.get("name"), f"{context}: transition membership name", 1)
        require(name <= c["n"], f"{context}: transition membership name is out of range")
        require(c["relation"] == old_c["relation"], f"{context}: bit-flip transition changed the relation")
        for current_side in SIDES:
            changes = [i for i, (before, after) in enumerate(zip(previous["sources"][current_side],
                                                               scene["sources"][current_side])) if before != after]
            expected = [name - 1] if current_side == side else []
            require(changes == expected, f"{context}: bit-flip transition names the wrong source difference")
        other = "right" if side == "left" else "left"
        require(scene[other] == previous[other], f"{context}: bit-flip transition changed the partner layer")
    else:
        side = "right"
        require(transition.get("side", "right") == "right", f"{context}: relation transition updates the right layer")
        pair = transition.get("pair", transition.get("name"))
        a, b = pair_indices(pair, c["n"], context + " relation transition")
        differences = [(i, j) for i in range(c["n"]) for j in range(c["n"])
                       if c["relation"][i][j] != old_c["relation"][i][j]]
        require(differences in ([], [(a, b)]),
                f"{context}: relation transition changes an entry other than its named pair")
        require(scene["sources"] == previous["sources"],
                f"{context}: relation transition changed a raw membership row")
        require(scene["left"] == previous["left"],
                f"{context}: relation transition changed left marks or private state")
    before, after = previous[side], scene[side]
    changed_data = sum(x != y for x, y in zip(before["data"], after["data"]))
    changed_grid = sum(x != y for x, y in zip(before["grid"], after["grid"]))
    changed_leaves = sum(before["data"][i] != after["data"][i] for i in range(c["n"]))
    old_index, new_index = before["update_index"], after["update_index"]
    private_changed = sum((x ^ y).bit_count() for x, y in zip(old_index["gray"], new_index["gray"]))
    private_changed += sum(x != y for x, y in zip(old_index["parity"], new_index["parity"]))
    diagnostic_keys = ("occupied_payload", "occupied_grid", "private_update_index_occupied_bits")
    diagnostic_changed = sum((before["metrics"][key] ^ after["metrics"][key]).bit_count()
                             for key in diagnostic_keys)
    steps = changed_leaves * (c["height"] - 1)
    expected = {"changed_data_bits": changed_data, "changed_grid_bits": changed_grid,
                "private_bits_changed": private_changed, "private_counter_steps": steps,
                "private_bit_writes": 2 * steps, "drawing_bit_writes": changed_grid,
                "diagnostic_bits_changed": diagnostic_changed}
    work = transition.get("work")
    require(isinstance(work, dict), f"{context}: transition work must be a dictionary")
    for key, value in work.items():
        require(isinstance(key, str) and key.isascii() and key.isidentifier(),
                f"{context}: transition work counter has an invalid name")
        integer(value, f"{context}: transition work {key}")
    # A supplied transition is an audited path; the recountable quantities
    # are mandatory, whereas helper-operation instrumentation stays explicit.
    for key, value in expected.items():
        require(type(work.get(key)) is int and work[key] == value,
                f"{context}: transition {key} disagrees with independent edit reconstruction")
    return {"kind": kind, "from": transition["from"], "side": side,
            "independently_recounted_work": expected}


def audit_operation_work(operation: dict[str, Any], before: dict[str, dict[int, int]],
                         evidence: dict[str, dict[int, int]], c: dict[str, Any],
                         context: str) -> dict[str, int]:
    """Check storage and output quantities determined by earned observations."""
    work = operation.get("work", {})
    records = sum(len(values) for values in evidence.values())
    before_records = sum(len(values) for values in before.values())
    d, n = c["data_cells"], c["n"]
    address_width = max(1, (d - 1).bit_length())
    name_width = max(1, (n - 1).bit_length())
    expected = {
        "retained_observation_record_bits": 2 * d.bit_length() + records * (address_width + 1),
        "output_bits": 1 + 2 * name_width if operation["result"]["kind"] == "witness" else 1,
        "transcript_cache_records_copied": before_records + records,
    }
    warm_bits = integer(work.get("retained_warm_index_bits"), f"{context}: retained_warm_index_bits")
    if warm_bits:
        tree = c["tree_cells"]
        require(all(tree + b in evidence["right"] for b in range(n)),
                f"{context}: retained warm index requires fully earned raw-right evidence")
        raw = [evidence["right"][tree + b] for b in range(n)]
        candidate_count = sum(any(bit and raw[b] for b, bit in enumerate(row))
                              for row in c["relation"])
        candidate_records = candidate_count if candidate_count <= 2 else 0
        expected["retained_warm_index_bits"] = n + tree + candidate_records * name_width + n.bit_length()
    else:
        expected["retained_warm_index_bits"] = 0
    for key, value in expected.items():
        require(type(work.get(key)) is int and work[key] == value,
                f"{context}: work {key} disagrees with independently charged state or output")
    for key, value in (("device_calls", len(operation["probes"])),
                       ("observed_bits", 2 * len(operation["probes"]))):
        if key in work:
            require(work[key] == value, f"{context}: work {key} does not count recorded probes")
            expected[key] = value
    return expected


def check_scenes(scenes: dict[str, dict[str, Any]], enumeration_limit: int = 6) -> dict[str, Any]:
    """Validate independently reconstructed scenes and all observation provenance."""
    require(isinstance(scenes, dict) and scenes, "No dynamic scenes were supplied")
    require(type(enumeration_limit) is int and 6 <= enumeration_limit <= 12,
            "enumeration_limit must be an integer from 6 to 12")
    normalized = {}
    for supplied_name, scene in scenes.items():
        require(isinstance(supplied_name, str) and supplied_name and isinstance(scene, dict),
                "Scene names and records are malformed")
        name = scene.get("name", supplied_name)
        require(isinstance(name, str) and name and name not in normalized,
                f"Duplicate or invalid scene name {name!r}")
        normalized[name] = scene
    scenes = normalized
    conventions, supports = {}, {}
    for name, scene in scenes.items():
        if "load_work" in scene:
            require(isinstance(scene["load_work"], dict), f"{name}: load_work must be a dictionary")
            for key, value in scene["load_work"].items():
                require(isinstance(key, str) and key.isascii() and key.isidentifier(),
                        f"{name}: load_work counter has an invalid name")
                integer(value, f"{name}: load_work {key}")
        conventions[name] = convention_audit(scene.get("convention"), scene.get("source_relation"), name)
        supports[name] = audit_layers(scene, conventions[name], name)
    reports, earned_after, active = {}, {}, set()

    def audit_scene(name: str) -> dict[str, Any]:
        require(name in scenes, f"Missing reused scene {name!r}")
        if name in reports:
            return reports[name]
        require(name not in active, f"{name}: cyclic reuse dependency")
        active.add(name)
        scene, c = scenes[name], conventions[name]
        transition_report = None
        if scene.get("transition") is not None:
            transition = scene["transition"]
            require(isinstance(transition, dict), f"{name}: transition must be a dictionary")
            previous_name = transition.get("from")
            require(isinstance(previous_name, str) and previous_name,
                    f"{name}: transition must name its predecessor scene")
            audit_scene(previous_name)
            transition_report = audit_transition(scene, scenes[previous_name], c,
                                                 conventions[previous_name], name)
        initial = {side: {} for side in SIDES}
        reuse = parse_reuse(scene, name)
        reused_addresses = None
        if reuse is not None:
            old_name, old_operation, side = reuse
            audit_scene(old_name)
            require(old_operation < len(earned_after[old_name]), f"{name}: reused operation does not exist")
            old, old_c = scenes[old_name], conventions[old_name]
            require(scene["sources"][side] == old["sources"][side],
                    f"{name}: reused side changed its raw membership row")
            layout_keys = set(c) - {"relation", "relation_code"}
            require(all(c[key] == old_c[key] for key in layout_keys),
                    f"{name}: reused marks have different public addressing or registration")
            reusable = earned_after[old_name][old_operation][side]
            if scene.get("reuse_addresses") is not None:
                reused_addresses = scene["reuse_addresses"]
                strip = list(range(c["tree_cells"], c["tree_cells"] + c["n"]))
                require(side == "right" and isinstance(reused_addresses, list)
                        and all(type(address) is int for address in reused_addresses)
                        and reused_addresses == strip,
                        f"{name}: selective reuse must name exactly the full raw-right strip")
                for address in strip:
                    position = data_grid_index(c, address)
                    require(scene[side]["data"][address] == old[side]["data"][address]
                            and scene[side]["grid"][position] == old[side]["grid"][position],
                            f"{name}: selectively reused raw-right marks changed")
                # Geometry equality and each independently checked header imply
                # equal registration/header bits; only these raw cells survive.
                initial[side] = {address: bit for address, bit in reusable.items() if address in strip}
            else:
                require(scene[side]["data"] == old[side]["data"]
                        and scene[side]["grid"] == old[side]["grid"],
                        f"{name}: reused side changed physical marks; the full grid is not unchanged")
                initial[side] = dict(reusable)
        operations = scene.get("operations")
        require(isinstance(operations, list) and operations, f"{name}: scene has no reader operations")
        encodings = candidate_encodings(c, supports[name]) if c["n"] <= enumeration_limit else None
        evidence, operation_reports, seen_names = initial, [], set()
        earned_after[name] = []
        for op_index, operation in enumerate(operations):
            context = f"{name} operation {op_index}"
            require(isinstance(operation, dict), f"{context}: operation must be a dictionary")
            allowed_fields = {"name", "task", "pair", "result", "cache_before", "probes",
                              "evidence_after", "new_probes", "work"}
            require(set(operation) <= allowed_fields, f"{context}: operation has unexpected fields")
            opname = operation.get("name")
            require(isinstance(opname, str) and opname and opname not in seen_names,
                    f"{context}: missing or duplicated operation name")
            seen_names.add(opname)
            validate_result_shape(operation, c["n"], context)
            work = operation.get("work", {})
            require(isinstance(work, dict), f"{context}: work must be a dictionary")
            for key, value in work.items():
                require(isinstance(key, str) and key.isascii() and key.isidentifier(),
                        f"{context}: work counter has an invalid name")
                integer(value, f"{context}: work {key}")
            before = normalize_cache(operation.get("cache_before"), c["data_cells"], context + " cache_before")
            require(before == evidence,
                    f"{context}: cache_before is not exactly the earned evidence from its authorized predecessor")
            evidence = {side: dict(before[side]) for side in SIDES}
            for side in SIDES:
                require(all(scene[side]["data"][address] == value for address, value in evidence[side].items()),
                        f"{context}: cached observation disagrees with the current {side} mark")
            probes = operation.get("probes")
            require(isinstance(probes, list), f"{context}: probes must be a list")
            require(type(operation.get("new_probes")) is int and operation["new_probes"] == len(probes),
                    f"{context}: new_probes must charge every recorded inspection")
            for probe_index, probe in enumerate(probes):
                require(isinstance(probe, dict) and set(probe) == {"address", "left", "right"},
                        f"{context}: probe {probe_index} must give an address and exactly two response bits")
                address = integer(probe["address"], f"{context}: probe address")
                require(address < c["data_cells"], f"{context}: probe address is outside the data layout")
                for side in SIDES:
                    bit = probe[side]
                    require(type(bit) is int and bit in (0, 1), f"{context}: probe response is not binary")
                    position = data_grid_index(c, address)
                    require(bit == scene[side]["grid"][position],
                            f"{context}: probe {probe_index} {side} response disagrees with its physical mark")
                    evidence[side][address] = bit
            after = normalize_cache(operation.get("evidence_after"), c["data_cells"], context + " evidence_after")
            require(after == evidence,
                    f"{context}: evidence_after is not exactly the earned cache plus recorded two-bit probes")
            if operation["task"] == "acquire_right":
                require(all(address in evidence["right"] for address in range(c["tree_cells"], c["data_cells"])),
                        f"{context}: acquisition did not earn every raw-right strip bit")
            positive = operation["result"]["kind"] == "witness" or (
                operation["task"] == "verify" and operation["result"]["value"])
            if positive:
                pair = operation["pair"] if operation["task"] == "verify" else operation["result"]["pair"]
                a, b = pair_indices(pair, c["n"], context)
                require(evidence["left"].get(a) == 1
                        and evidence["right"].get(c["tree_cells"] + b) == 1,
                        f"{context}: positive witness must bind observed left leaf and original right raw-strip marks")
            require(result_is_correct(operation, scene["sources"]["left"], scene["sources"]["right"], c["relation"]),
                    f"{context}: {operation['result']['kind']} result is false on the audit source rows")
            certificate = (exhaustive_evidence(operation, evidence, c, encodings, context)
                           if encodings is not None else
                           structural_evidence(operation, evidence, c, supports[name], context))
            checked_work = audit_operation_work(operation, before, evidence, c, context)
            operation_reports.append({"name": opname, "task": operation["task"],
                                      "result": operation["result"], "new_probes": len(probes),
                                      "cached_bits_before": sum(len(value) for value in before.values()),
                                      "evidence_bits_after": sum(len(value) for value in evidence.values()),
                                      "original_mark_binding_checked": bool(positive),
                                      "independently_checked_work": checked_work, **certificate})
            earned_after[name].append({side: dict(evidence[side]) for side in SIDES})
        active.remove(name)
        report = {"name": name, "mode": c["mode"], "n": c["n"], "height": c["height"],
                  "branch": c["branch"], "data_cells_per_layer": c["data_cells"],
                  "footprint_per_layer": c["footprint"],
                  "private_update_bits_per_layer": scene["left"]["update_index"]["bit_capacity"],
                  "retained_accounting_bits_per_layer": scene["left"]["metrics"]["retained_accounting_bits"],
                  "retained_layer_binary_bits": scene["left"]["metrics"]["serialized_layer_binary_bits"],
                  "public_relation_mode": c["relation_code"]["mode"],
                  "public_relation_storage_bits": c["relation_code"]["storage_bits"],
                  "reused_side": reuse[2] if reuse else None,
                  "reuse_addresses": reused_addresses, "transition": transition_report,
                  "operations": operation_reports}
        reports[name] = report
        return report

    for name in scenes:
        audit_scene(name)
    ordered = [reports[name] for name in scenes]
    operations = [operation for report in ordered for operation in report["operations"]]
    return {"checker": "independent_dynamic_check.py (standard library; no production imports)",
            "status": "passed", "scene_count": len(ordered), "layer_count": 2 * len(ordered),
            "reuse_scene_count": sum(report["reused_side"] is not None for report in ordered),
            "audited_transition_count": sum(report["transition"] is not None for report in ordered),
            "operation_count": len(operations), "new_probe_count": sum(op["new_probes"] for op in operations),
            "grid_bits_checked": sum(2 * report["footprint_per_layer"] for report in ordered),
            "private_update_bits_checked": sum(2 * report["private_update_bits_per_layer"] for report in ordered),
            "exhaustive_enumeration_limit": enumeration_limit,
            "exhaustively_checked_operations": sum(op["enumeration_performed"] for op in operations),
            "structurally_checked_operations": sum(not op["enumeration_performed"] for op in operations),
            "consistent_scene_pairs_checked": sum(op["consistent_scene_pairs_checked"] for op in operations),
            "scenes": ordered}


def load_scenes(path: Path) -> dict[str, dict[str, Any]]:
    if (path / "dynamic-scenes").is_dir():
        directory = path / "dynamic-scenes"
    elif (path / "scenes").is_dir():
        directory = path / "scenes"
    else:
        directory = path
    require(directory.is_dir(), f"Scene directory does not exist: {directory}")
    result = {}
    for file in sorted(directory.glob("*.json")):
        try:
            scene = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            raise AuditError(f"Cannot read scene {file}: {error}") from error
        require(isinstance(scene, dict), f"Scene JSON must be a dictionary: {file}")
        convention = scene.get("convention", {})
        if (isinstance(convention, dict) and "format" not in convention
                and "relation" in convention and "relation_code" not in convention
                and "requested_height" not in convention and convention.get("mode") in
                {"bitmap", "edges", "relationtree", "runrank", "rectangles"}
                and "source_relation" not in scene):
            continue
        name = scene.get("name", file.stem)
        require(isinstance(name, str) and name and name not in result,
                f"Duplicate or invalid scene name in {file}")
        result[name] = scene
    require(bool(result), f"No dynamic scene JSON files found in {directory}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path, help="artifact directory or its scenes subdirectory")
    parser.add_argument("--output", type=Path, help="write the complete independent verification report")
    parser.add_argument("--enumeration-limit", type=int, default=6)
    args = parser.parse_args(argv)
    try:
        report = check_scenes(load_scenes(args.artifacts), args.enumeration_limit)
    except (AuditError, OSError) as error:
        print(f"INDEPENDENT DYNAMIC CHECK FAILED: {error}", file=sys.stderr)
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "scenes"}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
