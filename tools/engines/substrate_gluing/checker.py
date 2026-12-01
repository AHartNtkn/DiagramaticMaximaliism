#!/usr/bin/env python3
"""Independent, declaration-driven Q81 verifier. Run with python3 -I."""
import argparse
from collections import deque
from fractions import Fraction
from functools import lru_cache
import hashlib
from itertools import combinations, product
import json
import re
import sys


def insist(condition, description):
    if not condition:
        raise ValueError(description)


def record(x):
    insist(type(x) is dict, "expected a JSON object")
    return x


def field(x, key):
    insist(key in record(x), "missing field " + key)
    return x[key]


def array(x, length=None):
    insist(type(x) is list and (length is None or len(x) == length), "wrong array type or length")
    return x


def name(x):
    insist(type(x) is str, "expected a string name")
    return x


def names(x, nonempty=False):
    vals = [name(v) for v in array(x)]
    insist(all(vals), "names must be nonempty strings")
    insist(len(set(vals)) == len(vals) and (not nonempty or vals), "duplicate names or empty declaration")
    return vals


def section(x):
    vals = array(x)
    names([field(v, "id") for v in vals])
    return vals


def option(x, available):
    insist(type(x) is str and x in available, "unknown option or reference: " + repr(x))
    return x


def switch(x):
    insist(type(x) is bool, "expected a Boolean")
    return x


def index(x, length):
    insist(type(x) is int and 0 <= x < length, "index out of bounds or wrong type")
    return x


def ratio(x):
    if type(x) is int:
        return Fraction(x)
    insist(type(x) is str and re.fullmatch(r"[+-]?[0-9]+(?:/[0-9]+)?", x),
           "expected an exact rational integer or fraction string")
    p, sep, q = x.partition("/")
    denominator = int(q) if sep else 1
    insist(denominator != 0, "zero denominator")
    return Fraction(int(p), denominator)


def vector(raw, d=2):
    return tuple(ratio(x) for x in array(raw, d))


def matrix(raw, d):
    return tuple(vector(row, d) for row in array(raw, d))


def unpack_map(raw, d=2):
    return matrix(field(raw, "matrix"), d), vector(field(raw, "offset"), d)


def encoded(x):
    """Only exact rational quantities are stringified. Counts and booleans retain type."""
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [encoded(v) for v in x]
    if isinstance(x, dict):
        return {k: encoded(v) for k, v in x.items()}
    return x


def canonical(x):
    return json.dumps(x, separators=(",", ":"), sort_keys=True, ensure_ascii=False, allow_nan=False)


def identity(d):
    return tuple(tuple(Fraction(i == j) for j in range(d)) for i in range(d))


def plus(x, y):
    return tuple(a + b for a, b in zip(x, y))


def minus(x, y):
    return tuple(a - b for a, b in zip(x, y))


def dot(x, y):
    return sum((a * b for a, b in zip(x, y)), Fraction())


def apply_linear(m, v):
    return tuple(dot(row, v) for row in m)


def multiply(a, b):
    cols = list(zip(*b))
    return tuple(tuple(dot(row, col) for col in cols) for row in a)


def reduce_rows(rows, width):
    """Rational reduced row echelon form, restricting pivot columns to width."""
    rows = [list(r) for r in rows]
    nr = 0
    for col in range(width):
        pivot = next((i for i in range(nr, len(rows)) if rows[i][col]), None)
        if pivot is None:
            continue
        rows[nr], rows[pivot] = rows[pivot], rows[nr]
        div = rows[nr][col]
        rows[nr] = [x / div for x in rows[nr]]
        for i, row in enumerate(rows):
            if i != nr and row[col]:
                scale = row[col]
                rows[i] = [x - scale*y for x, y in zip(row, rows[nr])]
        nr += 1
    return nr, rows


def inverse(m):
    d = len(m)
    rows = [a + b for a, b in zip(m, identity(d))]
    pivots, reduced = reduce_rows(rows, d)
    if pivots != d:
        return None
    return tuple(tuple(row[d:]) for row in reduced)


def argmap(t, x):
    return plus(apply_linear(t[0], x), t[1])


def chain(t, u):
    """t after u."""
    return multiply(t[0], u[0]), argmap(t, u[1])


def backward(t):
    a = inverse(t[0])
    insist(a is not None, "transition must be invertible")
    return a, apply_linear(a, tuple(-x for x in t[1]))


def token(t):
    return {"matrix": t[0], "offset": t[1]}


def orthogonal(a):
    return multiply(tuple(zip(*a)), a) == identity(len(a))


