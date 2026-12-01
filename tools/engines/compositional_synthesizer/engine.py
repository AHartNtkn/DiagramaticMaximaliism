"""Anonymous structural search, typed composition, geometry and exact readers."""
from collections import defaultdict
from itertools import product
from math import prod
from pathlib import Path
import importlib.util
import json
import sys

HERE = Path(__file__).resolve().parent
BASELINE_DIR = (HERE / "baseline") if (HERE / "baseline").exists() else (HERE.parent.parent / "substrate_synthesizer")
sys.path.insert(0, str(BASELINE_DIR))
from core import _Reader, _evaluate, _supported, _tasks
from geometry import measure as geometric_measure, render_svg
from evaluate import compare_quality, evaluate_tasks as old_tasks
_spec = importlib.util.spec_from_file_location("q55_synthesis", BASELINE_DIR / "synth.py")
OLD = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OLD)
from kernel import (decode_term, synthesize_terms, ledger, choice_term, regular_term,
                    category_laws, operation_laws, term_profile)
from expansion import compile_scene, check_faithfulness, complete_ledger, operators, PRIMITIVES
from selection import select

COMBINATORS = ("matching", "fix", "family", "transpose", "saturate", "conjugate",
               "quiver", "pullback", "mark_units", "erase_units", "choose", "functions",
               "closure", "reindex", "overlay") + PRIMITIVES


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def used_operators(term):
    result = {term["op"]}
    for child in term.get("children", []):
        result |= used_operators(child)
    if "child" in term:
        result |= used_operators(term["child"])
    return result


def table(operation, sizes):
    values = {tuple(r["args"]): r["value"] for r in operation["table"]}
    return [[values.get((a, b)) for b in range(sizes[operation["inputs"][1]])]
            for a in range(sizes[operation["inputs"][0]])]


def _unary(operation, sizes):
    if len(operation["inputs"]) != 1:
        return None
    values = {tuple(r["args"]): r["value"] for r in operation["table"]}
    n = sizes[operation["inputs"][0]]
    return [values[(a,)] for a in range(n)] if len(values) == n else None


def candidates(S, disabled=()):
    """Enumerate all productions in the disclosed finite search fragment.

    Primitive leaves are inferred from typed tables; each production either
    constructs a term with exact decoding or records a scoped failure. No law
    passing on the input is an absorption proof.
    """
    disabled = set(disabled)
    unknown = disabled - set(COMBINATORS)
    if unknown:
        raise ValueError("unknown ablation: " + str(sorted(unknown)))
    result, attempts = [], []
    operations, sizes = S["operations"], S["sizes"]
    for oi, op in enumerate(operations):
        if len(op["inputs"]) != 2:
            continue
        T = table(op, sizes)
        if any(x is None for row in T for x in row):
            continue
        terms = synthesize_terms(T, disabled)
        for term in terms:
            value = decode_term(term)
            if value["inputs"] != [sizes[s] for s in op["inputs"]] or value["output"] != sizes[op["output"]]:
                continue
            if value["table"] != T:
                raise ValueError("operation construction is not faithful")
            homogeneous = op["inputs"] == [op["output"]] * 2
            # Fixed points and conjugation compare elements of the same sort.
            if not homogeneous and used_operators(term) & {"fix", "conjugate"}:
                continue
            result.append({"term": term, "binding": {"mode": "operation", "symbol": oi}})
        attempts.append({"production": "operation_compositions", "symbol": oi,
                         "constructed": sum(r["binding"] == {"mode": "operation", "symbol": oi} for r in result)})
    unary = [(i, op, _unary(op, sizes)) for i, op in enumerate(operations) if len(op["inputs"]) == 1]
    for si, sourceop, source in unary:
        if source is None:
            continue
        mor, obj = sourceop["inputs"][0], sourceop["output"]
        for ti, targetop, target in unary:
            if target is None or targetop["inputs"] != [mor] or targetop["output"] != obj:
                continue
            for ci, comp in enumerate(operations):
                if comp["inputs"] != [mor, mor] or comp["output"] != mor:
                    continue
                T = table(comp, sizes)
                # This is a construction attempt, not a universal law rule.
                try:
                    bare = choice_term(source, target, T, vertices=sizes[obj])
                    if decode_term(bare)["vertices"] != sizes[obj]:
                        continue
                except ValueError:
                    continue
                unit_choices = [(ui, values) for ui, u, values in unary
                                if values is not None and u["inputs"] == [obj] and u["output"] == mor
                                and all(source[a] == target[a] == v for v, a in enumerate(values))]
                if not unit_choices:
                    unit_choices = [(None, None)]
                for ui, units in unit_choices:
                    binding = {"mode": "category", "objects": obj, "arrows": mor,
                               "source": si, "target": ti, "composition": ci, "identity": ui}
                    if len({si, ti, ci} | ({ui} if ui is not None else set())) < (3 if ui is None else 4):
                        continue
                    options = []
                    if not {"quiver", "pullback", "choose"} & disabled:
                        if ui is None:
                            options.append(bare)
                        elif "mark_units" not in disabled:
                            options.append(choice_term(source, target, T, units, vertices=sizes[obj]))
                            if "erase_units" not in disabled:
                                try:
                                    options.append(choice_term(source, target, T, units, True, vertices=sizes[obj]))
                                except ValueError:
                                    pass
                    if not {"functions", "closure", "reindex"} & disabled:
                        try:
                            term = regular_term(source, target, T, vertices=sizes[obj])
                            value = decode_term(term)
                            if ui is None or value["units"] == units:
                                options.append(term)
                        except ValueError:
                            pass
                    for term in options:
                        result.append({"term": term, "binding": binding})
                    attempts.append({"production": "category_compositions", "binding": binding,
                                     "constructed": len(options)})
    unique = {canonical(r): r for r in result}
    return [unique[k] for k in sorted(unique)], sorted(attempts, key=canonical)


