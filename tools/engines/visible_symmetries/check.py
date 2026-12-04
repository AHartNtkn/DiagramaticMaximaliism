"""Check source permutations and the motions induced by a compiled diagram."""
import argparse
from fractions import Fraction
from itertools import chain, permutations, product
import json
from pathlib import Path


def require(test, message):
    if not test:
        raise ValueError(message)


def check_metric(report, sorts, tables):
    metric = report["universal_incidence_metric"]
    marks = metric["landmarks"]
    colors = []
    roles = []
    edges = set()
    points = {}
    for sort, members in sorts.items():
        for e in members:
            points[e] = len(roles)
            roles.append(("element", e))
            colors.append(["element", sort])
    for relation, (_, rows) in tables.items():
        for i, row in enumerate(sorted(rows)):
            record = len(roles)
            roles.append(("tuple", relation, i, row))
            colors.append(["tuple", relation])
            for j, e in enumerate(row):
                port = len(roles)
                roles.append(("port", relation, i, j, e, row))
                colors.append(["port", relation, str(j)])
                edges.update({(record, port), (points[e], port)})
    n = len(marks)
    require(len(roles) == n, "Incorrect number of incidence marks")
    for i, (node, role, color) in enumerate(zip(marks, roles, colors)):
        require(node["index"] == i and node["type"] == role[0] and node["color"] == color,
                "A landmark has the wrong type or fixed color")
        if role[0] == "element":
            require(node["element"] == role[1] and node["sort"] == color[1], "Wrong source element")
        elif role[0] == "tuple":
            require((node["relation"], node["tuple_index"], tuple(node["true_tuple"])) == role[1:],
                    "Wrong tuple record")
        else:
            require((node["relation"], node["tuple_index"], node["argument_position"],
                     node["selected_element"], tuple(node["true_tuple"])) == role[1:], "Wrong port")
    require({tuple(sorted(e)) for e in metric["incidence_edges"]} == edges, "Wrong incidence edges")
    distances = metric["squared_distances"]
    def squared(i, j):
        if i == j:
            return Fraction(0)
        return 1 + Fraction(tuple(sorted((i, j))) in edges, 2 * n)
    require(len(distances) == n and all(len(row) == n for row in distances), "Wrong distance ledger shape")
    require(all(Fraction(d) == squared(i, j) for i, row in enumerate(distances) for j, d in enumerate(row)),
            "Squared distances disagree with incidence")
    size = max(0, n - 1)
    gram = metric["anchored_gram"]
    require(metric["affine_dimension"] == size and len(gram) == size and all(len(row) == size for row in gram),
            "Incorrect Gram shape")
    require(all(Fraction(d) == (squared(i, n-1)+squared(j, n-1)-squared(i, j))/2
                for i, row in enumerate(gram) for j, d in enumerate(row)), "Wrong Gram matrix")


def consistent(equations):
    pivots = {}
    for variables, rhs in equations:
        row = set(variables)
        while row:
            p = min(row)
            if p not in pivots:
                pivots[p] = row, rhs
                break
            other, bit = pivots[p]
            row ^= other
            rhs ^= bit
        else:
            if rhs:
                return False
    return True