def det(a, b):
    return a[0]*b[1] - a[1]*b[0]


def measure(points):
    spans = [max(xs)-min(xs) for xs in zip(*points)]
    scale = max(spans) or Fraction(1)
    ds, margins = [], []
    for a, b in combinations(points, 2):
        v = minus(a, b)
        square = dot(v, v)
        ds.append(square)
        l1 = sum(map(abs, v))
        margins.append(square / (2*l1) if l1 else Fraction(0))
    delta = min(ds, default=None)
    rho = min(margins, default=None)
    mu = min(Fraction(1), rho/scale) if rho is not None else Fraction(1)
    return {"delta2": delta, "radius2": None if delta is None else delta/4,
            "rho": rho, "scale": scale, "mu": mu, "sensitivity": 1/mu if mu else None}


def walk(adj, first):
    found = {first}
    todo = [first]
    while todo:
        adjacent = adj[todo.pop()] - found
        found.update(adjacent)
        todo.extend(adjacent)
    return found


def partition(labels, pairs):
    n = len(labels)
    adjacency = [set() for _ in labels]
    for i, j in pairs:
        adjacency[i].add(j)
        adjacency[j].add(i)
    groups = []
    ids = [-1] * n
    for i in range(n):
        if ids[i] >= 0:
            continue
        indices = sorted(walk(adjacency, i))
        for j in indices:
            ids[j] = len(groups)
        groups.append([labels[j] for j in indices])
    return groups, ids


def relation(size, edges):
    adj = [set([i]) for i in range(size)]
    for i, j in edges:
        adj[i].add(j)
    reach = [walk(adj, i) for i in range(size)]
    valid = all(i not in reach[j] for i in range(size) for j in reach[i] if i != j)
    return adj, reach, valid


def ledger(rel, points, queries):
    adj, reach, valid = rel
    rows = []
    for q in queries:
        equality = q["semantic"] == "equality"
        tier, protocol = "U", None
        if valid or equality:
            for op in q["native"]:
                if points is None and op in ("coordinate_order", "coincident"):
                    continue
                def perform(i, j):
                    if op == "class_equal":
                        return i == j
                    if op == "edge":
                        return j in adj[i]
                    if op == "coincident":
                        return points[i] == points[j]
                    return all(a <= b for a, b in zip(points[i], points[j]))
                if all(perform(i,j) == (i == j if equality else j in reach[i])
                       for i,j in product(range(len(adj)), repeat=2)):
                    tier, protocol = "A", op
                    break
            else:
                if q["local"]:
                    tier, protocol = "L", "path_search"
                elif q["external"]:
                    tier, protocol = "E", "table"
        rows.append({"id":q["id"], "tier":tier, "protocol":protocol})
    return rows


def named_pairs(vals, labels):
    pos = {label:i for i, label in enumerate(labels)}
    return [tuple(pos[option(x, pos)] for x in array(pair, 2)) for pair in array(vals)]


class Boundary:
    def __init__(self, c, queries):
        self.states = names(field(c, "states"), True)
        name(field(c, "family"))
        self.eqs = named_pairs(c.get("equalities", []), self.states)
        self.draw = named_pairs(c.get("draw_edges", []), self.states)
        self.edges = named_pairs(c.get("order_edges", []), self.states)
        classes, self.ids = partition(self.states, self.eqs)
        anchors = record(field(c, "anchors"))
        insist(set(anchors) == set(self.states), "anchors must index all and only declared states")
        self.xy = {s:vector(anchors[s]) for s in self.states}
        for group in classes:
            insist(len({self.xy[s] for s in group}) == 1, "inconsistent component class anchors")
        pts = [self.xy[g[0]] for g in classes]
        rel = relation(len(classes), [(self.ids[i],self.ids[j]) for i,j in self.edges])
        simp = None
        self.reach = rel[1]
        self.vertices = []
        if "simplex" in c:
            vertices = [self.xy[option(s, self.xy)] for s in names(c["simplex"],True)]
            self.vertices = [self.states.index(s) for s in c["simplex"]]
            d = len(vertices)-1
            r = reduce_rows([minus(v, vertices[0]) for v in vertices[1:]], 2)[0]
            simp = {"dimension":d, "rank":r, "independent":r == d}
        self.report = {"id":c["id"], "classes":classes, "valid_poset":rel[2], "simplex":simp,
                       "metrics":measure(pts), "ledger":ledger(rel, pts, queries)}


