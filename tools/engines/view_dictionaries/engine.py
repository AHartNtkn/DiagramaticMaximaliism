"""Derive finite dictionaries between native views and display jointly possible readings."""

import argparse
from html import escape
import json
from pathlib import Path

import graphs
import lattices
from evidence import FiniteEvidence, Probe, render_plan


def derive(source):
    kind = source.get("kind")
    if kind is None and "lattice" in source:
        kind = "lattice"
        source = {**source, "kind": kind}
    if kind == "graph":
        result = graphs.solve(source)
    elif kind == "lattice":
        result = {"kind": "lattice", **lattices.solve(source)}
    elif kind == "lattice_unoriented":
        result = lattices.solve_unoriented(source)
    else:
        raise ValueError("kind must be graph, lattice or lattice_unoriented")

    if "inspection" in source and (result.get("candidates") or result.get("alignments")):
        result["inspection_plan"] = inspection_plan(source, result)
    return result


def inspection_plan(source, result):
    spec = source["inspection"]
    probes = []
    if source["kind"] == "graph":
        candidates = result["candidates"]
        readings = {c["id"]: tuple(c["readbacks"][spec["query"]]["vertices"]) for c in candidates}
        for p in spec["probes"]:
            points = p["points"]
            if len(points) != 3 or len(set(points)) != 3:
                raise ValueError("an inspection must specify three distinct source points")
            predictions = {c["id"]: bool(set.intersection(*(set(c["translation"][x]) for x in points)))
                           for c in candidates}
            probes.append(Probe(p["name"], "shared endpoint of " + ", ".join(points),
                                predictions, p.get("cost", 1)))
    else:
        candidates = result["alignments"]
        readings = {c["id"]: tuple(c["selections"][s]["native_state"] for s in spec["selections"])
                    for c in candidates}
        native = source.get("native_algebra", source.get("lattice"))
        for p in spec["probes"]:
            if p["record"] not in source["records"] or p["state"] not in native["elements"]:
                raise ValueError("inspection record and state must belong to the source")
            predictions = {}
            for c in candidates:
                test = next(t for t in c["record_tests"] if t["record"] == p["record"])
                predictions[c["id"]] = p["state"] in test["true_states"]
            probes.append(Probe(p["name"], f'{p["record"]} holds at {p["state"]}',
                                predictions, p.get("cost", 1)))
    return render_plan(FiniteEvidence(readings, probes).optimal_plan())


def table(headings, rows):
    def cell(value):
        if isinstance(value, (dict, list, tuple)) or value is None:
            value = json.dumps(value, ensure_ascii=False)
        return escape(str(value))

    return ("<table><thead><tr>" + "".join(f"<th>{cell(h)}</th>" for h in headings)
            + "</tr></thead><tbody>" + "".join(
                "<tr>" + "".join(f"<td>{cell(v)}</td>" for v in row) + "</tr>"
                for row in rows) + "</tbody></table>")


def reader(result):
    parts = ['<!doctype html><meta charset="utf-8"><title>Native view dictionaries</title>',
             '<style>body{max-width:78ch;margin:2rem auto;font:16px/1.5 system-ui}'
             'table{border-collapse:collapse;margin:.7em 0}th,td{padding:.4em .8em;'
             'border:1px solid #aab6bc;text-align:left}details{margin:.8em 0}</style>',
             '<h1>Native view dictionaries</h1>']
    if result["kind"] == "graph":
        candidates = result["candidates"]
        alternatives = [(row["id"], row["possible_tuples"]) for row in result["query_summaries"]]
    else:
        candidates = result["alignments"]
        alternatives = [(f'{row["left"]} with {row["right"]}', row["possible_joint_states"])
                        for row in result["joint_answers"]]

    parts.append(f"<p>{len(candidates)} admissible dictionaries.</p>")
    if alternatives:
        parts.append(table(["Selected readings", "Jointly possible native answers"], alternatives))
    if not candidates:
        parts.append("<p>" + escape(result.get("reason", "The supplied constraints admit no dictionary.")) + "</p>")

    if "inspection_plan" in result:
        parts.append("<h2>Permitted observations</h2><pre>" + escape(result["inspection_plan"]) + "</pre>")

    for candidate in candidates:
        parts.append("<details><summary>Dictionary " + escape(candidate["id"]) + "</summary>")
        if "translation" in candidate:
            parts.append(table(["Source point", "Native adjacent vertices"], candidate["translation"].items()))
            for name, reading in candidate["readbacks"].items():
                parts.append("<h3>" + escape(name) + "</h3>")
                parts.append(table(["Selected points", "Native edges", "Shared vertices"],
                                    [(e["source_pair"], e["translated_adjacent_pairs"], e["intersection"])
                                     for e in reading["evidence"]]))
        else:
            if "native_role_dictionary" in candidate:
                parts.append(table(["Role", "Native name"], candidate["native_role_dictionary"].items()))
            parts.append(table(["Source record", "Native threshold", "States where true"],
                               [(t["record"], t["native_threshold"], t["true_states"])
                                for t in candidate["record_tests"]]))
            parts.append(table(["Selection", "Native state"],
                               [(s, v["native_state"]) for s, v in candidate["selections"].items()]))
        parts.append("</details>")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for verb in ("derive", "check"):
        cmd = actions.add_parser(verb)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("result", type=Path)
        if verb == "derive":
            cmd.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        result = derive(json.loads(args.source.read_text(encoding="utf-8")))
        if args.action == "check":
            replay = json.loads(args.result.read_text(encoding="utf-8"))
            canonical = lambda obj: json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False)
            if canonical(result) != canonical(replay):
                parser.exit(1, "Result differs from the complete source replay.\n")
            print("All native dictionaries and joint readings reproduced.")
            return
        args.result.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if args.html:
            args.html.write_text(reader(result), encoding="utf-8")
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
