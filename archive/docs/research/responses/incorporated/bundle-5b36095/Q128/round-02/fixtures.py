#!/usr/bin/env python3
"""Write native-only finite-algebra fixtures for Q128-request-02.

The semantic constructions below document where the native tables come from.
They are not passed to the convention synthesizer.  Every emitted source has
exactly ``elements`` and ``operations``; each operation has exactly ``name``
and a flat row-major ``table`` of native element indices.

Chain: the native IDs A,B,C,D have ranks 2,0,3,1; f=max and g=min.
Boolean: IDs a..h denote subsets with private bit values 3,0,7,5,1,6,2,4;
f is union and g is intersection.  This private coding is deliberately absent
from the emitted source.  It only gives an unambiguous specification of the
finite native model against which the discovered convention can be checked.
Klein: e,u,v,w have native group values 0,1,2,3 and f is addition in C2 x C2.
M3: m is bottom, p/q/r are three incomparable atoms, and s is top; f is join
and g is meet.  The join-only experiment uses this same file with use=["f"].
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Callable


def transported_source(
    names: list[str], values: list[int], operations: list[tuple[str, Callable[[int, int], int]]]
) -> dict:
    if len(names) != len(values) or len(set(values)) != len(values):
        raise ValueError("Native names and distinct semantic values must have equal lengths")
    index = {value: i for i, value in enumerate(values)}
    return {
        "elements": list(names),
        "operations": [
            {
                "name": name,
                "table": [index[operation(left, right)] for left in values for right in values],
            }
            for name, operation in operations
        ],
    }


def m3_join(left: int, right: int) -> int:
    if left == 0:
        return right
    if right == 0 or left == right:
        return left
    return 4


def m3_meet(left: int, right: int) -> int:
    if left == 4:
        return right
    if right == 4 or left == right:
        return left
    return 0


def sources() -> dict[str, dict]:
    return {
        "chain4": transported_source(
            list("ABCD"), [2, 0, 3, 1], [("f", max), ("g", min)]
        ),
        "boolean3": transported_source(
            list("abcdefgh"),
            [3, 0, 7, 5, 1, 6, 2, 4],
            [("f", lambda x, y: x | y), ("g", lambda x, y: x & y)],
        ),
        "klein4": transported_source(
            ["e", "u", "v", "w"], [0, 1, 2, 3], [("f", lambda x, y: x ^ y)]
        ),
        "m3": transported_source(
            ["m", "p", "q", "r", "s"],
            list(range(5)),
            [("f", m3_join), ("g", m3_meet)],
        ),
    }


def write_sources(directory: Path) -> list[Path]:
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for name, source in sources().items():
        path = directory / f"{name}.json"
        path.write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
        written.append(path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    written = write_sources(args.out_dir)
    print(json.dumps({"written": [str(path) for path in written]}, indent=2))


if __name__ == "__main__":
    main()
