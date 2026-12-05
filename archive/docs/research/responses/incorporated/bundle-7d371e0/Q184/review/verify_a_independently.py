#!/usr/bin/env python3
"""Independent A native/chronology audit; no investigator code or evaluator call.

The only writes are review/a-independent-results.json. All operation and
permutation checks use the committed native A table, independently compared
with a reconstruction from the initial 36 literal records alone.
"""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
COUNTS = Counter()


def require(condition, description, group="integrity"):
    if not condition:
        raise AssertionError(description)
    COUNTS[group] += 1


def data(path):
    return (ROOT / path).read_bytes()


def js(path):
    return json.loads(data(path))


def jsonl(path):
    return [json.loads(line) for line in data(path).splitlines() if line.strip()]


def digest(value):
    return sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def verify_hashes(mapping, base=Path(".")):
    for path, expected in mapping.items():
        require(digest(data(base / path)) == expected, f"Hash differs: {base / path}")


def cell(record):
    return record["operation"], tuple(record["args"])


def main():
    seal = js("evidence/a-encounters-sealed.json")
    require(seal["all_four_encounters_complete"] is True, "Not all encounters released")
    require(seal["no_further_native_requests_authorized_for_these_encounters"] is True, "Access restriction differs")
    verify_hashes(seal["files"])
    commitments = js("sources/COMMITMENTS.json")
    native_hash = digest(data("custodian/native-A.json"))
    require(native_hash == commitments["files"]["custodian/native-A.json"]["sha256"], "Native A commitment differs")
    require(native_hash == js("sources/READY.json")["native_table_sha256"]["A"], "Ready A hash differs")
    require(digest(data("sources/COMMITMENTS.json")) == data("sources/COMMITMENTS.sha256").decode().split()[0], "Commitment manifest differs")
    for path in ("sources/query.py", "sources/schema.json", "sources/ACCESS.md"):
        require(digest(data(path)) == commitments["files"][path]["sha256"], f"Committed interface file differs: {path}")
    verify_hashes(js("instrument-a/PREQUERY-FREEZE.json")["sha256"], Path("instrument-a"))
    verify_hashes(js("instrument-a/DELIVERY-SEAL.json")["sha256"], Path("instrument-a"))
    verify_hashes(js("evidence/a-handoff.json")["sha256"])
    verify_hashes(js("evidence/a-comparison-handoff.json")["sha256"])
    schema = js("sources/schema.json")["sources"]["A"]
    for path in ("instrument-a/reader-schema.json", "comparison-a/native-schema.json"):
        require(js(path)["sources"]["A"] == schema, "Encounter schema differs")
    native = js("custodian/native-A.json")
    names = native["elements"]
    require(names == schema["elements"] == [f"a{i}" for i in range(9)], "Native names differ")
    index = {name: n for n, name in enumerate(names)}
    tables = {operation: [[index[value] for value in row] for row in specification["table"]] for operation, specification in native["operations"].items()}
    require(set(tables) == {"sum", "product"}, "Unexpected operation signature")
    plus, times = tables["sum"], tables["product"]
    for operation, rows in tables.items():
        require(len(rows) == 9 and all(len(row) == 9 for row in rows), "Bad operation dimensions", "laws")
        for x, y in product(range(9), repeat=2):
            require(rows[x][y] == rows[y][x], "Noncommutative native operation", "laws")
        for x, y, z in product(range(9), repeat=3):
            require(rows[rows[x][y]][z] == rows[x][rows[y][z]], "Nonassociative native operation", "laws")
    additive_neutrals = [z for z in range(9) if all(plus[z][x] == x for x in range(9))]
    multiplicative_neutrals = [u for u in range(9) if all(times[u][x] == x for x in range(9))]
    require(additive_neutrals == [0] and multiplicative_neutrals == [1], "Native neutral names differ", "laws")
    for x in range(9):
        require(any(plus[x][y] == 0 for y in range(9)), "Additive inverse absent", "laws")
        require(x == 0 or any(times[x][y] == 1 for y in range(9)), "Nonzero inverse absent", "laws")
        require(plus[x][plus[x][x]] == 0, "Characteristic-three law fails", "laws")
    for x, y, z in product(range(9), repeat=3):
        require(times[x][plus[y][z]] == plus[times[x][y]][times[x][z]], "Distributivity fails", "laws")

    def check_record(record):
        require(set(record) == {"source", "operation", "args", "value"} and record["source"] == "A", "Invalid literal A record", "records")
        op, arguments = cell(record)
        require(op in tables and len(arguments) == 2 and all(x in index for x in arguments), "Invalid native request", "records")
        x, y = map(index.__getitem__, arguments)
        require(record["value"] == names[tables[op][x][y]], "Native A evidence mismatch", "records")

    batches = {
        "reader_a": [("instrument-a/initial-requests.json", "instrument-a/initial-records.jsonl", "instrument-a/initial-query-metadata.txt")] +
            [(f"reader-a/work/acquisitions/{n:03d}/requests.json", f"reader-a/work/acquisitions/{n:03d}/native.jsonl", f"reader-a/work/acquisitions/{n:03d}/query-stdout.txt") for n in (20, 21, 22)],
        "comparison_a": [("comparison-a/initial-requests.json", "comparison-a/initial-records.jsonl", "comparison-a/initial-acquisition-metadata.json")],
    }
    ledgers, records_by_role, ledger_results = {}, {}, {}
    for role, role_batches in batches.items():
        ledger_path = Path("custodian/ledgers") / (digest(role.encode()) + ".jsonl")
        entries = jsonl(ledger_path)
        ledgers[role] = entries
        position = 0
        previous_hash = "0" * 64
        records_all = []
        sizes = []
        for request_path, result_path, metadata_path in role_batches:
            requests, records, metadata = js(request_path), jsonl(result_path), js(metadata_path)
            require(len(requests) == len(records) == metadata["record_count"], "Batch dimensions differ", "ledgers")
            require(metadata["role"] == role and metadata["source"] == "A" and metadata["role_ledger"] == str(ledger_path), "Metadata access differs", "ledgers")
            require(metadata["requests_sha256"] == digest(data(request_path)) and metadata["records_sha256"] == digest(data(result_path)), "Metadata hashes differ", "ledgers")
            require(metadata["native_table_sha256"] == native_hash and metadata["status_counts"] == {"ok": len(requests)}, "Native metadata differs", "ledgers")
            require(metadata["charged_this_call"] == metadata["attempts_this_call"] == len(requests), "Charged batch count differs", "ledgers")
            require(metadata["budget_used"] == metadata["total_attempts"] == position + len(requests), "Cumulative count differs", "ledgers")
            require(metadata["budget_remaining"] == 256 - position - len(requests), "Remaining quota differs", "ledgers")
            for request, record in zip(requests, records):
                check_record(record)
                require(request == {"operation": record["operation"], "args": record["args"]}, "Request/response differs", "ledgers")
                entry = entries[position]
                payload = {k: v for k, v in entry.items() if k != "entry_sha256"}
                require(digest(canonical(payload)) == entry["entry_sha256"] and entry["previous_sha256"] == previous_hash, "Ledger chain differs", "ledgers")
                require(entry["attempt"] == entry["quota_slot"] == position + 1 and entry["charged"] is True, "Ledger accounting differs", "ledgers")
                require(entry["role"] == role and entry["source"] == "A" and entry["status"] == "ok", "Ledger scope/status differs", "ledgers")
                require(entry["request"] == request and entry["response_sha256"] == digest(canonical(record)), "Ledger literal transaction differs", "ledgers")
                require(entry["native_table_sha256"] == native_hash and entry["invocation_id"] == metadata["invocation_id"], "Ledger invocation differs", "ledgers")
                previous_hash = entry["entry_sha256"]
                position += 1
            require(metadata["ledger_last_sha256"] == previous_hash, "Metadata ledger tail differs", "ledgers")
            records_all.extend(records)
            sizes.append(len(records))
        require(len(entries) == position == len(set(map(cell, records_all))), "Unaccounted request/repeat", "ledgers")
        require(all(datetime.fromisoformat(x["timestamp_utc"]) <= datetime.fromisoformat(y["timestamp_utc"]) for x, y in zip(entries, entries[1:])), "Ledger chronology decreases", "ledgers")
        records_by_role[role] = records_all
        ledger_results[role] = {"path": str(ledger_path), "sha256": digest(data(ledger_path)), "batches": sizes, "charged": position, "distinct": position, "remaining": 256 - position, "first_utc": entries[0]["timestamp_utc"], "last_utc": entries[-1]["timestamp_utc"], "last_entry_sha256": previous_hash}
    require(data("instrument-a/initial-requests.json") == data("comparison-a/initial-requests.json"), "Initial request bytes differ")
    require(data("instrument-a/initial-records.jsonl") == data("comparison-a/initial-records.jsonl"), "Initial evidence bytes differ")
    initial_records = records_by_role["reader_a"][:36]
    initial = {cell(record): record["value"] for record in initial_records}
    require(len(initial) == 36 and set(initial) == {(op, (x, y)) for op in tables for x in ("a0", "a4") for y in names}, "Initial allocation differs")

    # Reconstruct all arithmetic from two initially acquired functions alone.
    multiplier = [index[initial["product", ("a4", name)]] for name in names]
    translation = [index[initial["sum", ("a4", name)]] for name in names]
    orbit = [1]
    for _ in range(7):
        orbit.append(multiplier[orbit[-1]])
    require(len(set(orbit)) == 8 and set(orbit) == set(range(1, 9)) and multiplier[orbit[-1]] == orbit[0], "Initial multiplier not full nonzero cycle", "reconstruction")
    exponents = {value: exponent for exponent, value in enumerate(orbit)}

    def multiplier_power(exponent, value):
        for _ in range(exponent % 8):
            value = multiplier[value]
        return value

    reconstructed_times = [[0 if x == 0 or y == 0 else orbit[(exponents[x] + exponents[y]) % 8] for y in range(9)] for x in range(9)]
    reconstructed_plus = [[y if x == 0 else multiplier_power(exponents[x] - 1, translation[multiplier_power(1 - exponents[x], y)]) for y in range(9)] for x in range(9)]
    require(reconstructed_times == times and reconstructed_plus == plus, "Initial-data reconstruction differs from committed native A", "reconstruction")
    reader_result = js("reader-a/offline-result.json")
    comparison_arithmetic = js("comparison-a/derived-arithmetic.json")
    for operation, reconstructed in (("product", reconstructed_times), ("sum", reconstructed_plus)):
        native_names = [[names[value] for value in row] for row in reconstructed]
        require(reader_result[f"deduced_{operation}_table"] == native_names, "Reader whole-table deduction differs", "reconstruction")
        require(comparison_arithmetic["tables"][operation] == native_names, "Comparison whole-table deduction differs", "reconstruction")
    predictions = {("a7", "a1"): "a8", ("a8", "a1"): "a6", ("a5", "a1"): "a3"}
    for (x, y), value in predictions.items():
        require(("sum", (x, y)) not in initial and names[reconstructed_plus[index[x]][index[y]]] == value, "Claimed corroborating prediction differs", "reconstruction")

    # All 9! permutations, with no assumption that a candidate fixes a neutral.
    additive, multiplicative, joint = [], [], []
    examined = 0
    pairs = list(product(range(9), repeat=2))
    for permutation in permutations(range(9)):
        examined += 1
        sum_ok = all(permutation[plus[x][y]] == plus[permutation[x]][permutation[y]] for x, y in pairs)
        product_ok = all(permutation[times[x][y]] == times[permutation[x]][permutation[y]] for x, y in pairs)
        if sum_ok:
            additive.append(permutation)
        if product_ok:
            multiplicative.append(permutation)
        if sum_ok and product_ok:
            joint.append(permutation)
    require(examined == 362880 and [len(additive), len(multiplicative), len(joint)] == [48, 4, 2], "Native symmetry counts differ", "automorphisms")
    saved_candidates = js("comparison-a/symmetry-candidates.json")
    for key, found in (("additive_automorphisms", additive), ("multiplicative_automorphisms", multiplicative), ("joint_automorphisms", joint)):
        reported = {tuple(index[mapping[name]] for name in names) for mapping in saved_candidates[key]}
        require(reported == set(found), "Reported exact automorphism set differs", "automorphisms")
    odd_candidate_results = []
    for exponent in (1, 3, 5, 7):
        permutation = tuple(0 if x == 0 else orbit[(exponent * exponents[x]) % 8] for x in range(9))
        failed = [(x, y) for x, y in pairs if permutation[plus[x][y]] != plus[permutation[x]][permutation[y]]]
        require(permutation in multiplicative and len(failed) == (0 if exponent in (1, 3) else 48), "Odd-candidate check differs", "automorphisms")
        saved = next(item for item in saved_candidates["odd_exponent_candidates"] if item["k"] == exponent)
        require({tuple(index[name] for name in item["args"]) for item in saved["failed_additive_cells"]} == set(failed), "Stored rejected pairs differ", "automorphisms")
        for item in saved["failed_additive_cells"]:
            x, y = (index[name] for name in item["args"])
            require(item["sum"] == names[plus[x][y]] and item["images"] == [names[permutation[x]], names[permutation[y]]], "Rejected-pair operands differ", "automorphisms")
            require(item["image_of_sum"] == names[permutation[plus[x][y]]] and item["sum_of_images"] == names[plus[permutation[x]][permutation[y]]], "Rejected-pair conclusions differ", "automorphisms")
        odd_candidate_results.append({"exponent": exponent, "map": {names[x]: names[permutation[x]] for x in range(9)}, "additive_failures": len(failed), "witness_pair": ["a4", "a1"], "image_of_sum": names[permutation[plus[4][1]]], "sum_of_images": names[plus[permutation[4]][permutation[1]]]})
    require(reader_result["candidates_and_witnesses"] == [{"exponent": item["exponent"], "map": item["map"], "preserves_sum": item["additive_failures"] == 0, "additivity_failure_count_among_81_ordered_pairs": item["additive_failures"], "witness_pair": item["witness_pair"], "image_of_sum": item["image_of_sum"], "sum_of_images": item["sum_of_images"]} for item in odd_candidate_results], "Reader exact symmetry claims differ", "automorphisms")

    # Validate every original frame hash, action prefix, evidence prefix, and trace.
    final_state = js("reader-a/work/state.json")
    events = final_state["events"]
    require(len(events) == 27 and final_state["records"] == records_by_role["reader_a"], "Final reader state differs", "history")
    require(data("reader-a/work/states/000/state.json") == data("instrument-a/delivered/states/000/state.json"), "Initial state not exact delivery copy", "history")
    require(data("reader-a/work/states/000/figure.png") == data("instrument-a/delivered/states/000/figure.png"), "Initial pixels not exact delivery copy", "history")
    previous = None
    for sequence, event in enumerate(events):
        prefix = Path(f"reader-a/work/states/{sequence:03d}")
        manifest, state = js(prefix / "manifest.json"), js(prefix / "state.json")
        verify_hashes(manifest["sha256"], prefix)
        require(event["sequence"] == sequence and manifest["action"] == event and state["events"] == events[:sequence + 1], "Historical event prefix differs", "history")
        require(state["schema"] == schema and state["source"] == "A" and state["role"] == "reader_a", "Historical access differs", "history")
        request_count = 36 + min(3, max(0, sequence - 19))
        require(state["charged_requests"] == request_count and state["records"] == records_by_role["reader_a"][:request_count], "Historical evidence prefix differs", "history")
        if previous is not None:
            require(datetime.fromisoformat(previous["events"][-1]["utc"]) < datetime.fromisoformat(event["utc"]), "Reader action times decrease", "history")
            expected = deepcopy(previous)
            expected["events"] = state["events"]
            kind = event["kind"]
            if kind == "reader_annotation":
                expected["notes"].append(event["text"])
            elif kind == "view_choice":
                expected["panels"] = [{"operation": value.split(":")[0], "vary": int(value.split(":")[1]), "anchor": value.split(":")[2]} for value in event["views"]]
            elif kind == "global_order":
                expected["order"] = event["labels"]
            elif kind == "copy_record":
                require(event["card"] == len(previous["cards"]) + 1, "Copy index differs", "history")
                expected["cards"].append(state["cards"][-1])
            elif kind == "trace_equal_native_names":
                require(state["traces"][-1]["cards"] == event["cards"], "Trace action differs", "history")
                expected["traces"].append(state["traces"][-1])
            elif kind == "observation":
                expected["records"] = records_by_role["reader_a"][:request_count]
                expected["charged_requests"] = request_count
            else:
                raise AssertionError(f"Unreviewed A action {kind}")
            require(expected == state, "Unexplained historical state mutation", "history")
        cache = {cell(record): record for record in state["records"]}
        for trace in state["traces"]:
            cards = [state["cards"][number - 1] for number in trace["cards"]]
            expected_joins = []
            for a, b, left_number, right_number in zip(cards, cards[1:], trace["cards"], trace["cards"][1:]):
                origin = cache[cell(a)]
                positions = [n + 1 for n, name in enumerate(b["args"]) if name == origin["value"]]
                require(bool(positions), "False trace identity", "history")
                expected_joins.append(f"Card {left_number} result {origin['value']} equals card {right_number} argument position(s) {positions}.")
            require(trace["joins"] == expected_joins, "Trace text differs", "history")
        for extension in ("svg", "png"):
            require(data(prefix / f"figure.{extension}") == data(f"reader-a/replay/{sequence:03d}/figure.{extension}"), "Saved offline replay pixels differ", "history")
        previous = state
    require(previous == final_state, "Final state is not last retained frame", "history")
    for sequence in (20, 21, 22):
        prefix = Path(f"reader-a/work/acquisitions/{sequence:03d}")
        before = js(prefix / "before-query.json")
        preceding_state = js(f"reader-a/work/states/{sequence - 1:03d}/state.json")
        entry = ledgers["reader_a"][sequence + 16]
        require(before["evidence_sha256"] == digest(json.dumps(preceding_state["records"], sort_keys=True).encode()), "Pre-query evidence digest differs", "history")
        require(before["source"] == "A" and before["role"] == "reader_a" and before["charged_requests_before"] == sequence + 16, "Pre-query accounting differs", "history")
        require(before["cached_cells_used_without_query"] == 0 and before["explicit_repeat"] is False, "Unexpected cache/repeat", "history")
        require(before["requested"] == js(prefix / "requests.json"), "Pre-query request differs", "history")
        require(datetime.fromisoformat(before["utc"]) < datetime.fromisoformat(entry["timestamp_utc"]) < datetime.fromisoformat(events[sequence]["utc"]), "Prediction/request/observation chronology fails", "history")
        require(before["prediction"] and before["reason"], "Prediction/reason missing", "history")
        require(data(prefix / "query-stderr.txt") == b"", "Native stderr not empty", "history")
    require(data("comparison-a/first-run-results.json") == data("comparison-a/check-results.json"), "Comparison first result changed", "history")
    verify_hashes(js("comparison-a/first-run-results.json")["inputs"], Path("comparison-a"))
    comparison_chronology = data("comparison-a/chronology.md").decode()
    require(digest(data("comparison-a/verify.py")) in comparison_chronology and digest(data("comparison-a/pretest.md")) in comparison_chronology, "Comparison pre-run hashes differ", "history")
    chronological = {
        "author_freeze": js("instrument-a/PREQUERY-FREEZE.json")["frozen_utc"],
        "first_native_query": ledgers["reader_a"][0]["timestamp_utc"],
        "delivery_seal": js("instrument-a/DELIVERY-SEAL.json")["sealed_utc"],
        "reader_handoff": js("evidence/a-handoff.json")["delivered_utc"],
        "observation_and_recognition": events[1]["utc"],
        "question_and_prediction": events[2]["utc"],
        "derivation_before_probes": events[14]["utc"],
        "three_cell_prediction": events[15]["utc"],
        "first_new_native": ledgers["reader_a"][36]["timestamp_utc"],
        "last_new_native": ledgers["reader_a"][-1]["timestamp_utc"],
        "offline_prediction": events[24]["utc"],
        "offline_result": reader_result["verified_utc"],
        "conclusion": events[26]["utc"],
        "encounter_seal": seal["sealed_utc"],
    }
    timeline = list(map(datetime.fromisoformat, chronological.values()))
    require(all(x < y for x, y in zip(timeline, timeline[1:])), "A handoff/proof chronology fails", "history")
    result = {
        "status": "PASS for A native arithmetic, exact symmetries, literal accounting, seals, and historical-state consistency",
        "native_evaluator_calls": 0, "historical_artifacts_modified": False,
        "sealed_artifacts_checked": len(seal["files"]), "native_A_sha256": native_hash,
        "checks_by_group": dict(COUNTS), "ledger_results": ledger_results,
        "arithmetic": {"native_cells": 162, "initial_cells_sufficient_for_unique_labeled_reconstruction": 36,
            "reader_extra_cells": 3, "reader_extra_cells_logical_status": "All three are entailed by the initial data and laws; all are corroborating native checks.",
            "native_and_both_encounter_tables_exactly_equal": True,
            "orbit": [names[value] for value in orbit], "zero": "a0", "one": "a1",
            "law_triples_per_ternary_law": 729, "corroborated_values": [{"args": list(arguments), "value": value} for arguments, value in predictions.items()]},
        "automorphisms": {"all_native_permutations_examined": examined, "addition": len(additive), "multiplication": len(multiplicative), "joint": len(joint),
            "joint_maps": [{names[x]: names[p[x]] for x in range(9)} for p in joint], "odd_candidates": odd_candidate_results,
            "all_reported_permutation_lists_and_rejected_cells_match_native": True},
        "historical_frames": {"state_count": 27, "all_manifests_verified": True, "every_state_transition_accounted_for": True, "every_trace_identity_verified": True,
            "saved_reader_offline_replays_byte_equal": 54, "new_native_queries": 0},
        "reader_chronology_utc": chronological,
        "disclosed_limitations": [
            "All structural arithmetic and symmetry facts are consequences of the initial evidence; no law-satisfying competing table is left for the three native probes to choose between.",
            "The pre-query derivation annotation explicitly records that entailment before the three probes.",
            "Long captions overflow their cards in historical states 019 onward; audit does not credit later renderer changes as initial delivery.",
            "First-pixel inspection, absence of private reads, and absence of external lookups are procedural attestations; hashes and local timestamps do not establish enforced isolation.",
            "This checker compares retained replay bytes with original bytes but does not rerun the A renderer; the original replay command and retained results remain in the sealed encounter."
        ],
    }
    target = ROOT / "review" / "a-independent-results.json"
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": result["status"], "output": str(target), "native_cells": 162, "sealed_artifacts": len(seal["files"]), "permutations": examined, "symmetry_counts": [len(additive), len(multiplicative), len(joint)], "reader_requests": len(records_by_role["reader_a"]), "comparison_requests": len(records_by_role["comparison_a"]), "native_evaluator_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