class Seam:
    def __init__(self, sides, spec):
        interface = section(field(spec, "interface"))
        labels = [f"{k}:{s}" for k,side in enumerate(sides) for s in side.states]
        count = len(sides[0].states)
        self.pairs = [(sides[0].states.index(option(field(e,"left"), sides[0].states)),
                       sides[1].states.index(option(field(e,"right"), sides[1].states))) for e in interface]
        glue = list(sides[0].eqs) + [(i+count, j+count) for i,j in sides[1].eqs]
        glue.extend((i, j+count) for i,j in self.pairs)
        groups, ids = partition(labels, glue)
        self.maps = [ids[:count],ids[count:]]
        self.size = len(groups)
        bleed, edges, self.draw = [], [], []
        for k, (side, mapped) in enumerate(zip(sides, self.maps)):
            bleed.append([[side.states[i], side.states[j]] for i,j in combinations(range(len(mapped)),2)
                          if mapped[i] == mapped[j] and side.ids[i] != side.ids[j]])
            edges.extend((mapped[i],mapped[j]) for i,j in side.edges)
            self.draw.extend((mapped[i],mapped[j],k,i,j) for i,j in side.draw)
        self.rel = relation(self.size, edges)
        reflection_witnesses = []
        for k, side in enumerate(sides):
            mapped = self.maps[k]
            witness = next(([side.states[i], side.states[j]]
                            for i, j in product(range(len(mapped)), repeat=2)
                            if (mapped[j] in self.rel[1][mapped[i]]) != (side.ids[j] in side.reach[side.ids[i]])),
                           None)
            reflection_witnesses.append(witness)
        ilabels = [e["id"] for e in interface]
        kers = [[(i,j) for i,j in combinations(range(len(ilabels)),2)
                 if side.ids[self.pairs[i][k]] == side.ids[self.pairs[j][k]]] for k,side in enumerate(sides)]
        left, right, join, intent = [partition(ilabels, p)[0] for p in
                                     [*kers, kers[0]+kers[1], named_pairs(spec.get("interface_equivalence",[]), ilabels)]]
        self.report = {"classes":groups, "maps":self.maps, "bleed":bleed, "faithful":not any(bleed),
                       "kernel_left":left, "kernel_right":right,"interface_join":join,
                       "order_reflection":[w is None for w in reflection_witnesses],
                       "order_reflection_witnesses":reflection_witnesses,
                       "interface_declared":intent,"interface_exact":join == intent,"valid_poset":self.rel[2]}
        rows = []
        for i,j in self.pairs:
            x,y = sides[0].xy[sides[0].states[i]]
            u,v = sides[1].xy[sides[1].states[j]]
            rows.append((x,y,Fraction(1),-u,-v,Fraction(-1)))
        r = reduce_rows(rows, 6)[0]
        lk = r-reduce_rows([row[3:] for row in rows],3)[0]
        rk = r-reduce_rows([row[:3] for row in rows],3)[0]
        self.affine = {"relation_rank":r,"dimension":5-r,"left_kernel_dim":lk,"right_kernel_dim":rk,
                       "faithful":lk == rk == 0}


