"""Independent binary drawings with tunable fanout and paid update indexes.

Public names are 1..n; probe addresses are 0..data_cells-1.  A reader receives
only the public convention, a two-bit probe, and previously earned observations.
Raw source rows and private Gray counters are never supplied to the reader.

Storage counters specify packed binary formats, not Python allocator bytes.
Named work counters count the stated operations, not CPU cycles.  Snapshot and
audit costs are separate from the genuinely local in-place update path.
"""

from __future__ import annotations

from copy import deepcopy
from math import isqrt

import relation_store as relation


def _add(work, key, value=1):
    if work is not None:
        work[key] = work.get(key, 0) + value


def _name(c, name):
    if type(name) is not int or not 1 <= name <= c["n"]:
        raise ValueError("name must be an integer in 1..n")


def _row(row, n):
    if len(row) != n:
        raise ValueError("row must give n binary memberships")
    result = []
    for x in row:
        if type(x) not in (int, bool) or x not in (0, 1):
            raise ValueError("row must give n binary memberships")
        result.append(int(x))
    return result


def compile_convention(matrix, height=1, prefer="auto"):
    code = relation.compile_relation(matrix, prefer)
    return _convention(code, height)


def _convention(code, height):
    n = code["n"]
    if type(height) is not int or not 1 <= height <= max(1, (n - 1).bit_length()):
        raise ValueError("height must be in 1..max(1,ceil(log2 n))")
    low, high = 2, max(2, n)
    while low < high:
        middle = (low + high) // 2
        if middle ** height >= n:
            high = middle
        else:
            low = middle + 1
    branch = low
    actual, capacity = 1, branch
    while capacity < n:
        actual += 1
        capacity *= branch
    levels, start, counter_start = [], 0, 0
    for t in range(actual):
        block = branch ** t
        count = (n + block - 1) // block
        levels.append({"level": t, "block_size": block, "count": count,
                       "start": start, "counter_start": counter_start if t else None,
                       "counter_width": min(n, block).bit_length() if t else 0})
        start += count
        if t:
            counter_start += count
    data_cells = start + n
    width = max(1, max(n, data_cells, 5, height).bit_length())
    header = 4 * width + 1
    cells = data_cells + header
    columns = isqrt(cells)
    columns += int(columns * columns < cells)
    inner_rows = (cells + columns - 1) // columns
    return {"format": "independent-layers-dynamic-v2", "n": n, "mode": "fanout",
            "mode_id": 5, "k": None, "requested_height": height,
            "height": actual, "branch": branch, "levels": levels,
            "tree_cells": start, "data_cells": data_cells, "relation_code": code,
            "header_width": width, "header_bits": header, "columns": columns,
            "inner_rows": inner_rows, "footprint": (columns + 2) * (inner_rows + 2)}


def grid_address(c, address):
    if type(address) is not int or not 0 <= address < c["data_cells"]:
        raise ValueError("probe address outside the data grid")
    y, x = divmod(c["header_bits"] + address, c["columns"])
    return (y + 1) * (c["columns"] + 2) + x + 1


def _grid(c, side, data):
    header = [(value >> shift) & 1
              for value in (c["n"], c["data_cells"], 5, c["requested_height"])
              for shift in range(c["header_width"])] + [int(side == "right")]
    interior = header + data
    interior += [0] * (c["columns"] * c["inner_rows"] - len(interior))
    grid = [1] * c["footprint"]
    for position, bit in enumerate(interior):
        y, x = divmod(position, c["columns"])
        grid[(y + 1) * (c["columns"] + 2) + x + 1] = bit
    return grid


def _transformed(c, raw, work):
    leaves = []
    for a in range(1, c["n"] + 1):
        bit = 0
        for b in relation.neighbors(c["relation_code"], a, work):
            _add(work, "right_membership_reads")
            bit |= raw[b - 1]
        leaves.append(bit)
        _add(work, "transformed_leaf_writes")
    return leaves


