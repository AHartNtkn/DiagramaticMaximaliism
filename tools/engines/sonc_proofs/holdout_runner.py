#!/usr/bin/env python3
"""Run one externally selected post-freeze raw inequality without changing source."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

import manifest_tool
from run_all import isolated_check, save
import synthesizer


def run(root, output=None):
    root = Path(root).resolve()
    if root != Path(__file__).resolve().parent:
        raise ValueError("holdout execution root must be the directory of the verified running source")
    before = manifest_tool.verify(root)
    holdout = root/"holdout"
    destination = Path(output) if output is not None else holdout
    selection = json.loads((holdout/"selection.json").read_text())
    if selection["freeze_manifest_sha256"] != before["manifest_sha256"]:
        raise ValueError("holdout selection is not bound to this frozen manifest")
    problem = json.loads((holdout/"input.json").read_text())
    if selection["input_sha256"] != manifest_tool.digest(holdout/"input.json"):
        raise ValueError("holdout bytes changed after selection")
    document = synthesizer.synthesize(problem)
    with tempfile.TemporaryDirectory(prefix="q70-holdout-check-") as td:
        temp = Path(td)
        checker = temp/"checker.py"
        shutil.copyfile(root/"checker.py",checker)
        checked = isolated_check(checker,document,problem,temp)
    save(destination/"certificate.json",document)
    save(destination/"checked.json",checked)
    save(destination/"geometry.json",synthesizer.geometry(problem))
    after = manifest_tool.verify(root)
    report = {"schema":"q70.holdout_result.v1","status":document["status"],"verified":checked["verified"],
              "freeze_manifest_sha256":before["manifest_sha256"],"input_sha256":selection["input_sha256"],
              "frozen_source_unchanged":before == after,"attempt":1}
    save(destination/"result.json",report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    print(json.dumps(run(parser.parse_args().root),sort_keys=True))


if __name__ == "__main__":
    main()
