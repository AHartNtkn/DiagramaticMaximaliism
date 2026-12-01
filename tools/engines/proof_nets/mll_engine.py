"""Exhaustive finite unit-free MLL certificate producer."""
from collections import Counter, deque
from copy import deepcopy
from itertools import product
import re


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _id(x):
    return isinstance(x, str) and bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", x))


def _dual(nodes, left, right):
    todo = [(left, right)]
    while todo:
        a, b = todo.pop()
        x, y = nodes[a], nodes[b]
        if x["op"] == y["op"] == "atom":
            if x["name"] != y["name"] or x["pol"] == y["pol"]:
                return False
        elif {x["op"], y["op"]} == {"tensor", "par"}:
            todo.extend([(x["left"], y["left"]), (x["right"], y["right"])])
        else:
            return False
    return True


def _validate(s):
    _need(isinstance(s, dict) and set(s) == {"nodes","axioms","cuts","conclusions"}, "MLL fields")
    for k in ("nodes","axioms","cuts"):
        _need(isinstance(s[k], dict) and all(_id(i) for i in s[k]), "MLL map IDs")
    n = s["nodes"]
    _need(n and isinstance(s["conclusions"],list), "MLL nonempty forest")
    roots = s["conclusions"][:]
    use = Counter()
    atoms = set()
    for i, v in n.items():
        _need(isinstance(v,dict), "MLL formula")
        if v.get("op") == "atom":
            _need(set(v) == {"op","name","pol"} and _id(v["name"]) and v["pol"] in ("+","-"), "MLL atom")
            atoms.add(i)
        else:
            _need(set(v) == {"op","left","right"} and v["op"] in ("tensor","par"), "MLL binary link")
            for j in (v["left"], v["right"]):
                _need(_id(j) and j in n, "MLL premise")
                use[j] += 1
    ax_use = Counter()
    for kind in ("axioms","cuts"):
        for p in s[kind].values():
            _need(isinstance(p,list) and len(p) == 2 and all(_id(j) and j in n for j in p), "MLL endpoint")
            if kind == "cuts":
                roots.extend(p)
            else:
                ax_use.update(p)
    _need(ax_use == Counter(atoms), "MLL axiom incidence")
    _need(all(_id(i) and i in n for i in roots), "MLL root")
    use.update(roots)
    _need(use == Counter(n.keys()), "MLL linear use")
    seen = set()
    todo = list(roots)
    while todo:
        i = todo.pop()
        _need(i not in seen, "MLL repeated formula")
        seen.add(i)
        if i not in atoms:
            todo.extend([n[i]["left"], n[i]["right"]])
    _need(seen == set(n), "MLL formula cycle")
    for link in (s["axioms"],s["cuts"]):
        _need(all(_dual(n,*p) for p in link.values()), "MLL link duality")


def _graph(s, sw):
    edges = {}
    for i, n in s["nodes"].items():
        if n["op"] == "atom":
            continue
        for side, slot in [("L","left"),("R","right")]:
            if n["op"] == "tensor" or sw[i] == side:
                edges[f"prem:{i}:{side}"] = (i,n[slot])
    for kind, prefix in [("axioms","ax:"),("cuts","cut:")]:
        for i,p in s[kind].items():
            edges[prefix+i] = tuple(p)
    adj = {i:[] for i in s["nodes"]}
    for e,(u,v) in sorted(edges.items()):
        adj[u].append((e,v))
        adj[v].append((e,u))
    return edges, adj


def _classes(adj):
    seen = set()
    parts = []
    for root in sorted(adj):
        if root in seen:
            continue
        stack = [root]
        seen.add(root)
        part = []
        while stack:
            u = stack.pop()
            part.append(u)
            for _,v in adj[u]:
                if v not in seen:
                    stack.append(v)
                    seen.add(v)
        parts.append(sorted(part))
    return parts


def _cycle(e, u, v, adj):
    """Take e from u to v, then a shortest path from v to u avoiding e."""
    parent = {v:None}
    q = deque([v])
    while u not in parent and q:
        x = q.popleft()
        for f,y in adj[x]:
            if f != e and y not in parent:
                parent[y] = (x,f)
                q.append(y)
    if u not in parent:
        return None
    x = u
    path_vertices, path_edges = [], []
    while x != v:
        x,f = parent[x]
        path_vertices.append(x)
        path_edges.append(f)
    return [u] + path_vertices[::-1], [e] + path_edges[::-1]


def _scan(s):
    pars = sorted(i for i,n in s["nodes"].items() if n["op"] == "par")
    trees = 0
    cycle = split = None
    for choices in product("LR", repeat=len(pars)):
        sw = dict(zip(pars,choices))
        edges,adj = _graph(s,sw)
        parts = _classes(adj)
        forest = len(edges) == len(adj) - len(parts)
        if len(parts) == 1 and forest:
            trees += 1
        if not forest and (cycle is None or len(cycle["edges"]) > 2):
            for e,(u,v) in sorted(edges.items()):
                walk = _cycle(e,u,v,adj)
                if walk and (cycle is None or len(walk[1]) < len(cycle["edges"])):
                    cycle = dict(kind="cycle", switching=sw, vertices=walk[0], edges=walk[1])
        if len(parts) > 1 and cycle is None:
            for part in parts:
                if split is None or len(part) < len(split["vertices"]):
                    vertices = set(part)
                    internal = sorted(e for e,(u,_) in edges.items() if u in vertices)
                    split = dict(kind="separation",switching=sw,vertices=part,edges=internal)
    return {"switchings":2**len(pars),"trees":trees}, cycle or split


