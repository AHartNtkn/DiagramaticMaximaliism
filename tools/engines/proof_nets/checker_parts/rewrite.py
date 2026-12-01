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