def chart_atlas(raw):
    d = field(raw, "dimension")
    insist(type(d) is int and d > 0, "invalid chart dimension")
    charts = names(field(raw, "charts"), True)
    metric = option(field(raw,"metric"), ["affine","euclidean"])
    transitions = {}
    incident = {c:[] for c in charts}
    unit = identity(d), (Fraction(0),)*d
    euclidean = True
    for e in section(field(raw, "edges")):
        s = option(field(e,"source"), charts)
        t = option(field(e,"target"), charts)
        transform = unpack_map(e, d)
        rev = backward(transform)
        transitions[e["id"]] = s, t, transform, rev
        incident[s].append((t,rev))
        incident[t].append((s,transform))
        euclidean = euclidean and orthogonal(transform[0])

    def frames(block):
        gauges = {}
        roots = 0
        for chart in block:
            if chart in gauges:
                continue
            gauges[chart] = unit
            roots += 1
            queue = deque([chart])
            while queue:
                current = queue.popleft()
                for nxt, move_to_current in incident[current]:
                    if nxt in block and nxt not in gauges:
                        gauges[nxt] = chain(gauges[current], move_to_current)
                        queue.append(nxt)
        defects = []
        for ident,(s,t,tr,_) in transitions.items():
            if s in gauges and t in gauges:
                residual = chain(gauges[t], chain(tr, backward(gauges[s])))
                if residual != unit:
                    defects.append({"edge":ident, **token(residual)})
        return roots, gauges, defects

    _, gauges, defects = frames(charts)
    face_rows = []
    for fid, face in enumerate(array(field(raw,"faces"))):
        res = unit
        start = prev = None
        for step in array(face):
            edge = option(field(step,"edge"), transitions)
            rev = switch(field(step,"reverse"))
            s,t,tr,back = transitions[edge]
            if rev:
                s,t,tr = t,s,back
            if start is None:
                start = s
            else:
                insist(prev == s, "discontinuous face walk")
            prev, res = t, chain(tr,res)
        insist(prev == start, "open face walk")
        face_rows.append({"index":fid,"identity":res == unit, **token(res)})
    valid = all(row["identity"] for row in face_rows)
    admissible = valid and (metric == "affine" or euclidean)

    @lru_cache(None)
    def viable(block):
        nroots, _, wrong = frames(block)
        return nroots == 1 and not wrong

    # Append each subsequent chart to an existing block or to one new last block.
    # This enumerates restricted growth strings in lexicographic order.
    best = None
    def visit(i, groups):
        nonlocal best
        if best is not None and len(groups) >= len(best):
            return
        if i == len(charts):
            if all(viable(group) for group in groups):
                best = groups
            return
        for j in range(len(groups)):
            next_groups = groups[:j] + (groups[j] + (charts[i],),) + groups[j+1:]
            visit(i+1, next_groups)
        visit(i+1, groups + ((charts[i],),))

    visit(0, ())
    # A twisted self-edge cannot be cut by a vertex partition.
    if best is None:
        blocks, cut, count = [], [], None
    else:
        blocks, count = list(best), len(best)
        cut = [eid for eid,(s,t,_,_) in transitions.items() if not any(s in g and t in g for g in best)]
    by_chart = {}
    block_maps = {}
    for block_index, members in enumerate(blocks):
        _, local_gauges, _ = frames(members)
        by_chart.update({name: block_index for name in members})
        block_maps.update(local_gauges)
    block_gauges = [{"chart":c, "block":by_chart[c], **token(block_maps[c])}
                    for c in charts if c in by_chart]
    block_bridges = []
    for edge in cut:
        s, t, forward, _ = transitions[edge]
        between = chain(block_maps[t], chain(forward, backward(block_maps[s])))
        block_bridges.append({"edge":edge, "source_block":by_chart[s], "target_block":by_chart[t],
                              **token(between)})
    flat = not defects
    return {"flat":flat, "face_valid":valid, "euclidean":euclidean, "admissible":admissible,
            "global_affine":admissible and flat, "global_euclidean":admissible and flat and euclidean,
            "gauges":[{"chart":c, **token(gauges[c])} for c in charts],"defects":defects, "faces":face_rows,
            "minimum_blocks":blocks, "minimum_block_count":count, "cut_edges":cut,
            "block_gauges":block_gauges, "block_bridges":block_bridges}


def update_table(raw, ns, nv):
    return [[None if x is None else index(x, ns) for x in array(row,nv)] for row in array(raw,ns)]


def read_lens(raw):
    states, views = names(field(raw,"states"),True), names(field(raw,"views"),True)
    ns, nv = len(states), len(views)
    getter = [index(x, nv) for x in array(field(raw,"get"),ns)]
    return {"id":raw["id"],"states":states, "views":views,"get":getter,"put":update_table(field(raw,"put"),ns,nv)}


def law_report(lens):
    g, p = lens["get"], lens["put"]
    ss, vs = range(len(g)), range(len(lens["views"]))
    def getput(s):
        return p[s][g[s]] == s
    def putget(s,v):
        updated = p[s][v]
        return updated is not None and g[updated] == v
    def putput(s,v,w):
        intermediate = p[s][v]
        return (intermediate is not None and p[s][w] is not None and
                p[intermediate][w] == p[s][w])
    violations = {key: next((list(args) for args in domain if not fn(*args)), None)
                  for key,fn,domain in [("GetPut",getput,product(ss)),("PutGet",putget,product(ss,vs)),
                                        ("PutPut",putput,product(ss,vs,vs))]}
    fibers = [g.count(v) for v in vs]
    return {"id":lens["id"],"total":all(None not in row for row in p),
            **{key:val is None for key,val in violations.items()}, "witnesses":violations,
            "fiber_sizes":fibers,"constant_complement":min(fibers)>0 and len(set(fibers)) == 1}


def index_pairs(raw, a, b):
    vals = [(index(x,a), index(y,b)) for pair in array(raw) for x,y in (array(pair,2),)]
    insist(len(set(vals)) == len(vals), "duplicate pair")
    return vals


