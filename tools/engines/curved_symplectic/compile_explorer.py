#!/usr/bin/env python3
"""Compile checked Q84 certificate files into a standalone offline explorer."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("certificates", nargs="+", type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    root = Path(__file__).resolve().parent
    certificates = []
    for path in args.certificates:
        # Embed the exact snapshot recomputed by the verifier. Reopening the
        # supplied input after verification could read different file contents.
        with TemporaryDirectory(prefix='q84-compile-') as temporary:
            checked = Path(temporary)/'verified.json'
            admission = subprocess.run([sys.executable, '-I', str(root/'checker.py'), str(path.resolve()),
                                        '--states', str(checked)], capture_output=True, text=True)
            if admission.returncode:
                cli.error(f'{path} failed independent verification: {admission.stderr.strip()}')
            cert = json.loads(checked.read_text(encoding='utf-8'))
        certificates.append(cert)
    template = (root / "explorer-template.html").read_text(encoding="utf-8")
    program = (root / "explorer.js").read_text(encoding="utf-8")
    # Escape script-end tags even in untrusted free-text titles. Replace data last
    # so a title identical to a template marker cannot alter the linked program.
    payload = json.dumps(certificates, ensure_ascii=True, separators=(",", ":")).replace("<", r"\u003c")
    page = template.replace("__Q84_PROGRAM__", program).replace("__Q84_CERTIFICATES__", payload)
    args.out.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
