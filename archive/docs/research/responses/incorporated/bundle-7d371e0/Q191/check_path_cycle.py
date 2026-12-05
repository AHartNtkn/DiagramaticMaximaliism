#!/usr/bin/env python3
"""Check the user's disclosed path/cycle control using one fixed local graph.

This is a boundary-control adapter, not evidence of independent discovery.
Compile Flip(0); Flip(1) exactly once, before evaluating any n or target. The
reader functions below use only that graph. Independent checks execute native
edge flips and enumerate their complete finite selection fibres.

For every n >= 1, the path adapter uses n tiles with u[-1] = u[n-1] = 0.
Its native selection has only n-1 bits, u[0] through u[n-2]. Local incidence
gives t[i] = u[i-1] XOR u[i], so induction gives

    u[i] = XOR(t[0], ..., t[i]).

The final padded press is zero exactly when the target parity is even. Thus
every even target has one selection, every odd target has none, and n=1 has
only the empty native word reaching target 0.

For a cycle of length n >= 3, start with u[-1] = s and require the terminal
port to equal s. The same induction gives u[i] = s XOR XOR(t[0], ..., t[i]).
Closure holds exactly when target parity is even. Its two choices of s give
complementary selections, each of which is retained. No cycles are identified
under rotation.

The exhaustive finite run checks n=1..8 for paths and n=3..8 for cycles.
These checks supplement the preceding proof; they do not establish the
unbounded statement by extrapolation.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import datetime
import hashlib
import itertools
import json
from pathlib import Path

from compile_model import compile_source, digest
from read_model import read_target, trace_seed, validate_graph


ROOT = Path(__file__).resolve().parent
CONTROL_SOURCE = {
    "name": "Disclosed pair-flip control",
    "family": "cyclic-register-pulse-v1",
    "description": "The user-disclosed adjacent pair flip; used only to check boundary and witness semantics.",
    "pulse": {
        "op": "seq",
        "args": [
            {"op": "flip", "offset": 0},
            {"op": "flip", "offset": 1},
        ],
    },
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def binary_words(length):
    for row in itertools.product("01", repeat=length):
        yield "".join(row)


def word_history(selection):
    return [i for i, bit in enumerate(selection) if bit == "1"]


def native_history(n, history, cyclic):
    """Run literal endpoint flips; this function has no graph or compiler access."""
    edge_count = n if cyclic else n - 1
    require(n >= (3 if cyclic else 1), "native domain error")
    state = [0] * n
    for edge in history:
        require(type(edge) is int and 0 <= edge < edge_count, "invalid native edge")
        state[edge] ^= 1
        state[(edge + 1) % n if cyclic else edge + 1] ^= 1
    return "".join(map(str, state))


def native_fibres(n, cyclic):
    """Independent finite expansion, used exclusively as an audit oracle."""
    fibres = defaultdict(set)
    edge_count = n if cyclic else n - 1
    primitive_flip_count = 0
    for selection in binary_words(edge_count):
        history = word_history(selection)
        fibres[native_history(n, history, cyclic)].add(selection)
        primitive_flip_count += 2 * len(history)
    return fibres, primitive_flip_count


def read_path(model, target, routes):
    """Read fixed graph arcs with zero endpoint ports; no prefix solver is used."""
    require(model["history_width"] == 1 and model["target_shift"] == "0", "wrong control tile")
    trace = trace_seed(model, target, 0, routes)
    accepted = trace["terminal"] == 0
    selection = trace["selection"][:-1] if accepted else None
    if accepted:
        require(trace["selection"][-1] == "0", "last path press must be padded zero")
    history = word_history(selection) if accepted else None
    return {
        "n": len(target),
        "target": target,
        "reachable": accepted,
        "witness_count": int(accepted),
        "selection": selection,
        "native_word": history,
        "trace": trace,
        "graph_arc_steps": len(target),
        "emitted_native_indices": len(history) if accepted else 0,
    }


def independent_prefix_check(target):
    """The disclosed formula is an audit comparison, never the graph reader."""
    parity = 0
    prefixes = []
    for bit in target:
        parity ^= int(bit)
        prefixes.append(str(parity))
    return parity, "".join(prefixes[:-1])


def frozen_file_hashes():
    freeze = json.loads((ROOT / "evidence/method-freeze.json").read_text())
    actual = {}
    for name, expected in freeze["files"].items():
        value = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(value == expected, f"frozen method file changed: {name}")
        actual[name] = value
    return actual


def audit_family(model, routes, cyclic, sizes):
    rows = []
    transcript = hashlib.sha256()
    for n in sizes:
        fibres, primitive_flips = native_fibres(n, cyclic)
        reachable = 0
        all_witnesses = 0
        emitted_indices = 0
        longest_shortest_word = 0
        for target in binary_words(n):
            parity, prefix_selection = independent_prefix_check(target)
            if cyclic:
                reading = read_target(model, target, include_traces=False)
                selections = {entry["selection"] for entry in reading["witnesses"]}
                require(reading["witness_count"] == len(selections), "duplicate cycle witnesses")
                require(reading["witness_count"] == (0 if parity else 2), "cycle parity/count discrepancy")
                if selections:
                    one, other = sorted(selections)
                    require(other == "".join(str(1 - int(bit)) for bit in one), "cycle witnesses not complementary")
                    expected_cost = min(one.count("1"), n - one.count("1"))
                    require(len(reading["shortest_native_word"]) == expected_cost, "cycle minimum native cost discrepancy")
            else:
                reading = read_path(model, target, routes)
                selections = {reading["selection"]} if reading["reachable"] else set()
                require(reading["witness_count"] == (0 if parity else 1), "path parity/uniqueness discrepancy")
                if selections:
                    require(selections == {prefix_selection}, "path prefix-parity discrepancy")
                    require(len(reading["native_word"]) == prefix_selection.count("1"), "path native cost discrepancy")

            expected = fibres.get(target, set())
            require(selections == expected, f"complete native fibre differs: cyclic={cyclic}, n={n}, target={target}")
            for selection in selections:
                history = word_history(selection)
                require(native_history(n, history, cyclic) == target, "decoded native word replay failed")
                emitted_indices += len(history)
            if selections:
                reachable += 1
                longest_shortest_word = max(longest_shortest_word, min(s.count("1") for s in selections))
            all_witnesses += len(selections)
            record = {"n": n, "target": target, "accepted_selections": sorted(selections)}
            transcript.update(json.dumps(record, sort_keys=True, separators=(",", ":")).encode())
            transcript.update(b"\n")

        edge_count = n if cyclic else n - 1
        require(reachable == 1 << (n - 1), "incorrect reachable target count")
        require(all_witnesses == 1 << edge_count, "some native selection was omitted")
        require(longest_shortest_word == (n // 2 if cyclic else n - 1), "incorrect maximum shortest-word cost")
        rows.append({
            "n": n,
            "native_edges": edge_count,
            "targets_checked": 1 << n,
            "native_selections_checked": 1 << edge_count,
            "reachable_targets": reachable,
            "unreachable_targets": (1 << n) - reachable,
            "accepted_selection_count_summed_over_targets": all_witnesses,
            "graph_arc_steps_over_all_targets": (2 if cyclic else 1) * n * (1 << n),
            "audit_parity_xors_over_all_targets": n * (1 << n),
            "native_primitive_flips_in_finite_expansion": primitive_flips,
            "native_indices_emitted_for_all_witnesses": emitted_indices,
            "maximum_shortest_native_word_length": longest_shortest_word,
            "complete_fibres_match_native_expansion": True,
            "parity_characterization_verified": True,
            "complementary_pair_verified" if cyclic else "prefix_formula_and_uniqueness_verified": True,
        })
    return {
        "per_n": rows,
        "target_queries": sum(row["targets_checked"] for row in rows),
        "native_selections": sum(row["native_selections_checked"] for row in rows),
        "transcript_sha256": transcript.hexdigest(),
    }


def run_audit():
    frozen_before = frozen_file_hashes()
    model, receipt = compile_source(CONTROL_SOURCE)
    graph_before = digest(model)
    require(model["states"] == ["0", "1"], "pair pulse must have two boundary words")
    require(len(model["arcs"]) == 4, "pair pulse must have four tile fillings")
    for arc in model["arcs"]:
        require(arc["destination"] == arc["press"], "incorrect pair tile destination")
        require(arc["target"] == (arc["source"] ^ arc["press"]), "incorrect native pair tile equation")
    routes, _ = validate_graph(model)

    path = audit_family(model, routes, False, range(1, 9))
    cycle = audit_family(model, routes, True, range(3, 9))
    one_vertex = {target: read_path(model, target, routes) for target in ("0", "1")}
    require(one_vertex["0"]["selection"] == "" and one_vertex["0"]["native_word"] == [], "edgeless path has a nonempty witness")
    require(not one_vertex["1"]["reachable"], "edgeless path incorrectly reaches one")

    endpoint_target = "10000001"
    path_example = read_path(model, endpoint_target, routes)
    cycle_example = read_target(model, endpoint_target, include_traces=True)
    require(len(path_example["native_word"]) == 7, "path endpoint witness cost is incorrect")
    require(sorted(len(row["native_word"]) for row in cycle_example["witnesses"]) == [1, 7], "cycle complementary witness costs are incorrect")

    # Repetitions are native histories, not new parity selections. This check
    # directly executes two cancelling copies appended to a decoded history.
    repeated_examples = []
    for cyclic, reading in ((False, path_example), (True, cycle_example)):
        histories = [reading["native_word"]] if not cyclic else [w["native_word"] for w in reading["witnesses"]]
        for history in histories:
            longer = history + [0, 0]
            require(native_history(8, longer, cyclic) == endpoint_target, "even-count history lift failed")
            repeated_examples.append({"cyclic": cyclic, "short_history": history, "longer_history": longer, "same_target": endpoint_target})

    require(digest(model) == graph_before, "reader changed the fixed graph")
    require(frozen_file_hashes() == frozen_before, "a frozen method file changed during the control")
    return {
        "classification": "user-disclosed control only; not evidence of independent geometric discovery",
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "script": "check_path_cycle.py",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "frozen_method_hashes_verified": frozen_before,
        "compile_count": 1,
        "compiled_once_before_query_execution": True,
        "fixed_graph_unchanged_after_all_queries": True,
        "source": CONTROL_SOURCE,
        "model": model,
        "compilation_receipt": receipt,
        "boundary_adapters": {
            "path": {
                "domain": "n >= 1 vertices, n-1 native edges",
                "tiles": "n",
                "initial_port": 0,
                "terminal_port": 0,
                "padding": "u[-1] = u[n-1] = 0",
                "readback": "Only the first n-1 press labels denote native edges; the final zero is padding.",
            },
            "cycle": {
                "domain": "n >= 3 vertices and n native edges",
                "tiles": "n",
                "initial_port": "either 0 or 1",
                "terminal_port": "equal to initial port",
                "readback": "All n press labels denote native edges; phase zero is retained.",
            },
        },
        "all_n_proof": {
            "local_equation": "t[i] = u[i-1] XOR u[i]",
            "path": "Zero initial port forces u[i] = XOR(t[0],...,t[i]). The last padded u[n-1] is zero exactly for even target parity. Every native path selection produces exactly this trace, so the accepted selection is unique.",
            "cycle": "With initial port s, u[i] = s XOR XOR(t[0],...,t[i]). The final port equals s exactly for even target parity. The two s values produce complementary selections; no other choices exist because every target-colored arc is unique at its source.",
            "native_histories": "The ordered histories with parity selection u have exactly edge counts u[i]+2*k[i], k[i]>=0, in any order. Taking the union over accepted u gives every history reaching the target. On the one-vertex path there are no edges, so only the empty history exists.",
            "shortest_histories": "A history with parity selection u has length at least weight(u), attained by using each selected edge once. Minimize weight over all accepted selections. On a path the selection is unique; on a cycle the two weights sum to n.",
        },
        "path": path,
        "cycle": cycle,
        "one_vertex_edgeless_path": one_vertex,
        "cost_example": {
            "n": 8,
            "target": endpoint_target,
            "target_parity": 0,
            "path": path_example,
            "cycle": cycle_example,
            "parity_check_only": "Reading n target bits and XORing them establishes existence. That scalar result does not emit a native word.",
            "witness_emission": "The path emits 7 edge indices. The cycle has witnesses of lengths 1 and 7; emitting both costs 8 edge indices. An edge index needs O(log n) bits.",
            "graph_work": "The path reads n fixed tile arcs; the cycle reads 2*n fixed tile arcs to retain both possible seams.",
        },
        "history_lift_examples": repeated_examples,
        "audit_separation": "The graph readers never call the prefix formula or the native expansion. Those calculations are independent checks. The compiler is invoked once, and frozen files are verified before and after the run.",
        "all_checks_passed": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/path-cycle-control.json")
    args = parser.parse_args()
    report = run_audit()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({
        "all_checks_passed": report["all_checks_passed"],
        "path_targets_checked": report["path"]["target_queries"],
        "path_selections_checked": report["path"]["native_selections"],
        "cycle_targets_checked": report["cycle"]["target_queries"],
        "cycle_selections_checked": report["cycle"]["native_selections"],
        "output": str(args.output),
    }, indent=2))


if __name__ == "__main__":
    main()