def _aggregate(c, leaves, work=None):
    """Build all levels in O(T) additions, with no per-level raw-row rescans."""
    data = leaves[:]
    counts = leaves[:]
    gray, parity, capacity = [], [], 0
    _add(work, "aggregate_leaf_copies", 2 * len(leaves))
    for level in c["levels"][1:]:
        next_counts = []
        for j in range(level["count"]):
            count = 0
            for child in range(j * c["branch"],
                               min(len(counts), (j + 1) * c["branch"])):
                count += counts[child]
                _add(work, "aggregate_count_additions")
            next_counts.append(count)
            data.append(int(count != 0))
            gray.append(count ^ (count >> 1))
            parity.append(count & 1)
            capacity += level["counter_width"] + 1
            _add(work, "aggregate_record_writes")
        counts = next_counts
    return data, {"gray": gray, "parity": parity, "bit_capacity": capacity}


def load(c, side, row, work=None):
    if side not in ("left", "right"):
        raise ValueError("side must be left or right")
    raw = _row(row, c["n"])
    _add(work, "source_bits_read", c["n"])
    _add(work, "source_validation_tests", c["n"])
    leaves = raw if side == "left" else _transformed(c, raw, work)
    data, index = _aggregate(c, leaves, work)
    data += [0] * c["n"] if side == "left" else raw
    grid = _grid(c, side, data)
    private_ones = sum(x.bit_count() for x in index["gray"]) + sum(index["parity"])
    accounting_bits = len(data).bit_length() + len(grid).bit_length() + index["bit_capacity"].bit_length()
    retained_bits = len(data) + len(grid) + index["bit_capacity"] + accounting_bits
    _add(work, "grid_cells_initialized", len(grid))
    _add(work, "payload_cells_initialized", len(data))
    _add(work, "private_counter_records_initialized", len(index["gray"]))
    _add(work, "accounting_binary_cells_scanned", len(data) + len(grid) + index["bit_capacity"])
    return {"side": side, "data": data, "grid": grid, "update_index": index,
            "metrics": {
                "occupied_payload": sum(data), "occupied_grid": sum(grid),
                "addressable_footprint": len(grid),
                "private_update_index_bits": index["bit_capacity"],
                "private_update_index_occupied_bits": private_ones,
                "retained_accounting_bits": accounting_bits,
                "source_dependent_storage_bits": retained_bits,
                "retained_payload_mirror_bits": len(data),
                "serialized_layer_binary_bits": retained_bits,
                "probe_device_snapshot_bits": len(grid), "source_bits_read": c["n"]}}


class ProbeDevice:
    """Snapshot only grid bits. Private indexes and audit rows are inaccessible."""

    def __init__(self, convention, left, right):
        self._convention = convention
        self._left = tuple(left["grid"])
        self._right = tuple(right["grid"])
        self.snapshot_binary_bits = len(self._left) + len(self._right)

    def __call__(self, address):
        position = grid_address(self._convention, address)
        return self._left[position], self._right[position]


def _cache_copy(cache):
    return {side: dict(values) for side, values in cache.items()}


