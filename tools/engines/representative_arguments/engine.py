"""Generate and check a family argument and its reading on a native instance."""
import argparse
from fractions import Fraction
from html import escape
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import affine
import cone
from display import native_svg, observation_svg
import network
import panels
import sympy as sp


def load(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def source_kind(source):
    if isinstance(source, dict):
        if source.get("kind") == "network":
            return "network"
        if {"premise", "conclusion", "public"} == set(source):
            return "regular"
        if {"monomials", "box", "observations"} <= set(source):
            return "polynomial"
    raise ValueError("Supply a fixed network, a regular walk implication or a polynomial observation family.")


def certificate_for(source, kind, limit):
    if kind == "regular":
        return panels.Engine(source).produce(limit)
    if kind == "network":
        return network.produce(source, max_columns=limit)
    if limit is not None:
        raise ValueError("--limit bounds graph assembly states or fixed-walk tuples only.")
    return affine.design(source)[1]


def local_evaluation(source, compiled, cert, instance):
    point = instance["point"]
    params = affine.normalize_point(source, point)
    choice = cone.evaluate(cert, params)
    coeffs = [affine.rat(c) for c in instance["coefficients"]]
    if len(coeffs) != compiled["A"].rows:
        raise ValueError("Supply one coefficient per source monomial, in the same order.")
    observations = compiled["A"].T * sp.Matrix(coeffs)
    if any(v < 0 for v in observations):
        raise ValueError("The instance violates a declared nonnegative source observation.")
    if choice["status"] == "WITNESS":
        return affine.exact_readback(source, cert, point, coefficients=coeffs)
    value = affine.native_value(source, coeffs, point)
    return {"status": "COUNTEREXAMPLE" if value < 0 else "NO_POSITIVE_IDENTITY_AT_POINT",
            "point": list(map(affine.pair, point)), "value": affine.pair(value),
            "observations": list(map(affine.pair, observations))}


def verify(source, instance, cert, reading=None):
    """Check the proof against the native source; obtain or validate the chosen reading."""
    kind = source_kind(source)
    if kind == "polynomial":
        compiled = affine.compile_family(source)
        cone.check_certificate(compiled["A"], compiled["b"], compiled["parameters"],
                               compiled["generators"], cert)
        expected = local_evaluation(source, compiled, cert, instance)
        if reading is not None and expected != reading:
            raise ValueError("The weights, observations or native evaluation disagree.")
        return expected
    if kind == "regular":
        panels.check_certificate(source, cert)
        if cert["status"] == "VALID":
            graph = instance["graph"]
            match = instance["match"]
            if reading is None:
                reading = panels.readback(source, graph, match)
            panels.check_readback(source, graph, match, reading)
            return reading
    else:
        network.check_proof(source, cert)
        if cert["status"] == "VALID":
            selected = network.read_native(source, cert, instance)
            if reading is None:
                reading = selected
            network.check_native(source, instance, reading)
            if reading["walks"] != selected["walks"]:
                raise ValueError("Walks do not follow the certified premise edges through the supplied match.")
            return reading
    expected = {"status": cert["status"]}
    if reading is not None and reading != expected:
        raise ValueError("The reading reports a different family outcome.")
    return expected


def h(value):
    return escape(str(value), quote=True)


def fraction(value):
    return str(Fraction(*value))


def table(headings, rows):
    header = "".join(f"<th>{h(v)}</th>" for v in headings)
    cells = ["<tr>" + "".join(f"<td>{h(v)}</td>" for v in row) + "</tr>" for row in rows]
    return "<table><thead><tr>" + header + "</tr></thead><tbody>" + "".join(cells) + "</tbody></table>"


def figure(source, instance, cert, reading):
    kind = source_kind(source)
    status = cert["status"]
    if kind == "polynomial":
        point = ", ".join(map(fraction, reading["point"]))
        if reading["status"] == "NATIVE_READBACK":
            result = fraction(reading["value"])
            body = f"<p>At ({h(point)}), the selected observations give {h(result)}.</p>"
            terms = reading["terms"]
            body += table(["Observation", "Nonnegative weight", "Native value", "Contribution"],
                          [[t["name"], fraction(t["weight"]), fraction(t["native_value"]),
                            fraction(t["contribution"])] for t in terms])
            body += "<p>The contributions sum to the target. The coefficient identity holds for every polynomial in the given span wherever its weight conditions hold.</p>"
        else:
            body = f"<p>{h(reading['status'])} at ({h(point)}). Native value {h(fraction(reading['value']))}.</p>"
            body += table(["Nonnegative observations"], [[fraction(v)] for v in reading["observations"]])
        body += observation_svg(source, reading)
        title = "Which observations prove the value?"
    else:
        title = "Which walks work together?"
        if status == "FALSE":
            graph = cert["graph"] if kind == "regular" else cert["countermodel"]["graph"]
            body = "<p>This legal premise graph has no compatible conclusion witness.</p>"
        elif status == "UNKNOWN":
            body = f"<p>{h(cert['reason'])}.</p>"
            graph = None
        else:
            graph = instance["graph"]
            edge = {e["id"]: e for e in graph["edges"]}
            body = ""
            for i, walk in enumerate(reading["walks"], 1):
                if walk:
                    chain = h(edge[walk[0]]["src"])
                    for eid in walk:
                        e = edge[eid]
                        chain += f' <span class="edge">→ {h(e["label"])} [{h(eid)}] →</span> {h(e["dst"])}'
                else:
                    chain = "Empty walk at its assigned endpoint"
                body += f'<p class="walk"><b>Walk {i}</b> {chain}</p>'
            body += table(["Variable", "Native vertex"], sorted(reading["vertices"].items()))
        if graph is not None:
            body += native_svg(graph, reading.get("walks", []), reading.get("vertices", {}),
                               "Native vertex and edge records", "Highlighted arrows show returned walks.")
            body += table(["Native edge", "Source", "Label", "Destination"],
                          [[e["id"], e["src"], e["label"], e["dst"]] for e in graph["edges"]])
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>body{{font:1rem/1.6 system-ui,sans-serif;max-width:65rem;margin:2rem auto;padding:0 1rem;color:#182c40}}
table{{border-collapse:collapse;display:block;overflow:auto;margin:1rem 0}}td,th{{text-align:left;padding:.4rem .7rem;border-bottom:1px solid #beceda}}
svg{{max-width:100%;height:auto}}.walk{{padding:.7rem;border-left:3px solid #26736b}}.edge{{color:#15594f}}</style>
<h1>{title}</h1><p>Family result <strong>{h(status)}</strong></p>{body}
<p><a href="certificate.json">Assembly rule or support certificate</a> · <a href="reading.json">Native reading</a></p></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["draw", "check"])
    parser.add_argument("source", type=Path)
    parser.add_argument("instance", help="native instance JSON; use - for a graph counterexample or budget stop")
    parser.add_argument("output", type=Path)
    parser.add_argument("--limit", type=int, help="maximum assembly states or native edge tuples during construction")
    args = parser.parse_args()
    try:
        source = load(args.source)
        instance = None if args.instance == "-" else load(Path(args.instance))
        if args.limit is not None and (args.limit <= 0 or args.operation != "draw"):
            raise ValueError("--limit is a positive construction budget")
        if args.operation == "draw":
            if args.output.exists():
                raise ValueError("Choose a fresh output directory")
            cert = certificate_for(source, source_kind(source), args.limit)
            reading = verify(source, instance, cert)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=args.output.parent) as tmp:
                stage = Path(tmp) / "design"
                stage.mkdir()
                save(stage / "certificate.json", cert)
                save(stage / "reading.json", reading)
                (stage / "diagram.html").write_text(figure(source, instance, cert, reading), encoding="utf-8")
                stage.rename(args.output)
        else:
            cert = load(args.output / "certificate.json")
            verify(source, instance, cert, load(args.output / "reading.json"))
        print(f"{cert['status']} · {args.output}")
    except (ValueError, OSError, KeyError, TypeError, IndexError, AssertionError) as exc:
        print(f"Cannot {args.operation} this argument: {exc or 'input or evidence violates the mathematical contract'}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