def coupled(c, lenses):
    left, right = (lenses[index(field(c,k),len(lenses))] for k in ("left","right"))
    states = index_pairs(field(c,"pairs"),len(left["states"]),len(right["states"]))
    insist(states, "empty coupling state list")
    views = index_pairs(field(c,"view_pairs"),len(left["views"]),len(right["views"]))
    common = [(i,j) for i,x in enumerate(left["views"]) for j,y in enumerate(right["views"]) if x == y]
    insist(views == common, "view_pairs must enumerate precisely the common views in order")
    getter = []
    for i,j in states:
        v = left["get"][i], right["get"][j]
        insist(v in views, "incompatible coupling state views")
        getter.append(views.index(v))
    puts = update_table(field(c,"put"),len(states),len(views))
    lookup = {pair:s for s,pair in enumerate(states)}
    closed = sync = None
    for s,(i,j) in enumerate(states):
        for v,(u,w) in enumerate(views):
            simultaneous = left["put"][i][u], right["put"][j][w]
            expected = lookup.get(simultaneous)
            if expected is None and closed is None:
                closed = [s,v]
            if puts[s][v] != expected and sync is None:
                sync = [s,v]
    lens = {"id":c["id"], "states":[left["states"][i]+"|"+right["states"][j] for i,j in states],
            "views":[left["views"][i] for i,j in views],"get":getter,"put":puts}
    return {"id":c["id"], "closed":closed is None, "synchronized":sync is None, "closure_witness":closed,
            "sync_witness":sync,"lens":lens,"laws":law_report(lens)}


def composed(c,lenses):
    a, b = (lenses[index(field(c,key),len(lenses))] for key in ("first","second"))
    insist(a["views"] == b["states"], "sequential lens middle names differ")
    g = [b["get"][i] for i in a["get"]]
    p = [[None if i is None else a["put"][s][i] for i in b["put"][t]] for s,t in enumerate(a["get"])]
    lens = {"id":c["id"], "states":a["states"],"views":b["views"],"get":g,"put":p}
    return {"id":c["id"],"lens":lens,"laws":law_report(lens)}


def crossing(a,b,c,d):
    ab, cd = minus(b,a), minus(d,c)
    return det(ab,minus(c,a))*det(ab,minus(d,a)) < 0 and det(cd,minus(a,c))*det(cd,minus(b,c)) < 0


class Reader:
    def __init__(self, raw):
        self.labels = []
        self.points = []
        self.probes = {}
        for case in section(field(raw,"cases")):
            ans = field(case,"answer")
            insist(type(ans) in (int,str), "invalid case answer type")
            self.labels.append(ans)
            pts = {}
            for key, xy in record(field(case,"points")).items():
                insist(type(key) is str and len(key) > 2 and key[:2] in ("0:","1:"), "invalid case point key")
                pts[key] = vector(xy)
            self.points.append(pts)
        insist(self.labels, "reader cases must be nonempty")
        arities = {"coordinate":1,"coincident":2,"collinear":3,"parallel":4,"proper_crossing":4}
        for q in section(field(raw,"probes")):
            kind = option(field(q,"kind"),arities)
            keys = [name(v) for v in array(field(q,"points"), arities[kind])]
            for k in keys:
                insist(len(k)>2 and k[:2] in ("0:","1:") and all(k in pts for pts in self.points),
                       "unknown reader point")
            axis = index(field(q,"axis"), 2) if kind == "coordinate" else None
            self.probes[q["id"]] = (kind, keys, axis)

    def read(self, selected, maps):
        outputs = []
        coords = []
        for probe_id in selected:
            kind, keys, axis = self.probes[probe_id]
            column = []
            for pts in self.points:
                vecs = [argmap(maps[int(key[0])], pts[key]) for key in keys]
                if kind == "coordinate":
                    val = vecs[0][axis]
                elif kind == "coincident":
                    val = vecs[0] == vecs[1]
                elif kind == "collinear":
                    val = det(minus(vecs[1],vecs[0]), minus(vecs[2],vecs[0])) == 0
                elif kind == "parallel":
                    u,v = minus(vecs[1],vecs[0]), minus(vecs[3],vecs[2])
                    val = any(u) and any(v) and det(u,v) == 0
                else:
                    val = crossing(*vecs)
                column.append(val)
            outputs.append(column)
            if kind == "coordinate":
                coords.append(column)

        def depth(columns):
            @lru_cache(None)
            def decide(possible):
                if len({self.labels[i] for i in possible}) <= 1:
                    return 0
                best = None
                for column in columns:
                    by_value = {}
                    for i in possible:
                        by_value.setdefault(column[i],[]).append(i)
                    if len(by_value) == 1:
                        continue
                    child = [decide(tuple(indices)) for indices in by_value.values()]
                    if None not in child:
                        cost = 1 + max(child)
                        best = cost if best is None else min(best,cost)
                return best
            return decide(tuple(range(len(self.labels))))
        return {"depth":depth(outputs), "sequential_depth":depth(coords), "probe_ids":selected, "outputs":outputs}


