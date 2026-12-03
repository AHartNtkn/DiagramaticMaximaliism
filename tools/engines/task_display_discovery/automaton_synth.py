#!/usr/bin/env python3
"""Derive a minimal monitor from a finite list of forbidden factors."""
import argparse
import itertools
import json
from collections import deque
from pathlib import Path

from display_json import read, write


def synthesize(spec):
    if not isinstance(spec, dict) or not {"alphabet", "forbidden"} <= spec.keys() <= {"alphabet", "forbidden", "state_budget"}:
        raise ValueError("Specify an alphabet, a list of forbidden factors and an optional state_budget")
    alphabet = spec["alphabet"]
    forbidden = spec["forbidden"]
    if not isinstance(alphabet, list) or not all(isinstance(a, str) and len(a) == 1 for a in alphabet) or len(alphabet) != len(set(alphabet)):
        raise ValueError("alphabet must consist of distinct single characters")
    if not isinstance(forbidden, list) or not all(isinstance(p, str) and all(a in alphabet for a in p) for p in forbidden):
        raise ValueError("forbidden factors must be words on the alphabet")
    if "state_budget" in spec and (type(spec["state_budget"]) is not int or spec["state_budget"] < 0):
        raise ValueError("state_budget must be a nonnegative integer")
    prefixes = sorted({""} | {p[:i] for p in forbidden for i in range(len(p))}, key=lambda p: (len(p), p))
    raw_states = prefixes + [None]
    index = {p: i for i, p in enumerate(raw_states)}
    sink = index[None]
    initial = sink if "" in forbidden else index[""]
    transition = []
    for p in raw_states:
        row = []
        for a in alphabet:
            if p is None or any(f in p + a for f in forbidden):
                row.append(sink)
            else:
                suffix = max((q for q in prefixes if (p + a).endswith(q)), key=len)
                row.append(index[suffix])
        transition.append(row)
    reachable = {initial}
    work = deque([initial])
    while work:
        s = work.popleft()
        for t in transition[s]:
            if t not in reachable:
                reachable.add(t)
                work.append(t)
    parts = [group for group in (reachable - {sink}, reachable & {sink}) if group]
    while True:
        part_of = {s: i for i, group in enumerate(parts) for s in group}
        refined = []
        for group in parts:
            buckets = {}
            for s in sorted(group):
                key = tuple(part_of[t] for t in transition[s])
                buckets.setdefault(key, set()).add(s)
            refined.extend(buckets.values())
        if len(refined) == len(parts):
            break
        parts = refined
    part_of = {s: i for i, group in enumerate(parts) for s in group}
    start_part = part_of[initial]
    order = [start_part]
    histories = {start_part: ""}
    work = deque([start_part])
    while work:
        p = work.popleft()
        representative = min(parts[p])
        for a, target in zip(alphabet, transition[representative]):
            q = part_of[target]
            if q not in histories:
                histories[q] = histories[p] + a
                order.append(q)
                work.append(q)
    numbering = {p: i for i, p in enumerate(order)}
    rows = [[numbering[part_of[t]] for t in transition[min(parts[p])]] for p in order]
    accepts = [sink not in parts[p] for p in order]
    words = [histories[p] for p in order]

    def distinguish(i, j):
        work = deque([(i, j, "")])
        seen = {(i, j)}
        while work:
            x, y, suffix = work.popleft()
            if accepts[x] != accepts[y]:
                return suffix
            for k, a in enumerate(alphabet):
                pair = rows[x][k], rows[y][k]
                if pair not in seen:
                    seen.add(pair)
                    work.append((*pair, suffix + a))
        raise RuntimeError("partition refinement left equivalent states")

    distinctions = [[i, j, distinguish(i, j)] for i, j in itertools.combinations(range(len(rows)), 2)]
    return {"schema": "dm.factor-monitor/1",
            "start": 0, "transition": rows, "accepting": accepts, "histories": words,
            "distinguishing_suffixes": distinctions, "minimum_states": len(rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    args = parser.parse_args()
    try:
        cert = synthesize(read(args.source))
        write(args.certificate, cert)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"monitor: {exc}\n")
    print(json.dumps({"minimum_states": cert["minimum_states"]}))


if __name__ == "__main__":
    main()
