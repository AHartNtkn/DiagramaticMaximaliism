#!/usr/bin/env python3
"""Finite structural discovery constructions for diagrammatic maximalism.

Python 3.10+, standard library only. Prints clean JSON on stdout; exits with
code 0 on valid decisions and code 2 on malformed input.

Commands:
  python3 tools/structure_discovery.py edit-cuts INPUT.json
  python3 tools/structure_discovery.py independent-cuts INPUT.json
  python3 tools/structure_discovery.py congruence INPUT.json
  python3 tools/structure_discovery.py concepts INPUT.json
  python3 tools/structure_discovery.py petri-regions INPUT.json
  python3 tools/structure_discovery.py symmetries INPUT.json
  python3 tools/structure_discovery.py --self-test

Pass '-' as INPUT.json to read JSON from stdin.

Constructions implemented:
  - edit-cuts: Djoković distance cuts and partial-cube test
    (docs/domain-problems/discovering-structure.md)
  - independent-cuts: Boolean algebra of legal coordinate cuts, finest
    independent partition, and optional move locality
    (docs/domain-problems/instance-views.md)
  - congruence: Coarsest operation-compatible refinement of a visible
    partition with concrete split witnesses
    (docs/domain-problems/instance-views.md)
  - concepts: Formal concept lattice, Hasse cover diagram, object/attribute
    concept maps, and lattice join/meet structure
    (docs/domain-problems/instance-views.md)
  - petri-regions: Pure elementary-net 0/1 regions, separation tests,
    minimum-place net synthesis, and reachable-marking isomorphism check
    (docs/domain-problems/instance-views.md)
  - symmetries: Automorphism group, element/pair orbits, and intrinsic vs
    symmetry-breaking subset/partition/pair checks
    (docs/domain-problems/views.md)
"""
from __future__ import annotations

import argparse
from collections import deque
from itertools import combinations, product
import json
from pathlib import Path
import sys
from typing import Any


