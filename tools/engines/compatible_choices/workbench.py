"""Choose compatible witnesses from native token rules or a triangulated plane field."""
import argparse
from html import escape
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import sympy as sp

import affine
import discrete
import surface


def frontend(source):
    if isinstance(source, dict):
        if "triangles" in source and "tokens" not in source:
            return surface
        if "tokens" in source and "triangles" not in source:
            return discrete
    raise ValueError("Supply token relations or surface triangles with normal vectors.")


def verify(source, packet):
    compiled = packet["compiled"]
    cert = packet["linear_certificate"]
    module = frontend(source)
    if module is discrete:
        return discrete.check_decision(source, compiled, cert)
    repair = packet.get("repair")
    if cert["verdict"] == "NO" and repair is None:
        raise ValueError("A surface obstruction needs its punctured construction.")
    return surface.check_decision(source, compiled, cert, repair)


def construct(source):
    module = frontend(source)
    compiled = module.compile_source(source)
    matrix, rhs, count = compiled["matrix"], compiled["rhs"], compiled["nvars"]
    cert = affine.solve_integer(matrix, rhs, count)
    packet = {"compiled": compiled, "linear_certificate": cert}
    if module is surface and cert["verdict"] == "NO":
        # Each sealed region with a nonzero total needs a puncture. Choose
        # one face there, then solve all other face equations together.
        removed = [r["faces"][0] for r in compiled["local_data"]["regions"]
                   if not r["free_boundary"] and r["sum"]]
        kept = [i for i in range(len(rhs)) if i not in removed]
        repaired = affine.solve_integer([matrix[i] for i in kept], [rhs[i] for i in kept], count)
        if repaired["verdict"] != "YES":
            raise ValueError("Releasing one face per obstructed region did not suffice.")
        packet["repair"] = {"removed": removed, "solution": repaired["solution"]}
    return packet


def read_surface(source, packet, face, barycentric, local=False):
    compiled = packet["compiled"]
    reader = surface.make_reader(source, compiled, packet["linear_certificate"], packet.get("repair"), verify=False)
    if not 0 <= face < len(reader.faces):
        raise ValueError("Select an existing face.")
    weights = [sp.Rational(x) for x in barycentric]
    if len(weights) != 3 or any(x < 0 for x in weights) or sum(weights) != 1:
        raise ValueError("Supply three nonnegative rational barycentric coordinates summing to one.")
    if local:
        fn, label = reader.local_arrow_expression, "local frame"
    elif packet["linear_certificate"]["verdict"] == "YES":
        fn, label = reader.arrow_expression, "global selection"
    else:
        fn, label = reader.repaired_arrow_expression, "punctured selection"
    expression = fn(face, weights)
    return {"face": face, "vertices": reader.faces[face], "weights": list(map(str, weights)),
            "construction": label, "exact_arrow": list(map(str, expression)),
            "arrow": [float(sp.N(x, 15)) for x in expression]}