def focus_for(S, binding):
    if binding["mode"] == "operation":
        oi = binding["symbol"]
        op = S["operations"][oi]
        return {"sorts": sorted(set(op["inputs"] + [op["output"]])), "operations": [oi], "relations": []}
    return {"sorts": sorted({binding["objects"], binding["arrows"]}),
            "operations": sorted({binding[k] for k in ("source", "target", "composition", "identity") if binding[k] is not None}),
            "relations": []}


def shape_term(term):
    """Unwrap opposite; geometry exposes the underlying map family."""
    opposite = False
    while term["op"] == "transpose":
        opposite = not opposite
        term = term["child"]
    return term, opposite


def build_geometry(term):
    value = decode_term(term)
    g = OLD.empty_geometry()
    if term["op"] == "transpose":
        return build_geometry(term["child"])
    if term["op"] == "overlay":
        shift = 0
        for i, child in enumerate(term["children"]):
            part = build_geometry(child)
            prefix = lambda key: ["projection", i, *key]
            for k in ("nodes", "cells"):
                g[k].extend({**p, "key": prefix(p["key"]), "y": p["y"] + shift} for p in part[k])
            g["edges"].extend({**e, "a": prefix(e["a"]), "b": prefix(e["b"])} for e in part["edges"])
            g["panes"].extend({"key": prefix(p["key"]), "nodes": [prefix(k) for k in p["nodes"]],
                               "cells": [prefix(k) for k in p["cells"]]} for p in part["panes"])
            shift += max((p["y"] for p in part["nodes"] + part["cells"]), default=0) + 100
        return g
    if value["type"] == "operation":
        inner, opposite = shape_term(term)
        inner_value = decode_term(inner)
        rows = inner_value["permutations"] if inner["op"] == "conjugate" else inner_value["table"]
        for a, row in enumerate(rows):
            nodes = [OLD.node(["match", a, stage, x], 70 + 220 * a + 100 * stage, 65 + 35 * x)
                     for stage in (0, 1) for x in range(len(row))]
            OLD.pane(g, ["match", a], nodes=nodes)
            g["edges"].extend(OLD.edge(["match", a, 0, x], ["match", a, 1, y], True) for x, y in enumerate(row))
        return g
    vertices, m = value["vertices"], len(value["source"])
    nodes = [OLD.node(["vertex", v], 100 + 200 * v, 60) for v in range(vertices)]
    nodes += [OLD.node(["arrow", a], 80 + 85 * a, 190) for a in range(m)]
    OLD.pane(g, ["quiver"], nodes=nodes)
    for a, (s, t) in enumerate(zip(value["source"], value["target"])):
        g["edges"] += [OLD.edge(["vertex", s], ["arrow", a], True),
                       OLD.edge(["arrow", a], ["vertex", t], True)]
    if value["units"] is not None:
        OLD.pane(g, ["units"], cells=[OLD.cell(["unit", v], 100 + 200 * v, 270, a)
                                    for v, a in enumerate(value["units"])])
    if "arrows" in value:
        for a, arrow in enumerate(value["arrows"]):
            s, t = arrow["source"], arrow["target"]
            nodes = [OLD.node(["function", a, stage, x], 60 + 190 * a + 80 * stage, 350 + 30 * x)
                     for stage, vertex in ((0, s), (1, t)) for x in range(value["sizes"][vertex])]
            OLD.pane(g, ["function", a], nodes=nodes)
            g["edges"].extend(OLD.edge(["function", a, 0, x], ["function", a, 1, y], True)
                              for x, y in enumerate(arrow["values"]))
    else:
        erased = term["child"]["op"] == "erase_units"
        nodes = []
        for a, row in enumerate(value["table"]):
            for b, out in enumerate(row):
                if out is None or (erased and (a == value["units"][value["source"][a]]
                                              or b == value["units"][value["target"][b]])):
                    continue
                nodes.append(OLD.node(["application", a, b], 70 + 85 * b, 360 + 65 * a))
                g["edges"].append(OLD.edge(["application", a, b], ["arrow", out], True))
        if nodes:
            OLD.pane(g, ["applications"], nodes=nodes)
    return g


