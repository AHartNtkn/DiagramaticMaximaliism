"""Compile lattice models, optional model maps and source-level term readings."""

import argparse
import json
from pathlib import Path

from lattice import compile_lattice, compile_map, evaluate, transport
from render import render_map_svg, render_svg


def read_expression(model, query, indices):
    bindings = {}
    for name, index in indices.items():
        if type(index) is not int or not 0 <= index < len(model["codes"]):
            raise ValueError(f"Variable {name!r} needs a model element index")
        bindings[name] = model["codes"][index]
    value = evaluate(model, query["term"], bindings)
    return {"element": model["codes"].index(value), "mask": value}


def build(spec):
    domain = compile_lattice(spec["domain"] if "domain" in spec else spec)
    result = {"domain": domain}
    if "domain" in spec:
        codomain = compile_lattice(spec["codomain"])
        arrow = compile_map(domain, codomain, spec["function"])
        result.update(codomain=codomain, arrow=arrow)
    elif "codomain" in spec or "function" in spec:
        raise ValueError("A map requires domain, codomain and function")

    if "read" in spec:
        query = spec["read"]
        bindings = query["valuation"]
        first = read_expression(domain, query, bindings)
        result["reading"] = {"domain": first}
        if "arrow" in result:
            moved = {name: arrow["function"][index] for name, index in bindings.items()}
            second = read_expression(codomain, query, moved)
            if second["mask"] != transport(domain, codomain, arrow, first["mask"]):
                raise ValueError("Term evaluation failed to commute with the supplied map")
            result["reading"]["codomain"] = second
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    paths = [p.resolve() for p in (args.source, args.output, args.svg) if p is not None]
    if len(set(paths)) != len(paths):
        parser.error("Choose distinct source, output and SVG paths")
    cert = build(json.loads(args.source.read_text()))
    if args.svg:
        if "arrow" in cert:
            scene = render_map_svg(cert["domain"], cert["codomain"], cert["arrow"], cert.get("reading"))
        else:
            mask = cert["reading"]["domain"]["mask"] if "reading" in cert else None
            scene = render_svg(cert["domain"], mask)
        args.svg.write_text(scene)
    args.output.write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
