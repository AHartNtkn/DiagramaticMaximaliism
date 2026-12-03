#!/usr/bin/env python3
"""Audit registered drawings and evidence without importing the production module.

The audit source rows are used only to reconstruct the loader's marks and to
check answers against the actual scene.  A separate evidence check proves that
the answer follows from acquired bits.  For n <= 6 it enumerates all legal row
pairs.  Above that threshold it checks exact monotone-OR certificates for the
four OR layouts, or decodes a completely observed bounded-run rank.  No claim
of exhaustive row-pair enumeration is made for larger scenes.

Usage: python independent_check.py artifacts --output artifacts/independent-verification.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path
import sys
from typing import Any


MODES = {"bitmap": 0, "edges": 1, "relationtree": 2, "runrank": 3, "rectangles": 4}
SIDES = ("left", "right")


class AuditError(ValueError):
    """The submitted drawing or its transcript violates the public contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AuditError(message)


def integer(value: Any, description: str, minimum: int = 0) -> int:
    require(type(value) is int and value >= minimum, f"{description} must be an integer >= {minimum}")
    return value


def bits(value: Any, length: int, description: str) -> list[int]:
    require(isinstance(value, list) and len(value) == length, f"{description} has the wrong length")
    require(all(type(x) is int and x in (0, 1) for x in value), f"{description} must have only binary integers")
    return value


def next_power_two(size: int) -> int:
    return 1 << max(0, (size - 1).bit_length()) if size else 1


def run_boundaries(row: list[int]) -> list[int]:
    return [i for i in range(len(row) + 1) if (row[i - 1] if i else 0) != (row[i] if i < len(row) else 0)]


def expected_rectangles(relation: list[list[int]]) -> list[dict[str, Any]]:
    classes: dict[tuple[int, ...], list[int]] = {}
    for a, row in enumerate(relation, 1):
        if any(row):
            classes.setdefault(tuple(row), []).append(a)
    result = []
    offset = 0
    for row, names in classes.items():
        neighbors = [b for b, bit in enumerate(row, 1) if bit]
        width = next_power_two(max(len(names), len(neighbors)))
        result.append({"left": names, "right": neighbors, "offset": offset, "width": width})
        offset += 2 * width - 1
    return result


