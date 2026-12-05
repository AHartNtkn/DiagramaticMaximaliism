#!/usr/bin/env python3
"""Derive graphical decision records from native destructive-panel laws.

Python 3.10+, standard library only.  No sufficient record, controller,
coverage relation, or compressed game is accepted as input.

Finite input expressions are 0/1 or one-key dictionaries:
  {"bit": name}, {"mode_is": label}, {"not": expression},
  {"xor": [expressions]}, {"and": [expressions]},
  {"or": [expressions]}, {"if": [condition, then, else]}.

The native mode is flashed before the fresh reader chooses one destructive
opening, or after an irreversible panel commitment.  A programmable capture
table is installed before the run.  While the flash remains visible it may
set one marker to a compiled position; the flash then disappears.  The fresh
reader sees only that marker and the source-independent panel interface.
One opening returns one bit and destroys all alternative access.

The finite compiler derives columns (panel, unary decoder), then solves the
resulting cover exactly.  It minimizes the worst opening-plus-decoding cost
for a supplied marker capacity.  Other acquisition/update/readback counts
are reported separately and are not included in that optimization claim.

The structural replica compiler works directly from port counts and numbers
of marked copies.  It does not enumerate modes, payload assignments, or
histories.  It also composes homogeneous recursive corridors, whose enter
operation yields a sealed child and NO payload bit.  Only the terminal Leaf
operation yields a bit.  Old site labels, paths, and action logs are absent
from the next reader's view.
"""

from __future__ import annotations

from copy import deepcopy
import itertools
import random
from typing import Any


DECODERS = ("zero", "one", "id", "not")


def decode(name: str, bit: int) -> int:
    if name == "zero":
        return 0
    if name == "one":
        return 1
    if name == "id":
        return bit
    if name == "not":
        return bit ^ 1
    raise ValueError("unknown unary decoder")


def binary_cells(states: int) -> int:
    if type(states) is not int or states < 1:
        raise ValueError("a record must have at least one state")
    return (states - 1).bit_length()



def expression(value: Any, bits: set[str], modes: set[str]) -> None:
    if type(value) is int and value in (0, 1):
        return
    if not isinstance(value, dict) or len(value) != 1:
        raise ValueError("an expression must be a bit or a one-key dictionary")
    op, arg = next(iter(value.items()))
    if op == "bit":
        if arg not in bits:
            raise ValueError(f"unknown payload bit {arg!r}")
    elif op == "mode_is":
        if arg not in modes:
            raise ValueError(f"unknown mode {arg!r}")
    elif op == "not":
        expression(arg, bits, modes)
    elif op in ("xor", "and", "or"):
        if not isinstance(arg, list):
            raise ValueError(f"{op} needs an expression list")
        for child in arg:
            expression(child, bits, modes)
    elif op == "if":
        if not isinstance(arg, list) or len(arg) != 3:
            raise ValueError("if needs condition, then, else")
        for child in arg:
            expression(child, bits, modes)
    else:
        raise ValueError(f"unknown expression operator {op!r}")


def evaluate(expr: Any, mode: str, payload: dict[str, int]) -> int:
    if type(expr) is int:
        return expr
    op, arg = next(iter(expr.items()))
    if op == "bit":
        return payload[arg]
    if op == "mode_is":
        return int(mode == arg)
    if op == "not":
        return evaluate(arg, mode, payload) ^ 1
    if op == "xor":
        answer = 0
        for child in arg:
            answer ^= evaluate(child, mode, payload)
        return answer
    if op == "and":
        return int(all(evaluate(child, mode, payload) for child in arg))
    if op == "or":
        return int(any(evaluate(child, mode, payload) for child in arg))
    if op == "if":
        return evaluate(arg[1] if evaluate(arg[0], mode, payload) else arg[2],
                        mode, payload)
    raise ValueError("unvalidated expression")


def validate(source: dict[str, Any]) -> None:
    for name in ("modes", "payload_bits"):
        values = source[name]
        if (not isinstance(values, list)
                or any(not isinstance(x, str) or not x for x in values)
                or len(set(values)) != len(values)):
            raise ValueError(f"{name} must be a list of distinct nonempty strings")
    if not source["modes"]:
        raise ValueError("at least one mode is required")
    if source.get("mode_timing", "before_choice") not in ("before_choice", "after_commit"):
        raise ValueError("unknown mode timing")
    panels = source["panels"]
    if not isinstance(panels, list) or not panels:
        raise ValueError("at least one native panel is required")
    names: set[str] = set()
    for panel in panels:
        name = panel["id"]
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("panel IDs must be distinct nonempty strings")
        names.add(name)
        if type(panel["open_cost"]) is not int or panel["open_cost"] < 0:
            raise ValueError("opening costs must be nonnegative integers")
        expression(panel["value"], set(source["payload_bits"]), set(source["modes"]))
    expression(source["target"], set(source["payload_bits"]), set(source["modes"]))
    for decoder, cost in source.get("decoder_costs", {}).items():
        if decoder not in DECODERS or type(cost) is not int or cost < 0:
            raise ValueError("decoder costs must be nonnegative integers")


