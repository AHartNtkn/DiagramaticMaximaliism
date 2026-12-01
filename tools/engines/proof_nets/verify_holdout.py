#!/usr/bin/env python3
"""Verify a post-freeze authorship receipt and replay the frozen Q65 pipeline."""
from datetime import datetime
import json
from pathlib import Path
import shutil

import freeze
import run_all

ROOT = Path(__file__).resolve().parent


def validate_receipt(root=ROOT):
    root = Path(root).resolve()
    manifest = freeze.verify(root)
    receipt_file, input_file = root / "holdout" / "receipt.json", root / "holdout" / "inputs.json"
    receipt = json.loads(receipt_file.read_text(encoding="utf-8"))
    required = {"schema", "author", "authored_utc", "manifest_sha256", "inputs_sha256", "read_material", "method"}
    if set(receipt) != required or receipt["schema"] != "q65-holdout-receipt-v1":
        raise ValueError("malformed holdout receipt")
    if receipt["method"] != "fresh-agent-after-freeze" or not isinstance(receipt["author"], str) or not receipt["author"]:
        raise ValueError("holdout requires a separate fresh author")
    if receipt["manifest_sha256"] != manifest["manifest_sha256"]:
        raise ValueError("holdout was authored against a different freeze")
    input_bytes = input_file.read_bytes()
    if receipt["inputs_sha256"] != freeze.digest(input_bytes):
        raise ValueError("holdout input differs from authored bytes")
    authored = datetime.fromisoformat(receipt["authored_utc"])
    if authored.tzinfo is None or authored < datetime.fromisoformat(manifest["created_utc"]):
        raise ValueError("holdout timestamp does not follow freeze")
    if receipt["read_material"] != ["SCHEMA.md", "HOLDOUT-PROTOCOL.md", "freeze-manifest.json"]:
        raise ValueError("undeclared holdout reading protocol")
    fresh = json.loads(input_bytes.decode("utf-8"))
    training = json.loads((root / "examples" / "inputs.json").read_text(encoding="utf-8"))
    if fresh.get("schema") != "q65-input-v1" or not isinstance(fresh.get("inputs"), list) or not fresh["inputs"]:
        raise ValueError("empty or malformed holdout input")
    if {e["kind"] for e in fresh["inputs"]} != {"mll", "sharing", "rewrite"}:
        raise ValueError("the Q65 holdout protocol requires all three worlds")
    old_names = {e["name"] for e in training["inputs"]}
    new_names = [e["name"] for e in fresh["inputs"]]
    if len(set(new_names)) != len(new_names) or old_names.intersection(new_names):
        raise ValueError("holdout names are not new and distinct")
    for item in fresh["inputs"]:
        if any(item["kind"] == old["kind"] and item["input"] == old["input"] for old in training["inputs"]):
            raise ValueError("holdout repeats a training input")
    return {"ok": True, "manifest": manifest, "receipt": receipt,
            "records": [{"name": e["name"], "kind": e["kind"]} for e in fresh["inputs"]],
            "boundary": "SHA-256 binds bytes; chronology and blindness also rely on the recorded author protocol, not a trusted external timestamp."}


def main():
    result = validate_receipt()
    verification = run_all.run([ROOT / "examples" / "inputs.json", ROOT / "holdout" / "inputs.json"],
                               ROOT / "reports" / "final", expected_hashes={
                                   str(ROOT / "holdout" / "inputs.json"): result["receipt"]["inputs_sha256"]})
    if validate_receipt() != result:
        raise ValueError("holdout receipt or inputs changed during replay")
    result["verification"] = verification
    result["freeze_after"] = freeze.verify(ROOT)
    output = ROOT / "holdout" / "report.json"
    run_all.write_json(output, result)
    shutil.copyfile(ROOT / "reports" / "final" / "inspector.html", ROOT / "inspector.html")
    print(json.dumps({"ok": True, "holdout_records": len(result["records"]),
                      "manifest_sha256": result["manifest"]["manifest_sha256"],
                      "verification": "reports/final/verification.json"}, sort_keys=True))


if __name__ == "__main__":
    main()
