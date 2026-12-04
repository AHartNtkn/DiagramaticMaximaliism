"""Refresh a subject's polynomial chart and window-dependent reading comparisons."""
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

from audit import load_exact_json
import carrier_readings as bridge
from design import prepare
from reading_viewer import point_data, write_reading_viewer


def previous_json(previous, filename):
    if previous is None:
        return None
    try:
        return load_exact_json(previous / filename)
    except (OSError, ValueError):
        return None


def checked_previous(engine, spec, previous, name):
    """Replay a matching saved result against its mathematical input."""
    saved_input = previous_json(previous, name + "-input.json")
    # JSON booleans and exact integers have different meanings to the engines.
    if saved_input is None or json.dumps(saved_input, sort_keys=True) != json.dumps(spec, sort_keys=True):
        return None
    result_path = previous / (name + "-result.json")
    if not result_path.is_file():
        return None
    replay = subprocess.run([sys.executable, "-I", "-B", bridge.ENGINES / engine / "checker.py",
                             previous / (name + "-input.json"), result_path], capture_output=True)
    if replay.returncode:
        return None
    return load_exact_json(result_path)


def stage(engine, spec, directory, previous, name):
    saved = checked_previous(engine, spec, previous, name)
    if saved is None:
        return bridge.run_checked(engine, spec, directory, name), "computed"
    bridge.write(directory / (name + "-input.json"), spec)
    bridge.write(directory / (name + "-result.json"), saved)
    return saved, "replayed"


def source_witnesses(names, carrier, inputs, report):
    points, states, pairs = point_data(carrier, inputs, report)
    source = dict(zip(points, states))
    result = {}
    for index, pair in pairs.items():
        row = report["rows"][index]
        witness = row.get("collision") or row["quantization_collision"]
        endpoints = []
        for parameter, observed, bins, value in pair:
            state = {"source": dict(zip(names, map(str, source[parameter]))),
                     "reading": list(map(str, observed)), "task_value": str(value)}
            if bins is not None:
                state["bins"] = list(map(str, bins))
            endpoints.append(state)
        result[index] = {"carrier": carrier["id"], "task": row["task"], "profile": row["profile"],
                         "candidate": row["candidate"], "observable": witness["observable"], "states": endpoints}
    return result


def excluded_witnesses(old, current, carrier, previous, name):
    """Test old, independently replayed reading witnesses in the new source window."""
    if (not isinstance(old, dict) or old.get("subject") != current["subject"]
            or "window" not in old or old["window"] == current["window"]):
        return []
    old_spec = bridge.chart_input(old, carrier)
    if old_spec is None:
        return []
    old_result = checked_previous("continuous_task_charts", old_spec, previous, name)
    if old_result is None:
        return []
    bounds = bridge.source_window(current)
    omitted = []
    for witness in source_witnesses(old["subject"]["variables"], carrier, old_spec, old_result).values():
        outside = [{key: pos[key] for key, (lo, hi) in bounds.items()
                    if not lo <= bridge.rational(pos[key]) <= hi}
                   for pos in (state["source"] for state in witness["states"])]
        if any(outside):
            omitted.append({**witness, "outside": outside, "previous_window": old["window"],
                            "current_window": current["window"]})
    return omitted


def named_state(state):
    return ", ".join(f"{key}={value}" for key, value in state["source"].items())


def reading_claim(carrier, row, witness, evidence):
    kind, resolution = row["status"], row.get("resolution")
    task, profile, candidate = (row[key] for key in ("task", "profile", "candidate"))
    parts = [carrier["id"], task, profile, candidate]
    claim = {"id": "reading/" + "/".join(quote(part, safe="") for part in parts),
             "label": f"Can {candidate} recover {task} exactly and meet the tolerance for {profile}?",
             "object": task, "evidence": evidence, "status": "covered"}
    if kind == "FIBRE_COLLISION" or resolution == "IMPOSSIBLE":
        left, right = witness["states"]
        shared = ("bin " + ", ".join(left["bins"]) if "bins" in left
                  else "observed value " + ", ".join(left["reading"]))
        claim["detail"] = (f"The two source states ({named_state(left)}) and ({named_state(right)}) "
                           f"share {shared}. Their task values are {left['task_value']} and "
                           f"{right['task_value']}. " + ("Exact recovery fails." if kind == "FIBRE_COLLISION"
                           else "Recovery within the requested tolerance fails at this resolution."))
    elif kind == "CERTIFIED" and resolution == "CERTIFIED":
        claim["detail"] = (f"An exact decoder recovers {task}. At this reader's resolution, the certified "
                           f"error bound meets the requested tolerance with margin {row['margin']}.")
    else:
        claim["status"] = "partial"
        if row.get("reason") == "sensor_dimension_mismatch":
            claim["status"] = "missing"
            claim["detail"] = f"The sensor for {profile} has the wrong input dimension for {candidate}. Supply a compatible reader."
        elif row.get("reason") == "source_degree_budget":
            claim["detail"] = "The observable or chart exceeds the declared degree budget. Increase the source-degree budget to compare this candidate."
        elif kind == "CERTIFIED":
            claim["detail"] = ("An exact decoder is certified. A sharper error bound or a pair of states "
                               "indistinguishable at this resolution is needed to decide the tolerance.")
        else:
            claim["detail"] = (f"The bounded search on this window leaves recovery of {task} from {candidate} "
                               "unresolved. Supply a decoder valid throughout the window or find two admissible "
                               "states with the same reading and different task values.")
    return claim