def payloads(source: dict[str, Any]):
    names = source["payload_bits"]
    for values in itertools.product((0, 1), repeat=len(names)):
        yield dict(zip(names, values))


def derive_columns(source: dict[str, Any]) -> list[dict[str, Any]]:
    """Derive every valid continuation from native expressions, not a game."""
    validate(source)
    all_payloads = list(payloads(source))
    rows: dict[str, list[tuple[dict[str, int], int, list[int]]]] = {}
    for mode in source["modes"]:
        rows[mode] = [(p, evaluate(source["target"], mode, p),
                       [evaluate(panel["value"], mode, p) for panel in source["panels"]])
                      for p in all_payloads]
    result = []
    for panel_index, panel in enumerate(source["panels"]):
        for decoder in DECODERS:
            covers = []
            witnesses = []
            for mode in source["modes"]:
                bad = next(((p, target, values[panel_index]) for p, target, values in rows[mode]
                            if decode(decoder, values[panel_index]) != target), None)
                if bad is None:
                    covers.append(mode)
                else:
                    p, target, observed = bad
                    witnesses.append({"mode": mode, "payload": p,
                                      "observed": observed, "required": target,
                                      "returned": decode(decoder, observed)})
            mask = sum(1 << i for i, mode in enumerate(source["modes"]) if mode in covers)
            result.append({"id": len(result), "panel": panel["id"], "decoder": decoder,
                           "covers": covers, "cover_mask": mask,
                           "open_cost": panel["open_cost"],
                           "decode_cost": source.get("decoder_costs", {}).get(decoder, 1),
                           "cost": panel["open_cost"]
                           + source.get("decoder_costs", {}).get(decoder, 1),
                           "invalidity_witnesses": witnesses})
    return result


def minimum_cover(columns: list[dict[str, Any]], mode_count: int,
                  eligible: list[int] | None = None) -> dict[str, Any]:
    """Exact cover DP with a complete, independently checkable recurrence table.

    d(S)=1+min_c d(S minus coverage(c)); only strict subproblems are used.
    The table certifies lower bounds, as well as the returned attainable cover.
    """
    if eligible is None:
        eligible = list(range(len(columns)))
    full = (1 << mode_count) - 1
    infinity = mode_count + 1
    distance = [infinity] * (full + 1)
    choice: list[int | None] = [None] * (full + 1)
    distance[0] = 0
    for mask in range(1, full + 1):
        for index in eligible:
            remaining = mask & ~columns[index]["cover_mask"]
            if remaining == mask:
                continue
            candidate = 1 + distance[remaining]
            if candidate < distance[mask]:
                distance[mask] = candidate
                choice[mask] = index
    if distance[full] == infinity:
        selected = None
        required = None
    else:
        required = distance[full]
        selected = []
        mask = full
        while mask:
            index = choice[mask]
            if index is None:
                raise AssertionError("incomplete cover reconstruction")
            selected.append(index)
            mask &= ~columns[index]["cover_mask"]
    return {"required_states": required, "selected_columns": selected,
            "eligible_columns": eligible,
            "distance": [None if x == infinity else x for x in distance]}


def check_cover_table(columns: list[dict[str, Any]], mode_count: int,
                      certificate: dict[str, Any]) -> None:
    table = certificate["distance"]
    if len(table) != 1 << mode_count or table[0] != 0:
        raise AssertionError("invalid cover table extent or origin")
    for mask in range(1, len(table)):
        values = []
        for index in certificate["eligible_columns"]:
            smaller = mask & ~columns[index]["cover_mask"]
            if smaller != mask and table[smaller] is not None:
                values.append(1 + table[smaller])
        expected = min(values) if values else None
        if table[mask] != expected:
            raise AssertionError("cover recurrence is false")
    if table[-1] != certificate["required_states"]:
        raise AssertionError("reported minimum differs from its certificate")
    chosen = certificate["selected_columns"]
    if chosen is not None:
        if len(chosen) != table[-1] or any(i not in certificate["eligible_columns"] for i in chosen):
            raise AssertionError("invalid covering action list")
        union = 0
        for i in chosen:
            union |= columns[i]["cover_mask"]
        if union != (1 << mode_count) - 1:
            raise AssertionError("chosen columns do not cover every mode")


def cost_cover(columns: list[dict[str, Any]], mode_count: int, capacity: int,
               eligible: list[int] | None = None) -> dict[str, Any] | None:
    if eligible is None:
        eligible = list(range(len(columns)))
    previous = None
    for threshold in sorted({columns[i]["cost"] for i in eligible}):
        permitted = [i for i in eligible if columns[i]["cost"] <= threshold]
        cert = minimum_cover(columns, mode_count, permitted)
        if cert["required_states"] is not None and cert["required_states"] <= capacity:
            return {"threshold": threshold, "cover_certificate": cert,
                    "lower_threshold_certificate": previous}
        previous = {"threshold": threshold, "cover_certificate": cert}
    return None


