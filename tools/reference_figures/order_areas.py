"""Draw exact areas and order-reflecting inclusion from a finite partial order."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, ElementTree


def direct_area_realization(order, areas):
    """Exact rectangles or a necessary-condition obstruction, for rational areas.

    Returns a dictionary. On success regions[p] is a tuple of disjoint
    rectangles (left, right, bottom, top). Every native non-inclusion has
    positive area. On failure the returned indices certify a violated
    required area or order condition.
    """
    n = len(order)
    sizes = tuple(map(F, areas))
    if len(sizes) != n or any(size < 0 for size in sizes):
        raise ValueError("Supply one nonnegative rational area per native element.")
    for p in range(n):
        for q in range(n):
            if p != q and order[p][q] and not sizes[p] < sizes[q]:
                return {"status": "impossible", "reason": "strict_inclusion_area", "pair": (p, q)}
            if sizes[p] == 0 and not order[p][q]:
                return {"status": "impossible", "reason": "zero_nonleast_area", "pair": (p, q)}
    positive = [x for x in range(n) if sizes[x] > 0]
    memberships = [
        frozenset(x for x in positive if order[x][p])
        for p in range(n)
    ]
    counts = [len(values) for values in memberships]
    bounds = [F(1)]
    bounds += [sizes[p] / counts[p] for p in range(n) if counts[p]]
    bounds += [
        (sizes[q] - sizes[p]) / (counts[q] - counts[p])
        for p in range(n) for q in range(n) if p != q and order[p][q]
    ]
    assert all(bound > 0 for bound in bounds)
    epsilon = min(bounds) / 2
    residual = [sizes[p] - epsilon * counts[p] for p in range(n)]
    tagged_rectangles = {
        x: (2 * j * epsilon, (2 * j + 1) * epsilon, F(2), F(3))
        for j, x in enumerate(positive)
    }
    regions = []
    for p in range(n):
        native_region = []
        if residual[p] > 0:
            native_region.append((F(0), residual[p], F(0), F(1)))
        native_region += [tagged_rectangles[x] for x in sorted(memberships[p])]
        regions.append(tuple(native_region))
    return {
        "status": "realized",
        "epsilon": epsilon,
        "regions": tuple(regions),
        "residual": tuple(residual),
    }


def read_source(data):
    labels = list(data["areas"])
    if not labels or not all(isinstance(name, str) and name for name in labels):
        raise ValueError("Provide a nonempty set of named objects and their areas")
    if any(type(value) not in (int, str) for value in data["areas"].values()):
        raise ValueError("Use integer areas or exact rational strings")
    index = {name: i for i, name in enumerate(labels)}
    n = len(labels)
    order = [[i == j for j in range(n)] for i in range(n)]
    for lower, upper in data["below"]:
        if lower == upper or lower not in index or upper not in index:
            raise ValueError("Each strict order relation needs two distinct object names")
        order[index[lower]][index[upper]] = True
    for k in range(n):
        for i in range(n):
            if order[i][k]:
                for j in range(n):
                    order[i][j] |= order[k][j]
    if any(order[i][j] and order[j][i] for i in range(n) for j in range(i)):
        raise ValueError("The proposed strict order contains a cycle")
    return labels, order, [F(data["areas"][name]) for name in labels]


def figure(data):
    labels, order, areas = read_source(data)
    result = direct_area_realization(order, areas)
    if result["status"] == "impossible":
        a, b = (labels[i] for i in result["pair"])
        if result["reason"] == "strict_inclusion_area":
            raise ValueError(f"{a} < {b} requires strictly increasing areas")
        raise ValueError(f"The zero-area object {a} requires positive area outside {b}")
    regions = result["regions"]
    right = max((rect[1] for region in regions for rect in region), default=F(1))
    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "role": "img",
                           "viewBox": f"0 0 760 {92 * len(labels) + 95}"})
    SubElement(root, "title").text = "Containment and area on a common scale"
    SubElement(root, "desc").text = ("Each panel shows one region. Compare areas and compare "
                                     "containment by corresponding positions in the two rows.")
    def text(x, y, value, size=15):
        SubElement(root, "text", {"x":str(x), "y":str(y), "font-family":"sans-serif",
                                  "font-size":str(size), "fill":"#202927"}).text = value
    text(20, 26, "Containment and area", 22)
    text(20, 50, "One coordinate system throughout. Green cells witness order. Blue strips supply remaining area.", 13)
    for i, (name, region, area) in enumerate(zip(labels, regions, areas)):
        y = i * 92 + 85
        text(20, y, f"{name}   ·   area {area}")
        for left, stop, bottom, top in region:
            # The same linear scale applies to every panel, including the order cells.
            x = 20 + float(left/right)*700
            width = float((stop-left)/right)*700
            rect = SubElement(root, "rect", {"x":str(x), "width":str(width), "height":"12",
                               "y":str(y+8 if bottom else y+35), "fill":"#106951" if bottom else "#436b94"})
            SubElement(rect,"title").text = f"[{left}, {stop}) × [{bottom}, {top}); area {(stop-left)*(top-bottom)}"
        if not region:
            text(20, y+30, "∅", 14)
    return ElementTree(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose an SVG output path distinct from the source.")
        tree = figure(json.loads(args.source.read_text()))
        tree.write(args.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError, KeyError, ZeroDivisionError, TypeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