def geometry_value(term, geometry):
    """Reconstruct the native finite interpretation ONLY from displayed ports."""
    if term["op"] == "transpose":
        value = geometry_value(term["child"], geometry)
        return {**value, "table": [list(row) for row in zip(*value["table"])]}
    if term["op"] == "overlay":
        values = []
        for i, child in enumerate(term["children"]):
            part = OLD.empty_geometry()
            for k in ("nodes", "cells"):
                part[k] = [{**p, "key": p["key"][2:]} for p in geometry[k] if p["key"][:2] == ["projection", i]]
            part["edges"] = [{**e, "a": e["a"][2:], "b": e["b"][2:]} for e in geometry["edges"]
                             if e["a"][:2] == ["projection", i]]
            values.append(geometry_value(child, part))
        if values[0]["table"] != values[1]["table"]:
            raise ValueError("geometric overlay projections disagree")
        return min(values, key=lambda v: v["cost"])
    nodes = {tuple(p["key"]) for p in geometry["nodes"]}
    cells = {tuple(p["key"]): p["value"] for p in geometry["cells"]}
    outgoing = defaultdict(list)
    incoming = defaultdict(list)
    for edge in geometry["edges"]:
        a, b = tuple(edge["a"]), tuple(edge["b"])
        outgoing[a].append(b)
        incoming[b].append(a)
    inner, opposite = shape_term(term)
    if inner["op"] in {"family", "conjugate"}:
        rows = []
        count = 1 + max(k[1] for k in nodes)
        degree = 1 + max(k[3] for k in nodes)
        for a in range(count):
            rows.append([outgoing[("match", a, 0, x)][0][3] for x in range(degree)])
        if inner["op"] == "conjugate":
            # Rebuild p q p^-1 extensionally from displayed matching edges.
            T = []
            for p in rows:
                inv = [p.index(x) for x in range(degree)]
                T.append([rows.index([p[q[inv[x]]] for x in range(degree)]) for q in rows])
            cost = 2 * degree * (count + 2)
        else:
            T, cost = rows, 2
        if opposite:
            T = [list(row) for row in zip(*T)]
        return {"type": "operation", "table": T, "cost": cost}
    m = 1 + max(k[1] for k in nodes if k[0] == "arrow")
    v = 1 + max(k[1] for k in nodes if k[0] == "vertex")
    source = [next(k[1] for k in incoming[("arrow", a)] if k[0] == "vertex") for a in range(m)]
    target = [next(k[1] for k in outgoing[("arrow", a)] if k[0] == "vertex") for a in range(m)]
    units = [cells[("unit", o)] for o in range(v)] if cells else None
    T = [[None] * m for _ in range(m)]
    if inner["op"] in {"closure", "reindex"}:
        maps = []
        for a in range(m):
            n = 1 + max(k[3] for k in nodes if k[:3] == ("function", a, 0))
            maps.append([outgoing[("function", a, 0, x)][0][3] for x in range(n)])
        for a, b in product(range(m), repeat=2):
            if target[a] == source[b]:
                values = [maps[b][x] for x in maps[a]]
                choices = [c for c in range(m) if source[c] == source[a] and target[c] == target[b] and maps[c] == values]
                if len(choices) != 1:
                    raise ValueError("displayed function composite is not uniquely identified")
                T[a][b] = choices[0]
    else:
        erased = inner["child"]["op"] == "erase_units"
        for a, b in product(range(m), repeat=2):
            if target[a] != source[b]:
                continue
            if erased and a == units[source[a]]:
                T[a][b] = b
            elif erased and b == units[target[b]]:
                T[a][b] = a
            else:
                T[a][b] = outgoing[("application", a, b)][0][1]
    return {"type": "category", "vertices": v, "source": source, "target": target,
            "units": units, "table": T,
            "cost": len(geometry["nodes"]) + len(geometry["cells"]) + len(geometry["edges"])}


