#!/usr/bin/env python3
"""Optional PNG export; requires PyMuPDF. Core reproduction does not need it."""
from pathlib import Path
import fitz

root=Path(__file__).resolve().parent/"figures"
for source in sorted(root.glob("*.svg")):
    document=fitz.open(source)
    document[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(source.with_suffix(".png")))
    document.close()
    print(source.with_suffix(".png").name)
