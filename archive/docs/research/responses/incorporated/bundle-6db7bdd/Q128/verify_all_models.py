#!/usr/bin/env python3
"""Independently verify every delivered compiled model against its native source."""
from __future__ import annotations

import json
from pathlib import Path
from verify_model import verify_model

ROOT = Path(__file__).resolve().parent


def main():
    records = []
    for path in sorted((ROOT / "models").glob("*.json")):
        source = ROOT / ("fresh" if path.stem.startswith("capped-paths-") else "controls") / path.name
        result = verify_model(json.loads(source.read_text()), json.loads(path.read_text()))
        records.append({"model": str(path.relative_to(ROOT)), "source": str(source.relative_to(ROOT)), **result})
    report = {"status": "passed", "models": records, "model_count": len(records)}
    (ROOT / "model-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
