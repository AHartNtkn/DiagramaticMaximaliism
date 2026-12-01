#!/usr/bin/env python3
"""Assemble the separately authored checker fragments without runtime imports."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PARTS = ("mll", "sharing", "rewrite", "main")


def assembled_text():
    text = '#!/usr/bin/env python3\n"""Q65 standalone checker. Python standard library only."""\n'
    text += "from __future__ import annotations\n\n"
    for name in PARTS:
        source = (ROOT / "checker_parts" / (name + ".py")).read_text(encoding="utf-8")
        lines = [line for line in source.splitlines() if not line.startswith("from __future__ import ")]
        text += "\n# ---- Independently implemented " + name + " checker ----\n"
        text += "\n".join(lines) + "\n"
    compile(text, "checker.py", "exec")
    return text


def build():
    (ROOT / "checker.py").write_text(assembled_text(), encoding="utf-8")
    print("built checker.py from independent verifier fragments")


if __name__ == "__main__":
    build()
