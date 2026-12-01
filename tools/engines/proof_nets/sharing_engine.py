"""Synthesize typed, scope-checked term DAG gestures and their tree unfoldings."""
from copy import deepcopy
import re


def require(value, message):
    if not value:
        raise ValueError(message)


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()),
            "expected fields " + names)


def identifier(value):
    require(type(value) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,47}", value),
            "invalid identifier")


def check_type(type_term, depth=0):
    require(depth <= 24, "resource limit: type depth")
    if type_term == "o":
        return 1
    require(type(type_term) is list and len(type_term) == 2, "invalid type")
    size = 1 + sum(check_type(t, depth + 1) for t in type_term)
    require(size <= 255, "resource limit: type size")
    return size


def check_signature(sig):
    require(type(sig) is dict and len(sig) <= 256, "invalid/over-limit signature")
    for name, decl in sig.items():
        identifier(name)
        fields(decl, "args result")
        require(type(decl["args"]) is list and len(decl["args"]) <= 128, "invalid constructor arity")
        for ty in [decl["result"], *decl["args"]]:
            check_type(ty)


def inspect_graph(g, sig):
    fields(g, "root nodes")
    root, nodes = g["root"], g["nodes"]
    identifier(root)
    require(type(nodes) is dict and root in nodes, "missing root")
    require(len(nodes) <= 192, "resource limit: graph nodes")
    parents = {k: [] for k in nodes}
    for key, n in nodes.items():
        identifier(key)
        require(type(n) is dict and type(n.get("op")) is str, "invalid node")
        op = n["op"]
        extras = {"ctor": " name", "app": "", "lam": " param", "var": " binder"}
        require(op in extras, "unknown node op")
        fields(n, "op ports" + extras[op])
        ports = n["ports"]
        require(type(ports) is list, "ports must be a list")
        if op == "ctor":
            identifier(n["name"])
            require(n["name"] in sig, "undeclared constructor")
            arity = len(sig[n["name"]]["args"])
        elif op == "lam":
            check_type(n["param"])
            arity = 1
        elif op == "var":
            identifier(n["binder"])
            arity = 0
        else:
            arity = 2
        require(len(ports) == arity, "port count mismatch")
        for child in ports:
            identifier(child)
            require(child in nodes, "dangling structural port")
            parents[child].append(key)

    postorder, active, done = [], set(), set()
    def visit(k):
        require(k not in active, "structural cycle")
        if k in done:
            return
        active.add(k)
        for c in nodes[k]["ports"]:
            visit(c)
        active.remove(k)
        done.add(k)
        postorder.append(k)
    visit(root)
    require(len(done) == len(nodes), "unreachable nodes")
    types, depth, size = {}, {}, {}
    for key in postorder:
        n = nodes[key]
        ports, op = n["ports"], n["op"]
        depth[key] = 1 + max((depth[p] for p in ports), default=0)
        size[key] = 1 + sum(size[p] for p in ports)
        require(depth[key] <= 80 and size[key] <= 8192, "resource limit: tree depth/size")
        if op == "ctor":
            decl = sig[n["name"]]
            require([types[c] for c in ports] == decl["args"], "constructor type mismatch")
            ty = decl["result"]
        elif op == "lam":
            ty = [n["param"], types[ports[0]]]
        elif op == "var":
            b = n["binder"]
            require(b in nodes and nodes[b]["op"] == "lam", "dangling/non-lambda binder")
            ty = nodes[b]["param"]
        else:
            fn, arg = (types[c] for c in ports)
            require(type(fn) is list and fn[0] == arg, "application type mismatch")
            ty = fn[1]
        check_type(ty)
        types[key] = ty

    dominators, paths = {}, {}
    for k in reversed(postorder):
        dominators[k] = ({k} if k == root else
                         {k} | set.intersection(*(dominators[p] for p in parents[k])))
        paths[k] = 1 if k == root else sum(paths[p] for p in parents[k])
        if nodes[k]["op"] == "var":
            require(nodes[k]["binder"] in dominators[k], "binder bypassed on a root path")
    return paths, parents, types[root]


def tree(g):
    def walk(k, stack):
        n = g["nodes"][k]
        op, ps = n["op"], n["ports"]
        if op == "var":
            return ["var", stack.index(n["binder"])]
        if op == "lam":
            return ["lam", n["param"], walk(ps[0], (k,) + stack)]
        if op == "app":
            return ["app", walk(ps[0], stack), walk(ps[1], stack)]
        return ["ctor", n["name"], [walk(p, stack) for p in ps]]
    return walk(g["root"], ())


