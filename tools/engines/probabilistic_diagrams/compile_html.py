#!/usr/bin/env python3
"""Validate and compile a Q78 certificate into a self-contained offline page."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys


def compile_page(certificate: Path, output: Path) -> dict:
    base = Path(__file__).resolve().parent
    checked = subprocess.run(
        [sys.executable, "-I", str(base / "checker.py"), str(certificate.resolve())],
        capture_output=True,
        text=True,
        check=False,
    )
    if checked.returncode:
        raise ValueError("Isolated certificate verification failed: " + checked.stdout.strip() + " " + checked.stderr.strip())
    verdict = json.loads(checked.stdout)
    if verdict.get("ok") is not True:
        raise ValueError("The checker did not return an affirmative verdict")
    document = json.loads(certificate.read_text(encoding="utf-8"))
    encoded = json.dumps(document, ensure_ascii=False, separators=(",", ":"))
    # Prevent any source title/node id from terminating the JSON script element.
    encoded = encoded.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    script = (base / "workbench.js").read_text(encoding="utf-8")
    styles = (base / "workbench.css").read_text(encoding="utf-8")
    bootstrap = """
(function () {
  'use strict';
  const root = document.getElementById('q78-root');
  try {
    const certificate = JSON.parse(document.getElementById('q78-data').textContent);
    globalThis.Q78_WORKBENCH = Q78.mount(certificate, root);
  } catch (error) {
    root.setAttribute('class', 'boot-error');
    root.setAttribute('role', 'alert');
    root.textContent = 'The workbench could not initialize: ' + error.message;
  }
})();
"""
    html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="description" content="An offline exact-rational probability workbench for conditioning, transport, Markov dynamics and martingale stopping.">
<title>Q78 · Exact Probability Workbench</title>
<style>""" + styles + """</style>
</head>
<body>
<main id="q78-root" aria-label="Exact probability workbench"></main>
<noscript>This workbench requires JavaScript for its offline exact-rational state evaluation and interactive SVG diagrams.</noscript>
<script id="q78-data" type="application/json">""" + encoded + """</script>
<script>""" + script + """</script>
<script>""" + bootstrap + """</script>
</body>
</html>
"""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return {"ok": True, "output": str(output), "bytes": len(html.encode("utf-8")), "source_sha256": document["source_sha256"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = compile_page(args.certificate, args.output)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
