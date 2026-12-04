#!/usr/bin/env python3
"""Compile an explicit finite sorted structure into registered symmetry diagrams.

python3 build.py --input examples/linked-pairs.json --output built.json --html built.html

Input schema: {"sorts":[{"name":str,"elements":[str,...]}],
 "relations":[{"name":str,"argument_sorts":[str,...],"tuples":[[str,...],...]}],
 "partial":{element_id:element_id,...}}
The optional partial map is a placement query. Names select records, not geometry.
All algorithms are exact and finite; permutation and dual enumeration can be
exponential or factorial. The builder does not assume an efficient input class.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import geometry as v


def parse_source(data):
    if not isinstance(data, dict):
        raise ValueError("Input must be a JSON object")
    if not isinstance(data.get("sorts"), list) or not isinstance(data.get("relations"), list):
        raise ValueError("Input must supply sorts and relations arrays, including explicit empty arrays")
    sorts, relations = [], []
    sort_names, elements, relation_names = set(), set(), set()
    for entry in data["sorts"]:
        if not isinstance(entry, dict):
            raise ValueError("Each sort record must be an object")
        name, members = entry.get("name"), entry.get("elements")
        if not isinstance(name, str) or not isinstance(members, list):
            raise ValueError("Every sort needs a string name and an elements array")
        if name in sort_names or any(not isinstance(e, str) for e in members):
            raise ValueError("Sort names must be distinct and element IDs must be strings")
        if len(set(members)) != len(members) or elements.intersection(members):
            raise ValueError("Element IDs must be globally distinct")
        sorts.append((name, tuple(members)))
        sort_names.add(name)
        elements.update(members)
    domains = {name: set(members) for name, members in sorts}
    for entry in data["relations"]:
        if not isinstance(entry, dict):
            raise ValueError("Each relation record must be an object")
        name, arguments, tuples = entry.get("name"), entry.get("argument_sorts"), entry.get("tuples")
        if not isinstance(name, str) or name in relation_names:
            raise ValueError("Every relation needs a distinct string name")
        if not isinstance(arguments, list) or any(not isinstance(s, str) or s not in domains for s in arguments):
            raise ValueError("Every relation must declare an ordered list of existing argument sorts")
        if not isinstance(tuples, list):
            raise ValueError("Every relation needs an explicit tuples array")
        rows = set()
        for row in tuples:
            if not isinstance(row, list) or len(row) != len(arguments):
                raise ValueError(f"Relation {name!r} has a tuple of the wrong arity")
            if any(not isinstance(e, str) or e not in domains[s] for e, s in zip(row, arguments)):
                raise ValueError(f"Relation {name!r} has an ill-sorted tuple")
            rows.add(tuple(row))
        relations.append(v.Relation(name, tuple(arguments), frozenset(rows)))
        relation_names.add(name)
    source = v.Structure(tuple(sorts), tuple(relations))
    source.validate()
    partial = data.get("partial", {})
    if not isinstance(partial, dict) or any(not isinstance(k, str) or not isinstance(t, str)
                                          for k, t in partial.items()):
        raise ValueError("The optional partial placement must map string IDs to string IDs")
    if any(e not in elements or t not in elements for e,t in partial.items()):
        raise ValueError("Partial placements must select existing source element IDs")
    return source, partial


def source_json(source):
    return {"sorts": [{"name": s, "elements": list(es)} for s, es in source.sorts],
            "relations": [{"name": r.name, "argument_sorts": list(r.argument_sorts),
                           "tuples": [list(t) for t in sorted(r.tuples)]}
                          for r in source.relations]}


def metric_json(source):
    figure = v.incidence_metric(source)
    n = len(figure.names)
    records = []
    for i, (name, color) in enumerate(zip(figure.names, figure.colors)):
        record = {"index": i, "selector": name, "type": color[0], "color": list(color)}
        if color[0] == "element":
            record.update({"sort": color[1], "element": source.elements[i]})
        elif color[0] == "tuple":
            ti = int(name.rsplit(":",1)[1])
            relation = next(r for r in source.relations if r.name == color[1])
            record.update({"relation": color[1], "tuple_index": ti,
                           "true_tuple": list(sorted(relation.tuples)[ti])})
        else:
            ti, j = map(int,name.rsplit(":",2)[1:])
            relation = next(r for r in source.relations if r.name == color[1])
            row = sorted(relation.tuples)[ti]
            record.update({"relation": color[1], "tuple_index": ti,
                           "argument_position": j, "true_tuple": list(row),
                           "selected_element": row[j]})
        records.append(record)
    edges = [[i, j] for i in range(n) for j in range(i)
             if figure.squared[i][j] > 1]
    gram = [[str((figure.squared[i][-1]+figure.squared[j][-1]-figure.squared[i][j])/2)
             for j in range(max(0,n-1))] for i in range(max(0,n-1))]
    return {"kind": "typed_ordered_incidence_metric", "landmarks": records, "incidence_edges": edges,
            "squared_distances": [[str(x) for x in row] for row in figure.squared],
            "anchored_gram": gram, "affine_dimension": max(0,n-1),
            "distance_rule": "0 on the diagonal; 1+1/(2N) on incidence edges; 1 elsewhere",
            "match_rule": "One bijection preserving displayed colors and every exact squared distance",
            "selector_rule": "Selector text is movable identity, never an additional fixed color",
            "resource_counts": {"landmarks": n, "extra_landmarks": n-len(source.elements),
                                "orientation_badges": 0, "registration_references": 0,
                                "distance_ledger_entries": n*(n-1)//2}}


def panel_json(panel, original_elements, helper_roles, number):
    endpoints = []
    dimension = len(panel.roles)
    for axis, role in enumerate(panel.roles):
        for bit in (0,1):
            coordinates = [0]*dimension
            coordinates[axis] = 1 if bit == 0 else -1
            key = ({"kind": "original", "element": original_elements[role][bit]}
                   if role in original_elements else
                   {"kind": "helper", "role": role, "member": bit})
            selector = original_elements[role][bit] if role in original_elements else f"{role}:{bit}"
            endpoints.append({"role": role, "member": bit, "selector": selector,
                              "registration_key": key,
                              "coordinates": coordinates, "fixed_color": role})
    return {"panel": number, "roles": list(panel.roles), "intrinsic_dimension": dimension,
            "center": [0]*dimension, "center_is_fixed": True, "endpoints": endpoints,
            "intrinsic_orientation_badge": panel.oriented,
            "rule": "Euclidean distance preservation" +
                    (" and determinant +1 on this active span" if panel.oriented else "; both reflections allowed")}


def atlas_json(atlas, original_elements):
    n = len(atlas.originals)
    assignments = []
    for helper in atlas.helpers:
        assignments.append({"role": helper, "members":
                            [{"selector": f"{helper}:{bit}",
                              "registration_key": {"kind": "helper", "role": helper, "member": bit}}
                             for bit in (0,1)],
                            "meaning": "An intermediate flip bit constrained by all its displayed panels",
                            "one_common_image_in_every_panel": True})
    row_masks = atlas.rows()
    helper_matrix = tuple(row >> n for row in row_masks)
    helper_kernel = v.null_basis(helper_matrix, len(atlas.helpers))
    return {"original_roles": [{"role": r, "members":
                                [{"selector": e, "registration_key": {"kind": "original", "element": e}}
                                 for e in original_elements[r]]} for r in atlas.originals],
            "helper_roles": assignments,
            "panels": [panel_json(p, original_elements, set(atlas.helpers), i)
                       for i, p in enumerate(atlas.panels)],
            "registration": {"master_palette":
                               [{"role": r, "members":
                                 [{"selector": e, "registration_key": {"kind": "original", "element": e}}
                                  for e in original_elements[r]]}
                                for r in atlas.originals] +
                               [{"role": h, "members":
                                 [{"selector": f"{h}:{bit}",
                                   "registration_key": {"kind": "helper", "role": h, "member": bit}}
                                  for bit in (0,1)]}
                                for h in atlas.helpers],
                               "rule": "Every reference to one member uses the same image in every view",
                               "endpoint_identifiers_are_not_fixed_colors": True},
            "orientation_rows": [[role for role in panel.roles] for panel in atlas.panels if panel.oriented],
            "auxiliary_kernel_basis_masks": list(helper_kernel),
            "helper_completion_rule": "Solve all displayed parity equations with the original move fixed",
            "resource_counts": atlas.counts()}


def binary_alternatives(source, automorphisms, panel_dimension):
    if not all(len(es) == 2 for _, es in source.sorts):
        return None
    n = len(source.sorts)
    original_elements = {f"x{i}": es for i, (_, es) in enumerate(source.sorts)}
    c = frozenset(sum((p[es[0]] == es[1]) << i for i, (_, es) in enumerate(source.sorts))
                  for p in automorphisms)
    dual = v.span(v.null_basis(v.basis(c), n))
    low, residual = v.minimum_residual_basis(c, n)
    full_basis, running = [], ()
    for row in sorted(dual, key=lambda h: (h.bit_count(),h)):
        extended = v.basis(running+(row,))
        if len(extended)>len(running):
            full_basis.append(row)
            running = extended
    direct = v.direct_atlas(full_basis, n, panel_dimension)
    direct_json = atlas_json(direct, original_elements)
    points = v.orthogonal_points(c,n)
    anchor = n == 1 and c == frozenset({0})
    if not anchor:
        points = points[:-1]
    frozen = [i for i in range(n) if all(not (x>>i&1) for x in c)]
    classes = []
    for i in range(n):
        if i in frozen:
            continue
        for group in classes:
            if all(((x>>i)^(x>>group[0]))&1 == 0 for x in c):
                group.append(i)
                break
        else:
            classes.append([i])
    raw_residual = v.direct_atlas(residual,n,panel_dimension)
    # The distance panel already references every original. Keep every helper
    # reference, but omit the redundant free original intervals from this alternative.
    panels = tuple(p for p in raw_residual.panels if p.oriented or
                   any(role in raw_residual.helpers for role in p.roles))
    residual_atlas = v.Atlas(raw_residual.originals,raw_residual.helpers,panels)
    residual_json = atlas_json(residual_atlas,original_elements)
    metric_records = [{"element": es[bit], "role": f"x{i}", "member": bit,
                       "registration_key": {"kind": "original", "element": es[bit]},
                       "coordinates": list(points[2*i+bit]), "fixed_color": f"x{i}"}
                      for i,(_,es) in enumerate(source.sorts) for bit in (0,1)]
    if anchor:
        metric_records.append({"selector": "fixed-anchor", "coordinates": list(points[-1]),
                               "fixed_color": "singleton-anchor"})
    counts = dict(residual_json["resource_counts"])
    counts.update({"distance_panel_landmarks": len(points), "distance_panel_count": int(bool(points)),
                   "distance_dimension": v.affine_dimension(points),
                   "total_panel_endpoint_marks": counts["panel_endpoint_marks"]+len(points),
                   "total_registration_references": counts["registration_references"]+2*n,
                   "total_views": counts["panels"]+int(bool(points))})
    residual_json["distance_panel"] = {"landmarks": metric_records,
            "affine_dimension": v.affine_dimension(points),
            "rule": "An ordinary Euclidean isometry preserving role colors; reflections are allowed",
            "frozen_coordinates": frozen, "equal_flip_classes": classes}
    residual_json["resource_counts"] = counts
    return {"arbitrary_local_member_numbering": [list(es) for _,es in source.sorts],
            "numbering_rule": "Changing local numbering is a gauge change, never a distinguished source choice",
            "periods_from_source_automorphisms": sorted(c), "period_basis": list(v.basis(c)),
            "dual_basis": list(v.basis(dual)), "weight_at_most_two_basis": list(low),
            "distance_enforced_rank": len(low), "residual_rank": len(residual),
            "minimum_total_weight_residual_basis": list(residual),
            "minimum_total_weight_full_basis": full_basis,
            "basis_optimization": "Greedy minimum-weight basis of the binary quotient by the weight-at-most-two span; all dual rows enumerated",
            "direct_bounded_parity_atlas": direct_json,
            "distance_and_residual_atlas": residual_json,
            "comparison_scope": "Exact constructions and counts; no claim of globally minimum circuit size"}


def compile_source(source, partial, panel_dimension=3):
    if panel_dimension < 3:
        raise ValueError("The parity-panel compiler accepts an axis cap of at least three")
    automorphisms = source.automorphisms()
    completions = [p for p in automorphisms if all(p.get(e)==t for e,t in partial.items())]
    query = {"partial": partial, "extendible": bool(completions), "completions": completions}
    if not completions:
        certificate = v.exhaustive_refusal(source,partial)
        assert v.verify_exhaustive_refusal(source,certificate)
        query["source_refusal_certificate"] = certificate
        query["certificate_rule"] = "Every sort-preserving bijection extending the partial map appears once, with a true tuple whose image is false"
        if not certificate["leaves"]:
            query["certificate_rule"] = "No sort-preserving bijection extends the proposed map; the source sort domains and injectivity settle this directly"
    return {"format": "registered-symmetries-1", "source": source_json(source),
            "selected_depiction": "universal_incidence_metric",
            "source_automorphisms": automorphisms,
            "universal_incidence_metric": metric_json(source),
            "binary_alternatives": binary_alternatives(source, automorphisms, panel_dimension),
            "placement_query": query,
            "preprocessing": {"method": "Exhaustive source permutations; exact finite linear algebra and optional exhaustive dual enumeration",
                              "claim": "Finite termination, without a polynomial-time guarantee"},
            "conventions": {"reflections": "Included in ordinary Euclidean congruences",
                            "orientation": "Only a panel with a visible intrinsic-orientation badge rejects negative determinant",
                            "identifiers": "Movable selectors; only declared sort/role colors are fixed",
                            "registration": "One global map for every original and helper reference"}}


def write_html(path,data):
    payload=json.dumps(data,ensure_ascii=False,separators=(",",":"))
    payload=payload.replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    Path(path).write_text(Path(__file__).with_name("viewer.html").read_text(encoding="utf-8").replace("__DATA__",payload),encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",required=True,help="Explicit sorted relational source JSON")
    parser.add_argument("--output",required=True,help="Write complete compiled depiction JSON")
    parser.add_argument("--panel-dimension", type=int, default=3, help="Maximum number of axes per parity panel (at least 3)")
    parser.add_argument("--html",help="Also write a complete offline inspectable fallback figure")
    args=parser.parse_args()
    try:
        data=json.loads(Path(args.input).read_text(encoding="utf-8"))
        source,partial=parse_source(data)
        result=compile_source(source,partial,args.panel_dimension)
        Path(args.output).write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        if args.html:
            write_html(args.html,result)
    except (ValueError,KeyError,TypeError,AssertionError) as error:
        parser.error(str(error) or "Invalid source data")
    print(json.dumps({"output":str(Path(args.output).resolve()),
                      "html":str(Path(args.html).resolve()) if args.html else None,
                      "source_automorphisms":len(result["source_automorphisms"]),
                      "metric_landmarks":len(result["universal_incidence_metric"]["landmarks"]),
                      "partial_extendible":result["placement_query"]["extendible"]},indent=2))


if __name__=="__main__":
    main()
