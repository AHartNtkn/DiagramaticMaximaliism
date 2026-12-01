#!/usr/bin/env python3
"""Build an offline inspector only after independent evidence validation."""
import argparse
import json
from pathlib import Path
import re
import tempfile
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def render(evidence, output):
    evidence, output = Path(evidence).resolve(), Path(output).resolve()
    contents = evidence.read_bytes()
    with tempfile.TemporaryDirectory(prefix="q65-render-") as directory:
        snapshot = Path(directory) / "evidence.json"
        snapshot.write_bytes(contents)
        checked = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(snapshot)],
                                 text=True, capture_output=True, check=True)
    if not json.loads(checked.stdout).get("ok"):
        raise ValueError("checker rejected evidence")
    document = json.loads(contents.decode("utf-8"))
    if "schema" not in document:
        document = {"schema": "q65-v1", "records": [dict(document, name=document.get("name", "record"))],
                    "comparisons": []}
    template = (ROOT / "inspector_template.html").read_text(encoding="utf-8")
    inserts = {"DATA": json.dumps(document, ensure_ascii=True, sort_keys=True).replace("<", "\\u003c")}
    for key in ("VIEWER", "INSPECTOR"):
        script = (ROOT / (key.lower() + ".js")).read_text(encoding="utf-8")
        # These fixed program texts are embedded byte-for-byte for source agreement.
        if re.search(r"</script", script, re.IGNORECASE):
            raise ValueError(f"{key} source cannot be embedded verbatim")
        inserts[key] = script
    html = re.sub(r"@@(DATA|VIEWER|INSPECTOR)@@", lambda match: inserts[match[1]], template)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return {"ok": True, "records": len(document["records"]), "bytes": output.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence")
    parser.add_argument("output", nargs="?", default="inspector.html")
    args = parser.parse_args()
    print(json.dumps(render(args.evidence, args.output)))


if __name__ == "__main__":
    main()