class Reader(_Reader):
    def __init__(self, structure, scene):
        super().__init__(structure)
        self.binding = scene["binding"]
        self.focus = scene["focus"]
        self.value = geometry_value(scene["term"], scene["geometry"])

    def has_operation(self, symbol):
        return symbol in self.focus["operations"]

    def has_relation(self, symbol):
        return False

    def operation(self, symbol, args):
        b, v = self.binding, self.value
        if b["mode"] == "operation" or symbol == b["composition"]:
            return v["table"][args[0]][args[1]], v["cost"]
        if symbol == b["source"]:
            return v["source"][args[0]], 2
        if symbol == b["target"]:
            return v["target"][args[0]], 2
        if symbol == b["identity"]:
            return v["units"][args[0]], 1
        raise ValueError("unsupported operation")


def tasks_for(S, tasks, scene):
    reader = Reader(S, scene)
    result = []
    for i, task in enumerate(_tasks(tasks, S)):
        domains = [range(S["sizes"][v["sort"]]) if "sort" in v else
                   [[x for x in range(S["sizes"][v["subsets"]]) if mask & (1 << x)]
                    for mask in range(1 << S["sizes"][v["subsets"]])]
                   for v in task["variables"]]
        cases = prod(map(len, domains))
        if not _supported(task["expression"], reader):
            result.append({"task": i, "answers": None, "costs": None, "cases": cases,
                           "total": None, "worst": None, "unsupported": True})
            continue
        values = [_evaluate(task["expression"], {v["id"]: x for v, x in zip(task["variables"], assignment)}, reader)
                  for assignment in product(*domains)]
        answers, costs = [x[0] for x in values], [x[1] for x in values]
        result.append({"task": i, "answers": answers, "costs": costs, "cases": cases,
                       "total": sum(costs), "worst": max(costs, default=0), "unsupported": False})
    return result


