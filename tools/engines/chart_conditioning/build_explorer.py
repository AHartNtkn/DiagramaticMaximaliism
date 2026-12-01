#!/usr/bin/env python3
"""Build a deterministic standalone explorer from exact instance/certificate pairs.

Usage: python3 build_explorer.py OUTPUT.html INSTANCE.json REPORT.json [...]
The producer and isolated checker establish certificate validity. This builder
checks the instance binding and embeds original canonical JSON for offline replay.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def browser_data(value):
    """Keep large JSON integers exact when parsed by an ordinary browser."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and abs(value) > 9007199254740991:
        return str(value)
    if isinstance(value, list):
        return [browser_data(x) for x in value]
    if isinstance(value, dict):
        return {k: browser_data(v) for k, v in value.items()}
    return value


def build(output, pairs):
    root = Path(__file__).resolve().parent
    systems = []
    ids = set()
    for instance_path, report_path in pairs:
        instance = json.loads(Path(instance_path).read_text(encoding="utf-8"))
        report = json.loads(Path(report_path).read_text(encoding="utf-8"))
        if instance.get("schema") != "q75.instance.v1" or report.get("schema") != "q75.certificate.v1":
            raise ValueError("unsupported instance or certificate schema")
        instance_json, report_json = canonical(instance), canonical(report)
        digest = hashlib.sha256(instance_json.encode("ascii")).hexdigest()
        if digest != report.get("instance_sha256") or instance["id"] != report.get("id"):
            raise ValueError("certificate is not bound to the supplied instance")
        if instance["id"] in ids:
            raise ValueError("duplicate instance id")
        ids.add(instance["id"])
        if not any(c.get("valid") and c["id"] == report.get("best") for c in report["candidates"]):
            raise ValueError("certificate has no admitted best chart")
        systems.append({"instance": browser_data(instance), "report": browser_data(report),
                        "instance_json": instance_json, "report_json": report_json})
    if not systems:
        raise ValueError("at least one instance/certificate pair is required")
    data = canonical({"schema": "q75.explorer.v1", "systems": systems}).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    engine = (root / "explorer.js").read_text(encoding="utf-8")
    if "</script" in engine.lower():
        raise ValueError("engine must not terminate its HTML script element")
    template = (root / "explorer_template.html").read_text(encoding="utf-8")
    if template.count("@@Q75_DATA@@") != 1 or template.count("@@Q75_ENGINE@@") != 1:
        raise ValueError("template requires exactly one data and engine insertion")
    result = template.replace("@@Q75_DATA@@", data).replace("@@Q75_ENGINE@@", engine)
    Path(output).write_text(result, encoding="utf-8", newline="\n")
    return len(systems)


def main():
    args = sys.argv[1:]
    if len(args) < 3 or len(args) % 2 != 1:
        raise SystemExit("usage: python3 build_explorer.py OUTPUT.html INSTANCE.json REPORT.json [...]")
    try:
        count = build(args[0], list(zip(args[1::2], args[2::2])))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"explorer build rejected: {exc}") from exc
    print(json.dumps({"status": "ok", "systems": count, "output": str(args[0])}, sort_keys=True))


if __name__ == "__main__":
    main()
