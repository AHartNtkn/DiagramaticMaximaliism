#!/usr/bin/env python3
"""Source-neutral executable reader for choose.py's literal deployments.

Only frame_from_spec reads the supplied source specification. It copies names,
sorts, signature and identify_state; it never copies an answer or transition
table. Reader uses only that frame, the constructor tag and stored_description.

Cost dictionaries are cumulative over public transactions since construction.
field_inspections counts scalar deployment/live-state reads; comparisons counts
explicit equality/ordered comparisons; writes counts live semantic state-cell
writes; address_operations counts row/bound/address operations and local-map
application. Fixed code dispatch and scratch-variable management are not field
inspections. This is an explicit primitive tariff, not a Python instruction or
CPU-time count. get_state is an unpriced verifier hook, not a reader primitive.

Examples:
  python read_design.py inputs.json decisions.json table_10 incidence_witness.0 query 0 2
  python read_design.py inputs.json decisions.json commands_3 coordinate_probe.0 run 1 0 1 2
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

if __package__:
    from .display_json import read
else:
    from display_json import read


LOCAL_MAPS = {"id": (0, 1), "take": (None, 0), "put": (1, None),
              "nowhere": (None, None), "read1": (None, 1), "read0": (0, None),
              "zero": (0, 0), "one": (1, 1), "flip": (1, 0)}


def frame_from_spec(spec):
    frame = {"signature": spec["signature"]}
    if frame["signature"] == "finite_relation":
        frame["sorts"] = [list(sort) for sort in spec["sorts"]]
    else:
        frame["states"] = list(spec["states"])
    if frame["signature"] == "partial_unary_operations":
        frame["commands"] = list(spec["commands"])
        frame["identify_state"] = spec.get("identify_state", True)
    return frame


class Reader:
    def __init__(self, frame, design):
        self.frame, self.mode = frame, design["constructor"]
        self.data = design["stored_description"]
        self.cost = dict.fromkeys(("field_inspections", "comparisons", "writes", "address_operations"), 0)
        self.state, self.initialized = None, False

    def _address(self):
        self.cost["address_operations"] += 1

    def _array(self, key):
        self._address()
        return self.data[key]

    def _row(self, rows, index):
        self._address()
        return rows[index]

    def _length(self, row):
        self._address()
        return len(row)

    def _read(self, row, index):
        self._address()
        self.cost["field_inspections"] += 1
        return row[index]

    def _eq(self, left, right):
        self.cost["comparisons"] += 1
        return left == right

    def _compare(self, left, right):
        self.cost["comparisons"] += 1
        return (left > right) - (left < right)

    def _check_index(self, index, size):
        self.cost["comparisons"] += 2
        if type(index) is not int or not 0 <= index < size:
            raise ValueError("Source/command index outside its declared sort")

    def _set_state(self, value):
        self._address()
        self.cost["writes"] += 1
        self.state = value

    def _set_bit(self, index, value):
        self._address()
        self.cost["writes"] += 1
        self.state[index] = value

    def _current(self):
        self._address()
        self.cost["field_inspections"] += 1
        return self.state

    def _load(self, row):
        return [self._read(row, i) for i in range(self._length(row))]

    def _intersection(self, left, right):
        out, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            order = self._compare(left[i], right[j])
            if order == 0:
                out.append(left[i]); i += 1; j += 1
            elif order < 0:
                i += 1
            else:
                j += 1
        return out

    def _flat(self, indices, sizes):
        address = 0
        for index, size in zip(indices, sizes):
            self._address()
            address = address * size + index
        return address

    def _triangle(self, left, right, size):
        if self._compare(left, right) > 0:
            left, right = right, left
        self._address()
        return left * size - left * (left + 1) // 2 + right - left - 1

    def _match(self, row, query):
        for i, value in enumerate(query):
            if not self._eq(self._read(row, i), value):
                return False
        return True

    def _query_result(self, answer, witnesses=()):
        return {"answer": bool(answer), "witnesses": list(witnesses), "cost": dict(self.cost)}

    def query(self, tuple_indices):
        signature = self.frame["signature"]
        if signature == "partial_unary_operations":
            raise ValueError("Use initialize and step for partial operations")
        graph = signature == "symmetric_irreflexive_relation"
        sizes = [len(self.frame["states"])] * 2 if graph else list(map(len, self.frame["sorts"]))
        query = list(tuple_indices)
        if len(query) != len(sizes):
            raise ValueError("Incorrect query arity")
        for value, size in zip(query, sizes):
            self._check_index(value, size)
        if graph and self._eq(*query):
            return self._query_result(False)
        if graph and self.mode == "direct_inequality":
            return self._query_result(True)
        if self.mode == "incidence_witness":
            if graph:
                rows = self._array("state_to_marks")
                lists = [self._load(self._row(rows, value)) for value in query]
            else:
                roles = self._array("role_state_to_marks")
                lists = [self._load(self._row(self._row(roles, role), value))
                         for role, value in enumerate(query)]
            common = lists[0] if lists else self._load(self._array("mark_headers"))
            for row in lists[1:]:
                common = self._intersection(common, row)
            return self._query_result(bool(common), common)
        if self.mode.startswith("quotient_"):
            if graph:
                mapping = self._array("source_to_class")
                query = [self._read(mapping, value) for value in query]
                equal = self._eq(*query)
                if self.mode == "quotient_inequality" or equal:
                    return self._query_result(not equal)
                size = self._length(self._array("class_headers"))
                table = self._array("quotient_upper_triangle")
                return self._query_result(self._read(table, self._triangle(*query, size)))
            maps = self._array("source_to_class_by_role")
            query = [self._read(self._row(maps, role), value) for role, value in enumerate(query)]
            headers = self._array("class_headers_by_role")
            sizes = [self._length(self._row(headers, role)) for role in range(len(query))]
            return self._query_result(self._read(self._array("quotient_answer_cells"), self._flat(query, sizes)))
        if self.mode == "direct_dense":
            key = "upper_triangle" if graph else "answer_cells"
            address = self._triangle(*query, sizes[0]) if graph else self._flat(query, sizes)
            return self._query_result(self._read(self._array(key), address))
        if self.mode not in ("direct_sparse", "tuple_records"):
            raise ValueError("Unsupported static reader mode")
        if graph and self._compare(*query) > 0:
            query.reverse()
        if self.mode == "direct_sparse" and not graph and not query:
            presence = self._array("nullary_presence")
            return self._query_result(self._read(presence, 0) if self._length(presence) else False)
        key = "projections" if self.mode == "tuple_records" else ("true_pairs" if graph else "true_tuples")
        rows = self._array(key)
        for i in range(self._length(rows)):
            if self._match(self._row(rows, i), query):
                witnesses = [self._read(self._array("tuple_headers"), i)] if self.mode == "tuple_records" else []
                return self._query_result(True, witnesses)
        return self._query_result(False)

    def initialize(self, source_index):
        if self.frame["signature"] != "partial_unary_operations":
            raise ValueError("Initialization is only for partial-operation displays")
        self._check_index(source_index, len(self.frame["states"]))
        if self.mode == "coordinate_probe":
            count = self._length(self._array("coordinate_headers"))
            self.state = [0] * count
            self.cost["writes"] += count
            self.cost["address_operations"] += count
            row = self._row(self._array("state_to_coordinates"), source_index)
            for p in self._load(row):
                self._set_bit(p, 1)
        elif self.mode == "quotient_table":
            self._set_state(self._read(self._array("source_to_class"), source_index))
        elif self.mode in ("direct_dense", "direct_sparse", "tuple_records"):
            self._set_state(source_index)
        else:
            raise ValueError("Unsupported dynamic reader mode")
        self.initialized = True
        return {"endpoint": source_index if self.frame["identify_state"] else None, "cost": dict(self.cost)}

    def _endpoint(self):
        if not self.frame["identify_state"]:
            return None
        if self.mode == "coordinate_probe":
            active = [p for p in range(len(self.state)) if self._eq(self._read(self.state, p), 1)]
            rows = self._array("state_to_coordinates")
            for s in range(len(self.frame["states"])):
                row = self._row(rows, s)
                if self._eq(self._length(row), len(active)) and self._match(row, active):
                    return s
            raise ValueError("Live coordinate vector has no stored source-state code")
        if self.mode == "quotient_table":
            current = self._current()
            mapping = self._array("source_to_class")
            for s in range(len(self.frame["states"])):
                if self._eq(self._read(mapping, s), current):
                    return s
            raise ValueError("Live class has no source-state preimage")
        return self._current()

    def step(self, command_index):
        if self.frame["signature"] != "partial_unary_operations" or not self.initialized:
            raise ValueError("Initialize a partial-operation display before stepping")
        self._check_index(command_index, len(self.frame["commands"]))
        blockers, witnesses = [], []
        if self.mode == "coordinate_probe":
            row = self._row(self._array("command_effects"), command_index)
            updates = []
            for i in range(self._length(row)):
                effect = self._row(row, i)
                p, tag = self._read(effect, 0), self._read(effect, 1)
                bit = self._read(self.state, p)
                self._address()
                after = LOCAL_MAPS[tag][bit]
                if self._eq(after, None):
                    blockers.append(p)
                else:
                    updates.append((p, after))
            enabled = not blockers
            if enabled:
                for p, after in updates:
                    self._set_bit(p, after)
                witnesses = [p for p, after in updates]
        else:
            current, target = self._current(), None
            if self.mode in ("direct_dense", "quotient_table"):
                key = "delta" if self.mode == "direct_dense" else "quotient_delta"
                target = self._read(self._row(self._array(key), current), command_index)
            elif self.mode == "direct_sparse":
                row = self._row(self._array("source_rows"), current)
                for i in range(self._length(row)):
                    pair = self._row(row, i)
                    if self._eq(self._read(pair, 0), command_index):
                        target = self._read(pair, 1)
                        break
            elif self.mode == "tuple_records":
                rows = self._array("projections")
                for i in range(self._length(rows)):
                    row = self._row(rows, i)
                    if self._match(row, (current, command_index)):
                        target = self._read(row, 2)
                        witnesses = [self._read(self._array("tuple_headers"), i)]
                        break
            else:
                raise ValueError("Unsupported dynamic reader mode")
            enabled = not self._eq(target, None)
            if enabled:
                self._set_state(target)
        endpoint = self._endpoint() if enabled else None
        return {"enabled": enabled, "blockers": blockers, "witnesses": witnesses,
                "endpoint": endpoint, "cost": dict(self.cost)}

    def get_state(self):
        """Verifier hook: immutable semantic state; counters are excluded."""
        return tuple(self.state) if isinstance(self.state, list) else self.state


def read_subjects_and_decisions(inputs, decisions):
    source = read(inputs)
    report = read(decisions)
    specs = source if isinstance(source, list) else [source]
    choices = report["decisions"] if "decisions" in report else [report]
    return specs, choices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("example")
    parser.add_argument("design")
    parser.add_argument("action", choices=("query", "run"))
    parser.add_argument("indices", nargs="*", type=int)
    args = parser.parse_args()
    try:
        specs, decisions = read_subjects_and_decisions(args.inputs, args.decisions)
        spec = next(s for s in specs if s["name"] == args.example)
        decision = next(d for d in decisions if d["name"] == args.example)
        if decision["source"] != spec:
            raise ValueError("Decision and source disagree")
        design = next(d for d in decision["designs"] if d["id"] == args.design)
        reader = Reader(frame_from_spec(spec), design)
        if args.action == "query":
            print(json.dumps(reader.query(args.indices)))
        else:
            if not args.indices:
                raise ValueError("run needs a starting source index, followed by command indices")
            print(json.dumps({"initialize": reader.initialize(args.indices[0])}))
            for position, command in enumerate(args.indices[1:], 1):
                result = reader.step(command)
                print(json.dumps({"step": position, "command": command, **result}))
                if not result["enabled"]:
                    break
    except (KeyError, ValueError, StopIteration) as error:
        parser.error(str(error) or "Unknown example or design")


if __name__ == "__main__":
    main()
