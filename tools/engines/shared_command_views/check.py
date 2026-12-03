"""Check a discovered shared view against the two original command tables."""
import argparse
import json
from itertools import combinations
from pathlib import Path

import affine
import partitions as exact
from discover import _describe_type


def require(value, message):
    if not value:
        raise ValueError(message)


def merge_closure(tables, blocks, a, b):
    """Least command-stable coarsening identifying rows a and b."""
    representatives = {}
    parent = [representatives.setdefault(label, i) for i, label in enumerate(blocks)]

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    pending = [(a, b)]
    while pending:
        a, b = pending.pop()
        a, b = root(a), root(b)
        if a != b:
            parent[b] = a
            pending.extend((t[a], t[b]) for t in tables)
    return exact.normalize_partition(tuple(root(i) for i in range(len(parent))))


def finest(parts):
    return {p for p in parts if not any(
        len(set(q)) > len(set(p)) and exact.refines(q, p) for q in parts)}


def all_exact(left, right):
    # Every quotient of the smaller model is reached by successively requiring
    # pairs in the desired congruence to agree. Test its actual maps on both sides.
    source = min((left, right), key=lambda model: model.size)
    discrete = tuple(range(source.size))
    agenda, seen, witness_set = [discrete], {discrete}, set()
    while agenda:
        part = agenda.pop()
        target = exact.target_for(source, part)
        witness_set.update(exact.partitions_via_homs(left, right, target))
        representatives = [part.index(block) for block in set(part)]
        for a, b in combinations(representatives, 2):
            coarser = merge_closure(source.tables, part, a, b)
            if coarser not in seen:
                seen.add(coarser)
                agenda.append(coarser)
    return witness_set


def map_partition(left, right, record):
    target = exact.Model.from_json(record["target"])
    values = []
    for side, source in (("left", left), ("right", right)):
        mapping = record[f"{side}_map"]
        require(set(mapping) == set(source.states), f"incomplete {side} map")
        rows = tuple(mapping[s] for s in source.states)
        require(source.commands == target.commands and
                all(type(i) is int for i in rows) and set(rows) == set(range(target.size)),
                f"{side} map must cover the target")
        for src, dst in zip(source.tables, target.tables):
            require(all(rows[src[i]] == dst[rows[i]] for i in range(source.size)),
                    f"{side} map fails to commute with a command")
        values.extend(rows)
    return exact.normalize_partition(values)


def check_exact(left, right, report):
    groups = {}
    all_parts = all_exact(left, right)
    fine = finest(all_parts)
    represented = set()
    for kind in report["types"]:
        target = exact.Model.from_json(kind["target"])
        group = set(exact.partitions_via_homs(left, right, target))
        require(group and not represented.intersection(group), "duplicate or infeasible target type")
        represented.update(group)
        found = []
        for rec in kind["maps"]:
            part = map_partition(left, right, rec)
            require(rec["finest"] == (part in fine), "wrong witness refinement status")
            found.append(part)
        require(set(found) == group and len(found) == len(group), "missing or repeated quotient maps")
        groups[kind["id"]] = (target, group)
    require(represented == all_parts and report["partition_count"] == len(all_parts),
            "incomplete partition discovery")
    return groups, fine