class Reader:
    def __init__(self, convention, probe, cache=None):
        self.c, self.probe = convention, probe
        self.cache = {"left": {}, "right": {}}
        self.probes, self.work, self.warm = [], {}, None
        if cache is not None:
            if set(cache) != {"left", "right"}:
                raise ValueError("cache needs exactly left and right")
            for side in self.cache:
                for address, bit in cache[side].items():
                    address = int(address)
                    if not 0 <= address < convention["data_cells"] or bit not in (0, 1):
                        raise ValueError("invalid earned observation")
                    self.cache[side][address] = int(bit)
                    _add(self.work, "initial_cache_records_copied")

    def observe(self, address):
        if address in self.cache["left"] and address in self.cache["right"]:
            _add(self.work, "observation_cache_hits")
            return self.cache["left"][address], self.cache["right"][address]
        left, right = self.probe(address)
        for side, value in (("left", left), ("right", right)):
            if value not in (0, 1):
                raise ValueError("device must return binary observations")
            if address in self.cache[side] and self.cache[side][address] != value:
                raise ValueError("earned cache was reused after its mark changed")
            self.cache[side][address] = int(value)
        self.probes.append({"address": address, "left": int(left), "right": int(right)})
        _add(self.work, "device_calls")
        _add(self.work, "observed_bits", 2)
        return int(left), int(right)

    def bit(self, side, address):
        _add(self.work, "observation_cache_reads")
        if address not in self.cache[side]:
            self.observe(address)
        return self.cache[side][address]

    def prepare_warm(self):
        """Derive paid search summaries only from a fully acquired right row."""
        t, n = self.c["tree_cells"], self.c["n"]
        if any(t + b not in self.cache["right"] for b in range(n)):
            raise ValueError("all raw-right marks must first be observed")
        raw = tuple(self.cache["right"][t + b] for b in range(n))
        _add(self.work, "warm_raw_cache_reads", n)
        leaves = _transformed(self.c, raw, self.work)
        data, unused_index = _aggregate(self.c, leaves, self.work)
        _add(self.work, "warm_temporary_counter_bits", unused_index["bit_capacity"])
        count = sum(leaves)
        candidates = tuple(a for a, bit in enumerate(leaves) if bit) if count <= 2 else ()
        self.warm = {"raw": raw, "support": tuple(data), "candidate_count": count,
                     "small_candidates": candidates}
        _add(self.work, "warm_summary_bits_written", n + len(data))
        _add(self.work, "warm_leaf_count_additions", n)
        _add(self.work, "warm_candidate_tests", n if count <= 2 else 0)
        return self.warm

    def acquire_right(self):
        for b in range(self.c["n"]):
            self.bit("right", self.c["tree_cells"] + b)
        self.prepare_warm()
        return {"kind": "acquired", "side": "right"}

    def reuse_right(self, new_probe):
        """Retain earned right evidence and its derived index without copying.

        Caller asserts that the right layer/convention are unchanged. The
        independent transcript checker proves that assertion from predecessor
        scenes. This method receives no new source row or membership edit name.
        """
        reader = Reader(self.c, new_probe)
        reader.cache["right"] = self.cache["right"]
        reader.warm = self.warm
        _add(reader.work, "reused_right_cache_records", len(self.cache["right"]))
        _add(reader.work, "reused_warm_index_bits", self.warm_bits())
        return reader

    def warm_bits(self):
        if self.warm is None:
            return 0
        width = max(1, (self.c["n"] - 1).bit_length())
        return (self.c["n"] + self.c["tree_cells"] +
                len(self.warm["small_candidates"]) * width + self.c["n"].bit_length())

    def cache_bits(self):
        width = max(1, (self.c["data_cells"] - 1).bit_length())
        return (2 * self.c["data_cells"].bit_length() +
                sum(len(values) for values in self.cache.values()) * (width + 1))

    def verify(self, a, b):
        _name(self.c, a)
        _name(self.c, b)
        if not relation.value(self.c["relation_code"], a, b, self.work):
            return {"kind": "verified", "value": False}
        left = self.bit("left", a - 1)
        right = self.bit("right", self.c["tree_cells"] + b - 1) if left else 0
        return {"kind": "verified", "value": bool(left and right)}

    def _right_witness(self, a):
        for b in relation.neighbors(self.c["relation_code"], a, self.work):
            if self.bit("right", self.c["tree_cells"] + b - 1):
                return {"kind": "witness", "pair": [a, b]}
        raise ValueError("positive transformed leaf has no right membership witness")

    def find(self):
        c = self.c
        self._stack_peak = 0
        if self.warm is not None and self.warm["candidate_count"] <= 2:
            for a in self.warm["small_candidates"]:
                _add(self.work, "search_leaf_tests")
                if self.bit("left", a):
                    return self._right_witness(a + 1)
            return {"kind": "negative"}
        top = c["height"] - 1
        stack = [(top, j) for j in range(c["levels"][top]["count"] - 1, -1, -1)]
        self._stack_peak = len(stack)
        while stack:
            level_index, j = stack.pop()
            level = c["levels"][level_index]
            address = level["start"] + j
            _add(self.work, "search_node_tests")
            if self.warm is not None:
                _add(self.work, "warm_summary_reads")
                if not self.warm["support"][address]:
                    continue
                if not self.bit("left", address):
                    continue
            elif not (self.bit("left", address) and self.bit("right", address)):
                continue
            if level_index == 0:
                return self._right_witness(j + 1)
            children = c["levels"][level_index - 1]["count"]
            lo, hi = j * c["branch"], min(children, (j + 1) * c["branch"])
            stack.extend((level_index - 1, child) for child in range(hi - 1, lo - 1, -1))
            self._stack_peak = max(self._stack_peak, len(stack))
            _add(self.work, "search_stack_records_written", hi - lo)
        return {"kind": "negative"}

    def operation(self, name, task="find", pair=None):
        before = _cache_copy(self.cache)
        start, work_before = len(self.probes), dict(self.work)
        if task == "find":
            result = self.find()
        elif task == "verify":
            result = self.verify(*pair)
        elif task == "acquire_right":
            result = self.acquire_right()
        else:
            raise ValueError("task must be find, verify, or acquire_right")
        output_bits = (1 + 2 * max(1, (self.c["n"] - 1).bit_length())
                       if result["kind"] == "witness" else 1)
        work = {key: value - work_before.get(key, 0) for key, value in self.work.items()}
        work.update({"retained_observation_record_bits": self.cache_bits(),
                     "retained_warm_index_bits": self.warm_bits(),
                     "output_bits": output_bits,
                     "transcript_cache_records_copied":
                         sum(map(len, before.values())) + sum(map(len, self.cache.values()))})
        if task == "find":
            work["search_stack_peak_bits"] = self._stack_peak * (
                max(1, (self.c["height"] - 1).bit_length()) +
                max(1, (self.c["n"] - 1).bit_length()))
        return {"name": name, "task": task, "pair": pair, "result": result,
                "cache_before": before, "probes": self.probes[start:],
                "evidence_after": _cache_copy(self.cache),
                "new_probes": len(self.probes) - start, "work": work}


