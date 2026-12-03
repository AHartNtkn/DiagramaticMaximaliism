#!/usr/bin/env python3
"""Discover and explore shared finite command models directly from raw tables.

Run python discover.py [--method auto|affine|exact] [--cross-check] [file.json|-].
Model input matches partitions.py. Pass target_type from this entrypoint's
discovery, pairs and queries as lists of [left_name,right_name], and optionally
list_partners as a list of left names. In affine mode target_kernel is an
alternative to target_type and accepts a list of spanning coordinate vectors.
"""
import argparse
import json
from pathlib import Path
import sys

import partitions as exact
from affine import (
    AffineView, _errors, _included, _phase_system, _sub, _units,
    recognize, reduce_coset, structural_finest_witnesses, structural_partitions,
    witness_partition,
)


def _rows(raw, left, right):
    left_ids = {s: i for i, s in enumerate(left.states)}
    right_ids = {s: i for i, s in enumerate(right.states)}

    def pairs(key):
        values = raw.get(key, [])
        if not isinstance(values, list):
            raise ValueError(f"{key} must be a list of pairs of local state names")
        result = []
        for pair in values:
            if (not isinstance(pair, list) or len(pair) != 2
                    or any(not isinstance(label, str) for label in pair)
                    or pair[0] not in left_ids or pair[1] not in right_ids):
                raise ValueError(f"invalid pair of local state names: {pair!r}")
            result.append((left_ids[pair[0]], right_ids[pair[1]]))
        return result

    listing = raw.get("list_partners", [])
    if (not isinstance(listing, list)
            or any(not isinstance(s, str) or s not in left_ids for s in listing)):
        raise ValueError("list_partners must be a list of known left state names")
    if type(raw.get("list_forced_pairs", False)) is not bool:
        raise ValueError("list_forced_pairs must be boolean")
    return pairs("pairs"), pairs("queries"), [left_ids[s] for s in listing]


def _describe_type(cert, kernel, type_id, maximal):
    origin, space = _phase_system(cert, kernel)
    def residue(x):
        return reduce_coset(x, kernel, cert.p)
    # A quotient state is the r-vector with zero pivot entries returned by residue().
    translations = {name: residue(e) for name, e in zip(cert.translations, _units(cert.r))}
    affine_actions = {
        op.name: {"columns": [residue(c) for c in op.left_linear],
                  "constant": residue(op.left_constant)}
        for op in cert.extras
    }
    return {"id": type_id, "maximal": maximal, "kernel": kernel,
            "state_count": cert.p ** (cert.r - len(kernel)),
            "phase_origin": residue(origin), "phase_space_basis": space,
            "phase_count": cert.p ** (len(space) - len(kernel)),
            "translation_increments": translations, "affine_actions": affine_actions}


def _refusal(selection, a, b, first_anchor):
    if selection.possible(a, b):
        return None
    view = selection.view
    cert = view.cert
    d = _sub(cert.left_coords[a], cert.right_coords[b], cert.p)
    # Distinguish a command obstruction from a conflict with the first accepted anchor.
    for op, error in zip(cert.extras, _errors(cert, d)):
        residual = reduce_coset(error, view.kernel, cert.p)
        if any(residual):
            return {"reason": "unsupported_for_target", "prior_pairs": [],
                    "command": op.name, "quotient_defect": residual}
    return {"reason": "conflicts_with_selections", "prior_pairs": [first_anchor],
            "proposed_phase": reduce_coset(d, view.kernel, cert.p),
            "retained_phase": selection.phase}


def _select(raw, left, right, view, type_id, maximal, pairs, queries, listing):
    def names(a, b):
        return [left.states[a], right.states[b]]
    selection = view.start()
    retained = []
    events = []
    first_anchor = None
    for a, b in pairs:
        candidate = selection.retain(a, b)
        event = {"pair": names(a, b), "accepted": candidate is not None}
        if candidate is None:
            event["refusal"] = _refusal(selection, a, b, first_anchor)
        else:
            selection = candidate
            if first_anchor is None:
                first_anchor = names(a, b)
            if (a, b) not in retained:
                retained.append((a, b))
        event["retained_count"] = selection.remaining
        events.append(event)
    tested = []
    for a, b in queries:
        refusal = _refusal(selection, a, b, first_anchor)
        tested.append({"pair": names(a, b), "possible": refusal is None,
                       "forced": selection.forced(a, b), "refusal": refusal,
                       "left_mark": selection.left_mark(a), "right_mark": selection.right_mark(b)})
    result = {
        "target_type": type_id,
        "target": _describe_type(view.cert, view.kernel, type_id, maximal),
        "attempts": events, "queries": tested,
        "retained_pairs": [names(a, b) for a, b in retained],
        "retained_phase": selection.phase,
        "retained_count": selection.remaining, "literal_count": selection.literal_count,
        "mark_bits": selection.mark_bits,
        "possible_partners": {left.states[a]: [right.states[b] for b in selection.partners(a)]
                              for a in listing},
    }
    if raw.get("list_forced_pairs", False):
        result["forced_pairs"] = ([names(a, b) for a in range(left.size)
                                   for b in selection.partners(a)]
                                  if selection.remaining == 1 else [])
    return result


