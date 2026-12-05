"""Draw a typed proof record or a sequence of composable records in Graphviz."""
import argparse
import json
from pathlib import Path

from geometry import Compiler


def draw(source):
    compiler = Compiler(source["presentation"])
    records = iter(source["proofs"])
    first = next(records, None)
    if first is None:
        raise ValueError("Supply at least one proof.")
    figure = compiler.depict(first)
    for record in records:
        figure = compiler.compose(figure, compiler.depict(record))
    compiler.verify(figure)

    # Numbered edges retain argument positions even if two inputs reference the same node.
    lines = ["digraph Proof {", "rankdir=LR;"]
    for i, name in enumerate(figure.inputs):
        label = json.dumps(f"input {i + 1}: {name}", ensure_ascii=False)
        lines.append(f"v{i} [shape=oval,label={label}];")
    for node, (symbol, args) in enumerate(figure.operations, start=len(figure.inputs)):
        label = json.dumps(symbol, ensure_ascii=False)
        lines.append(f"v{node} [shape=box,label={label}];")
        for index, ref in enumerate(args, 1):
            lines.append(f'v{ref} -> v{node} [label="{index}"];')
    for i, ref in enumerate(figure.outputs, 1):
        lines.append(f'out{i} [shape=oval,label="return {i}"];')
        lines.append(f"v{ref} -> out{i};")
    return "\n".join(lines + ["}"]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        print(draw(json.loads(args.source.read_text())), end="")
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        parser.exit(1, f"{exc}\n")