def gray_step(gray, parity, delta):
    """A consecutive count changes one Gray bit and its paid parity bit."""
    if type(gray) is not int or gray < 0 or parity not in (0, 1) or delta not in (-1, 1):
        raise ValueError("invalid Gray count step")
    if delta == -1 and gray == 0:
        raise ValueError("count cannot become negative")
    low_bit_step = (parity == 0 if delta == 1 else parity == 1)
    mask = 1 if low_bit_step else (gray & -gray) << 1
    return gray ^ mask, parity ^ 1


def _write(c, layer, address, value, work):
    previous = layer["data"][address]
    _add(work, "drawing_cells_compared")
    if previous == value:
        return
    layer["data"][address] = value
    layer["grid"][grid_address(c, address)] = value
    layer["metrics"]["occupied_payload"] += value - previous
    layer["metrics"]["occupied_grid"] += value - previous
    _add(work, "drawing_bit_writes")
    _add(work, "payload_mirror_bit_writes")
    _add(work, "changed_data_bits")
    _add(work, "changed_grid_bits")


def _update_leaf(c, layer, a, new, work):
    old = layer["data"][a]
    _add(work, "transformed_leaf_tests")
    if old == new:
        return
    delta = new - old
    _write(c, layer, a, new, work)
    index = layer["update_index"]
    for level in c["levels"][1:]:
        j = a // level["block_size"]
        position = level["counter_start"] + j
        gray, parity = index["gray"][position], index["parity"][position]
        updated, next_parity = gray_step(gray, parity, delta)
        mask = gray ^ updated
        index["gray"][position] = updated
        index["parity"][position] = next_parity
        layer["metrics"]["private_update_index_occupied_bits"] += (
            (1 if updated & mask else -1) + next_parity - parity)
        _add(work, "private_counter_steps")
        _add(work, "private_bit_writes", 2)
        _add(work, "counter_arithmetic_operation_bound", 16)
        _write(c, layer, level["start"] + j, int(updated != 0), work)


