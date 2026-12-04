"""Draw and report clipped inverse sets on a shared rational calibration rail."""
import argparse
import json
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

from sensors import SensorModel, rational


def rail_report(model, u, v):
    left = model.single_fiber("u", u)
    right = model.single_fiber("v", v)
    linked = sorted(set(left).intersection(right))
    if tuple(linked) != model.joint_fiber(u, v):
        raise ArithmeticError("inverse coordinates disagree with rail intersection")
    return {
        "u": list(map(str, left)), "v": list(map(str, right)),
        "same_setting": list(map(str, linked)),
        "independent_settings": [[str(x), str(y)] for x in left for y in right],
    }


def draw(model, u, v, report):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="750",
                     height="282", viewBox="0 0 750 282", role="img")
    ET.SubElement(svg, "title").text = "Squared-sensor readings on one setting axis"
    ET.SubElement(svg, "desc").text = (
        "A point on both rails is a compatible shared setting. "
        "Points on different rails can be chosen separately for independent settings."
    )

    def text(x, y, label, anchor="start"):
        node = ET.SubElement(svg, "text", x=str(x), y=str(y), fill="#172d3a",
                             attrib={"font-size": "14", "font-family": "sans-serif",
                                     "text-anchor": anchor})
        node.text = label

    def position(x):
        if model.upper == model.lower:
            return 395
        return 112 + 556 * float((x - model.lower) / (model.upper - model.lower))

    ET.SubElement(svg, "rect", width="750", height="282", fill="#fff")
    text(28, 32, f"Settings in [{model.lower}, {model.upper}]   ·   sensor centers {model.a} and {model.b}")
    for rail, reading, y, color in [("u", u, 86, "#135f65"), ("v", v, 168, "#814422")]:
        text(28, y + 4, f"{rail} = {reading}")
        ET.SubElement(svg, "line", x1=str(position(model.lower)), x2=str(position(model.upper)),
                      y1=str(y), y2=str(y), stroke="#61757b")
        for value in report[rail]:
            x = str(position(Fraction(value)))
            ET.SubElement(svg, "circle", cx=x, cy=str(y), r="6", fill=color)
            text(x, y + 23, value, "middle")
    for value in report["same_setting"]:
        x = str(position(Fraction(value)))
        ET.SubElement(svg, "line", x1=x, x2=x, y1="113", y2="156", stroke="#135f65",
                      attrib={"stroke-dasharray": "4 4"})
    text(28, 225, "Shared settings   " + (", ".join(report["same_setting"]) or "none"))
    text(28, 252, f"Independent choices   {len(report['u'])} × {len(report['v'])} ordered pairs")
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--svg", type=Path, required=True)
    args = parser.parse_args()
    source = json.loads(args.source.read_text())
    model = SensorModel(**source["model"])
    u, v = rational(source["u"]), rational(source["v"])
    report = rail_report(model, u, v)
    draw(model, u, v, report).write(args.svg, encoding="utf-8", xml_declaration=True)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
