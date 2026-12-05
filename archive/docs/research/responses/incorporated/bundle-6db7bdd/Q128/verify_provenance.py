#!/usr/bin/env python3
"""Verify pinned source bytes and the original discovery/reading chronology."""
from __future__ import annotations

from datetime import datetime
from hashlib import sha1, sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text())


def digest(name):
    return sha256((ROOT / name).read_bytes()).hexdigest()


def main():
    pinned = read("prior/provenance.json")
    for entry in pinned:
        data = (ROOT / "prior" / entry["path"]).read_bytes()
        assert len(data) == entry["bytes"]
        assert sha256(data).hexdigest() == entry["sha256"]
        assert sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == entry["git_blob_sha"]
    compiler = read("compiler-seal.json")
    assert digest("context_synthesis.py") == compiler["compiler_sha256"]
    assert digest("METHOD-FREEZE.md") == compiler["method_freeze_sha256"]
    selection = read("fresh/selection-commit.json")
    for name, expected in selection["files"].items():
        assert digest("fresh/" + name) == expected, name
    models = read("fresh/model-freeze.json")
    assert models["selection_commit_sha256"] == digest("fresh/selection-commit.json")
    for model in models["models"]:
        assert digest(model["path"]) == model["sha256"], model["path"]
        actual = read(model["path"])
        assert actual["model_id"] == model["model_id"]
        assert actual["compiler_sha256"] == compiler["compiler_sha256"]
    choices = read("late-query-commit.json")
    assert choices["model_freeze_sha256"] == digest("fresh/model-freeze.json")
    readings = read("late-readings-commit.json")
    assert readings["query_commit_sha256"] == digest("late-query-commit.json")
    assert readings["reading_sha256"] == digest("late-readings.json")
    audit = read("late-native-audit-start.json")
    stages = [compiler["sealed_utc"], selection["committed_utc"], models["committed_utc"],
              choices["committed_utc"], readings["committed_utc"], audit["started_utc"]]
    dates = list(map(datetime.fromisoformat, stages))
    assert all(a < b for a, b in zip(dates, dates[1:]))
    assert choices["fresh_native_source_or_spec_inspected"] is False
    assert readings["fresh_native_source_or_spec_inspected_before_this_first_reading_commit"] is False
    result = {"status": "passed", "pinned_git_blobs": len(pinned),
              "unchanged_native_selection_files": len(selection["files"]),
              "unchanged_fresh_models": len(models["models"]),
              "strictly_ordered_original_stages": stages,
              "compiler_unchanged": True, "original_query_and_reading_bytes_unchanged": True}
    (ROOT / "provenance-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