def convention_audit(convention: Any, context: str) -> dict[str, Any]:
    require(isinstance(convention, dict), f"{context}: convention must be a dictionary")
    n = integer(convention.get("n"), f"{context}: n", minimum=1)
    relation = convention.get("relation")
    require(isinstance(relation, list) and len(relation) == n, f"{context}: relation must have n rows")
    for a, row in enumerate(relation):
        bits(row, n, f"{context}: relation row {a + 1}")
    mode = convention.get("mode")
    require(isinstance(mode, str) and mode in MODES, f"{context}: unknown mode {mode!r}")
    k = convention.get("k")
    if mode == "runrank":
        integer(k, f"{context}: k")
        require(k <= n, f"{context}: k exceeds n")
    else:
        require(k is None, f"{context}: k must be null outside runrank")
    groups: list[dict[str, Any]] = []
    edges: list[list[int]] = []
    count = None
    if mode == "bitmap":
        data_cells = n
    elif mode == "edges":
        edges = [[a + 1, b + 1] for a, row in enumerate(relation) for b, bit in enumerate(row) if bit]
        data_cells = len(edges)
    elif mode == "relationtree":
        data_cells = 2 * next_power_two(n) - 1 + n
    elif mode == "runrank":
        maximum_runs = min(k, (n + 1) // 2)
        count = sum(math.comb(n + 1, 2 * r) for r in range(maximum_runs + 1))
        data_cells = (count - 1).bit_length()
    else:
        groups = expected_rectangles(relation)
        data_cells = sum(2 * group["width"] - 1 for group in groups)
    require(convention.get("groups") == groups, f"{context}: rectangle groups do not match the public relation and canonical grouping")
    if mode == "edges" or "edges" in convention:
        require(convention.get("edges") == edges, f"{context}: compact edge addresses do not match the public relation")
    require(type(convention.get("data_cells")) is int and convention["data_cells"] == data_cells, f"{context}: data_cells disagrees with the derived layout")
    width = max(1, max(n, data_cells, 4, k or 0).bit_length())
    header_bits = 4 * width + 1
    cells = data_cells + header_bits
    columns = max(1, math.isqrt(cells))
    if columns * columns < cells:
        columns += 1
    inner_rows = (cells + columns - 1) // columns
    footprint = (columns + 2) * (inner_rows + 2)
    for key, expected in (("header_bits", header_bits), ("columns", columns), ("inner_rows", inner_rows), ("footprint", footprint)):
        require(type(convention.get(key)) is int and convention[key] == expected, f"{context}: {key} does not match the charged grid geometry")
    return {"n": n, "relation": relation, "mode": mode, "k": k, "data_cells": data_cells, "groups": groups, "edges": edges, "rank_count": count, "header_width": width, "header_bits": header_bits, "columns": columns, "inner_rows": inner_rows, "footprint": footprint}


def supports_for_layout(c: dict[str, Any], side: str) -> list[frozenset[int]]:
    """Derive the exact set of membership indices ORed at every data address."""
    n, mode = c["n"], c["mode"]
    if mode == "bitmap":
        return [frozenset((i,)) for i in range(n)]
    if mode == "edges":
        column = 0 if side == "left" else 1
        return [frozenset((edge[column] - 1,)) for edge in c["edges"]]

    def tree(leaves: list[frozenset[int]], width: int) -> list[frozenset[int]]:
        nodes = [frozenset() for _ in range(2 * width)]
        for i, leaf in enumerate(leaves):
            nodes[width + i] = leaf
        for node in range(width - 1, 0, -1):
            nodes[node] = nodes[2 * node] | nodes[2 * node + 1]
        return nodes[1:]

    if mode == "relationtree":
        if side == "left":
            leaves = [frozenset((i,)) for i in range(n)]
        else:
            leaves = [frozenset(j for j, bit in enumerate(row) if bit) for row in c["relation"]]
        return tree(leaves, next_power_two(n)) + [frozenset((i,)) for i in range(n)]
    if mode == "rectangles":
        result = []
        for group in c["groups"]:
            result.extend(tree([frozenset((name - 1,)) for name in group[side]], group["width"]))
        return result
    raise AuditError("runrank cells are not monotone ORs")


def rank_row(row: list[int], c: dict[str, Any]) -> int:
    boundaries = run_boundaries(row)
    runs = len(boundaries) // 2
    require(runs <= c["k"], f"runrank source violates the declared run promise: {runs} > {c['k']}")
    return sum(math.comb(c["n"] + 1, 2 * t) for t in range(runs)) + sum(math.comb(boundary, index) for index, boundary in enumerate(boundaries, 1))


def reconstruct_data(row: list[int], c: dict[str, Any], side: str, supports: list[frozenset[int]] | None = None) -> list[int]:
    if c["mode"] == "runrank":
        rank = rank_row(row, c)
        require(0 <= rank < c["rank_count"], "runrank reconstruction produced an out-of-range rank")
        return [(rank >> index) & 1 for index in range(c["data_cells"])]
    if supports is None:
        supports = supports_for_layout(c, side)
    return [int(any(row[index] for index in support)) for support in supports]


def reconstruct_grid(data: list[int], c: dict[str, Any], side: str) -> list[int]:
    width = c["header_width"]
    values = (c["n"], c["data_cells"], MODES[c["mode"]], c["k"] if c["k"] is not None else c["n"])
    header = [(value >> bit) & 1 for value in values for bit in range(width)] + [int(side == "right")]
    interior = header + data
    interior += [0] * (c["columns"] * c["inner_rows"] - len(interior))
    grid = [1] * c["footprint"]
    pitch = c["columns"] + 2
    for position, bit in enumerate(interior):
        y, x = divmod(position, c["columns"])
        grid[(y + 1) * pitch + x + 1] = bit
    return grid


def audit_layers(scene: dict[str, Any], c: dict[str, Any], context: str) -> dict[str, list[frozenset[int]]]:
    source = scene.get("sources")
    require(isinstance(source, dict) and set(source) == set(SIDES), f"{context}: sources must name exactly the two raw rows")
    supports = {}
    for side in SIDES:
        row = bits(source[side], c["n"], f"{context}: {side} audit source")
        layer = scene.get(side)
        require(isinstance(layer, dict) and layer.get("side") == side, f"{context}: {side} layer has the wrong side label")
        if c["mode"] != "runrank":
            supports[side] = supports_for_layout(c, side)
        expected = reconstruct_data(row, c, side, supports.get(side))
        stored = bits(layer.get("data"), c["data_cells"], f"{context}: {side} data")
        require(stored == expected, f"{context}: {side} data marks disagree with independent reconstruction")
        grid = bits(layer.get("grid"), c["footprint"], f"{context}: {side} grid")
        require(grid == reconstruct_grid(expected, c, side), f"{context}: {side} grid marks, header, padding, or registration disagree with independent reconstruction")
        metrics = layer.get("metrics", {})
        require(isinstance(metrics, dict), f"{context}: {side} metrics must be a dictionary")
        for key, value in (("occupied_data", sum(stored)), ("occupied_payload", sum(stored)), ("occupied_grid", sum(grid)), ("data_cells", len(stored)), ("footprint", len(grid)), ("retained_payload_mirror_bits",len(stored)), ("serialized_layer_binary_bits",len(stored)+len(grid)), ("probe_device_snapshot_bits",len(grid))):
            if key in metrics:
                require(metrics[key] == value, f"{context}: {side} metric {key} is incorrect")
    return supports


def normalize_cache(cache: Any, data_cells: int, context: str) -> dict[str, dict[int, int]]:
    require(isinstance(cache, dict) and set(cache) == set(SIDES), f"{context}: cache must have exactly left and right dictionaries")
    result = {}
    for side in SIDES:
        entries = cache[side]
        require(isinstance(entries, dict), f"{context}: {side} cache must be a dictionary")
        normalized: dict[int, int] = {}
        for raw_address, bit in entries.items():
            if type(raw_address) is int:
                address = raw_address
            else:
                require(isinstance(raw_address, str) and raw_address.isascii() and raw_address.isdigit(), f"{context}: invalid address {raw_address!r}")
                address = int(raw_address)
                require(str(address) == raw_address, f"{context}: address strings must be canonical decimal integers")
            require(0 <= address < data_cells, f"{context}: cached address is outside the data layout")
            require(address not in normalized, f"{context}: duplicate normalized cache address")
            require(type(bit) is int and bit in (0, 1), f"{context}: cached value must be a binary integer")
            normalized[address] = bit
        result[side] = normalized
    return result


def pair_indices(pair: Any, n: int, context: str) -> tuple[int, int]:
    require(isinstance(pair, list) and len(pair) == 2 and all(type(name) is int and 1 <= name <= n for name in pair), f"{context}: pair must give two in-range names")
    return pair[0] - 1, pair[1] - 1


def result_is_correct(operation: dict[str, Any], left: list[int], right: list[int], relation: list[list[int]]) -> bool:
    result = operation["result"]
    if operation["task"] == "verify":
        a, b = operation["pair"][0] - 1, operation["pair"][1] - 1
        return result["value"] == bool(left[a] and right[b] and relation[a][b])
    if result["kind"] == "witness":
        a, b = result["pair"][0] - 1, result["pair"][1] - 1
        return bool(left[a] and right[b] and relation[a][b])
    return not any(left[a] and right[b] and bit for a, row in enumerate(relation) for b, bit in enumerate(row))


def validate_result_shape(operation: dict[str, Any], n: int, context: str) -> None:
    require(operation.get("task") in ("find", "verify"), f"{context}: unknown task")
    result = operation.get("result")
    require(isinstance(result, dict), f"{context}: result must be a dictionary")
    if operation["task"] == "verify":
        pair_indices(operation.get("pair"), n, f"{context}: named verify")
        require(result.get("kind") == "verified" and type(result.get("value")) is bool, f"{context}: named verification requires a Boolean verified result")
    else:
        require(result.get("kind") in ("witness", "negative"), f"{context}: find requires a witness or negative result")
        if result["kind"] == "witness":
            pair_indices(result.get("pair"), n, f"{context}: witness")


def candidate_encodings(c: dict[str, Any], supports: dict[str, list[frozenset[int]]]) -> dict[str, list[tuple[list[int], list[int]]]]:
    rows = [list(values) for values in itertools.product((0, 1), repeat=c["n"])]
    if c["mode"] == "runrank":
        rows = [row for row in rows if len(run_boundaries(row)) // 2 <= c["k"]]
    return {side: [(row, reconstruct_data(row, c, side, supports.get(side))) for row in rows] for side in SIDES}


def exhaustive_evidence(operation: dict[str, Any], evidence: dict[str, dict[int, int]], c: dict[str, Any], encodings: dict[str, list[tuple[list[int], list[int]]]], context: str) -> dict[str, Any]:
    candidates = {side: [row for row, data in encodings[side] if all(data[address] == bit for address, bit in evidence[side].items())] for side in SIDES}
    require(candidates["left"] and candidates["right"], f"{context}: no legal rows agree with the acquired evidence")
    checked = 0
    for left in candidates["left"]:
        for right in candidates["right"]:
            checked += 1
            require(result_is_correct(operation, left, right, c["relation"]), f"{context}: evidence does not establish {operation['result']['kind']}; a consistent legal scene changes the answer")
    return {"method": "exhaustive_legal_rows", "enumeration_performed": True, "left_rows": len(candidates["left"]), "right_rows": len(candidates["right"]), "consistent_scene_pairs_checked": checked}


def unrank_observed(rank: int, c: dict[str, Any]) -> list[int]:
    """Invert colex ordering by descending binomial subtraction."""
    require(0 <= rank < c["rank_count"], "observed run rank is not a legal codeword")
    n = c["n"]
    remainder = rank
    runs = 0
    while remainder >= math.comb(n + 1, 2 * runs):
        remainder -= math.comb(n + 1, 2 * runs)
        runs += 1
    boundaries = [0] * (2 * runs)
    upper = n
    for index in range(2 * runs, 0, -1):
        low, high = index - 1, upper
        while low < high:
            middle = (low + high + 1) // 2
            if math.comb(middle, index) <= remainder:
                low = middle
            else:
                high = middle - 1
        boundaries[index - 1] = low
        remainder -= math.comb(low, index)
        upper = low - 1
    require(remainder == 0, "observed rank failed independent combinatorial decoding")
    return [int(any(start <= index < end for start, end in zip(boundaries[::2], boundaries[1::2]))) for index in range(n)]


def structural_evidence(operation: dict[str, Any], evidence: dict[str, dict[int, int]], c: dict[str, Any], supports: dict[str, list[frozenset[int]]], context: str) -> dict[str, Any]:
    forced_one: dict[str, set[int]] = {}
    possible_one: dict[str, set[int]] = {}
    decoded_sides = []
    for side in SIDES:
        if c["mode"] == "runrank":
            if len(evidence[side]) == c["data_cells"]:
                rank = sum(bit << address for address, bit in evidence[side].items())
                row = unrank_observed(rank, c)
                forced_one[side] = {index for index, bit in enumerate(row) if bit}
                possible_one[side] = set(forced_one[side])
                decoded_sides.append(side)
            else:
                # This conservative interval accepts only conclusions independent
                # of an incompletely observed rank.  It never consults sources.
                forced_one[side] = set()
                possible_one[side] = set(range(c["n"]))
        else:
            zero = set().union(*(supports[side][address] for address, bit in evidence[side].items() if not bit))
            clauses = [supports[side][address] - zero for address, bit in evidence[side].items() if bit]
            require(all(clauses), f"{context}: OR evidence has an impossible positive clause")
            forced_one[side] = set().union(*(set(clause) for clause in clauses if len(clause) == 1))
            possible_one[side] = set(range(c["n"])) - zero
    result = operation["result"]
    relation = c["relation"]
    if operation["task"] == "verify":
        a, b = pair_indices(operation["pair"], c["n"], context)
        proved = (bool(relation[a][b]) and a in forced_one["left"] and b in forced_one["right"]) if result["value"] else (not relation[a][b] or a not in possible_one["left"] or b not in possible_one["right"])
    elif result["kind"] == "witness":
        a, b = pair_indices(result["pair"], c["n"], context)
        proved = bool(relation[a][b]) and a in forced_one["left"] and b in forced_one["right"]
    else:
        proved = not any(relation[a][b] for a in possible_one["left"] for b in possible_one["right"])
    require(proved, f"{context}: structural evidence does not establish {result['kind']}")
    return {"method": "observed_rank_decoding" if c["mode"] == "runrank" else "exact_monotone_or_certificate", "enumeration_performed": False, "decoded_sides": decoded_sides, "forced_one_counts": {side: len(forced_one[side]) for side in SIDES}, "possible_one_counts": {side: len(possible_one[side]) for side in SIDES}, "consistent_scene_pairs_checked": 0}


def parse_reuse(scene: dict[str, Any], context: str) -> tuple[str, int, str] | None:
    reference = scene.get("reuse_from")
    if reference is None:
        require(scene.get("reused_side") is None, f"{context}: reused_side has no reuse_from")
        return None
    if isinstance(reference, dict):
        prior_name, operation = reference.get("scene"), reference.get("operation")
    elif isinstance(reference, list) and len(reference) == 2:
        prior_name, operation = reference
    else:
        raise AuditError(f"{context}: reuse_from must name a scene and an operation index")
    require(isinstance(prior_name, str) and prior_name, f"{context}: invalid reused scene name")
    integer(operation, f"{context}: reuse operation index")
    side = scene.get("reused_side")
    require(side in SIDES, f"{context}: reused_side must name exactly one unchanged side")
    return prior_name, operation, side


def check_scenes(scenes: dict[str, dict[str, Any]], enumeration_limit: int = 6) -> dict[str, Any]:
    """Validate an in-memory mapping of scene names to submitted JSON records."""
    require(isinstance(scenes, dict) and bool(scenes), "No scenes were supplied")
    require(type(enumeration_limit) is int and 6 <= enumeration_limit <= 12, "enumeration_limit must be an integer from 6 to 12")
    normalized: dict[str, dict[str, Any]] = {}
    for name, scene in scenes.items():
        require(isinstance(name, str) and name and isinstance(scene, dict), "Scene names and records are malformed")
        declared = scene.get("name", name)
        require(isinstance(declared, str) and declared and declared not in normalized, f"Duplicate or invalid scene name {declared!r}")
        normalized[declared] = scene
    scenes = normalized
    conventions = {}
    supports = {}
    for name, scene in scenes.items():
        conventions[name] = convention_audit(scene.get("convention"), name)
        supports[name] = audit_layers(scene, conventions[name], name)
    audited: dict[str, dict[str, Any]] = {}
    active: set[str] = set()
    earned_after: dict[str, list[dict[str, dict[int, int]]]] = {}

    def audit_scene(name: str) -> dict[str, Any]:
        if name in audited:
            return audited[name]
        require(name not in active, f"{name}: cyclic reuse dependency")
        require(name in scenes, f"Missing reused scene {name!r}")
        active.add(name)
        scene, c = scenes[name], conventions[name]
        initial = {side: {} for side in SIDES}
        reuse = parse_reuse(scene, name)
        if reuse is not None:
            previous_name, previous_operation, reused_side = reuse
            audit_scene(previous_name)
            require(previous_operation < len(earned_after[previous_name]), f"{name}: reused operation does not exist")
            previous = scenes[previous_name]
            require(scene["sources"][reused_side] == previous["sources"][reused_side], f"{name}: reused side changed its raw membership row")
            require(scene[reused_side]["data"] == previous[reused_side]["data"] and scene[reused_side]["grid"] == previous[reused_side]["grid"], f"{name}: reused side changed its physical marks or registration")
            initial[reused_side] = dict(earned_after[previous_name][previous_operation][reused_side])
        operations = scene.get("operations")
        require(isinstance(operations, list) and operations, f"{name}: scene has no reader operations")
        encodings = candidate_encodings(c, supports[name]) if c["n"] <= enumeration_limit else None
        evidence = initial
        operation_reports = []
        earned_after[name] = []
        operation_names = set()
        for index, operation in enumerate(operations):
            context = f"{name} operation {index}"
            require(isinstance(operation, dict), f"{context}: malformed operation")
            opname = operation.get("name")
            require(isinstance(opname, str) and opname and opname not in operation_names, f"{context}: operation name is absent or duplicated")
            operation_names.add(opname)
            validate_result_shape(operation, c["n"], context)
            before = normalize_cache(operation.get("cache_before"), c["data_cells"], f"{context} cache_before")
            require(before == evidence, f"{context}: cache_before is not exactly the earned evidence from the authorized predecessor")
            evidence = {side: dict(before[side]) for side in SIDES}
            for side in SIDES:
                require(all(scene[side]["data"][address] == bit for address, bit in evidence[side].items()), f"{context}: cached observation disagrees with the current {side} mark")
            probes = operation.get("probes")
            require(isinstance(probes, list), f"{context}: probes must be a list")
            require(type(operation.get("new_probes")) is int and operation["new_probes"] == len(probes), f"{context}: new_probes must count every recorded inspection exactly once")
            for probe_index, probe in enumerate(probes):
                require(isinstance(probe, dict), f"{context}: malformed probe {probe_index}")
                address = integer(probe.get("address"), f"{context}: probe address")
                require(address < c["data_cells"], f"{context}: probe address is outside the data layout")
                for side in SIDES:
                    bit = probe.get(side)
                    require(type(bit) is int and bit in (0, 1), f"{context}: probe response must give two binary integers")
                    require(bit == scene[side]["data"][address], f"{context}: probe {probe_index} {side} response disagrees with its mark")
                    evidence[side][address] = bit
            after = normalize_cache(operation.get("evidence_after"), c["data_cells"], f"{context} evidence_after")
            require(after == evidence, f"{context}: evidence_after is not exactly the earned cache plus recorded two-bit probes")
            require(result_is_correct(operation, scene["sources"]["left"], scene["sources"]["right"], c["relation"]), f"{context}: {operation['result']['kind']} result is false on the actual audit source rows")
            certificate = exhaustive_evidence(operation, evidence, c, encodings, context) if encodings is not None else structural_evidence(operation, evidence, c, supports[name], context)
            operation_reports.append({"name": opname, "task": operation["task"], "result": operation["result"], "new_probes": len(probes), "cached_bits_before": sum(map(len, before.values())), "evidence_bits_after": sum(map(len, evidence.values())), **certificate})
            earned_after[name].append({side: dict(evidence[side]) for side in SIDES})
        active.remove(name)
        report = {"name": name, "mode": c["mode"], "n": c["n"], "data_cells_per_layer": c["data_cells"], "footprint_per_layer": c["footprint"], "reused_side": reuse[2] if reuse else None, "operations": operation_reports}
        audited[name] = report
        return report

    for name in scenes:
        audit_scene(name)
    reports = [audited[name] for name in scenes]
    all_operations = [operation for report in reports for operation in report["operations"]]
    return {
        "checker": "independent_check.py (standard library; no production imports)",
        "status": "passed",
        "scene_count": len(reports),
        "layer_count": 2 * len(reports),
        "reuse_scene_count": sum(report["reused_side"] is not None for report in reports),
        "operation_count": len(all_operations),
        "new_probe_count": sum(operation["new_probes"] for operation in all_operations),
        "grid_bits_checked": sum(2 * report["footprint_per_layer"] for report in reports),
        "exhaustive_enumeration_limit": enumeration_limit,
        "exhaustively_checked_operations": sum(operation["enumeration_performed"] for operation in all_operations),
        "structurally_checked_operations": sum(not operation["enumeration_performed"] for operation in all_operations),
        "consistent_scene_pairs_checked": sum(operation["consistent_scene_pairs_checked"] for operation in all_operations),
        "scenes": reports,
    }


def load_scenes(path: Path) -> dict[str, dict[str, Any]]:
    scene_dir = path / "scenes" if (path / "scenes").is_dir() else path
    require(scene_dir.is_dir(), f"Scene directory does not exist: {scene_dir}")
    files = sorted(scene_dir.glob("*.json"))
    require(bool(files), f"No scene JSON files found in {scene_dir}")
    result = {}
    for file in files:
        try:
            with file.open(encoding="utf-8") as stream:
                scene = json.load(stream)
        except (OSError, json.JSONDecodeError) as error:
            raise AuditError(f"Cannot read scene {file}: {error}") from error
        require(isinstance(scene, dict), f"Scene JSON must be a dictionary: {file}")
        name = scene.get("name", file.stem)
        require(isinstance(name, str) and bool(name), f"Invalid scene name in {file}")
        require(name not in result, f"Duplicate scene name {name!r}")
        result[name] = scene
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path, help="artifact directory, or its scenes subdirectory")
    parser.add_argument("--output", type=Path, help="write the complete independent verification report")
    parser.add_argument("--enumeration-limit", type=int, default=6, help="exhaustively enumerate legal rows through this n (default 6)")
    args = parser.parse_args(argv)
    try:
        report = check_scenes(load_scenes(args.artifacts), args.enumeration_limit)
    except (AuditError, OSError) as error:
        print(f"INDEPENDENT CHECK FAILED: {error}", file=sys.stderr)
        return 1
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    summary = {key: value for key, value in report.items() if key != "scenes"}
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
