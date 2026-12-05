"""Find and draw a contradiction in rational linear inequalities A x <= b."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from certificates import exact_counts_and_width, extreme_certificate_weights, native_system, signed_strip_runs


def choose(system, width_bound):
    candidates = []
    for weights in extreme_certificate_weights(system):
        strips = signed_strip_runs(system, weights)
        count = sum(w > 0 for w in weights)
        cost = exact_counts_and_width(strips, count, width_bound=width_bound)
        candidates.append((cost["minimum_width"], count, weights, strips))
    if not candidates:
        raise ValueError("The inequalities are feasible. There is no contradiction to draw.")
    if width_bound is None:
        return min(candidates, key=lambda c: (c[0], c[1]))
    admissible = [c for c in candidates if c[0] <= width_bound]
    if not admissible:
        least = min(c[0] for c in candidates)
        raise ValueError(f"No minimal-support certificate fits width {width_bound}. The least width is {least}.")
    return min(admissible, key=lambda c: (c[1], c[0]))


def picture(system, choice):
    width, count, weights, strips = choice
    largest = max(max(strip["negative_total"], strip["positive_total"]) for strip in strips)
    labels = system["row_names"]
    legend = [f"{name}  ×  {w}" for name, w in zip(labels, weights) if w]
    extent = max(740, max(len(s) for s in [*legend, *(t["name"] for t in strips)]) * 15)
    svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "font-family": "sans-serif",
                             "role": "img", "viewBox": f"0 0 {extent} {140 + 29 * count + 110 * len(strips)}"})
    ET.SubElement(svg, "title").text = "Signed lengths for a contradiction"

    def text(x, y, value, size=15):
        ET.SubElement(svg, "text", {"x": str(x), "y": str(y), "font-size": str(size),
                                   "fill": "#142a33"}).text = value

    text(24, 37, "Signed contributions to a contradiction", 24)
    text(24, 68, f"Selected premises and weights. Minimum rail width: {width}")
    y = 98
    for entry in legend:
        text(24, y, entry)
        y += 29
    for strip in strips:
        text(24, y, "Right side" if strip["kind"] == "constant" else "Coefficient of " + strip["name"], 17)
        for sign, color in (("positive", "#237389"), ("negative", "#9a5d13")):
            y += 28
            text(24, y, "+" if sign == "positive" else "−")
            offset = Fraction(0)
            for run in strip[sign]:
                scale = extent - 215
                x = 60 + scale * float(offset / largest)
                length = scale * float(run["length"] / largest)
                segment = ET.SubElement(svg, "rect", {"x": str(x), "y": str(y - 14), "width": str(length),
                                         "height": "16", "fill": color, "stroke": "#fff", "stroke-width": "0.6"})
                ET.SubElement(segment, "title").text = f"{run['row_id']}: {run['weight']} × {run['source_coefficient']}"
                offset += run["length"]
            text(extent - 141, y, str(offset))
        y += 54
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", help="Keep proofs fitting this rational rail width and minimize their row count.")
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose a different output path from the native source.")
        source = json.loads(args.source.read_text())
        system = native_system(**source)
        bound = Fraction(args.width) if args.width is not None else None
        choice = choose(system, bound)
        picture(system, choice).write(args.output, encoding="utf-8", xml_declaration=True)
        print(json.dumps({"minimum_width": str(choice[0]), "premises": [
            name for name, w in zip(system["row_names"], choice[2]) if w]}))
    except (OSError, ValueError, ZeroDivisionError, TypeError, KeyError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
