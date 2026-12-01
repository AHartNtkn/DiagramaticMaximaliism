#!/usr/bin/env python3
"""Compile exact certificate data and the offline SVG explorer; stdlib only."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


def browser_scalars(value):
    """JSON.parse must not round integers before the BigInt rational parser sees them."""
    if type(value) is int and abs(value) > 2**53-1:
        return str(value)
    if type(value) is list:
        return [browser_scalars(x) for x in value]
    if type(value) is dict:
        return {k: browser_scalars(v) for k, v in value.items()}
    return value


def compile_explorer(pairs, output, source_directory=None):
    source = Path(source_directory or Path(__file__).resolve().parent)
    data = {"roots": [], "invariants": []}
    seen_roots, seen_groups = set(), set()
    for spec_file, cert_file in pairs:
        verification = subprocess.run(
            [sys.executable, "-I", "-O", str(source / "checker.py"),
             str(Path(spec_file).resolve()), str(Path(cert_file).resolve())],
            capture_output=True, text=True)
        if verification.returncode:
            raise ValueError("Explorer input/certificate check failed: " + verification.stdout.strip())
        spec = json.loads(Path(spec_file).read_text())
        cert = json.loads(Path(cert_file).read_text())
        for root in cert["roots"]:
            if root["id"] in seen_roots:
                raise ValueError("Duplicate root display identifier")
            seen_roots.add(root["id"])
            data["roots"].append(root)
        sources = {row["id"]: row for row in spec["invariants"]}
        for inv in cert["invariants"]:
            if inv["id"] in seen_groups:
                raise ValueError("Duplicate quotient display identifier")
            seen_groups.add(inv["id"])
            data["invariants"].append(dict(inv, input=sources[inv["id"]]))
    encoded = json.dumps(browser_scalars(data), sort_keys=True, separators=(",", ":"), ensure_ascii=True).replace("</", "<\\/")
    template = (source / "explorer_template.html").read_text()
    code = (source / "explorer.js").read_text()
    if "</script" in code.lower():
        raise ValueError("JavaScript must not terminate its embedding script")
    text = template.replace("@@Q85_CODE@@", code).replace("@@Q85_DATA@@", encoded)
    Path(output).write_text(text)
    return {"roots": len(data["roots"]), "quotients": len(data["invariants"]), "bytes": len(text.encode())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument("inputs", nargs="+", help="Alternating specification and certificate paths")
    args = parser.parse_args()
    if len(args.inputs) % 2:
        parser.error("Supply specification/certificate pairs")
    pairs = list(zip(args.inputs[::2], args.inputs[1::2]))
    print(json.dumps(compile_explorer(pairs, args.output), sort_keys=True))


if __name__ == "__main__":
    main()
