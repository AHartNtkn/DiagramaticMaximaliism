"""Check local update work and states against direct construction from the rows."""
from __future__ import annotations

import random
from typing import Any

import fanout as production


SEED = 302135
SIZES = (2, 3, 5, 9, 17, 31, 65)
FLIPS_PER_CASE = 12


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def successor_matrix(n: int) -> list[list[int]]:
    return [[int(j == i or j == i + 1) for j in range(n)] for i in range(n)]


def reference_layout(n: int, requested_height: int) -> dict[str, Any]:
    branch = 2
    while branch ** requested_height < n:
        branch += 1
    height = 1
    while branch ** height < n:
        height += 1
    levels: list[dict[str, int | None]] = []
    tree_cells = 0
    counter_start = 0
    for level in range(height):
        block = branch ** level
        count = (n + block - 1) // block
        levels.append({
            "level": level,
            "block_size": block,
            "count": count,
            "start": tree_cells,
            "counter_start": counter_start if level else None,
            "counter_width": block.bit_length() if level else 0,
        })
        tree_cells += count
        if level:
            counter_start += count
    data_cells = tree_cells + n
    header_width = max(n, data_cells, 5, requested_height).bit_length()
    header_bits = 4 * header_width + 1
    columns = 1
    while columns * columns < data_cells + header_bits:
        columns += 1
    inner_rows = (data_cells + header_bits + columns - 1) // columns
    return {
        "n": n,
        "requested_height": requested_height,
        "height": height,
        "branch": branch,
        "levels": levels,
        "tree_cells": tree_cells,
        "data_cells": data_cells,
        "header_width": header_width,
        "header_bits": header_bits,
        "columns": columns,
        "inner_rows": inner_rows,
        "footprint": (columns + 2) * (inner_rows + 2),
    }


def check_layout(convention: dict[str, Any]) -> dict[str, Any]:
    expected = reference_layout(convention["n"], convention["requested_height"])
    for key, value in expected.items():
        require(convention[key] == value, f"Convention differs at {key}")
    n, height, branch = expected["n"], expected["height"], expected["branch"]
    require(height <= expected["requested_height"], "Actual height exceeds requested height")
    require(branch ** expected["requested_height"] >= n, "Fanout cannot span the names")
    require(expected["tree_cells"] <= 2 * n + height, "Tree-cell size bound failed")
    return expected


def reference_state(
    layout: dict[str, Any], side: str, raw: list[int], relation: list[list[int]]
) -> dict[str, Any]:
    n = layout["n"]
    if side == "left":
        leaves = raw[:]
    else:
        leaves = [int(any(raw[j] and relation[i][j] for j in range(n)))
                  for i in range(n)]
    data: list[int] = []
    gray: list[int] = []
    parity: list[int] = []
    counter_bits = 0
    for level in range(layout["height"]):
        block = layout["branch"] ** level
        counts = [sum(leaves[start:start + block]) for start in range(0, n, block)]
        data.extend(int(count > 0) for count in counts)
        if level:
            gray.extend(count ^ (count >> 1) for count in counts)
            parity.extend(count & 1 for count in counts)
            counter_bits += len(counts) * (block.bit_length() + 1)
    data.extend([0] * n if side == "left" else raw)

    header = []
    for value in (n, len(data), 5, layout["requested_height"]):
        header.extend((value >> bit) & 1 for bit in range(layout["header_width"]))
    header.append(int(side == "right"))
    interior = header + data
    interior.extend([0] * (layout["columns"] * layout["inner_rows"] - len(interior)))
    grid = [1] * layout["footprint"]
    physical_columns = layout["columns"] + 2
    for position, value in enumerate(interior):
        row = position // layout["columns"] + 1
        column = position % layout["columns"] + 1
        grid[row * physical_columns + column] = value

    diagnostic_bits = len(data).bit_length() + len(grid).bit_length() + counter_bits.bit_length()
    retained_bits = len(data) + len(grid) + counter_bits + diagnostic_bits
    metrics = {
        "occupied_payload": sum(data),
        "occupied_grid": sum(grid),
        "addressable_footprint": len(grid),
        "private_update_index_bits": counter_bits,
        "private_update_index_occupied_bits": sum(value.bit_count() for value in gray) + sum(parity),
        "retained_accounting_bits": diagnostic_bits,
        "source_dependent_storage_bits": retained_bits,
        "retained_payload_mirror_bits": len(data),
        "serialized_layer_binary_bits": retained_bits,
        "probe_device_snapshot_bits": len(grid),
        "source_bits_read": n,
    }
    return {
        "data": data,
        "grid": grid,
        "update_index": {"gray": gray, "parity": parity, "bit_capacity": counter_bits},
        "metrics": metrics,
    }