def check_affine(left, right, report):
    cert = affine.recognize(left, right)
    require(cert is not None, "raw commands do not realize this affine chart")
    chart = report["certificate"]
    expected_chart = {"p": cert.p, "rank": cert.r, "translations": cert.translations,
                      "coordinates_left": dict(zip(left.states, cert.left_coords)),
                      "coordinates_right": dict(zip(right.states, cert.right_coords)),
                      "extra_commands": [vars(op) for op in cert.extras]}
    require(chart == json.loads(json.dumps(expected_chart)), "chart does not describe the raw actions")
    # Shared translations reach every state on each side from any anchor.
    # Every mixed congruence contains (left row zero, some b). Closing that
    # pair gives a mixed congruence below it, so all finest ones occur here.
    tables = [a + tuple(left.size + i for i in b) for a, b in zip(left.tables, right.tables)]
    discrete = tuple(range(left.size + right.size))
    minimal = finest({merge_closure(tables, discrete, 0, left.size + b) for b in range(right.size)})
    groups = {}

    def check_type(kind):
        kernel = tuple(map(tuple, kind["kernel"]))
        view = affine.AffineView.build(cert, kernel)
        require(kernel == view.kernel, "invalid kernel basis")
        first = exact.normalize_partition(view.left_anchored)
        target = exact.target_for(left, first)
        group = set(exact.partitions_via_homs(left, right, target))
        described = {affine.witness_partition(cert, w) for w in view.witnesses()}
        require(group == described and len(group) == kind["phase_count"], "incorrect phase space")
        expected = _describe_type(cert, kernel, kind["id"], kind["maximal"])
        require(kind == json.loads(json.dumps(expected)), "incorrect quotient description")
        return target, group

    for kind in report["types"]:
        groups[kind["id"]] = check_type(kind)
    claimed = []
    kernels = {kind["id"]: kind["kernel"] for kind in report["types"]}
    for rec in report["finest"]:
        require(kernels[rec["target_type"]] == rec["kernel"], "wrong witness target")
        w = affine.Witness(tuple(map(tuple, rec["kernel"])), tuple(rec["phase"]))
        claimed.append(affine.witness_partition(cert, w))
    require(set(claimed) == minimal and len(claimed) == len(minimal),
            "finest witnesses disagree with raw command closure")
    require(all(group.intersection(minimal) for _, group in groups.values()),
            "reported target does not occur among the finest witnesses")
    return groups, minimal, check_type


def check_selection(raw, selected, left, right, target, group, fine, structural):
    def supports(wit, pair):
        a, b = pair
        return wit[left.states.index(a)] == wit[left.size + right.states.index(b)]

    if structural:
        cert = affine.recognize(left, right)
        view = affine.AffineView.build(cert, selected["target"]["kernel"])
        state = view.start()

    kept = group
    anchors = []
    require([e["pair"] for e in selected["attempts"]] == raw.get("pairs", []), "wrong attempts")
    require([q["pair"] for q in selected["queries"]] == raw.get("queries", []), "wrong queries")

    def refusal(pair, explanation):
        eligible = [w for w in group if supports(w, pair)]
        core = explanation["prior_pairs"]
        reason = "conflicts_with_selections" if eligible else "unsupported_for_target"
        require(explanation["reason"] == reason and all(p in anchors for p in core),
                "incorrect reason for refusal")
        require(not any(all(supports(w, p) for p in core) for w in eligible),
                "prior pairs do not explain the conflict")
        if structural:
            a, b = pair
            delta = affine._sub(cert.left_coords[left.states.index(a)],
                                cert.right_coords[right.states.index(b)], cert.p)
            if eligible:
                expected = affine.reduce_coset(delta, view.kernel, cert.p)
                require(explanation["proposed_phase"] == list(expected) and
                        explanation["retained_phase"] == list(state.phase), "incorrect conflicting phases")
            else:
                defects = {op.name: affine.reduce_coset(err, view.kernel, cert.p)
                           for op, err in zip(cert.extras, affine._errors(cert, delta))}
                defect = defects[explanation["command"]]
                require(any(defect) and list(defect) == explanation["quotient_defect"],
                        "incorrect command defect")
        require(all(any(all(supports(w, p) for p in core if p != omitted) for w in eligible)
                    for omitted in core), "redundant prior pair in conflict")

    for event in selected["attempts"]:
        pair = event["pair"]
        new = {w for w in kept if supports(w, pair)}
        require(bool(new) == event["accepted"], "incorrect pair acceptance")
        if new:
            if structural:
                state = state.retain(left.states.index(pair[0]), right.states.index(pair[1]))
            kept = new
            if pair not in anchors:
                anchors.append(pair)
        else:
            refusal(pair, event["refusal"])
        require(len(kept) == event["retained_count"], "incorrect intermediate witness count")
    require(anchors == selected["retained_pairs"] and len(kept) == selected["retained_count"],
            "incorrect retained selection")
    require(selected["literal_count"] == len(kept) * len(exact.surjective_homs(target, target)),
            "incorrect fixed-target map count")
    if structural:
        phase = None if state.phase is None else list(state.phase)
        require(selected["retained_phase"] == phase, "incorrect retained phase")
        # A fresh message must distinguish exactly the distinct right partner sets.
        possible = {a: tuple(b for b in right.states if any(supports(w, (a, b)) for w in kept))
                    for a in left.states}
        width = (len(set(possible.values())) - 1).bit_length()
        require(width == selected["mark_bits"], "comparison width disagrees with distinct partner sets")
    else:
        found = [map_partition(left, right, rec) for rec in selected["retained_maps"]]
        require(set(found) == kept and len(found) == len(kept), "incorrect retained maps")
        require(all(rec["finest"] == (part in fine) for rec, part in zip(selected["retained_maps"], found)),
                "incorrect retained witness status")
    for query in selected["queries"]:
        pair = query["pair"]
        answers = [supports(w, pair) for w in kept]
        require(query["possible"] == any(answers) and query["forced"] == all(answers),
                "incorrect comparison verdict")
        if structural:
            a, b = query["left_mark"], query["right_mark"]
            require(a == state.left_mark(left.states.index(pair[0])) and
                    b == state.right_mark(right.states.index(pair[1])), "incorrect packed marks")
            require(all(type(m) is int and 0 <= m < 2**width for m in (a, b)) and
                    (a == b) == any(answers), "marks do not decide this comparison")
        if not any(answers):
            refusal(pair, query["refusal"])
        else:
            require(query["refusal"] is None, "possible pair marked refused")
    expected = {a: [b for b in right.states if any(supports(w, (a, b)) for w in kept)]
                for a in raw.get("list_partners", [])}
    require(expected == selected["possible_partners"], "incorrect partner listing")
    if raw.get("list_forced_pairs"):
        expected = [[a, b] for a in left.states for b in right.states if all(supports(w, (a,b)) for w in kept)]
        require(expected == selected["forced_pairs"], "incorrect forced relation")


