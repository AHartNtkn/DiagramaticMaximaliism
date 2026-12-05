#!/usr/bin/env python3
"""Independent offline B audit. Never imports or invokes an encounter/evaluator.

Reads only the released B native table, the two released B-role ledgers,
public contracts/commitments, and the sealed B encounter artifacts. Writes
only review/b-independent-results.json. Run from any directory with Python 3.
The 48-model completeness upper bound is a proof obligation documented in
B-NATIVE-AUDIT.md; enumeration below checks every constructed witness.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "review" / "b-independent-results.json"
CHECKS = Counter()


def require(condition, message, group="other"):
    if not condition:
        raise AssertionError(message)
    CHECKS[group] += 1


def raw(relative):
    return (ROOT / relative).read_bytes()


def js(relative):
    return json.loads(raw(relative))


def jsonl(relative):
    return [json.loads(line) for line in raw(relative).splitlines() if line.strip()]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def digest(value):
    return sha256(value).hexdigest()


def when(value):
    return datetime.fromisoformat(value)


def verify_hashes(mapping, base=Path("."), group="integrity"):
    for relative, expected in mapping.items():
        path = base / relative
        require(digest(raw(path)) == expected, f"Hash differs: {path}", group)


def cell(record):
    return record["operation"], tuple(record["args"])


def table_signature(rows):
    return tuple(tuple(row) for row in rows)


def native_laws(rows):
    size = len(rows)
    require(size == 10 and all(len(row) == size for row in rows), "Bad table dimensions", "laws")
    require(all(0 <= value < size for row in rows for value in row), "Table not total", "laws")
    for x, y, z in product(range(size), repeat=3):
        require(rows[rows[x][y]][z] == rows[x][rows[y][z]], "Associativity fails", "laws")
    zeros = [z for z in range(size) if all(rows[x][z] == rows[z][x] == z for x in range(size))]
    require(zeros == [0], "Absorbing element differs", "laws")
    inverse = []
    for x in range(size):
        candidates = [y for y in range(size) if rows[rows[x][y]][x] == x and rows[rows[y][x]][y] == y]
        require(len(candidates) == 1, "Inverse existence/uniqueness fails", "laws")
        inverse.append(candidates[0])
        require(rows[rows[x][x]][x] == rows[x][x], "Cubic law fails", "laws")
    return inverse


def restricted_growth_partitions(size):
    """Each equivalence relation once, via its canonical restricted growth word."""
    labels = [0] * size

    def extend(position, maximum):
        if position == size:
            yield tuple(labels)
            return
        for value in range(maximum + 2):
            labels[position] = value
            yield from extend(position + 1, max(maximum, value))

    yield from extend(1, 0)


def main():
    seal = js("evidence/b-encounters-sealed.json")
    require(seal["encounters_complete"] == ["reader_b", "comparison_b"], "Wrong release scope")
    require(seal["no_further_native_requests_authorized_for_these_encounters"] is True, "Unexpected access contract")
    require(all(path.startswith(("instrument-b/", "reader-b/", "comparison-b/")) for path in seal["files"]), "Seal extends outside B")
    verify_hashes(seal["files"])
    commitments = js("sources/COMMITMENTS.json")
    require(digest(raw("sources/COMMITMENTS.json")) == raw("sources/COMMITMENTS.sha256").decode().split()[0], "Commitment manifest differs", "integrity")
    for path in ["custodian/native-B.json", "sources/schema.json", "sources/query.py", "sources/ACCESS.md", "SOURCE-CONTRACT.md"]:
        entry = commitments["files"][path]
        require(len(raw(path)) == entry["bytes"] and digest(raw(path)) == entry["sha256"], f"Commitment differs: {path}", "integrity")
    verify_hashes(js("evidence/pre-source-freeze.json")["sha256"])
    verify_hashes(js("evidence/b-handoff.json")["sha256"])
    verify_hashes(js("instrument-b/session/designer-freeze.json")["sha256"], Path("instrument-b/session"))
    verify_hashes(js("instrument-b/session/initial-artifact-seal.json")["sha256"], Path("instrument-b/session"))
    verify_hashes(js("reader-b/evidence/sha256.json"), Path("reader-b/evidence"))
    for item in js("comparison-b/artifact-manifest.json")["files"]:
        data = raw(Path("comparison-b") / item["path"])
        require(len(data) == item["bytes"] and digest(data) == item["sha256"], "Comparison manifest differs", "integrity")
    require(js("evidence/comparison-freeze.json")["comparison_contract_sha256"] == digest(raw("COMPARISON-CONTRACT.md")), "Comparison contract differs", "integrity")

    schema = js("sources/schema.json")["sources"]["B"]
    require(schema == js("instrument-b/session/native-schema.json")["sources"]["B"], "Schema changed", "integrity")
    native = js("custodian/native-B.json")
    names = native["elements"]
    require(names == schema["elements"] == [f"b{i}" for i in range(10)], "Native names differ")
    require(schema["operations"] == {"compose": {"arity": 2}}, "Signature differs")
    rows_names = native["operations"]["compose"]["table"]
    index = {name: i for i, name in enumerate(names)}
    rows = [[index[value] for value in row] for row in rows_names]
    inverse = native_laws(rows)
    native_hash = digest(raw("custodian/native-B.json"))
    ready = js("sources/READY.json")
    require(ready["native_table_sha256"]["B"] == native_hash, "Ready native hash differs", "integrity")
    require(ready["manifest_sha256"] == digest(raw("sources/COMMITMENTS.json")), "Ready manifest differs", "integrity")

    def check_record(record):
        require(set(record) == {"source", "operation", "args", "value"}, "Nonliteral record", "records")
        require(record["source"] == "B" and record["operation"] == "compose", "Non-B record", "records")
        require(len(record["args"]) == 2 and all(x in index for x in record["args"]), "Bad args", "records")
        x, y = map(index.__getitem__, record["args"])
        require(record["value"] == names[rows[x][y]], f"Native mismatch: {record}", "records")

    initial_requests = js("instrument-b/session/initial-requests.json")
    expected_inputs = {(x, y) for x, y in product(names, repeat=2) if x in names[:2] or y in names[:2]}
    require(len(initial_requests) == 36 and {tuple(r["args"]) for r in initial_requests} == expected_inputs, "Starting allocation differs")
    require(raw("comparison-b/initial-requests.json") == raw("instrument-b/session/initial-requests.json"), "Initial request bytes differ", "integrity")
    require(raw("comparison-b/initial-records.jsonl") == raw("instrument-b/session/acquisitions/result-0001.jsonl"), "Initial evidence bytes differ", "integrity")
    require(raw("reader-b/evidence/actions.jsonl") == raw("instrument-b/session/actions.jsonl"), "Reader action copy differs", "integrity")

    role_batches = {
        "reader_b": [
            (f"instrument-b/session/acquisitions/request-{n:04d}.json", f"instrument-b/session/acquisitions/result-{n:04d}.jsonl", f"instrument-b/session/acquisitions/process-{n:04d}.txt")
            for n in (1, 2, 3)
        ],
        "comparison_b": [
            ("comparison-b/initial-requests.json", "comparison-b/initial-records.jsonl", "comparison-b/initial-acquisition-metadata.json"),
            ("comparison-b/followup-requests.json", "comparison-b/followup-records.jsonl", "comparison-b/followup-acquisition-metadata.json"),
        ],
    }
    role_records = {}
    ledgers = {}
    ledger_report = {}
    for role, batches in role_batches.items():
        ledger_path = Path("custodian/ledgers") / (digest(role.encode()) + ".jsonl")
        ledger = jsonl(ledger_path)
        ledgers[role] = ledger
        previous = "0" * 64
        all_records = []
        all_requests = []
        batch_counts = []
        offset = 0
        for request_path, result_path, meta_path in batches:
            requests, records = js(request_path), jsonl(result_path)
            if meta_path.endswith(".txt"):
                process = raw(meta_path).decode()
                require("\nRETURN_CODE 0\n" in process, "Native process failed", "ledger")
                metadata = json.loads(process.split("\nSTDOUT\n", 1)[1].split("\nSTDERR\n", 1)[0])
            else:
                metadata = js(meta_path)
            require(len(records) == len(requests), "Request/response length differs", "ledger")
            require(metadata["role"] == role and metadata["source"] == "B", "Metadata role/source differs", "ledger")
            require(metadata["role_ledger"] == str(ledger_path), "Metadata ledger path differs", "ledger")
            require(metadata["records_sha256"] == digest(raw(result_path)) and metadata["requests_sha256"] == digest(raw(request_path)), "Metadata data hashes differ", "ledger")
            require(metadata["native_table_sha256"] == native_hash, "Metadata native hash differs", "ledger")
            require(metadata["attempts_this_call"] == metadata["charged_this_call"] == metadata["record_count"] == len(requests), "Batch count differs", "ledger")
            require(metadata["total_attempts"] == metadata["budget_used"] == offset + len(requests), "Cumulative count differs", "ledger")
            require(metadata["budget_remaining"] == 256 - offset - len(requests), "Quota differs", "ledger")
            for request, record in zip(requests, records):
                check_record(record)
                require(request == {"operation": record["operation"], "args": record["args"]}, "Response arguments differ", "ledger")
                entry = ledger[offset]
                payload = {k: v for k, v in entry.items() if k != "entry_sha256"}
                require(digest(canonical(payload)) == entry["entry_sha256"], "Ledger entry hash fails", "ledger")
                require(entry["previous_sha256"] == previous, "Ledger chain fails", "ledger")
                require(entry["attempt"] == entry["quota_slot"] == offset + 1, "Ledger sequence fails", "ledger")
                require(entry["charged"] is True and entry["status"] == "ok", "Unexpected error/rejection", "ledger")
                require(entry["request"] == request and entry["role"] == role and entry["source"] == "B", "Ledger request differs", "ledger")
                require(entry["native_table_sha256"] == native_hash, "Ledger native hash differs", "ledger")
                require(entry["response_sha256"] == digest(canonical(record)), "Ledger response hash differs", "ledger")
                require(entry["invocation_id"] == metadata["invocation_id"], "Invocation differs", "ledger")
                previous = entry["entry_sha256"]
                offset += 1
            require(metadata["ledger_last_sha256"] == previous, "Batch ledger tail differs", "ledger")
            all_records.extend(records)
            all_requests.extend(requests)
            batch_counts.append(len(requests))
        require(len(ledger) == offset == len(set(map(cell, all_records))), "Unaccounted/repeated request", "ledger")
        require(all(when(a["timestamp_utc"]) <= when(b["timestamp_utc"]) for a, b in zip(ledger, ledger[1:])), "Ledger times decrease", "ledger")
        role_records[role] = all_records
        ledger_report[role] = {
            "path": str(ledger_path), "sha256": digest(raw(ledger_path)),
            "batches": batch_counts, "charged": offset, "distinct": len(set(map(cell, all_records))),
            "remaining": 256 - offset, "last_entry_sha256": previous,
            "first_utc": ledger[0]["timestamp_utc"], "last_utc": ledger[-1]["timestamp_utc"],
        }
    require(role_records["reader_b"] == jsonl("reader-b/evidence/observations.jsonl") == jsonl("instrument-b/session/observations.jsonl"), "Accumulated observation records differ", "integrity")

    # Reconstruct each historical state from the action records and acquisitions.
    events = jsonl("instrument-b/session/actions.jsonl")
    state = js("instrument-b/session/initial-state.json")
    observation_bytes = b""
    observation_map = {}
    frame_count = 0
    state_changes = 0
    annotations = []
    frame_summaries = []
    for sequence, event in enumerate(events, 1):
        require(event["sequence"] == sequence, "Action sequence differs", "frames")
        if sequence > 1:
            require(when(events[sequence - 2]["time"]) <= when(event["time"]), "Action time decreases", "frames")
        action, detail = event["action"], event["details"]
        changed = False
        if action == "native-observation":
            data = raw(Path("instrument-b/session") / detail["result_file"])
            observation_bytes += data
            for line in data.splitlines():
                record = json.loads(line)
                require(cell(record) not in observation_map, "Unexpected repeated observed cell", "frames")
                observation_map[cell(record)] = record
        elif action == "native-request-intent":
            require(detail["cached"] == [] and detail["repeat"] is False, "Unexpected cache/repeat", "frames")
            require(detail["sent"] == js(Path("instrument-b/session") / detail["request_file"]), "Intent differs", "frames")
            require(all(cell(request) not in observation_map for request in detail["sent"]), "Intent cell already observed", "frames")
        elif action == "set-view":
            state["views"] = [detail["view"] if view["id"] == detail["view"]["id"] else view for view in state["views"]]
            changed = True
        elif action == "copy":
            record_copy = detail["copy"]
            require(observation_map[cell(record_copy["record"])] == record_copy["record"], "Copy not literal acquired fact", "frames")
            state["copies"].append(record_copy)
            changed = True
        elif action in ("follow", "trace"):
            state["traces"].append(detail["trace"])
            changed = True
        elif action == "highlight":
            next(view for view in state["views"] if view["id"] == detail["view"])["highlight"] = detail["labels"]
            changed = True
        elif action == "annotate":
            annotation = detail["annotation"]
            require(annotation["evidence_sha256"] == digest(observation_bytes), "Annotation digest differs", "frames")
            require(annotation["observed_cells"] == len(observation_map), "Annotation evidence count differs", "frames")
            state["annotations"].append(annotation)
            annotations.append(annotation)
            changed = True
        elif action == "export-copies":
            require(jsonl("reader-b/evidence/copied-records.jsonl") == [item["record"] for item in state["copies"]], "Export differs", "frames")
        elif action == "render":
            frame_count += 1
            path = Path("instrument-b/session") / detail["frame"]
            frame = js(path)
            require(frame["state"] == state, f"Historical state differs: {path}", "frames")
            require(frame["native"] == schema and frame["source"] == "B", "Frame native schema differs", "frames")
            snapshot = raw(path.parent / frame["records_file"])
            require(snapshot == observation_bytes and digest(snapshot) == frame["records_sha256"], "Historical snapshot differs", "frames")
            require(digest(raw(path.with_suffix(".svg"))) == detail["svg_sha256"] and digest(raw(path.with_suffix(".png"))) == detail["png_sha256"], "Historical image hash differs", "frames")
            require(state == js(f"instrument-b/session/states/state-{state['revision']:04d}.json"), "Saved revision differs", "frames")
            svg = ET.fromstring(raw(path.with_suffix(".svg")))
            text_counts = Counter(node.text for node in svg.iter("{http://www.w3.org/2000/svg}text"))
            expected_text = Counter()
            for view in state["views"]:
                for name in state["order"]:
                    args = [name, view["anchor"]] if view["vary"] == 1 else [view["anchor"], name]
                    record = observation_map.get((view["operation"], tuple(args)))
                    value_text = json.dumps(record["value"]) if record else "?"
                    literal = json.dumps(view["operation"]) + "(" + ", ".join(map(json.dumps, args)) + ") = " + value_text
                    expected_text[literal] += 1
            require(not (expected_text - text_counts), "Missing/incorrect displayed ordered records", "frames")
            copies = {entry["id"]: entry["record"] for entry in state["copies"]}
            views = {view["id"]: view for view in state["views"]}
            for trace in state["traces"]:
                origin = copies[trace["from"]]
                if trace["mode"] == "copy":
                    require(origin["value"] == copies[trace["to"]]["args"][trace["argument"] - 1], "Trace identity false", "frames")
                else:
                    require(trace["view"] in views and origin["value"] in names, "Follow destination invalid", "frames")
            # The four panel rails are identifiable separately from short trace arrows.
            panel_lines = [node for node in svg.iter("{http://www.w3.org/2000/svg}line") if round(float(node.attrib["x2"]) - float(node.attrib["x1"]), 2) in (18, 125)]
            rails = sorted({float(node.attrib["x1"]) for node in panel_lines})
            require(len(rails) == len(state["views"]), "Panel rail count differs", "frames")
            actual_lines = Counter((round(float(node.attrib["x1"]), 2), round(float(node.attrib["y1"]), 2), round(float(node.attrib["x2"]), 2), round(float(node.attrib["y2"]), 2), node.attrib.get("stroke-dasharray")) for node in panel_lines)
            expected_lines = Counter()
            for rail, view in zip(rails, state["views"]):
                for number, name in enumerate(state["order"]):
                    args = [name, view["anchor"]] if view["vary"] == 1 else [view["anchor"], name]
                    record = observation_map.get((view["operation"], tuple(args)))
                    y = 179 + 33 * number
                    expected_lines[(rail, y, round(rail + (125 if record else 18), 2), 179 + 33 * state["order"].index(record["value"]) if record else y, None if record else "3 3")] += 1
            require(actual_lines == expected_lines, "Graphical line/result identity differs", "frames")
            frame_summaries.append({"frame": str(path), "observed": len(observation_map), "revision": state["revision"], "utc": frame["time"]})
        else:
            require(action in ("prepare-input-only", "designer-freeze", "initial-artifacts-sealed", "observe-follow", "observe-file"), f"Unreviewed action: {action}", "frames")
        if changed:
            state["revision"] += 1
            state_changes += 1
            require(state == js(f"instrument-b/session/states/state-{state['revision']:04d}.json"), "Action state revision differs", "frames")
        require(event["evidence_sha256"] == digest(observation_bytes) and event["observed_cells"] == len(observation_map), "Action evidence differs", "frames")
    require(frame_count == 26 and len(events) == 60 and state_changes == 22, "Historical totals differ", "frames")
    require(state == js("instrument-b/session/current-state.json"), "Final state differs", "frames")
    require(observation_bytes == raw("instrument-b/session/observations.jsonl"), "Final snapshot differs", "frames")

    chronology = {
        "method_freeze": js("evidence/pre-source-freeze.json")["frozen_utc"],
        "source_commitment": commitments["committed_utc"],
        "designer_freeze": js("instrument-b/session/designer-freeze.json")["time"],
        "initial_native": ledgers["reader_b"][0]["timestamp_utc"],
        "initial_seal": js("instrument-b/session/initial-artifact-seal.json")["time"],
        "author_handoff": js("instrument-b/AUTHOR-HANDOFF.json")["time"],
        "reader_handoff": js("evidence/b-handoff.json")["delivered_utc"],
        "first_observation_annotation": next(a["time"] for a in annotations if a["kind"] == "observation"),
        "question_annotation": next(a["time"] for a in annotations if a["kind"] == "question"),
        "first_prediction": next(a["time"] for a in annotations if a["kind"] == "prediction"),
        "first_new_native": ledgers["reader_b"][36]["timestamp_utc"],
        "second_prediction": [a["time"] for a in annotations if a["kind"] == "prediction"][1],
        "second_new_native": ledgers["reader_b"][37]["timestamp_utc"],
        "proof_check_prediction": [a["time"] for a in annotations if a["kind"] == "prediction"][2],
        "completion_annotation": next(a["time"] for a in annotations if a["kind"] == "conclusion"),
        "encounter_seal": seal["sealed_utc"],
    }
    times = list(map(when, chronology.values()))
    require(all(x < y for x, y in zip(times, times[1:])), "Reader chronology order fails", "chronology")

    # Native result checks do not rely on either encounter's derived table.
    idempotents = [names[x] for x in range(10) if rows[x][x] == x]
    ideals = []
    for mask in range(1, 1 << 10):
        members = [x for x in range(10) if mask & (1 << x)]
        if all(mask & (1 << rows[x][y]) and mask & (1 << rows[y][x]) for x in members for y in range(10)):
            ideals.append([names[x] for x in members])
    require(ideals == [["b0"], names], "Native ideal claim false", "mathematics")
    congruences = []
    partition_count = 0
    for partition in restricted_growth_partitions(10):
        partition_count += 1
        related = [(x, y) for x, y in combinations(range(10), 2) if partition[x] == partition[y]]
        if all(partition[rows[x][z]] == partition[rows[y][z]] and partition[rows[z][x]] == partition[rows[z][y]] for x, y in related for z in range(10)):
            congruences.append([[names[x] for x in range(10) if partition[x] == value] for value in range(max(partition) + 1)])
    require(partition_count == 115975 and len(congruences) == 2, "Native congruence claim false", "mathematics")
    require({tuple(map(tuple, relation)) for relation in congruences} == {tuple((name,) for name in names), (tuple(names),)}, "Unexpected native congruences", "mathematics")

    initial = {tuple(record["args"]): record["value"] for record in role_records["reader_b"][:36]}
    U = [name for name in names if name != "b0" and initial[name, "b1"] == name]
    V = [name for name in names if name != "b0" and initial["b1", name] == name]
    require(U == ["b1", "b4", "b7"] and V == ["b1", "b2", "b3"], "Initial fixed sets differ", "mathematics")
    coordinate_array = [[names[rows[index[u]][index[v]]] for v in V] for u in U]
    flat = [name for row in coordinate_array for name in row]
    require(len(set(flat)) == 9 and set(flat) == set(names[1:]), "Native factorization claim fails", "mathematics")
    coordinate = {name: divmod(position, 3) for position, name in enumerate(flat)}
    partial_maps = {"b0": {}}
    partial_maps.update({name: {j: i} for name, (i, j) in coordinate.items()})
    for x, y in product(names, repeat=2):
        composed = {key: partial_maps[x][value] for key, value in partial_maps[y].items() if value in partial_maps[x]}
        require(composed == partial_maps[names[rows[index[x]][index[y]]]], "Native partial-map homomorphism fails", "mathematics")
    require(len({tuple(mapping.items()) for mapping in partial_maps.values()}) == 10, "Partial-map realization not injective", "mathematics")
    small_partial_map_counts = []
    for size in range(3):
        maps = set()
        for values in product(range(-1, size), repeat=size):
            defined = [value for value in values if value != -1]
            if len(defined) == len(set(defined)):
                maps.add(values)
        small_partial_map_counts.append(len(maps))
    require(small_partial_map_counts == [1, 2, 7], "Minimum-state count calculation fails", "mathematics")
    require(js("reader-b/derived-table.json")["table"] == rows_names, "Reader derived table differs from native", "mathematics")
    require(js("comparison-b/derived-complete-table.json")["rows_in_native_order"] == rows_names, "Comparison derived table differs from native", "mathematics")

    # Construct the proof's complete family independently, from the fixed sets.
    free_labels = [name for name in names if name not in set(U + V + ["b0"])]
    models = []
    for paired_left in permutations(U[1:]):
        for assigned in permutations(free_labels):
            grid = [["b1", *V[1:]], [paired_left[0], assigned[0], assigned[1]], [paired_left[1], assigned[2], assigned[3]]]
            coords = {name: (i, j) for i in range(3) for j in range(3) for name in [grid[i][j]]}
            candidate = []
            for x in names:
                row = []
                for y in names:
                    if x == "b0" or y == "b0":
                        value = "b0"
                    else:
                        i, j = coords[x]
                        k, ell = coords[y]
                        value = grid[i][ell] if j == k else "b0"
                    row.append(index[value])
                candidate.append(row)
            native_laws(candidate)
            require(all(names[candidate[index[x]][index[y]]] == value for (x, y), value in initial.items()), "Constructed model violates initial data", "models")
            models.append(candidate)
    signatures = {table_signature(model) for model in models}
    require(len(models) == len(signatures) == 48, "Constructed model count differs", "models")
    reported_models = {table_signature([[index[value] for value in row] for row in item["rows_in_native_order"]]) for item in js("comparison-b/derived-initial-completions.json")}
    require(signatures == reported_models, "Reported 48-model family differs", "models")
    outcomes = Counter(names[model[index["b2"]][index["b4"]]] for model in models)
    require(outcomes == {"b0": 24, "b1": 24}, "Pairing underdetermination count differs", "models")
    witnesses = js("comparison-b/logical-underdetermination-witnesses.json")
    for value, witness in witnesses.items():
        candidate = [[index[name] for name in row] for row in witness["rows_in_native_order"]]
        require(table_signature(candidate) in signatures and names[candidate[2][4]] == value, "Explicit witness differs", "models")

    def survivor_counts(records):
        surviving = models[:]
        counts = [len(surviving)]
        for record in records:
            x, y = map(index.__getitem__, record["args"])
            surviving = [model for model in surviving if names[model[x][y]] == record["value"]]
            counts.append(len(surviving))
        return counts, surviving

    reader_counts, reader_survivors = survivor_counts(role_records["reader_b"][36:])
    comparison_counts, comparison_survivors = survivor_counts(role_records["comparison_b"][36:])
    require(reader_counts == [48, 24, 24, 24, 24, 6, 2, 1, 1], "Reader residual-model counts differ", "models")
    require(comparison_counts == [48, 24, 6, 2, 1], "Comparison residual-model counts differ", "models")
    require(reader_survivors == comparison_survivors == [rows], "Final completion is not native table", "models")
    # The three sandwich predictions are already true in every surviving model.
    after_first = [model for model in models if model[2][4] == 1]
    predicted_cells = [("b3", "b7"), ("b2", "b7"), ("b3", "b4"), ("b4", "b2"), ("b4", "b3"), ("b7", "b2"), ("b7", "b3")]
    possible_values = {f"{x}*{y}": sorted({names[model[index[x]][index[y]]] for model in after_first}, key=index.__getitem__) for x, y in predicted_cells}
    require(all({names[model[index[x]][index[y]]] for x, y in predicted_cells[3:]} == set(free_labels) for model in after_first), "Four-factor exhaustion not entailed", "models")

    # Validate the recorded derivation certificates separately against literal facts.
    acquired = {tuple(record["args"]): record["value"] for record in role_records["reader_b"]}
    derivations = js("reader-b/derivation-certificate.json")
    require(len(derivations) == 100 and len({tuple(item["args"]) for item in derivations}) == 100, "Derivation coverage differs", "certificates")
    for item in derivations:
        x, y = item["args"]
        require(item["value"] == names[rows[index[x]][index[y]]], "Derived value false", "certificates")
        if "acquired_equalities" not in item:
            require(acquired[x, y] == item["value"] and "b0" in (x, y), "Invalid zero derivation", "certificates")
        else:
            equations = item["acquired_equalities"]
            require(len(equations) == 5, "Unexpected factor certificate", "certificates")
            for equation in equations:
                require(acquired[tuple(equation["args"])] == equation["value"], "Certificate invokes unacquired/false equality", "certificates")
            first, second, middle, prefix, final = equations
            require(first["value"] == x and second["value"] == y, "Factor identities differ", "certificates")
            require(middle["args"] == [first["args"][1], second["args"][0]], "Middle reassociation differs", "certificates")
            require(prefix["args"] == [first["args"][0], middle["value"]], "Prefix reassociation differs", "certificates")
            require(final["args"] == [prefix["value"], second["args"][1]] and final["value"] == item["value"], "Final reassociation differs", "certificates")

    # Historical mtimes support the comparison order locally, but are not signatures.
    comparison_timeline_paths = ["comparison-b/initial-table.md", "comparison-b/01-frozen-inquiry.md", "comparison-b/02-structural-proof-before-followup.md", "comparison-b/logical-underdetermination-witnesses.json", "comparison-b/followup-requests.json", "comparison-b/followup-records.jsonl"]
    comparison_mtimes = {path: datetime.fromtimestamp((ROOT / path).stat().st_mtime, timezone.utc).isoformat() for path in comparison_timeline_paths}
    absent_release_paths = [path for path in seal["released_for_independent_audit"] if not (ROOT / path).exists()]
    require(absent_release_paths == ["custodian/ledgers/reader_b.jsonl", "custodian/ledgers/comparison_b.jsonl"], "Release-path discrepancy changed")
    report = {
        "status": "PASS for independently checked B data, laws, mathematics, integrity, and action chronology; documentary qualifications remain",
        "auditor_program": "review/verify_b_independently.py", "native_evaluator_calls": 0,
        "private_native_A_table_accessed": False, "A_reader_or_comparison_artifacts_accessed": False,
        "sealed_artifacts_checked": len(seal["files"]), "native_B_sha256": native_hash,
        "checks_by_group": dict(CHECKS), "ledgers": ledger_report,
        "chronology_utc": chronology, "comparison_local_mtimes_only": comparison_mtimes,
        "frames": {"count": frame_count, "actions": len(events), "state_changes": state_changes, "all_snapshot_hashes_text_records_and_line_endpoints_checked": True, "history": frame_summaries},
        "native_result": {"table_cells": 100, "associativity_triples": 1000, "coordinate_array": coordinate_array,
            "idempotents": idempotents, "inverses": {names[i]: names[value] for i, value in enumerate(inverse)},
            "identities": [names[e] for e in range(10) if all(rows[e][x] == rows[x][e] == x for x in range(10))],
            "nonempty_subsets_enumerated": 1023, "two_sided_ideals": ideals,
            "equivalence_relations_enumerated": partition_count, "congruences": congruences,
            "partial_map_composition_pairs": 100, "partial_bijection_counts_on_0_1_2_states": small_partial_map_counts,
            "minimum_partial_bijection_state_count": 3,
            "unacquired_reader_predictions": {"b6*b8": names[rows[6][8]], "b8*b6": names[rows[8][6]], "b6*b6": names[rows[6][6]]}},
        "initial_completion_family": {"checked_law_satisfying_distinct_tables": 48, "all_reported_models_equal_independent_family": True,
            "completeness_basis": "Elementary upper-bound proof audited in B-NATIVE-AUDIT.md, plus all 48 explicit witnesses. Not an unrestricted 100-cell solver search.",
            "b2_times_b4_counts": dict(outcomes), "reader_sequential_survivor_counts": reader_counts,
            "comparison_sequential_survivor_counts": comparison_counts,
            "next_seven_possible_values_after_first_reader_probe": possible_values,
            "four_factor_distinctness_and_exhaustion_entailed_after_first_probe": True},
        "discrepancies": [
            {"kind": "release-note paths", "nonexistent_paths": absent_release_paths, "actual_paths": [entry["path"] for entry in ledger_report.values()]},
            {"kind": "export-copies documentation", "detail": "README broadly promises an SVG/PNG for every material action; historical action 57 and frozen implementation export/log without rendering. Existing displayed copies did not change."},
            {"kind": "comparison access scope", "detail": "Comparison investigator reports printing both public schema sections despite a B-only instruction; no source A native request occurs in its complete ledger."},
            {"kind": "comparison contract path", "detail": "Comparison investigator retained a file-not-found error for nonexistent comparison-b/COMPARISON-CONTRACT.md, then read the directed parent contract. This was not a native submission."},
            {"kind": "chronology evidential limit", "detail": "Seals and action logs verify consistency, not independently signed clock time or absence of unlogged reads. Comparison pre-followup proof order is locally supported by mtimes and investigator attestation."},
        ],
    }
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": report["status"], "output": str(OUT), "sealed_artifacts": len(seal["files"]), "native_table_cells": 100, "equivalence_relations": partition_count, "congruences": len(congruences), "models": len(models), "reader_counts": reader_counts, "comparison_counts": comparison_counts, "native_evaluator_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
