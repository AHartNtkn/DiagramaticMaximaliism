"""Run the worked real-root example and write its evidence and two endpoint drawings."""

import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLKIT = ROOT / "tools" / "dm.py"
SCENE = ROOT / "tools" / "engines" / "quadratic_spatial_warrants" / "scene.py"


def run(*args):
    return subprocess.run([sys.executable, *args], check=True, text=True,
                          stdout=subprocess.PIPE).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="new directory for this run")
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True)

    source = out / "polynomial.json"
    edits = out / "edits.json"
    paths = out / "paths.json"
    source.write_text(json.dumps({"degree": 2, "coefficients": [[-1, 0], [0, 0]]}))
    run(TOOLKIT, "run", "formula_edits", source, "-o", edits)
    run(TOOLKIT, "check", "formula_edits", source, edits, "-o", paths)

    law = out / "question.json"
    rule = out / "rule.json"
    r, b, c = (["var", i] for i in range(3))
    law.write_text(json.dumps({"name": "Root membership", "variables": ["r", "b", "c"],
                               "expr": ["add", ["mul", r, ["add", r, b]], c]}))
    run(TOOLKIT, "run", "quadratic_spatial_warrants", law, "--output", rule)
    run(TOOLKIT, "check", "quadratic_spatial_warrants", law, rule)

    # The two choices refer to the source motion direction, independent of slot indexing.
    checked = json.loads(paths.read_text())
    motions = {p["source_direction"]: p for chart in checked["charts"]
               for branch in chart["branches"] for p in branch["paths"]}
    rows = []
    labels = []
    for name, direction, linear, constant in [("coefficient", "1", 0, 1),
                                               ("factor", "X - 1", 1, -1)]:
        step = Fraction(motions[direction]["dyadic_step"])
        for progress in (0, Fraction(1, 2), 1):
            change = step * progress
            rows.append(["1", str(linear * change), str(-1 + constant * change)])
            labels.append((name, progress))

    row_file = out / "rows.json"
    scene = out / "scene.json"
    row_file.write_text(json.dumps(rows))
    run(SCENE, "load", rule, row_file, "--radius", "2", "--output", scene)
    print("gesture      progress   signed double area   root present")
    for index, (name, progress) in enumerate(labels):
        drawing = ["--svg", out / f"{name}.svg"] if progress == 1 else []
        answer = json.loads(run(SCENE, "read", scene, str(index), *drawing))
        root, linear, constant = map(Fraction, rows[index])
        residual = root * (root + linear) + constant
        if (Fraction(answer["double_area_sum"]) != residual
                or answer["judgment"] != (residual == 0)):
            raise ValueError(f"Drawing disagrees with source at {name}, {progress}")
        print(f"{name:12} {str(progress):10} {str(residual):20} {answer['judgment']}")


if __name__ == "__main__":
    main()