def satisfies(m, contract):
    a,b = m[0]
    c,d = m[1]
    determinant = a*d-b*c
    if not determinant:
        return False
    if contract == "orientation":
        return determinant > 0
    if contract == "coordinate_order":
        return b == c == 0 and a > 0 and d > 0
    if contract == "similarity":
        return a*b+c*d == 0 and a*a+c*c == b*b+d*d
    if contract == "isometry":
        return orthogonal(m)
    return True


def frame_map(raw, kind, side):
    a,b = unpack_map(raw)
    if kind == "explicit":
        return a,b
    names3 = [option(key,side.xy) for key in array(field(raw,"frame"),3)]
    o,u,v = [side.xy[k] for k in names3]
    basis = tuple(zip(minus(u,o),minus(v,o)))
    inv_basis = inverse(basis)
    if inv_basis is None:
        return None
    m = multiply(a,inv_basis)
    return m, minus(b,apply_linear(m,o))


def simplex_weights(vertices, point):
    """Solve the affine-coordinate linear system, then check all half-interval constraints."""
    d = len(vertices)
    coords = tuple(zip(*vertices)) + ((Fraction(1),)*d,)
    rows = [r+(b,) for r,b in zip(coords, point+(Fraction(1),))]
    rank, solution = reduce_rows(rows, d)
    if rank != d or any(row[-1] for row in solution[rank:]):
        return None
    weights = tuple(row[-1] for row in solution[:d])
    return weights if min(weights) >= 0 else None


def closed_halfplanes(vertices):
    """A bounded 0-, 1-, or 2-simplex as pairs (normal n, bound b), n·x <= b."""
    def constraint(n, pt):
        return n, dot(n, pt)
    if len(vertices) == 1:
        return [constraint(n, vertices[0]) for n in ((1,0),(-1,0),(0,1),(0,-1))]
    if len(vertices) == 2:
        a,b = vertices
        dx,dy = minus(b,a)
        return [constraint((-dx,-dy),a), constraint((dx,dy),b),
                constraint((-dy,dx),a), constraint((dy,-dx),a)]
    cuts = []
    for i, a in enumerate(vertices):
        b, opposite = vertices[(i+1)%3], vertices[(i+2)%3]
        dx,dy = minus(b,a)
        normal = (dy,-dx)
        if dot(normal, minus(opposite,a)) > 0:
            normal = (-dy,dx)
        cuts.append(constraint(normal,a))
    return cuts


def intersection_vertices(left, right):
    # A vertex of a bounded planar feasible set has two independent active constraints,
    # including the zero- and one-dimensional cases. Enumerate those supporting lines.
    cuts = closed_halfplanes(left) + closed_halfplanes(right)
    extreme = set()
    for (n,b), (m,c) in combinations(cuts,2):
        divisor = det(n,m)
        if not divisor:
            continue
        point = ((b*m[1]-n[1]*c)/divisor, (n[0]*c-b*m[0])/divisor)
        if all(dot(v,point) <= lim for v,lim in cuts):
            extreme.add(point)
    return sorted(extreme)


def continuous_domain(sides, seam, xy, anchors):
    hulls = [[points[j] for j in side.vertices] for side, points in zip(sides,xy)]
    collisions = []
    for k, side in enumerate(sides):
        other = 1-k
        if not hulls[other]:
            continue
        identified = set(seam.maps[other])
        for i, pt in enumerate(xy[k]):
            if seam.maps[k][i] in identified:
                continue
            weights = simplex_weights(hulls[other], pt)
            if weights is not None:
                collisions.append({"side":k, "state":side.states[i], "simplex_side":other,
                                   "point":pt, "barycentric":weights})
    intersection = None
    if all(hulls):
        verts = intersection_vertices(*hulls)
        dimension = reduce_rows([minus(pt,verts[0]) for pt in verts[1:]],2)[0] if verts else -1
        allowed = not verts or (len(verts) == 1 and any(xy[0][i] == verts[0] for i,_ in seam.pairs))
        intersection = {"vertices":verts, "dimension":dimension, "allowed":allowed}
    faithful = (not collisions and len(set(anchors)) == len(anchors)
                and (intersection is None or intersection["allowed"]))
    return {"faithful":faithful, "mark_collisions":collisions, "hull_intersection":intersection}


