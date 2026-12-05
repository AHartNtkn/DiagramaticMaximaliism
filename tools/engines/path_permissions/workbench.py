"""Choose and inspect the geometric readings warranted by native paths."""

import argparse
from html import escape
import json
from pathlib import Path

from paths import NativeError, Source, graph_plan, route, verify_comparison, verify_route


def derive(spec):
    source = {key: value for key, value in spec.items() if key != "reading"}
    reading = spec["reading"]
    task = reading["task"]
    if task == "witness":
        plan = graph_plan(source)
        evidence = route(source, reading["src"], reading["dst"], reading.get("via"))
        verify_route(source, evidence)
        return {"plan": plan, "route": evidence}
    if task not in ("compare", "full_homotopy"):
        raise ValueError("Choose witness, compare or full_homotopy")
    try:
        compiled = Source(source)
    except NativeError as exc:
        if exc.status not in ("unsupported", "resource_limit"):
            raise
        return {"plan": graph_plan(source), "unavailable": exc.as_dict()}
    plan = compiled.plan(task)
    result = {"plan": plan}
    if "left" in reading or "right" in reading:
        evidence = compiled.compare(reading["src"], reading["left"], reading["right"])
        verify_comparison(source, evidence)
        result["comparison"] = evidence
    return result


def word_text(word):
    return " → ".join(word) if word else "identity"


def draw_word(src, word, edges):
    """Keep repeated visits to an interface visible as separate stops on a path."""
    index = {edge["name"]: edge for edge in edges}
    nodes = [src] + [index[step]["dst"] for step in word]
    width = max(180, 105 * len(nodes))
    shapes = []
    for i, name in enumerate(nodes):
        x = 48 + 105 * i
        if i < len(word):
            shapes.append(f'<path d="M{x+6} 35h90l-7 -4m7 4l-7 4" fill="none" stroke="#21665d"/>'
                          f'<text x="{x+52}" y="25">{escape(word[i])}</text>')
        shapes.append(f'<circle cx="{x}" cy="35" r="5" fill="#21665d"/>'
                      f'<text x="{x}" y="55">{escape(name)}</text>')
    return (f'<div class="trace"><svg role="img" aria-label="{escape(word_text(word))}" '
            f'width="{width}" height="65" viewBox="0 0 {width} 65">'
            + ''.join(shapes) + '</svg></div>')


def reading_figure(report):
    plan = report["plan"]
    def label(value):
        return escape(str(value))
    parts = ['<!doctype html><meta charset="utf-8"><title>Native path reading</title>'
             '<style>body{font:17px system-ui;max-width:65rem;margin:2rem auto;padding:0 1rem}'
             'li{margin:.45rem 0}section{padding:1rem;background:#eef3f4;margin:1rem 0}'
             'details{margin:1rem 0}pre{overflow:auto}.trace{overflow-x:auto}svg text{font:12px system-ui;text-anchor:middle}</style>'
             '<h1>Native path reading</h1>']
    status = "available" if plan["status"] == "supported" else plan["status"]
    concept = plan.get("construction") or plan.get("fallback")
    parts.append(f'<p>{label(plan["task"])} · {label(status)} · {label(concept)}</p>')
    parts.append(f'<p>{label(plan.get("region_semantics",plan.get("scope","")))}</p>')
    if "unavailable" in report:
        parts.append(f'<p>{label(report["unavailable"]["message"])}</p>')
    parts.append('<details><summary>Steps available at the native interfaces</summary><ul>')
    for edge in plan["primitive_edges"]:
        parts.append(f'<li>{label(edge["src"])} → {label(edge["dst"])} via {label(edge["name"])}</li>')
    parts.append('</ul></details>')
    comparison = report.get("comparison")
    if comparison:
        parts.append(f'<section><h2>Compare two native paths</h2><p>{label(comparison["status"])}</p>')
        for side in ("left", "right"):
            proof = comparison[f"{side}_proof"]
            parts.append(draw_word(proof["src"], proof["input"], plan["primitive_edges"]))
        parts.append('<details><summary>Native proof or separating valuation</summary><pre>'
                     + label(json.dumps(comparison, indent=2))+'</pre></details></section>')
    if "route" in report:
        route_record = report["route"]
        if route_record["status"] == "reachable":
            parts.append(draw_word(route_record["src"], route_record["word"], plan["primitive_edges"]))
        parts.append('<h2>Route witness or closed reachable set</h2><pre>'
                     + label(json.dumps(report["route"], indent=2))+'</pre>')
    parts.append('<h2>Path operations</h2>')
    inverses = plan.get("groupoid", {})
    if inverses:
        parts.append('<details open><summary>Reversing a selected edge</summary><pre>'
                     + label(json.dumps(inverses, indent=2))+'</pre></details>')
    rank = plan.get("rank_one", {})
    if rank.get("order"):
        parts.append(f'<p>A boundary circuit is null after {label(rank["order"])} repetitions.</p>')
    for rule in plan.get("rules", []):
        left, right = word_text(rule["left"]), word_text(rule["right"])
        parts.append(f'<details><summary>{label(left)} ≃ {label(right)}</summary>'
                     f'<p>{label(rule["src"])} ⟶ {label(rule["dst"])}. This replacement preserves the '
                     'native comparison under typed prefixes and suffixes.</p></details>')
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    build = subs.add_parser("build")
    build.add_argument("--html", type=Path)
    for entry in (build, subs.add_parser("check")):
        entry.add_argument("source", type=Path)
        entry.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        result = derive(json.loads(args.source.read_text()))
        if args.action == "check":
            if json.loads(args.report.read_text()) != result:
                raise ValueError("The plan or reading disagrees with its native derivation")
        else:
            args.report.write_text(json.dumps(result, indent=2)+"\n")
            if args.html:
                args.html.write_text(reading_figure(result))
        plan = result["plan"]
        print(plan["task"], plan["status"], plan.get("construction") or plan.get("fallback"))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(1, str(exc)+"\n")


if __name__ == "__main__":
    main()