def collision_for(source: dict[str, Any], panel_id: str, mode: str) -> dict[str, Any] | None:
    panel = next(p for p in source["panels"] if p["id"] == panel_id)
    seen: dict[tuple[int, int], dict[str, int]] = {}
    for payload in payloads(source):
        observed = evaluate(panel["value"], mode, payload)
        target = evaluate(source["target"], mode, payload)
        opposite = seen.get((observed, target ^ 1))
        if opposite is not None:
            return {"panel": panel_id, "mode": mode, "same_observed_bit": observed,
                    "first_payload": opposite, "second_payload": payload,
                    "first_required": target ^ 1, "second_required": target}
        seen[(observed, target)] = payload
    return None


def partial_answers(source: dict[str, Any]) -> list[dict[str, Any]]:
    """Exact possibilities after a fixed opening, even if full mode is retained."""
    result = []
    for panel in source["panels"]:
        for mode in source["modes"]:
            possible = {0: set(), 1: set()}
            for payload in payloads(source):
                possible[evaluate(panel["value"], mode, payload)].add(
                    evaluate(source["target"], mode, payload))
            for observed, answers in possible.items():
                if answers:
                    result.append({"panel": panel["id"], "mode": mode,
                                   "observed": observed, "possible_initial_answers": sorted(answers)})
    return result


def synthesize(source: dict[str, Any], capacity_states: int | None = None) -> dict[str, Any]:
    columns = derive_columns(source)
    count = len(source["modes"])
    timing = source.get("mode_timing", "before_choice")
    if capacity_states is not None and (type(capacity_states) is not int or capacity_states < 1):
        raise ValueError("capacity_states must be positive")
    groups = ([list(range(len(columns)))] if timing == "before_choice" else
              [[i for i, c in enumerate(columns) if c["panel"] == p["id"]]
               for p in source["panels"]])
    group_certificates = [minimum_cover(columns, count, group) for group in groups]
    possible_required = [c["required_states"] for c in group_certificates
                         if c["required_states"] is not None]
    minimum = min(possible_required) if possible_required else None
    result: dict[str, Any] = {
        "source_laws": deepcopy(source), "native_timing": timing,
        "scope": "one mode-only flash; one irreversible opening; fresh reader sees only compiled marker",
        "minimum_record_states": minimum,
        "minimum_binary_cells": None if minimum is None else binary_cells(minimum),
        "capacity_states": capacity_states,
        "derived_columns": columns, "minimum_cover_certificates": group_certificates,
        "raw_source_modes": source["modes"],
    }
    if minimum is None:
        result["status"] = "impossible_for_any_record"
        if timing == "after_commit":
            result["all_fixed_openings_defeated"] = [
                next(w for mode in source["modes"]
                     if (w := collision_for(source, panel["id"], mode)) is not None)
                for panel in source["panels"]]
        else:
            bad_mode = next(mode for mode in source["modes"]
                            if not any(mode in c["covers"] for c in columns))
            result["mode_with_no_valid_continuation"] = bad_mode
            result["all_openings_defeated_in_that_mode"] = [
                collision_for(source, panel["id"], bad_mode) for panel in source["panels"]]
        result["strongest_answers_with_full_mode"] = partial_answers(source)
        return result
    capacity = minimum if capacity_states is None else capacity_states
    result["capacity_states"] = capacity
    if capacity < minimum:
        result["status"] = "insufficient_record"
        result["obstruction"] = (
            "Each record state fixes a panel and unary decoder. Their valid-mode sets must cover all modes. "
            "The certified minimum cover exceeds the capacity.")
        return result
    group_cost_certificates = [cost_cover(columns, count, capacity, group) for group in groups]
    candidates = [candidate for candidate in group_cost_certificates if candidate is not None]
    optimum = min(candidates, key=lambda x: (x["threshold"],
                  x["cover_certificate"]["required_states"],
                  x["cover_certificate"]["selected_columns"]))
    selected = optimum["cover_certificate"]["selected_columns"]
    codebook = [{"record": code, "column": index, "panel": columns[index]["panel"],
                 "decoder": columns[index]["decoder"], "valid_modes": columns[index]["covers"],
                 "native_meaning": "The initial mode belongs to this valid-mode set; this panel and decoder return the initial task value."}
                for code, index in enumerate(selected)]
    capture = {mode: next(c["record"] for c in codebook if mode in c["valid_modes"])
               for mode in source["modes"]}
    result.update({"status": "possible", "used_record_states": len(codebook),
                   "used_binary_cells": binary_cells(len(codebook)),
                   "maximum_open_plus_decode_cost": optimum["threshold"],
                   "cost_optimality_certificate": optimum,
                   "cost_certificates_for_all_allowed_commitments": group_cost_certificates,
                   "capture_table_installed_before_flash": capture,
                   "codebook": codebook,
                   "capture_instructions": [
                       {"while_visible_mode_is": mode, "set_marker_to": capture[mode],
                        "then": "erase the flash and normalize the panel interface before handoff"}
                       for mode in source["modes"]],
                   "fresh_reader_instructions": [
                       {"if_marker_is": c["record"], "open": c["panel"],
                        "return_unary_decoder": c["decoder"]} for c in codebook],
                   "worst_fixed_operation_counts": {
                       "compulsory_mode_flash": 1,
                       "marker_writes": int(len(codebook) > 1),
                       "marker_readback": int(len(codebook) > 1),
                       "destructive_openings": 1, "answer_decodings": 1},
                   "objective_scope": "opening cost plus decoder cost; storage, flash, writes, and marker reads separately reported"})
    if timing == "after_commit":
        result["panel_committed_before_flash"] = codebook[0]["panel"]
        if any(c["panel"] != codebook[0]["panel"] for c in codebook):
            raise AssertionError("a late mode cannot choose the earlier commitment")
    check_plan(source, result)
    return result