def bridge(raw, sides, seam, queries, reader, atlas):
    kind = option(field(raw,"kind"), ("explicit","frame"))
    contract = option(field(raw,"contract"), ("affine","orientation","similarity","isometry","coordinate_order"))
    selected = names(field(raw,"reader_probes"))
    insist(all(reader is not None and ident in reader.probes for ident in selected),
           "unknown selected reader probe")
    maps = [frame_map(m,kind,s) for m,s in zip(array(field(raw,"maps"),2),sides)]
    result = {"id":raw["id"],"maps":None,"admitted":False,"reasons":["singular_frame"],
              "checks":{"invertible":[False,False],"contract":[False,False],"seam":False},
              "condition_inf":[None,None],"anchors":None,"metrics":None,"ledger":[],"retained":None,
              "reader":None,"spatial_crossings":None,"a_count":0,"eligible":False,"gain":None,"continuous":None}
    if None in maps:
        return result
    inverse_maps = [inverse(m) for m,_ in maps]
    invertible = [inv is not None for inv in inverse_maps]
    contracts = [satisfies(m,contract) for m,_ in maps]
    local_xy = [[argmap(transform, side.xy[s]) for s in side.states] for transform,side in zip(maps,sides)]
    match = all(local_xy[0][i] == local_xy[1][j] for i,j in seam.pairs)
    reasons = []
    if not all(invertible):
        reasons.append("singular_map")
    if not all(contracts):
        reasons.append("bridge_contract")
    if not match:
        reasons.append("seam_mismatch")
    if any(not s.report["valid_poset"] or
           (s.report["simplex"] is not None and not s.report["simplex"]["independent"]) for s in sides):
        reasons.append("component_contract")
    if not seam.report["faithful"]:
        reasons.append("gluing_bleed")
    if not seam.report["interface_exact"]:
        reasons.append("interface_unsaturated")
    if not seam.report["valid_poset"] or not all(seam.report["order_reflection"]):
        reasons.append("order_extension")
    positions = [set() for _ in range(seam.size)]
    for mapped,xy in zip(seam.maps, local_xy):
        for cls,pt in zip(mapped,xy):
            positions[cls].add(pt)
    anchors = [next(iter(xs)) for xs in positions] if all(len(xs)==1 for xs in positions) else None
    continuous = None
    if (anchors is not None and all(invertible) and
            all(s.report["simplex"] is None or s.report["simplex"]["independent"] for s in sides)):
        continuous = continuous_domain(sides, seam, local_xy, anchors)
        if not continuous["faithful"]:
            reasons.append("continuous_collision")
    if atlas is not None and not atlas["admissible"]:
        reasons.append("atlas_invalid")
    margins = None if anchors is None else measure(anchors)
    laws = ledger(seam.rel,anchors,queries)
    view = reader.read(selected,maps) if reader is not None else None
    crossings = 0
    for (a,b,k,i,j),(c,d,h,u,v) in combinations(seam.draw,2):
        if {a,b}.isdisjoint((c,d)) and crossing(local_xy[k][i],local_xy[k][j],local_xy[h][u],local_xy[h][v]):
            crossings += 1
    def norm(m):
        return max(sum(abs(x) for x in row) for row in m)
    result.update(maps=[token(t) for t in maps], admitted=not reasons, reasons=reasons,
                  checks={"invertible":invertible, "contract":contracts,"seam":match},
                  condition_inf=[None if inv is None else norm(t[0])*norm(inv) for t,inv in zip(maps,inverse_maps)],
                  anchors=anchors,metrics=margins,ledger=laws,continuous=continuous,
                  retained={"barycentric":invertible, "orientation":[det(*m) > 0 for m,_ in maps],
                            "metric":[orthogonal(m) for m,_ in maps]}, reader=view,spatial_crossings=crossings,
                  a_count=sum(row["tier"] == "A" for row in laws),
                  eligible=not reasons and margins is not None and margins["mu"]>0
                  and (view is None or view["depth"] is not None))
    return result


