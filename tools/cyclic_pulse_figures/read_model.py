#!/usr/bin/env python3
"""Investigate a delivered graph; this module never loads a native pulse source."""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path


def bits(text):
    if not isinstance(text, str) or not text or any(c not in "01" for c in text):
        raise ValueError("a nonempty binary word is required")
    return [int(c) for c in text]


def xor_words(a, b):
    x, y = bits(a), bits(b)
    if len(x) != len(y):
        raise ValueError("words must have equal lengths")
    return "".join(str(u ^ v) for u, v in zip(x, y))


def validate_graph(model):
    if model.get("format") != "cyclic-port-model-v1":
        raise ValueError("unsupported model format")
    r = model.get("history_width")
    if type(r) is not int or not 0 <= r <= 8:
        raise ValueError("invalid history width")
    expected_states = [format(s, f"0{r}b") if r else "" for s in range(1 << r)]
    if model.get("states") != expected_states:
        raise ValueError("invalid exact vertex labels")
    shift = model.get("target_shift")
    if not isinstance(shift, str) or str(int(shift)) != shift or model.get("mode") not in ("zero", "nonzero"):
        raise ValueError("invalid model metadata")
    if model["mode"] == "zero" and (r or int(shift)):
        raise ValueError("invalid zero-law model")
    by_target = [[[] for _ in range(2)] for _ in expected_states]
    by_press = [[[] for _ in range(2)] for _ in expected_states]
    for i, arc in enumerate(model.get("arcs", [])):
        if set(arc) != {"id", "source", "destination", "target", "press"}:
            raise ValueError("invalid arc fields")
        if any(type(v) is not int for v in arc.values()):
            raise ValueError("arc labels must be integers")
        if arc["id"] != i or not 0 <= arc["source"] < len(expected_states) or not 0 <= arc["destination"] < len(expected_states):
            raise ValueError("invalid arc identity or endpoints")
        if arc["target"] not in (0, 1) or arc["press"] not in (0, 1):
            raise ValueError("invalid binary arc labels")
        if arc["destination"] != (((arc["source"] << 1) | arc["press"]) & ((1 << r) - 1)):
            raise ValueError("arc violates exact port gluing")
        by_target[arc["source"]][arc["target"]].append(arc)
        by_press[arc["source"]][arc["press"]].append(arc)
    if any(len(v) != 1 for row in by_press for v in row):
        raise ValueError("one arc per source and press bit is required")
    if model["mode"] == "nonzero" and any(len(v) != 1 for row in by_target for v in row):
        raise ValueError("one arc per source and target bit is required")
    if model["mode"] == "zero" and (len(by_target[0][0]) != 2 or by_target[0][1]):
        raise ValueError("zero law needs two zero-color loops")
    return by_target, by_press


def trace_seed(model, target, seed, routes=None):
    word = bits(target)
    n = len(word)
    by_target = routes or validate_graph(model)[0]
    if not 0 <= seed < len(model["states"]):
        raise ValueError("seed does not name a boundary word")
    if model["mode"] == "zero":
        raise ValueError("zero-law paths require choosing the freely emitted press bits")
    state = seed
    states = [state]
    arc_ids, presses, aligned = [], [], []
    shift = int(model["target_shift"]) % n
    for i in range(n):
        color = word[(i + shift) % n]
        arc = by_target[state][color][0]
        aligned.append(color)
        arc_ids.append(arc["id"])
        presses.append(arc["press"])
        state = arc["destination"]
        states.append(state)
    return dict(seed=seed, terminal=state, closed=(state == seed),
                states=states, arc_ids=arc_ids, aligned_target="".join(map(str, aligned)),
                selection="".join(map(str, presses)),
                native_word=[i for i, b in enumerate(presses) if b])


