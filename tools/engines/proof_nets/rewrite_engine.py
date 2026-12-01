"""Critical peaks of word/path systems and ordinary first-order term systems."""
from collections import Counter, deque
from copy import deepcopy
from itertools import count


def require(condition, message):
    if not condition:
        raise ValueError(message)


def word_path(word):
    """Source/sink -1/-2 have one port. Token u has an input and an output."""
    labels = dict(enumerate(word))
    nodes = [-1, *labels, -2]
    return {"labels": labels, "wires": list(zip(nodes, nodes[1:]))}


def path_order(graph):
    labels, wires = graph["labels"], graph["wires"]
    require(all(type(v) is int and v >= 0 and isinstance(c, str) and len(c) == 1
                for v, c in labels.items()), "invalid token")
    require(all(len(pair) == 2 and all(type(v) is int for v in pair) for pair in wires),
            "invalid wire")
    successor = dict(wires)
    require(len(successor) == len(wires) == len(labels) + 1 and
            set(successor) == set(labels) | {-1} and
            set(successor.values()) == set(labels) | {-2}, "invalid path ports")
    ordered = []
    v = successor[-1]
    while v != -2 and len(ordered) <= len(labels):
        ordered.append(v)
        v = successor[v]
    require(v == -2 and len(ordered) == len(labels), "detached cycle")
    return ordered


def path_word(graph):
    return "".join(graph["labels"][v] for v in path_order(graph))


def splice_path(graph, at, lhs, rhs):
    order = path_order(graph)
    require(type(at) is int and lhs and 0 <= at <= len(order) - len(lhs), "invalid segment")
    matched = order[at:at+len(lhs)]
    require("".join(graph["labels"][v] for v in matched) == lhs, "path label mismatch")
    boundary_left = -1 if at == 0 else order[at-1]
    boundary_right = -2 if at+len(lhs) == len(order) else order[at+len(lhs)]
    deleted = set(matched)
    labels = {v:c for v,c in graph["labels"].items() if v not in deleted}
    fresh = range(max(graph["labels"], default=-1)+1, max(graph["labels"], default=-1)+1+len(rhs))
    labels.update(zip(fresh, rhs))
    patch = [boundary_left, *fresh, boundary_right]
    wires = [(u,v) for u,v in graph["wires"] if u not in deleted and v not in deleted]
    return {"labels":labels, "wires":wires + list(zip(patch,patch[1:]))}


def read_term(value, signature):
    require(type(value) is dict, "term must be a tagged record")
    if set(value) == {"var"}:
        require(type(value["var"]) is str and value["var"], "invalid variable")
        return value["var"]
    require(set(value) == {"fun","args"} and type(value["fun"]) is str and value["fun"]
            and type(value["args"]) is list, "invalid application")
    name, args = value["fun"], value["args"]
    require(signature.setdefault(name,len(args)) == len(args), "inconsistent arity")
    return (name, tuple(read_term(x,signature) for x in args))


def write_term(term):
    if isinstance(term,str):
        return {"var":term}
    return {"fun":term[0], "args":[write_term(x) for x in term[1]]}


def symbol_counts(term):
    if isinstance(term,str):
        return Counter(), Counter([term])
    syms, variables = Counter([term[0]]), Counter()
    for sub in term[1]:
        child_syms, child_vars = symbol_counts(sub)
        syms.update(child_syms)
        variables.update(child_vars)
    return syms, variables


