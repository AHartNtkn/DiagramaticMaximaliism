#!/usr/bin/env python3
"""Generate independently checked warm bitmap/run-code and symbolic baselines.

Every right observation used by a warm reader is first earned by the unchanged
legacy Reader on an empty-left scene.  Fresh left rows and addressed membership
edits retain only right evidence.  Audit sources and edit locations are never
arguments to a reader.  The public legacy matrix and its indexes remain charged.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path

from independent_check import check_scenes
from layouts import Reader, ProbeDevice, compile_relation, flip, load
from symbolic import bitset_join, endpoint_join, endpoints, known_partner_table, pack


class WarmBitmapReader(Reader):
    """Observation-only candidate scan; complete cached right evidence is required.

    The candidate list is rebuilt once per reader instance and retained across
    that instance's subsequent questions.  Cross-replacement list reuse is not
    claimed: its construction work is included in every warm find below.
    """

    def __init__(self, convention, probe, cache=None):
        if convention["mode"] != "bitmap":
            raise ValueError("WarmBitmapReader requires the bitmap convention")
        super().__init__(convention, probe, cache)
        self.candidates = None
        self.derived_index_bits = 0
        self.work.update({
            "candidate_build_public_neighbor_reads": 0,
            "candidate_build_cached_bit_reads": 0,
            "candidate_records_written": 0,
            "candidate_left_positions_tested": 0,
            "candidate_index_bits_created": 0,
        })

    def _prepare_candidates(self):
        n = self.c["n"]
        if any(i not in self.cache["right"] for i in range(n)):
            raise ValueError("warm bitmap search requires a fully observed right bitmap")
        right = [self.cache["right"][i] for i in range(n)]
        self.work["candidate_build_cached_bit_reads"] += n
        candidates = []
        for a, neighbors in enumerate(self.c["neighbors"], 1):
            for b in neighbors:
                self.work["candidate_build_public_neighbor_reads"] += 1
                self.work["candidate_build_cached_bit_reads"] += 1
                if right[b - 1]:
                    candidates.append((a, b))
                    self.work["candidate_records_written"] += 1
                    break
        self.candidates = candidates
        # The list stores one left name and one source-bound right selector per
        # candidate, plus its length.  Its source-dependent storage is additional
        # to the complete acquired right observation cache.
        self.derived_index_bits = (2 * len(candidates) + 1) * max(1, n.bit_length())
        self.work["candidate_index_bits_created"] += self.derived_index_bits

    def find(self):
        if self.candidates is None:
            self._prepare_candidates()
        for a, b in self.candidates:
            self.work["candidate_left_positions_tested"] += 1
            if self.bit("left", a - 1):
                if not self.bit("right", b - 1):
                    raise AssertionError("candidate selector contradicts acquired evidence")
                return {"kind": "witness", "pair": [a, b]}
        return {"kind": "negative"}


def _matrix(n):
    return [[int(b == a or b == a + 1) for b in range(n)] for a in range(n)]


def _row(n, names):
    selected = set(names)
    return [int(a in selected) for a in range(1, n + 1)]


def _answer(relation, left, right):
    for a, chosen_left in enumerate(left, 1):
        if chosen_left:
            for b, chosen_right in enumerate(right, 1):
                if chosen_right and relation[a - 1][b - 1]:
                    return {"kind": "witness", "pair": [a, b]}
    return {"kind": "negative"}


def _check_answer(result, relation, left, right):
    if result["kind"] == "negative":
        if _answer(relation, left, right)["kind"] != "negative":
            raise AssertionError("baseline omitted a witness")
    else:
        a, b = result["pair"]
        if not (left[a - 1] and right[b - 1] and relation[a - 1][b - 1]):
            raise AssertionError("baseline returned an invalid named witness")


def _public_resources(c):
    return {
        "public_relation_bits": c["public_relation_bits"],
        "public_index_bits": c["public_index_bits"],
        "public_packed_bits_reported_by_legacy_compiler":
            c["public_relation_bits"] + c["public_index_bits"],
        "public_convention_json_bytes": len(json.dumps(c, separators=(",", ":")).encode()),
        "preprocess_entries_read": c["preprocess_entries_read"],
        "retains_full_explicit_relation": True,
        "retains_neighbor_and_incoming_indexes": True,
    }


def _scene(name, c, left_row, right_row, *, prior=None, left=None, right=None,
           question_pair=None, event=None):
    left = load(c, "left", left_row) if left is None else left
    right = load(c, "right", right_row) if right is None else right
    cache = {"left": {}, "right": {}}
    if prior is not None:
        cache["right"] = deepcopy(prior["operations"][-1]["evidence_after"]["right"])
    reader_type = WarmBitmapReader if prior is not None and c["mode"] == "bitmap" else Reader
    reader = reader_type(c, ProbeDevice(c, left, right), cache)
    operations = [reader.operation("locate", "find")]
    if question_pair is None:
        result = operations[0]["result"]
        question_pair = result["pair"] if result["kind"] == "witness" else [1, 1]
    operations.append(reader.operation("verify_named_pair", "verify", question_pair))
    _check_answer(operations[0]["result"], c["relation"], left_row, right_row)
    scene = {
        "name": name, "convention": c, "left": left, "right": right,
        "sources": {"left": list(left_row), "right": list(right_row)},
        "operations": operations, "input_run_bound": 1,
        "baseline_event": event or {"kind": "fresh_pair", "new_raw_source_bits": 2 * c["n"]},
    }
    if prior is not None:
        scene["reuse_from"] = {"scene": prior["name"], "operation": len(prior["operations"]) - 1}
        scene["reused_side"] = "right"
    if isinstance(reader, WarmBitmapReader):
        scene["derived_candidate_count"] = len(reader.candidates)
        scene["derived_candidate_index_bits"] = reader.derived_index_bits
        scene["candidate_derivation_transient_right_bits"] = c["n"]
        scene["candidate_index_rebuilt_for_this_reader"] = True
    return scene


def _resources(scene, partner_kind, case):
    c = scene["convention"]
    first = scene["operations"][0]
    address_bits = max(1, (c["data_cells"] - 1).bit_length())
    cache_records = sum(len(values) for values in first["evidence_after"].values())
    return {
        "scene": scene["name"], "n": c["n"], "mode": c["mode"],
        "partner_kind": partner_kind, "case": case, "input_run_bound": 1,
        "data_cells": c["data_cells"], "footprint": c["footprint"],
        "header_bits": c["header_bits"],
        "occupied_left_grid": scene["left"]["metrics"]["occupied_grid"],
        "occupied_right_grid": scene["right"]["metrics"]["occupied_grid"],
        "find_new_probes": first["new_probes"],
        "named_verify_new_probes": scene["operations"][1]["new_probes"],
        "result": first["result"], "find_work": first["work"],
        "fully_acquired_right_value_bits": c["data_cells"],
        "derived_candidate_count": scene.get("derived_candidate_count"),
        "derived_candidate_index_bits": scene.get("derived_candidate_index_bits", 0),
        "candidate_derivation_transient_right_bits": scene.get("candidate_derivation_transient_right_bits", 0),
        "earned_cache_records_after_find": cache_records,
        "cache_address_and_value_bits_after_find": cache_records * (address_bits + 1),
        "fixed_validity_and_value_cache_capacity_bits": 4 * c["data_cells"],
        "operation_cache_records_copied": [
            sum(len(op[key][side]) for key in ("cache_before", "evidence_after")
                for side in ("left", "right")) for op in scene["operations"]],
        "reader_grid_snapshot_bits": 2 * c["footprint"],
        "layer_payload_mirror_bits": 2 * c["data_cells"],
        "layer_grid_bits": 2 * c["footprint"],
        "audit_source_bits": 2 * c["n"],
        "event": scene["baseline_event"],
        "new_left_raw_load_metrics": (scene["left"]["metrics"]
                                      if scene["baseline_event"]["kind"] != "membership_flip" else None),
        "scene_json_bytes": len((json.dumps(scene, separators=(",", ":")) + "\n").encode()),
        **_public_resources(c),
    }


def _cases(n, partner_kind):
    middle, b = n // 2, n // 2 + 1
    right = _row(n, [b] if partner_kind == "singleton" else range(b, n + 1))
    second = b if partner_kind == "singleton" else n
    return right, [
        ("fresh_empty", [0] * n),
        ("fresh_offdiagonal_singleton", _row(n, [middle])),
        ("fresh_second_unique_pair", _row(n, [second])),
        ("long_disjoint_positive", _row(n, range(1, middle + 1))),
        ("long_disjoint_negative", _row(n, range(1, middle))),
    ]


def _classify_catalogue(row, catalogue):
    comparisons = 0
    for index, candidate in enumerate(catalogue):
        matches = True
        for a, b in zip(row, candidate):
            comparisons += 1
            if a != b:
                matches = False
                break
        if matches:
            return index, comparisons
    return None, comparisons


def _symbolic_report(n, relation, right, cases, partner_kind):
    packed_right = pack(right)
    endpoint_right = endpoints(right)
    queries = []
    for case, left in cases:
        packed_left = pack(left)
        endpoint_left = endpoints(left)
        bit_result = bitset_join(packed_left, packed_right, successor=True)
        endpoint_result = endpoint_join(endpoint_left, endpoint_right, successor=True)
        _check_answer(bit_result, relation, left, right)
        _check_answer(endpoint_result, relation, left, right)
        queries.append({
            "case": case,
            "bitset": {"result": bit_result,
                       "left_source_bits_read": packed_left["source_bits_read"],
                       "left_pack_word_operations": packed_left["pack_word_operations"],
                       "left_stored_bits": packed_left["stored_bits"],
                       "right_source_bits_read_on_replacement": 0,
                       "right_words_reused": len(packed_right["words"])},
            "endpoints": {"result": endpoint_result,
                          "left_source_bits_read": endpoint_left["source_bits_read"],
                          "left_endpoint_bits_used": endpoint_left["stored_endpoint_bits"],
                          "left_count_bits": endpoint_left["count_bits"],
                          "one_run_fixed_capacity_bits": 2 * n.bit_length() + 2,
                          "right_source_bits_read_on_replacement": 0,
                          "right_endpoint_records_reused": len(endpoint_right["runs"])},
        })
    # A deliberately bounded catalogue is an additional workload assumption.
    # It covers exactly these three previously known complete left rows.
    catalogue = [cases[index][1] for index in (0, 1, 3)]
    table = known_partner_table(relation, catalogue, right)
    alternate_right = _row(n, [n])
    recomputed = known_partner_table(relation, catalogue, alternate_right)
    coverage = []
    for case, left in cases:
        identifier, comparisons = _classify_catalogue(left, catalogue)
        if identifier is None:
            result = bitset_join(pack(left), packed_right, successor=True)
            fallback = {"kind": "packed_bitset", "pack_source_bits_read": n,
                        "pack_word_operations": 2 * n,
                        "join_word_operations": result["word_operations"]}
        else:
            pair = table["records"][identifier]
            result = {"kind": "witness", "pair": pair} if pair is not None else {"kind": "negative"}
            fallback = None
        _check_answer(result, relation, left, right)
        coverage.append({"case": case, "covered": identifier is not None,
                         "catalogue_identifier": identifier,
                         "raw_left_bits_supplied_for_classification": n,
                         "classification_coordinate_comparisons": comparisons,
                         "identifier_field_bits_including_absent_tag": max(1, len(catalogue).bit_length()),
                         "table_record_bits_if_covered": (1 + 2 * n.bit_length()) if identifier is not None else 0,
                         "result": result, "fallback": fallback})
    for source_right, records in ((right, table["records"]), (alternate_right, recomputed["records"])):
        for left, pair in zip(catalogue, records):
            _check_answer({"kind": "witness", "pair": pair} if pair else {"kind": "negative"},
                          relation, left, source_right)
    return {
        "n": n, "partner_kind": partner_kind, "input_run_bound": 1,
        "same_raw_bit_source_interface": True,
        "word_device_bits_per_operation": packed_right["word_bits"],
        "fixed_right_bitset_load": {key: value for key, value in packed_right.items() if key != "words"},
        "fixed_right_endpoint_load": endpoint_right,
        "queries": queries,
        "known_catalogue": {
            "catalogue_size": len(catalogue),
            "catalogue_source_bits_to_supply": len(catalogue) * n,
            "public_relation_bits": n * n,
            "initial_right_table": table,
            "replacement_right_row": alternate_right,
            "recomputed_right_table": recomputed,
            "query_coverage": coverage,
            "classification_and_table_lookup_are_symbolic_operations_not_drawing_probes": True,
            "fallback_note": "An unlisted left row uses the ordinary packed join and pays raw repacking; no free catalogue identity is assumed.",
        },
    }


def build_baselines(sizes=(16, 64, 256)):
    if not sizes or any(type(n) is not int or n < 8 or n % 2 for n in sizes):
        raise ValueError("baseline sizes must be even integers >= 8")
    scenes, resources, public, symbolic = {}, [], [], []
    for n in sizes:
        relation = _matrix(n)
        for mode in ("bitmap", "runrank"):
            c = compile_relation(relation, mode, k=1 if mode == "runrank" else None)
            public.append({"n": n, "mode": mode, **_public_resources(c)})
            for partner_kind in ("singleton", "long_interval"):
                right_row, cases = _cases(n, partner_kind)
                prefix = f"warm_{n}_{mode}_{partner_kind}"
                right_layer = load(c, "right", right_row)
                acquired = _scene(prefix + "_acquire_right", c, [0] * n, right_row,
                                  right=right_layer, question_pair=[n // 2, n // 2 + 1],
                                  event={"kind": "acquire_right", "new_raw_source_bits": 2 * n,
                                         "acquisition_note": "Unmodified cold Reader.find on the empty left row acquires every right code cell."})
                if len(acquired["operations"][-1]["evidence_after"]["right"]) != c["data_cells"]:
                    raise AssertionError("initial search did not acquire the complete right drawing")
                scenes[acquired["name"]] = acquired
                resources.append(_resources(acquired, partner_kind, "acquire_right"))
                prior = acquired
                empty_scene = None
                for case, left_row in cases:
                    scene = _scene(prefix + "_" + case, c, left_row, right_row,
                                   prior=prior, right=right_layer,
                                   question_pair=[n // 2, n // 2 + 1],
                                   event={"kind": "whole_left_replacement", "new_raw_source_bits": n,
                                          "retained_right_raw_source_bits_read": 0})
                    scenes[scene["name"]] = scene
                    resources.append(_resources(scene, partner_kind, case))
                    if case == "fresh_empty":
                        empty_scene = scene
                    prior = scene
                prior = empty_scene
                left_row = [0] * n
                left_layer = empty_scene["left"]
                for case in ("create_only_witness", "erase_only_witness"):
                    updated, work = flip(c, left_layer, n // 2)
                    left_row = left_row[:]
                    left_row[n // 2 - 1] ^= 1
                    independently_loaded = load(c, "left", left_row)
                    if updated["data"] != independently_loaded["data"] or updated["grid"] != independently_loaded["grid"]:
                        raise AssertionError("incremental membership edit differs from canonical loading")
                    scene = _scene(prefix + "_" + case, c, left_row, right_row,
                                   prior=prior, left=updated, right=right_layer,
                                   question_pair=[n // 2, n // 2 + 1],
                                   event={"kind": "membership_flip", "side": "left", "name": n // 2,
                                          "new_raw_source_bits": work["source_row_reads"], "work": work,
                                          "reader_notification": "only right evidence is transferred; edit address/value are audit-only"})
                    scenes[scene["name"]] = scene
                    resources.append(_resources(scene, partner_kind, case))
                    prior, left_layer = scene, updated
        for partner_kind in ("singleton", "long_interval"):
            right_row, cases = _cases(n, partner_kind)
            symbolic.append(_symbolic_report(n, relation, right_row, cases, partner_kind))
    verified = check_scenes(scenes)
    report = {
        "format": "independent-layers-warm-baselines-v1", "sizes": list(sizes),
        "input_run_bound": 1,
        "reader_contract": "Unknown fresh left row; initial state consists only of observations from an unchanged right drawing. No left source value or edit address is supplied to the reader.",
        "bitmap_candidate_derivation": "Rebuilt from complete cached B and the paid public neighbor index once per new reader; work and candidate-selector index bits are recorded.",
        "runrank_policy": "Unmodified Reader decodes the cached right code and reads all H new-left code cells; exact integer rank arithmetic remains additional to probes.",
        "public_representation_note": "These legacy baselines retain the explicit matrix and both public adjacency indexes. Reported packed metrics and exact convention JSON bytes are given; no compact-relation claim is made for them.",
        "source_cost_note": "Every whole raw-row load reads n membership bits. Membership edits use the existing stored code, with zero external source rereads and separately charged immutable snapshots.",
        "symbolic_device_note": "Bitsets use 64-bit word primitives; endpoint joins use integer records. Those machine operations are separately priced and are not one-bit drawing probes.",
        "public_conventions": public, "drawing_queries": resources,
        "symbolic_replacements": symbolic, "independent_verification": verified,
    }
    return scenes, report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("artifacts"))
    parser.add_argument("--sizes", default="16,64,256")
    args = parser.parse_args(argv)
    sizes = tuple(int(text) for text in args.sizes.split(",") if text)
    scenes, report = build_baselines(sizes)
    scene_dir = args.out / "baseline-scenes"
    scene_dir.mkdir(parents=True, exist_ok=True)
    for name, scene in scenes.items():
        (scene_dir / f"{name}.json").write_text(json.dumps(scene, separators=(",", ":")) + "\n", encoding="utf-8")
    (args.out / "warm-baselines.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    verified = report["independent_verification"]
    print(json.dumps({key: verified[key] for key in (
        "status", "scene_count", "reuse_scene_count", "operation_count", "new_probe_count", "grid_bits_checked")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
