"""Compile a sparse equation source and replay bound commitments."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from flow import Refusal, UnsupportedEquations, Workspace, derived_schema, from_sparse_equations


SIDES = {"raise_min": "lower", "lower_max": "upper"}


def compile_source(source):
    balances, quantities = source["balances"], source["quantities"]
    if not isinstance(balances, dict) or not isinstance(quantities, dict):
        raise ValueError("balances and quantities must be objects")
    rows, names = tuple(balances), tuple(quantities)
    if any(not isinstance(name, str) or not name for name in (*rows, *names)):
        raise ValueError("Use nonempty names for rows and quantities")
    index = {name: i for i, name in enumerate(rows)}
    columns, lower, upper = [], [], []
    for quantity in quantities.values():
        terms = quantity["terms"]
        lo, hi = quantity["bounds"]
        if type(lo) is not int or type(hi) is not int or lo > hi:
            raise ValueError("Supply an ordered pair of integer bounds")
        if not isinstance(terms, dict) or not all(k in index and type(v) is int for k, v in terms.items()):
            raise ValueError("Terms must specify integer coefficients on named rows")
        columns.append(tuple((index[k], v) for k, v in terms.items() if v))
        lower.append(lo)
        upper.append(hi)
    return from_sparse_equations(tuple(columns), tuple(balances.values()), tuple(lower), tuple(upper), rows, names)


def snapshot(work):
    state = work.state
    return {"lower": list(state.lower), "upper": list(state.upper), "witness": list(state.witness),
            "raise_min": list(work.menu.lower), "lower_max": list(work.menu.upper),
            "assertions": [asdict(record) for record in work.assertions],
            "finished": state.lower == state.upper}


def read_action(action, names):
    if not isinstance(action, dict) or len(action) != 1:
        raise ValueError("Each action needs one operation")
    op, target = next(iter(action.items()))
    if op == "retract" and type(target) is int:
        return op, target
    if op in SIDES and target in names:
        return op, names.index(target)
    raise ValueError("Unknown action or target")


def certificate(refusal):
    record = asdict(refusal)
    return {k: list(v) if isinstance(v, tuple) else v for k, v in record.items()}


def build(source):
    compiled = compile_source(source)
    if isinstance(compiled, UnsupportedEquations):
        return {"status": "unsupported", "reason": compiled.reason}
    net = compiled.network
    report = {"row_signs": list(compiled.row_signs), "schema": derived_schema(net)}
    work = Workspace.open(net)
    if isinstance(work, Refusal):
        return dict(report, status="infeasible", certificate=certificate(work))
    names = tuple(e.name for e in net.edges)
    report.update(status="ready", frames=[snapshot(work)], events=[])
    for action in source.get("actions", []):
        op, target = read_action(action, names)
        if op == "retract":
            work.delete(target)
            event = {"status": "retracted", "id": target}
        else:
            result = work.commit(target, SIDES[op])
            if isinstance(result, Refusal):
                event = {"status": "refused", "certificate": certificate(result)}
            else:
                event = {"status": "accepted", "id": result.assertion.id}
        report["events"].append(event)
        report["frames"].append(snapshot(work))
    return report


def draw(report):
    if report["status"] != "ready":
        raise ValueError("A feasible workspace is required for a channel drawing")
    channels, frame = report["schema"]["channels"], report["frames"][-1]
    rows = report["schema"]["junctions"]
    spacing = max([108, *(9 * len(r["vertex"]) + 24 for r in rows)])
    positions = {r["vertex"]: 45 + i * spacing for i, r in enumerate(rows)}
    info_x = 58 + max(positions.values(), default=45)
    name_width = max([122, *(9 * len(c["edge"]) + 25 for c in channels)])
    width, height = info_x + name_width + 284, 76 + 53 * len(channels)
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=str(width),
                      height=str(height), viewBox=f"0 0 {width} {height}")
    ET.SubElement(root, "title").text = "Directed channels, remaining intervals and permitted moves"
    ET.SubElement(root, "rect", width="100%", height="100%", fill="white")
    def label(x, y, value, anchor="start"):
        ET.SubElement(root, "text", x=str(x), y=str(y), fill="#1b293a",
                      attrib={"font-family": "sans-serif", "font-size": "14",
                              "text-anchor": anchor}).text = str(value)
    for row in rows:
        x = positions[row["vertex"]]
        label(x, 21, row["vertex"], "middle")
        label(x, 42, f"b = {row['balance']}", "middle")
        ET.SubElement(root, "line", x1=str(x), x2=str(x), y1="48", y2=str(height-12),
                      stroke="#9da8ad", attrib={"stroke-dasharray": "3,4"})
    label(info_x, 32, "Channel")
    label(info_x + name_width, 32, "Interval and available commitments")
    for i, channel in enumerate(channels):
        y = 75 + 53 * i
        left, right = positions[channel["minus_port"]], positions[channel["plus_port"]]
        delta = 1 if left < right else -1
        ET.SubElement(root, "line", x1=str(left), y1=str(y), x2=str(right), y2=str(y),
                      stroke="#126462", attrib={"stroke-width": "2"})
        ET.SubElement(root, "circle", cx=str(left), cy=str(y), r="4", fill="#126462")
        arrow = f"{right},{y} {right - 11 * delta},{y-5} {right - 11 * delta},{y+5}"
        ET.SubElement(root, "polygon", points=arrow, fill="#126462")
        label(info_x, y+4, channel["edge"])
        moves = [op for op, name in (("raise min", "raise_min"), ("lower max", "lower_max"))
                 if frame[name][i]]
        interval = f"[{frame['lower'][i]}, {frame['upper'][i]}]"
        label(info_x + name_width, y+4, interval + "   " + (", ".join(moves) or "fixed"))
    return ET.tostring(root, encoding="unicode")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    paths = [args.source, args.output] + ([args.svg] if args.svg else [])
    if len({p.resolve() for p in paths}) != len(paths):
        parser.error("Choose distinct source and output paths")
    report = build(json.loads(args.source.read_text()))
    if args.svg and report["status"] == "ready":
        args.svg.write_text(draw(report))
    elif args.svg:
        parser.error(f"No feasible diagram to render ({report['status']}); omit --svg to save its explanation")
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "events": len(report.get("events", []))}))


if __name__ == "__main__":
    main()