def quality_for(S, tasks, scene):
    focus = scene["focus"]
    omitted = sum(prod(S["sizes"][s] for s in op["inputs"]) for oi, op in enumerate(S["operations"])
                  if oi not in focus["operations"])
    omitted += sum(prod(S["sizes"][s] for s in r["sorts"]) for ri, r in enumerate(S["relations"])
                   if ri not in focus["relations"])
    collapsed = sum(n * (n - 1) // 2 for s, n in enumerate(S["sizes"]) if s not in focus["sorts"])
    return {"scene": scene["id"], "qualifies": scene["ledger"]["qualifies"],
            "loss": {"collapsed_pairs": collapsed, "omitted_entries": omitted},
            **geometric_measure(scene["geometry"]), "forced_crossings": 0,
            "tasks": tasks_for(S, tasks, scene)}


def synthesize(raw, disabled=()):
    old = OLD.synthesize(raw)
    S, tasks = old["normalized"], old["tasks"]
    expansions = [compile_scene(scene) for scene in old["scenes"]]
    for expansion in expansions:
        check_faithfulness(S, expansion)
    active = [i for i, expansion in enumerate(expansions) if not operators(expansion) & set(disabled)]
    bank = json.loads((HERE / "counter_bank.json").read_text())
    expansion_ledgers = [complete_ledger(scene, bank) for scene in old["scenes"]]
    options, attempts = candidates(S, disabled)
    scenes = []
    for i, candidate in enumerate(options, len(old["scenes"])):
        binding, term = candidate["binding"], candidate["term"]
        homogeneous = binding["mode"] != "operation" or S["operations"][binding["symbol"]]["inputs"] == [S["operations"][binding["symbol"]]["output"]] * 2
        scenes.append({"id": i, **candidate, "focus": focus_for(S, binding),
                       "geometry": build_geometry(term), "ledger": ledger(term, homogeneous)})
    quality = [old["quality"][i] for i in active] + [quality_for(S, tasks, scene) for scene in scenes]
    raw_answers = old_tasks(S, tasks)
    for q in quality:
        for t, truth in zip(q["tasks"], raw_answers):
            if not t["unsupported"] and t["answers"] != truth["answers"]:
                raise ValueError("geometric task reader disagrees with input")
    result = {"version": "Q59-1", "legacy": old, "expansions": expansions,
            "expansion_ledgers": expansion_ledgers, "compatibility_active": active, "scenes": scenes,
            "search": {"disabled": sorted(set(disabled)), "productions": attempts,
                       "fragment": "matching families and endpoints; closure depth fixed by explicit productions"},
            "quality": quality, "comparisons": compare_quality(quality, len(tasks))}
    result["selection"] = select(result)
    return result


def write_result(raw, destination, disabled=()):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    bundle = synthesize(raw, disabled)
    (destination / "bundle.json").write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n")
    for scene in bundle["legacy"]["scenes"] + bundle["scenes"]:
        (destination / ("scene-%03d.svg" % scene["id"])).write_text(
            scene_svg(scene, bundle["legacy"]))
    return bundle


def scene_svg(scene, legacy):
    # Native port indices are anonymous. Passing legacy symbol bindings would
    # misread a composable-pair address as an old operation-cell address.
    if "term" in scene:
        import xml.etree.ElementTree as ET
        namespace = "http://www.w3.org/2000/svg"
        ET.register_namespace("", namespace)
        root = ET.fromstring(render_svg(scene, {}, {"operations": [], "relations": []}))
        # Display short anonymous indices; the complete native address stays in
        # each mark's tooltip and in the unchanged geometry metadata.
        nodes = {tuple(n["key"]): n for n in scene["geometry"]["nodes"]}
        panes = {":".join(map(str, p["key"])): p for p in scene["geometry"]["panes"]}
        for text in root.iter("{" + namespace + "}text"):
            title = text.find("{" + namespace + "}title")
            if title is not None:
                record = json.loads(title.text)
                key = tuple(record.get("key", []))
                if key in nodes:
                    n = nodes[key]
                    base = key[2:] if key[:1] == ("projection",) else key
                    if base[0] in {"match", "function"}:
                        title.tail = str(base[-1])
                        text.set("x", str(n["x"] - 12 if base[-2] == 0 else n["x"] + 12))
                        text.set("text-anchor", "end" if base[-2] == 0 else "start")
                    elif base[0] in {"vertex", "arrow"}:
                        title.tail = ("v" if base[0] == "vertex" else "e") + str(base[-1])
            label = title.tail if title is not None else text.text
            if label in panes:
                pane = panes[label]
                point_y = [nodes[tuple(k)]["y"] for k in pane["nodes"]]
                cell_y = [c["y"] for c in scene["geometry"]["cells"] if c["key"] in pane["cells"]]
                if point_y or cell_y:
                    text.set("y", str(min(point_y + cell_y) - (50 if cell_y and not point_y else 30)))
                label = label.replace("projection:", "P").replace(":match:", " · matching ")
                if title is None:
                    text.text = label
                else:
                    title.tail = label
        return ET.tostring(root, encoding="unicode")
    return render_svg(scene, legacy["maps"], legacy["normalized"])
