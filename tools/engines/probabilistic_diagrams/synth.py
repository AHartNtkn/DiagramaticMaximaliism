#!/usr/bin/env python3
"""Exact finite probability synthesis. Python stdlib only; no verifier imports."""
import argparse
from collections import deque
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def keys(d, required, optional=()):
    require(isinstance(d, dict), "expected mapping")
    require(set(required) <= d.keys() and d.keys() <= set(required) | set(optional),
            "missing or unknown fields: " + repr(sorted(d)))


def fraction(v):
    require(type(v) is str, "rational must be a canonical string")
    try:
        q = F(v)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational") from exc
    require(str(q) == v, "noncanonical rational: " + v)
    return q


def array(a, nonempty=True):
    require(type(a) is list and (a or not nonempty), "expected nonempty array")
    return a


def vector(a, size=None, probability=False):
    r = [fraction(x) for x in array(a)]
    require(size is None or len(r) == size, "vector dimension mismatch")
    if probability:
        require(min(r) >= 0 and sum(r) == 1, "invalid probability vector")
    return r


def matrix(a, m=None, n=None):
    array(a)
    if n is None:
        n = len(array(a[0]))
    require(m is None or len(a) == m, "matrix row count mismatch")
    return [vector(row, n) for row in a]


def encoded(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {k: encoded(v) for k, v in x.items()}
    if isinstance(x, (tuple, list)):
        return [encoded(v) for v in x]
    return x


def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def minors(a):
    return [a[i][j] * a[k][l] - a[i][l] * a[k][j]
            for i, k in combinations(range(len(a)), 2)
            for j, l in combinations(range(len(a[0])), 2)]


def marginal(joint, a, b, condition=None):
    dims = (len(joint), len(joint[0]), len(joint[0][0]))
    result = [[F(0) for _ in range(dims[b])] for _ in range(dims[a])]
    for xyz in product(*(range(n) for n in dims)):
        if condition is None or xyz[condition[0]] == condition[1]:
            result[xyz[a]][xyz[b]] += joint[xyz[0]][xyz[1]][xyz[2]]
    return result


def table_view(joint, z, orientation):
    a = marginal(joint, 0, 1, None if z is None else (2, z))
    total = sum(map(sum, a), F(0))
    if orientation == "yx":
        a = list(map(list, zip(*a)))
    if total:
        a = [[v / total for v in row] for row in a]
    rows = list(map(sum, a))
    cols = list(map(sum, zip(*a)))
    rects, x = [], F(0)
    if total:
        for i, row in enumerate(a):
            if rows[i]:
                y = F(0)
                for j, area in enumerate(row):
                    h = area / rows[i]
                    rects.append(dict(row=i, col=j, x=x, y=y, width=rows[i], height=h, area=area))
                    y += h
            x += rows[i]
    ms = minors(a) if total else []
    return dict(matrix=a, mass=total, row_sums=rows, col_sums=cols,
                independent=(not any(ms)) if total else None, minors=ms,
                rectangles=rects, null=not bool(total))


def d_separated(edges, a, b, given):
    ancestors = {a, b, *given}
    while True:
        more = {p for p, c in edges if c in ancestors} - ancestors
        if not more:
            break
        ancestors |= more
    graph = {v: set() for v in ancestors}
    for p, c in edges:
        if p in ancestors and c in ancestors:
            graph[p].add(c)
            graph[c].add(p)
    for c in ancestors:
        parents = [p for p, q in edges if q == c and p in ancestors]
        for p, q in combinations(parents, 2):
            graph[p].add(q)
            graph[q].add(p)
    reached, pending = set(), [a]
    while pending:
        v = pending.pop()
        if v in reached or v in given:
            continue
        reached.add(v)
        pending.extend(graph[v] - reached - set(given))
    return b not in reached


def factorizes(joint, edges):
    names = "XYZ"
    dims = (len(joint), len(joint[0]), len(joint[0][0]))
    assignments = list(product(*(range(n) for n in dims)))
    def mass(fixed):
        return sum((joint[t[0]][t[1]][t[2]] for t in assignments
                    if all(t[i] == v for i, v in fixed.items())), F(0))
    for t in assignments:
        reconstructed = F(1)
        for i, v in enumerate(names):
            pa = {names.index(p): t[names.index(p)] for p, c in edges if c == v}
            denominator = mass(pa)
            reconstructed *= mass(pa | {i: t[i]}) / denominator if denominator else 0
        if reconstructed != joint[t[0]][t[1]][t[2]]:
            return False
    return True


def table(s):
    keys(s, ("id", "kind", "joint"), ("title", "dag"))
    raw = array(s["joint"])
    ny, nz = len(array(raw[0])), len(array(raw[0][0]))
    joint = [matrix(layer, ny, nz) for layer in raw]
    require(all(v >= 0 for layer in joint for row in layer for v in row), "negative joint mass")
    require(sum(v for layer in joint for row in layer for v in row) == 1, "joint mass is not 1")
    dims, names = (len(joint), ny, nz), "XYZ"
    cis = []
    for a, b in combinations(range(3), 2):
        c = 3 - a - b
        for conditioned in (False, True):
            strata = []
            for v in range(dims[c]) if conditioned else (None,):
                slab = marginal(joint, a, b, (c, v) if conditioned else None)
                strata.append(dict(given_values=[v] if conditioned else [],
                                   mass=sum(map(sum, slab)), minors=minors(slab)))
            cis.append(dict(a=names[a], b=names[b], given=[names[c]] if conditioned else [],
                            independent=all(not any(t["minors"]) for t in strata if t["mass"]),
                            strata=strata))
    dag = None
    if "dag" in s:
        edges = array(s["dag"], False)
        require(all(type(e) is list and len(e) == 2 and all(type(v) is str and v in ("X", "Y", "Z") for v in e)
                    and e[0] != e[1] for e in edges), "invalid DAG edge")
        require(len(set(map(tuple, edges))) == len(edges), "duplicate DAG edge")
        remaining = set(names)
        while remaining:
            roots = {v for v in remaining if not any(c == v and p in remaining for p, c in edges)}
            require(roots, "DAG has a directed cycle")
            remaining -= roots
        dag = dict(factorizes=factorizes(joint, edges), d_separation=[
            dict(a=q["a"], b=q["b"], given=q["given"],
                 separated=d_separated(edges, q["a"], q["b"], q["given"]),
                 independent=q["independent"]) for q in cis])
    views = [dict(z=z, orientation=o, **table_view(joint, z, o))
             for z in [None] + list(range(nz)) for o in ("xy", "yx")]
    def odds(a):
        return a[0][0] * a[1][1] / (a[0][1] * a[1][0]) if (
            len(a) == len(a[0]) == 2 and all(v > 0 for row in a for v in row)) else None
    marginal_odds = odds(marginal(joint, 0, 1))
    conditional_odds = [odds(marginal(joint, 0, 1, (2, k))) for k in range(nz)]
    positive = [conditional_odds[k] for k in range(nz)
                if sum(map(sum, marginal(joint, 0, 1, (2, k))))]
    defined = marginal_odds is not None and all(o is not None for o in positive)
    direction = 0
    if defined:
        if marginal_odds < 1 and all(o > 1 for o in positive):
            direction = 1
        if marginal_odds > 1 and all(o < 1 for o in positive):
            direction = -1
    return dict(id=s["id"], kind="table", views=views, independences=cis, dag=dag,
                simpson=dict(defined=defined, marginal_odds_ratio=marginal_odds,
                             conditional_odds_ratios=conditional_odds,
                             reversal=bool(direction), direction=direction))


def quantile(mu, nu):
    x, y = [], []
    at = F(0)
    for p in mu:
        x.append((at, at + p))
        at += p
    at = F(0)
    for p in nu:
        y.append((at, at + p))
        at += p
    return [[max(F(0), min(b, d) - max(a, c)) for c, d in y] for a, b in x]


def minimum_cost_flow(mu, nu, cost):
    """Successive shortest residual paths, all capacities and costs rational."""
    m, n = len(mu), len(nu)
    source, sink, size = m + n, m + n + 1, m + n + 2
    graph = [[] for _ in range(size)]
    def add(u, v, cap, weight):
        e = [v, len(graph[v]), cap, weight]
        r = [u, len(graph[u]), F(0), -weight]
        graph[u].append(e)
        graph[v].append(r)
        return e
    for i, p in enumerate(mu):
        add(source, i, p, F(0))
    refs = [[add(i, m + j, F(1), cost[i][j]) for j in range(n)] for i in range(m)]
    for j, p in enumerate(nu):
        add(m + j, sink, p, F(0))
    flow = F(0)
    while flow < 1:
        dist, previous = [None] * size, [None] * size
        dist[source] = F(0)
        for _ in range(size - 1):
            changed = False
            for u, adjacency in enumerate(graph):
                if dist[u] is None:
                    continue
                for eidx, e in enumerate(adjacency):
                    v, _, cap, w = e
                    if cap > 0 and (dist[v] is None or dist[v] > dist[u] + w):
                        dist[v], previous[v], changed = dist[u] + w, (u, eidx), True
            if not changed:
                break
        require(previous[sink] is not None, "transport flow is infeasible")
        amount, v, path = 1 - flow, sink, []
        while v != source:
            require(len(path) < size and previous[v] is not None, "invalid shortest path")
            u, eidx = previous[v]
            path.append((u, eidx))
            amount = min(amount, graph[u][eidx][2])
            v = u
        require(amount > 0, "nonpositive flow augmentation")
        for u, eidx in path:
            e = graph[u][eidx]
            e[2] -= amount
            graph[e[0]][e[1]][2] += amount
        flow += amount
    return [[1 - e[2] for e in row] for row in refs]


def dual_from_support(plan, cost):
    m, n = len(plan), len(plan[0])
    edges = [(i, m + j, cost[i][j]) for i in range(m) for j in range(n)]
    edges += [(m + j, i, -cost[i][j]) for i in range(m) for j in range(n) if plan[i][j] > 0]
    d = [F(0)] * (m + n)
    for iteration in range(m + n):
        changed = False
        for u, v, w in edges:
            if d[v] > d[u] + w:
                d[v], changed = d[u] + w, True
        if not changed:
            break
        require(iteration < m + n - 1, "negative residual cycle: plan not optimal")
    phi, psi = [-v for v in d[:m]], d[m:]
    offset = phi[0]
    return [v - offset for v in phi], [v + offset for v in psi]


def crossings(plan):
    return [dict(i=i, k=k, j=j, l=l) for i, k in combinations(range(len(plan)), 2)
            for j, l in combinations(range(len(plan[0])), 2) if plan[i][l] > 0 and plan[k][j] > 0]


def transport_cost(plan, cost):
    return sum((v * cost[i][j] for i, row in enumerate(plan) for j, v in enumerate(row)), F(0))


def uncross(plan, cost):
    for indices in crossings(plan):
        i, k, j, l = (indices[q] for q in ("i", "k", "j", "l"))
        delta = cost[i][l] + cost[k][j] - cost[i][j] - cost[k][l]
        if delta > 0:
            epsilon = min(plan[i][l], plan[k][j])
            after = [row[:] for row in plan]
            after[i][l] -= epsilon
            after[k][j] -= epsilon
            after[i][j] += epsilon
            after[k][l] += epsilon
            return dict(**indices, epsilon=epsilon, improvement=epsilon * delta, after=after)
    return None


def tight_forest(slack):
    m, n = len(slack), len(slack[0])
    parent = list(range(m + n))
    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    for i in range(m):
        for j in range(n):
            if slack[i][j] == 0:
                a, b = root(i), root(m + j)
                if a == b:
                    return False
                parent[a] = b
    return True


def feasible(plan, mu, nu):
    return all(v >= 0 for row in plan for v in row) and list(map(sum, plan)) == mu and list(map(sum, zip(*plan))) == nu


def transport(s):
    keys(s, ("id", "kind", "x", "y", "mu", "nu", "cost"), ("title", "candidate"))
    x, y = vector(s["x"]), vector(s["y"])
    require(all(a < b for v in (x, y) for a, b in zip(v, v[1:])), "support order must be strict")
    mu, nu = vector(s["mu"], len(x), True), vector(s["nu"], len(y), True)
    cost = matrix(s["cost"], len(x), len(y))
    plan = minimum_cost_flow(mu, nu, cost)
    require(feasible(plan, mu, nu), "solver produced infeasible coupling")
    phi, psi = dual_from_support(plan, cost)
    slack = [[cost[i][j] - phi[i] - psi[j] for j in range(len(y))] for i in range(len(x))]
    require(all(v >= 0 for row in slack for v in row), "dual is infeasible")
    require(all(not plan[i][j] or not slack[i][j] for i in range(len(x)) for j in range(len(y))),
            "duality support equality failed")
    deltas = [dict(i=i, k=k, j=j, l=l, delta=cost[i][l] + cost[k][j] - cost[i][j] - cost[k][l])
              for i, k in combinations(range(len(x)), 2) for j, l in combinations(range(len(y)), 2)]
    strict, weak = all(d["delta"] > 0 for d in deltas), all(d["delta"] >= 0 for d in deltas)
    unique_basis = "strict_monge" if strict else "tight_forest" if tight_forest(slack) else None
    monotone = quantile(mu, nu)
    candidate = None
    if "candidate" in s:
        p = matrix(s["candidate"], len(x), len(y))
        require(feasible(p, mu, nu), "candidate violates transport marginals")
        candidate = dict(plan=p, cost=transport_cost(p, cost), crossings=crossings(p), uncrossing=uncross(p, cost))
    return dict(id=s["id"], kind="transport", plan=plan, phi=phi, psi=psi, slack=slack,
                primal=transport_cost(plan, cost), dual=sum(a*b for a,b in zip(mu,phi)) + sum(a*b for a,b in zip(nu,psi)),
                monge_deltas=deltas, strict_monge=strict, weak_monge=weak, crossings=crossings(plan),
                monotone=monotone, monotone_cost=transport_cost(monotone,cost),
                unique=True if unique_basis else None, uniqueness_basis=unique_basis, candidate=candidate)


def markov(s):
    keys(s, ("id", "kind", "transition", "stationary"), ("title",))
    pi = vector(s["stationary"], probability=True)
    p = matrix(s["transition"], len(pi), len(pi))
    require(all(min(row) >= 0 and sum(row) == 1 for row in p), "transition is not stochastic")
    flux = [[pi[i]*p[i][j] for j in range(len(pi))] for i in range(len(pi))]
    following = list(map(sum, zip(*flux)))
    require(following == pi, "supplied stationary vector is not stationary")
    currents = [[flux[i][j]-flux[j][i] for j in range(len(pi))] for i in range(len(pi))]
    witness = next((dict(i=i,j=j,current=currents[i][j]) for i,j in combinations(range(len(pi)),2)
                    if currents[i][j]), None)
    return dict(id=s["id"],kind="markov",flux=flux,stationary_next=following,
                stationary=True,reversible=witness is None,currents=currents,witness=witness)


def tree_records(s):
    raw = array(s["nodes"])
    nodes = {}
    for n in raw:
        keys(n, ("id", "parent", "prob", "value"))
        require(type(n["id"]) is str and n["id"], "node id must be nonempty string")
        require(n["id"] not in nodes, "duplicate node id")
        require(n["parent"] is None or type(n["parent"]) is str, "invalid parent id")
        nodes[n["id"]] = dict(n, prob=fraction(n["prob"]), value=fraction(n["value"]), children=[])
    roots = [n for n in nodes.values() if n["parent"] is None]
    require(len(roots) == 1, "tree must have exactly one root")
    root = roots[0]
    require(root["prob"] == 1, "root probability must be 1")
    for n in nodes.values():
        if n["parent"] is not None:
            require(n["parent"] in nodes and n["parent"] != n["id"], "invalid tree edge")
            require(n["prob"] > 0, "tree edges need positive probability")
            nodes[n["parent"]]["children"].append(n["id"])
    for n in nodes.values():
        n["children"].sort()
    root["mass"], root["depth"] = F(1), 0
    pending, seen = deque([root]), set()
    while pending:
        n = pending.popleft()
        require(n["id"] not in seen, "tree cycle")
        seen.add(n["id"])
        if n["children"]:
            children = [nodes[k] for k in n["children"]]
            require(sum(c["prob"] for c in children) == 1, "branch probabilities do not sum to 1")
            require(sum(c["prob"]*c["value"] for c in children) == n["value"], "broken martingale fork")
            for c in children:
                c["mass"], c["depth"] = n["mass"]*c["prob"], n["depth"]+1
                pending.append(c)
    require(len(seen) == len(nodes), "disconnected/cyclic tree")
    return [nodes[k] for k in sorted(nodes)]


def cut_state(records, stops):
    byid = {n["id"]: n for n in records}
    root = next(n for n in records if n["parent"] is None)
    pending, selected = [root], []
    while pending:
        n = pending.pop()
        if not n["children"] or n["id"] in stops:
            selected.append(dict(id=n["id"],mass=n["mass"],value=n["value"],moment=n["mass"]*n["value"]))
        else:
            pending.extend(byid[k] for k in n["children"])
    selected.sort(key=lambda n:n["id"])
    total = sum(n["mass"] for n in selected)
    mean = sum(n["moment"] for n in selected)
    return dict(cut=selected,mass=total,mean=mean,initial=root["value"],balanced=total==1 and mean==root["value"])


def tail_rows(s, records):
    if "tail" not in s:
        return None
    t = s["tail"]
    keys(t, ("survival", "initial", "horizon"))
    r, a, horizon = fraction(t["survival"]), fraction(t["initial"]), t["horizon"]
    require(0 < r < 1 and a > 0 and type(horizon) is int and 0 < horizon <= 2**53-1, "invalid tail family")
    require(len(records) == 2*horizon+1, "tail horizon disagrees with finite tree size")
    byid = {n["id"]:n for n in records}
    require(set(byid) == {f"alive_{i}" for i in range(horizon+1)} | {f"dead_{i}" for i in range(1,horizon+1)},
            "tail family node set disagrees")
    for i in range(horizon+1):
        n = byid[f"alive_{i}"]
        require(n["parent"] == (f"alive_{i-1}" if i else None) and n["prob"] == (r if i else 1)
                and n["value"] == a/r**i, "survival tree does not realize tail family")
        if i:
            n = byid[f"dead_{i}"]
            require(n["parent"] == f"alive_{i-1}" and n["prob"] == 1-r and n["value"] == 0,
                    "death branch does not realize tail family")
    return [dict(n=i,tail_mass=r**i,tail_value=a/r**i,tail_moment=a,
                 stopped_mass=1-r**i,stopped_value=F(0),truncated_mean=a,limit_mean=F(0),defect=a)
            for i in range(horizon+1)]


def martingale(s):
    keys(s,("id","kind","nodes"),("title","tail"))
    nodes = tree_records(s)
    byid = {n["id"]:n for n in nodes}
    forks = [dict(id=n["id"],child_mass=sum(byid[k]["mass"] for k in n["children"]),
                  child_moment=sum(byid[k]["mass"]*byid[k]["value"] for k in n["children"]),
                  parent_moment=n["mass"]*n["value"]) for n in nodes if n["children"]]
    levels = [cut_state(nodes,{n["id"] for n in nodes if n["children"] and n["depth"] >= level})
              for level in range(max(n["depth"] for n in nodes)+1)]
    counts = {}
    for n in sorted(nodes,key=lambda n:-n["depth"]):
        counts[n["id"]] = 1 + prod(counts[k] for k in n["children"]) if n["children"] else 1
    root = next(n for n in nodes if n["parent"] is None)
    return dict(id=s["id"],kind="martingale",nodes=nodes,forks=forks,levels=levels,
                cut_count=str(counts[root["id"]]),tail=tail_rows(s,nodes))


def synthesize(source):
    keys(source,("schema","systems"))
    require(source["schema"] == "q78-input-v1", "unsupported input schema")
    systems = array(source["systems"])
    ids, results = set(), []
    handlers = dict(table=table,transport=transport,markov=markov,martingale=martingale)
    for s in systems:
        require(isinstance(s,dict) and type(s.get("id")) is str and s["id"], "invalid system id")
        require(s["id"] not in ids, "duplicate system id")
        ids.add(s["id"])
        require(type(s.get("kind")) is str and s["kind"] in handlers, "unknown system kind")
        require("title" not in s or type(s["title"]) is str, "invalid title")
        results.append(handlers[s["kind"]](s))
    return encoded(dict(schema="q78-certificate-v1",source=source,source_sha256=sha256(canonical(source)).hexdigest(),results=results))


def no_duplicate_keys(pairs):
    d = {}
    for k,v in pairs:
        require(k not in d,"duplicate JSON key")
        d[k] = v
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()
    try:
        source = json.loads(Path(args.input).read_text(encoding="utf-8"),object_pairs_hook=no_duplicate_keys)
        result = synthesize(source)
        Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(dict(ok=True,systems=len(result["results"]),source_sha256=result["source_sha256"])))
    except (ValueError,TypeError,KeyError,IndexError,OSError) as exc:
        print(json.dumps(dict(ok=False,error=str(exc))),file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
