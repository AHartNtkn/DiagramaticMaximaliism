#!/usr/bin/env python3
"""Recompute the sealed software-agent reader answers from native tables.

Only the Python standard library is used.  Importing this module has no writes.
``verify(base)`` and its alias ``read(base)`` return a deterministic report and
do not write files.  The CLI writes the JSON and Markdown reports unless
``--check-only`` is supplied.  No trial file or discovery implementation is
imported, executed, or changed.
"""

from __future__ import annotations

import argparse
from collections import Counter, deque
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
from itertools import combinations, product
import json
from pathlib import Path
from typing import Any


COMMANDS = ("index", "exchange", "reverse")
Q1_WORD = ("index", "exchange", "index", "reverse", "exchange", "index")
Q2_STARTS = ("M01", "M05")
Q3_STARTS = ("M01", "M04")
RECIPE_P = ("exchange", "reverse")
RECIPE_Q = ("index",)
PATCH_CLASS_COUNTS = [2, 8, 17, 23, 24]
COUNT_KEYS = (
    "pairs_enqueued", "pairs_dequeued", "output_comparisons",
    "matching_pairs_expanded", "action_edges_examined",
)


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


class Checks:
    """Count every comparison and retain exact data for any failed comparison."""

    def __init__(self) -> None:
        self.total = 0
        self.failures: list[dict[str, Any]] = []

    def equal(self, label: str, actual: Any, expected: Any) -> bool:
        self.total += 1
        if actual != expected:
            self.failures.append({"check": label, "actual": actual, "expected": expected})
            return False
        return True

    def true(self, label: str, actual: Any) -> bool:
        return self.equal(label, actual, True)

    def status_since(self, failure_count: int) -> str:
        return "passed" if len(self.failures) == failure_count else "failed"


class NativeMachine:
    """A finite deterministic transition function on native mode identifiers."""

    def __init__(self, specification: dict[str, Any], patched: bool = False) -> None:
        self.states = tuple(specification["states"])
        if len(self.states) != len(set(self.states)):
            raise ValueError("Native state identifiers must be distinct")
        if set(specification["actions"]) != set(COMMANDS):
            raise ValueError("Unexpected native command set")
        self.transitions: dict[str, dict[str, str]] = {}
        for command in COMMANDS:
            destinations = specification["actions"][command]
            if len(destinations) != len(self.states) or not set(destinations) <= set(self.states):
                raise ValueError("Invalid total native transition table: " + command)
            self.transitions[command] = dict(zip(self.states, destinations))
        if set(specification["observations"]) != {"release"}:
            raise ValueError("Unexpected native reading set")
        readings = specification["observations"]["release"]
        if len(readings) != len(self.states) or not set(readings) <= {0, 1}:
            raise ValueError("Invalid native release table")
        self.release = dict(zip(self.states, readings))
        if patched:
            self.release["M02"] = 1

    def execute(self, start: str, word: list[str] | tuple[str, ...]) -> dict[str, Any]:
        states = [start]
        for command in word:
            states.append(self.transitions[command][states[-1]])
        readings = [self.release[state] for state in states]
        return {
            "start": start, "word": list(word), "state_path": states,
            "reading_trace": readings, "final_state": states[-1],
            "final_reading": readings[-1],
        }

    def pair_bfs(self, starts: tuple[str, str]) -> dict[str, Any]:
        """Shortest distinguishing word, or exhaustion of all reachable pairs.

        Queue entries are ordered pairs of native identifiers.  A predecessor
        map stores one minimum-length route to each pair.  A pair need only be
        visited once: a suffix has the same two results each time it is reached.
        The reading is tested before expansion, so the empty word is included.
        At most len(states)**2 ordered pairs can be enqueued.
        """
        queue = deque([starts])
        predecessor: dict[tuple[str, str], tuple[tuple[str, str], str] | None] = {starts: None}
        depths = {starts: 0}
        dequeued: list[tuple[str, str]] = []
        by_depth: Counter[int] = Counter()
        counts = {key: 0 for key in COUNT_KEYS}
        counts["pairs_enqueued"] = 1
        while queue:
            pair = queue.popleft()
            dequeued.append(pair)
            depth = depths[pair]
            by_depth[depth] += 1
            counts["pairs_dequeued"] += 1
            counts["output_comparisons"] += 1
            if self.release[pair[0]] != self.release[pair[1]]:
                reverse_word: list[str] = []
                cursor = pair
                while predecessor[cursor] is not None:
                    previous, command = predecessor[cursor]
                    reverse_word.append(command)
                    cursor = previous
                word = list(reversed(reverse_word))
                left, right = (self.execute(start, word) for start in starts)
                return {
                    "starts": list(starts), "equivalent": False,
                    "shortest_word": word, "shortest_length": len(word),
                    "final_states": list(pair),
                    "final_readings": [self.release[state] for state in pair],
                    "left_execution": left, "right_execution": right,
                    "counts": counts,
                    "dequeued_by_depth": {str(k): v for k, v in sorted(by_depth.items())},
                }
            counts["matching_pairs_expanded"] += 1
            for command in COMMANDS:
                counts["action_edges_examined"] += 1
                destination = tuple(self.transitions[command][state] for state in pair)
                if destination not in predecessor:
                    predecessor[destination] = (pair, command)
                    depths[destination] = depth + 1
                    counts["pairs_enqueued"] += 1
                    queue.append(destination)
        return {
            "starts": list(starts), "equivalent": True,
            "shortest_word": None, "shortest_length": None,
            "final_states": None, "final_readings": None,
            "reachable_native_pairs": [list(pair) for pair in dequeued],
            "counts": counts,
            "dequeued_by_depth": {str(k): v for k, v in sorted(by_depth.items())},
        }


