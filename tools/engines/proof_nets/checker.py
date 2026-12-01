#!/usr/bin/env python3
"""Q65 standalone checker. Python standard library only."""
from __future__ import annotations


# ---- Independently implemented mll checker ----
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

# ---- Independently implemented sharing checker ----
"""Independent sharing-graph verifier. All inputs and outputs are JSON values."""
import re as sharing_re


def sharing_assert(test, reason):
    if not test:
        raise ValueError("sharing: " + reason)


def sharing_fields(x, *keys):
    sharing_assert(type(x) is dict and set(x) == set(keys), "expected fields " + str(keys))


def sharing_id(x):
    sharing_assert(type(x) is str and sharing_re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,47}", x),
                   "invalid ID/symbol")


def sharing_eq(a, b):
    # In Python False == 0. In the evidence language these are different JSON values.
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(sharing_eq(x,y) for x,y in zip(a,b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(sharing_eq(v,b[k]) for k,v in a.items())
    return a == b


def sharing_type(t):
    todo, count = [(t,0)], 0
    while todo:
        a, depth = todo.pop()
        count += 1
        sharing_assert(depth <= 24 and count <= 255, "resource limit: type")
        if a != "o":
            sharing_assert(type(a) is list and len(a) == 2, "malformed type")
            todo.extend((child,depth+1) for child in a)


def sharing_signature(sig):
    sharing_assert(type(sig) is dict and len(sig) <= 256, "invalid/over-limit signature")
    for symbol, entry in sig.items():
        sharing_id(symbol)
        sharing_fields(entry, "result", "args")
        args = entry["args"]
        sharing_assert(type(args) is list and len(args) <= 128, "invalid constructor arity")
        for ty in args + [entry["result"]]:
            sharing_type(ty)


def sharing_interpret(g, sig):
    sharing_fields(g, "nodes", "root")
    root, ns = g["root"], g["nodes"]
    sharing_id(root)
    sharing_assert(type(ns) is dict and root in ns and len(ns) <= 192, "invalid/over-limit node map")
    for k in ns:
        sharing_id(k)
    visits, path = {}, set()
    count = 0
    def read(k, binders):
        nonlocal count
        count += 1
        sharing_assert(len(path) < 80 and count <= 8192, "resource limit: tree depth/size")
        sharing_assert(k not in path, "structural cycle")
        sharing_assert(k in ns, "dangling port")
        path.add(k)
        visits[k] = visits.get(k,0) + 1
        n = ns[k]
        sharing_assert(type(n) is dict and type(n.get("ports")) is list, "node/ports malformed")
        ps, tag = n["ports"], n.get("op")
        for child in ps:
            sharing_id(child)
        if tag == "var":
            sharing_fields(n, "op", "binder", "ports")
            b = n["binder"]
            sharing_id(b)
            sharing_assert(not ps and b in binders, "unbound or bypassed binder")
            typ, term = ns[b]["param"], ["var",binders[::-1].index(b)]
        elif tag == "lam":
            sharing_fields(n, "op", "param", "ports")
            sharing_assert(len(ps) == 1, "lambda arity")
            sharing_type(n["param"])
            result, body = read(ps[0], binders + (k,))
            typ, term = [n["param"],result], ["lam",n["param"],body]
        elif tag == "app":
            sharing_fields(n, "op", "ports")
            sharing_assert(len(ps) == 2, "application arity")
            fun_ty, f = read(ps[0], binders)
            arg_ty, a = read(ps[1], binders)
            sharing_assert(type(fun_ty) is list and fun_ty[0] == arg_ty, "bad application domain")
            typ, term = fun_ty[1], ["app",f,a]
        else:
            sharing_assert(tag == "ctor", "unknown node")
            sharing_fields(n, "op", "name", "ports")
            sharing_id(n["name"])
            sharing_assert(n["name"] in sig, "unknown constructor")
            decl = sig[n["name"]]
            sharing_assert(len(ps) == len(decl["args"]), "constructor arity")
            children = []
            for child, expected in zip(ps,decl["args"]):
                ty, t = read(child, binders)
                sharing_assert(ty == expected, "constructor argument type")
                children.append(t)
            typ, term = decl["result"], ["ctor",n["name"],children]
        path.remove(k)
        sharing_type(typ)
        return typ, term
    typ, term = read(root,())
    sharing_assert(set(visits) == set(ns), "unreachable node")
    return typ, term, visits


def sharing_map_tree(term, depth, variable):
    tag = term[0]
    if tag == "var":
        return variable(term[1], depth)
    if tag == "lam":
        return ["lam",term[1],sharing_map_tree(term[2],depth+1,variable)]
    if tag == "ctor":
        return ["ctor",term[1],[sharing_map_tree(c,depth,variable) for c in term[2]]]
    return ["app",*(sharing_map_tree(c,depth,variable) for c in term[1:])]


def sharing_contract(body, argument):
    def substitute(index, depth):
        if index == depth:
            return sharing_map_tree(argument,0,lambda i, own:
                                    ["var",i + depth if i >= own else i])
        return ["var",index - 1 if index > depth else index]
    return sharing_map_tree(body,0,substitute)


def sharing_tree_step(ns, k, at, t):
    if k == at:
        return sharing_contract(t[1][2],t[2])
    ps = ns[k]["ports"]
    if t[0] == "var":
        return t
    if t[0] == "lam":
        return ["lam",t[1],sharing_tree_step(ns,ps[0],at,t[2])]
    if t[0] == "app":
        return ["app",*(sharing_tree_step(ns,p,at,c) for p,c in zip(ps,t[1:]))]
    return ["ctor",t[1],[sharing_tree_step(ns,p,at,c) for p,c in zip(ps,t[2])]]


def sharing_check_move(before, after, move, step, visits):
    ns, out = before["nodes"], after["nodes"]
    sharing_assert(type(move) is dict and move.get("op") in ("copy","beta"), "invalid gesture")
    copying = move["op"] == "copy"
    sharing_fields(move, *(("op","at","port") if copying else ("op","at")))
    at = move["at"]
    sharing_id(at)
    sharing_assert(at in ns, "missing gesture address")
    sharing_fields(step, "move", "clones", "sites")
    sharing_assert(sharing_eq(step["move"],move), "input gesture differs from certificate")
    sharing_assert(sharing_eq(step["sites"],visits[at]), "false number of unfolded sites")
    clones = step["clones"]
    sharing_assert(type(clones) is dict, "clone map must be a map")
    for key, val in clones.items():
        sharing_id(key)
        sharing_id(val)
    binder, argument = None, None
    if copying:
        p = move["port"]
        edges = ns[at]["ports"]
        sharing_assert(type(p) is int and 0 <= p < len(edges), "bad copy port")
        start = edges[p]
        incoming = sum(n["ports"].count(start) for n in ns.values())
        sharing_assert(incoming >= 2, "selected target has no second incoming port")
    else:
        sharing_assert(ns[at]["op"] == "app", "beta requires application")
        binder, argument = ns[at]["ports"]
        sharing_assert(ns[binder]["op"] == "lam", "function is not a lambda")
        start = ns[binder]["ports"][0]

    # Classify the original descendants independently of every claimed clone.
    cone = set()
    def mark(k):
        if k not in cone:
            cone.add(k)
            for child in ns[k]["ports"]:
                mark(child)
    mark(start)
    substituted = {k for k in cone if ns[k]["op"] == "var" and ns[k]["binder"] == binder}
    sharing_assert(clones.keys() == cone - substituted, "wrong clone domain")
    fresh_index = 0
    for key in sorted(clones):
        while ("N%d" % fresh_index) in ns:
            fresh_index += 1
        sharing_assert(clones[key] == "N%d" % fresh_index, "incorrect fresh ID")
        fresh_index += 1
    origins = {new:old for old,new in clones.items()}
    def target(k):
        return argument if k in substituted else clones[k]
    root = before["root"]
    if not copying and root == at:
        root = target(start)
    sharing_assert(root == after["root"], "incorrect successor root")

    # For every reachable successor ID, determine its unique required node
    # record from its origin. Unreachable old IDs must not remain in the map.
    reached = set()
    def audit(k):
        if k in reached:
            return
        reached.add(k)
        if k in origins:
            src = ns[origins[k]]
            node = dict(src, ports=list(map(target,src["ports"])))
            if src["op"] == "var":
                node["binder"] = clones.get(src["binder"],src["binder"])
        else:
            src = ns[k]
            new_ports = []
            for index, old_target in enumerate(src["ports"]):
                redirect = ((k == at and index == move["port"]) if copying else old_target == at)
                new_ports.append(target(start) if redirect else old_target)
            node = dict(src, ports=new_ports)
        sharing_assert(k in out and sharing_eq(out[k],node), "wrong successor node " + k)
        for child in node["ports"]:
            audit(child)
    audit(root)
    sharing_assert(reached == set(out), "wrong successor node domain")


def check_sharing(record):
    sharing_assert(type(record) is dict and record.get("kind") == "sharing", "wrong record kind")
    spec, cert = record.get("input"), record.get("certificate")
    sharing_fields(spec,"graph","signature","actions")
    sharing_fields(cert,"states","steps")
    sig, actions = spec["signature"], spec["actions"]
    sharing_signature(sig)
    ss, steps = cert["states"], cert["steps"]
    sharing_assert(type(actions) is list and len(actions) <= 64, "invalid/over-limit action list")
    sharing_assert(type(ss) is list and type(steps) is list and
                   len(ss) == len(steps)+1 == len(actions)+1, "wrong trace length")
    root_type, old_tree, old_graph, old_visits = None, None, None, None
    for i, state in enumerate(ss):
        sharing_fields(state,"graph","tree")
        g = state["graph"]
        typ, term, visits = sharing_interpret(g,sig)
        sharing_assert(sharing_eq(state["tree"],term), "false unfolded tree")
        if i == 0:
            sharing_assert(sharing_eq(g,spec["graph"]), "initial graph differs from input")
            root_type = typ
        else:
            action = actions[i-1]
            sharing_check_move(old_graph,g,action,steps[i-1],old_visits)
            expected = old_tree
            if action["op"] == "beta":
                expected = sharing_tree_step(old_graph["nodes"],old_graph["root"],action["at"],old_tree)
            sharing_assert(sharing_eq(term,expected), "wrong tree substitution / copy changes unfolding")
            sharing_assert(root_type == typ, "changed root type")
        old_tree, old_graph, old_visits = term, g, visits
    ns = old_graph["nodes"]
    normal = not any(n["op"] == "app" and ns[n["ports"][0]]["op"] == "lam" for n in ns.values())
    return {"kind":"sharing","steps":len(steps),"root_type":root_type,
            "final_nodes":len(ns),"final_normal":normal}


def sharing_view(record, controls):
    sharing_assert(type(controls) is dict, "invalid controls")
    cert = record["certificate"]
    i = controls.get("step",0)
    sharing_assert(type(i) is int and 0 <= i < len(cert["states"]), "state index out of bounds")
    state = cert["states"][i]
    return {"step":i, "root":state["graph"]["root"], "nodes":state["graph"]["nodes"],
            "tree":state["tree"], "next":cert["steps"][i] if i < len(cert["steps"]) else None}

# ---- Independently implemented rewrite checker ----
"""Standalone rewrite verifier. Terms are traversed in their wire-format syntax."""
import json
from collections import Counter, deque


def rewrite_need(truth, message):
    if not truth:
        raise ValueError("rewrite: " + message)


def rewrite_key(value):
    return json.dumps(value, sort_keys=True, separators=(",",":"), ensure_ascii=True)


def rewrite_nodes(t, path=()):
    yield path,t
    if "fun" in t:
        for idx,child in enumerate(t["args"]):
            yield from rewrite_nodes(child,path+(idx,))


def rewrite_term(t, arities):
    rewrite_need(type(t) is dict, "expected term")
    if set(t)=={"var"}:
        rewrite_need(type(t["var"]) is str and t["var"], "bad variable")
        return
    rewrite_need(set(t)=={"fun","args"} and type(t["fun"]) is str and t["fun"]
                 and type(t["args"]) is list, "bad symbol application")
    sym = t["fun"]
    rewrite_need(arities.setdefault(sym,len(t["args"])) == len(t["args"]), "arity conflict")
    for child in t["args"]:
        rewrite_term(child,arities)


def rewrite_validate(src):
    rewrite_need(type(src) is dict and {"domain","rules","termination"} <= set(src)
                 <= {"domain","rules","termination","max_states"}, "bad input")
    d,rules,term = src["domain"],src["rules"],src["termination"]
    rewrite_need(d in ("string","path","term") and type(rules) is list, "bad domain or rule list")
    if "max_states" in src:
        rewrite_need(type(src["max_states"]) is int and src["max_states"]>0, "bad budget")
    rewrite_need(type(term) is dict and set(term)=={"type","weights"} and term["type"]=="positive_weights",
                 "unsupported termination evidence")
    w = term["weights"]
    rewrite_need(type(w) is dict and all(type(s) is str and s and type(v) is int and v>0
                                         for s,v in w.items()), "illegal symbol weights")
    identifiers, alphabet = set(),{}
    for r in rules:
        rewrite_need(type(r) is dict and set(r)=={"id","lhs","rhs"} and type(r["id"]) is str
                     and r["id"] and r["id"] not in identifiers, "invalid or duplicate rule")
        identifiers.add(r["id"])
        measures,coeff = [],[]
        for k in ("lhs","rhs"):
            side = r[k]
            if d == "term":
                rewrite_term(side,alphabet)
                rewrite_need(k!="lhs" or "fun" in side, "variable head")
                nodes = [t for _,t in rewrite_nodes(side)]
                coeff.append(Counter(t["var"] for t in nodes if "var" in t))
                rewrite_need(all(t["fun"] in w for t in nodes if "fun" in t), "missing weight")
                measures.append(sum(1 if "var" in t else w[t["fun"]] for t in nodes))
            else:
                rewrite_need(type(side) is str and (k!="lhs" or side), "invalid rule word")
                alphabet.update(dict.fromkeys(side,0))
                rewrite_need(all(c in w for c in side), "missing letter weight")
                coeff.append(Counter())
                measures.append(sum(w[c] for c in side))
        rewrite_need(all(n<=coeff[0][v] for v,n in coeff[1].items()) and measures[0]>measures[1],
                     "termination inequality failed")
    rewrite_need(w.keys()==alphabet.keys(), "weight signature mismatch")


def rewrite_tag(t, prefix):
    if "var" in t: return {"var":prefix+t["var"]}
    return {"fun":t["fun"],"args":[rewrite_tag(x,prefix) for x in t["args"]]}


def rewrite_inst(t, env):
    if "var" in t: return env.get(t["var"],t)
    return {"fun":t["fun"], "args":[rewrite_inst(x,env) for x in t["args"]]}


def rewrite_mgu(a,b):
    # Lazy bindings, recursively dereferenced only as needed.
    env = {}
    def expand(t):
        if "var" in t:
            return expand(env[t["var"]]) if t["var"] in env else t
        return {"fun":t["fun"],"args":list(map(expand,t["args"]))}
    def solve(s,t):
        s,t = expand(s),expand(t)
        if s == t: return True
        if "var" in t and ("fun" in s or t["var"]>s["var"]):
            s,t = t,s
        if "var" in s:
            if any(u==s for _,u in rewrite_nodes(t)): return False
            env[s["var"]] = t
            return True
        return s["fun"]==t["fun"] and all(solve(x,y) for x,y in zip(s["args"],t["args"]))
    return {v:expand(t) for v,t in env.items()} if solve(a,b) else None


def rewrite_pattern(p,t,mapping):
    if "var" in p:
        v = p["var"]
        if v in mapping: return mapping[v]==t
        mapping[v] = t
        return True
    return "fun" in t and p["fun"]==t["fun"] and all(rewrite_pattern(x,y,mapping)
                                                     for x,y in zip(p["args"],t["args"]))


def rewrite_plug(t,pos,s):
    if not pos: return s
    return {"fun":t["fun"],"args":[rewrite_plug(c,pos[1:],s) if j==pos[0] else c
                                   for j,c in enumerate(t["args"])]}


def rewrite_moves(src, t):
    for r in src["rules"]:
        if src["domain"]=="term":
            for p,u in rewrite_nodes(t):
                env = {}
                if "fun" in u and rewrite_pattern(r["lhs"],u,env):
                    yield r["id"],list(p),rewrite_plug(t,p,rewrite_inst(r["rhs"],env))
        else:
            lhs = r["lhs"]
            i = t.find(lhs)
            while i>=0:
                yield r["id"],i,t[:i]+r["rhs"]+t[i+len(lhs):]
                i = t.find(lhs,i+1)


def rewrite_catalogue(src):
    for a in src["rules"]:
        for b in src["rules"]:
            if src["domain"] == "term":
                outer = rewrite_tag(a["lhs"],"O/")
                inner = rewrite_tag(b["lhs"],"I/")
                for path,u in rewrite_nodes(outer):
                    if "fun" not in u: continue
                    subst = rewrite_mgu(u,inner)
                    if subst is not None:
                        yield a["id"],b["id"],list(path),subst,rewrite_inst(outer,subst)
            else:
                # Embed both lists of labelled positions into one interval; reject clashes.
                for shift in range(len(a["lhs"])):
                    labels = dict(enumerate(a["lhs"]))
                    if any(i in labels and labels[i]!=c for i,c in enumerate(b["lhs"],shift)): continue
                    labels.update(enumerate(b["lhs"],shift))
                    yield a["id"],b["id"],shift,{},"".join(labels[i] for i in range(len(labels)))


def rewrite_step(src,t,step):
    rewrite_need(type(step) is dict and set(step)=={"rule","position","before","after"}
                 and rewrite_key(t)==rewrite_key(step["before"]), "wrong step source or fields")
    for rule,pos,target in rewrite_moves(src,t):
        if rule==step["rule"] and rewrite_key(pos)==rewrite_key(step["position"]):
            rewrite_need(rewrite_key(target)==rewrite_key(step["after"]), "wrong rewrite result")
            return target
    raise ValueError("rewrite: no such match at the recorded position")


def rewrite_reach(src,start,cap=None):
    """Independently compute distances, irreducible descendants and queue completeness."""
    k = rewrite_key(start)
    dist,norm,queue = {k:0},set(),deque([(start,0)])
    exhausted = True
    while queue:
        t,d = queue.popleft()
        children = list(rewrite_moves(src,t))
        if not children: norm.add(rewrite_key(t))
        for _,_,target in children:
            child = rewrite_key(target)
            if child in dist: continue
            if cap is not None and len(dist)==cap:
                exhausted = False
            else:
                dist[child] = d+1
                queue.append((target,d+1))
    return dist,norm,exhausted


def rewrite_check_record(r):
    rewrite_need(type(r) is dict and r.get("kind")=="rewrite", "wrong kind")
    src,cert = r["input"],r["certificate"]
    rewrite_validate(src)
    rewrite_need(type(cert) is dict and set(cert)=={"status","peaks","witness"}, "bad certificate fields")
    catalogue, peaks = list(rewrite_catalogue(src)),cert["peaks"]
    rewrite_need(type(peaks) is list and len(catalogue)==len(peaks), "incomplete critical peak list")
    negative,unknown = [],False
    general = {"outer","inner","at","substitution","source","left","right","outcome","left_steps","right_steps"}
    extras = {"join":{"endpoint"},"disjoint":{"left_states","right_states","left_normal","right_normal"},
              "unknown":set()}
    for i,((a,b,pos,env,root),pk) in enumerate(zip(catalogue,peaks)):
        rewrite_need(type(pk) is dict and pk.get("outcome") in extras
                     and set(pk)==general|extras[pk["outcome"]], "invalid peak fields")
        rewrite_need(rewrite_key([pk[k] for k in ("outer","inner","at","substitution","source")])
                     ==rewrite_key([a,b,pos,env,root]), "incorrect overlap, MGU or source")
        roots,ends = [],[]
        for arm,rule,p in [("left",a,[] if src["domain"]=="term" else 0),("right",b,pos)]:
            step = pk[arm]
            rewrite_need(type(step) is dict and step.get("rule")==rule and
                         rewrite_key(step.get("position"))==rewrite_key(p), "wrong peak leg")
            cur = rewrite_step(src,root,step)
            roots.append(cur)
            rewrite_need(type(pk[arm+"_steps"]) is list, "invalid trace")
            for s in pk[arm+"_steps"]:
                cur = rewrite_step(src,cur,s)
            ends.append(cur)
        if pk["outcome"]=="join":
            rewrite_need(rewrite_key(ends[0])==rewrite_key(ends[1])==rewrite_key(pk["endpoint"]),
                         "open diamond")
        elif pk["outcome"]=="disjoint":
            closures,cost = [],0
            for arm,start,endpoint in zip(("left","right"),roots,ends):
                provided = pk[arm+"_states"]
                rewrite_need(type(provided) is list and provided, "empty descendant list")
                listed = set(map(rewrite_key,provided))
                rewrite_need(len(listed)==len(provided), "duplicate descendant")
                # Bound checking work on adversarially small certificates.
                dist,norm,complete = rewrite_reach(src,start,len(listed))
                rewrite_need(complete and listed==dist.keys(), "incorrect descendant closure")
                closures.append(listed)
                n = rewrite_key(endpoint)
                rewrite_need(n==rewrite_key(pk[arm+"_normal"]) and n in norm, "false normal form")
                size = len(pk[arm+"_steps"])
                rewrite_need(size==min(dist[t] for t in norm), "normal trace is not shortest")
                cost += size
            rewrite_need(closures[0].isdisjoint(closures[1]), "branch descendants intersect")
            negative.append((cost,i))
        else:
            rewrite_need("max_states" in src and not pk["left_steps"] and not pk["right_steps"],
                         "unknown without budget or empty traces")
            left,_,lf = rewrite_reach(src,roots[0],src["max_states"])
            right,_,rf = rewrite_reach(src,roots[1],src["max_states"])
            rewrite_need((not lf or not rf) and left.keys().isdisjoint(right), "unjustified unknown")
            unknown = True
    status = "nonconfluent" if negative else "unknown" if unknown else "confluent"
    witness = min(negative)[1] if negative else None
    rewrite_need(cert["status"]==status and rewrite_key(cert["witness"])==rewrite_key(witness),
                 "incorrect verdict or selected obstruction")
    return {"status":status, "peaks":len(peaks), "witness":witness}


def check_rewrite(record):
    try:
        return rewrite_check_record(record)
    except (TypeError,KeyError,IndexError,RecursionError) as e:
        raise ValueError("rewrite: malformed record or host recursion limit") from e


def rewrite_index(controls, field):
    value = controls.get(field, 0)
    rewrite_need((type(value) is int or type(value) is float and value.is_integer())
                 and abs(value) <= 2**53 - 1, "expected safe integer for " + field)
    return int(value)


def rewrite_view(record, controls):
    rewrite_need(type(controls) is dict, "invalid view controls")
    selected = rewrite_index(controls, "peak")
    advance = rewrite_index(controls, "step")
    cert = record["certificate"]
    peaks = cert["peaks"]
    base = {"status":cert["status"],"count":len(peaks)}
    if not peaks:
        return dict(base,peak=-1,step=0,source=None,left=None,right=None,left_step=None,right_step=None,outcome=None)
    index = max(0,min(selected,len(peaks)-1))
    p = peaks[index]
    step = max(0,min(advance,max(len(p["left_steps"]),len(p["right_steps"]))))
    l,r = ([p[arm],*p[arm+"_steps"]][min(step,len(p[arm+"_steps"]))] for arm in ("left","right"))
    return dict(base,peak=index,step=step,source=p["source"],left=l["after"],right=r["after"],
                left_step=l,right_step=r,outcome=p["outcome"])

# ---- Independently implemented main checker ----
"""Standalone JSON checker CLI and cross-world bundle checks."""
import argparse
import json
from pathlib import Path
import sys


def q65_require(condition, message):
    if not condition:
        raise ValueError(message)


def q65_graph_isomorphic(left, right):
    """Rooted, ordered, typed DAG isomorphism, preserving binding pointers."""
    forward, backward = {}, {}
    pending = [(left["root"], right["root"])]
    while pending:
        a, b = pending.pop()
        if a in forward:
            if forward[a] != b:
                return False
            continue
        if b in backward:
            return False
        forward[a], backward[b] = b, a
        x, y = left["nodes"][a], right["nodes"][b]
        if {k: v for k, v in x.items() if k not in ("ports", "binder")} != {
                k: v for k, v in y.items() if k not in ("ports", "binder")}:
            return False
        if len(x["ports"]) != len(y["ports"]):
            return False
        pending.extend(zip(x["ports"], y["ports"]))
    if len(forward) != len(left["nodes"]) or len(backward) != len(right["nodes"]):
        return False
    return all("binder" not in left["nodes"][a] or
               forward.get(left["nodes"][a]["binder"]) == right["nodes"][b].get("binder")
               for a, b in forward.items())


def q65_beta_normal(tree):
    tag = tree[0]
    if tag == "app":
        return tree[1][0] != "lam" and q65_beta_normal(tree[1]) and q65_beta_normal(tree[2])
    if tag == "lam":
        return q65_beta_normal(tree[2])
    if tag == "ctor":
        return all(q65_beta_normal(child) for child in tree[2])
    return tag == "var"


def q65_check_record(record):
    q65_require(isinstance(record, dict), "record must be a dictionary")
    kind = record.get("kind")
    validators = {"mll": check_mll, "sharing": check_sharing, "rewrite": check_rewrite}
    q65_require(kind in validators, "unknown record kind")
    return validators[kind](record)


def q65_check(document):
    q65_require(isinstance(document, dict), "JSON root must be a dictionary")
    if "schema" not in document:
        summary = q65_check_record(document)
        return {"ok": True, "records": [{"name": document.get("name", "record"),
                                          "kind": document["kind"], "summary": summary}],
                "comparisons": []}
    q65_require(document.get("schema") == "q65-v1", "unsupported schema")
    records = document.get("records")
    q65_require(isinstance(records, list) and len(records) > 0, "empty or malformed record list")
    by_name = {}
    summaries = []
    for record in records:
        q65_require(isinstance(record, dict), "malformed record")
        name = record.get("name")
        q65_require(isinstance(name, str) and name and name not in by_name,
                    "duplicate or invalid record name")
        summaries.append({"name": name, "kind": record.get("kind"), "summary": q65_check_record(record)})
        by_name[name] = record
    comparisons = document.get("comparisons", [])
    q65_require(isinstance(comparisons, list), "malformed comparisons")
    checked = []
    for claim in comparisons:
        q65_require(isinstance(claim, dict) and set(claim) == {
            "left", "right", "same_unfolding", "same_normal_form", "isomorphic"}, "malformed comparison")
        q65_require(claim["left"] in by_name and claim["right"] in by_name, "unknown comparison endpoint")
        a, b = by_name[claim["left"]], by_name[claim["right"]]
        q65_require(a["kind"] == b["kind"] == "sharing", "comparison needs sharing records")
        q65_require(a["input"]["signature"] == b["input"]["signature"], "comparison needs a common typed signature")
        x, y = a["certificate"]["states"], b["certificate"]["states"]
        q65_require(q65_beta_normal(x[-1]["tree"]) and q65_beta_normal(y[-1]["tree"]),
                    "normal-form comparison needs two normal endpoints")
        actual = {"same_unfolding": x[0]["tree"] == y[0]["tree"],
                  "same_normal_form": x[-1]["tree"] == y[-1]["tree"],
                  "isomorphic": q65_graph_isomorphic(x[0]["graph"], y[0]["graph"])}
        for key, value in actual.items():
            q65_require(type(claim[key]) is bool and claim[key] == value, "false sharing comparison: " + key)
        checked.append({**claim, "left_vertices": len(x[0]["graph"]["nodes"]),
                         "right_vertices": len(y[0]["graph"]["nodes"])})
    return {"ok": True, "records": summaries, "comparisons": checked}


def q65_views(document, requests):
    records = document["records"] if "schema" in document else [document]
    by_name = {r.get("name", "record"): r for r in records}
    dispatch = {"mll": mll_view, "sharing": sharing_view, "rewrite": rewrite_view}
    q65_require(isinstance(requests, list), "view requests must be a list")
    views = []
    for request in requests:
        q65_require(isinstance(request, dict) and request.get("record") in by_name, "unknown view record")
        record = by_name[request["record"]]
        controls = request.get("controls", {})
        q65_require(isinstance(controls, dict), "view controls must be a dictionary")
        views.append(dispatch[record["kind"]](record, controls))
    return views


def q65_pairs(pairs):
    result = {}
    for key, value in pairs:
        q65_require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def q65_load(path):
    def reject_constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=q65_pairs,
                      parse_constant=reject_constant)


def q65_main():
    parser = argparse.ArgumentParser(description="Isolated Q65 certificate checker; no sibling imports.")
    parser.add_argument("evidence", help="one record or q65-v1 evidence bundle")
    parser.add_argument("--views", help="JSON list of {record,controls}; checks evidence before returning views")
    args = parser.parse_args()
    try:
        document = q65_load(args.evidence)
        summary = q65_check(document)
        result = q65_views(document, q65_load(args.views)) if args.views else summary
        print(json.dumps(result, sort_keys=True, ensure_ascii=False))
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError, OSError) as error:
        print(json.dumps({"ok": False, "error": str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(q65_main())
