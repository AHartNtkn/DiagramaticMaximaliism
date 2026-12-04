"""Draw the retained transfer rules before choosing marks or resource limits."""
import argparse
import json
from pathlib import Path
import subprocess

from produce import _unpack_design
import pl


def render(compiled):
    engine, design = _unpack_design(compiled)
    lines = [
        "graph motion {",
        'graph [rankdir=LR, bgcolor="white", pad=0.25, nodesep=0.4, ranksep=0.8];',
        'node [shape=box, style=rounded, fontname="sans-serif"];',
        'edge [fontname="sans-serif", fontsize=10, color="#42677b"];',
    ]
    quote = lambda text: json.dumps(str(text), ensure_ascii=False)

    def node(key, label, detail=None):
        tooltip = f", tooltip={quote(detail)}" if detail else ""
        lines.append(f"{quote(key)} [label={quote(label)}{tooltip}];")

    def edge(a, b, label):
        lines.append(f"{quote(a)} -- {quote(b)} [label={quote(label)}];")

    def draw_arm(local, prefix, marks, layout=None):
        alpha, beta = map(pl.num, local["scales"])
        inner, outer = map(pl.num, local["radii"])
        hubs = {1: prefix + "+", -1: prefix + "-"}
        for sign, name in hubs.items():
            site = f"Layout ({', '.join(layout)})\n" if layout is not None else ""
            node(name, f"{site}Tool at (1, 0)\nelbow {'above' if sign == 1 else 'below'} axis")
        for name, mark in local["marks"].items():
            edge(marks[name], hubs[mark["branch"]], f"s ≥ {mark['reading'][0]},  t ≥ 0")
        gate = (f"s ≥ {pl.enc(alpha*(1-inner))}\nor (1 + s/({alpha}))² + (t/({beta}))² ≥ "
                f"{pl.enc(outer**2)}\n(s, t ≥ 0)")
        edge(hubs[1], hubs[-1], gate)

    if engine == "arm":
        keys = {}
        for i, (name, mark) in enumerate(design["marks"].items()):
            keys[name] = f"m{i}"
            node(keys[name], f"{name}\nreadings ({', '.join(mark['reading'])})")
        draw_arm(design, "hub", keys)
    else:
        graph = design if engine == "pl" else design["pl"]
        public = graph["marks"] if engine == "pl" else design["marks"]
        names = {}
        for name, index in public.items():
            names.setdefault(index, []).append(name)
        for i, vertex in enumerate(graph["vertices"]):
            title = ", ".join(names.get(i, [])) or f"Setting {i}"
            node(f"v{i}", f"{title}\nreadings ({', '.join(vertex[-2:])})",
                 f"Source coordinates ({', '.join(vertex[:-2])})")
        for item in graph["edges"]:
            u, v = item["ends"]
            ends = [graph["vertices"][i] for i in (u, v)]
            bound = []
            for j in (-2, -1):
                a, b = (pl.num(p[j]) for p in ends)
                bound.append(pl.enc(b if pl.lt(a, b) else a))
            edge(f"v{u}", f"v{v}", f"s ≥ {bound[0]},  t ≥ {bound[1]}")
        for patch in design.get("arms", []):
            keys = {name: f"v{v}" for name, v in patch["ports"].items()}
            draw_arm(patch["design"], f"arm{patch['clause']}", keys, patch["layout"])
    lines.append("}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    parser.add_argument("output", type=Path, help="SVG drawing or Graphviz DOT source")
    args = parser.parse_args()
    dot = render(json.loads(args.design.read_text()))
    if args.output.suffix.lower() == ".dot":
        args.output.write_text(dot + "\n")
    elif args.output.suffix.lower() == ".svg":
        subprocess.run(["dot", "-Tsvg", "-o", str(args.output)], input=dot, text=True, check=True)
    else:
        parser.error("use .svg or .dot for the output")


if __name__ == "__main__":
    main()
