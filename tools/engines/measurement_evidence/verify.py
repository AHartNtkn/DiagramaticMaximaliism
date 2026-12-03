#!/usr/bin/env python3
"""Independent rank-scene verification using the standard library.

This module does not import the compiler or reader. Source ranks are checked
by counting distinct lower affine values, independently of the producer's
sorting/index construction. Reader evidence is reconstructed solely from
public conventions and observed symbols. Source truth is checked separately.

Used by the source-bound command in check.py.
"""
from __future__ import annotations

from fractions import Fraction
import itertools
import json


class CheckError(ValueError):
    """A certificate does not satisfy the declared mathematical protocol."""


RANK_MEANING = "number of distinct generated affine values strictly below this term"
NORMALIZATION = {
    "compare(i,j)": "compare(x_i+0,x_j+0)",
    "gap_gt(i,j,t)": "compare(x_i+t,x_j+0)<0",
    "minimum(i)": "rank(x_i+min(shifts))=0",
}


def require(condition, message):
    if not condition:
        raise CheckError(message)


def natural(value, label, minimum=0):
    require(type(value) is int and value >= minimum,
            f"{label}: expected integer >= {minimum}")
    return value


def fraction(value, label):
    require(type(value) in (str, int), f"{label}: expected exact rational string or integer")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError, TypeError) as exc:
        raise CheckError(f"{label}: invalid rational") from exc


def record(value, keys, label):
    require(type(value) is dict, f"{label}: expected a record")
    require(set(value) == set(keys), f"{label}: unexpected or missing fields")