def descendants(nodes, start):
    todo, seen = [start], set()
    while todo:
        k = todo.pop()
        if k not in seen:
            seen.add(k)
            todo.extend(nodes[k]["ports"])
    return seen


def action(g, move, paths, parents):
    require(type(move) is dict and move.get("op") in ("copy", "beta"), "unknown gesture")
    op = move["op"]
    fields(move, "op at port" if op == "copy" else "op at")
    at = move["at"]
    identifier(at)
    root, nodes = g["root"], deepcopy(g["nodes"])
    require(at in nodes, "gesture addresses missing node")
    replacement = {}
    if op == "copy":
        port = move["port"]
        require(type(port) is int and 0 <= port < len(nodes[at]["ports"]), "invalid copy port")
        start = nodes[at]["ports"][port]
        require(len(parents[start]) >= 2, "copy requires multiple incoming structural ports")
    else:
        require(nodes[at]["op"] == "app", "beta requires application")
        binder, arg = nodes[at]["ports"]
        require(nodes[binder]["op"] == "lam", "function port must target lambda")
        start = nodes[binder]["ports"][0]
        replacement = {k: arg for k in descendants(nodes, start)
                       if nodes[k].get("binder") == binder}

    cone = descendants(nodes, start)
    clones, seq = {}, 0
    for k in sorted(cone - replacement.keys()):
        while "N" + str(seq) in nodes:
            seq += 1
        clones[k] = "N" + str(seq)
        seq += 1
    destinations = {**clones, **replacement}
    for old, new in clones.items():
        n = dict(nodes[old], ports=[destinations[c] for c in nodes[old]["ports"]])
        if n["op"] == "var":
            n["binder"] = clones.get(n["binder"], n["binder"])
        nodes[new] = n
    target = destinations[start]
    if op == "copy":
        nodes[at]["ports"][port] = target
    else:
        for p in set(parents[at]):
            nodes[p]["ports"] = [target if c == at else c for c in nodes[p]["ports"]]
        if root == at:
            root = target
    alive = descendants(nodes, root)
    new_graph = {"root":root, "nodes":{k:v for k,v in nodes.items() if k in alive}}
    return new_graph, {"move":deepcopy(move), "clones":clones, "sites":paths[at]}


def synthesize(spec):
    fields(spec, "signature graph actions")
    sig, g, actions = spec["signature"], spec["graph"], spec["actions"]
    check_signature(sig)
    require(type(actions) is list and len(actions) <= 64, "invalid/over-limit trace")
    paths, parents, original_type = inspect_graph(g, sig)
    g = deepcopy(g)
    states, steps = [{"graph":g, "tree":tree(g)}], []
    for move in actions:
        g, evidence = action(g, move, paths, parents)
        paths, parents, root_type = inspect_graph(g, sig)
        require(root_type == original_type, "root type changed")
        states.append({"graph":g, "tree":tree(g)})
        steps.append(evidence)
    return {"kind":"sharing","input":deepcopy(spec),
            "certificate":{"states":states,"steps":steps}}


def demo_inputs():
    sig = {"a":{"args":[],"result":"o"}, "p":{"args":["o","o"],"result":"o"}}
    def n(op, *ports, **d):
        return {"op":op,"ports":list(ports), **d}
    def spec(nodes, root, actions, decl=sig):
        return {"graph":{"root":root,"nodes":nodes}, "signature":deepcopy(decl), "actions":actions}
    def beta(k):
        return {"op":"beta","at":k}
    def split(k, i):
        return {"op":"copy","at":k,"port":i}
    shared = {"pair":n("ctor","apply","apply",name="p"),"apply":n("app","id","a"),
              "id":n("lam","x",param="o"),"x":n("var",binder="id"),"a":n("ctor",name="a")}
    copied = deepcopy(shared)
    copied.update(pair=n("ctor","apply","again",name="p"),
                  again=n("app","id","a"))
    first = {"pair":n("ctor","sub","sub",name="p"),"sub":n("ctor","a","a",name="p"),
             "a":n("ctor",name="a")}
    capture = {"outer":n("lam","apply",param="o"),"apply":n("app","f","z"),
               "f":n("lam","inner",param="o"),"inner":n("lam","varX",param="o"),
               "varX":n("var",binder="f"),"z":n("var",binder="outer")}
    return {"sharing-shared":spec(shared,"pair",[beta("apply")]),
            "sharing-copied":spec(copied,"pair",[beta("apply"),beta("again")]),
            "sharing-first-order":spec(first,"pair",[split("pair",1)]),
            "sharing-capture":spec(capture,"outer",[beta("apply")],{}),
            "sharing-copy-beta":spec(deepcopy(shared),"pair",
                                     [split("pair",1),beta("apply"),beta("N1")])}