def check_plan(source: dict[str, Any], plan: dict[str, Any]) -> None:
    if plan["source_laws"] != deepcopy(source):
        raise AssertionError("the record certificate belongs to another native source")
    if plan["native_timing"] != source.get("mode_timing", "before_choice"):
        raise AssertionError("plan changes the order of native access")
    if plan["status"] not in ("possible", "impossible_for_any_record", "insufficient_record"):
        raise AssertionError("unknown plan status")
    columns = derive_columns(source)
    if columns != plan["derived_columns"]:
        raise AssertionError("claimed native continuation columns are false")
    groups = ([list(range(len(columns)))]
              if source.get("mode_timing", "before_choice") == "before_choice" else
              [[i for i, c in enumerate(columns) if c["panel"] == p["id"]]
               for p in source["panels"]])
    if len(plan["minimum_cover_certificates"]) != len(groups):
        raise AssertionError("missing an allowed commitment in the cover certificate")
    for group, certificate in zip(groups, plan["minimum_cover_certificates"]):
        if certificate["eligible_columns"] != group:
            raise AssertionError("cover certificate omitted a native continuation")
        check_cover_table(columns, len(source["modes"]), certificate)
    attainable = [c["required_states"] for c in plan["minimum_cover_certificates"]
                  if c["required_states"] is not None]
    minimum = min(attainable) if attainable else None
    if plan["minimum_record_states"] != minimum:
        raise AssertionError("reported record optimum differs from the complete cover recurrence")
    if plan["minimum_binary_cells"] != (None if minimum is None else binary_cells(minimum)):
        raise AssertionError("binary storage count disagrees with the state count")
    if plan["status"] == "impossible_for_any_record" and minimum is not None:
        raise AssertionError("a feasible source was called impossible")
    if plan["status"] == "insufficient_record" and (minimum is None or minimum <= plan["capacity_states"]):
        raise AssertionError("the stated capacity obstruction is false")
    if plan["status"] != "possible":
        return
    if (type(plan["capacity_states"]) is not int or plan["capacity_states"] < 1
            or minimum is None or minimum > plan["capacity_states"]):
        raise AssertionError("the claimed successful capacity is infeasible")
    if not isinstance(plan["codebook"], list) or not plan["codebook"]:
        raise AssertionError("a successful codebook cannot be empty")
    if len(plan["codebook"]) > plan["capacity_states"]:
        raise AssertionError("record exceeds capacity")
    if (plan["used_record_states"] != len(plan["codebook"])
            or plan["used_binary_cells"] != binary_cells(len(plan["codebook"]))):
        raise AssertionError("reported implemented storage differs from the codebook")
    cost_certificates = plan["cost_certificates_for_all_allowed_commitments"]
    if len(cost_certificates) != len(groups):
        raise AssertionError("cost certificate omitted an allowed earlier commitment")
    attainable_costs = []
    for group, certificate, minimum_certificate in zip(groups, cost_certificates,
                                                       plan["minimum_cover_certificates"]):
        if certificate is None:
            required = minimum_certificate["required_states"]
            if required is not None and required <= plan["capacity_states"]:
                raise AssertionError("feasible commitment omitted from cost comparison")
            continue
        threshold = certificate["threshold"]
        costs = sorted({columns[i]["cost"] for i in group})
        if threshold not in costs:
            raise AssertionError("cost threshold is not a native continuation cost")
        expected_eligible = [i for i in group if columns[i]["cost"] <= threshold]
        if certificate["cover_certificate"]["eligible_columns"] != expected_eligible:
            raise AssertionError("cost certificate omitted an affordable continuation")
        check_cover_table(columns, len(source["modes"]), certificate["cover_certificate"])
        required = certificate["cover_certificate"]["required_states"]
        if required is None or required > plan["capacity_states"]:
            raise AssertionError("claimed cost threshold is not achievable")
        lower_costs = [cost for cost in costs if cost < threshold]
        previous = certificate["lower_threshold_certificate"]
        if lower_costs:
            if previous is None or previous["threshold"] != max(lower_costs):
                raise AssertionError("cost certificate skipped the previous distinct cost")
            previous_eligible = [i for i in group if columns[i]["cost"] <= previous["threshold"]]
            if previous["cover_certificate"]["eligible_columns"] != previous_eligible:
                raise AssertionError("lower-threshold obstruction omitted an affordable continuation")
            check_cover_table(columns, len(source["modes"]), previous["cover_certificate"])
            required = previous["cover_certificate"]["required_states"]
            if required is not None and required <= plan["capacity_states"]:
                raise AssertionError("a lower reported threshold is already feasible")
        elif previous is not None:
            raise AssertionError("there is no smaller distinct cost threshold")
        attainable_costs.append(threshold)
    optimum = plan["cost_optimality_certificate"]
    if (plan["maximum_open_plus_decode_cost"] != min(attainable_costs)
            or optimum["threshold"] != min(attainable_costs)
            or optimum not in cost_certificates):
        raise AssertionError("cost threshold is not globally optimal over allowed commitments")
    selected = optimum["cover_certificate"]["selected_columns"]
    if [c["column"] for c in plan["codebook"]] != selected:
        raise AssertionError("codebook does not implement the certified optimal cover")
    for code, entry in enumerate(plan["codebook"]):
        column = columns[entry["column"]]
        if (entry["record"] != code or entry["panel"] != column["panel"]
                or entry["decoder"] != column["decoder"]
                or entry["valid_modes"] != column["covers"]):
            raise AssertionError("codebook has an incorrect native continuation")
    for mode in source["modes"]:
        record = plan["capture_table_installed_before_flash"][mode]
        if type(record) is not int or not 0 <= record < len(plan["codebook"]):
            raise AssertionError("capture table names an invalid marker position")
        continuation = plan["codebook"][record]
        panel = next(p for p in source["panels"] if p["id"] == continuation["panel"])
        for payload in payloads(source):
            actual = decode(continuation["decoder"], evaluate(panel["value"], mode, payload))
            expected = evaluate(source["target"], mode, payload)
            if actual != expected:
                raise AssertionError("generated native protocol returns a false initial fact")
    if source.get("mode_timing", "before_choice") == "after_commit":
        if (len({c["panel"] for c in plan["codebook"]}) != 1
                or plan["panel_committed_before_flash"] != plan["codebook"][0]["panel"]):
            raise AssertionError("late flash changed an earlier panel choice")


