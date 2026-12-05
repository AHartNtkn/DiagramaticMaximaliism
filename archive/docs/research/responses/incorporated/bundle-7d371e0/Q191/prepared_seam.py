#!/usr/bin/env python3
"""Prepared symbolic baseline derived only from a delivered port-gluing graph.

No native pulse source or compiler is loaded.  For a fixed length n, preprocessing
derives the zero-color linear map A from the graph, computes A**n, and reduces
I+A**n while retaining the row-operation matrix.  Later targets are scanned once
through the graph.  The prepared row operations then recover an affine family
of closing seeds.  Requested native selections are read from graph edges.

Counters count the named Python-level operations, not CPU instructions or bits
of arbitrary-precision arithmetic.  In particular a packed XOR is one counted
operation.  Timing includes the operations it measures but excludes JSON I/O.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from math import lcm
from pathlib import Path
from time import perf_counter


def binary_word(text):
    if not isinstance(text, str) or not text or any(c not in "01" for c in text):
        raise ValueError("a nonempty binary word is required")
    return [int(c) for c in text]


def exact_power_of_two(exponent):
    """Keep huge counts symbolic; their exponent is still exact."""
    return 1 << exponent if exponent <= 4096 else {"power_of_two": exponent}


def parity(value, counts):
    counts["packed_parity_evaluations"] += 1
    return value.bit_count() & 1


def matvec(columns, vector, counts):
    """GF(2) matrix-vector product; column j is a packed output bit word."""
    counts["matrix_vector_products"] += 1
    result = 0
    for j, column in enumerate(columns):
        counts["matrix_vector_bit_tests"] += 1
        if (vector >> j) & 1:
            result ^= column
            counts["packed_xors"] += 1
    return result


def matmul(left, right, counts):
    counts["matrix_products"] += 1
    return [matvec(left, column, counts) for column in right]


def matpow(columns, exponent, counts):
    result = [1 << j for j in range(len(columns))]
    power = list(columns)
    remaining = exponent
    while remaining:
        counts["exponent_bit_tests"] += 1
        if remaining & 1:
            result = matmul(power, result, counts)
        remaining >>= 1
        if remaining:
            power = matmul(power, power, counts)
    return result


def reduce_rows(rows, width, counts):
    """Return RREF rows, the left row-operation matrix, and pivot columns."""
    reduced = list(rows)
    transform = [1 << j for j in range(width)]
    pivots = []
    for column in range(width):
        pivot = None
        for row in range(len(pivots), width):
            counts["elimination_bit_tests"] += 1
            if (reduced[row] >> column) & 1:
                pivot = row
                break
        if pivot is None:
            continue
        rank = len(pivots)
        if pivot != rank:
            reduced[rank], reduced[pivot] = reduced[pivot], reduced[rank]
            transform[rank], transform[pivot] = transform[pivot], transform[rank]
            counts["paired_row_swaps"] += 1
        for row in range(width):
            if row == rank:
                continue
            counts["elimination_bit_tests"] += 1
            if (reduced[row] >> column) & 1:
                reduced[row] ^= reduced[rank]
                transform[row] ^= transform[rank]
                counts["packed_xors"] += 2
                counts["paired_row_additions"] += 1
        pivots.append(column)
    return reduced, transform, pivots


class PreparedSeam:
    """A reusable graph-only solver, prepared for one cyclic length n."""

    def __init__(self, model, n):
        started = perf_counter()
        if type(n) is not int or n < 1:
            raise ValueError("n must be a positive integer")
        self.n = n
        self.counts = Counter()
        self.model = model
        self._load_graph(model)
        self.shift = int(model["target_shift"]) % n
        self.counts["integer_remainders"] += 1
        self.zero = model["mode"] == "zero"
        self.zero_cycles = []
        self.period = None
        self.columns = []
        self.power_columns = []
        self.seam_rows = []
        self.reduced = []
        self.transform = []
        self.pivots = []
        self.basis = []
        self.delta = 0
        if not self.zero:
            self._prepare_linear_seam()
        self.preparation_seconds = perf_counter() - started

    def _load_graph(self, model):
        if not isinstance(model, dict) or model.get("format") != "q191-port-model-v1":
            raise ValueError("unsupported model format")
        self.width = model.get("history_width")
        if type(self.width) is not int or not 0 <= self.width <= 8:
            raise ValueError("history width must be an integer from 0 through 8")
        r = self.width
        state_count = 1 << r
        expected = [format(s, f"0{r}b") if r else "" for s in range(state_count)]
        if model.get("states") != expected:
            raise ValueError("state labels must be exact port words in binary order")
        shift = model.get("target_shift")
        if not isinstance(shift, str):
            raise ValueError("target_shift must be a canonical decimal string")
        try:
            if str(int(shift)) != shift:
                raise ValueError("noncanonical target shift")
        except ValueError as exc:
            raise ValueError("target_shift must be a canonical decimal string") from exc
        if model.get("mode") not in ("zero", "nonzero"):
            raise ValueError("mode must be zero or nonzero")
        if model["mode"] == "zero" and (r != 0 or shift != "0"):
            raise ValueError("zero-law model requires width zero and shift zero")
        self.routes = [[None, None] for _ in range(state_count)]
        by_press = [[None, None] for _ in range(state_count)]
        zero_arcs = []
        arcs = model.get("arcs")
        if not isinstance(arcs, list) or len(arcs) != 2 * state_count:
            raise ValueError("exactly two arcs per port word are required")
        for arc_id, arc in enumerate(arcs):
            self.counts["graph_arc_records_read"] += 1
            if not isinstance(arc, dict) or set(arc) != {"id", "source", "destination", "target", "press"}:
                raise ValueError("invalid arc fields")
            if any(type(value) is not int for value in arc.values()):
                raise ValueError("arc fields must be integers")
            source, destination = arc["source"], arc["destination"]
            target, press = arc["target"], arc["press"]
            if arc["id"] != arc_id or not 0 <= source < state_count or not 0 <= destination < state_count:
                raise ValueError("invalid arc identity or endpoint")
            if target not in (0, 1) or press not in (0, 1):
                raise ValueError("arc labels must be bits")
            if destination != (((source << 1) | press) & (state_count - 1)):
                raise ValueError("arc violates port gluing")
            if by_press[source][press] is not None:
                raise ValueError("duplicate arc for one press bit")
            by_press[source][press] = arc
            if model["mode"] == "zero":
                if target != 0:
                    raise ValueError("zero-law arcs must both have target color zero")
                zero_arcs.append(arc)
            else:
                if self.routes[source][target] is not None:
                    raise ValueError("duplicate arc for one target color")
                self.routes[source][target] = arc
        if any(arc is None for row in by_press for arc in row):
            raise ValueError("each press bit must select exactly one arc")
        if model["mode"] == "nonzero" and any(arc is None for row in self.routes for arc in row):
            raise ValueError("each target color must select exactly one arc")
        if model["mode"] == "zero":
            self.zero_arcs = sorted(zero_arcs, key=lambda arc: arc["press"])

    def _prepare_linear_seam(self):
        r = self.width
        zero_map = [row[0]["destination"] for row in self.routes]
        self.counts["graph_transition_lookups"] += len(zero_map)
        if zero_map[0] != 0 or sorted(zero_map) != list(range(len(zero_map))):
            raise ValueError("zero-color transition must fix zero and permute port words")
        self.columns = [zero_map[1 << j] for j in range(r)]
        self.delta = self.routes[0][1]["destination"]
        self.counts["graph_transition_lookups"] += 1
        for state, row in enumerate(self.routes):
            linear = matvec(self.columns, state, self.counts)
            if row[0]["destination"] != linear or row[1]["destination"] != (linear ^ self.delta):
                raise ValueError("graph does not have the required affine target transitions")
            self.counts["affine_transition_checks"] += 2
        if r == 0 and (self.routes[0][0]["press"] != 0 or self.routes[0][1]["press"] != 1):
            raise ValueError("nonzero width-zero model must emit its target bit")
        unseen = set(range(len(zero_map)))
        while unseen:
            state = min(unseen)
            cycle = []
            while state in unseen:
                unseen.remove(state)
                cycle.append(state)
                state = zero_map[state]
                self.counts["cycle_transition_steps"] += 1
            if state != cycle[0]:
                raise ValueError("zero-color transitions do not form disjoint cycles")
            self.zero_cycles.append(cycle)
        self.period = lcm(*(len(cycle) for cycle in self.zero_cycles))
        self.power_columns = matpow(self.columns, self.n, self.counts)
        seam_columns = [column ^ (1 << j) for j, column in enumerate(self.power_columns)]
        self.counts["packed_xors"] += r
        self.seam_rows = [sum(((column >> i) & 1) << j for j, column in enumerate(seam_columns))
                          for i in range(r)]
        self.counts["matrix_transpose_bit_reads"] += r * r
        self.reduced, self.transform, self.pivots = reduce_rows(self.seam_rows, r, self.counts)
        for column in range(r):
            if column in self.pivots:
                continue
            vector = 1 << column
            for row, pivot in enumerate(self.pivots):
                self.counts["null_basis_bit_tests"] += 1
                if (self.reduced[row] >> column) & 1:
                    vector ^= 1 << pivot
                    self.counts["packed_xors"] += 1
            self.basis.append(vector)
        cycle_count = sum(len(cycle) for cycle in self.zero_cycles if self.n % len(cycle) == 0)
        if cycle_count != 1 << len(self.basis):
            raise ValueError("cycle and reduced-seam kernel counts disagree")

    def summary(self):
        return dict(
            format="q191-prepared-seam-v1", n=self.n, history_width=self.width,
            target_shift=self.model["target_shift"], zero_law=self.zero,
            preprocessing_operations=dict(self.counts), preprocessing_seconds=self.preparation_seconds,
            zero_color_cycles=self.zero_cycles, kernel_count_period=self.period,
            witness_count_when_reachable=exact_power_of_two(self.n if self.zero else len(self.basis)),
            zero_color_matrix_columns=self.columns, target_one_delta=self.delta,
            n_step_matrix_columns=self.power_columns, seam_rows=self.seam_rows,
            reduced_seam_rows=self.reduced, row_operation_rows=self.transform,
            pivot_columns=self.pivots, kernel_basis_seeds=self.basis,
            cost_model="Named Python-level packed operations; excludes JSON I/O and is not a CPU-instruction count.")

    def _trace(self, target_bits, seed, counts):
        state = seed
        presses = []
        native = []
        arc_ids = []
        for i in range(self.n):
            color = target_bits[(i + self.shift) % self.n]
            arc = self.routes[state][color]
            counts["witness_edge_traversals"] += 1
            state = arc["destination"]
            presses.append(str(arc["press"]))
            arc_ids.append(arc["id"])
            if arc["press"]:
                native.append(i)
        if state != seed:
            raise ValueError("prepared seed does not close when traced through the graph")
        counts["selection_symbols_emitted"] += self.n
        counts["arc_identifiers_emitted"] += self.n
        counts["native_press_indices_emitted"] += len(native)
        return dict(seed=seed, terminal=state, selection="".join(presses),
                    native_word=native, arc_ids=arc_ids)

    def query(self, target, witnesses="all", limit=256):
        started = perf_counter()
        if witnesses not in ("none", "one", "all"):
            raise ValueError("witnesses must be none, one, or all")
        if type(limit) is not int or limit < 0:
            raise ValueError("witness limit must be a nonnegative integer")
        word = binary_word(target)
        if len(word) != self.n:
            raise ValueError(f"target length {len(word)} differs from prepared n={self.n}")
        counts = Counter(target_input_symbols=len(word))
        result = dict(target=target, n=self.n, reachable=False, witness_count=0,
                      seed_family=None, witnesses=[], obstruction=None)
        if self.zero:
            nonzero = next((i for i, bit in enumerate(word) if bit), None)
            counts["zero_color_socket_checks"] = self.n if nonzero is None else nonzero + 1
            if nonzero is not None:
                result["obstruction"] = dict(target_index=nonzero, required_color=1, available_color=0)
            else:
                result["reachable"] = True
                result["witness_count"] = exact_power_of_two(self.n)
                result["selection_family"] = dict(kind="all_binary_words", length=self.n)
                desired = 0 if witnesses == "none" else min(1, limit) if witnesses == "one" else limit
                # At most limit witnesses are materialized; the exact family is always retained.
                if self.n < desired.bit_length():
                    desired = min(desired, 1 << self.n)
                for number in range(desired):
                    selection = format(number, f"0{self.n}b")
                    native = [i for i, bit in enumerate(selection) if bit == "1"]
                    result["witnesses"].append(dict(selection=selection, native_word=native))
                    counts["selection_symbols_emitted"] += self.n
                    counts["native_press_indices_emitted"] += len(native)
                result["complete_witness_emission"] = (
                    self.n <= desired.bit_length() and desired == 1 << self.n)
        else:
            state = 0
            for i in range(self.n):
                color = word[(i + self.shift) % self.n]
                state = self.routes[state][color]["destination"]
                counts["target_scan_edge_traversals"] += 1
            result["zero_seed_endpoint"] = state
            transformed_rhs = [parity(row & state, counts) for row in self.transform]
            failed_row = next((i for i in range(len(self.pivots), self.width) if transformed_rhs[i]), None)
            if failed_row is not None:
                result["obstruction"] = dict(
                    kind="inconsistent_prepared_seam_row", row=failed_row,
                    endpoint_parity_mask=self.transform[failed_row], endpoint=state,
                    required_parity=0, observed_parity=1)
            else:
                seed = sum(transformed_rhs[row] << pivot for row, pivot in enumerate(self.pivots))
                count = 1 << len(self.basis)
                result["reachable"] = True
                result["witness_count"] = count
                result["seed_family"] = dict(particular=seed, xor_basis=list(self.basis), cardinality=count)
                desired = 0 if witnesses == "none" else min(1, limit) if witnesses == "one" else min(count, limit)
                for coefficients in range(desired):
                    chosen = seed
                    for j, vector in enumerate(self.basis):
                        counts["seed_basis_bit_tests"] += 1
                        if (coefficients >> j) & 1:
                            chosen ^= vector
                            counts["packed_xors"] += 1
                    result["witnesses"].append(self._trace(word, chosen, counts))
                result["complete_witness_emission"] = desired == count
        if not result["reachable"]:
            result["complete_witness_emission"] = True
        result["query_operations"] = dict(counts)
        result["query_seconds"] = perf_counter() - started
        result["witness_request"] = witnesses
        result["emission_limit"] = limit
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", help="compiled graph JSON; no source is accepted")
    parser.add_argument("n", type=int, help="positive cyclic length; preprocessing is reused for all targets")
    parser.add_argument("targets", nargs="*", help="binary target words of exactly n bits")
    parser.add_argument("--witnesses", choices=("none", "one", "all"), default="all")
    parser.add_argument("--limit", type=int, default=256, help="maximum explicit selections per query")
    parser.add_argument("--repeat", type=int, default=1, help="repeat each query using the same prepared seam")
    args = parser.parse_args()
    try:
        if args.repeat < 1:
            raise ValueError("repeat must be positive")
        model = json.loads(Path(args.model).read_text())
        prepared = PreparedSeam(model, args.n)
        results = []
        for target in args.targets:
            durations = []
            result = None
            for _ in range(args.repeat):
                result = prepared.query(target, witnesses=args.witnesses, limit=args.limit)
                durations.append(result["query_seconds"])
            result["reused_preparation_runs"] = args.repeat
            result["query_seconds_min"] = min(durations)
            result["query_seconds_mean"] = sum(durations) / len(durations)
            result["query_seconds_max"] = max(durations)
            results.append(result)
        print(json.dumps(dict(preparation=prepared.summary(), queries=results), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"PREPARED READING FAILURE: {exc}") from exc


if __name__ == "__main__":
    main()