def all_pair_results(machine: NativeMachine) -> dict[tuple[str, str], dict[str, Any]]:
    return {pair: machine.pair_bfs(pair) for pair in combinations(machine.states, 2)}


def exact_partition(states: tuple[str, ...], results: dict[tuple[str, str], dict[str, Any]]) -> list[list[str]]:
    """Partition by the all-word equality established by native pair BFS."""
    parent = {state: state for state in states}

    def root(state: str) -> str:
        while parent[state] != state:
            state = parent[state]
        return state

    for (left, right), result in results.items():
        if result["equivalent"]:
            parent[root(right)] = root(left)
    groups: dict[str, list[str]] = {}
    for state in states:
        groups.setdefault(root(state), []).append(state)
    return list(groups.values())


def aggregate(results: list[dict[str, Any]]) -> dict[str, Any]:
    histogram = Counter(result["shortest_length"] for result in results if not result["equivalent"])
    return {
        "bfs_runs": len(results),
        **{key: sum(result["counts"][key] for result in results) for key in COUNT_KEYS},
        "equivalent_starts": sum(result["equivalent"] for result in results),
        "distinguishable_starts": sum(not result["equivalent"] for result in results),
        "shortest_word_length_histogram": {str(k): v for k, v in sorted(histogram.items())},
    }


def bounded_partitions(machine: NativeMachine, max_depth: int = 4) -> list[dict[str, Any]]:
    """Enumerate every word through max_depth, independently of refinement."""
    signatures: dict[str, list[int]] = {state: [] for state in machine.states}
    rounds = []
    words_checked = 0
    executions_checked = 0
    commands_executed = 0
    for depth in range(max_depth + 1):
        for word in product(COMMANDS, repeat=depth):
            words_checked += 1
            for state in machine.states:
                signatures[state].append(machine.execute(state, word)["final_reading"])
                executions_checked += 1
                commands_executed += len(word)
        groups: dict[tuple[int, ...], list[str]] = {}
        for state in machine.states:
            groups.setdefault(tuple(signatures[state]), []).append(state)
        rounds.append({
            "maximum_word_length": depth, "classes": list(groups.values()),
            "class_count": len(groups), "cumulative_words_enumerated": words_checked,
            "cumulative_native_executions": executions_checked,
            "cumulative_command_transitions": commands_executed,
        })
    return rounds


class SelectedOptionParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.selected: list[str | None] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "option" and "selected" in attributes:
            self.selected.append(attributes.get("value"))


def verify_seals(base: Path, reader: dict[str, Any], checks: Checks) -> dict[str, Any]:
    before = len(checks.failures)
    reader_dir = base / "trial/reader"
    designer_dir = base / "trial/designer"
    seal = read_json(reader_dir / "FIRST-ANSWERS.seal")
    designer_seal = read_json(designer_dir / "SEAL.json")
    rows = []

    def check_hash(label: str, path: Path, expected: str) -> None:
        actual = digest(path) if path.is_file() else None
        passed = checks.equal(label, actual, expected)
        rows.append({"file": path.relative_to(base).as_posix(), "expected_sha256": expected,
                     "actual_sha256": actual, "status": "passed" if passed else "failed"})

    check_hash("reader seal: answer JSON", reader_dir / "FIRST-ANSWERS.json", seal["sha256"])
    check_hash("reader seal: displayed reader", designer_dir / "reader.html", seal["reader_sha256"])
    check_hash("reader seal: calculation script", reader_dir / "first_reading.py", seal["calculation_script_sha256"])
    check_hash("reader answer: displayed reader", designer_dir / "reader.html", reader["source_sha256"])
    checks.equal("reader seal: file basename", Path(seal["file"]).name, "FIRST-ANSWERS.json")
    checks.equal("reader answer: source basename", Path(reader["source"]).name, "reader.html")
    checks.equal("reader seal: no comparison before seal", seal["answer_comparison_before_seal"], False)
    for name, expected in designer_seal["manifest_sha256"].items():
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Unsafe designer manifest path: " + name)
        check_hash("designer manifest: " + name, designer_dir / relative, expected)
    check_hash("designer seal: proposal", designer_dir / designer_seal["proposal_file"], designer_seal["proposal_sha256"])
    check_hash("designer seal: reader", designer_dir / designer_seal["reader_file"], designer_seal["reader_sha256"])
    check_hash("designer seal: discovery engine", base / "discover.py", designer_seal["engine_sha256"])
    checks.true("recorded seal chronology", datetime.fromisoformat(designer_seal["sealed_utc"])
                <= datetime.fromisoformat(reader["recorded_utc"])
                <= datetime.fromisoformat(seal["sealed_utc"]))
    return {
        "status": checks.status_since(before), "hash_comparisons": len(rows),
        "designer_manifest_entries": len(designer_seal["manifest_sha256"]), "hashes": rows,
        "reader_recorded_utc": reader["recorded_utc"], "reader_sealed_utc": seal["sealed_utc"],
        "designer_sealed_utc": designer_seal["sealed_utc"],
        "interpretation": "Current bytes match recorded digests. Recorded timestamps and provenance are not independently authenticated by these hashes.",
    }


