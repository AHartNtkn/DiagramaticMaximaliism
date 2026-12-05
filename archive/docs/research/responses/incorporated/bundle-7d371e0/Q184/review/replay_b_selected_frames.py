#!/usr/bin/env python3
"""Replay six historical B frames offline into review; never acquires cells."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "review" / "b-offline-replay"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    results = []
    for number in (1, 8, 9, 22, 24, 26):
        source = ROOT / "instrument-b" / "session" / "frames" / f"frame-{number:04d}"
        target = DEST / f"frame-{number:04d}"
        command = [sys.executable, str(ROOT / "instrument-b" / "instrument.py"),
                   "replay", str(source.with_suffix(".json")), "--out", str(target)]
        process = subprocess.run(command, capture_output=True, text=True, check=True)
        comparisons = {}
        for extension in (".svg", ".png"):
            original_hash, replay_hash = digest(source.with_suffix(extension)), digest(target.with_suffix(extension))
            if original_hash != replay_hash:
                raise AssertionError(f"Offline replay differs: {number}{extension}")
            comparisons[extension] = {"original_sha256": original_hash, "replayed_sha256": replay_hash, "byte_equal": True}
        results.append({"frame": number, "command": command, "stdout": process.stdout.strip(), "files": comparisons})
    report = {"status": "PASS", "frames_replayed": len(results), "native_evaluator_calls": 0,
              "historical_files_modified": False, "results": results}
    (ROOT / "review" / "b-offline-replay-results.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "frames": len(results), "svg_and_png_byte_identical": True, "native_evaluator_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
