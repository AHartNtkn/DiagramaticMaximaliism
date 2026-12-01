#!/usr/bin/env python3
"""Synthesize the exact Pareto frontier of the input's disclosed candidates."""
import argparse
import json
import pathlib
import sys
from analyzer import analyze


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f, object_pairs_hook=unique_keys)
        result = analyze(data)
        target = pathlib.Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    except (ValueError, TypeError, KeyError, OSError) as e:
        print("synthesis rejected: " + str(e), file=sys.stderr)
        return 1
    print(json.dumps({"system": result["system"], "candidates": len(result["candidates"]), "pareto": result["pareto"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
