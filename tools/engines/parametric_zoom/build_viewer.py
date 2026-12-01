#!/usr/bin/env python3
"""Build the self-contained Q68 viewer after isolated certificate validation."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def browser_preflight(bundle: dict) -> None:
    """The analytic checker is unbounded; this browser payload is bounded."""
    maximum = 2**53 - 1

    def safe(value: int, where: str) -> int:
        if abs(value) > maximum:
            raise ValueError("Browser exact-integer range exceeded at " + where)
        return value

    def visit(value, where: str) -> None:
        if isinstance(value, int) and not isinstance(value, bool):
            safe(value, where)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                visit(child, f"{where}[{index}]")
        elif isinstance(value, dict):
            for key, child in value.items():
                visit(child, where + "." + key)

    visit(bundle, "bundle")
    for record in bundle["schematics"]:
        if not 1 <= record["n0"] <= 12:
            raise ValueError("Browser preview requires n0 in 1..12: " + record["id"])
        for n in range(record["n0"], 14):
            values = {}
            for name, (a, b) in record["parameters"].items():
                product = safe(a * n, f"{record['id']}.{name}: slope*n, n={n}")
                values[name] = safe(product + b, f"{record['id']}.{name}: affine value, n={n}")
            if record["kind"] == "rect_shell":
                safe(values["width"] * values["height"], f"{record['id']}: rectangle area, n={n}")
            if record["kind"] == "path_swaps" and n <= 12:
                if values["east"] + values["north"] > 4096:
                    raise ValueError("Browser word length limit is 4096: " + record["id"])


def build(bundle_path: Path, output_path: Path) -> dict:
    root = Path(__file__).resolve().parent
    bundle_path = bundle_path.resolve()
    checked = subprocess.run(
        [sys.executable, "-I", str(root / "checker.py"), str(bundle_path)],
        text=True, capture_output=True, check=False,
    )
    if checked.returncode:
        raise ValueError("Isolated checker rejected the viewer bundle:\n" + checked.stdout + checked.stderr)
    raw = bundle_path.read_bytes()
    bundle = json.loads(raw)
    browser_preflight(bundle)
    payload = json.dumps(bundle, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    # JSON data cannot close its script element or introduce HTML attributes.
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    javascript = (root / "viewer.js").read_text(encoding="utf-8")
    if "</script" in javascript.lower():
        raise ValueError("viewer.js includes an HTML script terminator")
    html = (root / "viewer_shell.html").read_text(encoding="utf-8")
    replacements = {
        "@@BUNDLE_SHA256@@": hashlib.sha256(raw).hexdigest(),
        "@@BUNDLE_JSON@@": payload,
        "@@VIEWER_JS@@": javascript,
    }
    for marker in replacements:
        if html.count(marker) != 1:
            raise ValueError("The HTML shell must have exactly one " + marker)
    html = re.sub(r"@@(?:BUNDLE_SHA256|BUNDLE_JSON|VIEWER_JS)@@", lambda m: replacements[m.group(0)], html)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return {"output": str(output_path.resolve()), "bytes": len(html.encode("utf-8")),
            "bundle_sha256": hashlib.sha256(raw).hexdigest(),
            "schematics": len(bundle["schematics"]), "hierarchies": len(bundle["hierarchies"])}


def main() -> int:
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", nargs="?", type=Path, default=root / "certificates.json")
    parser.add_argument("--output", type=Path, default=root / "Q68-viewer.html")
    args = parser.parse_args()
    try:
        result = build(args.bundle, args.output)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