def check_state(
    layout: dict[str, Any], layer: dict[str, Any], raw: list[int], relation: list[list[int]]
) -> dict[str, Any]:
    expected = reference_state(layout, layer["side"], raw, relation)
    for field in ("data", "grid", "update_index", "metrics"):
        require(layer[field] == expected[field], f"Reconstruction differs at {field}")
    return expected


def gray_checks() -> dict[str, int]:
    transitions = 0
    for count in range(1025):
        gray, parity = count ^ (count >> 1), count & 1
        for delta in (-1, 1):
            if count + delta < 0:
                continue
            result, next_parity = production.gray_step(gray, parity, delta)
            expected_count = count + delta
            require(result == expected_count ^ (expected_count >> 1), "Incorrect Gray step")
            require(next_parity == expected_count & 1, "Incorrect count parity")
            require((result ^ gray).bit_count() == 1, "A Gray step changed other than one bit")
            transitions += 1
    return {"counts_checked": 1025, "valid_transitions_checked": transitions}


def sequential_update_checks() -> dict[str, Any]:
    rng = random.Random(SEED)
    cases = []
    checked_flips = 0
    for n in SIZES:
        for requested_height in range(1, (n - 1).bit_length() + 1):
            relation = successor_matrix(n)
            for _ in range(3):
                left, right = rng.randrange(n), rng.randrange(n)
                relation[left][right] ^= 1
            convention = production.compile_convention(relation, requested_height)
            layout = check_layout(convention)
            for side in ("left", "right"):
                raw = [rng.randrange(2) for _ in range(n)]
                layer = production.load(convention, side, raw)
                check_state(layout, layer, raw, relation)
                drawing_writes = counter_steps = 0
                for _ in range(FLIPS_PER_CASE):
                    name = rng.randrange(n)
                    raw[name] ^= 1
                    previous_identity = id(layer)
                    result, work = production.flip(
                        convention, layer, name + 1, in_place=True, audit=False
                    )
                    require(id(result) == previous_identity, "Local update replaced the layer")
                    require(work["snapshot_copy_binary_bits"] == 0, "Local update copied a snapshot")
                    require(work["audit_snapshot_copy_binary_bits"] == 0, "Local update copied audit state")
                    require(work["audit_binary_bits_scanned"] == 0, "Local update performed an audit scan")
                    require(work["private_bit_writes"] == 2 * work["private_counter_steps"],
                            "Gray/parity writes were not both charged")
                    if side == "left":
                        require(work["drawing_bit_writes"] <= layout["height"], "Left mark bound failed")
                        require(work["private_counter_steps"] == layout["height"] - 1,
                                "Left update visited the wrong number of counters")
                    check_state(layout, layer, raw, relation)
                    drawing_writes += work["drawing_bit_writes"]
                    counter_steps += work["private_counter_steps"]
                    checked_flips += 1
                cases.append({
                    "n": n,
                    "requested_height": requested_height,
                    "actual_height": layout["height"],
                    "branch": layout["branch"],
                    "side": side,
                    "relation_codec": convention["relation_code"]["mode"],
                    "relation_exceptions": convention["relation_code"]["exception_count"],
                    "flips_checked": FLIPS_PER_CASE,
                    "drawing_bit_writes": drawing_writes,
                    "private_counter_steps": counter_steps,
                })
    require(checked_flips == 648, "The advertised deterministic sample changed")
    return {
        "seed": SEED,
        "sizes": list(SIZES),
        "case_count": len(cases),
        "initial_states_checked": len(cases),
        "sequential_flips_checked": checked_flips,
        "cases": cases,
    }


class IndexedOnlyList(list):
    """Reject retained-array scans/copies, and count indexed accesses."""

    def __init__(self, values: list[int], label: str):
        super().__init__(values)
        self.label = label
        self.reads = 0
        self.writes = 0

    def __iter__(self):
        raise AssertionError(f"Whole-array iteration during local update: {self.label}")

    def __reversed__(self):
        raise AssertionError(f"Whole-array reversal during local update: {self.label}")

    def __getitem__(self, index):
        require(not isinstance(index, slice), f"Array slicing during local update: {self.label}")
        self.reads += 1
        return super().__getitem__(index)

    def __setitem__(self, index, value):
        require(not isinstance(index, slice), f"Array slice assignment during local update: {self.label}")
        self.writes += 1
        return super().__setitem__(index, value)

    def copy(self):
        raise AssertionError(f"Array copying during local update: {self.label}")

    def __copy__(self):
        raise AssertionError(f"Array copying during local update: {self.label}")

    def __deepcopy__(self, memo):
        raise AssertionError(f"Array deep copying during local update: {self.label}")

    def snapshot_for_validator(self) -> list[int]:
        # This bypass is used only after the measured update has finished.
        return [list.__getitem__(self, index) for index in range(len(self))]


