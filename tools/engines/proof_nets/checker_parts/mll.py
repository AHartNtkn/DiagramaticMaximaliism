"""MLL verifier. All edge endpoints and formula types are reconstructed."""
import collections
import itertools
import json
import re


def mll_require(ok, message):
    if not ok:
        raise ValueError("MLL: " + message)


def mll_same(a,b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def mll_identifier(x):
    return type(x) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", x) is not None


def mll_structure(s):
    mll_require(type(s) is dict and s.keys() == {"nodes","axioms","cuts","conclusions"}, "state fields")
    nodes = s["nodes"]
    for table in [nodes,s["cuts"],s["axioms"]]:
        mll_require(type(table) is dict and all(map(mll_identifier, table)), "link table")
    mll_require(bool(nodes) and type(s["conclusions"]) is list, "forest or boundary")
    used = {}
    atoms = set()
    def take(i,site):
        mll_require(mll_identifier(i) and i in nodes and i not in used,"formula usage")
        used[i] = site
    for i,f in nodes.items():
        mll_require(type(f) is dict, "node record")
        if f.get("op") == "atom":
            mll_require(f.keys() == {"op","name","pol"} and mll_identifier(f["name"])
                        and f["pol"] in ("-","+"), "literal")
            atoms.add(i)
        else:
            mll_require(f.keys() == {"op","left","right"} and f["op"] in ("par","tensor"),"connective")
            take(f["left"],i)
            take(f["right"],i)
    for i in s["conclusions"]:
        take(i,None)
    for p in s["cuts"].values():
        mll_require(type(p) is list and len(p)==2,"cut arity")
        for i in p:
            take(i,None)
    mll_require(used.keys() == nodes.keys(), "unused node")
    # Leaf-to-root evaluation assigns a signed type code. Sign reversal is duality.
    paired = set()
    for p in s["axioms"].values():
        mll_require(type(p) is list and len(p)==2,"axiom arity")
        for i in p:
            mll_require(mll_identifier(i) and i in atoms and i not in paired, "axiom incidence")
            paired.add(i)
    mll_require(paired == atoms, "unpaired literal")
    intern, types = {}, {}
    ready = list(atoms)
    seen_premise = set()
    while ready:
        i = ready.pop()
        f = nodes[i]
        if i in atoms:
            k,sign = ("atom",f["name"]), 1 if f["pol"]=="+" else -1
        else:
            sign = 1 if f["op"] == "tensor" else -1
            k = ("tensor",sign*types[f["left"]],sign*types[f["right"]])
        types[i] = sign * intern.setdefault(k,len(intern)+1)
        parent = used[i]
        if parent is not None:
            if parent in seen_premise:
                ready.append(parent)
            else:
                seen_premise.add(parent)
    mll_require(types.keys() == nodes.keys(), "cyclic formula relation")
    for table in (s["axioms"],s["cuts"]):
        for l,r in table.values():
            mll_require(types[l] == -types[r],"nondual link")


def mll_boundary(s):
    """Ordered prefix words are injective for these fixed-arity constructors."""
    word = []
    stack = s["conclusions"][::-1]
    while stack:
        f = s["nodes"][stack.pop()]
        if f["op"] == "atom":
            word.append(("atom",f["name"],f["pol"]))
        else:
            word.append((f["op"],))
            stack.extend([f["right"],f["left"]])
    return word


def mll_edges(s,choice):
    links = []
    for k, (u,v) in s["axioms"].items():
        links.append(dict(id="ax:"+k,u=u,v=v))
    for k, (u,v) in s["cuts"].items():
        links.append(dict(id="cut:"+k,u=u,v=v))
    for u,formula in s["nodes"].items():
        for slot,side in (("left","L"),("right","R")):
            if formula["op"] == "tensor" or (formula["op"] == "par" and choice[u]==side):
                links.append(dict(id=f"prem:{u}:{side}",u=u,v=formula[slot]))
    return sorted(links,key=lambda e:e["id"])


def mll_diagnostic(s,links):
    parent = {i:i for i in s["nodes"]}
    def root(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u
    acyclic = True
    for edge in links:
        i,j = root(edge["u"]),root(edge["v"])
        if i == j:
            acyclic = False
        else:
            parent[i]=j
    classes = {}
    for i in sorted(parent):
        classes.setdefault(root(i),[]).append(i)
    parts = sorted(classes.values())
    return dict(connected=len(parts)==1,acyclic=acyclic,components=parts)


def mll_short_cycle(nodes,links):
    neighbours = {u:[] for u in nodes}
    for e in links:
        k,l,r = e["id"],e["u"],e["v"]
        neighbours[l].append((k,r))
        neighbours[r].append((k,l))
    best = None
    for e in links:
        k,l,r = e["id"],e["u"],e["v"]
        # Distances to l in the graph with exactly the selected edge deleted.
        d = {l:0}
        layer = [l]
        while layer and r not in d:
            new = []
            for u in layer:
                for h,v in neighbours[u]:
                    if h != k and v not in d:
                        new.append(v)
                        d[v] = 1+d[u]
            layer = new
        if r not in d or (best is not None and 1+d[r] >= len(best[1])):
            continue
        vs,es = [l],[k]
        cursor = r
        while cursor != l:
            vs.append(cursor)
            h,cursor = min((h,v) for h,v in neighbours[cursor]
                           if h != k and d.get(v) == d[cursor]-1)
            es.append(h)
        best = vs,es
    return best


def mll_audit(s):
    pars = sorted(i for i,v in s["nodes"].items() if v["op"]=="par")
    trees, count = 0,0
    cycle, separation = None,None
    for seq in itertools.product(("L","R"),repeat=len(pars)):
        choice = dict(zip(pars,seq))
        es = mll_edges(s,choice)
        d = mll_diagnostic(s,es)
        count += 1
        if d["connected"] and d["acyclic"]:
            trees += 1
            continue
        if not d["acyclic"]:
            walk = mll_short_cycle(s["nodes"],es)
            if cycle is None or len(walk[1]) < len(cycle["edges"]):
                cycle = dict(kind="cycle",switching=choice,vertices=walk[0],edges=walk[1])
        if not d["connected"]:
            c = min(d["components"],key=lambda part:(len(part),part))
            if separation is None or len(c) < len(separation["vertices"]):
                side = set(c)
                separation = dict(kind="separation",switching=choice,vertices=c,
                                  edges=[e["id"] for e in es if e["u"] in side and e["v"] in side])
    return dict(switchings=count,trees=trees),cycle or separation


def mll_witness(s,w):
    mll_require(type(w) is dict and w.keys() == {"kind","switching","vertices","edges"}, "witness fields")
    pars = {i for i,f in s["nodes"].items() if f["op"] == "par"}
    sw = w["switching"]
    mll_require(type(sw) is dict and sw.keys() == pars and all(x in ("L","R") for x in sw.values()),
                "incomplete switching")
    vs,es = w["vertices"],w["edges"]
    active = {e["id"]:{e["u"],e["v"]} for e in mll_edges(s,sw)}
    mll_require(type(vs) is list and all(mll_identifier(v) and v in s["nodes"] for v in vs)
                and len(vs)==len(set(vs)), "repeated or unknown witness vertex")
    mll_require(type(es) is list and all(type(e) is str and e in active for e in es)
                and len(es)==len(set(es)), "repeated or inactive witness edge")
    if w["kind"] == "cycle":
        mll_require(len(vs) == len(es) and len(es) >= 2, "cycle length")
        for i,k in enumerate(es):
            mll_require(active[k] == {vs[i],vs[(i+1)%len(vs)]}, "wrong cycle incidence")
    else:
        side = set(vs)
        mll_require(w["kind"] == "separation" and side and len(side) < len(s["nodes"]), "empty separation")
        mll_require(all(ends <= side or ends.isdisjoint(side) for ends in active.values()), "boundary edge")
        mll_require(set(es) == {e for e,ends in active.items() if ends <= side}, "internal edge list")


def mll_step(before,after,step):
    cuts,atoms,nodes = before["cuts"],before["axioms"],before["nodes"]
    mll_require(bool(cuts) and type(step) is dict,"step with no redex")
    k = min(cuts)
    a,b = cuts[k]
    other_cuts = {i:p for i,p in cuts.items() if i != k}
    if nodes[a]["op"] == "atom":
        ax = next(i for i,p in atoms.items() if a in p)
        mate, = [x for x in atoms[ax] if x != a]
        mll_require(mate != b,"isolated axiom-cut cycle")
        claim = dict(rule="axiom",cut=k,axiom=ax,removed=[a,mate],replacement=b)
        mll_require(mll_same(step,claim),"axiom redex evidence")
        def redirect(x):
            return b if x == mate else x
        mll_require(after["axioms"] == {i:p for i,p in atoms.items() if i != ax}, "axiom residue")
        mll_require(after["nodes"].keys() == nodes.keys()-{a,mate}, "axiom-cut formula residue")
        for i,f in after["nodes"].items():
            original = nodes[i]
            expected = {key:redirect(value) if key in ("left","right") else value
                        for key,value in original.items()}
            mll_require(f == expected,"axiom-cut premise transport")
        mll_require(after["conclusions"] == list(map(redirect,before["conclusions"])), "axiom-cut boundary transport")
        mll_require(after["cuts"] == {i:list(map(redirect,p)) for i,p in other_cuts.items()},"axiom-cut endpoint transport")
    else:
        x,y = (a,b) if nodes[a]["op"]=="tensor" else (b,a)
        mll_require(after["nodes"] == {i:f for i,f in nodes.items() if i not in (x,y)} and
                    after["axioms"] == atoms and after["conclusions"] == before["conclusions"], "principal residue")
        fresh = (f"r{j}" for j in itertools.count() if f"r{j}" not in cuts)
        child = {next(fresh):[nodes[x][slot],nodes[y][slot]] for slot in ("left","right")}
        mll_require(after["cuts"] == {**other_cuts,**child}, "principal residual cuts")
        mll_require(mll_same(step,dict(rule="principal",cut=k,tensor=x,par=y,new_cuts=child)), "principal redex evidence")


def check_mll(record):
    mll_require(type(record) is dict and record.get("kind")=="mll" and "input" in record,"record")
    mll_structure(record["input"])
    cert = record.get("certificate")
    mll_require(type(cert) is dict and cert.keys()=={"status","states","steps","checks","witness"},"certificate fields")
    st, steps, checks = cert["states"],cert["steps"],cert["checks"]
    mll_require(all(type(x) is list for x in (st,steps,checks)) and st and len(st)==len(checks)==len(steps)+1,"trace shape")
    mll_require(mll_same(st[0],record["input"]), "source state")
    boundary = mll_boundary(st[0])
    for i,state in enumerate(st):
        mll_structure(state)
        mll_require(mll_boundary(state)==boundary, "boundary types")
        check,w = mll_audit(state)
        mll_require(mll_same(checks[i],check),"switching audit")
        if w is not None:
            mll_witness(state,cert["witness"])
            mll_require(len(st)==1 and cert["status"]=="invalid" and mll_same(w,cert["witness"]), "minimal switched witness")
            return dict(status="invalid",states=1,steps=0,witness=w["kind"])
        if i:
            mll_step(st[i-1],state,steps[i-1])
    mll_require(cert["status"]=="valid" and cert["witness"] is None and not st[-1]["cuts"],"cut-free valid conclusion")
    return dict(status="valid",states=len(st),steps=len(steps),witness=None)


def mll_view(record,controls):
    cert = record["certificate"]
    step = controls.get("step",0)
    mll_require(type(step) is int and 0 <= step < len(cert["states"]),"view step")
    s = cert["states"][step]
    pars = {i for i,f in s["nodes"].items() if f["op"]=="par"}
    supplied = controls.get("switching",{})
    mll_require(type(supplied) is dict and supplied.keys() <= pars and
                all(v in ("L","R") for v in supplied.values()), "view switching")
    sw = {i:supplied.get(i,"L") for i in sorted(pars)}
    edges = mll_edges(s,sw)
    w = cert["witness"]
    return dict(step=step,switching=sw,nodes=sorted(s["nodes"]),edges=edges,
                diagnostic=mll_diagnostic(s,edges),highlight=w if step==0 and w and w["switching"]==sw else None)