def execute(source: dict[str, Any], plan: dict[str, Any], mode: str,
            payload: dict[str, int]) -> dict[str, Any]:
    """Simulation/audit harness, separate from the two reader primitives below.

    This harness intentionally retains an audit trace and the initial oracle
    values.  Neither is passed to capture_mode or fresh_panel_continuation.
    """
    check_plan(source, plan)
    if plan["status"] != "possible":
        raise ValueError("cannot execute an impossible plan")
    if mode not in source["modes"] or set(payload) != set(source["payload_bits"]):
        raise ValueError("initial source is outside the contract")
    if any(type(x) is not int or x not in (0, 1) for x in payload.values()):
        raise ValueError("payload values must be bits")
    panel_values = {p["id"]: evaluate(p["value"], mode, payload) for p in source["panels"]}
    trace: list[dict[str, Any]] = []
    if plan["native_timing"] == "after_commit":
        fixed = plan["panel_committed_before_flash"]
        panel_values = {fixed: panel_values[fixed]}
        trace.append({"operation": "irreversible_commit", "panel": fixed,
                      "mode_observed_yet": False, "other_panels": "erased"})
    trace.append({"operation": "native_mode_flash", "currently_visible": mode,
                  "capture_table_already_installed": True})
    record = capture_mode(plan, mode)
    trace.append({"operation": "compiled_SetMark" if plan["used_record_states"] > 1
                  else "constant_record_needs_no_write", "record": record,
                  "mode_still_visible_during_update": True})
    view = {"phase": "fresh_reader_handoff", "record": record,
            "visible_panel_ids": list(panel_values), "flash": "erased",
            "reader_location": "canonical", "retained_action_log": None}
    trace.append(view)

    chosen, decoder_name = fresh_panel_continuation(plan, view)
    observed = panel_values[chosen]
    panel_values = {chosen: observed}
    trace.append({"operation": "open_and_erase_alternatives", "panel": chosen,
                  "currently_visible_bit": observed})
    answer = decode(decoder_name, observed)
    trace.append({"operation": "readback", "decoder": decoder_name,
                  "answer_about_initial_source": answer})
    expected = evaluate(source["target"], mode, payload)
    if answer != expected:
        raise AssertionError("trace failed")
    return {"source_laws": deepcopy(source),
            "audit_only_initial_mode": mode, "audit_only_initial_payload": payload,
            "audit_log_is_not_a_reader_memory_channel": True,
            "steps": trace, "answer": answer, "initial_target_verified": expected}


def capture_mode(public_plan: dict[str, Any], current_flash: str) -> int:
    """Installed table acts while its mode input remains natively visible."""
    record = public_plan["capture_table_installed_before_flash"][current_flash]
    if type(record) is not int or not 0 <= record < len(public_plan["codebook"]):
        raise ValueError("invalid compiled marker position")
    return record