class InputError(ValueError):
    """Raised on malformed input data or CLI usage."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InputError(message)


def is_exact_int(value: Any, lower: int | None = None) -> bool:
    return type(value) is int and (lower is None or value >= lower)


def is_primitive_label(value: Any) -> bool:
    return type(value) in (str, int)


def is_cell_value(value: Any) -> bool:
    return type(value) in (str, int, bool)


def validate_distinct_labels(items: Any, field_name: str, allow_empty: bool = False) -> list[Any]:
    require(isinstance(items, list), f"{field_name} must be a JSON list")
    if not allow_empty:
        require(len(items) > 0, f"{field_name} must be nonempty")
    seen: set[tuple[type, Any]] = set()
    for item in items:
        require(is_primitive_label(item), f"{field_name} entries must be strings or integers")
        key = (type(item), item)
        require(key not in seen, f"{field_name} contains duplicate entry {item!r}")
        seen.add(key)
    return list(items)


def label_index_map(labels: list[Any]) -> dict[tuple[type, Any], int]:
    return {(type(val), val): idx for idx, val in enumerate(labels)}


def resolve_element(
    value: Any,
    labels: list[Any],
    index_map: dict[tuple[type, Any], int],
    context: str,
    allow_int_index: bool = True,
) -> int:
    key = (type(value), value)
    if key in index_map:
        return index_map[key]
    if allow_int_index and is_exact_int(value, 0) and value < len(labels):
        return value
    raise InputError(f"{context}: unknown element {value!r}")


def parse_operations(
    ops_raw: Any,
    labels: list[Any],
    index_map: dict[tuple[type, Any], int],
    allow_int_index: bool = True,
) -> list[dict[str, Any]]:
    require(isinstance(ops_raw, list), "operations must be a JSON list")
    n = len(labels)
    seen_names: set[str] = set()
    parsed: list[dict[str, Any]] = []
    for op in ops_raw:
        require(isinstance(op, dict), "each operation must be a JSON object")
        name = op.get("name")
        arity = op.get("arity")
        table_raw = op.get("table")
        require(isinstance(name, str) and bool(name), "operation name must be a nonempty string")
        require(name not in seen_names, f"duplicate operation name {name!r}")
        seen_names.add(name)
        require(is_exact_int(arity, 0), f"operation {name!r}: arity must be a nonnegative integer")
        expected_len = n ** arity
        require(
            isinstance(table_raw, list) and len(table_raw) == expected_len,
            f"operation {name!r}: table must have length {expected_len}",
        )
        table = tuple(
            resolve_element(
                val,
                labels,
                index_map,
                f"operation {name!r} table",
                allow_int_index=allow_int_index,
            )
            for val in table_raw
        )
        parsed.append({"name": name, "arity": arity, "table": table})
    return parsed


def eval_op(op_table: tuple[int, ...], n: int, args: tuple[int, ...]) -> int:
    idx = 0
    for a in args:
        idx = idx * n + a
    return op_table[idx]


# ---------------------------------------------------------------------------
# 1. edit-cuts: Djoković cuts & partial-cube recognition
# ---------------------------------------------------------------------------

def solve_edit_cuts(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    states = validate_distinct_labels(data.get("states"), "states", allow_empty=False)
    n = len(states)
    idx_of = label_index_map(states)

    edges_raw = data.get("edges")
    require(isinstance(edges_raw, list), "edges must be a JSON list")
    adj: list[list[int]] = [[] for _ in range(n)]
    edges: list[tuple[int, int]] = []
    seen_edges: set[tuple[int, int]] = set()
    for edge in edges_raw:
        require(isinstance(edge, list) and len(edge) == 2, "each edge must be a 2-element list [u, v]")
        u = resolve_element(edge[0], states, idx_of, "edge endpoint", allow_int_index=False)
        v = resolve_element(edge[1], states, idx_of, "edge endpoint", allow_int_index=False)
        require(u != v, f"self-loop on state {states[u]!r} is not allowed in a simple graph")
        canon = (u, v) if u < v else (v, u)
        require(canon not in seen_edges, f"duplicate edge between {states[u]!r} and {states[v]!r}")
        seen_edges.add(canon)
        adj[u].append(v)
        adj[v].append(u)
        edges.append((u, v))

    # Connected components in deterministic input state order.
    visited = [False] * n
    components: list[list[int]] = []
    for s in range(n):
        if not visited[s]:
            comp: list[int] = []
            q: deque[int] = deque([s])
            visited[s] = True
            while q:
                cur = q.popleft()
                comp.append(cur)
                for nxt in adj[cur]:
                    if not visited[nxt]:
                        visited[nxt] = True
                        q.append(nxt)
            comp.sort()
            components.append(comp)

    def analyze_component(comp: list[int], comp_idx: int) -> dict[str, Any]:
        m = len(comp)
        local_of = {g: i for i, g in enumerate(comp)}
        comp_edges = [(u, v) for (u, v) in edges if u in local_of and v in local_of]

        # All-pairs BFS shortest-path distances inside component.
        dist = [[-1] * m for _ in range(m)]
        for i, src in enumerate(comp):
            dist[i][i] = 0
            q: deque[int] = deque([src])
            while q:
                cur = q.popleft()
                cur_d = dist[i][local_of[cur]]
                for nxt in adj[cur]:
                    j = local_of[nxt]
                    if dist[i][j] == -1:
                        dist[i][j] = cur_d + 1
                        q.append(nxt)

        if m == 1:
            s0 = states[comp[0]]
            return {
                "states": [s0],
                "is_partial_cube": True,
                "dimension": 0,
                "cuts": [],
                "coordinates": [{"state": s0, "bits": [], "bitstring": ""}],
                "bitstrings": {str(s0): ""},
            }

        # Step 1 & 2: Djoković distance cut per edge, check for ties, deduplicate.
        cuts_order: list[frozenset[int]] = []
        cut_edges: dict[frozenset[int], list[list[Any]]] = {}
        for u, v in comp_edges:
            iu, iv = local_of[u], local_of[v]
            side_u: list[int] = []
            side_v: list[int] = []
            for ix in range(m):
                du, dv = dist[ix][iu], dist[ix][iv]
                if du == dv:
                    obstruction = {
                        "kind": "equidistant_tie",
                        "edge": [states[u], states[v]],
                        "state": states[comp[ix]],
                        "distance": du,
                    }
                    if len(components) > 1:
                        obstruction["component"] = comp_idx
                    return {
                        "states": [states[g] for g in comp],
                        "is_partial_cube": False,
                        "obstruction": obstruction,
                    }
                if du < dv:
                    side_u.append(ix)
                else:
                    side_v.append(ix)
            # Canonicalize so side_0 contains local vertex 0 (first state of component).
            side_0 = frozenset(side_u) if 0 in side_u else frozenset(side_v)
            if side_0 not in cut_edges:
                cuts_order.append(side_0)
                cut_edges[side_0] = []
            cut_edges[side_0].append([states[u], states[v]])

        # Build binary coordinate matrix.
        k = len(cuts_order)
        coords = [[0 if ix in side_0 else 1 for side_0 in cuts_order] for ix in range(m)]

        # Step 3: Verify Hamming distance equals graph distance for all pairs
        # (check shortest graph distances first so edge-level obstructions surface immediately).
        pairs_by_dist = sorted(
            ((dist[i][j], i, j) for i in range(m) for j in range(i + 1, m)),
        )
        for gd, i, j in pairs_by_dist:
            diff_cols = [c for c in range(k) if coords[i][c] != coords[j][c]]
            hd = len(diff_cols)
            if hd != gd:
                sep_cuts = []
                for c in diff_cols:
                    s0 = cuts_order[c]
                    sep_cuts.append({
                        "cut_index": c,
                        "edges": cut_edges[s0],
                        "side_0": [states[comp[ix]] for ix in range(m) if ix in s0],
                        "side_1": [states[comp[ix]] for ix in range(m) if ix not in s0],
                    })
                obstruction = {
                    "kind": "distance_mismatch",
                    "u": states[comp[i]],
                    "v": states[comp[j]],
                    "graph_distance": gd,
                    "hamming_distance": hd,
                    "separating_cuts": sep_cuts,
                }
                if len(components) > 1:
                    obstruction["component"] = comp_idx
                return {
                    "states": [states[g] for g in comp],
                    "is_partial_cube": False,
                    "obstruction": obstruction,
                }

        cuts_out = []
        for c, s0 in enumerate(cuts_order):
            cuts_out.append({
                "index": c,
                "side_0": [states[comp[ix]] for ix in range(m) if ix in s0],
                "side_1": [states[comp[ix]] for ix in range(m) if ix not in s0],
                "edges": cut_edges[s0],
            })
        coords_out = []
        bitstrings: dict[str, str] = {}
        for ix, g in enumerate(comp):
            bs = "".join(str(b) for b in coords[ix])
            coords_out.append({"state": states[g], "bits": coords[ix], "bitstring": bs})
            bitstrings[str(states[g])] = bs
        return {
            "states": [states[g] for g in comp],
            "is_partial_cube": True,
            "dimension": k,
            "cuts": cuts_out,
            "coordinates": coords_out,
            "bitstrings": bitstrings,
        }

    comp_results = [analyze_component(comp, i) for i, comp in enumerate(components)]
    if len(comp_results) == 1:
        res = comp_results[0]
        out: dict[str, Any] = {
            "command": "edit-cuts",
            "connected": True,
            "states": res["states"],
            "is_partial_cube": res["is_partial_cube"],
        }
        if res["is_partial_cube"]:
            out["dimension"] = res["dimension"]
            out["cuts"] = res["cuts"]
            out["coordinates"] = res["coordinates"]
            out["bitstrings"] = res["bitstrings"]
        else:
            out["obstruction"] = res["obstruction"]
        return out

    all_ok = all(r["is_partial_cube"] for r in comp_results)
    out = {
        "command": "edit-cuts",
        "connected": False,
        "states": states,
        "is_partial_cube": all_ok,
        "component_count": len(comp_results),
        "unreachable_component_pairs": [
            [i, j] for i in range(len(comp_results)) for j in range(i + 1, len(comp_results))
        ],
        "components": comp_results,
    }
    if not all_ok:
        out["obstruction"] = next(r["obstruction"] for r in comp_results if not r["is_partial_cube"])
    return out


# ---------------------------------------------------------------------------
# 2. independent-cuts: Boolean algebra of legal coordinate cuts & move locality
# ---------------------------------------------------------------------------

def solve_independent_cuts(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    parts = validate_distinct_labels(data.get("parts"), "parts", allow_empty=False)
    n = len(parts)

    rows_raw = data.get("rows")
    require(isinstance(rows_raw, list) and len(rows_raw) > 0, "rows must be a nonempty JSON list")
    rows: list[tuple[Any, ...]] = []
    row_to_idx: dict[tuple[tuple[type, Any], ...], int] = {}
    for r_idx, row in enumerate(rows_raw):
        require(isinstance(row, list) and len(row) == n, f"row {r_idx} must be a list of length {n}")
        for val in row:
            require(is_cell_value(val), f"row {r_idx}: values must be strings, integers, or booleans")
        typed_key = tuple((type(v), v) for v in row)
        require(typed_key not in row_to_idx, f"duplicate row at index {r_idx}: {row!r}")
        row_to_idx[typed_key] = r_idx
        rows.append(tuple(row))

    typed_rows = [tuple((type(v), v) for v in r) for r in rows]

    def is_cut_on_subset(sub_rows: list[tuple[Any, ...]], sub_set: set[tuple[Any, ...]], S: tuple[int, ...]) -> bool:
        m = len(sub_rows[0])
        in_s = set(S)
        # Project unique S-tuples and complement-tuples; R is a product iff |R| == |proj_S| * |proj_comp|
        # Wait: let's verify! For any nonempty finite set R ⊆ A × B,
        # R is closed under splicing on S  <=>  R == proj_S(R) × proj_{comp}(R)  <=>  |R| == |proj_S(R)| * |proj_{comp}(R)|!
        # Proof: R ⊆ proj_S(R) × proj_comp(R) always holds; equality holds iff sizes match!
        proj_s = {tuple(r[i] for i in S) for r in sub_rows}
        comp = tuple(i for i in range(m) if i not in in_s)
        proj_c = {tuple(r[i] for i in comp) for r in sub_rows}
        return len(sub_set) == len(proj_s) * len(proj_c)

    def decompose(indices: list[int], proj_rows: list[tuple[Any, ...]]) -> list[list[int]]:
        m = len(indices)
        if m <= 1:
            return [indices]
        require(m <= 20, "indecomposable candidate block exceeds exact subset search limit (20 parts)")
        proj_set = set(proj_rows)
        # Search for any nontrivial legal cut of size 1 .. m // 2.
        for size in range(1, m // 2 + 1):
            for combo in combinations(range(m), size):
                # Avoid checking both S and complement when m is even and size == m // 2.
                if size * 2 == m and 0 not in combo:
                    continue
                if is_cut_on_subset(proj_rows, proj_set, combo):
                    in_s = set(combo)
                    left_idx = [indices[i] for i in combo]
                    right_idx = [indices[i] for i in range(m) if i not in in_s]
                    left_rows = list({tuple(r[i] for i in combo) for r in proj_rows})
                    right_rows = list({tuple(r[i] for i in range(m) if i not in in_s) for r in proj_rows})
                    return decompose(left_idx, left_rows) + decompose(right_idx, right_rows)
        return [indices]

    blocks_idx = decompose(list(range(n)), typed_rows)
    blocks_idx = sorted((sorted(b) for b in blocks_idx), key=lambda b: b[0])

    # Verify Cartesian product reconstruction.
    block_projections: list[list[list[Any]]] = []
    prod_size = 1
    for b in blocks_idx:
        seen_proj: set[tuple[tuple[type, Any], ...]] = set()
        ordered_proj: list[list[Any]] = []
        for r, tr in zip(rows, typed_rows):
            pkey = tuple(tr[i] for i in b)
            if pkey not in seen_proj:
                seen_proj.add(pkey)
                ordered_proj.append([r[i] for i in b])
        block_projections.append(ordered_proj)
        prod_size *= len(ordered_proj)
    assert prod_size == len(rows), "internal error: product size mismatch"

    num_atoms = len(blocks_idx)
    legal_cuts_count = 1 << num_atoms
    legal_cuts: list[list[Any]] | None = None
    if num_atoms <= 10:
        legal_cuts = []
        for mask in range(legal_cuts_count):
            cut_indices: list[int] = []
            for bit in range(num_atoms):
                if (mask >> bit) & 1:
                    cut_indices.extend(blocks_idx[bit])
            cut_indices.sort()
            legal_cuts.append([parts[i] for i in cut_indices])

    result: dict[str, Any] = {
        "command": "independent-cuts",
        "parts": parts,
        "row_count": len(rows),
        "decomposable": num_atoms > 1,
        "finest_independent_partition": [[parts[i] for i in b] for b in blocks_idx],
        "block_projections": [
            {"parts": [parts[i] for i in b], "values": vals}
            for b, vals in zip(blocks_idx, block_projections)
        ],
        "legal_cuts_count": legal_cuts_count,
    }
    if legal_cuts is not None:
        result["legal_cuts"] = legal_cuts

    # Optional named total deterministic moves.
    moves_raw = data.get("moves")
    if moves_raw is not None:
        require(isinstance(moves_raw, list), "moves must be a JSON list")
        seen_moves: set[str] = set()
        moves_out: list[dict[str, Any]] = []
        # Union-Find over atoms to compute coarsest/finest move-compatible partition.
        parent = list(range(num_atoms))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x: int, y: int) -> None:
            rx, ry = find(x), find(y)
            if rx != ry:
                if rx < ry:
                    parent[ry] = rx
                else:
                    parent[rx] = ry

        def resolve_row(val: Any, context: str, allow_index: bool = True) -> int:
            if isinstance(val, list) and len(val) == n and all(is_cell_value(v) for v in val):
                tk = tuple((type(v), v) for v in val)
                if tk in row_to_idx:
                    return row_to_idx[tk]
                raise InputError(f"{context}: row {val!r} is not in the legal table")
            if allow_index and is_exact_int(val, 0) and val < len(rows):
                return val
            raise InputError(f"{context}: invalid row reference {val!r}")

        def is_move_local(next_row: list[int], coord_set: set[int]) -> bool:
            outside = [i for i in range(n) if i not in coord_set]
            inside = sorted(coord_set)
            seen_in: dict[tuple[Any, ...], tuple[Any, ...]] = {}
            for src_i, dst_i in enumerate(next_row):
                s_row = typed_rows[src_i]
                d_row = typed_rows[dst_i]
                if any(s_row[i] != d_row[i] for i in outside):
                    return False
                key_in = tuple(s_row[i] for i in inside)
                val_in = tuple(d_row[i] for i in inside)
                prev = seen_in.get(key_in)
                if prev is not None and prev != val_in:
                    return False
                seen_in[key_in] = val_in
            return True

        for mv in moves_raw:
            require(isinstance(mv, dict), "each move must be a JSON object")
            mname = mv.get("name")
            require(isinstance(mname, str) and bool(mname), "move name must be a nonempty string")
            require(mname not in seen_moves, f"duplicate move name {mname!r}")
            seen_moves.add(mname)
            has_next = "next" in mv
            has_trans = "transitions" in mv
            require(has_next != has_trans, f"move {mname!r}: provide exactly one of 'next' or 'transitions'")

            if has_next:
                nxt = mv["next"]
                require(
                    isinstance(nxt, list) and len(nxt) == len(rows),
                    f"move {mname!r}: 'next' must have length {len(rows)}",
                )
                next_row = [resolve_row(v, f"move {mname!r}") for v in nxt]
            else:
                trans = mv["transitions"]
                require(isinstance(trans, list), f"move {mname!r}: 'transitions' must be a list")
                mapping: dict[int, int] = {}
                for entry in trans:
                    require(
                        isinstance(entry, list) and len(entry) == 2,
                        f"move {mname!r}: each transition must be [src_row, dst_row]",
                    )
                    si = resolve_row(entry[0], f"move {mname!r} source")
                    di = resolve_row(entry[1], f"move {mname!r} target")
                    require(si not in mapping, f"move {mname!r}: nondeterministic source row {rows[si]!r}")
                    mapping[si] = di
                require(
                    len(mapping) == len(rows),
                    f"move {mname!r}: move must be total on all {len(rows)} legal rows",
                )
                next_row = [mapping[i] for i in range(len(rows))]

            # Check locality to each individual atom block.
            local_blocks = [
                [parts[i] for i in b]
                for b in blocks_idx
                if is_move_local(next_row, set(b))
            ]

            # Find unique minimal legal cut (union of atoms) to which move is local.
            # An atom a is required in min_cut iff removing atom a from the full set breaks locality!
            # Wait: let's verify! Because local legal cuts form a filter closed under intersection
            # (proven on Cartesian products), a cut C contains min_cut iff C is local.
            # Hence atom a ∈ min_cut iff (all_atoms \ {a}) is NOT local!
            required_atoms: list[int] = []
            for a_idx in range(num_atoms):
                without_a = set(range(n)) - set(blocks_idx[a_idx])
                if not is_move_local(next_row, without_a):
                    required_atoms.append(a_idx)
            min_cut_coords = sorted(i for a_idx in required_atoms for i in blocks_idx[a_idx])
            assert is_move_local(next_row, set(min_cut_coords)), "internal error: minimal cut failed locality"
            if len(required_atoms) >= 2:
                for other in required_atoms[1:]:
                    union(required_atoms[0], other)

            moves_out.append({
                "name": mname,
                "local_to_blocks": local_blocks,
                "local_to_some_finest_block": len(local_blocks) > 0,
                "minimal_local_cut": [parts[i] for i in min_cut_coords],
            })

        grouped: dict[int, list[int]] = {}
        for a_idx in range(num_atoms):
            root = find(a_idx)
            grouped.setdefault(root, []).extend(blocks_idx[a_idx])
        move_part = sorted((sorted(coords) for coords in grouped.values()), key=lambda b: b[0])

        result["moves"] = moves_out
        result["all_moves_local_to_finest_partition"] = all(
            m["local_to_some_finest_block"] for m in moves_out
        )
        result["move_compatible_partition"] = [[parts[i] for i in b] for b in move_part]

    return result


# ---------------------------------------------------------------------------
# 3. congruence: Coarsest operation-compatible refinement with witnesses
# ---------------------------------------------------------------------------

def solve_congruence(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    if "states" in data:
        states = validate_distinct_labels(data["states"], "states", allow_empty=False)
    elif "size" in data:
        size = data["size"]
        require(is_exact_int(size, 1), "size must be a positive integer")
        states = list(range(size))
    else:
        raise InputError("input must provide 'states' (or 'size')")

    n = len(states)
    idx_of = label_index_map(states)
    operations = parse_operations(data.get("operations", []), states, idx_of, allow_int_index=True)

    vp_raw = data.get("visible_partition")
    require(isinstance(vp_raw, list) and len(vp_raw) > 0, "visible_partition must be a nonempty list of blocks")
    seen_states: set[int] = set()
    partition: list[list[int]] = []
    for b_idx, blk in enumerate(vp_raw):
        require(isinstance(blk, list) and len(blk) > 0, f"visible_partition block {b_idx} must be a nonempty list")
        b_indices: list[int] = []
        for el in blk:
            si = resolve_element(el, states, idx_of, f"visible_partition block {b_idx}", allow_int_index=True)
            require(si not in seen_states, f"state {states[si]!r} appears more than once in visible_partition")
            seen_states.add(si)
            b_indices.append(si)
        b_indices.sort()
        partition.append(b_indices)
    require(len(seen_states) == n, "visible_partition must cover every state")
    partition.sort(key=lambda b: b[0])
    initial_partition = [[states[i] for i in b] for b in partition]

    # Precompute all unary translations (op_name, slot, fixed_args_with_None_at_slot, values_tuple).
    unary_maps: list[tuple[str, int, list[Any], tuple[int, ...]]] = []
    for op in operations:
        arity = op["arity"]
        if arity == 0:
            continue
        table = op["table"]
        name = op["name"]
        for slot in range(arity):
            for fixed in product(range(n), repeat=arity - 1):
                vals = []
                for x in range(n):
                    args = fixed[:slot] + (x,) + fixed[slot:]
                    vals.append(eval_op(table, n, args))
                ctx = [states[a] for a in fixed[:slot]] + ["_"] + [states[a] for a in fixed[slot:]]
                unary_maps.append((name, slot, ctx, tuple(vals)))

    splits: list[dict[str, Any]] = []
    rounds = 0
    while True:
        block_of = [0] * n
        for bi, blk in enumerate(partition):
            for s in blk:
                block_of[s] = bi

        new_partition: list[list[int]] = []
        round_splits: list[dict[str, Any]] = []
        for blk in partition:
            if len(blk) == 1:
                new_partition.append(blk)
                continue
            groups: dict[tuple[int, ...], list[int]] = {}
            for s in blk:
                sig = tuple(block_of[vals[s]] for (_, _, _, vals) in unary_maps)
                groups.setdefault(sig, []).append(s)
            sub_blocks = sorted((sorted(g) for g in groups.values()), key=lambda b: b[0])
            new_partition.extend(sub_blocks)
            if len(sub_blocks) > 1:
                witnesses = []
                for i in range(len(sub_blocks)):
                    for j in range(i + 1, len(sub_blocks)):
                        u, v = sub_blocks[i][0], sub_blocks[j][0]
                        for name, slot, ctx, vals in unary_maps:
                            fu, fv = vals[u], vals[v]
                            if block_of[fu] != block_of[fv]:
                                witnesses.append({
                                    "state_a": states[u],
                                    "state_b": states[v],
                                    "operation": name,
                                    "slot": slot,
                                    "context": ctx,
                                    "result_a": states[fu],
                                    "result_b": states[fv],
                                    "block_a": [states[x] for x in partition[block_of[fu]]],
                                    "block_b": [states[x] for x in partition[block_of[fv]]],
                                })
                                break
                round_splits.append({
                    "round": rounds + 1,
                    "parent_block": [states[x] for x in blk],
                    "sub_blocks": [[states[x] for x in sb] for sb in sub_blocks],
                    "witnesses": witnesses,
                })

        if not round_splits:
            break
        rounds += 1
        splits.extend(round_splits)
        partition = sorted(new_partition, key=lambda b: b[0])

    # Build and verify quotient operations on the final blocks.
    final_block_of = [0] * n
    for bi, blk in enumerate(partition):
        for s in blk:
            final_block_of[s] = bi
    k = len(partition)
    quotient_ops = []
    for op in operations:
        arity = op["arity"]
        table = op["table"]
        q_table = []
        for block_args in product(range(k), repeat=arity):
            rep_args = tuple(partition[b][0] for b in block_args)
            q_val = final_block_of[eval_op(table, n, rep_args)]
            q_table.append(q_val)
        # Verify operation compatibility across all actual tuples.
        for args in product(range(n), repeat=arity):
            b_args = tuple(final_block_of[a] for a in args)
            expected = eval_op(tuple(q_table), k, b_args)
            actual = final_block_of[eval_op(table, n, args)]
            assert actual == expected, "internal error: final partition is not a congruence"
        quotient_ops.append({"name": op["name"], "arity": arity, "table": q_table})

    final_partition = [[states[i] for i in b] for b in partition]
    return {
        "command": "congruence",
        "states": states,
        "initial_partition": initial_partition,
        "final_partition": final_partition,
        "is_initial_congruence": len(splits) == 0,
        "is_discrete": len(final_partition) == n,
        "rounds": rounds,
        "splits": splits,
        "quotient_operations": quotient_ops,
    }


# ---------------------------------------------------------------------------
# 4. concepts: Formal concept lattice & Hasse cover diagram
# ---------------------------------------------------------------------------

def solve_concepts(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    objects = validate_distinct_labels(data.get("objects"), "objects", allow_empty=True)
    attributes = validate_distinct_labels(data.get("attributes"), "attributes", allow_empty=True)
    n_obj = len(objects)
    n_attr = len(attributes)
    obj_idx = label_index_map(objects)
    attr_idx = label_index_map(attributes)

    has_inc = "incidence" in data
    has_mat = "matrix" in data
    require(has_inc != has_mat, "provide exactly one of 'incidence' or 'matrix'")

    obj_attrs = [0] * n_obj
    attr_objs = [0] * n_attr

    if has_inc:
        inc = data["incidence"]
        require(isinstance(inc, list), "incidence must be a JSON list of [object, attribute] pairs")
        for pair in inc:
            require(isinstance(pair, list) and len(pair) == 2, "each incidence entry must be [object, attribute]")
            oi = resolve_element(pair[0], objects, obj_idx, "incidence object", allow_int_index=False)
            ai = resolve_element(pair[1], attributes, attr_idx, "incidence attribute", allow_int_index=False)
            obj_attrs[oi] |= 1 << ai
            attr_objs[ai] |= 1 << oi
    else:
        mat = data["matrix"]
        require(isinstance(mat, list) and len(mat) == n_obj, f"matrix must have {n_obj} rows")
        for oi, row in enumerate(mat):
            require(isinstance(row, list) and len(row) == n_attr, f"matrix row {oi} must have length {n_attr}")
            for ai, val in enumerate(row):
                require(val in (0, 1, False, True), f"matrix[{oi}][{ai}] must be boolean or 0/1")
                if bool(val):
                    obj_attrs[oi] |= 1 << ai
                    attr_objs[ai] |= 1 << oi

    all_objs_mask = (1 << n_obj) - 1
    all_attrs_mask = (1 << n_attr) - 1

    def prime_obj(s_mask: int) -> int:
        res = all_attrs_mask
        m = s_mask
        while m:
            lsb = m & -m
            oi = lsb.bit_length() - 1
            res &= obj_attrs[oi]
            m ^= lsb
        return res

    def prime_attr(t_mask: int) -> int:
        res = all_objs_mask
        m = t_mask
        while m:
            lsb = m & -m
            ai = lsb.bit_length() - 1
            res &= attr_objs[ai]
            m ^= lsb
        return res

    # Generate all formal concept extents as intersections of attribute extents.
    extent_set: set[int] = {all_objs_mask}
    for ai in range(n_attr):
        am = attr_objs[ai]
        extent_set.update({e & am for e in extent_set})

    def mask_to_indices(mask: int) -> list[int]:
        out: list[int] = []
        m = mask
        while m:
            lsb = m & -m
            out.append(lsb.bit_length() - 1)
            m ^= lsb
        return out

    extents_sorted = sorted(
        extent_set,
        key=lambda e: (e.bit_count(), tuple(mask_to_indices(e))),
    )
    intents_list: list[int] = []
    extent_to_id: dict[int, int] = {}
    for cid, ext in enumerate(extents_sorted):
        intent = prime_obj(ext)
        assert prime_attr(intent) == ext, "internal error: Galois closure mismatch"
        intents_list.append(intent)
        extent_to_id[ext] = cid

    num_concepts = len(extents_sorted)
    # Hasse cover relations: c1 < c2 (ext1 ⊂ ext2) with no c3 strictly between.
    covers: list[list[int]] = []
    for i in range(num_concepts):
        e1 = extents_sorted[i]
        supers = [j for j in range(i + 1, num_concepts) if (e1 & extents_sorted[j]) == e1]
        for j in supers:
            e2 = extents_sorted[j]
            is_cover = True
            for k in supers:
                if k == j:
                    continue
                ek = extents_sorted[k]
                if (ek & e2) == ek:
                    is_cover = False
                    break
            if is_cover:
                covers.append([i, j])

    object_concept_map = []
    object_concepts: dict[str, int] = {}
    for oi, obj in enumerate(objects):
        cid = extent_to_id[prime_attr(obj_attrs[oi])]
        object_concept_map.append({"object": obj, "concept_id": cid})
        object_concepts[str(obj)] = cid

    attribute_concept_map = []
    attribute_concepts: dict[str, int] = {}
    for ai, attr in enumerate(attributes):
        cid = extent_to_id[attr_objs[ai]]
        attribute_concept_map.append({"attribute": attr, "concept_id": cid})
        attribute_concepts[str(attr)] = cid

    concepts_out = [
        {
            "id": cid,
            "extent": [objects[i] for i in mask_to_indices(ext)],
            "intent": [attributes[j] for j in mask_to_indices(intents_list[cid])],
        }
        for cid, ext in enumerate(extents_sorted)
    ]

    result: dict[str, Any] = {
        "command": "concepts",
        "objects": objects,
        "attributes": attributes,
        "concept_count": num_concepts,
        "bottom_id": 0,
        "top_id": num_concepts - 1,
        "concepts": concepts_out,
        "covers": covers,
        "object_concept_map": object_concept_map,
        "attribute_concept_map": attribute_concept_map,
        "object_concepts": object_concepts,
        "attribute_concepts": attribute_concepts,
    }
    if num_concepts <= 64:
        meet_table = [
            [extent_to_id[extents_sorted[i] & extents_sorted[j]] for j in range(num_concepts)]
            for i in range(num_concepts)
        ]
        join_table = [
            [extent_to_id[prime_attr(intents_list[i] & intents_list[j])] for j in range(num_concepts)]
            for i in range(num_concepts)
        ]
        result["meet_table"] = meet_table
        result["join_table"] = join_table

    return result


# ---------------------------------------------------------------------------
# 5. petri-regions: Pure elementary-net synthesis & obstructions
# ---------------------------------------------------------------------------

def solve_petri_regions(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    states = validate_distinct_labels(data.get("states"), "states", allow_empty=False)
    n = len(states)
    idx_of = label_index_map(states)

    require("initial" in data, "input must specify 'initial' state")
    init_idx = resolve_element(data["initial"], states, idx_of, "initial state", allow_int_index=False)

    trans_raw = data.get("transitions")
    require(isinstance(trans_raw, list), "transitions must be a JSON list")

    explicit_events = data.get("events")
    if explicit_events is not None:
        events = validate_distinct_labels(explicit_events, "events", allow_empty=True)
        ev_idx_map = label_index_map(events)
    else:
        events = []
        ev_idx_map = {}

    transitions_set: set[tuple[int, int, int]] = set()
    transitions: list[tuple[int, int, int]] = []
    adj: list[list[int]] = [[] for _ in range(n)]
    event_edges: dict[int, list[tuple[int, int]]] = {}
    out_events: list[set[int]] = [set() for _ in range(n)]

    for entry in trans_raw:
        require(
            isinstance(entry, list) and len(entry) == 3,
            "each transition must be a 3-element list [src, event, dst]",
        )
        src = resolve_element(entry[0], states, idx_of, "transition source", allow_int_index=False)
        ev = entry[1]
        require(is_primitive_label(ev) and (ev != ""), "transition event must be a nonempty string or integer")
        dst = resolve_element(entry[2], states, idx_of, "transition target", allow_int_index=False)
        ev_key = (type(ev), ev)
        if explicit_events is not None:
            require(ev_key in ev_idx_map, f"transition event {ev!r} not in declared events")
            ei = ev_idx_map[ev_key]
        else:
            if ev_key not in ev_idx_map:
                ev_idx_map[ev_key] = len(events)
                events.append(ev)
            ei = ev_idx_map[ev_key]
        triple = (src, ei, dst)
        if triple not in transitions_set:
            transitions_set.add(triple)
            transitions.append(triple)
            adj[src].append(dst)
            event_edges.setdefault(ei, []).append((src, dst))
            out_events[src].add(ei)

    num_events = len(events)
    for ei, ev in enumerate(events):
        require(ei in event_edges and len(event_edges[ei]) > 0, f"event {ev!r} has no transition in the graph")

    # Verify all states are reachable from initial.
    reached = {init_idx}
    q: deque[int] = deque([init_idx])
    while q:
        cur = q.popleft()
        for nxt in adj[cur]:
            if nxt not in reached:
                reached.add(nxt)
                q.append(nxt)
    if len(reached) != n:
        unreached = [states[i] for i in range(n) if i not in reached]
        raise InputError(f"all states must be reachable from initial; unreachable: {unreached!r}")

    # Enumerate all nontrivial pure elementary-net 0/1 regions.
    # Each region: (marking_mask, effects_tuple) where effects_tuple[ei] in {"consume", "produce", "ignore"}.
    regions: list[tuple[int, tuple[str, ...]]] = []

    if n <= 18:
        full_mask = (1 << n) - 1
        for mask in range(1, full_mask):
            effects: list[str] = []
            valid = True
            for ei in range(num_events):
                kind: str | None = None
                for src, dst in event_edges[ei]:
                    bs = (mask >> src) & 1
                    bd = (mask >> dst) & 1
                    if bs == 1 and bd == 0:
                        edge_kind = "consume"
                    elif bs == 0 and bd == 1:
                        edge_kind = "produce"
                    else:
                        edge_kind = "ignore"
                    if kind is None:
                        kind = edge_kind
                    elif kind != edge_kind:
                        valid = False
                        break
                if not valid or kind is None:
                    valid = False
                    break
                effects.append(kind)
            if valid:
                regions.append((mask, tuple(effects)))
    elif num_events <= 12:
        # Enumerate effect assignments and solve 0/1 markings on ignore-edge components.
        seen_masks: set[int] = set()
        for effects in product(("consume", "produce", "ignore"), repeat=num_events):
            forced: list[int | None] = [None] * n
            ok = True
            ign_adj: list[list[int]] = [[] for _ in range(n)]
            for ei, eff in enumerate(effects):
                for src, dst in event_edges[ei]:
                    if eff == "consume":
                        if (forced[src] is not None and forced[src] != 1) or (forced[dst] is not None and forced[dst] != 0):
                            ok = False
                            break
                        forced[src] = 1
                        forced[dst] = 0
                    elif eff == "produce":
                        if (forced[src] is not None and forced[src] != 0) or (forced[dst] is not None and forced[dst] != 1):
                            ok = False
                            break
                        forced[src] = 0
                        forced[dst] = 1
                    else:
                        ign_adj[src].append(dst)
                        ign_adj[dst].append(src)
                if not ok:
                    break
            if not ok:
                continue
            # Propagate forced values across ignore components and enumerate free components.
            comp_id = [-1] * n
            comp_val: list[int | None] = []
            for s in range(n):
                if comp_id[s] != -1:
                    continue
                cid = len(comp_val)
                val: int | None = None
                stack = [s]
                comp_id[s] = cid
                while stack:
                    u = stack.pop()
                    if forced[u] is not None:
                        if val is not None and val != forced[u]:
                            ok = False
                            break
                        val = forced[u]
                    for w in ign_adj[u]:
                        if comp_id[w] == -1:
                            comp_id[w] = cid
                            stack.append(w)
                if not ok:
                    break
                comp_val.append(val)
            if not ok:
                continue
            free_comps = [c for c, v in enumerate(comp_val) if v is None]
            require(len(free_comps) <= 18, "region search exceeds exact enumeration bound")
            for choice in product((0, 1), repeat=len(free_comps)):
                assigned = list(comp_val)
                for c, bit in zip(free_comps, choice):
                    assigned[c] = bit
                mask = 0
                for s in range(n):
                    if assigned[comp_id[s]] == 1:
                        mask |= 1 << s
                if 0 < mask < (1 << n) - 1 and mask not in seen_masks:
                    seen_masks.add(mask)
                    regions.append((mask, effects))
    else:
        raise InputError("petri-regions exceeds exact enumeration bound (states > 18 and events > 12)")

    # Check state separation and disabled-event exclusion.
    state_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    disabled_pairs = [(s, ei) for s in range(n) for ei in range(num_events) if ei not in out_events[s]]

    state_failures: list[list[Any]] = []
    event_failures: list[dict[str, Any]] = []

    region_covers: list[int] = [0] * len(regions)
    ob_bit = 0

    for i, j in state_pairs:
        covered = False
        for r_idx, (mask, _) in enumerate(regions):
            if ((mask >> i) & 1) != ((mask >> j) & 1):
                region_covers[r_idx] |= 1 << ob_bit
                covered = True
        if not covered:
            state_failures.append([states[i], states[j]])
        ob_bit += 1

    for s, ei in disabled_pairs:
        covered = False
        for r_idx, (mask, effs) in enumerate(regions):
            bit = (mask >> s) & 1
            eff = effs[ei]
            if (eff == "consume" and bit == 0) or (eff == "produce" and bit == 1):
                region_covers[r_idx] |= 1 << ob_bit
                covered = True
        if not covered:
            event_failures.append({"state": states[s], "event": events[ei]})
        ob_bit += 1

    if state_failures or event_failures:
        if state_failures:
            primary: dict[str, Any] = {
                "kind": "state_separation_failure",
                "states": state_failures[0],
            }
        else:
            primary = {
                "kind": "event_separation_failure",
                "state": event_failures[0]["state"],
                "event": event_failures[0]["event"],
            }
        return {
            "command": "petri-regions",
            "states": states,
            "initial": states[init_idx],
            "events": events,
            "synthesizable": False,
            "regions_count": len(regions),
            "obstruction": primary,
            "state_separation_failures": state_failures,
            "event_separation_failures": event_failures,
        }

    # Exact minimum set cover over regions to minimize place count.
    full_ob = (1 << ob_bit) - 1
    if full_ob == 0:
        chosen_indices: list[int] = []
    else:
        # Remove empty or dominated region cover sets.
        candidates = [(r_idx, cov) for r_idx, cov in enumerate(region_covers) if cov != 0]
        # Deduplicate identical cover sets (keeping earliest region).
        unique_by_cov: dict[int, int] = {}
        for r_idx, cov in candidates:
            unique_by_cov.setdefault(cov, r_idx)
        uniq = [(r_idx, cov) for cov, r_idx in unique_by_cov.items()]
        # Prune strictly dominated covers.
        non_dominated = []
        for i, (r_idx, cov) in enumerate(uniq):
            if any(i != j and (cov & other_cov) == cov for j, (_, other_cov) in enumerate(uniq)):
                continue
            non_dominated.append((r_idx, cov))
        non_dominated.sort(key=lambda item: (-item[1].bit_count(), item[0]))

        # Precompute which candidates cover each obligation bit.
        ob_to_cands: list[list[int]] = [[] for _ in range(ob_bit)]
        for c_pos, (_, cov) in enumerate(non_dominated):
            m = cov
            while m:
                lsb = m & -m
                ob_to_cands[lsb.bit_length() - 1].append(c_pos)
                m ^= lsb

        # Iterative deepening exact search using MRV (most constrained uncovered obligation).
        solution: list[int] | None = None

        def dfs(uncovered: int, budget: int, picked: list[int]) -> bool:
            nonlocal solution
            if uncovered == 0:
                solution = [non_dominated[p][0] for p in picked]
                return True
            if budget == 0:
                return False
            # Pick uncovered obligation with fewest covering candidates.
            best_ob = -1
            best_cands: list[int] = []
            m = uncovered
            while m:
                lsb = m & -m
                b = lsb.bit_length() - 1
                cands = ob_to_cands[b]
                if best_ob == -1 or len(cands) < len(best_cands):
                    best_ob = b
                    best_cands = cands
                    if len(best_cands) == 1:
                        break
                m ^= lsb
            # Try candidates covering best_ob, ordered by most newly covered bits.
            ordered = sorted(best_cands, key=lambda c: -(non_dominated[c][1] & uncovered).bit_count())
            for c_pos in ordered:
                new_uncov = uncovered & ~non_dominated[c_pos][1]
                picked.append(c_pos)
                if dfs(new_uncov, budget - 1, picked):
                    return True
                picked.pop()
            return False

        for target_k in range(1, len(non_dominated) + 1):
            if dfs(full_ob, target_k, []):
                break
        assert solution is not None, "internal error: no set cover found despite passing checks"
        chosen_indices = sorted(solution)

    # Verify that reachable markings of the synthesized elementary net match the input graph.
    chosen_regions = [regions[i] for i in chosen_indices]
    state_marking_tuples = [
        tuple((mask >> s) & 1 for mask, _ in chosen_regions)
        for s in range(n)
    ]
    assert len(set(state_marking_tuples)) == n, "internal error: markings do not separate states"
    marking_to_state = {m: s for s, m in enumerate(state_marking_tuples)}

    init_marking = state_marking_tuples[init_idx]
    reached_markings: set[tuple[int, ...]] = {init_marking}
    mq: deque[tuple[int, ...]] = deque([init_marking])
    net_edges: set[tuple[int, int, int]] = set()
    while mq:
        cur_m = mq.popleft()
        assert cur_m in marking_to_state, "internal error: net reached a marking outside state graph"
        src_s = marking_to_state[cur_m]
        for ei in range(num_events):
            enabled = True
            nxt_list = list(cur_m)
            for p_i, (_, effs) in enumerate(chosen_regions):
                eff = effs[ei]
                if eff == "consume":
                    if cur_m[p_i] != 1:
                        enabled = False
                        break
                    nxt_list[p_i] = 0
                elif eff == "produce":
                    if cur_m[p_i] != 0:
                        enabled = False
                        break
                    nxt_list[p_i] = 1
            if enabled:
                nxt_m = tuple(nxt_list)
                assert nxt_m in marking_to_state, "internal error: fired transition left state graph"
                dst_s = marking_to_state[nxt_m]
                net_edges.add((src_s, ei, dst_s))
                if nxt_m not in reached_markings:
                    reached_markings.add(nxt_m)
                    mq.append(nxt_m)

    verified = (len(reached_markings) == n) and (net_edges == transitions_set)
    assert verified, "internal error: synthesized Petri net reachable graph does not match input"

    places_out = []
    for p_i, (mask, effs) in enumerate(chosen_regions):
        places_out.append({
            "id": f"p{p_i}",
            "initial_tokens": (mask >> init_idx) & 1,
            "marking": {str(states[s]): (mask >> s) & 1 for s in range(n)},
            "consume_events": [events[ei] for ei, ef in enumerate(effs) if ef == "consume"],
            "produce_events": [events[ei] for ei, ef in enumerate(effs) if ef == "produce"],
            "effects": {str(events[ei]): ef for ei, ef in enumerate(effs)},
        })

    return {
        "command": "petri-regions",
        "states": states,
        "initial": states[init_idx],
        "events": events,
        "synthesizable": True,
        "regions_count": len(regions),
        "minimum_places": len(places_out),
        "places": places_out,
        "initial_marking": list(init_marking),
        "state_markings": {str(states[s]): list(state_marking_tuples[s]) for s in range(n)},
        "verified_isomorphic": verified,
    }


# ---------------------------------------------------------------------------
# 6. symmetries: Automorphism group, orbits, and invariance checks
# ---------------------------------------------------------------------------

def solve_symmetries(data: Any) -> dict[str, Any]:
    require(isinstance(data, dict), "input must be a JSON object")
    if "elements" in data:
        elements = validate_distinct_labels(data["elements"], "elements", allow_empty=False)
    elif "states" in data:
        elements = validate_distinct_labels(data["states"], "states", allow_empty=False)
    elif "size" in data:
        size = data["size"]
        require(is_exact_int(size, 1), "size must be a positive integer")
        elements = list(range(size))
    else:
        raise InputError("input must provide 'elements' (or 'states' / 'size')")

    n = len(elements)
    idx_of = label_index_map(elements)

    # Parse relations.
    rels_raw = data.get("relations", [])
    require(isinstance(rels_raw, list), "relations must be a JSON list")
    relations: list[dict[str, Any]] = []
    seen_rel_names: set[str] = set()
    for rel in rels_raw:
        require(isinstance(rel, dict), "each relation must be a JSON object")
        rname = rel.get("name")
        arity = rel.get("arity")
        tuples_raw = rel.get("tuples")
        require(isinstance(rname, str) and bool(rname), "relation name must be a nonempty string")
        require(rname not in seen_rel_names, f"duplicate relation name {rname!r}")
        seen_rel_names.add(rname)
        require(is_exact_int(arity, 1), f"relation {rname!r}: arity must be a positive integer")
        require(isinstance(tuples_raw, list), f"relation {rname!r}: tuples must be a list")
        tset: set[tuple[int, ...]] = set()
        for tup in tuples_raw:
            require(
                isinstance(tup, list) and len(tup) == arity,
                f"relation {rname!r}: each tuple must have length {arity}",
            )
            tset.add(
                tuple(
                    resolve_element(x, elements, idx_of, f"relation {rname!r} tuple", allow_int_index=True)
                    for x in tup
                )
            )
        relations.append({"name": rname, "arity": arity, "tuples": tset})

    # Parse operations.
    operations = parse_operations(data.get("operations", []), elements, idx_of, allow_int_index=True)

    # Compute exact automorphism-invariant vertex colors (with iterative 1-WL refinement).
    def init_color(x: int) -> tuple[Any, ...]:
        sig: list[Any] = []
        for op in operations:
            a = op["arity"]
            t = op["table"]
            if a == 0:
                sig.append(t[0] == x)
            else:
                diag = eval_op(t, n, (x,) * a) == x
                pre_count = sum(1 for val in t if val == x)
                sig.append((diag, pre_count))
                if a == 1:
                    # Orbit/cycle period signature under unary op.
                    cur = x
                    seen_step: dict[int, int] = {}
                    step = 0
                    while cur not in seen_step:
                        seen_step[cur] = step
                        cur = t[cur]
                        step += 1
                    tail = seen_step[cur]
                    cycle = step - tail
                    sig.append((tail, cycle))
        for rel in relations:
            a = rel["arity"]
            ts = rel["tuples"]
            diag = ((x,) * a) in ts
            pos_counts = tuple(sum(1 for tup in ts if tup[p] == x) for p in range(a))
            sig.append((diag, pos_counts))
        return tuple(sig)

    raw_colors = [init_color(x) for x in range(n)]

    def compress(cols: list[Any]) -> list[int]:
        mapping: dict[Any, int] = {}
        out: list[int] = []
        for c in cols:
            if c not in mapping:
                mapping[c] = len(mapping)
            out.append(mapping[c])
        return out

    colors = compress(raw_colors)
    while True:
        refined = []
        for x in range(n):
            parts_sig: list[Any] = [colors[x]]
            for op in operations:
                a = op["arity"]
                t = op["table"]
                if a == 1:
                    parts_sig.append(colors[t[x]])
                elif a == 2:
                    row_ms = tuple(sorted((colors[y], colors[t[x * n + y]], colors[t[y * n + x]]) for y in range(n)))
                    parts_sig.append(row_ms)
            for rel in relations:
                if rel["arity"] == 2:
                    ts = rel["tuples"]
                    out_ms = tuple(sorted(colors[y] for y in range(n) if (x, y) in ts))
                    in_ms = tuple(sorted(colors[y] for y in range(n) if (y, x) in ts))
                    parts_sig.append((out_ms, in_ms))
            refined.append(tuple(parts_sig))
        next_colors = compress(refined)
        if len(set(next_colors)) == len(set(colors)):
            break
        colors = next_colors

    color_classes: dict[int, list[int]] = {}
    for x, c in enumerate(colors):
        color_classes.setdefault(c, []).append(x)

    # Pre-index binary/unary checks for fast incremental pruning.
    nullary_ops = [op["table"][0] for op in operations if op["arity"] == 0]
    unary_ops = [op["table"] for op in operations if op["arity"] == 1]
    binary_ops = [op["table"] for op in operations if op["arity"] == 2]
    higher_ops = [op for op in operations if op["arity"] >= 3]
    binary_rels = [rel["tuples"] for rel in relations if rel["arity"] == 2]
    unary_rels = [rel["tuples"] for rel in relations if rel["arity"] == 1]
    higher_rels = [rel for rel in relations if rel["arity"] >= 3]

    # Order variables by smallest color class first.
    order = sorted(range(n), key=lambda x: (len(color_classes[colors[x]]), x))

    def check_full(perm: list[int]) -> bool:
        for c in nullary_ops:
            if perm[c] != c:
                return False
        for t in unary_ops:
            for x in range(n):
                if perm[t[x]] != t[perm[x]]:
                    return False
        for t in binary_ops:
            for x in range(n):
                px = perm[x]
                row_x = x * n
                row_px = px * n
                for y in range(n):
                    if perm[t[row_x + y]] != t[row_px + perm[y]]:
                        return False
        for op in higher_ops:
            a = op["arity"]
            t = op["table"]
            for args in product(range(n), repeat=a):
                mapped = tuple(perm[x] for x in args)
                if perm[eval_op(t, n, args)] != eval_op(t, n, mapped):
                    return False
        for ts in unary_rels:
            for x in range(n):
                if ((x,) in ts) != ((perm[x],) in ts):
                    return False
        for ts in binary_rels:
            for x in range(n):
                px = perm[x]
                for y in range(n):
                    if ((x, y) in ts) != ((px, perm[y]) in ts):
                        return False
        for rel in higher_rels:
            ts = rel["tuples"]
            for tup in ts:
                if tuple(perm[x] for x in tup) not in ts:
                    return False
        return True

    automorphisms: list[tuple[int, ...]] = []
    mapping: list[int] = [-1] * n
    used = [False] * n
    assigned: list[int] = []

    def assign_and_propagate(u: int, v: int, trail: list[int]) -> bool:
        queue: deque[tuple[int, int]] = deque([(u, v)])
        while queue:
            a, b = queue.popleft()
            if mapping[a] != -1:
                if mapping[a] != b:
                    return False
                continue
            if used[b] or colors[a] != colors[b]:
                return False
            # Incremental check against unary relations.
            for ts in unary_rels:
                if ((a,) in ts) != ((b,) in ts):
                    return False
            # Check binary relations against self and all already-assigned vertices.
            for ts in binary_rels:
                if ((a, a) in ts) != ((b, b) in ts):
                    return False
                for w in assigned:
                    pw = mapping[w]
                    if ((a, w) in ts) != ((b, pw) in ts):
                        return False
                    if ((w, a) in ts) != ((pw, b) in ts):
                        return False
            # Assign a -> b.
            mapping[a] = b
            used[b] = True
            assigned.append(a)
            trail.append(a)
            # Propagate unary operations.
            for t in unary_ops:
                queue.append((t[a], t[b]))
            # Propagate binary operations with all already-assigned vertices.
            for t in binary_ops:
                queue.append((t[a * n + a], t[b * n + b]))
                for w in assigned:
                    if w == a:
                        continue
                    pw = mapping[w]
                    queue.append((t[a * n + w], t[b * n + pw]))
                    queue.append((t[w * n + a], t[pw * n + b]))
        return True

    def undo(trail: list[int]) -> None:
        for a in reversed(trail):
            used[mapping[a]] = False
            mapping[a] = -1
            popped = assigned.pop()
            assert popped == a

    # Seed nullary constants before search.
    init_trail: list[int] = []
    init_ok = True
    for c in nullary_ops:
        if not assign_and_propagate(c, c, init_trail):
            init_ok = False
            break

    def backtrack() -> None:
        # Find next unassigned vertex in variable order.
        nxt = -1
        for x in order:
            if mapping[x] == -1:
                nxt = x
                break
        if nxt == -1:
            if check_full(mapping):
                automorphisms.append(tuple(mapping))
            return
        for cand in color_classes[colors[nxt]]:
            if used[cand]:
                continue
            trail: list[int] = []
            if assign_and_propagate(nxt, cand, trail):
                backtrack()
            undo(trail)

    if init_ok:
        backtrack()
    undo(init_trail)
    automorphisms.sort()
    assert tuple(range(n)) in automorphisms, "internal error: identity missing from automorphism group"

    # Element orbits.
    visited_el = [False] * n
    element_orbits_idx: list[list[int]] = []
    for x in range(n):
        if not visited_el[x]:
            orb = sorted({f[x] for f in automorphisms})
            for y in orb:
                visited_el[y] = True
            element_orbits_idx.append(orb)
    element_orbits = [[elements[x] for x in orb] for orb in element_orbits_idx]
    fixed_elements = [elements[orb[0]] for orb in element_orbits_idx if len(orb) == 1]

    # Ordered pair orbits.
    visited_pair: set[tuple[int, int]] = set()
    ordered_pair_orbits: list[list[list[Any]]] = []
    for x in range(n):
        for y in range(n):
            if (x, y) not in visited_pair:
                orb = sorted({(f[x], f[y]) for f in automorphisms})
                visited_pair.update(orb)
                ordered_pair_orbits.append([[elements[a], elements[b]] for a, b in orb])

    # Unordered distinct pair orbits.
    visited_upair: set[tuple[int, int]] = set()
    unordered_pair_orbits: list[list[list[Any]]] = []
    for x in range(n):
        for y in range(x + 1, n):
            if (x, y) not in visited_upair:
                orb = sorted({(min(f[x], f[y]), max(f[x], f[y])) for f in automorphisms})
                visited_upair.update(orb)
                unordered_pair_orbits.append([[elements[a], elements[b]] for a, b in orb])

    def fmt_aut(f: tuple[int, ...]) -> dict[str, Any]:
        return {str(elements[i]): elements[f[i]] for i in range(n)}

    result: dict[str, Any] = {
        "command": "symmetries",
        "elements": elements,
        "automorphism_count": len(automorphisms),
        "automorphisms": [fmt_aut(f) for f in automorphisms],
        "element_orbits": element_orbits,
        "fixed_elements": fixed_elements,
        "ordered_pair_orbits": ordered_pair_orbits,
        "unordered_pair_orbits": unordered_pair_orbits,
        "invariant_subset_count": 1 << len(element_orbits_idx),
    }

    if len(element_orbits_idx) <= 10:
        inv_subsets = []
        for mask in range(1 << len(element_orbits_idx)):
            sub_idx: list[int] = []
            for bit, orb in enumerate(element_orbits_idx):
                if (mask >> bit) & 1:
                    sub_idx.extend(orb)
            sub_idx.sort()
            inv_subsets.append([elements[i] for i in sub_idx])
        result["invariant_subsets"] = inv_subsets

    # Optional subset invariance checks.
    if "subsets" in data:
        subs_raw = data["subsets"]
        require(isinstance(subs_raw, list), "subsets must be a JSON list of element lists")
        checks = []
        for sub in subs_raw:
            require(isinstance(sub, list), "each subset must be a JSON list")
            s_idx = sorted({resolve_element(x, elements, idx_of, "subset element", allow_int_index=True) for x in sub})
            s_set = set(s_idx)
            breaker = None
            for f in automorphisms:
                img = {f[x] for x in s_set}
                if img != s_set:
                    breaker = (f, sorted(img))
                    break
            entry: dict[str, Any] = {
                "subset": [elements[i] for i in s_idx],
                "invariant": breaker is None,
            }
            if breaker is not None:
                entry["breaking_automorphism"] = fmt_aut(breaker[0])
                entry["image"] = [elements[i] for i in breaker[1]]
            checks.append(entry)
        result["subset_checks"] = checks

    # Optional partition invariance checks.
    if "partitions" in data:
        parts_raw = data["partitions"]
        require(isinstance(parts_raw, list), "partitions must be a JSON list")
        p_checks = []
        for p_idx, part in enumerate(parts_raw):
            require(isinstance(part, list) and len(part) > 0, f"partition {p_idx} must be a nonempty list of blocks")
            seen_p: set[int] = set()
            blocks: list[frozenset[int]] = []
            for blk in part:
                require(isinstance(blk, list) and len(blk) > 0, f"partition {p_idx} block must be nonempty")
                bset = frozenset(
                    resolve_element(x, elements, idx_of, f"partition {p_idx}", allow_int_index=True)
                    for x in blk
                )
                require(not (seen_p & bset), f"partition {p_idx} has overlapping blocks")
                seen_p.update(bset)
                blocks.append(bset)
            require(len(seen_p) == n, f"partition {p_idx} must cover all elements")
            block_set = set(blocks)
            blockwise_breaker = None
            setwise_breaker = None
            for f in automorphisms:
                img_blocks = [frozenset(f[x] for x in b) for b in blocks]
                if blockwise_breaker is None and any(ib != b for ib, b in zip(img_blocks, blocks)):
                    blockwise_breaker = f
                if setwise_breaker is None and set(img_blocks) != block_set:
                    setwise_breaker = f
            entry = {
                "partition": [[elements[i] for i in sorted(b)] for b in blocks],
                "blockwise_invariant": blockwise_breaker is None,
                "partition_invariant": setwise_breaker is None,
            }
            if blockwise_breaker is not None:
                entry["blockwise_breaking_automorphism"] = fmt_aut(blockwise_breaker)
            if setwise_breaker is not None:
                entry["partition_breaking_automorphism"] = fmt_aut(setwise_breaker)
            p_checks.append(entry)
        result["partition_checks"] = p_checks

    # Optional pair checks.
    if "pairs" in data:
        pairs_raw = data["pairs"]
        require(isinstance(pairs_raw, list), "pairs must be a JSON list of [a, b] pairs")
        pair_checks = []
        for pair in pairs_raw:
            require(isinstance(pair, list) and len(pair) == 2, "each pair must be [a, b]")
            a = resolve_element(pair[0], elements, idx_of, "pair", allow_int_index=True)
            b = resolve_element(pair[1], elements, idx_of, "pair", allow_int_index=True)
            ord_orb = sorted({(f[a], f[b]) for f in automorphisms})
            unord_orb = sorted({(min(f[a], f[b]), max(f[a], f[b])) for f in automorphisms})
            pair_checks.append({
                "pair": [elements[a], elements[b]],
                "ordered_invariant": len(ord_orb) == 1,
                "unordered_invariant": len(unord_orb) == 1,
                "ordered_orbit": [[elements[x], elements[y]] for x, y in ord_orb],
            })
        result["pair_checks"] = pair_checks

    return result


# ---------------------------------------------------------------------------
# Self-test suite covering documented examples & TestDomains.md trials
# ---------------------------------------------------------------------------

def ring_data(modulus: int, visible_partition: list[list[int]]) -> dict[str, Any]:
    states = list(range(modulus))
    add = [(a + b) % modulus for a in states for b in states]
    mul = [(a * b) % modulus for a in states for b in states]
    return {
        "states": states,
        "operations": [
            {"name": "add", "arity": 2, "table": add},
            {"name": "mul", "arity": 2, "table": mul},
        ],
        "visible_partition": visible_partition,
    }


def run_self_test() -> dict[str, Any]:
    cases: list[dict[str, Any]] = []

    def check(name: str, fn) -> None:
        try:
            fn()
        except AssertionError as exc:
            raise AssertionError(f"self-test {name!r} failed: {exc}") from exc
        cases.append({"name": name, "passed": True})

    # --- edit-cuts tests ---
    def test_edit_cuts_path4():
        res = solve_edit_cuts({
            "states": ["A", "B", "C", "D"],
            "edges": [["A", "B"], ["B", "C"], ["C", "D"]],
        })
        assert res["is_partial_cube"] is True
        assert res["dimension"] == 3
        assert res["bitstrings"] == {"A": "000", "B": "100", "C": "110", "D": "111"}

    def test_edit_cuts_square():
        res = solve_edit_cuts({
            "states": ["A", "B", "C", "D"],
            "edges": [["A", "B"], ["B", "C"], ["C", "D"], ["D", "A"]],
        })
        assert res["is_partial_cube"] is True
        assert res["dimension"] == 2
        assert len(set(res["bitstrings"].values())) == 4
        assert res["bitstrings"]["A"] == "00"
        assert res["bitstrings"]["C"] == "11"

    def test_edit_cuts_square_diagonal_tie():
        res = solve_edit_cuts({
            "states": ["A", "B", "C", "D"],
            "edges": [["A", "B"], ["B", "C"], ["C", "D"], ["D", "A"], ["A", "C"]],
        })
        assert res["is_partial_cube"] is False
        assert res["obstruction"]["kind"] == "equidistant_tie"
        assert res["obstruction"]["distance"] == 1

    def test_edit_cuts_k23_distance_mismatch():
        res = solve_edit_cuts({
            "states": ["L0", "L1", "R0", "R1", "R2"],
            "edges": [
                ["L0", "R0"], ["L0", "R1"], ["L0", "R2"],
                ["L1", "R0"], ["L1", "R1"], ["L1", "R2"],
            ],
        })
        assert res["is_partial_cube"] is False
        obs = res["obstruction"]
        assert obs["kind"] == "distance_mismatch"
        assert obs["graph_distance"] == 1
        assert obs["hamming_distance"] == 3
        assert len(obs["separating_cuts"]) == 3

    def test_edit_cuts_disconnected():
        res = solve_edit_cuts({
            "states": ["A", "B", "C"],
            "edges": [["A", "B"]],
        })
        assert res["connected"] is False
        assert res["is_partial_cube"] is True
        assert res["component_count"] == 2
        assert res["components"][0]["dimension"] == 1
        assert res["components"][1]["dimension"] == 0

    # --- independent-cuts tests ---
    def test_independent_cuts_even_parity():
        res = solve_independent_cuts({
            "parts": ["x", "y", "z"],
            "rows": [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]],
        })
        assert res["decomposable"] is False
        assert res["finest_independent_partition"] == [["x", "y", "z"]]
        assert res["legal_cuts_count"] == 2

    def test_independent_cuts_z2_x_z3_and_moves():
        rows = [[a, b] for a in range(2) for b in range(3)]
        res = solve_independent_cuts({
            "parts": ["mod2", "mod3"],
            "rows": rows,
            "moves": [
                {"name": "inc_mod2", "transitions": [[[a, b], [(a + 1) % 2, b]] for a, b in rows]},
                {"name": "inc_both", "transitions": [[[a, b], [(a + 1) % 2, (b + 1) % 3]] for a, b in rows]},
            ],
        })
        assert res["decomposable"] is True
        assert res["finest_independent_partition"] == [["mod2"], ["mod3"]]
        assert res["legal_cuts_count"] == 4
        assert res["moves"][0]["local_to_blocks"] == [["mod2"]]
        assert res["moves"][0]["minimal_local_cut"] == ["mod2"]
        assert res["moves"][1]["local_to_some_finest_block"] is False
        assert res["moves"][1]["minimal_local_cut"] == ["mod2", "mod3"]
        assert res["move_compatible_partition"] == [["mod2", "mod3"]]

    # --- congruence tests ---
    def test_congruence_4stage_advance():
        res = solve_congruence({
            "states": [0, 1, 2, 3],
            "operations": [{"name": "advance", "arity": 1, "table": [1, 2, 3, 3]}],
            "visible_partition": [[0, 1, 2], [3]],
        })
        assert res["is_initial_congruence"] is False
        assert res["is_discrete"] is True
        assert res["rounds"] == 2
        assert res["final_partition"] == [[0], [1], [2], [3]]
        assert len(res["splits"]) == 2
        assert res["splits"][0]["sub_blocks"] == [[0, 1], [2]]
        assert res["splits"][1]["sub_blocks"] == [[0], [1]]

    def test_congruence_z4_vs_z6():
        # In Z/4 (local ring), non-units {0,2} form the maximal ideal -> units vs non-units IS a congruence.
        z4_units = solve_congruence(ring_data(4, [[0, 2], [1, 3]]))
        assert z4_units["is_initial_congruence"] is True
        assert z4_units["final_partition"] == [[0, 2], [1, 3]]
        # In Z/6 (CRT split), non-units {0,2,3,4} are NOT an ideal -> refines to all 6 singletons.
        z6_units = solve_congruence(ring_data(6, [[0, 2, 3, 4], [1, 5]]))
        assert z6_units["is_initial_congruence"] is False
        assert z6_units["is_discrete"] is True
        # Meanwhile mod-2 and mod-3 partitions ARE congruences of Z/6!
        z6_mod2 = solve_congruence(ring_data(6, [[0, 2, 4], [1, 3, 5]]))
        assert z6_mod2["is_initial_congruence"] is True
        z6_mod3 = solve_congruence(ring_data(6, [[0, 3], [1, 4], [2, 5]]))
        assert z6_mod3["is_initial_congruence"] is True

    # --- concepts tests ---
    def test_concepts_abc_pq():
        res = solve_concepts({
            "objects": ["a", "b", "c"],
            "attributes": ["p", "q"],
            "incidence": [["a", "p"], ["b", "p"], ["b", "q"], ["c", "q"]],
        })
        assert res["concept_count"] == 4
        extents = [c["extent"] for c in res["concepts"]]
        assert extents == [["b"], ["a", "b"], ["b", "c"], ["a", "b", "c"]]
        assert res["object_concepts"]["b"] == 0
        assert len(res["covers"]) == 4

    def test_concepts_sierpinski_topology():
        res = solve_concepts({
            "objects": ["0", "1"],
            "attributes": ["empty", "{1}", "{0,1}"],
            "incidence": [["1", "{1}"], ["0", "{0,1}"], ["1", "{0,1}"]],
        })
        assert res["concept_count"] == 3
        c0 = res["object_concepts"]["0"]
        c1 = res["object_concepts"]["1"]
        # Specialization order: every open set containing 0 contains 1, so extent(gamma(1)) ⊂ extent(gamma(0)).
        assert [c1, c0] in res["covers"]

    def test_concepts_4pt_finite_circle():
        # 4-point non-Hausdorff circle S^1_4: closed points a,b; open points c,d.
        opens = {
            "empty": [],
            "{c}": ["c"],
            "{d}": ["d"],
            "{c,d}": ["c", "d"],
            "{a,c,d}": ["a", "c", "d"],
            "{b,c,d}": ["b", "c", "d"],
            "all": ["a", "b", "c", "d"],
        }
        inc = [[p, name] for name, pts in opens.items() for p in pts]
        res = solve_concepts({
            "objects": ["a", "b", "c", "d"],
            "attributes": list(opens.keys()),
            "incidence": inc,
        })
        assert res["concept_count"] == 7
        oc = res["object_concepts"]
        # Verify the 4-element crown specialization order among object concepts: c,d < a,b.
        ext = {c["id"]: set(c["extent"]) for c in res["concepts"]}
        for low in ("c", "d"):
            for high in ("a", "b"):
                assert ext[oc[low]] < ext[oc[high]]
        assert not (ext[oc["a"]] <= ext[oc["b"]]) and not (ext[oc["b"]] <= ext[oc["a"]])
        assert not (ext[oc["c"]] <= ext[oc["d"]]) and not (ext[oc["d"]] <= ext[oc["c"]])

    # --- petri-regions tests ---
    def test_petri_diamond():
        res = solve_petri_regions({
            "states": ["00", "a", "b", "ab"],
            "initial": "00",
            "transitions": [
                ["00", "a", "a"],
                ["00", "b", "b"],
                ["a", "b", "ab"],
                ["b", "a", "ab"],
            ],
        })
        assert res["synthesizable"] is True
        assert res["minimum_places"] == 2
        assert res["verified_isomorphic"] is True

    def test_petri_nondeterministic_failure():
        res = solve_petri_regions({
            "states": ["s0", "s1", "s2"],
            "initial": "s0",
            "transitions": [["s0", "a", "s1"], ["s0", "a", "s2"]],
        })
        assert res["synthesizable"] is False
        assert res["obstruction"]["kind"] == "state_separation_failure"
        assert res["obstruction"]["states"] == ["s1", "s2"]

    def test_petri_3cycle_failure():
        res = solve_petri_regions({
            "states": ["0", "1", "2"],
            "initial": "0",
            "transitions": [["0", "a", "1"], ["1", "a", "2"], ["2", "a", "0"]],
        })
        assert res["synthesizable"] is False
        assert res["regions_count"] == 0
        assert res["obstruction"]["kind"] == "state_separation_failure"

    def test_petri_event_separation_failure():
        # Diamond missing edge (s2, a, s3): states separate cleanly, but no region blocks 'a' at s2.
        res = solve_petri_regions({
            "states": ["s0", "s1", "s2", "s3"],
            "initial": "s0",
            "transitions": [["s0", "a", "s1"], ["s0", "b", "s2"], ["s1", "b", "s3"]],
        })
        assert res["synthesizable"] is False
        assert res["state_separation_failures"] == []
        assert res["obstruction"] == {"kind": "event_separation_failure", "state": "s2", "event": "a"}

    # --- symmetries tests ---
    def test_symmetries_k3_vs_directed_c3():
        k3 = solve_symmetries({
            "elements": ["0", "1", "2"],
            "relations": [{
                "name": "edge",
                "arity": 2,
                "tuples": [["0", "1"], ["1", "0"], ["1", "2"], ["2", "1"], ["2", "0"], ["0", "2"]],
            }],
            "subsets": [["0"], ["0", "1", "2"]],
        })
        assert k3["automorphism_count"] == 6
        assert len(k3["element_orbits"]) == 1
        assert len(k3["ordered_pair_orbits"]) == 2
        assert k3["subset_checks"][0]["invariant"] is False
        assert k3["subset_checks"][1]["invariant"] is True

        c3 = solve_symmetries({
            "elements": ["0", "1", "2"],
            "relations": [{
                "name": "arc",
                "arity": 2,
                "tuples": [["0", "1"], ["1", "2"], ["2", "0"]],
            }],
            "pairs": [["0", "1"]],
        })
        assert c3["automorphism_count"] == 3
        assert len(c3["element_orbits"]) == 1
        assert len(c3["ordered_pair_orbits"]) == 3
        assert c3["pair_checks"][0]["ordered_invariant"] is False

    def test_symmetries_z4_vs_z6():
        # Full rings (add, mul) have trivial automorphism group (1 fixes everything).
        z4_ring = solve_symmetries(ring_data(4, [[0, 2], [1, 3]]))
        z6_ring = solve_symmetries(ring_data(6, [[0, 2, 3, 4], [1, 5]]))
        assert z4_ring["automorphism_count"] == 1
        assert z6_ring["automorphism_count"] == 1
        # Additive groups (Z/4, +) and (Z/6, +) both have inversion x -> -x.
        z4_add = solve_symmetries({
            "elements": [0, 1, 2, 3],
            "operations": [{"name": "add", "arity": 2, "table": [(a + b) % 4 for a in range(4) for b in range(4)]}],
            "subsets": [[0, 2], [0, 1]],
        })
        assert z4_add["automorphism_count"] == 2
        assert z4_add["element_orbits"] == [[0], [1, 3], [2]]
        assert z4_add["subset_checks"][0]["invariant"] is True
        assert z4_add["subset_checks"][1]["invariant"] is False

        z6_add = solve_symmetries({
            "elements": [0, 1, 2, 3, 4, 5],
            "operations": [{"name": "add", "arity": 2, "table": [(a + b) % 6 for a in range(6) for b in range(6)]}],
            "subsets": [[0, 2, 4], [0, 3], [1, 2]],
        })
        assert z6_add["automorphism_count"] == 2
        assert z6_add["element_orbits"] == [[0], [1, 5], [2, 4], [3]]
        assert z6_add["subset_checks"][0]["invariant"] is True
        assert z6_add["subset_checks"][1]["invariant"] is True
        assert z6_add["subset_checks"][2]["invariant"] is False

    # --- malformed input validation tests ---
    def test_malformed_inputs_rejected():
        for fn, bad in [
            (solve_edit_cuts, {"states": ["A"], "edges": [["A", "A"]]}),
            (solve_independent_cuts, {"parts": ["x"], "rows": []}),
            (solve_congruence, {"states": [0, 1], "operations": [], "visible_partition": [[0]]}),
            (solve_concepts, {"objects": ["a"], "attributes": ["p"], "incidence": [], "matrix": [[0]]}),
            (solve_petri_regions, {"states": ["0", "1"], "initial": "0", "transitions": []}),
            (solve_symmetries, {"elements": []}),
        ]:
            raised = False
            try:
                fn(bad)
            except InputError:
                raised = True
            assert raised, f"expected InputError for {bad!r}"

    check("edit_cuts_path4", test_edit_cuts_path4)
    check("edit_cuts_square", test_edit_cuts_square)
    check("edit_cuts_square_diagonal_tie", test_edit_cuts_square_diagonal_tie)
    check("edit_cuts_k23_distance_mismatch", test_edit_cuts_k23_distance_mismatch)
    check("edit_cuts_disconnected", test_edit_cuts_disconnected)
    check("independent_cuts_even_parity", test_independent_cuts_even_parity)
    check("independent_cuts_z2_x_z3_and_moves", test_independent_cuts_z2_x_z3_and_moves)
    check("congruence_4stage_advance", test_congruence_4stage_advance)
    check("congruence_z4_vs_z6", test_congruence_z4_vs_z6)
    check("concepts_abc_pq", test_concepts_abc_pq)
    check("concepts_sierpinski_topology", test_concepts_sierpinski_topology)
    check("concepts_4pt_finite_circle", test_concepts_4pt_finite_circle)
    check("petri_diamond", test_petri_diamond)
    check("petri_nondeterministic_failure", test_petri_nondeterministic_failure)
    check("petri_3cycle_failure", test_petri_3cycle_failure)
    check("petri_event_separation_failure", test_petri_event_separation_failure)
    check("symmetries_k3_vs_directed_c3", test_symmetries_k3_vs_directed_c3)
    check("symmetries_z4_vs_z6", test_symmetries_z4_vs_z6)
    check("malformed_inputs_rejected", test_malformed_inputs_rejected)

    return {
        "command": "self-test",
        "ok": True,
        "tests_run": len(cases),
        "cases": cases,
    }


COMMANDS = {
    "edit-cuts": solve_edit_cuts,
    "independent-cuts": solve_independent_cuts,
    "congruence": solve_congruence,
    "concepts": solve_concepts,
    "petri-regions": solve_petri_regions,
    "symmetries": solve_symmetries,
}


def read_json_input(path_str: str) -> Any:
    try:
        raw = sys.stdin.read() if path_str == "-" else Path(path_str).read_text(encoding="utf-8")
    except OSError as exc:
        raise InputError(f"cannot read input {path_str!r}: {exc}") from exc
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InputError(f"invalid JSON input: {exc}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="structure_discovery.py",
        description="Run finite structural discovery constructions and output JSON.",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="run the built-in verification suite",
    )
    sub = parser.add_subparsers(dest="command")
    for cmd_name in COMMANDS:
        sp = sub.add_parser(cmd_name)
        sp.add_argument("input", help="path to JSON input file, or '-' for stdin")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2

    try:
        if args.self_test:
            require(args.command is None, "--self-test cannot be combined with a subcommand")
            result = run_self_test()
        else:
            require(args.command in COMMANDS, "specify a subcommand or --self-test")
            data = read_json_input(args.input)
            result = COMMANDS[args.command](data)
        print(json.dumps(result, indent=2))
        return 0
    except InputError as exc:
        print(json.dumps({"status": "error", "error": str(exc)}), file=sys.stderr)
        return 2
    except AssertionError as exc:
        print(json.dumps({"status": "failure", "error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