def _affine(raw, left, right, cert, check):
    p = cert.p
    witnesses = structural_finest_witnesses(cert)
    kernels = sorted({w.kernel for w in witnesses}, key=lambda h: (len(h), h))
    ids = {h: i for i, h in enumerate(kernels, 1)}
    maximal = {h for h in kernels
               if not any(len(k) < len(h) and _included(k, h, p) for k in kernels)}
    if check:
        result = exact.analyze(left, right)
        exact.cross_check(result)
        if set(structural_partitions(cert)) != set(result.partitions):
            raise AssertionError("affine and exhaustive common partitions disagree")
        if {witness_partition(cert, w) for w in witnesses} != set(result.finest):
            raise AssertionError("affine and exhaustive finest witnesses disagree")
        affine_types = {frozenset(witness_partition(cert, w)
                                  for w in AffineView.build(cert, h).witnesses())
                        for h in maximal}
        if affine_types != {frozenset(kind.partitions) for kind in result.maximal_types}:
            raise AssertionError("affine and exhaustive maximal types disagree")
    response = {
        "method": "affine",
        "certificate": {"p": p, "rank": cert.r, "translations": cert.translations,
                        "coordinates_left": dict(zip(left.states, cert.left_coords)),
                        "coordinates_right": dict(zip(right.states, cert.right_coords)),
                        "extra_commands": [vars(op) for op in cert.extras]},
        "types": [_describe_type(cert, h, ids[h], h in maximal) for h in kernels],
        "maximal_target_type_ids": [ids[h] for h in kernels if h in maximal],
        "finest_count": len(witnesses),
        "finest": [{"target_type": ids[w.kernel], "kernel": w.kernel, "phase": w.phase}
                   for w in witnesses],
    }
    pairs, queries, listing = _rows(raw, left, right)
    type_id = raw.get("target_type")
    if "target_kernel" in raw:
        if type_id is not None:
            raise ValueError("supply exactly one of target_type and target_kernel")
        kernel = raw["target_kernel"]
        if (not isinstance(kernel, list)
                or any(not isinstance(row, list) or len(row) != cert.r
                       or any(type(x) is not int for x in row) for row in kernel)):
            raise ValueError("target_kernel must be a list of rank-length integer vectors")
        view = AffineView.build(cert, kernel)
        type_id = ids.get(view.kernel)
    elif type_id is not None:
        if type(type_id) is not int or not 1 <= type_id <= len(kernels):
            raise ValueError("target_type must be an ID from discovery")
        view = AffineView.build(cert, kernels[type_id - 1])
    elif pairs or queries or listing or raw.get("list_forced_pairs"):
        raise ValueError("choose a target_type or target_kernel before making selections")
    else:
        return response
    response["selection"] = _select(raw, left, right, view, type_id, view.kernel in maximal,
                                    pairs, queries, listing)
    return response


def run_request(raw, check=False, method="auto"):
    if not isinstance(raw, dict):
        raise ValueError("input must be one JSON object")
    if method not in ("auto", "affine", "exact"):
        raise ValueError("method must be auto, affine or exact")
    left = exact.Model.from_json(raw.get("left"))
    right = exact.Model.from_json(raw.get("right"))
    if method != "exact":
        cert = recognize(left, right)
        if cert is not None:
            return _affine(raw, left, right, cert, check)
        if method == "affine":
            raise ValueError("the raw tables do not admit the named affine certificate")
    if "target_kernel" in raw:
        raise ValueError("target_kernel selects a target in affine coordinates")
    response = exact.run_request(raw, check, requested_partners_only=True)
    response["method"] = "exact"
    response["maximal_target_type_ids"] = [kind["id"] for kind in response["types"]
                                           if kind["maximal"]]
    return response


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-")
    parser.add_argument("--method", choices=("auto", "affine", "exact"), default="auto")
    parser.add_argument("--cross-check", action="store_true",
                        help="compare with exhaustive partitions on small cases")
    parser.add_argument("--out", type=Path, help="write JSON here (default: standard output)")
    parser.add_argument("--svg", type=Path, help="draw the discovered types or selected comparison")
    args = parser.parse_args()
    try:
        data = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        raw = json.loads(data)
        result = run_request(raw, args.cross_check, args.method)
        encoded = json.dumps(result, indent=2, ensure_ascii=False)
        if args.svg:
            from drawing import render
            args.svg.write_text(render(raw, result), encoding="utf-8")
        if args.out:
            args.out.write_text(encoded + "\n", encoding="utf-8")
        else:
            print(encoded)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