def diagram(source, packet, answer):
    compiled = packet["compiled"]
    heading = escape(str(source.get("name", "Coherent selection")))
    conclusion = ("A compatible choice exists." if answer["verdict"] == "YES"
                  else "A compatible single choice is impossible under the stated laws.")
    out = ["<!doctype html><html lang=en><meta charset=utf-8><title>Compatible choices</title>",
           "<meta name=viewport content='width=device-width,initial-scale=1'>",
           "<style>body{max-width:62rem;margin:2rem auto;padding:0 1rem;font:17px/1.55 system-ui}"
           "table{border-collapse:collapse}td,th{padding:.42rem;border:1px solid #abb9c1;text-align:left}"
           "details{margin:.45rem 0}svg{background:#eef5f4}</style>",
           f"<h1>{heading}</h1><p>{conclusion}</p>"]
    if frontend(source) is discrete:
        if answer["verdict"] == "YES":
            choices = answer["all_native_witnesses"]["tuples"]
            out.append("<p>Tuples fixed by every permitted renaming: "
                       + escape(json.dumps(choices, ensure_ascii=False)) + ".</p>")
        else:
            plural = answer["plural_alternative"]["minimal_plural_rules"]
            out.append("<p>Smallest stable sets of witness tuples, each offered as a whole: "
                       + escape(json.dumps(plural, ensure_ascii=False)) + ".</p>")
        out.append("<h2>Follow a tuple under a renaming</h2>")
        tuples = [discrete.native_tuple(source, compiled, w) for w in compiled["witnesses"]]
        for i, comparison in enumerate(compiled["comparisons"]):
            renaming = discrete.native_comparison(source, compiled, i)
            out.append("<details><summary>"+escape(", ".join(f"{a} → {b}" for a,b in renaming.items()))+"</summary><table>"
                       "<tr><th>Original tuple</th><th>Renamed tuple</th></tr>")
            for j,k in enumerate(comparison["witness_images"]):
                out.append(f"<tr><td>{escape(str(tuples[j]))}</td><td>{escape(str(tuples[k]))}</td></tr>")
            out.append("</table></details>")
    else:
        out.append("<h2>Face extensions</h2><p>Each face has a signed winding. Turning a free shared edge "
                   "changes adjacent windings in opposite directions. An uncancelled winding obstructs filling the face.</p>")
        data = compiled["local_data"]
        decoded = answer.get("native_construction", answer.get("native_repair"))
        residual = decoded["residual"]
        out.append("<table><tr><th>Face vertices</th><th>Initial winding</th><th>After edge turns</th></tr>")
        for f, winding, after in zip(data["oriented_triangles"], data["cochain"], residual):
            out.append(f"<tr><td>{escape(str(f))}</td><td>{winding}</td><td>{after}</td></tr>")
        out.append("</table>")
        if answer["verdict"] == "NO":
            out.append(f"<p>The repaired rule omits the centers of faces {decoded['punctured_faces']}. "
                       "A chart local to each face supplies its own choice there.</p>")
        sampled = read_surface(source, packet, 0, ["1/2","1/3","1/6"])
        out.append("<h2>An original-coordinate arrow</h2><p>Face 0, in the displayed vertex order, at "
                   "barycentric coordinates (1/2, 1/3, 1/6). The three bars show its Cartesian components.</p>")
        out.append('<svg width="330" height="120" viewBox="0 0 330 120" role="img" aria-label="Components of the native arrow">')
        for i, v in enumerate(sampled["arrow"]):
            pos = 178 + min(0, 110*v)
            out.append(f'<text x="6" y="{28+35*i}">{"xyz"[i]} {v:.4f}</text>'
                       f'<rect x="{pos}" y="{13+35*i}" width="{abs(110*v)}" height="16" fill="#277268"/>')
        out.append('<path d="M178 4V110" stroke="#444"/></svg>')
    return "\n".join(out) + "</html>\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    for name in ("build", "check", "read"):
        s = sub.add_parser(name)
        s.add_argument("source", type=Path)
        s.add_argument("directory", type=Path)
        if name == "read":
            s.add_argument("--face", type=int, default=0)
            s.add_argument("--weights", nargs=3, default=["1/2","1/3","1/6"])
            s.add_argument("--local", action="store_true")
    args = p.parse_args()
    try:
        source = json.loads(args.source.read_text())
        destination = args.directory
        if args.command == "build":
            if destination.exists():
                raise ValueError("Choose a fresh output directory.")
            packet = construct(source)
            answer = verify(source, packet)
            page = diagram(source, packet, answer)
            destination.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=destination.parent) as temporary:
                result = Path(temporary) / "result"
                result.mkdir()
                (result / "selection.json").write_text(json.dumps(packet,indent=2)+"\n")
                (result / "diagram.html").write_text(page)
                result.rename(destination)
            print(answer["verdict"], destination / "diagram.html")
        else:
            packet = json.loads((destination / "selection.json").read_text())
            answer = verify(source, packet)
            if args.command == "read" and frontend(source) is surface:
                answer = read_surface(source, packet, args.face, args.weights, args.local)
            print(json.dumps(answer, indent=2))
    except (ValueError, OSError, TypeError, KeyError, IndexError) as exc:
        p.exit(2, f"Compatible choices: {exc}\n")


if __name__ == "__main__":
    main()