def compare_checker_pair(label: str, entry: dict[str, Any], machine: NativeMachine,
                         starts: tuple[str, str], truth: dict[str, Any], checks: Checks) -> dict[str, Any]:
    """Compare semantics; a different tied shortest word is accepted."""
    before = len(checks.failures)
    checks.equal(label + ": starts", entry.get("starts"), list(starts))
    checks.equal(label + ": equivalence", entry.get("equivalent"), truth["equivalent"])
    checks.equal(label + ": minimum length", entry.get("shortest_length"), truth["shortest_length"])
    if truth["equivalent"]:
        for key in ("shortest_word", "shortest_length", "final_states", "final_readings"):
            checks.equal(label + ": equivalent " + key, entry.get(key), None)
        actual_pairs = entry.get("reachable_native_pairs", [])
        checks.equal(label + ": reachable pair multiplicity", len(actual_pairs), len({tuple(x) for x in actual_pairs}))
        checks.equal(label + ": full reachable pair set", sorted(actual_pairs), sorted(truth["reachable_native_pairs"]))
    else:
        word = entry.get("shortest_word")
        valid = isinstance(word, list) and all(command in COMMANDS for command in word)
        checks.true(label + ": legal word", valid)
        if valid:
            executions = [machine.execute(start, word) for start in starts]
            readings = [execution["final_reading"] for execution in executions]
            checks.equal(label + ": witness length", len(word), truth["shortest_length"])
            checks.true(label + ": distinguishing readings", readings[0] != readings[1])
            checks.equal(label + ": final native states", entry.get("final_states"), [x["final_state"] for x in executions])
            checks.equal(label + ": final readings", entry.get("final_readings"), readings)
            checks.equal(label + ": left path and trace", entry.get("left_execution"), executions[0])
            checks.equal(label + ": right path and trace", entry.get("right_execution"), executions[1])
    return {"status": checks.status_since(before), "same_selected_word": entry.get("shortest_word") == truth["shortest_word"]}


def compare_reader_pair(label: str, entry: dict[str, Any], machine: NativeMachine,
                        starts: tuple[str, str], truth: dict[str, Any], checks: Checks,
                        coordinates: dict[str, list[int]] | None = None,
                        class_of: dict[str, int] | None = None,
                        require_starts: bool = True) -> dict[str, Any]:
    before = len(checks.failures)
    if require_starts:
        checks.equal(label + ": starts", entry.get("starts"), list(starts))
    checks.equal(label + ": equivalence", entry.get("equivalent"), truth["equivalent"])
    if truth["equivalent"]:
        checks.equal(label + ": no distinguishing word", entry.get("shortest_word"), None)
        return {"starts": list(starts), "status": checks.status_since(before), "equivalent": True,
                "reachable_native_pairs_exhausted": len(truth["reachable_native_pairs"])}
    word = entry.get("shortest_word")
    valid = isinstance(word, list) and all(command in COMMANDS for command in word)
    checks.true(label + ": legal word", valid)
    if not valid:
        return {"starts": list(starts), "status": "failed", "equivalent": False}
    executions = [machine.execute(start, word) for start in starts]
    finals = [execution["final_state"] for execution in executions]
    readings = [execution["final_reading"] for execution in executions]
    checks.equal(label + ": recorded shortest length", entry.get("shortest_length"), truth["shortest_length"])
    checks.equal(label + ": actual word length", len(word), truth["shortest_length"])
    checks.true(label + ": actual distinguishing readings", readings[0] != readings[1])
    checks.equal(label + ": recorded final readings", entry.get("final_readings"), readings)
    if coordinates is not None:
        checks.equal(label + ": starting coordinates", entry.get("starting_coordinates"), [coordinates[state] for state in starts])
        checks.equal(label + ": final coordinates", entry.get("final_coordinates"), [coordinates[state] for state in finals])
        checks.equal(label + ": final native modes", entry.get("final_modes"), finals)
        checks.equal(label + ": complete mode paths", entry.get("mode_paths"), [execution["state_path"] for execution in executions])
        checks.equal(label + ": complete release traces", entry.get("release_traces"), [execution["reading_trace"] for execution in executions])
    if class_of is not None:
        checks.equal(label + ": final q identifiers", entry.get("final_states"), [class_of[state] for state in finals])
    result = {
        "starts": list(starts), "status": checks.status_since(before), "equivalent": False,
        "reader_word": word, "minimum_length": truth["shortest_length"],
        "independent_word": truth["shortest_word"], "same_selected_word": word == truth["shortest_word"],
        "final_modes": finals, "final_readings": readings,
        "mode_paths": [execution["state_path"] for execution in executions],
        "release_traces": [execution["reading_trace"] for execution in executions],
    }
    if coordinates is not None:
        result["starting_coordinates"] = [coordinates[state] for state in starts]
        result["final_coordinates"] = [coordinates[state] for state in finals]
        result["coordinate_paths"] = [[coordinates[state] for state in execution["state_path"]] for execution in executions]
    return result


def verify_factor(base: Path, discovery: dict[str, Any], patched_spec: dict[str, Any],
                  machine: NativeMachine, checks: Checks) -> dict[str, Any]:
    before = len(checks.failures)
    parser = SelectedOptionParser()
    parser.feed((base / "trial/designer/reader.html").read_text(encoding="utf-8"))
    checks.equal("reader default factor", parser.selected, ["18"])
    checks.equal("patched discovery native model", discovery["native"], patched_spec)
    checks.equal("patched_native.json exact one-entry patch", read_json(base / "trial/designer/patched_native.json"), patched_spec)
    factor = discovery["product_factors"][18]
    checks.equal("F18 relation identifiers", factor["congruences"], [14, 21])
    checks.equal("F18 dimensions", [len(factor["row_classes"]), len(factor["column_classes"])], [6, 4])
    coordinates = factor["source_coordinates"]
    checks.equal("F18 coordinate source identifiers", sorted(coordinates), sorted(machine.states))
    checks.equal("F18 coordinates are bijective", sorted(tuple(x) for x in coordinates.values()), list(product(range(6), range(4))))
    checks.equal("patched quotient singleton classes", discovery["quotient"]["classes"], [[state] for state in machine.states])
    unit_of = discovery["quotient"]["source_to_unit"]
    transition_rows = []
    for state in machine.states:
        row, column = coordinates[state]
        unit = unit_of[state]
        checks.equal("F18 cell identity " + state, factor["cells"][row][column], unit)
        checks.equal("F18 unit coordinate " + state, factor["unit_coordinates"][unit], [row, column])
        checks.true("F18 row membership " + state, unit in factor["row_classes"][row])
        checks.true("F18 column membership " + state, unit in factor["column_classes"][column])
        checks.equal("F18 release " + state, factor["joint_observation_decoder"]["release"][row][column], machine.release[state])
        for command in COMMANDS:
            destination = machine.transitions[command][state]
            projected = [factor["row_actions"][command][row], factor["column_actions"][command][column]]
            passed = checks.equal("F18 transition " + state + "/" + command, projected, coordinates[destination])
            transition_rows.append({"start": state, "command": command, "destination": destination,
                                    "destination_coordinates": projected, "status": "passed" if passed else "failed"})
    return {
        "status": checks.status_since(before), "factor": "F18", "relations": [14, 21],
        "dimensions": [6, 4], "native_coordinate_identities_checked": len(machine.states),
        "release_entries_checked": len(machine.states), "native_transitions_checked": len(transition_rows),
        "source_coordinates": coordinates, "transition_checks": transition_rows,
        "certificate_geometry_choice": discovery["geometry"]["chosen_factor"],
        "choice_note": "The HTML default is F18. The discovery certificate's deterministic choice is F00; these are separately labelled choices.",
    }