def fresh_panel_continuation(public_plan: dict[str, Any], fresh_view: dict[str, Any]) -> tuple[str, str]:
    """No original mode, payload assignment, old reader, or history is input."""
    record = fresh_view["record"]
    if type(record) is not int or not 0 <= record < len(public_plan["codebook"]):
        raise ValueError("invalid marker position at fresh-reader handoff")
    instruction = public_plan["codebook"][record]
    if instruction["panel"] not in fresh_view["visible_panel_ids"]:
        raise ValueError("compiled continuation requests an unavailable panel")
    return instruction["panel"], instruction["decoder"]


def replica_structure(levels: list[dict[str, int]], capacity_states: int | None = None,
                      final_answer_record: bool = False) -> dict[str, Any]:
    """Output-sensitive structural synthesis; no mode or history enumeration."""
    if type(final_answer_record) is not bool:
        raise ValueError("final_answer_record must be Boolean")
    if not isinstance(levels, list) or not levels:
        raise ValueError("a corridor needs at least one gate level")
    compiled = []
    for level, spec in enumerate(levels):
        ports, good = spec["ports"], spec["good"]
        if type(ports) is not int or type(good) is not int or not 1 <= good <= ports:
            raise ValueError("each gate requires 1 <= good <= ports")
        required = ports - good + 1
        chosen = list(range(required))
        compiled.append({"public_level": level, "ports": ports, "good": good,
                         "minimum_states": required, "chosen_ports": chosen,
                         "default_record": 0,
                         "capture_rule": "scan every flag; while record=0, first marked port j with 1<=j<minimum_states sets record=j",
                         "action_rule": "after all flags disappear, enter port equal to the marker",
                         "attainment_certificate": {
                             "unrepresented_ports": ports - required,
                             "fewer_than_good": ports - required < good},
                         "necessity_certificate": {
                             "any_smaller_action_set_has_complement_at_least": good,
                             "adversarial_support": "choose good ports outside that action set",
                             "indistinguishable_targets": [0, 1],
                             "unchosen_root_bit_is_erased": True}})
    decision = max(x["minimum_states"] for x in compiled)
    required = max(decision, 2 if final_answer_record else 1)
    capacity = required if capacity_states is None else capacity_states
    if type(capacity) is not int or capacity < 1:
        raise ValueError("capacity_states must be positive")
    native_contract = {"levels": levels,
                       "grammar": "ReplicaGate(ports, good, same_next_type); terminal Leaf(bit)",
                       "enter": "sealed child, siblings erased, canonical rebase, no bit or site returned",
                       "terminal": "read Leaf bit; optionally clear it for a final record-only handoff"}
    return {"source_grammar": "ReplicaGate(ports, good, same_next_type); terminal Leaf(bit)",
            "native_contract": deepcopy(native_contract),
            "native_enter_result": "sealed child only; no payload observation",
            "public_phase": "level and compulsory scan index; independent of initial values and supports",
            "rebase": "same canonical next interface; no old port, path, action log, or old reader memory",
            "levels": compiled, "minimum_decision_states": decision,
            "terminal_answer_states_if_it_must_survive": 2,
            "final_answer_record_required": final_answer_record,
            "minimum_peak_states": required, "minimum_peak_binary_cells": binary_cells(required),
            "capacity_states": capacity,
            "status": "possible" if capacity >= required else "insufficient_record",
            "fixed_native_operation_counts": {
                "membership_flashes": sum(x["ports"] for x in compiled),
                "capture_rule_evaluations": sum(x["ports"] for x in compiled),
                "destructive_enters": len(compiled), "terminal_leaf_reads": 1,
                "marker_initializations": len(compiled),
                "additional_marker_writes_at_most": len(compiled),
                "marker_readbacks": len(compiled), "answer_readbacks": 1,
                "terminal_record_writes": int(final_answer_record),
                "terminal_record_readbacks": int(final_answer_record),
                "terminal_native_clears": int(final_answer_record)},
            "optimization_scope": "exact minimum peak record states; operation counts are for this compiled implementation"}


def check_replica_plan(levels: list[dict[str, int]], plan: dict[str, Any]) -> None:
    expected = replica_structure(levels, plan["capacity_states"], plan["final_answer_record_required"])
    if plan != expected:
        raise AssertionError("structural plan or certificate does not match the native source grammar")


def defeat_small_action_set(ports: int, good: int, actions: list[int]) -> dict[str, Any]:
    if len(set(actions)) != len(actions) or any(not 0 <= x < ports for x in actions):
        raise ValueError("invalid action set")
    outside = [i for i in range(ports) if i not in actions]
    if len(outside) < good:
        raise ValueError("this action set already hits every allowed support")
    support = outside[:good]
    return {"good_support": support, "possible_chosen_actions": actions,
            "all_choices_are_unmarked": not (set(support) & set(actions)),
            "two_original_root_values": [0, 1],
            "chosen_bad_subtrees_can_be_identical_in_both_sources": True}


def make_corridor(levels: list[dict[str, int]], target: int, seed: int) -> dict[str, Any]:
    replica_structure(levels)
    if target not in (0, 1):
        raise ValueError("target must be a bit")
    rng = random.Random(seed)

    def build(level: int, value: int):
        if level == len(levels):
            return {"leaf": value}
        spec = levels[level]
        support = sorted(rng.sample(range(spec["ports"]), spec["good"]))
        return {"support": support,
                "children": [build(level + 1, value if j in support else rng.randrange(2))
                             for j in range(spec["ports"])]}

    return build(0, target)