def prepare(source):
    require(type(source) is dict and {"domain","rules","termination"} <= set(source)
            <= {"domain","rules","termination","max_states"}, "invalid rewrite input fields")
    domain = source["domain"]
    require(domain in ("string","path","term") and type(source["rules"]) is list, "unsupported domain or rules")
    limit = source.get("max_states")
    require("max_states" not in source or type(limit) is int and limit > 0, "invalid max_states")
    evidence = source["termination"]
    require(type(evidence) is dict and set(evidence) == {"type","weights"}
            and evidence["type"] == "positive_weights", "unsupported termination evidence")
    weights = evidence["weights"]
    require(type(weights) is dict and all(type(k) is str and k and type(n) is int and n>0
                                          for k,n in weights.items()), "invalid weights")
    signature, rules = {}, {}
    for rule in source["rules"]:
        require(type(rule) is dict and set(rule)=={"id","lhs","rhs"}, "invalid rule")
        name, lhs, rhs = rule["id"],rule["lhs"],rule["rhs"]
        require(type(name) is str and name and name not in rules, "invalid or duplicate rule id")
        if domain == "term":
            lhs, rhs = read_term(lhs,signature), read_term(rhs,signature)
            require(not isinstance(lhs,str), "variable lhs")
            lsyms,lvars = symbol_counts(lhs)
            rsyms,rvars = symbol_counts(rhs)
        else:
            require(type(lhs) is str and lhs and type(rhs) is str, "invalid word rule")
            lsyms,rsyms,lvars,rvars = Counter(lhs),Counter(rhs),Counter(),Counter()
            signature.update(dict.fromkeys(lhs+rhs,0))
        require(lvars >= rvars, "increasing variable multiplicity")
        require(set(lsyms) | set(rsyms) <= weights.keys(), "missing weight")
        decrease = sum(weights[s]*(lsyms[s]-rsyms[s]) for s in set(lsyms)|set(rsyms))
        require(decrease + lvars.total()-rvars.total() > 0, "rule fails strict weight decrease")
        rules[name] = (lhs,rhs)
    require(weights.keys() == signature.keys(), "weights must cover exactly the rule signature")
    return domain,rules,limit


def rename(term,prefix):
    if isinstance(term,str): return prefix+term
    return term[0],tuple(rename(x,prefix) for x in term[1])


def substitute(term, env):
    if isinstance(term,str): return env.get(term,term)
    return term[0],tuple(substitute(x,env) for x in term[1])


def unify(a,b):
    # Maintain an idempotent substitution by composing each elimination immediately.
    env, pending = {}, [(a,b)]
    while pending:
        a,b = pending.pop()
        a,b = substitute(a,env), substitute(b,env)
        if a == b: continue
        if isinstance(a,str) or isinstance(b,str):
            if not isinstance(a,str) or isinstance(b,str) and a < b:
                a,b = b,a
            if a in symbol_counts(b)[1]: return None
            env = {v:substitute(t,{a:b}) for v,t in env.items()}
            env[a] = b
        else:
            if a[0] != b[0]: return None
            pending.extend(zip(a[1],b[1]))
    return env


def positions(term, pos=()):
    if not isinstance(term,str):
        yield pos,term
        for i,sub in enumerate(term[1]):
            yield from positions(sub,pos+(i,))


def replace(term, pos, new):
    if not pos: return new
    i,*rest = pos
    children = list(term[1])
    children[i] = replace(children[i],rest,new)
    return term[0],tuple(children)


def match(pattern,subject,env):
    if isinstance(pattern,str):
        return env.setdefault(pattern,subject) == subject
    return (not isinstance(subject,str) and pattern[0] == subject[0]
            and all(match(p,t,env) for p,t in zip(pattern[1],subject[1])))


def _add_tree(graph, port, term, ids):
    v = next(ids)
    graph["wires"][port] = v
    if isinstance(term, str):
        graph["labels"][v] = ("var",term,0)
    else:
        f,children = term
        graph["labels"][v] = ("fun",f,len(children))
        for i,c in enumerate(children):
            _add_tree(graph,(v,i),c,ids)


def _term_tree(term):
    graph = {"labels":{}, "wires":{}}
    _add_tree(graph,(-1,0),term,count())
    return graph


def term_tree(value):
    """Encode an ordered finite term with one input per vertex and numbered child ports."""
    return _term_tree(read_term(value,{}))


