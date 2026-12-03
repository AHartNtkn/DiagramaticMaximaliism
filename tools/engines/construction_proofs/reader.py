#!/usr/bin/env python3
"""Read already compiled certificates; reconstruct source paths without search."""
import argparse
import json
from collections import Counter
from pathlib import Path

import checker


def determinant(x, y):
    return x[0] * y[1] - x[1] * y[0]


def residual_shape(summary):
    if summary["empty"]:
        return {"tail": 1, "period": 1, "states": 2}
    g, b, w = summary["g"], summary["b"], summary["w"]
    conductor = max(w) - b + 1
    tail = 0 if conductor == 0 else g * (conductor - 1) + 1
    return {"tail": tail, "period": g, "states": tail + g}


def yield_counts(summary, ds, k):
    if not checker.member(summary, k):
        raise ValueError("requested count does not meet its thresholds")
    if summary["empty"]:
        return Counter()
    g, b, w = summary["g"], summary["b"], summary["w"]
    scaled, result = k // g, Counter()
    residue = scaled % b
    result[0] += (scaled - w[residue]) // b
    while residue:
        predecessor = summary["pred"][residue]
        result[predecessor["yield"]] += 1
        residue = predecessor["residue"]
    return Counter({ds[i]: count for i, count in result.items() if count})


def zero_path(component, start, target):
    if start == target:
        return []
    root = component["root"]
    incoming = {e["vertex"]: e for e in component["in_tree"]}
    outgoing = {e["vertex"]: e for e in component["out_tree"]}
    first, last = [], []
    current = start
    while current != root:
        entry = incoming[current]
        first.append(entry["rule"])
        current = entry["parent"]
    current = target
    while current != root:
        entry = outgoing[current]
        last.append(entry["rule"])
        current = entry["parent"]
    return first + list(reversed(last))


def block(path, repeat=1):
    return {"path": path, "repeat": repeat}


def production_read(source, chart, start, target):
    difference = [y - x for x, y in zip(start, target)]
    i, j = chart["period_rules"]
    p, q = source["rules"][i]["v"], source["rules"][j]["v"]
    det = determinant(p, q)
    for bi, base in enumerate(chart["bases"]):
        delta = [difference[t] - base["value"][t] for t in range(2)]
        alpha_num, beta_num = determinant(delta, q), determinant(p, delta)
        if alpha_num % det or beta_num % det:
            continue
        alpha, beta = alpha_num // det, beta_num // det
        if alpha < 0 or beta < 0:
            continue
        blocks = [block([o["rule"]], r) for o, r in zip(chart["orders"], base["digits"]) if r]
        blocks += [block([rid], count) for rid, count in ((i, alpha), (j, beta)) if count]
        return {"status": "reachable", "reason": "translated grid", "base": bi,
                "period_counts": [alpha, beta], "blocks": blocks}
    return {"status": "unreachable", "reason": "no translated grid has nonnegative integral coordinates"}


def counter_read(source, chart, start, target):
    counter = chart["counter"]
    marker_indices = [i for i in range(len(start)) if i != counter]
    before, after = sum(start[i] for i in marker_indices), sum(target[i] for i in marker_indices)
    if before != after:
        return {"status": "unreachable", "reason": "conserved marker total differs"}
    if before > 1:
        return None
    k = target[counter] - start[counter]
    if k < 0:
        return {"status": "unreachable", "reason": "resource count cannot decrease in this sector"}
    component = None
    start_marker = target_marker = None
    yield_rules = list(chart["global_rules"])
    if before == 0:
        summary = chart["zero_summary"]
    else:
        start_marker = next(i for i in marker_indices if start[i])
        target_marker = next(i for i in marker_indices if target[i])
        component = next(c for c in chart["components"] if start_marker in c["vertices"])
        if target_marker not in component["vertices"]:
            return {"status": "unreachable", "reason": "no enabled rule leaves this zero-yield component"}
        summary = component["summary"]
        yield_rules += component["yield_rules"]
    if not checker.member(summary, k):
        if summary["empty"]:
            return {"status": "unreachable", "reason": "no enabled positive yield", "increment": k}
        g, b = summary["g"], summary["b"]
        if k % g:
            return {"status": "unreachable", "reason": "gcd", "increment": k, "g": g}
        r = (k // g) % b
        return {"status": "unreachable", "reason": "below residue threshold", "increment": k,
                "residue": r, "normalized_count": k // g, "threshold": summary["w"][r]}
    by_yield = {}
    for rid in yield_rules:
        by_yield.setdefault(source["rules"][rid]["v"][counter], rid)
    ds = sorted(by_yield)
    counts = yield_counts(summary, ds, k)
    blocks = []
    for d, count in sorted(counts.items()):
        rid = by_yield[d]
        if rid in chart["global_rules"]:
            path = [rid]
        else:
            rule = source["rules"][rid]
            entry = next(i for i in marker_indices if rule["u"][i])
            exit_ = next(i for i in marker_indices if rule["v"][i])
            path = zero_path(component, start_marker, entry) + [rid] + zero_path(component, exit_, start_marker)
        blocks.append(block(path, count))
    if component is not None:
        path = zero_path(component, start_marker, target_marker)
        if path:
            blocks.append(block(path))
    return {"status": "reachable", "reason": "certified residue threshold", "increment": k,
            "yield_counts": dict(counts), "blocks": blocks}


def decide(certificate, start, target):
    source = certificate["source"]
    n = len(source["species"])
    for state in (start, target):
        if not isinstance(state, list) or len(state) != n or any(type(x) is not int or x < 0 for x in state):
            raise ValueError("states must be nonnegative integer vectors in source order")
    if start == target:
        return {"status": "reachable", "reason": "zero steps", "blocks": []}
    for index, chart in enumerate(certificate["charts"]):
        if chart["kind"] == "production2":
            result = production_read(source, chart, start, target)
        elif chart["kind"] == "counter":
            result = counter_read(source, chart, start, target)
        else:
            raise ValueError("unknown chart kind")
        if result is not None:
            result["chart"] = index
            return result
    return {"status": "inconclusive", "reason": "no certified exact chart covers this initial sector"}


def expand_history(result):
    if result["status"] != "reachable":
        raise ValueError("only positive readings have histories")
    return [rid for b in result["blocks"] for _ in range(b["repeat"]) for rid in b["path"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("start", help="JSON vector in source species order")
    parser.add_argument("target", help="JSON vector in source species order")
    parser.add_argument("--expand", action="store_true")
    args = parser.parse_args()
    try:
        certificate = json.loads(args.certificate.read_text(encoding="utf-8"))
        checker.check_certificate(certificate)
        start, target = json.loads(args.start), json.loads(args.target)
        result = decide(certificate, start, target)
        if result["status"] == "reachable":
            checker.verify_blocks(certificate["source"], start, result["blocks"], target)
        if args.expand and result["status"] == "reachable":
            result["history"] = expand_history(result)
            checker.verify_history(certificate["source"], start, result["history"], target)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
