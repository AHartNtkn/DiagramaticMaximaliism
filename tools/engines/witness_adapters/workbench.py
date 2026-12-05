"""Construct a witness-returning interpretation and inspect a candidate's actual output."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path

from adapters import decode_selection, derive_routes, json_ready, synthesize_lattice


def build(source):
    if source["kind"] == "lattice":
        return json_ready(synthesize_lattice(source, source.get("lower"), source.get("upper")))
    if source["kind"] == "route":
        return json_ready(derive_routes(source))
    raise ValueError("The source kind must be lattice or route")


def read_witness(source, report, witness):
    if report["status"] == "derived":
        side = set(witness["source_side"])
        network = report["network"]
        cost = sum((Fraction(c) for u, v, c, _ in network["arcs"] if u in side and v not in side), Fraction(0))
        if cost != Fraction(report["result"]["capacity"]):
            raise ValueError("The proposed cut is not optimal")
        state = decode_selection(source, report["structure"], side)
        if Fraction(source["score"][state]) != cost + Fraction(network["offset"]):
            raise ValueError("Cut cost does not recover the native score")
        return {"selection": state, "score": str(source["score"][state])}
    if report["status"] == "path":
        word = witness["actions"]
        if not isinstance(word, list):
            raise ValueError("Provide an ordered list of actions")
        if source.get("exact_length") is not None and len(word) != source["exact_length"]:
            raise ValueError("Wrong path length for the native task")
        trace = [source["start"]]
        for action in word:
            transitions = source["transitions"][trace[-1]]
            if action not in transitions:
                raise ValueError("Disabled action at native selection " + trace[-1])
            trace.append(transitions[action])
        if trace[-1] not in source["goals"]:
            raise ValueError("The route does not reach a native goal")
        return {"native_trace": trace}
    raise ValueError("This report has no positive target witness")


def check(source, report):
    # Replay the derived parameters, then check against the native task directly.
    if build(source) != report:
        raise ValueError("The claimed interpretation differs from the exact calculation")
    if report["status"] in ("derived", "empty_interval"):
        lower, upper = report["network"]["lower"], report["network"]["upper"]
        feasible = [s for s in source["states"] if source["meet"][s][lower] == lower
                    and source["join"][s][upper] == upper]
        if not feasible:
            if report["status"] != "empty_interval":
                raise ValueError("No native selection satisfies these bounds")
        else:
            answer = read_witness(source, report, report["result"])
            if answer["selection"] not in feasible or Fraction(answer["score"]) != min(
                    Fraction(source["score"][s]) for s in feasible):
                raise ValueError("Native interval optimum disagrees with the decoded cut")
    elif report["status"] == "path" and read_witness(source, report, report)["native_trace"] != report["native_trace"]:
        raise ValueError("The native execution differs from the displayed path")


def figure(source, report):
    status = report["status"]
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
             'content="width=device-width,initial-scale=1"><title>From method output to native witness</title>'
             '<style>body{font:1rem system-ui;max-width:58rem;margin:2rem auto;padding:0 1rem}'
             'table{border-collapse:collapse}td,th{padding:.4rem;border:1px solid #bbb}'
             '.trace{display:flex;align-items:center;flex-wrap:wrap;gap:.5em}.node{padding:.4em;border:2px solid #126869}'
             'details{padding:.4rem 0}pre{white-space:pre-wrap}</style>'
             '<h1>From method output to native witness</h1>']
    if status in ("derived", "empty_interval"):
        network, structure = report["network"], report["structure"]
        side = set(report["result"]["source_side"])
        parts.append('<h2>Directed cut</h2><p>Each row is an arc in the synthesized network. '
                     'A marked arc leaves the returned source side and contributes its capacity.</p>'
                     '<table><tr><th>From</th><th>To</th><th>Capacity</th><th>Meaning</th><th>Cut</th></tr>')
        labels = {v:p for p,v in structure["target_nodes"].items()}
        labels.update({"@s":"Source terminal","@t":"Sink terminal"})
        for u, v, cap, role in network["arcs"]:
            cells = [labels[u], labels[v], cap, role, "✓" if u in side and v not in side else ""]
            parts.append("<tr>" + "".join(f"<td>{escape(str(cell))}</td>" for cell in cells) + "</tr>")
        parts.append("</table>")
        if status == "derived":
            parts.append(f'<h2>Decoded selection</h2><p>{escape(report["native"])} · score {escape(report["native_score"])}</p>'
                         '<p>Inspect all optimal cuts and their distinct native selections below. '
                         'This display enumerates the input states as an additional expense.</p>')
            for name in source["states"]:
                if (source["meet"][network["lower"]][name] != network["lower"]
                        or source["meet"][name][network["upper"]] != name
                        or Fraction(source["score"][name]) != Fraction(report["native_score"])):
                    continue
                features = structure["features"][name]
                on = [structure["target_nodes"][p] for p,b in zip(structure["primes"], features) if b]
                witness = {"source_side":["@s", *on]}
                result = read_witness(source, report, witness)
                parts.append(f'<details><summary>{escape(result["selection"])}</summary>'
                             f'<pre>{escape(json.dumps(witness))}</pre></details>')
        else:
            parts.append("<p>No native state meets the interval bounds.</p>")
    elif status == "path":
        parts.append('<h2>Replay from the native start</h2><div class="trace">')
        for i, state in enumerate(report["native_trace"]):
            if i:
                parts.append(f'<span>— {escape(report["actions"][i-1])} →</span>')
            parts.append(f'<span class="node">{escape(state)}</span>')
        parts.append("</div>")
    elif status == "no_path":
        parts.append('<h2>The reachable quotient has no accepting position</h2>'
                     '<p>Reachable pairs of quotient class and step count</p>'
                     f'<pre>{escape(json.dumps(report["closed_reachable_set"]))}</pre>')
    elif status == "score_rejected":
        parts.append('<h2>The score cannot be represented by the promised cut</h2>'
                     '<p>Separating coefficients on native selections</p>'
                     f'<pre>{escape(json.dumps(report["fit"]["dual"], indent=2))}</pre>')
    else:
        parts.append(f'<h2>Native operation law fails</h2><pre>{escape(json.dumps(report,indent=2))}</pre>')
    if "blocks" in report:
        parts.append('<h2>Derived quotient classes</h2><ol start="0">'+''.join(
            '<li>'+', '.join(map(escape, block))+'</li>' for block in report["blocks"])+'</ol>')
    return ''.join(parts)+'</html>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    build_parser = subs.add_parser("build")
    build_parser.add_argument("--html", type=Path)
    read_parser = subs.add_parser("read")
    for sub in (build_parser, read_parser, subs.add_parser("check")):
        sub.add_argument("source", type=Path)
        sub.add_argument("report", type=Path)
    read_parser.add_argument("witness", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        if args.action == "build":
            report = build(source)
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(source, report))
        else:
            report = json.loads(args.report.read_text())
            check(source, report)
            if args.action == "read":
                answer = read_witness(source, report, json.loads(args.witness.read_text()))
                print(json.dumps(answer))
                return
        print(report["status"])
    except (OSError, KeyError, TypeError, ValueError, ZeroDivisionError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