def _tree_index(graph):
    labels,wires = graph["labels"],graph["wires"]
    ports,arities = {(-1,0)},{}
    for v,(kind,name,arity) in labels.items():
        require(type(v) is int and v>=0 and kind in ("fun","var") and type(name) is str and name
                and type(arity) is int and arity>=0, "invalid tree vertex")
        if kind=="var":
            require(arity==0, "a variable is a leaf")
        else:
            require(arities.setdefault(name,arity)==arity, "inconsistent tree arity")
        ports.update((v,i) for i in range(arity))
    require(set(wires)==ports and all(type(v) is int for v in wires.values())
            and len(wires)==len(labels) and set(wires.values())==set(labels), "invalid tree incidence")
    at = {}
    def visit(port,path):
        v = wires[port]
        kind,name,arity = labels[v]
        term = name if kind=="var" else (name,tuple(visit((v,i),path+(i,)) for i in range(arity)))
        at[path] = (port,v,term)
        return term
    visit((-1,0),())
    require(len(at)==len(labels), "disconnected tree vertex")
    return at


def tree_term(graph):
    return write_term(_tree_index(graph)[()][2])


def _replace_tree(graph,index,pos,result):
    incoming = index[pos][0]
    removed = {v for p,(_,v,_) in index.items() if p[:len(pos)]==pos}
    patch = {"labels":{v:label for v,label in graph["labels"].items() if v not in removed},
             "wires":{port:v for port,v in graph["wires"].items() if v not in removed}}
    _add_tree(patch,incoming,result,count(max(graph["labels"])+1))
    return patch


def splice_tree(graph,position,lhs,rhs):
    """Apply one ranked first-order rule. Vertices outside the redex retain their IDs."""
    index = _tree_index(graph)
    arities = {label:arity for kind,label,arity in graph["labels"].values() if kind=="fun"}
    pattern,output = read_term(lhs,arities),read_term(rhs,arities)
    require(not isinstance(pattern,str) and set(symbol_counts(output)[1])<=set(symbol_counts(pattern)[1]),
            "illegal tree rule")
    require(type(position) in (tuple,list) and all(type(i) is int and i>=0 for i in position)
            and tuple(position) in index, "unknown tree port path")
    pos,env = tuple(position),{}
    require(match(pattern,index[pos][2],env),"tree pattern mismatch")
    return _replace_tree(graph,index,pos,substitute(output,env))


def successors(domain,rules,state):
    if domain == "term":
        tree = _term_tree(state)
        index = _tree_index(tree)
    for name,(lhs,rhs) in rules.items():
        if domain == "term":
            for pos,sub in positions(state):
                env = {}
                if match(lhs,sub,env):
                    patched = _replace_tree(tree,index,pos,substitute(rhs,env))
                    yield name,pos,_tree_index(patched)[()][2]
        else:
            for at in range(len(state)-len(lhs)+1):
                if state.startswith(lhs,at):
                    if domain == "path":
                        result = path_word(splice_path(word_path(state),at,lhs,rhs))
                    else:
                        result = state[:at]+rhs+state[at+len(lhs):]
                    yield name,at,result


def peaks(domain,rules):
    for outer,(la,ra) in rules.items():
        for inner,(lb,rb) in rules.items():
            if domain == "term":
                lhs,rhs = rename(la,"O/"),rename(ra,"O/")
                ilhs,irhs = rename(lb,"I/"),rename(rb,"I/")
                for pos,sub in positions(lhs):
                    env = unify(sub,ilhs)
                    if env is not None:
                        yield (outer,inner,pos,env,substitute(lhs,env),substitute(rhs,env),
                               substitute(replace(lhs,pos,irhs),env))
            else:
                for at in range(len(la)):
                    common = min(len(la)-at,len(lb))
                    if la[at:at+common] == lb[:common]:
                        word = la+lb[common:]
                        if domain == "path":
                            graph = word_path(word)
                            a = path_word(splice_path(graph,0,la,ra))
                            b = path_word(splice_path(graph,at,lb,rb))
                        else:
                            a,b = ra+word[len(la):], word[:at]+rb+word[at+len(lb):]
                        yield outer,inner,at,{},word,a,b


