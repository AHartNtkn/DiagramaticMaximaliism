"""Select certified one-slot actions that keep a named root or coefficient fixed."""

import argparse
import json
from pathlib import Path

import sympy as sp

from discover import scalar
from expressions import read_expression


def vanishes(value):
    return sp.Poly(value, sp.Dummy(), extension=True).is_zero


def matching_actions(checked, root=None, coefficient=None):
    x = sp.Symbol("X")
    source = sp.Poly(read_expression(checked["polynomial"]), x)
    if root is not None and not vanishes(source.eval(root)):
        raise ValueError("The named root is absent from the starting polynomial")
    if coefficient is not None and not 0 <= coefficient < source.degree():
        raise ValueError("Select a coefficient below the fixed monic leading term")
    actions = []
    for ci, chart in enumerate(checked["charts"], 1):
        for bi, branch in enumerate(chart["branches"], 1):
            for path in branch["paths"]:
                direction = sp.Poly(read_expression(path["source_direction"]), x)
                if root is not None and not vanishes(direction.eval(root)):
                    continue
                if coefficient is not None and not vanishes(direction.nth(coefficient)):
                    continue
                actions.append({"chart": ci, "lift": bi, "slot": path["slot"],
                                "direction": path["source_direction"],
                                "greatest_fixed_factor": path["fixed_factor"]})
    return actions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checked", type=Path)
    parser.add_argument("--keep-root", nargs=2, metavar=("REAL", "IMAG"))
    parser.add_argument("--keep-coefficient", type=int, metavar="DEGREE")
    args = parser.parse_args()
    root = None
    if args.keep_root is not None:
        real, imaginary = map(scalar, args.keep_root)
        root = real + sp.I*imaginary
    rows = matching_actions(json.loads(args.checked.read_text()), root, args.keep_coefficient)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