def no_iteration_checks() -> dict[str, Any]:
    records = []
    for n in (32, 256):
        relation = successor_matrix(n)
        for requested_height in (1, 2, (n - 1).bit_length()):
            convention = production.compile_convention(relation, requested_height, prefer="sparse")
            layout = check_layout(convention)
            for side in ("left", "right"):
                layer = production.load(convention, side, [0] * n)
                arrays: dict[str, IndexedOnlyList] = {}
                for field in ("data", "grid"):
                    arrays[field] = IndexedOnlyList(layer[field], field)
                    layer[field] = arrays[field]
                for field in ("gray", "parity"):
                    label = "update_index." + field
                    arrays[label] = IndexedOnlyList(layer["update_index"][field], label)
                    layer["update_index"][field] = arrays[label]
                result, work = production.flip(convention, layer, n, in_place=True, audit=False)
                require(result is layer, "Local update did not preserve layer identity")
                reads = sum(array.reads for array in arrays.values())
                writes = sum(array.writes for array in arrays.values())
                height = layout["height"]
                if side == "left":
                    require(reads <= 3 * height + 3, "Indexed reads exceed the local left bound")
                    require(writes <= 4 * height, "Indexed writes exceed the local left bound")
                    require(work["private_counter_steps"] == height - 1, "Incorrect left path length")
                else:
                    require(reads <= 6 * height + 3, "Indexed reads exceed the local right bound")
                    require(writes <= 6 * height, "Indexed writes exceed the local right bound")
                    require(work["private_counter_steps"] == 2 * (height - 1), "Incorrect right path length")
                for field in ("snapshot_copy_binary_bits", "audit_snapshot_copy_binary_bits", "audit_binary_bits_scanned"):
                    require(work[field] == 0, f"Local update charged a hidden copy or scan: {field}")
                record = {
                    "n": n,
                    "requested_height": requested_height,
                    "actual_height": height,
                    "side": side,
                    "retained_array_reads": reads,
                    "retained_array_writes": writes,
                    "private_counter_steps": work["private_counter_steps"],
                    "arrays": {label: {"reads": array.reads, "writes": array.writes}
                               for label, array in arrays.items()},
                }
                # Restore plain arrays before the independent full-state audit.
                for field in ("data", "grid"):
                    layer[field] = arrays[field].snapshot_for_validator()
                for field in ("gray", "parity"):
                    layer["update_index"][field] = arrays["update_index." + field].snapshot_for_validator()
                check_state(layout, layer, [0] * (n - 1) + [1], relation)
                records.append(record)
    return {
        "guarded_updates_checked": len(records),
        "forbidden_retained_array_operations": ["iteration", "reversal", "slicing", "copy", "deepcopy"],
        "checks": records,
    }


def codec_work_checks() -> dict[str, Any]:
    records = []
    for n in (32, 128):
        relation = successor_matrix(n)
        for codec in ("sparse", "dense"):
            convention = production.compile_convention(relation, height=1, prefer=codec)
            layout = check_layout(convention)
            layer = production.load(convention, "right", [0] * n)
            layer, work = production.flip(convention, layer, n, in_place=True, audit=False)
            expected_candidates = 5 if codec == "sparse" else 3 * n
            require(work["candidate_names_tested"] == expected_candidates,
                    "The sparse/dense successor operation comparison changed")
            require(work["private_counter_steps"] == 0, "Height-one update touched an internal counter")
            require(work["snapshot_copy_binary_bits"] == 0, "Codec test copied private state")
            require(work["audit_binary_bits_scanned"] == 0, "Codec test performed an audit scan")
            check_state(layout, layer, [0] * (n - 1) + [1], relation)
            records.append({
                "n": n,
                "requested_codec": codec,
                "relation_codec": convention["relation_code"]["mode"],
                "height": 1,
                "side": "right",
                "candidate_names_tested": work["candidate_names_tested"],
                "private_counter_steps": work["private_counter_steps"],
                "snapshot_copy_binary_bits": work["snapshot_copy_binary_bits"],
                "audit_binary_bits_scanned": work["audit_binary_bits_scanned"],
            })
    return {"comparisons_checked": len(records), "checks": records}