def check_binary(atlas, members, legal, use_distances):
    original = atlas["original_roles"]
    require([tuple(m["selector"] for m in role["members"]) for role in original] == members,
            "Missing registered source members")
    register = {}
    for role in original + atlas["helper_roles"]:
        name = role["role"]
        require(name not in register and len(role["members"]) == 2, "Invalid paired role")
        register[name] = [m["registration_key"] for m in role["members"]]
    for role in original:
        require(register[role["role"]] == [{"kind":"original","element":m["selector"]} for m in role["members"]],
                "Source register keys disagree")
    for role in atlas["helper_roles"]:
        name = role["role"]
        require(register[name] == [{"kind":"helper","role":name,"member":b} for b in (0,1)], "Helper key mismatch")
    require(atlas["registration"]["master_palette"] == [
        {"role":role["role"],"members":role["members"]} for role in original + atlas["helper_roles"]],
        "Visible registration palette disagrees")
    rows = []
    for panel in atlas["panels"]:
        roles = panel["roles"]
        dim = len(roles)
        require(len(set(roles)) == dim and panel["center"] == [0]*dim and panel["intrinsic_dimension"] == dim,
                "Malformed axis panel")
        require(len(panel["endpoints"]) == 2*dim, "Incomplete panel")
        for i, role in enumerate(roles):
            for b in (0,1):
                point = panel["endpoints"][2*i+b]
                expected = [0]*dim
                expected[i] = 1-2*b
                require(point["coordinates"] == expected and point["registration_key"] == register[role][b]
                        and point["role"] == role and point["member"] == b and point["fixed_color"] == role,
                        "Axis endpoint or registration changed")
        if panel["intrinsic_orientation_badge"]:
            rows.append((set(roles), 0))
    n = len(members)
    squared = {}
    if use_distances:
        pts = atlas["distance_panel"]["landmarks"]
        require(len(pts) in (2*n,2*n+1), "Wrong number of ordinary metric points")
        for i, (role, names) in enumerate(zip(original,members)):
            for b, name in enumerate(names):
                node = pts[2*i+b]
                require(node["element"] == name and node["registration_key"] == register[role["role"]][b]
                        and node["fixed_color"] == role["role"], "Incorrect distance-panel correspondence")
        if len(pts) == 2*n+1:
            require(pts[-1]["fixed_color"] == "singleton-anchor", "Unidentified anchor")
        coords = [tuple(p["coordinates"]) for p in pts]
        require(len(set(coords)) == len(coords) and len({len(p) for p in coords}) <= 1, "Coincident/invalid points")
        squared = {(i,j):sum((a-b)**2 for a,b in zip(p,q)) for i,p in enumerate(coords)
                   for j,q in enumerate(coords)}
    for flips in product(range(2),repeat=n):
        pins = [({role["role"]},b) for role,b in zip(original,flips)]
        accepts = consistent(rows+pins)
        def moved(i):
            return i ^ flips[i//2] if i < 2*n else i
        if accepts and any(dist != squared[moved(i),moved(j)] for (i,j),dist in squared.items()):
            accepts = False
        expected = tuple(e for pair,b in zip(members,flips) for e in pair[::1-2*b]) in legal
        require(accepts == expected, "The registered diagram admits a different motion than the source")


def check(raw, report):
    sorts = {s["name"]:tuple(s["elements"]) for s in raw["sorts"]}
    elems = tuple(chain.from_iterable(sorts.values()))
    tables = {r["name"]:(tuple(r["argument_sorts"]), {tuple(t) for t in r["tuples"]}) for r in raw["relations"]}
    src = report["source"]
    require(src["sorts"] == raw["sorts"] and tables == {r["name"]:(tuple(r["argument_sorts"]),
            {tuple(t) for t in r["tuples"]}) for r in src["relations"]}, "Wrong source in depiction")
    check_metric(report, sorts, tables)
    partial = raw.get("partial", {})
    legal, candidates = set(), set()
    for groups in product(*(permutations(members) for members in sorts.values())):
        images = tuple(chain.from_iterable(groups))
        p = dict(zip(elems, images))
        if all(p[e] == t for e,t in partial.items()):
            candidates.add(images)
        if all(tuple(p[e] for e in row) in rows for _, rows in tables.values() for row in rows):
            legal.add(images)
    def maps(records):
        require(all(set(p) == set(elems) for p in records), "Incomplete placement")
        result = {tuple(p[e] for e in elems) for p in records}
        require(len(result) == len(records), "Duplicate placement")
        return result
    require(maps(report["source_automorphisms"]) == legal, "Wrong source automorphisms")
    query = report["placement_query"]
    require(query["partial"] == partial and maps(query["completions"]) == legal & candidates and
            query["extendible"] == bool(legal & candidates), "Wrong partial-placement result")
    if not query["extendible"]:
        cert = query["source_refusal_certificate"]
        require(cert["partial"] == partial and len(cert["leaves"]) == len(candidates), "Incomplete refusal")
        for images,(rel,row,image) in cert["leaves"]:
            candidates.remove(tuple(images))
            p = dict(zip(elems,images))
            actual = tuple(p[e] for e in row)
            require(actual == tuple(image) and actual not in tables[rel][1] and tuple(row) in tables[rel][1],
                    "Incorrect refusal witness")
    alt = report["binary_alternatives"]
    paired = all(len(es)==2 for es in sorts.values())
    require(paired == (alt is not None), "Missing or inapplicable pair diagram")
    if paired:
        for key,metric in [("direct_bounded_parity_atlas",False),("distance_and_residual_atlas",True)]:
            check_binary(alt[key],list(sorts.values()),legal,metric)
    return {"legal_moves":len(legal),"placement_completions":len(legal & candidates),
            "incidence_points":len(report["universal_incidence_metric"]["landmarks"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(json.loads(args.source.read_text()), json.loads(args.report.read_text()))))
