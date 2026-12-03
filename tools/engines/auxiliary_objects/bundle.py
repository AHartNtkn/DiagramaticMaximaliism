"""Assemble one synthesis result, its deployed readers and an offline inspection."""
from pathlib import Path
import json
import sys

import check_readers
import choose
from display_json import read, write


def process(mode, source, directory):
    spec = read(source)
    building = mode == "build"
    if building:
        import synthesize
        core = synthesize.synthesize(spec)
    else:
        core = read(directory / "certificate.json")

    # The chooser independently verifies the structural catalogue and minima
    # before it constructs all deployments, including ties.
    expected = choose.choose([spec], [core])["decisions"][0]
    decisions = expected if building else read(directory / "decisions.json")
    if not building and json.dumps(expected, sort_keys=True) != json.dumps(decisions, sort_keys=True):
        raise ValueError("Reader alternatives and profile selections differ from the checked structural result")
    verified = {"verified": True, "structural": expected["structural_verification"],
                "readers": check_readers.verify(spec, decisions),
                "minimum_structural_records": core["minimum_records"]["value"],
                "minimum_structural_data_fields": core["minimum_data_cells"]["value"]}
    if building:
        from viewer import render
        write(directory / "certificate.json", core)
        write(directory / "decisions.json", decisions)
        write(directory / "verification.json", verified)
        (directory / "diagram.html").write_text(render(spec, core, decisions), encoding="utf-8")
    return verified


if __name__ == "__main__":
    try:
        print(json.dumps(process(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))))
    except (ValueError, KeyError, TypeError, IndexError, OSError, AssertionError) as exc:
        sys.exit(str(exc) or "Invalid subject or output")
