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