def _reduce(s, selected=None):
    t = deepcopy(s)
    k = min(t["cuts"]) if selected is None else selected
    u,v = t["cuts"].pop(k)
    n = t["nodes"]
    if n[u]["op"] == "atom":
        a,p = next((a,p) for a,p in t["axioms"].items() if u in p)
        m = p[1-p.index(u)]
        _need(m != v,"MLL cyclic axiom/cut pair")
        del t["axioms"][a], n[u], n[m]
        for x in n.values():
            for slot in ("left","right"):
                if x.get(slot) == m:
                    x[slot] = v
        t["conclusions"] = [v if x == m else x for x in t["conclusions"]]
        for p in t["cuts"].values():
            for j,x in enumerate(p):
                if x == m:
                    p[j] = v
        step = dict(rule="axiom",cut=k,axiom=a,removed=[u,m],replacement=v)
    else:
        ten,par = (u,v) if n[u]["op"] == "tensor" else (v,u)
        new = {}
        i = 0
        for slot in ("left","right"):
            while f"r{i}" in s["cuts"] or f"r{i}" in new:
                i += 1
            new[f"r{i}"] = [n[ten][slot],n[par][slot]]
            i += 1
        del n[ten],n[par]
        t["cuts"].update(new)
        step = dict(rule="principal",cut=k,tensor=ten,par=par,new_cuts=new)
    return t,step


def synthesize(data):
    _validate(data)
    states = [deepcopy(data)]
    steps, checks = [], []
    while True:
        s = states[-1]
        audit,w = _scan(s)
        checks.append(audit)
        if w:
            _need(not steps, "MLL invalid reduction result")
            status = "invalid"
            break
        if not s["cuts"]:
            status = "valid"
            break
        t,step = _reduce(s)
        _validate(t)
        states.append(t)
        steps.append(step)
    return dict(kind="mll",input=deepcopy(data),certificate=dict(status=status,states=states,steps=steps,checks=checks,witness=w))


def demo_inputs():
    def make(atom_rows,binary_rows,axs,cuts,concs):
        n = {i:dict(op="atom",name=a,pol=p) for i,a,p in atom_rows}
        n.update({i:dict(op=k,left=l,right=r) for i,k,l,r in binary_rows})
        return dict(nodes=n,axioms={i:[l,r] for i,l,r in axs},cuts={i:[l,r] for i,l,r in cuts},conclusions=concs)
    a = [("a","A","+"),("an","A","-")]
    b = [("b","B","+"),("bn","B","-")]
    ax = [("A","a","an")]
    bx = [("B","b","bn")]
    extra_a = [("aa","A","+"),("aan","A","-")]
    extra_b = [("bb","B","+"),("bbn","B","-")]
    ax4 = ax + bx + [("AA","aa","aan"),("BB","bb","bbn")]
    all_atoms = a+b+extra_a+extra_b
    # The nine axiom edges induce K3,3 after contracting the row and column
    # subtrees; every switching still gives a tree.
    grid_atoms, grid_binary, grid_axioms = [], [], []
    for i,j in product(range(3),repeat=2):
        k = f"{i}{j}"
        grid_atoms.extend([("p"+k,"X"+k,"+"), ("n"+k,"X"+k,"-")])
        grid_axioms.append(("A"+k,"p"+k,"n"+k))
    for i in range(3):
        grid_binary.extend([
            (f"R{i}a","tensor",f"p{i}0",f"p{i}1"),
            (f"R{i}","tensor",f"R{i}a",f"p{i}2"),
            (f"C{i}a","par",f"n0{i}",f"n1{i}"),
            (f"C{i}","par",f"C{i}a",f"n2{i}"),
        ])
    grid_binary.extend([("Ra","tensor","R0","R1"),("R","tensor","Ra","R2"),
                        ("Ca","par","C0","C1"),("C","par","Ca","C2")])
    return {
        "mll_nonplanar":make(grid_atoms,grid_binary,grid_axioms,[],["R","C"]),
        "mll_connected_cycle":make(a,[("T","tensor","a","an")],ax,[],["T"]),
        "mll_separated":make(a+b,[],ax+bx,[],["a","an","b","bn"]),
        "mll_subtle":make(a+b,[("T","tensor","P","a"),("P","par","b","an")],ax+bx,[],["T","bn"]),
        "mll_axiom_cut":make(a+extra_a,[],ax+[("AA","aa","aan")],[("K","a","aan")],["an","aa"]),
        "mll_principal":make(all_atoms,[("T","tensor","a","b"),("P","par","aan","bbn"),("U","tensor","aa","bb")],
                             ax4,[("K","T","P")],["an","bn","U"]),
        "mll_independent":make(all_atoms,[("T","tensor","aa","bb")],ax4,[("K","a","aan"),("J","b","bbn")],["an","bn","T"]),
    }