def corridor_value(levels: list[dict[str, int]], tree: dict[str, Any], level: int = 0) -> int:
    """Audit-side validation only.  The reader protocol never calls this."""
    if level == len(levels):
        if set(tree) != {"leaf"} or type(tree["leaf"]) is not int or tree["leaf"] not in (0, 1):
            raise ValueError("invalid terminal leaf")
        return tree["leaf"]
    spec = levels[level]
    support = tree["support"]
    if (len(support) != spec["good"] or len(set(support)) != len(support)
            or any(type(x) is not int or not 0 <= x < spec["ports"] for x in support)
            or len(tree["children"]) != spec["ports"]):
        raise ValueError("invalid native gate")
    values = [corridor_value(levels, child, level + 1) for child in tree["children"]]
    marked_values = {values[j] for j in support}
    if len(marked_values) != 1:
        raise ValueError("marked child denotations do not equal one parent value")
    return values[support[0]]


class NativeCorridor:
    """Only these operations are granted to the generated protocol.

    Python initialization copies the supplied fixture to isolate a simulation;
    this is not an inspection capability.  The reader has no clone/reset API.
    """

    def __init__(self, levels: list[dict[str, int]], tree: dict[str, Any], *,
                 source_already_validated: bool = False):
        if not isinstance(levels, list):
            raise ValueError("native levels must be a list")
        for level in levels:
            ports, good = level["ports"], level["good"]
            if type(ports) is not int or type(good) is not int or not 1 <= good <= ports:
                raise ValueError("native ports/support size must satisfy 1 <= good <= ports")
        if not source_already_validated:
            corridor_value(levels, tree)
        self._levels = deepcopy(levels)
        self._current = deepcopy(tree)
        self.level = 0
        self._next_flag = 0
        self._capture_finished = False
        self._leaf_finished = False

    def public_contract(self) -> dict[str, Any]:
        return {"levels": deepcopy(self._levels),
                "grammar": "ReplicaGate(ports, good, same_next_type); terminal Leaf(bit)",
                "enter": "sealed child, siblings erased, canonical rebase, no bit or site returned",
                "terminal": "read Leaf bit; optionally clear it for a final record-only handoff"}

    def membership_flash(self, port: int) -> int:
        if self.level == len(self._levels) or self._capture_finished or port != self._next_flag:
            raise ValueError("illegal or out-of-order membership observation")
        result = int(port in self._current["support"])
        if result:
            self._current["support"].remove(port)
        self._next_flag += 1
        return result

    def finish_capture(self) -> None:
        if (self.level == len(self._levels) or self._capture_finished
                or self._next_flag != self._levels[self.level]["ports"]):
            raise ValueError("handoff is permitted only after all compulsory flashes")
        del self._current["support"]
        self._capture_finished = True

    def enter(self, port: int) -> None:
        if not self._capture_finished or not 0 <= port < self._levels[self.level]["ports"]:
            raise ValueError("illegal entry")
        self._current = self._current["children"][port]
        self.level += 1
        self._next_flag = 0
        self._capture_finished = False
        # No payload value, previous port, path, or site identity is returned.

    def read_leaf(self) -> int:
        if self.level != len(self._levels) or self._leaf_finished:
            raise ValueError("a sealed internal child has no readable payload")
        return self._current["leaf"]

    def finish_leaf_capture(self) -> None:
        if self.level != len(self._levels) or self._leaf_finished:
            raise ValueError("no current Leaf reading may be cleared")
        del self._current["leaf"]
        self._leaf_finished = True


def capture_stream(stage: dict[str, Any], native: NativeCorridor, audit_sink=None) -> int:
    """Only the marker survives this phase; current flashes are local to it.

    The optional sink is external instrumentation with additional retention.
    Its return value is ignored, and the controller cannot read its history.
    Without it no list of flags or earlier observations is constructed.
    """
    record = 0
    if audit_sink is not None:
        audit_sink({"kind": "initialize", "public_level": stage["public_level"], "marker": 0})
    for port in range(stage["ports"]):
        current_flag = native.membership_flash(port)
        changed = record == 0 and 1 <= port < stage["minimum_states"] and current_flag == 1
        if changed:
            record = port
        if audit_sink is not None:
            audit_sink({"kind": "flash", "public_level": stage["public_level"],
                        "public_scan_index": port, "current_native_flag": current_flag,
                        "marker_after_update": record, "marker_changed": bool(changed)})
        del current_flag, changed
    native.finish_capture()
    # current_flag, changed, and the scan cursor leave scope before handoff.
    return record


def fresh_corridor_action(public_stage: dict[str, Any], fresh_view: dict[str, Any]) -> int:
    record = fresh_view["marker"]
    if type(record) is not int or not 0 <= record < len(public_stage["chosen_ports"]):
        raise ValueError("invalid corridor marker at handoff")
    return public_stage["chosen_ports"][record]


