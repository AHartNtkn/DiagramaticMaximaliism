"""Draw the exact zero-at-origin readings of a rational polynomial after native operations."""
import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import sympy as sp


@dataclass
class Profile:
    name: str
    # Entry j lists those available shifts at which the j-th derivative vanishes.
    # Every derivative beyond this list is identically zero, including order 0 for f=0.
    rows: list[set[int]]


def make_profile(name, coeffs, allow_shift):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Each polynomial needs a nonempty name.")
    if not isinstance(coeffs, list) or not coeffs or any(type(c) not in (int, str) for c in coeffs):
        raise ValueError("List each polynomial's coefficients as exact integers or rational strings.")
    coefficients = [Fraction(c) for c in coeffs]
    x = sp.Symbol("x")
    polynomial = sp.Poly.from_list(list(reversed(coefficients)), x, domain=sp.QQ)
    rows = []
    while not polynomial.is_zero:
        if allow_shift:
            roots = {int(r) for r in polynomial.ground_roots() if r.is_integer and r >= 0}
        else:
            roots = {0} if polynomial.eval(0) == 0 else set()
        rows.append(roots)
        polynomial = polynomial.diff()
    return Profile(name, rows)


def draw(profiles, allow_shift):
    columns = sorted({0}.union(*(row for profile in profiles for row in profile.rows)))
    max_digits = max(len(str(k)) for k in columns)
    cell_width = max(56, 9 * max_digits + 16)
    width = max(860, 150 + cell_width * len(columns),
                max(24 + 14 * len(profile.name) for profile in profiles))
    height = 145 + sum(105 + 28 * len(profile.rows) for profile in profiles)
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", viewBox=f"0 0 {width} {height}",
                     role="img")
    ET.SubElement(svg, "title").text = "Which experiments give a zero reading?"
    ET.SubElement(svg, "desc").text = "For each derivative order, a filled circle means zero at the indicated shift."
    ET.SubElement(svg, "rect", width="100%", height="100%", fill="#fffcf5")

    def text(x, y, label, size=15):
        ET.SubElement(svg, "text", x=str(x), y=str(y), fill="#233e40",
                      attrib={"font-size": str(size), "font-family": "sans-serif"}).text = label

    text(22, 34, "Which experiments give a zero reading?", 23)
    text(22, 62, "Choose a derivative order j and a shift count k. A filled circle means a zero reading.")
    if allow_shift:
        text(22, 88, "Columns are exact counts, spaced for reading. Other nonnegative shifts give nonzero values on numbered rows.")
    else:
        text(22, 88, "Only differentiation is available. Every observation is made at the original argument, k = 0.")
    y = 120
    for profile in profiles:
        text(22, y, profile.name, 19)
        text(28, y + 26, "order j")
        for col, k in enumerate(columns):
            text(117 + cell_width * col, y + 26, f"k={k}")
        y += 52
        for j, roots in enumerate(profile.rows):
            text(35, y, str(j))
            for col, k in enumerate(columns):
                hit = k in roots
                shape = ET.SubElement(svg, "circle", cx=str(129 + cell_width * col), cy=str(y - 5), r="6",
                                      fill="#196a61" if hit else "none", stroke="#39756d")
                ET.SubElement(shape, "title").text = f"j={j}, k={k}: {'zero' if hit else 'nonzero'}"
            y += 28
        tail = "All orders" if not profile.rows else f"j ≥ {len(profile.rows)}"
        text(28, y + 1, tail + "    Every available shift gives zero.")
        y += 53
    return ET.ElementTree(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--only-differentiate", action="store_true")
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Choose an output distinct from the input.")
        data = json.loads(args.source.read_text())
        if not isinstance(data, dict) or set(data) != {"polynomials"}:
            raise ValueError("Supply a JSON object with a polynomials mapping.")
        values = data["polynomials"]
        if not isinstance(values, dict) or not values:
            raise ValueError("Supply at least one named polynomial.")
        allow = not args.only_differentiate
        profiles = [make_profile(name, coeffs, allow) for name, coeffs in values.items()]
        draw(profiles, allow).write(args.output, encoding="utf-8", xml_declaration=True)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
