#!/usr/bin/env python3
"""Shifted-order compiler and observation-only reader.

Python 3.10+, standard library only. The reader CLI accepts only a public
convention, a query, and paid observations. It never accepts source values.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import sys


def rational(value):
    if isinstance(value, (float, bool)):
        raise ValueError("Use an integer or an exact rational string, not a float/bool")
    return Fraction(value)


def integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def synthesize(n, thresholds, device):
    """Synthesis sees the schema and device, never the measurement tuple."""
    n = integer(n, "n", 1)
    dev = {key: integer(device[key], key, 1 if key in ("lanes", "pages") else 0)
           for key in ("width", "error", "lanes", "pages")}
    shifts = sorted({Fraction(0), *(rational(t) for t in thresholds)})
    terms = [{"i": i, "shift": str(c)} for i in range(n) for c in shifts]
    size = len(terms)
    step = 2 * dev["error"] + 1
    levels = list(range(0, dev["width"] + 1, step))
    base = len(levels)
    digits, capacity = 0, 1
    if size > 1 and base == 1:
        digits = None
        slots = None
        status = "no_uniform_code"
    else:
        while capacity < size:
            capacity *= base
            digits += 1
        slots = size * digits
        status = "ready" if slots <= dev["lanes"] * dev["pages"] else "budget_exceeded"
    marks = []
    if digits is not None:
        for term_id in range(size):
            for j in range(digits):
                marks.append({"slot": term_id * digits + j, "term_id": term_id,
                              "divisor": base ** (digits - 1 - j),
                              "modulus": base, "scale": step})
    return {
        "schema": "measurement-order/1", "n": n, "shifts": [str(c) for c in shifts],
        "device": dev, "terms": terms, "rank_bound": size,
        "step": step, "levels": levels, "base": base, "digits": digits,
        "slots": slots, "status": status,
        "required_pages": None if slots is None else (slots + dev["lanes"] - 1) // dev["lanes"],
        "normalization": {
            "compare(i,j)": "compare(x_i+0,x_j+0)",
            "gap_gt(i,j,t)": "compare(x_i+t,x_j+0)<0",
            "minimum(i)": "rank(x_i+min(shifts))=0",
        },
        "rank_meaning": "number of distinct generated affine values strictly below this term",
        "mark_program": marks,
    }


def _source(public, values):
    if len(values) != public["n"]:
        raise ValueError("Measurement tuple length differs from the public schema")
    xs = [rational(v) for v in values]
    if any(v < 0 or v > 1 for v in xs):
        raise ValueError("Measurements must be rational numbers in [0,1]")
    return xs


def source_ranks(public, values):
    """Loader/auditor only. Not called by read_query or the reader CLI."""
    xs = _source(public, values)
    affine = [xs[t["i"]] + rational(t["shift"]) for t in public["terms"]]
    order = sorted(range(len(affine)), key=affine.__getitem__)
    ranks = [0] * len(affine)
    previous, rank = None, -1
    for term_id in order:
        value = affine[term_id]
        if previous is None or value != previous:
            rank += 1
        ranks[term_id] = rank
        previous = value
    return ranks


def render(public, values):
    if public["status"] != "ready":
        raise ValueError("No complete scene fits this declared budget: " + public["status"])
    ranks = source_ranks(public, values)
    sites = [mark["scale"] * ((ranks[mark["term_id"]] // mark["divisor"]) % mark["modulus"])
             for mark in public["mark_program"]]
    return {"schema": "measurement-scene/1", "sites": sites}


def raw_sites(values, width):
    """Exact affine construction followed by the device's nearest-site quantizer."""
    integer(width, "width")
    xs = [rational(v) for v in values]
    if any(v < 0 or v > 1 for v in xs):
        raise ValueError("Raw coordinates must lie in [0,1]")
    return [int((width * v + Fraction(1, 2)) // 1) for v in xs]


def _query(public, query):
    kind = query.get("kind")
    if kind not in ("compare", "gap_gt", "minimum", "count_between"):
        raise ValueError("Unknown query kind")
    i = integer(query.get("i"), "i")
    if i >= public["n"]:
        raise ValueError("Name i is outside the public schema")
    shifts = public["shifts"]
    count = len(shifts)
    zero = shifts.index("0")
    left = i * count + zero
    if kind == "minimum":
        return {"kind": kind, "terms": [i * count], "left": i * count}
    j = integer(query.get("j"), "j")
    if j >= public["n"]:
        raise ValueError("Name j is outside the public schema")
    right = j * count + zero
    if kind == "gap_gt":
        threshold = str(rational(query.get("t")))
        if threshold not in shifts:
            return {"kind": kind, "unsupported": "Threshold was not declared before loading"}
        left = i * count + shifts.index(threshold)
    if kind == "count_between" and count != 1:
        return {"kind": kind, "unsupported": "Two-rank original-value counting requires the order-only schema"}
    return {"kind": kind, "left": left, "right": right,
            "terms": list(dict.fromkeys([left, right]))}


def _result(status, answer=None, reason="", witness=None, next_slots=None):
    return {"status": status, "answer": answer, "reason": reason,
            "witness": witness or {"ranks": []}, "next_slots": next_slots or []}


def read_query(public, query, observations):
    """Pure reader: no source tuple, nominal scene coordinates, or loader closure.

    The candidate-set approximation deliberately ignores cross-field source
    feasibility. Every emitted fact holds throughout the true observation fiber.
    A nonempty approximation is not a claim that an arbitrary scene is genuine.
    """
    normalized = _query(public, query)
    if "unsupported" in normalized:
        return _result("unsupported", reason=normalized["unsupported"])
    if public["status"] != "ready":
        return _result("unknown", reason="No uniform complete code at this declared display budget")
    size, digits, base = public["rank_bound"], public["digits"], public["base"]
    epsilon = public["device"]["error"]
    decoded = {}
    for observation in observations:
        slot = observation.get("slot")
        value = observation.get("value")
        if type(slot) is not int or not 0 <= slot < public["slots"] or type(value) is not int:
            return _result("inconsistent", reason="Invalid slot or noninteger reading")
        # For s=2e+1 and integer observations, y in [sa-e,sa+e]
        # implies a=floor((y+e)/s). No alphabet scan or floating point.
        digit = (value + epsilon) // public["step"]
        if not (0 <= digit < base) or abs(public["step"] * digit - value) > epsilon:
            return _result("inconsistent", reason="Reading matches no unique allowed channel symbol")
        if slot in decoded and decoded[slot] != digit:
            return _result("inconsistent", reason="Repeated readings disagree about a fixed digit")
        decoded[slot] = digit
    fields = set(normalized["terms"])
    if digits:
        fields.update(slot // digits for slot in decoded)
    ranks = {}
    for term_id in sorted(fields):
        candidates = []
        for rank in range(size):
            if all((rank // (base ** (digits - 1 - j))) % base == decoded[term_id * digits + j]
                   for j in range(digits) if term_id * digits + j in decoded):
                candidates.append(rank)
        if not candidates:
            return _result("inconsistent", reason="Digit sequence denotes no permitted rank")
        ranks[term_id] = candidates
    witness = {
        "ranks": [{"term_id": t, "term": public["terms"][t], "candidates": ranks[t]} for t in sorted(ranks)],
        "meaning": public["rank_meaning"],
        "rule": normalized["kind"],
        "normalized": normalized,
    }
    # Digit-major order permits early separation of most-significant prefixes.
    next_slots = [t * digits + j for j in range(digits) for t in normalized["terms"]
                  if t * digits + j not in decoded]
    kind = normalized["kind"]
    left = ranks[normalized["left"]]
    if kind == "minimum":
        answers = {rank == 0 for rank in left}
    else:
        right = ranks[normalized["right"]]
        same_term = normalized["left"] == normalized["right"]
        if kind == "compare":
            answers = {0} if same_term else set()
            if not same_term:
                if left[0] < right[-1]:
                    answers.add(-1)
                if left[-1] > right[0]:
                    answers.add(1)
                if set(left).intersection(right):
                    answers.add(0)
        elif kind == "gap_gt":
            answers = {False} if same_term else set()
            if not same_term:
                if left[0] < right[-1]:
                    answers.add(True)
                if left[-1] >= right[0]:
                    answers.add(False)
        else:
            if same_term:
                answers = {0}
            else:
                # The count is monotone in absolute rank distance. Compute its
                # extrema without constructing a quadratic Cartesian product.
                a, b, minimum = 0, 0, size
                while a < len(left) and b < len(right):
                    minimum = min(minimum, abs(left[a] - right[b]))
                    if left[a] < right[b]:
                        a += 1
                    else:
                        b += 1
                maximum = max(abs(left[0] - right[-1]), abs(left[-1] - right[0]))
                answers = {max(minimum - 1, 0), max(maximum - 1, 0)}
    if len(answers) == 1:
        return _result("definite", next(iter(answers)), "All candidate ranks entail this answer", witness, next_slots)
    return _result("unknown", reason="Acquired rank sets allow different answers", witness=witness, next_slots=next_slots)


def acquire(public, scene, query, read_budget=None, view_budget=None, noise=0, full_witness=False):
    """Device simulator and acquisition controller; all operations are recorded."""
    if public["status"] != "ready" or len(scene["sites"]) != public["slots"]:
        raise ValueError("Scene does not match a ready public schema")
    read_budget = public["slots"] if read_budget is None else integer(read_budget, "read_budget")
    view_budget = max(1, public["slots"]) if view_budget is None else integer(view_budget, "view_budget")
    if isinstance(noise, list):
        if not noise:
            raise ValueError("Noise cycle must be nonempty")
        cycle = noise
    else:
        cycle = [noise]
    if any(type(v) is not int or abs(v) > public["device"]["error"] for v in cycle):
        raise ValueError("Noise exceeds the declared bound")
    normalized = _query(public, query)
    all_slots = [t * public["digits"] + j for t in normalized.get("terms", [])
                 for j in range(public["digits"])]
    observations, events = [], []
    current_page = None
    opens = 0
    stop = ""
    while True:
        result = read_query(public, query, observations)
        if result["status"] in ("unsupported", "inconsistent"):
            stop = result["status"]
            break
        seen = {o["slot"] for o in observations}
        pending = [s for s in all_slots if s not in seen] if full_witness else result["next_slots"]
        if (not full_witness and result["status"] == "definite") or not pending:
            stop = "full_witness_acquired" if full_witness else result["status"]
            break
        if len(observations) == read_budget:
            stop = "inspection_budget"
            break
        slot = pending[0]
        page, row = divmod(slot, public["device"]["lanes"])
        if page != current_page:
            if opens == view_budget:
                stop = "view_budget"
                break
            events.append({"op": "open", "page": page})
            current_page, opens = page, opens + 1
        reading = scene["sites"][slot] + cycle[len(observations) % len(cycle)]
        observation = {"slot": slot, "value": reading}
        observations.append(observation)
        events.append({"op": "inspect", "page": page, "row": row, **observation})
    inspections = len(observations)
    return {
        "query": query, "observations": observations, "events": events,
        "result": read_query(public, query, observations), "stop_reason": stop,
        "options": {"read_budget": read_budget, "view_budget": view_budget,
                    "full_witness": full_witness},
        "costs": {
            "inspections": inspections, "site_selections": inspections,
            "view_acquisitions": opens,
            "selected_address_bits": inspections * max(0, (max(1, public["slots"]) - 1).bit_length()),
            "stored_marks": public["slots"], "stored_pages": public["required_pages"],
            "precision_upgrades": 0,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["synthesize", "render", "read", "acquire"])
    args = parser.parse_args()
    payload = json.load(sys.stdin)
    if args.command == "synthesize":
        answer = synthesize(payload["n"], payload.get("thresholds", []), payload["device"])
    elif args.command == "render":
        answer = render(payload["public"], payload["source"])
    elif args.command == "read":
        if set(payload) != {"public", "query", "observations"}:
            raise ValueError("Reader input must be exactly public, query, observations")
        answer = read_query(payload["public"], payload["query"], payload["observations"])
    else:
        answer = acquire(payload["public"], payload["scene"], payload["query"], **payload.get("options", {}))
    json.dump(answer, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
