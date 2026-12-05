"""Draw a product on the context addresses and bit sites derived from its monoid."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from synthesize import synthesize


def product_figure(source, left, right):
    report = synthesize(source)
    names = report["elements"]
    a, b = names.index(left), names.index(right)
    repair = report["repair"]
    maps, codes, truth = repair["maps"], repair["codes"], repair["truth"]
    output_map = [maps[a][x] for x in maps[b]]
    output_bits = [truth[2 * x + y] for x, y in zip(codes[a], codes[b])]
    compatible = [i for i in range(len(names))
                  if maps[i] == output_map and codes[i] == output_bits]
    answers = []
    for observation in source.get("observations", []):
        value = observation[compatible[0]]
        if any(observation[i] != value for i in compatible):
            raise ValueError("An observation is ambiguous on the output.")
        answers.append(json.dumps(value, ensure_ascii=False))
    count = len(output_map)
    header = f"{left} × {right}"
    width = max(800, 90 + 16 * max(map(len, [header, *names, *answers])))
    root = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                              "font-family": "sans-serif", "role": "img"})
    ET.SubElement(root, "title").text = header

    def label(x, y, string, size=16):
        ET.SubElement(root, "text", {"x": str(x), "y": str(y), "font-size": str(size),
                                     "fill": "#15252b"}).text = string

    label(24, 38, header, 24)
    y = 76
    if count:
        label(24, y, "Follow each route from left to right. Only dots are junctions.")
        xs = [75, width // 2, width - 85]
        y += 34
        for x, name in zip(xs, ["start", "after right", "after left"]):
            label(x - 20, y, name, 14)
        y += 30
        for layer, operand in enumerate((b, a)):
            for start, end in enumerate(maps[operand]):
                coords = {"x1": xs[layer], "y1": y + 38 * start,
                          "x2": xs[layer + 1], "y2": y + 38 * end}
                line = ET.SubElement(root, "line", {k: str(v) for k, v in coords.items()})
                line.set("stroke", "#007367" if not layer else "#44408a")
                line.set("stroke-width", "2")
        for x in xs:
            for port in range(count):
                cy = y + 38 * port
                ET.SubElement(root, "circle", {"cx": str(x), "cy": str(cy), "r": "5"})
                label(x - 18, cy - 5, str(port), 12)
        y += count * 38
    if output_bits:
        label(24, y, "Registered sites (left, right). Apply this rule in each column.")
        y += 25
        label(24, y, "     ".join(f"{k // 2}{k % 2} → {v}" for k, v in enumerate(truth)))
        for name, bits in ((left, codes[a]), (right, codes[b])):
            y += 24
            label(24, y, name + "   " + " ".join(map(str, bits)))
        y += 36
    label(24, y, "Native key", 19)
    y += 24
    label(24, y, "Match all route endpoints in start order and all retained site bits.")
    for i, name in enumerate(names):
        y += 25
        entries = []
        if count:
            entries.append("endpoints  " + " ".join(map(str, maps[i])))
        if output_bits:
            entries.append("bits  " + " ".join(map(str, codes[i])))
        label(24, y, "     ".join([name, *entries]))
    for value in answers:
        y += 28
        label(24, y, "Native observation: " + value)
    root.set("viewBox", f"0 0 {width} {y + 28}")
    return ET.ElementTree(root), [names[i] for i in compatible]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose an output distinct from the source.")
        figure, answers = product_figure(json.loads(args.source.read_text()), args.left, args.right)
        figure.write(args.output, encoding="utf-8", xml_declaration=True)
        print(json.dumps({"compatible_elements": answers}, ensure_ascii=False))
    except (OSError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
