"""Calibrated unlabelled interval depictions and their geometry-only reader."""
from fractions import Fraction
from math import lcm
import random
from xml.etree import ElementTree as ET


COLORS = ("#007c80", "#b85726", "#477ab0", "#9c4883", "#709644", "#996a2c", "#5d537e", "#787878")
SVG = "{http://www.w3.org/2000/svg}"


def palette(pigments):
    if len(pigments) > len(COLORS):
        raise ValueError("The strip renderer supports up to eight distinct visible pigments")
    return dict(zip(pigments, COLORS))


def emission_totals(spec, source, word):
    """Execute literal native recipes, independently of the compiler's matrix products."""
    quantities = dict(zip(spec["kinds"], map(Fraction, source), strict=True))
    for action in word:
        following = dict.fromkeys(quantities, Fraction(0))
        for kind, quantity in quantities.items():
            for term in spec["controls"][action][kind]:
                following[term["kind"]] += quantity * Fraction(term["quantity"])
        quantities = following
    totals = dict.fromkeys(spec["pigments"], Fraction(0))
    for kind, quantity in quantities.items():
        for fragment in spec["emissions"][kind]:
            totals[fragment["pigment"]] += quantity * Fraction(fragment["length"])
    return totals


def units_over_32(quantity):
    """Format one thirty-second of an integer exactly as a native SVG decimal."""
    whole, remainder = divmod(quantity, 32)
    return f"{whole}.{remainder * 3125:05d}"


def draw(path, totals, colors, variant):
    """Fuse by pigment, subdivide, then forget the piece identities and native order."""
    pieces = []
    for i, (pigment, length) in enumerate(totals.items()):
        if length:
            count = 1 + (i + variant) % 4
            pieces.extend([(pigment, length / count)] * count)
    random.Random(variant).shuffle(pieces)
    unit = lcm(*(length.denominator for _, length in pieces))
    widths = [int(unit * length) for _, length in pieces]
    extent = max(sum(widths), unit)
    height = max(1, extent // 16)
    margin = max(1, extent // 40)
    root = ET.Element("svg", {"xmlns": SVG[1:-1], "viewBox": f"0 0 {extent+2*margin} {height*4}"})
    ET.SubElement(root, "title").text = "Calibrated intervals and one unit bar"
    x = margin
    for (pigment, _), width in zip(pieces, widths):
        # White separators mark the redraw's current seams.
        ET.SubElement(root, "rect", {"x": str(x), "y": str(height//2), "width": str(width),
                                    "height": str(height), "fill": colors[pigment],
                                    "stroke": "white", "stroke-width": units_over_32(min(width, 2*height))})
        x += width
    ET.SubElement(root, "line", {"x1":str(margin), "x2":str(margin+unit), "y1":str(height*3),
                                "y2":str(height*3), "stroke":"#242424", "stroke-width":units_over_32(4*height)})
    ET.ElementTree(root).write(path, encoding="utf-8")


def read(path, colors):
    """Read the actual flat strip. The black bar visibly denotes one unit."""
    root = ET.parse(path).getroot()
    if root.tag != SVG+"svg" or set(root.attrib) != {"viewBox"}:
        raise ValueError("Expected a calibrated strip in native flat coordinates")
    x, y, max_x, max_y = map(Fraction, root.attrib["viewBox"].split())
    if (x, y) != (0, 0) or max_x <= 0 or max_y <= 0:
        raise ValueError("Invalid strip viewport")
    fields = {
        SVG+"title": set(),
        SVG+"line": {"x1", "y1", "x2", "y2", "stroke", "stroke-width"},
        SVG+"rect": {"x", "y", "width", "height", "stroke", "stroke-width", "fill"},
    }
    for item in root:
        if len(item) or set(item.attrib) != fields.get(item.tag):
            raise ValueError("Expected only flat visible intervals and a calibration bar")
    bars = root.findall(SVG+"line")
    if len(bars) != 1:
        raise ValueError("A strip must contain one unit bar")
    bar = bars[0]
    unit = Fraction(bar.attrib["x2"]) - Fraction(bar.attrib["x1"])
    bar_y = Fraction(bar.attrib["y1"])
    bar_stroke = Fraction(bar.attrib["stroke-width"])
    if (unit <= 0 or bar_y != Fraction(bar.attrib["y2"]) or bar.attrib["stroke"] != "#242424"
            or not 0 <= Fraction(bar.attrib["x1"]) < Fraction(bar.attrib["x2"]) <= max_x
            or bar_stroke <= 0 or not bar_stroke/2 <= bar_y <= max_y-bar_stroke/2):
        raise ValueError("Invalid unit bar")
    inverse = {v:k for k,v in colors.items()}
    rectangles = root.findall(SVG+"rect")
    totals = dict.fromkeys(colors, Fraction(0))
    end = None
    for rect in sorted(rectangles, key=lambda r: Fraction(r.attrib["x"])):
        left = Fraction(rect.attrib["x"])
        width = Fraction(rect.attrib["width"])
        top = Fraction(rect.attrib["y"])
        height = Fraction(rect.attrib["height"])
        stroke = Fraction(rect.attrib["stroke-width"])
        if (not 0 < stroke < min(width, height) or rect.attrib["stroke"] != "white"
                or top < 0 or top+height+stroke/2 >= bar_y-bar_stroke/2
                or left < 0 or left+width > max_x or (end is not None and left != end)):
            raise ValueError("Expected adjacent visible intervals of positive length")
        totals[inverse[rect.attrib["fill"]]] += width / unit
        end = left + width
    return totals, len(rectangles)
