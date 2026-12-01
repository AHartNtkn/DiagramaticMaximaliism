"""Standalone JSON checker CLI and cross-world bundle checks."""
import argparse
import json
from pathlib import Path
import sys


def q65_require(condition, message):
    if not condition:
        raise ValueError(message)


def q65_graph_isomorphic(left, right):
    """Rooted, ordered, typed DAG isomorphism, preserving binding pointers."""
    forward, backward = {}, {}
    pending = [(left["root"], right["root"])]
    while pending:
        a, b = pending.pop()
        if a in forward:
            if forward[a] != b:
                return False
            continue
        if b in backward:
            return False
        forward[a], backward[b] = b, a
        x, y = left["nodes"][a], right["nodes"][b]
        if {k: v for k, v in x.items() if k not in ("ports", "binder")} != {
                k: v for k, v in y.items() if k not in ("ports", "binder")}:
            return False
        if len(x["ports"]) != len(y["ports"]):
            return False
        pending.extend(zip(x["ports"], y["ports"]))
    if len(forward) != len(left["nodes"]) or len(backward) != len(right["nodes"]):
        return False
    return all("binder" not in left["nodes"][a] or
               forward.get(left["nodes"][a]["binder"]) == right["nodes"][b].get("binder")
               for a, b in forward.items())


def q65_beta_normal(tree):
    tag = tree[0]
    if tag == "app":
        return tree[1][0] != "lam" and q65_beta_normal(tree[1]) and q65_beta_normal(tree[2])
    if tag == "lam":
        return q65_beta_normal(tree[2])
    if tag == "ctor":
        return all(q65_beta_normal(child) for child in tree[2])
    return tag == "var"


def q65_check_record(record):
    q65_require(isinstance(record, dict), "record must be a dictionary")
    kind = record.get("kind")
    validators = {"mll": check_mll, "sharing": check_sharing, "rewrite": check_rewrite}
    q65_require(kind in validators, "unknown record kind")
    return validators[kind](record)


def q65_check(document):
    q65_require(isinstance(document, dict), "JSON root must be a dictionary")
    if "schema" not in document:
        summary = q65_check_record(document)
        return {"ok": True, "records": [{"name": document.get("name", "record"),
                                          "kind": document["kind"], "summary": summary}],
                "comparisons": []}
    q65_require(document.get("schema") == "q65-v1", "unsupported schema")
    records = document.get("records")
    q65_require(isinstance(records, list) and len(records) > 0, "empty or malformed record list")
    by_name = {}
    summaries = []
    for record in records:
        q65_require(isinstance(record, dict), "malformed record")
        name = record.get("name")
        q65_require(isinstance(name, str) and name and name not in by_name,
                    "duplicate or invalid record name")
        summaries.append({"name": name, "kind": record.get("kind"), "summary": q65_check_record(record)})
        by_name[name] = record
    comparisons = document.get("comparisons", [])
    q65_require(isinstance(comparisons, list), "malformed comparisons")
    checked = []
    for claim in comparisons:
        q65_require(isinstance(claim, dict) and set(claim) == {
            "left", "right", "same_unfolding", "same_normal_form", "isomorphic"}, "malformed comparison")
        q65_require(claim["left"] in by_name and claim["right"] in by_name, "unknown comparison endpoint")
        a, b = by_name[claim["left"]], by_name[claim["right"]]
        q65_require(a["kind"] == b["kind"] == "sharing", "comparison needs sharing records")
        q65_require(a["input"]["signature"] == b["input"]["signature"], "comparison needs a common typed signature")
        x, y = a["certificate"]["states"], b["certificate"]["states"]
        q65_require(q65_beta_normal(x[-1]["tree"]) and q65_beta_normal(y[-1]["tree"]),
                    "normal-form comparison needs two normal endpoints")
        actual = {"same_unfolding": x[0]["tree"] == y[0]["tree"],
                  "same_normal_form": x[-1]["tree"] == y[-1]["tree"],
                  "isomorphic": q65_graph_isomorphic(x[0]["graph"], y[0]["graph"])}
        for key, value in actual.items():
            q65_require(type(claim[key]) is bool and claim[key] == value, "false sharing comparison: " + key)
        checked.append({**claim, "left_vertices": len(x[0]["graph"]["nodes"]),
                         "right_vertices": len(y[0]["graph"]["nodes"])})
    return {"ok": True, "records": summaries, "comparisons": checked}


def q65_views(document, requests):
    records = document["records"] if "schema" in document else [document]
    by_name = {r.get("name", "record"): r for r in records}
    dispatch = {"mll": mll_view, "sharing": sharing_view, "rewrite": rewrite_view}
    q65_require(isinstance(requests, list), "view requests must be a list")
    views = []
    for request in requests:
        q65_require(isinstance(request, dict) and request.get("record") in by_name, "unknown view record")
        record = by_name[request["record"]]
        controls = request.get("controls", {})
        q65_require(isinstance(controls, dict), "view controls must be a dictionary")
        views.append(dispatch[record["kind"]](record, controls))
    return views


def q65_pairs(pairs):
    result = {}
    for key, value in pairs:
        q65_require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def q65_load(path):
    def reject_constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=q65_pairs,
                      parse_constant=reject_constant)


def q65_main():
    parser = argparse.ArgumentParser(description="Isolated Q65 certificate checker; no sibling imports.")
    parser.add_argument("evidence", help="one record or q65-v1 evidence bundle")
    parser.add_argument("--views", help="JSON list of {record,controls}; checks evidence before returning views")
    args = parser.parse_args()
    try:
        document = q65_load(args.evidence)
        summary = q65_check(document)
        result = q65_views(document, q65_load(args.views)) if args.views else summary
        print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError, OSError) as error:
        print(json.dumps({"ok": False, "error": str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(q65_main())