def descendants(domain,rules,start,limit):
    parent,queue,normals = {start:None},deque([start]),[]
    full = True
    while queue:
        state = queue.popleft()
        normal = True
        for name,pos,target in successors(domain,rules,state):
            normal = False
            if target in parent: continue
            if limit is not None and len(parent) >= limit:
                full = False
                continue
            parent[target] = state,name,pos
            queue.append(target)
        if normal: normals.append(state)
    return parent,normals,full


def synthesize(source):
    domain,rules,limit = prepare(source)
    value = write_term if domain == "term" else lambda x:x
    def step(name,pos,start,end):
        return {"rule":name,"position":list(pos) if isinstance(pos,tuple) else pos,
                "before":value(start),"after":value(end)}
    def trace(parent,target):
        backwards = []
        while parent[target] is not None:
            prev,name,pos = parent[target]
            backwards.append(step(name,pos,prev,target))
            target = prev
        return list(reversed(backwards))
    catalogue,obstructions = [],[]
    for outer,inner,pos,env,source_state,a,b in peaks(domain,rules):
        root = () if domain=="term" else 0
        peak = {"outer":outer,"inner":inner,"at":list(pos) if isinstance(pos,tuple) else pos,
                "substitution":{k:write_term(v) for k,v in sorted(env.items())},
                "source":value(source_state),"left":step(outer,root,source_state,a),
                "right":step(inner,pos,source_state,b),"left_steps":[],"right_steps":[]}
        catalogue.append(peak)
        if a == b:
            peak.update(outcome="join",endpoint=value(a))
            continue
        left,ln,lf = descendants(domain,rules,a,limit)
        right,rn,rf = descendants(domain,rules,b,limit)
        endpoint = next((t for t in left if t in right),None)
        if endpoint is not None:
            peak.update(outcome="join",endpoint=value(endpoint),
                        left_steps=trace(left,endpoint),right_steps=trace(right,endpoint))
        elif lf and rf:
            # BFS puts the closest normal form first on each arm.
            peak.update(outcome="disjoint",left_normal=value(ln[0]),right_normal=value(rn[0]),
                        left_states=list(map(value,left)),right_states=list(map(value,right)),
                        left_steps=trace(left,ln[0]),right_steps=trace(right,rn[0]))
            obstructions.append((len(peak["left_steps"])+len(peak["right_steps"]),len(catalogue)-1))
        else:
            peak.update(outcome="unknown")
    status = ("nonconfluent" if obstructions else "unknown" if any(p["outcome"]=="unknown" for p in catalogue)
              else "confluent")
    return {"kind":"rewrite","input":deepcopy(source),"certificate":{
        "status":status,"peaks":catalogue,"witness":min(obstructions)[1] if obstructions else None}}


def demo_inputs():
    def words(domain, mutated=False):
        return {"domain":domain,"rules":[{"id":"A","lhs":"aa","rhs":"b" if mutated else "a"},
                                        {"id":"B","lhs":"ab","rhs":"a"}],
                "termination":{"type":"positive_weights","weights":{"a":1,"b":1}}}
    x = {"var":"x"}
    def f(name, arg): return {"fun":name,"args":[arg]}
    return {"word-join":words("string"),"word-mutation":words("string",True),
            "path-join":words("path"),"term-join":{"domain":"term","rules":[
                {"id":"F","lhs":f("f",f("g",x)),"rhs":f("g",x)},
                {"id":"G","lhs":f("g",f("h",x)),"rhs":f("h",x)},
                {"id":"H","lhs":f("f",f("h",x)),"rhs":f("h",x)}],
                "termination":{"type":"positive_weights","weights":{"f":1,"g":1,"h":1}}}}
