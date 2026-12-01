#!/usr/bin/env python3
"""Replay certificate scalar/key mutations through isolated checker processes.

The fixed hand-derived audit fixture has 505 invalid mutations. For arbitrary
inputs, an accepted mutation requires review: it may be an alternative valid
witness. This runner does not import the compiler, checker, or any test helper.
"""
import argparse
import copy
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def get_at(document, path):
    for key in path:
        document = document[key]
    return document


def nodes(document, path=()):
    if type(document) is dict:
        yield "record", path, tuple(document)
        for key, value in document.items():
            yield from nodes(value, path + (key,))
    elif type(document) is list:
        for index, value in enumerate(document):
            yield from nodes(value, path + (index,))
    else:
        yield "scalar", path, document


def changed_scalar(value):
    if type(value) is bool:
        return not value
    if type(value) is int:
        return value + 1
    if value is None:
        return False
    try:
        return str(Fraction(value) + 1)
    except (ValueError, ZeroDivisionError):
        return value + "!"


def mutations(certificate):
    items = list(nodes(certificate))
    for kind, path, value in items:
        if kind == "scalar":
            mutated = copy.deepcopy(certificate)
            get_at(mutated, path[:-1])[path[-1]] = changed_scalar(value)
            yield "scalar", path, mutated
    for kind, path, value in items:
        if kind == "record":
            mutated = copy.deepcopy(certificate)
            get_at(mutated, path)["unknown_certificate_field"] = 0
            yield "unknown_field", path, mutated
            for key in value:
                mutated = copy.deepcopy(certificate)
                del get_at(mutated, path)[key]
                yield "missing_field", path + (key,), mutated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("--checker", type=Path, default=Path(__file__).with_name("checker.py"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    checker = args.checker.resolve()
    certificate = json.loads(args.certificate.read_text(encoding="utf-8"))

    def invoke(cert_path, directory):
        return subprocess.run([sys.executable, "-I", str(checker), str(source), str(cert_path)],
                              cwd=directory, capture_output=True, text=True, timeout=30)

    records = []
    counts = {"scalar": 0, "unknown_field": 0, "missing_field": 0, "attempted": 0,
              "rejected": 0, "accepted": 0}
    with tempfile.TemporaryDirectory(prefix="q87-audit-") as directory:
        baseline = invoke(args.certificate.resolve(), directory)
        if baseline.returncode != 0:
            print("baseline certificate failed: " + baseline.stderr, file=sys.stderr)
            return 2
        path = Path(directory) / "mutation.json"
        for kind, target, mutated in mutations(certificate):
            path.write_text(json.dumps(mutated, ensure_ascii=True), encoding="utf-8")
            result = invoke(path, directory)
            counts[kind] += 1
            counts["attempted"] += 1
            accepted = result.returncode == 0
            counts["accepted" if accepted else "rejected"] += 1
            records.append({"kind": kind, "path": list(target), "accepted": accepted,
                            "returncode": result.returncode, "diagnostic": result.stderr.strip()})
    report = {"schema": "q87.audit-mutations/1", "source": str(args.source),
              "certificate": str(args.certificate), "baseline_verified": True,
              "source_file_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
              "certificate_file_sha256": hashlib.sha256(args.certificate.read_bytes()).hexdigest(),
              "checker_sha256": hashlib.sha256(checker.read_bytes()).hexdigest(),
              "counts": counts, "mutations": records}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(args.out), "counts": counts}, sort_keys=True))
    return 1 if counts["accepted"] else 0


if __name__ == "__main__":
    sys.exit(main())