def _update_start(layer, in_place, audit):
    original = deepcopy(layer) if in_place and audit else layer
    changed = layer if in_place else deepcopy(layer)
    stored = layer["metrics"]["serialized_layer_binary_bits"]
    work = dict.fromkeys(("drawing_bit_writes", "payload_mirror_bit_writes",
                          "changed_data_bits", "changed_grid_bits",
                          "private_counter_steps", "private_bit_writes",
                          "counter_arithmetic_operation_bound", "source_bits_read"), 0)
    work["snapshot_copy_binary_bits"] = 0 if in_place else stored
    work["audit_snapshot_copy_binary_bits"] = stored if in_place and audit else 0
    work["audit_binary_bits_scanned"] = 0
    return original, changed, work


def _update_finish(original, changed, work, audit):
    if audit:
        old, new = original["update_index"], changed["update_index"]
        work["private_bits_changed"] = (
            sum((a ^ b).bit_count() for a, b in zip(old["gray"], new["gray"])) +
            sum(a != b for a, b in zip(old["parity"], new["parity"])))
        work["diagnostic_bits_changed"] = sum(
            (original["metrics"][key] ^ changed["metrics"][key]).bit_count()
            for key in ("occupied_payload", "occupied_grid", "private_update_index_occupied_bits"))
        work["changed_data_bits"] = sum(a != b for a, b in zip(original["data"], changed["data"]))
        work["changed_grid_bits"] = sum(a != b for a, b in zip(original["grid"], changed["grid"]))
        work["audit_binary_bits_scanned"] = 2 * changed["metrics"]["serialized_layer_binary_bits"]
    return changed, work


def flip(c, layer, name, in_place=False, audit=True):
    _name(c, name)
    original, changed, work = _update_start(layer, in_place, audit)
    if changed["side"] == "left":
        _update_leaf(c, changed, name - 1, 1 - changed["data"][name - 1], work)
    else:
        t = c["tree_cells"]
        _write(c, changed, t + name - 1, 1 - changed["data"][t + name - 1], work)
        for a in relation.incoming(c["relation_code"], name, work):
            bit = 0
            for b in relation.neighbors(c["relation_code"], a, work):
                _add(work, "right_membership_reads")
                bit |= changed["data"][t + b - 1]
            _update_leaf(c, changed, a - 1, bit, work)
    return _update_finish(original, changed, work, audit)


def change_relation(c, left, right, a, b, value, prefer=None, in_place=False, audit=True):
    """Public edit and repair of one transformed-right path; left is reusable."""
    _name(c, a)
    _name(c, b)
    code, public_work = relation.edit(c["relation_code"], a, b, value, prefer)
    updated_c = {**c, "relation_code": code}
    original, updated_right, work = _update_start(right, in_place, audit)
    work.update({"public_" + key: count for key, count in public_work.items()})
    bit = 0
    for name in relation.neighbors(code, a, work):
        _add(work, "right_membership_reads")
        bit |= updated_right["data"][c["tree_cells"] + name - 1]
    _update_leaf(updated_c, updated_right, a - 1, bit, work)
    updated_right, work = _update_finish(original, updated_right, work, audit)
    return updated_c, left, updated_right, work
