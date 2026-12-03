"""Discover visible relations and exact decision costs on source-bound color rasters."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from engine import analyse, discover, minimax
from model import json_value
from subject import parse


def reader_for(cases):
    result = minimax(cases)
    return {k: result[k] for k in ("cost", "ambiguity_pair", "policy", "worlds", "pixels")}


def analyze(spec):
    modes, actual, bound, baseline = parse(spec)
    first = next(iter(modes.values()))
    result = {"actual": actual, "support_bound": bound, "baseline": baseline,
              "cases": [{"source": json_value(c.source), "layout": json_value(c.layout),
                         "answer": json_value(c.answer)} for c in first], "modes": {}}
    if baseline is not None:
        old = modes[baseline][actual].raster
        possible = [i for i, c in enumerate(modes[baseline]) if c.raster == old]
    for name, cases in modes.items():
        case = cases[actual]
        raster = case.raster
        report = {"raster": raster.to_dict(), "scan_cost": len(raster.cells),
                  "reader": reader_for(cases),
                  "features": [analyse(f, raster, cases, case.source) for f in discover(raster, bound)]}
        if baseline is not None and name != baseline:
            reader = reader_for([cases[i] for i in possible])
            report["after_baseline"] = {
                "possible_cases": possible, "prior_samples": len(old.cells), "reader": reader,
                "total_cost": "infinity" if reader["cost"] == "infinity" else len(old.cells) + reader["cost"],
            }
        result["modes"][name] = report
    return result


def render(result, output):
    palette = ["#ffffff", "#d15113", "#0076af", "#794588"]
    modes = result["modes"]
    width = max(m["raster"]["width"] for m in modes.values())
    height = sum(m["raster"]["height"] + 3 for m in modes.values())
    page = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      width=str(16 * max(14, width)), height=str(16 * height),
                      viewBox=f"0 0 {max(14, width)} {height}")
    top = 0
    for name, report in modes.items():
        ET.SubElement(page, "text", x="0", y=str(top + 1), **{"font-size": "0.9"}).text = name
        raster = report["raster"]
        for i, v in enumerate(raster["cells"]):
            x, y = i % raster["width"], i // raster["width"]
            ET.SubElement(page, "rect", x=str(x), y=str(top + 2 + y),
                          width="1", height="1", fill=palette[v])
        top += raster["height"] + 3
    ET.ElementTree(page).write(output, encoding="utf-8", xml_declaration=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--svg", type=Path)
    args = p.parse_args()
    paths = [args.source, args.output] + ([args.svg] if args.svg else [])
    if len(set(path.resolve() for path in paths)) != len(paths):
        p.error("Choose distinct source and output paths")
    result = analyze(json.loads(args.source.read_text()))
    args.output.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    if args.svg:
        render(result, args.svg)
    print(json.dumps({name: report["reader"]["cost"] for name, report in result["modes"].items()}))


if __name__ == "__main__":
    main()