def build(brief_path: Path, directory: Path, previous: Path | None = None) -> dict:
    spec, goal, _, reason = prepare(load_exact_json(brief_path))
    if goal != "compare_readings" or spec is None:
        raise ValueError(reason or "A polynomial model and compare_readings task are required.")
    bridge.validate_fields(spec)
    bridge.source_window(spec)
    names = spec["subject"]["variables"]
    bridge.normalize_reading_input({"version": 1, "variables": names,
                                    "domain": {"boxes": [[[0, 0]] * len(names)]},
                                    "tasks": spec["tasks"], "profiles": spec["profiles"],
                                    "search": spec.get("search", {})})
    bridge.write(directory / "source.json", spec)
    model, origin = stage("continuous_carrier_discovery", spec["subject"], directory, previous, "carrier")
    old = previous_json(previous, "source.json")
    charts = [c for c in model["carriers"] if c["fully_verified"] and c["semantics"] == "states"
              and c["kind"] in {"polynomial_graph", "affine_space"} and c["native"]["kind"] == "real"]
    ids = ", ".join(c["id"] for c in charts)
    claims = [{"id": "global-state-chart", "label": "Global real state coordinates", "object": "source model",
               "status": "covered" if charts else "missing", "evidence": "carrier-result.json",
               "detail": f"Verified global chart with source encoding and decoding: {ids}." if charts else
                         f"Carrier search returned {model['status']}. A global affine or polynomial graph chart "
                         "is needed for this reading construction."}]
    completed, excluded, stages = [], [], {}
    witnesses = []
    for index, carrier in enumerate(model["carriers"]):
        name = f"readings-{index}"
        excluded.extend(excluded_witnesses(old, spec, carrier, previous, name))
        inputs = bridge.chart_input(spec, carrier)
        if inputs is None:
            continue
        report, stages[carrier["id"]] = stage("continuous_task_charts", inputs, directory, previous, name)
        filename = name + "-result.json"
        completed.append({"carrier": carrier["id"], "readings": filename, "frontiers": report["frontiers"]})
        pairs = source_witnesses(names, carrier, inputs, report)
        witnesses.extend(pairs.values())
        for idx, row in enumerate(report["rows"]):
            claims.append(reading_claim(carrier, row, pairs.get(idx), filename))

    summary = {"status": "CHECKED_CHART_REPORTS" if completed else "NO_SUPPORTED_HANDOFF",
               "carrier_status": model["status"], "comparisons": completed}
    bridge.write(directory / "summary.json", summary)
    write_reading_viewer(spec, directory, summary)
    bridge.write(directory / "refresh.json", {"carrier": origin, "readings": stages, "source_witnesses": witnesses,
                                              "excluded_witnesses": excluded})
    if completed:
        detail = "The source window and tasks have checked readings in " + ", ".join(stages) + "."
    else:
        detail = ("A global affine or polynomial graph chart with a polynomial decoder and a closed, "
                  "axis-separable parameter box is needed for a supported comparison.")
    claims.insert(1, {"id": "reading-handoff", "label": "Reading comparisons on the supplied window",
                      "object": "source window", "evidence": "summary.json", "detail": detail,
                      "status": "covered" if completed else "missing"})
    if excluded:
        pair = excluded[0]
        descriptions = [named_state(state) for state, outside in zip(pair["states"], pair["outside"]) if outside]
        count = len(excluded)
        lost = "one previous collision pair" if count == 1 else f"{count} previous collision pairs"
        claims.append({"id": "window-witnesses", "label": "Witnesses excluded by the source window",
                       "object": "source window", "evidence": "refresh.json", "status": "covered",
                       "detail": f"The new window excludes evidence from {lost}. For {pair['task']} using {pair['candidate']}, the excluded "
                                 f"states are {' and '.join(descriptions)}. See the current comparison "
                                 "for the result on the new window."})
    return {"claims": claims, "artifacts": ["diagram.html", "summary.json", "refresh.json"]}
