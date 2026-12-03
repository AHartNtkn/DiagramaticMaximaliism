"""Compile an exact measurement scene and simulate chosen post-load readings."""
import argparse
import json
from pathlib import Path

from drawing import svg_page
from fields import acquire, read_query, render, synthesize
from input_spec import validate


def build(spec):
    validate(spec)
    public = synthesize(len(spec["source"]), spec.get("thresholds", []), spec["device"])
    report = {"public": public, "scene": None, "runs": [], "reuses": []}
    if public["status"] != "ready":
        return report
    scene = render(public, spec["source"])
    report["scene"] = scene
    for index, trial in enumerate(spec.get("trials", [])):
        run = acquire(public, scene, trial["query"], **trial.get("options", {}))
        report["runs"].append(run)
        for query in trial.get("reuse", []):
            answer = read_query(public, query, run["observations"])
            report["reuses"].append({"from_run": index, "query": query, "result": answer,
                                     "new_inspections": 0, "new_view_acquisitions": 0})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svg", type=Path, help="illustrate one physical page")
    parser.add_argument("--page", type=int, default=0, help="zero-based page for the SVG")
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.input, args.output, args.svg) if p is not None]
    if len(paths) != len(set(paths)):
        parser.error("Choose distinct input and output files")
    try:
        report = build(json.loads(args.input.read_text()))
        public = report["public"]
        if args.svg:
            if public["status"] != "ready":
                parser.error("No drawing fits this convention; omit --svg to inspect the budget result")
            if not 0 <= args.page < max(1, public["required_pages"]):
                parser.error("The selected page does not exist")
            svg_page(public, report["scene"]["sites"], args.page, args.svg)
        args.output.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"status": public["status"], "marks": public["slots"],
                          "pages": public["required_pages"], "runs": len(report["runs"])}))
    except (ValueError, ZeroDivisionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