def check(raw, report):
    left, right = [exact.Model.from_json(raw[side]) for side in ("left", "right")]
    require(left.commands == right.commands, "the two command alphabets must be identical")
    structural = report["method"] == "affine"
    if structural:
        groups, fine, check_type = check_affine(left, right, report)
    else:
        require(report["method"] == "exact", "unknown discovery method")
        groups, fine = check_exact(left, right, report)
    require(len(groups) == len(report["types"]) and len(fine) == report["finest_count"],
            "incorrect number of types or finest witnesses")
    maximal = {i for i, (target, _) in groups.items()
               if not any(larger.size > target.size and exact.surjective_homs(larger, target)
                          for larger, _ in groups.values())}
    require(set(report["maximal_target_type_ids"]) == maximal and
            all(kind["maximal"] == (kind["id"] in maximal) for kind in report["types"]),
            "maximal target types disagree with surjections")
    requested = raw.get("target_type") is not None or "target_kernel" in raw
    require(requested == ("selection" in report), "missing or unexpected target selection")
    if requested:
        selected = report["selection"]
        if "target_kernel" in raw:
            require(structural, "kernel requires an affine chart")
            cert = affine.recognize(left, right)
            kernel = affine.AffineView.build(cert, raw["target_kernel"]).kernel
            require(kernel == tuple(map(tuple, selected["target"]["kernel"])), "wrong selected kernel")
            target, group = check_type(selected["target"])
            type_id = next((i for i, (_, member) in groups.items() if group == member), None)
            require(selected["target_type"] == selected["target"]["id"] == type_id and
                    selected["target"]["maximal"] == (type_id in maximal), "incorrect selected target type")
        else:
            require(raw["target_type"] == selected["target_type"], "wrong selected target")
            target, group = groups[selected["target_type"]]
            if structural:
                require(selected["target"] in report["types"] and
                        selected["target"]["id"] == selected["target_type"], "incorrect selected type")
        check_selection(raw, selected, left, right, target, group, fine, structural)
    return {"valid": True, "method": report["method"], "finest_witnesses": len(fine),
            "maximal_target_types": len(maximal)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    try:
        report = check(json.loads(args.source.read_text()), json.loads(args.result.read_text()))
    except (OSError, ValueError, TypeError, KeyError, IndexError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
