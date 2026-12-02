#!/usr/bin/env python3
"""Produce and independently check every supplied probe certificate."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def generate(destination):
    directory = Path(__file__).resolve().parent
    destination.mkdir(exist_ok=True, parents=True)
    probes = sorted((directory / "probes").glob("*.json"))
    claims = comparisons = 0
    for source in probes:
        output = destination / source.name
        subprocess.run([sys.executable, str(directory / "engine.py"),
                        str(source), "-o", str(output)], check=True)
        subprocess.run([sys.executable, "-I", str(directory / "checker.py"),
                        str(source), str(output)], check=True)
        specification = json.loads(source.read_text(encoding="utf-8"))
        claims += len(specification["claims"])
        comparisons += len(specification.get("comparisons", []))
        print(source.name + ": certificate accepted", flush=True)
    print(str(len(probes)) + " probes, " + str(claims) + " claims, "
          + str(comparisons) + " comparison; all certificates accepted.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Keep generated certificates in this directory")
    args = parser.parse_args()
    if args.out is None:
        with TemporaryDirectory() as scratch:
            generate(Path(scratch))
    else:
        generate(args.out)
