#!/usr/bin/env python3
"""
Build script for Diagrammatic_Maximalism_Guide.pdf.
Generates all 14 vector SVG figures and compiles the Typst monograph.
"""

from __future__ import annotations
import subprocess
import sys
from pathlib import Path
import typst

GUIDE_DIR = Path(__file__).resolve().parent
FIG_SCRIPT = GUIDE_DIR / "figures" / "generate_figures.py"
MAIN_TYP = GUIDE_DIR / "src" / "main.typ"
OUT_PDF = GUIDE_DIR / "Diagrammatic_Maximalism_Guide.pdf"


def main() -> None:
    print("1/2  Generating vector SVG figures...")
    subprocess.run([sys.executable, str(FIG_SCRIPT)], check=True)

    print("2/2  Compiling Typst guide to PDF...")
    pdf_bytes, warnings = typst.compile_with_warnings(
        str(MAIN_TYP),
        root=str(GUIDE_DIR),
    )
    if warnings:
        print(f"Typst warnings ({len(warnings)}):")
        for w in warnings:
            print("  -", w)
    OUT_PDF.write_bytes(pdf_bytes)
    print(f"Done! Wrote {OUT_PDF} ({len(pdf_bytes):,} bytes)")


if __name__ == "__main__":
    main()