def enter_from_record(stage: dict[str, Any], record: int, native: NativeCorridor,
                      audit_sink=None) -> None:
    fresh_view = {"public_level": stage["public_level"], "phase": "gate_handoff",
                  "marker": record, "panel_labels": list(range(stage["ports"])),
                  "location": "canonical", "previous_port_or_path": None,
                  "membership_flags": "all erased", "payload_bit": "not observed"}
    chosen = fresh_corridor_action(stage, fresh_view)
    if audit_sink is not None:
        audit_sink({"kind": "fresh_action", "public_level": stage["public_level"],
                    "fresh_reader_view": fresh_view, "enter": chosen})
    native.enter(chosen)
    # The old view, chosen site, and old record are not returned or logged here.


def run_corridor(plan: dict[str, Any], native: NativeCorridor, audit_sink=None) -> int:
    """Actual controller: no original tree, expected answer, or stored history.

    This is an information-flow model, not a Python sandbox or a claim that
    private attributes protect secrets against arbitrary Python programs.
    The allowed native API and marker capacity are explicit model premises.
    """
    contract = native.public_contract()
    check_replica_plan(contract["levels"], plan)
    if plan["native_contract"] != deepcopy(contract):
        raise AssertionError("plan was compiled for another native access law")
    if plan["status"] != "possible" or native.level != 0:
        raise ValueError("controller needs sufficient record and an unstarted source")
    for stage in plan["levels"]:
        record = capture_stream(stage, native, audit_sink)
        enter_from_record(stage, record, native, audit_sink)
        del record
    # There are no prior records or chosen-site variables in this scope.
    return terminal_readback(plan, native, audit_sink)


def terminal_readback(plan: dict[str, Any], native: NativeCorridor, audit_sink=None) -> int:
    current_bit = native.read_leaf()
    if not plan["final_answer_record_required"]:
        return current_bit
    # A native bit is still visible while this SetMark(bit) occurs.  The only
    # value passed to the final fresh reader is the declared two-state record.
    terminal_record = current_bit
    del current_bit
    native.finish_leaf_capture()
    fresh_view = {"phase": "terminal_record_handoff", "marker": terminal_record,
                  "native_leaf": "cleared", "old_reader_or_history": None}
    if audit_sink is not None:
        audit_sink({"kind": "terminal_capture", "public_level": len(plan["levels"]),
                    "operation": "SetMark(leaf_bit), clear Leaf, hand off",
                    "fresh_reader_view": fresh_view})
    return fresh_terminal_readback(fresh_view)


def fresh_terminal_readback(fresh_view: dict[str, Any]) -> int:
    bit = fresh_view["marker"]
    if type(bit) is not int or bit not in (0, 1):
        raise ValueError("terminal marker must be a bit")
    return bit


def execute_corridor(levels: list[dict[str, int]], plan: dict[str, Any],
                     tree: dict[str, Any]) -> dict[str, Any]:
    """External audit harness; its oracle/tree/log are additional retention."""
    expected = corridor_value(levels, tree)
    native = NativeCorridor(levels, tree, source_already_validated=True)
    events: list[dict[str, Any]] = []
    answer = run_corridor(plan, native, events.append)
    if answer != expected:
        raise AssertionError("corridor protocol failed to preserve its initial denotation")
    stages = []
    for level in range(len(levels)):
        local = [event for event in events if event["public_level"] == level]
        flashes = [{key: value for key, value in e.items() if key not in ("kind", "public_level")}
                   for e in local if e["kind"] == "flash"]
        action = next(e for e in local if e["kind"] == "fresh_action")
        stages.append({"initialization": "marker=0", "capture_flashes": flashes,
                       "fresh_reader_view": action["fresh_reader_view"],
                       "fresh_reader_action": {"enter": action["enter"]},
                       "native_result": "sealed next child; siblings erased; old site identity removed"})
    return {"audit_only_initial_target": expected,
            "audit_log_is_not_available_to_future_readers": True,
            "audit_instrumentation_is_additional_retention": True,
            "uninstrumented_runtime": "run_corridor(plan, native)",
            "stages": stages, "terminal_leaf_bit": answer,
            "terminal_record_handoff": next((e["fresh_reader_view"] for e in events
                                              if e["kind"] == "terminal_capture"), None),
            "initial_target_verified": answer, "peak_allowed_marker_states": plan["minimum_peak_states"],
            "executed_counts": {"membership_flashes": sum(x["ports"] for x in levels),
                                "capture_rule_evaluations": sum(x["ports"] for x in levels),
                                "marker_initializations": len(levels),
                                "data_dependent_marker_writes": sum(e["marker_changed"] for e in events if e["kind"] == "flash"),
                                "marker_reads": len(levels), "destructive_enters": len(levels),
                                "terminal_leaf_reads": 1, "answer_readbacks": 1,
                                "terminal_record_writes": int(plan["final_answer_record_required"]),
                                "terminal_record_readbacks": int(plan["final_answer_record_required"]),
                                "terminal_native_clears": int(plan["final_answer_record_required"])}}
