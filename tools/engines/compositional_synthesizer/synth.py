#!/usr/bin/env python3
"""Run the unforked Q59 synthesis pipeline on any schema-valid input."""
import argparse
import json
from pathlib import Path
from engine import write_result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--disable", action="append", default=[])
    args = parser.parse_args()
    bundle = write_result(json.loads(Path(args.input).read_text()), args.output, args.disable)
    print(json.dumps({"legacy_scenes": len(bundle["legacy"]["scenes"]), "composed_scenes": len(bundle["scenes"]),
                      "qualifying_composed": sum(s["ledger"]["qualifies"] for s in bundle["scenes"])}))


if __name__ == "__main__":
    main()
