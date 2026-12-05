#!/usr/bin/env python3
"""Audit the frozen Q191 holdout experiment against original native programs.

Imports only the frozen independent verifier. Neither geometric reader,
compiler, nor prepared symbolic solver is imported or executed. The adapter
checks report/question correspondence, translates recorded answers to verifier
queries, and replays both geometric and prepared native words. It also audits
every selection and target for each source at every n from 1 through 8.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

import verify_native as verifier


QUESTION_SHA256 = "fabd984a118eec09a83d03eeba81ed2fabfa38b1a3cb626c045b421d968395f0"
ALIASES = {"primary": "holdout", "changed": "holdout_changed"}


def load(path):
    return json.loads(path.read_text())


def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    verifier.require(condition, message)


def parse_time(value):
    if value.endswith(" UTC"):
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(value)


def macro_node_count(node):
    if node["op"] == "flip":
        return 1
    if node["op"] == "seq":
        return 1 + sum(macro_node_count(child) for child in node["args"])
    return 1 + (2 if node["op"] == "echo" else 1) * macro_node_count(node["arg"])


def check_frozen_inputs(root, questions, reading, expected_question_hash):
    method = load(root / "evidence/method-freeze.json")
    model_freeze = load(root / "evidence/model-freeze.json")
    source_choice = load(root / "evidence/source-choice.json")
    expected = dict(method["files"])
    expected.update(model_freeze["files"])
    require(model_freeze["method_file_hashes_verified"] == method["files"], "model freeze cites a different method")
    require(source_choice["sources"] == {path: digest for path, digest in expected.items()
                                         if path in ("sources/holdout.json", "sources/holdout_changed.json")},
            "source-author and model-freeze hashes disagree")
    for filename, digest in expected.items():
        require(file_sha(root / filename) == digest, "frozen file changed: " + filename)
    actual_question_hash = verifier.sha(questions)
    require(actual_question_hash == expected_question_hash, "original frozen questions changed")
    require(reading.get("question_sha256") == actual_question_hash, "reading belongs to a different question sheet")
    require(questions.get("model_sha256") == reading.get("model_sha256"), "question/reading model hashes differ")
    require(reading.get("source_program_loaded") is False and reading.get("compilation_receipt_loaded") is False,
            "reading lacks its graph-only access declaration")
    require(questions.get("source_program_read") is False and questions.get("compilation_receipt_read") is False,
            "question selection lacks its graph-only access declaration")
    times = [parse_time(method["timestamp_utc"]), parse_time(source_choice["timestamp_utc"]),
             parse_time(model_freeze["timestamp_utc"]), parse_time(questions["frozen_utc"])]
    require(all(left < right for left, right in zip(times, times[1:])), "experiment freeze order is invalid")
    for alias, name in ALIASES.items():
        model = load(root / "models" / (name + ".json"))
        require(verifier.sha(model) == reading["model_sha256"][alias], "reader model binding mismatch")
        record = model_freeze["models"][name]
        require(verifier.sha(model) == record["model_canonical_sha256"], "model canonical hash changed")
    evidence_paths = ["evidence/method-freeze.json", "evidence/model-freeze.json", "evidence/source-choice.json",
                      "evidence/reader-questions.json", "evidence/reader-results.json"]
    observed = {path: file_sha(root / path) for path in evidence_paths}
    return dict(frozen_file_hashes=expected, observed_input_file_hashes=observed,
                question_canonical_sha256=actual_question_hash,
                chronology=[dict(stage=stage, timestamp_utc=moment.isoformat()) for stage, moment in
                            zip(("method", "source", "models", "questions"), times)])


def adapt_reading(questions, reading, models, routes):
    records = reading.get("records")
    require(isinstance(records, list) and len(records) == len(questions["questions"]), "question/answer count mismatch")
    reports = {alias: {"queries": []} for alias in ALIASES}
    answer_summaries, prepared_paths = [], Counter()

    def add(alias, question_id, query):
        query["original_question_id"] = question_id
        reports[alias]["queries"].append(query)

    def reach(alias, question_id, answer, desired, initial):
        require(answer["model"] == alias and answer["initial"] == initial and answer["desired"] == desired,
                "reach metadata disagrees with the frozen question")
        delta = verifier.xor(desired, initial) if initial is not None else desired
        require(answer["target_difference"] == delta, "incorrect initial-state subtraction")
        geometric, prepared = answer["geometric"], answer["prepared"]
        require(geometric["target"] == delta and geometric["n"] == len(delta), "incorrect geometric target")
        result = dict(geometric)
        query = dict(kind="reach", target=desired, result=result)
        if initial is not None:
            query["initial"] = initial
            result.update(initial=initial, desired=desired)
        add(alias, question_id, query)
        require(prepared["target"] == delta and prepared["n"] == len(delta), "incorrect prepared target")
        require(prepared["reachable"] == geometric["reachable"]
                and prepared["witness_count"] == geometric["witness_count"], "prepared reachability/count differs")
        require(prepared["complete_witness_emission"] is True, "prepared witness listing is incomplete")
        claimed = geometric["witnesses"]
        claimed_map = {entry["selection"]: entry for entry in claimed}
        prepared_map = {entry["selection"]: entry for entry in prepared["witnesses"]}
        require(len(claimed_map) == len(claimed) and len(prepared_map) == len(prepared["witnesses"]),
                "duplicate emitted selection")
        require(set(claimed_map) == set(prepared_map), "prepared and geometric complete fibres differ")
        require(len(claimed_map) == geometric["witness_count"], "listing and claimed witness count differ")
        expected_shortest = min((entry["native_word"] for entry in prepared_map.values()),
                                key=lambda value: (len(value), value), default=None)
        require(geometric["shortest_native_word"] == expected_shortest, "prepared shortest-word comparison failed")
        for selection, prepared_witness in prepared_map.items():
            expected = verifier.graph_forward(models[alias], selection, routes[alias][0])
            require(expected["target"] == delta, "prepared witness graph path misses target")
            for field in ("seed", "terminal", "selection", "native_word", "arc_ids"):
                require(prepared_witness[field] == expected[field], "prepared witness path field mismatch: " + field)
            require(prepared_witness["native_word"] == claimed_map[selection]["native_word"],
                    "prepared and geometric native words differ")
            history = dict(kind="history", word=prepared_witness["native_word"], target=desired)
            if initial is not None:
                history["initial"] = initial
            add(alias, question_id, history)
            prepared_paths[alias] += 1
        require(answer["geometric_target_edge_traversals"] == len(delta) * len(models[alias]["states"]),
                "incorrect geometric traversal accounting")
        answer_summaries.append(dict(question_id=question_id, model=alias, n=len(delta),
                                     reachable=geometric["reachable"], witnesses=geometric["witness_count"],
                                     shortest_native_macros=(len(geometric["shortest_native_word"])
                                                             if geometric["reachable"] else None),
                                     all_seams=len(geometric["seams"]),
                                     checked_trace_edges=sum(len(trace["arc_ids"]) for trace in geometric["traces"])))

    for question, record in zip(questions["questions"], records):
        require(record.get("question") == question and record.get("id") == question["id"],
                "reading record differs from the frozen question")
        kind, qid = question["kind"], question["id"]
        if kind == "compare":
            require(set(record["answers"]) == set(ALIASES), "compare did not answer both laws")
            for alias in ALIASES:
                reach(alias, qid, record["answers"][alias], question["target"], question.get("initial"))
        elif kind == "reach":
            alias = question["model"]
            reach(alias, qid, record["answer"], question["target"], question.get("initial"))
        elif kind == "forward":
            add(question["model"], qid, dict(kind="forward", selection=question["selection"], result=record["answer"]))
        elif kind == "compose":
            alias, answer = question["model"], record["answer"]
            require(answer["first"]["selection"] == question["first"]
                    and answer["second"]["selection"] == question["second"], "composition operands changed")
            require(answer["combined"]["selection"] == verifier.xor(question["first"], question["second"]),
                    "composition selection is not XOR of frozen operands")
            combined_result = dict(first=answer["first"], second=answer["second"],
                                   composed=answer["combined"], target_xor=answer["target_xor"])
            add(alias, qid, dict(kind="compose", first=question["first"], second=question["second"], result=combined_result))
            reach(alias, qid, answer["inverse"], answer["combined"]["target"], None)
        else:
            raise verifier.VerificationError("unsupported recorded question kind: " + str(kind))
    return reports, answer_summaries, dict(prepared_paths)


def short_query_result(entry, checked):
    result = checked["result"]
    out = dict(index=checked["index"], original_question_id=entry["original_question_id"],
               kind=checked["kind"], native_replay=checked["native_replay"],
               independently_recomputed_result_sha256=verifier.sha(result))
    if checked["kind"] == "reach":
        out.update(n=result["n"], reachable=result["reachable"], witness_count=result["witness_count"],
                   all_seams=len(result["seams"]),
                   shortest_native_macros=(len(result["shortest_native_word"]) if result["reachable"] else None))
    elif checked["kind"] == "history":
        out.update(n=len(result["selection"]), native_macros=len(result["word"]))
    elif checked["kind"] == "forward":
        out.update(n=len(result["selection"]), native_macros=len(result["native_word"]), target=result["target"])
    else:
        out.update(n=len(result["composed"]["selection"]), target=result["composed"]["target"])
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--expected-question-sha256", default=QUESTION_SHA256)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output or root / "evidence/holdout-audit.json"
    try:
        questions = load(root / "evidence/reader-questions.json")
        reading = load(root / "evidence/reader-results.json")
        freeze_check = check_frozen_inputs(root, questions, reading, args.expected_question_sha256)
        models, sources, routes, derivations, recognition = {}, {}, {}, {}, {}
        expansion_work = {}
        for alias, name in ALIASES.items():
            source = sources[alias] = load(root / "sources" / (name + ".json"))
            model = models[alias] = load(root / "models" / (name + ".json"))
            budget = verifier.Budget(5_000_000, "holdout literal source expansion")
            raw, support, stats = verifier.audit_source(source, budget)
            by_press, by_color, basis = verifier.check_local_graph(source, model, raw, support)
            verifier.check_compilation(source, model, load(root / "evidence" / ("compile-" + name + ".json")), support, stats)
            routes[alias] = (by_press, by_color)
            derivations[alias] = (raw, support, basis)
            recognition[alias] = stats
            expansion_work[alias] = budget.used
        reports, summary, prepared_counts = adapt_reading(questions, reading, models, routes)
        receipts, receipt_files = {}, {}
        for alias, name in ALIASES.items():
            source, model = sources[alias], models[alias]
            raw, support, basis = derivations[alias]
            budget = verifier.Budget(50_000_000, "holdout direct native AST execution")
            finite = verifier.finite_audit(source, model, routes[alias], 8, budget)
            finite_steps = budget.used
            checked = verifier.query_audit(source, model, reports[alias], routes[alias], budget)
            query_steps = budget.used - finite_steps
            short_periods = []
            for n in range(1, 9):
                residues = [offset % n for offset in raw]
                multiplicity = Counter(residues)
                surviving = sorted(i for i, count in multiplicity.items() if count % 2)
                native = verifier.native_history(source["pulse"], n, [0], budget)
                require(native == "".join("1" if i in surviving else "0" for i in range(n)),
                        "primitive residue cancellation differs from native execution")
                graph = verifier.graph_forward(model, "1" + "0" * (n - 1), routes[alias][0])
                require(graph["target"] == native, "short-period primitive macro differs from graph")
                short_periods.append(dict(n=n, primitive_flip_indices_in_execution_order=residues,
                                          primitive_flip_count=len(raw),
                                          surviving_odd_flip_indices=surviving,
                                          native_effect=native))
            per_macro_nodes = macro_node_count(source["pulse"])
            require(budget.used % per_macro_nodes == 0, "native work is not whole fixed macro execution")
            require(finite_steps // per_macro_nodes == sum(n * 2 ** (n - 1) for n in range(1, 9)),
                    "finite audit did not execute every chosen native press")
            receipt = dict(format="q191-holdout-native-audit-model-v1", status="passed", model_alias=alias,
                           source_sha256=verifier.sha(source), model_sha256=verifier.sha(model),
                           question_sha256=verifier.sha(questions), reader_results_sha256=verifier.sha(reading),
                           source_recognition=recognition[alias],
                           all_n_local_certificate=dict(status="passed", literal_offset_sequence=raw,
                                                        odd_support=support, local_basis=basis,
                                                        checked_states=len(model["states"]), checked_arcs=len(model["arcs"])),
                           finite_audits=finite,
                           mapped_query_kinds=dict(Counter(item["kind"] for item in reports[alias]["queries"])),
                           query_checks=[short_query_result(entry, result) for entry, result in
                                         zip(reports[alias]["queries"], checked)],
                           prepared_native_words_checked=prepared_counts.get(alias, 0),
                           short_period_native_macro_audits=short_periods,
                           work=dict(literal_expansion_steps=expansion_work[alias],
                                     native_ast_nodes_per_macro=per_macro_nodes,
                                     primitive_flips_per_macro=len(raw),
                                     finite_native_macro_executions=finite_steps // per_macro_nodes,
                                     query_native_macro_executions=query_steps // per_macro_nodes,
                                     alias_record_native_macro_executions=8,
                                     total_native_macro_executions=budget.used // per_macro_nodes,
                                     total_literal_primitive_flips=(budget.used // per_macro_nodes) * len(raw),
                                     total_native_ast_steps=budget.used))
            detail_path = root / "evidence" / ("native-audit-" + name + ".json")
            detail_path.write_text(json.dumps(receipt, indent=2) + "\n")
            receipts[alias] = receipt
            receipt_files[str(detail_path.relative_to(root))] = file_sha(detail_path)
        # Recheck all inputs after the independent native calculations.
        for path, digest in (freeze_check["frozen_file_hashes"] | freeze_check["observed_input_file_hashes"]).items():
            require(file_sha(root / path) == digest, "input changed during audit: " + path)
        summary_receipt = dict(format="q191-holdout-native-audit-v1", status="passed",
                               timestamp_utc=datetime.now(timezone.utc).isoformat(),
                               audit_script_sha256=file_sha(Path(__file__).resolve()),
                               verifier_sha256=file_sha(root / "verify_native.py"),
                               frozen_input_verification=freeze_check,
                               original_questions_checked=len(questions["questions"]),
                               reachability_fibres_checked=len(summary),
                               reachability_summary=summary,
                               complete_finite_native_selections=sum(sum(row["selections"] for row in item["finite_audits"])
                                                                    for item in receipts.values()),
                               complete_finite_target_fibres=sum(sum(row["targets"] for row in item["finite_audits"])
                                                                for item in receipts.values()),
                               all_heldout_seams_checked=sum(row["all_seams"] for row in summary),
                               all_heldout_trace_edges_checked=sum(row["checked_trace_edges"] for row in summary),
                               geometric_native_witness_words_checked=sum(row["witnesses"] for row in summary),
                               prepared_native_witness_words_checked=sum(prepared_counts.values()),
                               detail_receipt_file_sha256=receipt_files,
                               native_work={alias: receipt["work"] for alias, receipt in receipts.items()},
                               all_inputs_unchanged_after_audit=True,
                               proof_scope="All-n correctness follows from literal AST/local-arc equality and the periodic-port bijection; exhaustive n=1..8 checks are additional finite audits.",
                               remaining_gaps=[])
    except (verifier.VerificationError, verifier.ResourceLimit, KeyError, TypeError, ValueError, OSError) as exc:
        summary_receipt = dict(format="q191-holdout-native-audit-v1", status="failed", reason=str(exc))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary_receipt, indent=2) + "\n")
    keys = ("status", "original_questions_checked", "reachability_fibres_checked", "complete_finite_native_selections",
            "complete_finite_target_fibres", "all_heldout_seams_checked", "all_heldout_trace_edges_checked",
            "geometric_native_witness_words_checked", "prepared_native_witness_words_checked", "reason")
    print(json.dumps({key: summary_receipt[key] for key in keys if key in summary_receipt} | {"receipt": str(output)}, indent=2))
    return 0 if summary_receipt["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