def read_target(model, target, include_traces=True):
    word = bits(target)
    by_target, _ = validate_graph(model)
    if model["mode"] == "zero":
        nonzero = next((i for i, b in enumerate(word) if b), None)
        return dict(target=target, n=len(word), reachable=nonzero is None,
                    witness_count=(1 << len(word)) if nonzero is None else 0,
                    selection_family="all binary words of length n" if nonzero is None else "empty",
                    canonical_selection="0" * len(word) if nonzero is None else None,
                    shortest_native_word=[] if nonzero is None else None,
                    obstruction=None if nonzero is None else dict(target_index=nonzero, required_color=1, available_color=0),
                    seams=[], traces=[])
    seams, traces, accepted = [], [], []
    shortest = None
    for seed in range(len(model["states"])):
        trace = trace_seed(model, target, seed, by_target)
        seams.append(dict(seed=seed, terminal=trace["terminal"], closed=trace["closed"]))
        if trace["closed"]:
            accepted.append(dict(seed=seed, selection=trace["selection"], native_word=trace["native_word"]))
            candidate = trace["native_word"]
            if shortest is None or (len(candidate), candidate) < (len(shortest), shortest):
                shortest = candidate
        if include_traces:
            traces.append(trace)
    return dict(target=target, n=len(word), reachable=bool(accepted),
                witness_count=len(accepted), witnesses=accepted,
                shortest_native_word=shortest, seams=seams, traces=traces)


def forward(model, selection):
    presses = bits(selection)
    _, by_press = validate_graph(model)
    n, r = len(presses), model["history_width"]
    seed = 0
    for i in range(-r, 0):
        seed = (seed << 1) | presses[i % n]
    state = seed
    output, arc_ids = [0] * n, []
    for i, press in enumerate(presses):
        arc = by_press[state][press][0]
        output[(i + int(model["target_shift"])) % n] = arc["target"]
        arc_ids.append(arc["id"])
        state = arc["destination"]
    if state != seed:
        raise ValueError("supplied graph failed periodic gluing")
    return dict(selection=selection, target="".join(map(str, output)), seed=seed,
                terminal=state, arc_ids=arc_ids,
                native_word=[i for i, b in enumerate(presses) if b])


def all_selections(model, target):
    """Lazy exact enumeration; output size is charged to its caller."""
    result = read_target(model, target, include_traces=False)
    if not result["reachable"]:
        return
    if model["mode"] == "zero":
        for row in itertools.product("01", repeat=len(target)):
            yield "".join(row)
    else:
        for witness in result["witnesses"]:
            yield witness["selection"]


def ordered_histories(model, target, max_length):
    """All native ordered histories up to a finite length, in length/lexical order."""
    bits(target)
    if type(max_length) is not int or max_length < 0:
        raise ValueError("max_length must be a nonnegative integer")
    n = len(target)
    for length in range(max_length + 1):
        for history in itertools.product(range(n), repeat=length):
            parity = [0] * n
            for i in history:
                parity[i] ^= 1
            if forward(model, "".join(map(str, parity)))["target"] == target:
                yield list(history)


def main():
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model")
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("reach")
    r.add_argument("target")
    r.add_argument("--initial")
    r.add_argument("--summary", action="store_true")
    t = sub.add_parser("trace")
    t.add_argument("target")
    t.add_argument("seed", type=int)
    f = sub.add_parser("forward")
    f.add_argument("selection")
    c = sub.add_parser("compose")
    c.add_argument("first")
    c.add_argument("second")
    a = sub.add_parser("all")
    a.add_argument("target")
    h = sub.add_parser("histories")
    h.add_argument("target")
    h.add_argument("--max-length", type=int, required=True)
    args = p.parse_args()
    try:
        model = json.loads(Path(args.model).read_text())
        if args.command == "reach":
            target = xor_words(args.target, args.initial) if args.initial else args.target
            result = read_target(model, target, include_traces=not args.summary)
            if args.initial:
                result["initial"] = args.initial
                result["desired"] = args.target
        elif args.command == "trace":
            result = trace_seed(model, args.target, args.seed)
        elif args.command == "forward":
            result = forward(model, args.selection)
        elif args.command == "compose":
            first, second = forward(model, args.first), forward(model, args.second)
            composed = forward(model, xor_words(args.first, args.second))
            result = dict(first=first, second=second, composed=composed,
                          target_xor=xor_words(first["target"], second["target"]))
            if result["target_xor"] != composed["target"]:
                raise ValueError("model violates composition")
        elif args.command == "all":
            for selection in all_selections(model, args.target):
                print(selection)
            return
        else:
            for history in ordered_histories(model, args.target, args.max_length):
                print(json.dumps(history))
            return
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"READING FAILURE: {exc}") from exc


if __name__ == "__main__":
    main()
