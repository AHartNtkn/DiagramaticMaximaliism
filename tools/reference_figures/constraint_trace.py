"""Draw the simultaneous implications of finite pairwise bijection constraints."""
import argparse
import json
from math import ceil
from pathlib import Path
from xml.etree import ElementTree as ET


def construct(data):
    variables = data["variables"]
    if not isinstance(variables, dict) or not variables:
        raise ValueError("Give at least one named variable and its possible values.")
    for name, values in variables.items():
        if not name or not isinstance(values, list) or not values or any(
            not isinstance(v, str) or not v for v in values
        ) or len(set(values)) != len(values):
            raise ValueError("Each variable needs a nonempty list of distinct string values.")
    points = [(var, value) for var, values in variables.items() for value in values]
    index = {point: i for i, point in enumerate(points)}
    links = {}
    for rule in data["requirements"]:
        u, v = rule["left"], rule["right"]
        if u not in variables or v not in variables:
            raise ValueError("Each endpoint must be a declared simultaneous variable.")
        pairs = rule["pairs"]
        if not pairs or any(len(p) != 2 for p in pairs):
            raise ValueError("Each requirement needs a table of allowed pairs.")
        left, right = zip(*pairs)
        if sorted(left) != sorted(variables[u]) or sorted(right) != sorted(variables[v]):
            raise ValueError(f'{rule["name"]} does not define a bijection on its two domains.')
        for a, b in pairs:
            ends = tuple(sorted((index[u, a], index[v, b])))
            if ends[0] != ends[1]:
                links.setdefault(ends, []).append(rule["name"])
    return points, links


def draw(data):
    points, links = construct(data)
    # All state dots lie on a line. Each distinct pair determines one semicircle.
    # Concentric arcs stay distinct; unmarked crossings allow no transfer.
    spacing = max(58, 12 * max(len(v) for _, v in points))
    positions = [48]
    for left, right in zip(points, points[1:]):
        positions.append(positions[-1] + spacing + (26 if left[0] != right[0] else 0))
    radius = max(((positions[b] - positions[a]) / 2 for a, b in links), default=0)
    baseline = ceil(radius) + 95
    width = max(675, positions[-1] + 100)
    height = baseline + 116
    svg = ET.Element("svg", {"xmlns":"http://www.w3.org/2000/svg", "role":"img",
                             "viewBox":f"0 0 {width} {height}"})
    ET.SubElement(svg, "title").text = "Trace implications using shared state dots"
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="white")

    def text(x, y, value, size=14, anchor="start"):
        ET.SubElement(svg, "text", {"x":str(x),"y":str(y),"font-family":"sans-serif",
                                   "font-size":str(size),"text-anchor":anchor,
                                   "fill":"#18333e"}).text = value

    text(24, 31, "Can the required values coexist?", 23)
    text(24, 56, "Trace an arc end to end. Change arcs only at a filled dot.")
    for (i, j), names in sorted(links.items()):
        x, y = positions[i], positions[j]
        r = (y - x) / 2
        curve = ET.SubElement(svg, "path", d=f"M {x} {baseline} A {r} {r} 0 0 1 {y} {baseline}",
                              fill="none", stroke="#267687", attrib={"stroke-width":"2"})
        ET.SubElement(curve, "title").text = ", ".join(dict.fromkeys(names))
    for x, (var, val) in zip(positions, points):
        dot = ET.SubElement(svg, "circle", cx=str(x), cy=str(baseline), r="5", fill="#123e50")
        ET.SubElement(dot, "title").text = f"{var} = {val}"
        text(x, baseline + 25, val, 15, "middle")
    for var in data["variables"]:
        cols = [x for x, point in zip(positions, points) if point[0] == var]
        ET.SubElement(svg, "line", x1=str(cols[0]-12), x2=str(cols[-1]+12),
                      y1=str(baseline+34), y2=str(baseline+34), stroke="#708995")
        text((cols[0]+cols[-1])/2, baseline+55, var, 16, "middle")
    text(24, baseline + 91, "Can a trace from the chosen value reach a different value of the same variable?")
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose a separate output path for the figure.")
        draw(json.loads(args.source.read_text())).write(args.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
