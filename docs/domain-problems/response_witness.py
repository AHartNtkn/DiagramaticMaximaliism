"""Follow a distinguishing response function into an exact pinned-reading test."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys

CLI = Path(__file__).resolve().parents[2] / "tools" / "dm.py"


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def invoke(*args):
    subprocess.run([sys.executable, str(CLI), *map(str, args)], check=True,
                   stdout=subprocess.DEVNULL)


def compare_operations(folder, name, basis):
    source = folder / (name + ".json")
    design = folder / name
    save(source, {"kind": "response", "p": 2, "q": 2, "mixed_basis": basis})
    invoke("run", "operation_probes", "produce", source, design, "--operation", "x1*y1-x2*y2")
    cert = design / "certificate.json"
    invoke("check", "operation_probes", source, cert)
    answer = folder / (name + "-comparison.json")
    invoke("run", "operation_probes", "query", source, cert, "--left", "x1*y1",
           "--right", "x2*y2", "--output", answer)
    return load(answer)["permitted_response"]


def inspect(folder, name, laws, specimen, pins):
    source = folder / (name + "-source.json")
    query = folder / (name + "-query.json")
    cert = folder / (name + "-proof.json")
    save(source, {"coordinates": ["u", "v"], "laws": laws,
                  "readings": {"contrast": "u-v", "magnitude_squared": "(u-v)**2"}})
    save(query, {"point": [str(x) for x in specimen], "pins": pins, "challenge": "contrast"})
    invoke("run", "pinned_readings", "solve", source, query, cert, "--html", folder / (name + ".html"))
    invoke("check", "pinned_readings", source, cert, "--query", query)
    return load(cert)["verdict"]


def run(folder):
    folder.mkdir(parents=True)
    # Diagonal terms are free while off-diagonal mixed terms vanish in both families.
    basis = [[[1, 0], [0, 0]], [[0, 0], [0, 1]]]
    witness = compare_operations(folder, "independent", basis)
    if witness["equal"]:
        raise ValueError("The unrestricted diagonal responses should distinguish the operations.")
    # The response coefficients describe the constant, four linear terms, then our two basis matrices.
    u, v = map(Fraction, witness["response_coefficients"][5:])
    if u - v != Fraction(witness["observed_difference"]) or u == v:
        raise ValueError("The reported response does not realize the mixed difference.")
    tied = compare_operations(folder, "shared", [[[1, 0], [0, 1]]])
    if not tied["equal"]:
        raise ValueError("The shared mixed coefficient should make the two operations equal.")
    trials = [
        ("free-response", [], [u, v], [], "movable"),
        ("fixed-magnitude", [], [u, v], ["magnitude_squared"], "component"),
        ("shared-response", ["u-v"], [u, u], [], "forced"),
    ]
    for name, laws, point, pins, expected in trials:
        verdict = inspect(folder, name, laws, point, pins)
        if verdict != expected:
            raise ValueError(f"{name} produced {verdict}, expected {expected}")
        print(f"{name}  {verdict}")
    print(f"Separating response has diagonal mixed coefficients ({u}, {v}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("new_directory", type=Path)
    run(parser.parse_args().new_directory.resolve())