def verify(base: str | Path | None = None) -> dict[str, Any]:
    """Read existing artifacts and return verification evidence without writes."""
    base = Path(base).resolve() if base is not None else Path(__file__).resolve().parent
    checks = Checks()
    protected = sorted(path for path in (base / "trial").rglob("*") if path.is_file())
    protected += [base / "discover.py", base / "DISCOVERY-GUIDE-FROZEN.md"]
    protected_before = {path.relative_to(base).as_posix(): digest(path) for path in protected}
    source = read_json(base / "trial/source/native.json")
    reader = read_json(base / "trial/reader/FIRST-ANSWERS.json")
    checker = read_json(base / "trial/designer/checker/native_checker_results.json")
    discovery = read_json(base / "trial/designer/patched_discovery.json")
    checks.equal("native mode identifiers", source["states"], ["M%02d" % i for i in range(1, 25)])
    original = NativeMachine(source)
    patched = NativeMachine(source, patched=True)
    patched_spec = json.loads(json.dumps(source))
    patched_spec["observations"]["release"][source["states"].index("M02")] = 1
    checks.equal("single changed output", [state for state in original.states if original.release[state] != patched.release[state]], ["M02"])
    seals = verify_seals(base, reader, checks)
    checks.equal("reader provenance record kind", reader["record_kind"], "Software-agent first reading before answer-sheet comparison")
    checks.equal("reader provenance answer sheet not consulted", reader["answer_sheet_consulted"], False)
    checks.equal("reader provenance derivation/checker not imported", reader["derivation_or_checker_code_imported"], False)
    checks.true("reader provenance explicit software-only limitation", any("software-agent" in item.lower() and "human" in item.lower() for item in reader["limitations"]))
    checks.equal("reader selected factor declaration", reader["selected_factor"], "F18 (default), R14 x R21, 6 x 4")
    factor = verify_factor(base, discovery, patched_spec, patched, checks)
    coordinates = factor["source_coordinates"]

    original_pairs = all_pair_results(original)
    patched_pairs = all_pair_results(patched)
    original_partition = exact_partition(original.states, original_pairs)
    patched_partition = exact_partition(patched.states, patched_pairs)
    class_of = {state: index for index, block in enumerate(original_partition) for state in block}
    checks.equal("original native predictive class count", len(original_partition), 6)
    checks.equal("patched native predictive class count", len(patched_partition), 24)
    q_actions = {command: [] for command in COMMANDS}
    q_readings = []
    for index, block in enumerate(original_partition):
        q_readings.append(original.release[block[0]])
        checks.equal("original q%d constant release" % index, len({original.release[state] for state in block}), 1)
        for command in COMMANDS:
            destinations = {class_of[original.transitions[command][state]] for state in block}
            checks.equal("original q%d action congruence %s" % (index, command), len(destinations), 1)
            q_actions[command].append(next(iter(destinations)))

    first = len(checks.failures)
    q1 = original.execute("M17", Q1_WORD)
    q1_answer = reader["q1"]
    for reader_key, native_key in (("start", "start"), ("word", "word"), ("mode_path", "state_path"),
                                  ("release_trace", "reading_trace"), ("final_mode", "final_state")):
        checks.equal("reader q1 " + reader_key, q1_answer.get(reader_key), q1[native_key])
    checks.equal("checker q1 execution", checker["q1_original"], q1)
    q1_report = {"status": checks.status_since(first), **q1}

    checks.equal("reader q2 starting classes", reader["q2"].get("starting_classes"), ["q%d" % class_of[state] for state in Q2_STARTS])
    q2_report = compare_reader_pair("reader original q2", reader["q2"], original, Q2_STARTS, original_pairs[Q2_STARTS], checks)
    q2_report["native_pair_certificate"] = original_pairs[Q2_STARTS]
    checks.equal("reader q3 starting classes", reader["q3"].get("starting_classes"), ["q%d" % class_of[state] for state in Q3_STARTS])
    q3_report = compare_reader_pair("reader original q3", reader["q3"], original, Q3_STARTS, original_pairs[Q3_STARTS], checks, class_of=class_of)
    for name, starts in (("q2", Q2_STARTS), ("q3", Q3_STARTS)):
        compare_checker_pair("checker original " + name, checker[name + "_original"], original, starts, original_pairs[starts], checks)

    q4_first = len(checks.failures)
    q4 = reader["q4"]
    checks.equal("reader q4 recipe P", q4["P"], list(RECIPE_P))
    checks.equal("reader q4 recipe Q", q4["Q"], list(RECIPE_Q))
    checks.equal("checker q4 recipe P", checker["q4_original"]["recipe_p"], list(RECIPE_P))
    checks.equal("checker q4 recipe Q", checker["q4_original"]["recipe_q"], list(RECIPE_Q))
    checker_q4_rows = {row["starting_mode"]: row for row in checker["q4_original"]["rows"]}
    checks.equal("checker q4 one row per native start", len(checker["q4_original"]["rows"]), len(original.states))
    checks.equal("checker q4 native start set", sorted(checker_q4_rows), sorted(original.states))
    native_q4 = []
    q4_pair_results = []
    for state in original.states:
        p_run, q_run = (original.execute(state, recipe) for recipe in (RECIPE_P, RECIPE_Q))
        starts = (p_run["final_state"], q_run["final_state"])
        truth = original.pair_bfs(starts)
        q4_pair_results.append(truth)
        row = checker_q4_rows[state]
        checks.equal("checker q4 P path " + state, row["recipe_p"], p_run)
        checks.equal("checker q4 Q path " + state, row["recipe_q"], q_run)
        immediate = p_run["final_reading"] == q_run["final_reading"]
        checks.equal("checker q4 immediate " + state, row["immediate_readings_equal"], immediate)
        compare_checker_pair("checker q4 continuation " + state, row["continuation_comparison"], original, starts, truth, checks)
        native_q4.append({"starting_mode": state, "starting_class": "q%d" % class_of[state],
                          "recipe_p": p_run, "recipe_q": q_run, "immediate_equal": immediate,
                          "continuation_comparison": truth})
    immediate_everywhere = all(row["immediate_equal"] for row in native_q4)
    continuations_everywhere = all(row["equivalent"] for row in q4_pair_results)
    checks.equal("reader q4 universal immediate result", q4["same_immediate_release_for_every_start"], immediate_everywhere)
    checks.equal("reader q4 universal continuation result", q4["same_release_for_every_start_and_continuation"], continuations_everywhere)
    checks.equal("checker q4 universal immediate result", checker["q4_original"]["all_immediate_readings_equal"], immediate_everywhere)
    checks.equal("checker q4 universal continuation result", checker["q4_original"]["all_continuations_equal_at_every_start"], continuations_everywhere)
    q4_class_rows = q4["all_starting_classes"]
    checks.equal("reader q4 number of class rows", len(q4_class_rows), len(original_partition))
    checks.equal("reader q4 class set", sorted(row["starting_class"] for row in q4_class_rows), ["q%d" % i for i in range(len(original_partition))])
    class_report = []
    for row in q4_class_rows:
        index = int(row["starting_class"][1:])
        representative = row["example_start"]
        checks.true("reader q4 example membership " + row["starting_class"], representative in original_partition[index])
        p_final = original.execute(representative, RECIPE_P)["final_state"]
        q_final = original.execute(representative, RECIPE_Q)["final_state"]
        checks.equal("reader q4 P class " + row["starting_class"], row["P_final_class"], "q%d" % class_of[p_final])
        checks.equal("reader q4 Q class " + row["starting_class"], row["Q_final_class"], "q%d" % class_of[q_final])
        checks.equal("reader q4 immediate readings " + row["starting_class"], row["immediate_readings"], [original.release[p_final], original.release[q_final]])
        class_verifications = []
        for state in original_partition[index]:
            p_mode = original.execute(state, RECIPE_P)["final_state"]
            q_mode = original.execute(state, RECIPE_Q)["final_state"]
            truth = next(item for item in native_q4 if item["starting_mode"] == state)["continuation_comparison"]
            verified = compare_reader_pair("reader q4 class witness at " + state, row["continuation_witness"], original,
                                           (p_mode, q_mode), truth, checks, class_of=class_of, require_starts=False)
            class_verifications.append(verified)
        class_report.append({"starting_class": row["starting_class"], "native_members": original_partition[index],
                             "reader_continuation": row["continuation_witness"]["shortest_word"],
                             "native_member_verifications": class_verifications})
    example = q4["example_start"]
    example_word = q4["shortest_additional_word_for_example"]
    example_row = next(row for row in native_q4 if row["starting_mode"] == example)
    example_readings = [original.execute(example_row[key]["final_state"], example_word)["final_reading"] for key in ("recipe_p", "recipe_q")]
    checks.equal("reader q4 headline example readings", q4["readings_after_example_continuation_P_then_Q"], example_readings)
    checks.true("reader q4 headline example distinguishes", example_readings[0] != example_readings[1])
    checks.equal("reader q4 headline example shortest length", len(example_word), example_row["continuation_comparison"]["shortest_length"])
    q4_report = {"status": checks.status_since(q4_first), "native_starts_checked": len(native_q4),
                 "immediate_equal_starts": sum(row["immediate_equal"] for row in native_q4),
                 "distinguishable_continuation_starts": sum(not row["equivalent"] for row in q4_pair_results),
                 "class_witnesses_checked": len(class_report), "class_rows": class_report,
                 "all_native_rows": native_q4}

    changed = reader["changed_rule"]
    changed_named = {}
    for name, starts in (("q2", Q2_STARTS), ("q3", Q3_STARTS)):
        changed_named[name] = compare_reader_pair("reader patched " + name, changed[name], patched, starts,
                                                 patched_pairs[starts], checks, coordinates=coordinates)
        compare_checker_pair("checker patched " + name, checker[name + "_changed"], patched, starts, patched_pairs[starts], checks)
    pair_first = len(checks.failures)
    entries = changed["all_distinct_pair_witnesses"]
    supplied_pairs = [tuple(entry["starts"]) for entry in entries]
    checks.equal("reader patched pair count", len(entries), 276)
    checks.equal("reader patched pair uniqueness", len(set(supplied_pairs)), len(entries))
    checks.equal("reader patched exact unordered pair set", sorted(supplied_pairs), sorted(patched_pairs))
    pair_rows = []
    for entry in entries:
        starts = tuple(entry["starts"])
        if starts not in patched_pairs:
            continue
        pair_rows.append(compare_reader_pair("reader patched pair " + "/".join(starts), entry, patched,
                                             starts, patched_pairs[starts], checks, coordinates=coordinates))
    patch_counts = aggregate(list(patched_pairs.values()))
    equivalent_pairs = [list(pair) for pair, result in patched_pairs.items() if result["equivalent"]]
    checks.equal("reader patched declared total", changed["total_distinct_start_pairs"], len(patched_pairs))
    checks.equal("reader patched declared distinguished", changed["distinguished_start_pairs"], patch_counts["distinguishable_starts"])
    checks.equal("reader patched equivalent pair list", changed["distinct_equivalent_start_pairs"], equivalent_pairs)
    checks.equal("reader patched shortest length histogram", changed["shortest_distinguishing_length_histogram"], patch_counts["shortest_word_length_histogram"])
    pair_report = {"status": checks.status_since(pair_first), "expected_distinct_pairs": len(patched_pairs),
                   "recorded_distinct_pairs": len(entries), "verified_pair_witnesses": sum(row["status"] == "passed" for row in pair_rows),
                   "equivalent_distinct_pairs": equivalent_pairs, "shortest_length_histogram": patch_counts["shortest_word_length_histogram"],
                   "all_pair_verifications": pair_rows}

    bounded_first = len(checks.failures)
    bounded = bounded_partitions(patched)
    reader_bounded = changed["partitions_by_maximum_word_length"]
    checks.equal("reader bounded partition rows", len(reader_bounded), len(bounded))
    checks.equal("independent bounded counts", [row["class_count"] for row in bounded], PATCH_CLASS_COUNTS)
    for expected, entry in zip(bounded, reader_bounded):
        depth = expected["maximum_word_length"]
        for key in ("maximum_word_length", "classes", "class_count"):
            checks.equal("reader bounded depth %d %s" % (depth, key), entry.get(key), expected[key])
        groups = {state: index for index, block in enumerate(expected["classes"]) for state in block}
        for starts, truth in patched_pairs.items():
            agrees_bounded = truth["equivalent"] or truth["shortest_length"] > depth
            checks.equal("bounded/BFS depth %d %s/%s" % (depth, *starts), groups[starts[0]] == groups[starts[1]], agrees_bounded)
    checks.equal("bounded depth 4 equals exact all-word partition", bounded[-1]["classes"], patched_partition)
    bounded_report = {"status": checks.status_since(bounded_first), "method": "Direct enumeration of all 121 words of lengths 0 through 4, with native execution from each of 24 starts.",
                      "class_counts": [row["class_count"] for row in bounded], "rounds": bounded}

    checker_first = len(checks.failures)
    checker_reports = {}
    checker_tied_alternatives = 0
    for name, machine, results, partition in (("original_all_distinct_pairs", original, original_pairs, original_partition),
                                               ("changed_all_distinct_pairs", patched, patched_pairs, patched_partition)):
        section = checker[name]
        rows = section["pair_results"]
        keys = [tuple(row["starts"]) for row in rows]
        checks.equal("checker " + name + " count", len(rows), len(results))
        checks.equal("checker " + name + " unique pairs", len(set(keys)), len(rows))
        checks.equal("checker " + name + " exact pair set", sorted(keys), sorted(results))
        checks.equal("checker " + name + " partition", section["partition"], partition)
        checks.equal("checker " + name + " equivalent pairs", section["equivalent_distinct_pairs"],
                     [list(pair) for pair, result in results.items() if result["equivalent"]])
        statuses = []
        for row in rows:
            starts = tuple(row["starts"])
            if starts not in results:
                continue
            result = compare_checker_pair("checker " + name + " " + "/".join(starts), row, machine, starts, results[starts], checks)
            statuses.append(result)
            checker_tied_alternatives += int(result["status"] == "passed" and not result["same_selected_word"])
        counts = aggregate(list(results.values()))
        for key in ("bfs_runs", "equivalent_starts", "distinguishable_starts", "shortest_word_length_histogram"):
            checks.equal("checker " + name + " semantic count " + key, section["counts"][key], counts[key])
        checker_reports[name] = {"pairs_checked": len(statuses), "pairs_passed": sum(row["status"] == "passed" for row in statuses),
                                 "partition": partition, "independent_bfs_counts": counts,
                                 "checker_recorded_bfs_counts": section["counts"]}
    # Counts are algorithm/tie dependent.  They are reported, not used to reject
    # a semantically correct minimal witness chosen from a different tie.
    all_results = list(original_pairs.values()) + list(patched_pairs.values()) + q4_pair_results
    bfs_totals = aggregate(all_results)
    checker_report = {"status": checks.status_since(checker_first), "semantic_policy": "Every reported word is executed independently; minimum length is compared with native BFS. Equality of tied shortest words is not required.",
                      "all_pairs": checker_reports, "q4_native_rows_checked": len(native_q4),
                      "valid_alternative_tied_words": checker_tied_alternatives,
                      "independent_bfs_totals": {key: bfs_totals[key] for key in ("bfs_runs", *COUNT_KEYS)},
                      "checker_recorded_bfs_totals": checker["total_bfs_counts"]}

    protected_after = {path.relative_to(base).as_posix(): digest(path) for path in protected}
    checks.equal("protected trial/engine/guide bytes unchanged during verification", protected_after, protected_before)
    report = {
        "schema": "q187-02.reader-comparison.v1", "status": "passed" if not checks.failures else "failed",
        "passed": not checks.failures,
        "checks": {"total": checks.total, "passed": checks.total - len(checks.failures), "failed": len(checks.failures)},
        "failures": checks.failures,
        "inputs": {name: digest(base / name) for name in (
            "trial/source/native.json", "trial/source/BRIEF.md", "trial/reader/FIRST-ANSWERS.json",
            "trial/reader/FIRST-ANSWERS.seal", "trial/designer/SEAL.json",
            "trial/designer/checker/native_checker_results.json", "trial/designer/patched_discovery.json",
            "trial/designer/reader.html")},
        "provenance": {"reader_kind": "software-agent only", "human_participant_count": 0,
                       "answer_sheet_consulted_before_reader_seal": reader["answer_sheet_consulted"],
                       "derivation_or_checker_code_imported_by_reader": reader["derivation_or_checker_code_imported"],
                       "reader_source": reader["source"], "reader_method": reader["method"],
                       "reader_limitations": reader["limitations"],
                       "evidence_scope": "This verifies recorded software-agent answers against exact native tables. It supplies no human perception, usability, reading-time, full-page browser, or printed-legibility measurement.",
                       "comparator_imports_project_code": False},
        "seals": seals, "patched_law": {"mode": "M02", "original_release": original.release["M02"],
                                           "patched_release": patched.release["M02"], "changed_output_entries": 1,
                                           "changed_transition_entries": 0},
        "original_predictive_partition": original_partition,
        "original_induced_q_actions": q_actions, "original_induced_q_readings": q_readings,
        "q1_original": q1_report, "q2_original": q2_report, "q3_original": q3_report,
        "q4_original": q4_report, "q2_patched": changed_named["q2"], "q3_patched": changed_named["q3"],
        "default_f18": factor, "patched_all_distinct_pairs": pair_report,
        "bounded_word_partitions": bounded_report, "checker_comparison": checker_report,
        "protected_files_unchanged": protected_after == protected_before,
        "protected_files_checked": len(protected_before),
        "reproduce": "python verify_reader_comparison.py --check-only",
        "proof_scope": "FIFO search exhausts reachable ordered native-state pairs or returns the first unequal readings. Repeated pairs admit identical suffix behavior, so pruning preserves all-word equivalence and minimum distinguishing length.",
    }
    return report


