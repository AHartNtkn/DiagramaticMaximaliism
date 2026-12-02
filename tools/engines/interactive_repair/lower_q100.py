"""Export a finite candidate to the pinned q100.candidate/1 expression language."""
import argparse
import json
from math import prod
from pathlib import Path
import sys

from finite_input import loads, normalize, rational, scalar


def _positions(s):
    points = s["points"]
    if points is not None and len({tuple(p) for p in points.values()}) == len(s["states"]):
        return points, "declared_points"
    return {x: [str(i)] for i, x in enumerate(s["states"])}, "state_indices"


def _codes(labels):
    return {label: str(i) for i, label in enumerate(dict.fromkeys(labels))}


def _lookup(keys, inputs, entries, default):
    return ["lookup", inputs, [[keys[k], value] for k, value in entries], default]


def _state_vectors(positions, inputs, values, width):
    return [_lookup(positions, inputs, ((x, row[j]) for x, row in values.items()), "0")
            for j in range(width)]


def _require_total(mapping, domain, name):
    if set(mapping) != set(domain) or any(mapping[x] is None for x in domain):
        raise ValueError("Q100 lowering requires a total " + name)


def _lower_normalized(s, candidate):
    if candidate["coupled"]:
        raise ValueError("Q100 coupled edits require a view, request and lift; "
                         "Q103 transition tables alone do not specify those declarations")
    M, C = s["states"], s["legal"]
    positions, coordinate_mode = _positions(s)
    d = len(positions[M[0]])
    inputs = [["x", i] for i in range(d)]
    axes = [sorted({positions[x][i] for x in M}, key=rational) for i in range(d)]

    def membership(states):
        return _lookup(positions, inputs, ((x, True) for x in states), False)

    def state_map(mapping, name):
        _require_total(mapping, M, name)
        if any(target not in positions for target in mapping.values()):
            raise ValueError("Q100 lowering requires declared ambient targets for " + name)
        return _state_vectors(positions, inputs, {x: positions[mapping[x]] for x in M}, d)

    def label_map(values, codes, domain):
        _require_total(values, domain, "label map")
        return [_lookup(positions, inputs, ((x, codes[values[x]]) for x in domain), "0")]

    # State, task and observation IDs are categorical. Rational labels are bijective
    # encodings on their attained values, not numerical readings of those IDs.
    task_codes = _codes(s["task"][x] for x in C)
    obs_map = candidate["observation"]
    obs_codes = _codes(obs_map[x] for x in C)
    sem_codes = _codes(M)
    views = []
    for view in candidate["views"]:
        p, r = view["projection"], view["repair"]
        _require_total(p, M, "view projection")
        values = list(dict.fromkeys(p[x] for x in M))
        _require_total(r, values, "view repair")
        # A supplied out-of-range view repair stays out of range in Q100.
        codes = _codes([*values, *(r[v] for v in values)])
        keys = {v: [codes[v]] for v in values}
        views.append({"id": view["id"], "project": label_map(p, codes, M),
                      "repair": [_lookup(keys, [["v", 0]],
                                         ((v, codes[r[v]]) for v in values), "0")]})

    gestures = []
    for cmd in candidate["gestures"]:
        trans = cmd["transition"]
        if set(trans) != set(C):
            raise ValueError("Q100 lowering requires a gesture row for every legal state")
        enabled = {x: positions[trans[x]] for x in C if trans[x] is not None}
        gestures.append({"id": cmd["id"], "guard": membership(enabled),
                         "next": _state_vectors(positions, inputs, enabled, d)})
    geometry = candidate["geometry"]
    _require_total(geometry, C, "geometry")
    width = len(geometry[C[0]])
    if width == 0 or any(len(geometry[x]) != width for x in C):
        raise ValueError("Q100 lowering requires a common positive geometry dimension")
    normalized_geometry = {x: [scalar(rational(v)) for v in geometry[x]] for x in C}
    full_product = prod(map(len, axes)) == len(M)
    semantic = [_lookup(positions, inputs, ((x, sem_codes[x]) for x in C), "0")]
    observation = label_map(obs_map, obs_codes, C)
    result = {
        "schema": "q100.candidate/1", "id": s["id"], "contract": s["id"],
        "space": {"axes": axes, "ambient": True if full_product else membership(M),
                  "legal": membership(C)},
        "universe": [{"semantic": [sem_codes[x]], "task": [task_codes[s["task"][x]]]} for x in C],
        "semantic": semantic, "task": label_map(s["task"], task_codes, C),
        "laws": [{"id": law["id"], "test": membership(law["truth"])} for law in s["laws"]],
        "local": None if s["local_repair"] is None else state_map(s["local_repair"], "local map"),
        "repair": state_map(candidate["repair"], "global repair"), "observation": observation,
        "geometry": _state_vectors(positions, inputs, normalized_geometry, width),
        "base": observation, "grid": s["grid"], "viewport": s["viewport"], "modalities": [],
        "cues": [{"id": p["id"], "test": membership(candidate["cue_tests"][p["id"]]),
                  "meaning": membership(p["meaning"])} for p in s["cues"]],
        "gestures": gestures, "views": views, "coupled": [], "symmetries": []
    }
    return result, coordinate_mode


def lower(spec, candidate):
    """Return a Q100 declaration for a Q103 candidate table on the supported fragment.

    Inspect coordinate_encoding(spec) to distinguish declared point coordinates
    from synthetic state indices. Base uses the supplied candidate's observation.
    """
    return _lower_normalized(normalize(spec), candidate)[0]


def coordinate_encoding(spec):
    """Return mode and state-to-coordinate map. Synthetic distances have no Q103 metric meaning."""
    positions, mode = _positions(normalize(spec))
    return {"mode": mode, "state_coordinates": positions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec")
    parser.add_argument("report")
    parser.add_argument("output", nargs="?")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--baseline", action="store_true")
    group.add_argument("--frontier", type=int, default=0, metavar="INDEX")
    args = parser.parse_args()
    try:
        spec = loads(Path(args.spec).read_text(encoding="utf-8"))
        report = loads(Path(args.report).read_text(encoding="utf-8"))
        if report["schema"] != "q103.finite.result/1" or report["id"] != spec["id"]:
            raise ValueError("expected a finite result for this specification")
        if not args.baseline and not 0 <= args.frontier < len(report["frontier"]):
            raise ValueError("frontier index out of range")
        selected = report["baseline"] if args.baseline else report["frontier"][args.frontier]
        if selected is None:
            raise ValueError("no baseline in this result")
        document, mode = _lower_normalized(normalize(spec), selected["candidate"])
        document["id"] += ":baseline" if args.baseline else ":frontier:" + str(args.frontier)
        payload = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
        if args.output:
            Path(args.output).write_text(payload, encoding="utf-8")
        else:
            sys.stdout.write(payload)
        if mode == "state_indices":
            print("Ambient coordinates are synthetic state indices. Their distances "
                  "do not preserve a declared ambient metric.", file=sys.stderr)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        parser.exit(1, "Q100 lowering: " + str(error) + "\n")


if __name__ == "__main__":
    main()