def equal(actual, expected, label):
    """JSON comparison distinguishes Boolean values from integer values."""
    try:
        same = json.dumps(actual, sort_keys=True, separators=(",", ":"), allow_nan=False) == \
            json.dumps(expected, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise CheckError(f"{label}: not finite JSON data") from exc
    require(same, f"{label}: certificate differs from independently computed value")


def numeral(value, base, width):
    """Repeated division gives a fixed-width most-significant-first numeral."""
    result = []
    quotient = value
    for _ in range(width):
        quotient, digit = divmod(quotient, base)
        result.append(digit)
    require(quotient == 0, "rank exceeds numeral capacity")
    return list(reversed(result))


def check_public(public):
    require(type(public) is dict, "public: expected a record")
    n = natural(public.get("n"), "public.n", 1)
    device = public.get("device")
    record(device, ("width", "error", "lanes", "pages"), "public.device")
    width = natural(device["width"], "device.width")
    error = natural(device["error"], "device.error")
    lanes = natural(device["lanes"], "device.lanes", 1)
    pages = natural(device["pages"], "device.pages", 1)
    raw_shifts = public.get("shifts")
    require(type(raw_shifts) is list and raw_shifts, "public.shifts: expected nonempty list")
    shifts = [fraction(value, "shift") for value in raw_shifts]
    require(Fraction(0) in shifts, "public.shifts: zero must be declared")
    require(all(a < b for a, b in zip(shifts, shifts[1:])),
            "public.shifts: values must be distinct and increasing")
    equal(raw_shifts, [str(value) for value in shifts], "public.shifts canonical spelling")
    terms = [{"i": i, "shift": str(shift)} for i in range(n) for shift in shifts]
    bound = n * len(shifts)
    step = error * 2 + 1
    base = width // step + 1
    levels = [step * digit for digit in range(base)]
    if base == 1 and bound > 1:
        digits, slots, required_pages, status = None, None, None, "no_uniform_code"
    else:
        digits = 0
        while base ** digits < bound:
            digits += 1
        slots = bound * digits
        required_pages = (slots + lanes - 1) // lanes
        status = "ready" if required_pages <= pages else "budget_exceeded"
    instructions = []
    if slots is not None:
        for slot in range(slots):
            term_id, position = divmod(slot, digits)
            instructions.append({"slot": slot, "term_id": term_id,
                                 "divisor": base ** (digits - position - 1),
                                 "modulus": base, "scale": step})
    expected = {
        "schema": "measurement-order/1", "n": n, "shifts": [str(c) for c in shifts],
        "device": device, "terms": terms, "rank_bound": bound,
        "step": step, "levels": levels, "base": base, "digits": digits,
        "slots": slots, "status": status, "required_pages": required_pages,
        "normalization": NORMALIZATION, "rank_meaning": RANK_MEANING,
        "mark_program": instructions,
    }
    equal(public, expected, "public compilation and mark program")
    return shifts


def normalize(public, query):
    require(type(query) is dict, "query: expected a record")
    kind = query.get("kind")
    require(kind in ("compare", "gap_gt", "minimum", "count_between"), "query: unsupported syntax")
    fields = {"kind", "i"}
    if kind != "minimum":
        fields.add("j")
    if kind == "gap_gt":
        fields.add("t")
    record(query, fields, "query")
    i = natural(query["i"], "query.i")
    require(i < public["n"], "query.i: name outside schema")
    shifts = [fraction(c, "shift") for c in public["shifts"]]
    term_ids = {(t["i"], fraction(t["shift"], "term shift")): k
                for k, t in enumerate(public["terms"])}
    if kind == "minimum":
        left = term_ids[i, min(shifts)]
        return {"kind": kind, "terms": [left], "left": left}
    j = natural(query["j"], "query.j")
    require(j < public["n"], "query.j: name outside schema")
    shift = Fraction(0)
    if kind == "gap_gt":
        shift = fraction(query["t"], "query.t")
        if shift not in shifts:
            return {"kind": kind, "unsupported": "Threshold was not declared before loading"}
    if kind == "count_between" and len(shifts) != 1:
        return {"kind": kind,
                "unsupported": "Two-rank original-value counting requires the order-only schema"}
    left, right = term_ids[i, shift], term_ids[j, Fraction(0)]
    return {"kind": kind, "left": left, "right": right,
            "terms": [left] if left == right else [left, right]}


def result(status, answer=None, reason="", witness=None, next_slots=None):
    return {"status": status, "answer": answer, "reason": reason,
            "witness": {"ranks": []} if witness is None else witness,
            "next_slots": [] if next_slots is None else next_slots}


def reader_result(public, query, observations):
    """Derive evidence from observations without source values or nominal sites."""
    normalized = normalize(public, query)
    if "unsupported" in normalized:
        return result("unsupported", reason=normalized["unsupported"])
    if public["status"] != "ready":
        return result("unknown", reason="No uniform complete code at this declared display budget")
    require(type(observations) is list, "observations: expected a list")
    known = {}
    error = public["device"]["error"]
    for observation in observations:
        require(type(observation) is dict, "observation: expected a record")
        slot, reading = observation.get("slot"), observation.get("value")
        if (type(slot) is not int or not 0 <= slot < public["slots"]
                or type(reading) is not int):
            return result("inconsistent", reason="Invalid slot or noninteger reading")
        symbols = [digit for digit, site in enumerate(public["levels"])
                   if site - error <= reading <= site + error]
        if len(symbols) != 1:
            return result("inconsistent", reason="Reading matches no unique allowed channel symbol")
        if slot in known and known[slot] != symbols[0]:
            return result("inconsistent", reason="Repeated readings disagree about a fixed digit")
        known[slot] = symbols[0]
    digits, base, bound = public["digits"], public["base"], public["rank_bound"]
    requested = set(normalized["terms"])
    if digits:
        requested |= {slot // digits for slot in known}
    candidates = {}
    for term in sorted(requested):
        compatible = []
        for rank in range(bound):
            word = numeral(rank, base, digits)
            if all(known.get(term * digits + j, symbol) == symbol
                   for j, symbol in enumerate(word)):
                compatible.append(rank)
        if not compatible:
            return result("inconsistent", reason="Digit sequence denotes no permitted rank")
        candidates[term] = compatible
    witness = {
        "ranks": [{"term_id": term, "term": public["terms"][term],
                   "candidates": candidates[term]} for term in sorted(candidates)],
        "meaning": RANK_MEANING, "rule": normalized["kind"], "normalized": normalized,
    }
    next_slots = [term * digits + position for position in range(digits)
                  for term in normalized["terms"] if term * digits + position not in known]
    left = candidates[normalized["left"]]
    if normalized["kind"] == "minimum":
        answers = {rank == 0 for rank in left}
    else:
        right = candidates[normalized["right"]]
        pairs = ((a, a) for a in left) if normalized["left"] == normalized["right"] \
            else itertools.product(left, right)
        if normalized["kind"] == "compare":
            answers = {0 if a == b else -1 if a < b else 1 for a, b in pairs}
        elif normalized["kind"] == "gap_gt":
            answers = {a < b for a, b in pairs}
        else:
            answers = {len(range(min(a, b) + 1, max(a, b))) for a, b in pairs}
    if len(answers) == 1:
        return result("definite", next(iter(answers)), "All candidate ranks entail this answer",
                      witness, next_slots)
    return result("unknown", reason="Acquired rank sets allow different answers",
                  witness=witness, next_slots=next_slots)


def check_reading(public, query, observations, claimed):
    """Check a reader result, including invalid symbols, without a source tuple."""
    check_public(public)
    expected = reader_result(public, query, observations)
    equal(claimed, expected, "observation-only reader result")
    return expected


def source_answer(source, query):
    """Original-subject truth; never used to choose reader evidence or verdicts."""
    i, kind = query["i"], query["kind"]
    if kind == "minimum":
        return all(source[i] <= value for value in source)
    j = query["j"]
    if kind == "compare":
        return 0 if source[i] == source[j] else -1 if source[i] < source[j] else 1
    if kind == "gap_gt":
        return source[j] - source[i] > fraction(query["t"], "query.t")
    lo, hi = min(source[i], source[j]), max(source[i], source[j])
    return len({value for value in source if lo < value < hi})


def address_width(slots):
    bits = 0
    while 2 ** bits < max(1, slots):
        bits += 1
    return bits


def check_run(public, scene, source, run):
    record(run, ("query", "observations", "events", "result", "stop_reason", "options", "costs"), "run")
    query, observations, events = run["query"], run["observations"], run["events"]
    require(type(observations) is list and type(events) is list, "run: observations/events must be lists")
    options = run["options"]
    record(options, ("read_budget", "view_budget", "full_witness"), "run.options")
    read_limit = natural(options["read_budget"], "read_budget")
    view_limit = natural(options["view_budget"], "view_budget")
    full = options["full_witness"]
    require(type(full) is bool, "full_witness must be Boolean")
    normalized = normalize(public, query)
    full_order = [term * public["digits"] + digit for term in normalized.get("terms", [])
                  for digit in range(public["digits"])]
    prefix = []
    event_position, opens, current_page = 0, 0, None
    lanes = public["device"]["lanes"]

    def consume(expected, label):
        nonlocal event_position
        require(event_position < len(events), f"{label}: missing paid event")
        equal(events[event_position], expected, label)
        event_position += 1

    while True:
        inferred = reader_result(public, query, prefix)
        if inferred["status"] in ("unsupported", "inconsistent"):
            stop = inferred["status"]
            break
        seen = {observation["slot"] for observation in prefix}
        pending = [slot for slot in full_order if slot not in seen] if full else inferred["next_slots"]
        if (not full and inferred["status"] == "definite") or not pending:
            stop = "full_witness_acquired" if full else inferred["status"]
            break
        if len(prefix) == read_limit:
            stop = "inspection_budget"
            break
        slot = pending[0]
        page, row = divmod(slot, lanes)
        require(0 <= page < public["device"]["pages"], "inspection page is outside viewport budget")
        if current_page != page:
            if opens == view_limit:
                stop = "view_budget"
                break
            consume({"op": "open", "page": page}, "page acquisition event")
            current_page, opens = page, opens + 1
        require(len(prefix) < len(observations), "controller requires a missing observation")
        observation = observations[len(prefix)]
        record(observation, ("slot", "value"), "paid observation")
        equal(observation["slot"], slot, "controller selected site")
        reading = observation["value"]
        require(type(reading) is int, "physical observation is not an integer")
        require(abs(reading - scene["sites"][slot]) <= public["device"]["error"],
                "physical observation exceeds allowed location error")
        consume({"op": "inspect", "page": page, "row": row,
                 "slot": slot, "value": reading}, "inspection event")
        prefix.append(observation)
    require(len(prefix) == len(observations), "observations remain after controller stop")
    require(event_position == len(events), "events remain after controller stop")
    equal(run["stop_reason"], stop, "controller stop reason")
    equal(run["result"], inferred, "final evidence and verdict")
    costs = {
        "inspections": len(prefix), "site_selections": len(prefix),
        "view_acquisitions": opens,
        "selected_address_bits": len(prefix) * address_width(public["slots"]),
        "stored_marks": public["slots"], "stored_pages": public["required_pages"],
        "precision_upgrades": 0,
    }
    equal(run["costs"], costs, "complete resource ledger")
    if inferred["status"] == "definite":
        equal(inferred["answer"], source_answer(source, query), "original-source answer")
    else:
        require(inferred["answer"] is None, "a nondefinite result asserts an answer")
    return {"status": inferred["status"], "inspections": len(prefix), "view_acquisitions": opens}


def check_case(case):
    """Verify a fresh scene, all acquisition transcripts, and optional evidence reuse."""
    try:
        require(type(case) is dict, "case: expected a record")
        require({"public", "source", "scene", "runs"} <= set(case), "case: missing fields")
        public, scene = case["public"], case["scene"]
        check_public(public)
        require(public["status"] == "ready", "case has no complete scene at its declared budget")
        raw_source = case["source"]
        require(type(raw_source) is list and len(raw_source) == public["n"], "source: incorrect arity")
        source = [fraction(value, "source value") for value in raw_source]
        require(all(Fraction(0) <= value <= Fraction(1) for value in source), "source value outside [0,1]")
        affine = [source[term["i"]] + fraction(term["shift"], "term shift") for term in public["terms"]]
        ranks = [len({lower for lower in affine if lower < value}) for value in affine]
        sites = [public["step"] * digit for rank in ranks
                 for digit in numeral(rank, public["base"], public["digits"])]
        equal(scene, {"schema": "measurement-scene/1", "sites": sites}, "scene dimensions and source-derived sites")
        require(type(case["runs"]) is list, "runs: expected a list")
        report = {"runs": len(case["runs"]), "reuses": 0,
                  "terms": len(affine), "marks": len(sites), "pages": public["required_pages"],
                  "inspections": 0, "view_acquisitions": 0,
                  "definite": 0, "unknown": 0, "unsupported": 0, "inconsistent": 0}
        for index, run in enumerate(case["runs"]):
            try:
                checked = check_run(public, scene, source, run)
            except CheckError as exc:
                raise CheckError(f"run {index}: {exc}") from exc
            report[checked["status"]] += 1
            report["inspections"] += checked["inspections"]
            report["view_acquisitions"] += checked["view_acquisitions"]
        reuses = case.get("reuses", [])
        require(type(reuses) is list, "reuses: expected a list")
        for index, reuse in enumerate(reuses):
            record(reuse, ("from_run", "query", "result", "new_inspections", "new_view_acquisitions"), "reuse")
            prior = natural(reuse["from_run"], "reuse.from_run")
            require(prior < len(case["runs"]), "reuse refers to a nonexistent transcript")
            equal(reuse["new_inspections"], 0, "reuse inspection charge")
            equal(reuse["new_view_acquisitions"], 0, "reuse acquisition charge")
            expected = reader_result(public, reuse["query"], case["runs"][prior]["observations"])
            equal(reuse["result"], expected, f"reuse {index} observation-only evidence")
            if expected["status"] == "definite":
                equal(expected["answer"], source_answer(source, reuse["query"]), f"reuse {index} source answer")
            report["reuses"] += 1
        return report
    except CheckError:
        raise
    except (KeyError, TypeError, IndexError, ValueError, OverflowError) as exc:
        raise CheckError(f"malformed certificate: {exc}") from exc