def read(base: str | Path | None = None) -> dict[str, Any]:
    """Read-only public alias for integration with the global verifier."""
    return verify(base)


def markdown_report(report: dict[str, Any]) -> str:
    q1 = report["q1_original"]
    q2 = report["q2_original"]
    q3 = report["q3_original"]
    q4 = report["q4_original"]
    patch2 = report["q2_patched"]
    patch3 = report["q3_patched"]
    all_pairs = report["patched_all_distinct_pairs"]
    bounds = report["bounded_word_partitions"]
    checker = report["checker_comparison"]
    seals = report["seals"]
    checks = report["checks"]
    lines = [
        "# Sealed software-agent reader comparison", "",
        f"**Status: {report['status']}.** {checks['passed']} of {checks['total']} comparisons passed; {checks['failed']} failed.", "",
        "## Provenance and scope", "",
        "The first answers are from one software-agent reader. There are no human participants in this evidence. The reader record states that it used the displayed reader HTML, rendered SVGs, literal transcriptions, and finite arithmetic before consulting the answer sheet or checker. The comparator treats that provenance as the recorded account, not an independently authenticated account of prior access.", "",
        "This comparison independently executes the native transition and release tables. It imports no project derivation, reader calculation, or checker code. Original release is used for Q1–Q4. The patched model changes only release(M02) from 0 to 1.", "",
        "Human perception, reading speed, usability, full HTML pagination, dropdown operation, and printed legibility remain unmeasured by this reader record.", "",
        "## Seals", "",
        f"{seals['hash_comparisons']} SHA256 comparisons passed, including all {seals['designer_manifest_entries']} designer manifest entries, the answer JSON, displayed reader, reader calculation script, proposal, and discovery engine. The recorded chronology places the designer seal before the first-answer record and the first-answer record before its seal. Hash agreement verifies current byte identity with recorded digests; it does not authenticate the provenance or timestamps.", "",
        f"The verification checked {report['protected_files_checked']} protected trial, engine, and frozen-guide files before and after computation. Their bytes were unchanged.", "",
        "## Original law", "",
        f"**Q1:** final mode `{q1['final_state']}`. Mode path: `{' → '.join(q1['state_path'])}`. Complete release trace: `{q1['reading_trace']}`.", "",
        f"**Q2:** M01 and M05 are equivalent for every finite word. Native paired-state BFS exhausted {q2['reachable_native_pairs_exhausted']} reachable ordered pairs, compared equal release at every pair, and examined {q2['native_pair_certificate']['counts']['action_edges_examined']} command edges. Exhaustion supplies the finite proof for every suffix.", "",
        f"**Q3:** M01 and M04 are distinguishable by `{' '.join(q3['reader_word'])}`, minimum length {q3['minimum_length']}, ending at `{q3['final_modes']}` with readings `{q3['final_readings']}`. The empty word gives equal readings.", "",
        f"**Q4:** P = `exchange reverse`; Q = `index`. Immediate readings agree at all {q4['immediate_equal_starts']} native starts. A continuation distinguishes the recipe results at all {q4['distinguishable_continuation_starts']} starts. The {q4['class_witnesses_checked']} recorded class witnesses were checked separately at every native member, for 24 checks of minimum continuation length, endpoint class, and final readings.", "",
        "| Starting class | Native members | Recorded shortest continuation | Final readings, P then Q |",
        "|---|---|---|---|",
    ]
    for row in q4["class_rows"]:
        witness = row["native_member_verifications"][0]
        lines.append(f"| {row['starting_class']} | {', '.join(row['native_members'])} | {' '.join(row['reader_continuation'])} | {witness['final_readings']} |")
    lines.extend([
        "", "## Patched law", "",
        f"**Q2:** `{' '.join(patch2['reader_word'])}` is shortest, length {patch2['minimum_length']}. Endpoints are `{patch2['final_modes']}`, readings `{patch2['final_readings']}`, and F18 endpoint coordinates `{patch2['final_coordinates']}`.", "",
        f"The M01 path is `{' → '.join(patch2['mode_paths'][0])}`, with release trace `{patch2['release_traces'][0]}`. The M05 path is `{' → '.join(patch2['mode_paths'][1])}`, with release trace `{patch2['release_traces'][1]}`.", "",
        f"**Q3:** `{' '.join(patch3['reader_word'])}` is shortest, length {patch3['minimum_length']}, with endpoints `{patch3['final_modes']}` and readings `{patch3['final_readings']}`.", "",
        f"All {all_pairs['verified_pair_witnesses']} of {all_pairs['expected_distinct_pairs']} unordered pairs of distinct native modes have valid recorded minimum-length witnesses. There are {len(all_pairs['equivalent_distinct_pairs'])} distinct equivalent pairs. Every recorded starting coordinate, endpoint coordinate, native endpoint, complete mode path, and complete release trace was independently checked.", "",
        "| Minimum distinguishing length | Unordered native-mode pairs |", "|---|---:|",
    ])
    for length, count in all_pairs["shortest_length_histogram"].items():
        lines.append(f"| {length} | {count} |")
    longest = [row for row in all_pairs["all_pair_verifications"] if row["minimum_length"] == 4]
    if longest:
        witness = longest[0]
        lines.extend(["", f"The unique length-4 pair is `{witness['starts']}`, with recorded witness `{' '.join(witness['reader_word'])}`, native endpoints `{witness['final_modes']}`, and readings `{witness['final_readings']}`."])
    lines.extend([
        "", "## Bounded-word partitions", "",
        "The comparator enumerated all words directly rather than importing or rerunning the reader's refinement procedure. Each bounded partition was also checked against all 276 native BFS minimum lengths.", "",
        "| Maximum word length | Words enumerated through that length | Equivalence classes |",
        "|---|---:|---:|",
    ])
    for row in bounds["rounds"]:
        lines.append(f"| {row['maximum_word_length']} | {row['cumulative_words_enumerated']} | {row['class_count']} |")
    last = bounds["rounds"][-1]
    lines.extend([
        "", f"This used {last['cumulative_native_executions']} native executions and {last['cumulative_command_transitions']} command transitions. At depth 4, every class is a singleton and the bounded partition equals the exact all-word partition.", "",
        "## Default F18 coordinates", "",
        "The HTML selects F18, the 6 × 4 product of R14 and R21. Its 24 native-mode coordinates, 24 release entries, and all 72 command transitions agree with the patched native model. The reader's stored coordinates are checked against this certified factor. The discovery JSON's deterministic geometry choice is F00; the displayed reader's explicitly selected default is F18. These are distinct labelled choices.", "",
        "## Independent checker comparison", "",
        "The comparator checked the native checker's Q1 path, original and patched Q2/Q3, all 24 Q4 native starts, all 276 original unordered pairs, and all 276 patched unordered pairs. For each witness it re-executed the checker's selected word and compared its length with independent BFS. A different tied minimum-length word would pass; equality of selected words is not a correctness condition.", "",
        f"The checker all-pair comparisons passed for 552 pairs. Original-law results have 36 equivalent distinct pairs and 240 distinguished pairs; the six original predictive classes have four members each. The patched law distinguishes all 276 pairs. There were {checker['valid_alternative_tied_words']} different tied words in the actual checker all-pair records.", "",
        "BFS operation counts are reported as execution measurements, separate from semantic checks:", "",
        "| Measurement | Independent comparator | Sealed native checker |", "|---|---:|---:|",
    ])
    for key, value in checker["independent_bfs_totals"].items():
        lines.append(f"| {key} | {value} | {checker['checker_recorded_bfs_totals'][key]} |")
    lines.extend([
        "", "Q2 and Q3 reuse the all-pair search results. The 576 BFS searches are 276 original pairs, 276 patched pairs, and 24 Q4 continuation pairs. Witness ties may change traversal counts without changing correctness.", "",
        "## Reproduction and files", "",
        "Run `python verify_reader_comparison.py --check-only` to recompute without report writes. Run `python verify_reader_comparison.py` to write `evidence/reader-comparison.json` and this Markdown report. The importable `verify(base=None)` and `read(base=None)` functions return the report without writing files.", "",
        "The JSON report gives every checked pair's witness, minimum length, native paths, release traces, and F18 coordinate paths; all 24 Q4 native computations; all bounded partitions; and every seal hash comparison.", "",
    ])
    if report["failures"]:
        lines.extend(["## Failed comparisons", "", "```json", json.dumps(report["failures"], indent=2), "```", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--check-only", action="store_true", help="Recompute and print status without writing reports")
    args = parser.parse_args(argv)
    report = verify(args.base)
    if not args.check_only:
        evidence = args.base / "evidence"
        evidence.mkdir(parents=True, exist_ok=True)
        (evidence / "reader-comparison.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (evidence / "reader-comparison.md").write_text(markdown_report(report), encoding="utf-8")
    print(json.dumps({"status": report["status"], "checks": report["checks"],
                      "reader_pair_witnesses_verified": report["patched_all_distinct_pairs"]["verified_pair_witnesses"],
                      "bounded_class_counts": report["bounded_word_partitions"]["class_counts"],
                      "protected_files_unchanged": report["protected_files_unchanged"],
                      "failures": report["failures"]}, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
