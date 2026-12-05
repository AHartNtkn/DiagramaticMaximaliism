#!/usr/bin/env python3
"""The two complete constructions devised during the changed-donor invocation."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
CORNERS = ((1, 1), (-1, 1), (-1, -1), (1, -1))
READER = ["gt", ["dimension", ["common", "selected"]], 0]


def triangle_scene():
    return {
        "marks": [
            {
                "id": f"half_square_{i}",
                "owner": f"C{i}",
                "pieces": [{
                    "kind": "polygon",
                    "vertices": [list(CORNERS[j]) for j in range(4) if j != i],
                }],
            }
            for i in range(4)
        ],
        "reader": READER,
    }


def star_scene():
    return {
        "marks": [
            {
                "id": f"three_rays_{i}",
                "owner": f"C{i}",
                "pieces": [
                    {
                        "kind": "segment",
                        "from": list(CORNERS[(i + 1) % 4]),
                        "to": list(CORNERS[(i + 3) % 4]),
                    },
                    {
                        "kind": "segment",
                        "from": [0, 0],
                        "to": list(CORNERS[(i + 2) % 4]),
                    },
                ],
            }
            for i in range(4)
        ],
        "reader": READER,
    }


if __name__ == "__main__":
    for name, scene in (("proposal1.json", triangle_scene()), ("proposal2.json", star_scene())):
        path = OUT / name
        if path.exists():
            raise FileExistsError(f"Refusing to overwrite finished proposal: {path}")
        path.write_text(json.dumps(scene, indent=2) + "\n")
        print(path)
