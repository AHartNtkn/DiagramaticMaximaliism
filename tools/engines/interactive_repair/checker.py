"""Usage: python checker.py INPUT.json REPORT.json"""
import argparse
import sys
from pathlib import Path

from finite_input import loads


def check(spec, report):
    if not isinstance(spec, dict):
        raise ValueError("input must be a JSON record")
    schema = spec.get("schema")
    if schema == "q103.finite/1":
        from finite_check import check as verify
    elif schema == "q103.affine/1":
        from affine_check import check as verify
    elif schema == "q103.pl/1":
        from pl_checker import check as verify
    else:
        raise ValueError(f"unknown input schema {schema!r}")
    return verify(spec, report)


def main():
    parser = argparse.ArgumentParser(description="Check the mathematical claims in a Q103 result")
    parser.add_argument("input", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        spec, report = (loads(path.read_text(encoding="utf-8")) for path in (args.input,args.report))
        if not check(spec, report):
            raise ValueError("report failed mathematical checks")
    except (OSError, ValueError) as exc:
        print(f"invalid: {exc}", file=sys.stderr)
        return 1
    print("verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