def analyze(spec):
    allowed = {
        "schema", "id", "title", "components", "interface", "interface_equivalence",
        "bridges", "queries", "atlas", "lenses", "couplings", "sequential", "reader",
        "notes", "metadata"
    }
    insist(set(record(spec)) <= allowed, "unknown top-level field")
    insist(field(spec,"schema") == "q81-1", "unknown input schema")
    insist(name(field(spec,"id")), "input id must be nonempty")
    name(field(spec,"title"))
    queries = section(field(spec,"queries"))
    for q in queries:
        option(field(q,"semantic"), ["equality", "order"])
        for op in names(field(q,"native")):
            option(op, ("coordinate_order","coincident","class_equal","edge"))
        switch(field(q,"local"))
        switch(field(q,"external"))
    raw_sides = section(array(field(spec,"components"),2))
    sides = [Boundary(c,queries) for c in raw_sides]
    seam = Seam(sides,spec)
    atlas = chart_atlas(spec["atlas"]) if spec.get("atlas") is not None else None
    lenses = [read_lens(c) for c in section(spec.get("lenses",[]))]
    couplings = [coupled(c,lenses) for c in section(spec.get("couplings",[]))]
    seq = [composed(c,lenses) for c in section(spec.get("sequential",[]))]
    reader = Reader(spec["reader"]) if "reader" in spec else None
    candidates = [bridge(c,sides,seam,queries,reader,atlas) for c in section(field(spec,"bridges"))]
    insist(candidates, "at least one bridge is required")
    first = candidates[0]
    eligible = []
    for c in candidates:
        if c["metrics"] is not None and first["metrics"] is not None:
            baseline_mu = first["metrics"]["mu"]
            mu = c["metrics"]["mu"]
            c["gain"] = {"baseline":first["id"], "ratio":mu/baseline_mu if baseline_mu else None,
                         "from_zero":baseline_mu == 0 and mu>0}
        if c["eligible"]:
            depth = c["reader"]["depth"] if c["reader"] is not None else 0
            eligible.append((c["id"], (c["a_count"], -depth, -c["spatial_crossings"], c["metrics"]["mu"])))
    pareto = [name for name,score in eligible if not any(
        score != other and all(x<=y for x,y in zip(score,other)) for _,other in eligible)]
    best = max((c["metrics"]["mu"] for c in candidates if c["admitted"] and c["metrics"] is not None),
               default=Fraction(0))
    return encoded({"components":[s.report for s in sides], "pushout":seam.report, "affine":seam.affine,
                    "atlas":atlas, "lenses":[law_report(lens) for lens in lenses],"couplings":couplings,
                    "sequential":seq,"candidates":candidates,"pareto":pareto,"intrinsic_condition":1/best if best else None})


def verify(spec,cert):
    """Bind every field to the exact input, with JSON type-sensitive equality."""
    claimed = canonical(cert)
    expected = {"schema":"q81-certificate-1",
                "input_sha256":hashlib.sha256(canonical(spec).encode("utf-8")).hexdigest(),
                "analysis":analyze(spec)}
    return canonical(expected) == claimed


class CertificateMismatch(ValueError):
    pass


def checked(spec,cert):
    if not verify(spec,cert):
        raise CertificateMismatch("certificate digest or complete mathematical report disagrees with independent verification")


def query(spec,cert,requests):
    checked(spec,cert)
    candidates = {c["id"]:c for c in cert["analysis"]["candidates"]}
    couplings = cert["analysis"]["couplings"]
    results = []
    for q in array(requests):
        c = candidates[option(field(q,"candidate"),candidates)]
        xy = vector(field(q,"point"))
        distances = []
        if c["anchors"] is not None:
            for pt in c["anchors"]:
                diff = minus(vector(pt),xy)
                distances.append(dot(diff,diff))
        radius = min(distances, default=None)
        ties = [i for i,d in enumerate(distances) if d == radius]
        row = {"ties":ties, "distance2":None if radius is None else str(radius),
               "selected":ties[0] if len(ties)==1 else None}
        if {"coupling","state","view"}.intersection(q):
            lens = couplings[index(field(q,"coupling"),len(couplings))]["lens"]
            s = index(field(q,"state"),len(lens["states"]))
            v = index(field(q,"view"),len(lens["views"]))
            row["put"] = lens["put"][s][v]
        results.append(row)
    return results


def parse_json(handle):
    def pairs(items):
        ans = dict(items)
        insist(len(items) == len(ans), "duplicate JSON key")
        return ans
    def bad_constant(val):
        raise ValueError("non-JSON numeric constant " + val)
    return json.load(handle, object_pairs_hook=pairs, parse_constant=bad_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", action="store_true")
    parser.add_argument("input")
    parser.add_argument("certificate")
    args = parser.parse_args()
    try:
        with open(args.input, encoding="utf-8") as f:
            spec = parse_json(f)
        with open(args.certificate, encoding="utf-8") as f:
            cert = parse_json(f)
        if args.query:
            output = query(spec,cert,parse_json(sys.stdin))
        else:
            checked(spec,cert)
            output = {"ok":True,"id":spec["id"]}
        print(canonical(output))
        return 0
    except CertificateMismatch as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except (ValueError,OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
