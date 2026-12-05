"""Calibrate a registered display against a native reading."""
import argparse
from html import escape
import json
from pathlib import Path
from experiments import design
from line import compact, repaired, tie_count


def derive(source):
    if source["kind"] == "planar":
        return design(source)
    if source["kind"] != "line":
        raise ValueError("Choose a line or a planar design")
    n = source["size"]
    if type(n) is not int or n < 1 or source["task"] not in ("subset", "hull"):
        raise ValueError("Provide a positive size and a subset or hull task")
    if type(source["three_neighbor_report"]) is not int or source["three_neighbor_report"] != 0:
        raise ValueError("The line theorem requires a zero reading on the three-neighbor calibration")
    needs_trial = n >= 5 and source["task"] == "subset"
    evidence = source.get("four_neighbor_report")
    if evidence is not None and (type(evidence) is not int or evidence not in (0, 1)):
        raise ValueError("A calibration result must be a comparator bit")
    if needs_trial and evidence is None:
        return {"load": "11011", "read_zero_based_site": 2,
                "on_zero": list(compact(n)), "on_one": list(repaired(n))}
    space = needs_trial and evidence == 1
    positions = list(repaired(n) if space else compact(n))
    return {"positions": positions, "minimum_span": positions[-1] + 1,
            "number_of_optima": tie_count(n) if space else 1, "task": source["task"]}


def draw(source, result):
    rows = []
    if source["kind"] == "planar":
        rows = [(row["name"], row["sites"]) for row in source["layouts"]]
    else:
        rows = [(key, [(x, 0) for x in result[key]]) for key in ("positions", "on_zero", "on_one") if key in result]
    figures = []
    for name, sites in rows:
        xs, ys = zip(*sites)
        width, height = max(xs)-min(xs)+2, max(ys)-min(ys)+2
        glyphs = "".join(f'<circle cx="{x-min(xs)+1}" cy="{y-min(ys)+1}" r=".22"/>'
                         for x,y in sites)
        figures.append(f'<h2>{escape(name)}</h2><svg width="450" height="140" viewBox="0 0 {width} {height}" '
                       f'role="img" aria-label="Registered centers for {escape(name)}">{glyphs}</svg>')
    return ('<!doctype html><meta charset="utf-8"><title>Calibrate a reading</title><h1>Calibrate a reading</h1>'
            + ''.join(figures) + '<pre>'+escape(json.dumps(result,indent=2))+'</pre>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    build = sub.add_parser("build")
    build.add_argument("--html", type=Path)
    for entry in (build, sub.add_parser("check")):
        entry.add_argument("source", type=Path)
        entry.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        result = derive(source)
        if args.action == "check":
            if json.loads(args.report.read_text()) != result:
                raise ValueError("Report differs from the native calculation")
        else:
            args.report.write_text(json.dumps(result,indent=2)+"\n")
            if args.html:
                args.html.write_text(draw(source,result))
        print(json.dumps(result))
    except (OSError, TypeError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
