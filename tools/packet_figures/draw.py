"""Draw the attainable totals from whole nonnegative numbers of positive integer packets."""
import argparse
from collections import Counter
from heapq import heappop, heappush
import json
from math import gcd
from pathlib import Path
from xml.etree import ElementTree as ET


def read_brief(path):
    brief = json.loads(path.read_text())
    if not isinstance(brief, dict) or set(brief) != {"packet_sizes", "start", "target"}:
        raise ValueError("Supply packet_sizes, start and target in the JSON brief.")
    sizes = brief["packet_sizes"]
    if not isinstance(sizes, list) or not sizes or any(type(x) is not int or x <= 0 for x in sizes):
        raise ValueError("packet_sizes must be a nonempty list of positive integers.")
    if any(type(brief[k]) is not int for k in ("start", "target")):
        raise ValueError("start and target must be integers.")
    return sorted(set(sizes)), brief["start"], brief["target"]


def residue_table(sizes):
    """Minimum displacement per reachable residue and a predecessor attaining it."""
    unit = gcd(*sizes)
    modulus = sizes[0]
    count = modulus // unit
    distances = {0: 0}
    previous = {}
    least_step = {}
    for step in sizes:
        residue = step % modulus
        if residue:
            least_step.setdefault(residue, step)
    if len(least_step) <= 1:
        # For two residue generators use modular inversion on demand, even at huge moduli.
        step = next(iter(least_step.values()), 0)
        inverse = pow(step // unit, -1, count) if count > 1 else 0

        def threshold(r):
            return None if r % unit else (r // unit * inverse % count) * step

        def witness(r):
            return Counter({step: r // unit * inverse % count}) if step else Counter()

        return threshold, witness

    if count > 50000:
        raise ValueError(f"The exact table needs {count} reachable residues; this tool supports 50000 "
                         "for general generator sets. No reachability conclusion was computed.")
    heap = [(0, 0)]
    while heap:
        total, residue = heappop(heap)
        if distances[residue] != total:
            continue
        for step in least_step.values():
            next_total = total + step
            next_residue = next_total % modulus
            if next_residue not in distances or next_total < distances[next_residue]:
                distances[next_residue] = next_total
                previous[next_residue] = (residue, step)
                heappush(heap, (next_total, next_residue))

    def witness(r):
        counts = Counter()
        while r:
            r, step = previous[r]
            counts[step] += 1
        return counts

    return distances.get, witness


def display_residues(m, selected):
    if m <= 16:
        return list(range(m))
    return sorted(set(range(10)) | {m - 1, selected, (selected - 1) % m, (selected + 1) % m})


def draw(sizes, start, target):
    m = sizes[0]
    distance = target - start
    selected = distance % m
    threshold, witness = residue_table(sizes)
    rows = display_residues(m, selected)
    thresholds = {r: threshold(r) for r in rows}
    values = sorted({x for x in thresholds.values() if x is not None} | {distance})
    positions = {x: 250 + i * 360 // max(1, len(values) - 1) for i, x in enumerate(values)}
    minimum = thresholds[selected]
    title = f"Can whole packets take {start} to {target}?"
    claim = f"The target displacement {distance} belongs to residue {selected} modulo {m}."
    if minimum is None:
        decision = f"No threshold exists here. Every packet is divisible by {gcd(*sizes)}."
    elif distance < minimum:
        decision = f"The first attainable displacement in this row is {minimum}. The requested {distance} lies below it."
    else:
        counts = witness(selected)
        counts[m] += (distance - minimum) // m
        terms = [f"{n} × {s}" for s, n in sorted(counts.items()) if n]
        decision = f"{start} + {' + '.join(terms) or '0'} = {target}."
    numbers = ', '.join(map(str, sizes))
    intro = f"Packet sizes: {numbers}. Each row uses one residue of the displacement from {start}."
    h = 205 + 37 * len(rows) + 89
    w = max(940, 9 * max(len(title), len(intro), len(claim), len(decision), max(len(str(x)) for x in values)) + 95)
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox=f"0 0 {w} {h}", role="img",
                     attrib={"aria-labelledby": "heading description"})
    ET.SubElement(svg, "title", id="heading").text = title
    ET.SubElement(svg, "desc", id="description").text = claim + " " + decision
    ET.SubElement(svg, "rect", width=str(w), height=str(h), fill="#fffdf8")

    def text(x, y, words, size=16, color="#253934"):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill=color,
                      attrib={"font-size":str(size), "font-family":"sans-serif"}).text = words

    text(24, 39, title, 25)
    text(24, 68, intro)
    text(24, 94, f"● first attainable displacement     → continues in steps of {m}     ◆ target in its residue only", 15)
    text(24, 118, "Horizontal position gives order only. Distances on the page do not measure numerical differences.", 14)
    shown = f"{len(rows)} selected rows of {m}" if len(rows) < m else f"all {m} rows"
    text(24, 153, f"Residue ({shown})", 15)
    text(672, 153, "First displacement", 15)
    for i, r in enumerate(rows):
        y = 188 + i * 37
        if r == selected:
            ET.SubElement(svg, "rect", x="16", y=str(y - 18), width=str(w - 32), height="35", fill="#f7ebcb")
        text(30, y + 4, str(r))
        low = thresholds[r]
        if low is None:
            text(672, y + 4, "unattainable residue", 15)
        else:
            x = positions[low]
            ET.SubElement(svg, "path", d=f"M{x} {y} H641 m-6 -4 6 4 -6 4", fill="none", stroke="#276c60",
                          attrib={"stroke-width":"2"})
            ET.SubElement(svg, "circle", cx=str(x), cy=str(y), r="5", fill="#276c60")
            text(672, y + 4, str(low))
        if r == selected:
            x = positions[distance]
            ET.SubElement(svg, "path", d=f"M{x} {y-14} l5 5 -5 5 -5 -5 Z", fill="#984d19")
    text(24, h-63, claim)
    text(24, h-32, decision, 17)
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--target", type=int, help="replace the target in the source brief")
    opts = parser.parse_args()
    try:
        if opts.output.resolve() == opts.source.resolve():
            raise ValueError("Choose an SVG output distinct from the native input.")
        sizes, start, target = read_brief(opts.source)
        tree = draw(sizes, start, target if opts.target is None else opts.target)
        tree.write(opts.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
