#!/usr/bin/env python3
"""Q68 certificate producer. Algorithms use only the Python standard library.

The producer never imports the independent checker. Source operation tables are
explicit input data; no permutation canonicalization is performed by synthesis.
"""
from collections import deque
from copy import deepcopy
from itertools import combinations, permutations, product
from math import comb, gcd
from pathlib import Path
import argparse
import hashlib
import json


def _base(labels):
    return {"size": len(labels), "labels": list(labels),
            "members": [[i] for i in range(len(labels))]}


def cyclic_ring(n):
    if type(n) is not int or n < 1:
        raise ValueError("positive integer ring size required")
    m = _base([str(i) for i in range(n)])
    m["ops"] = {
        "add": {"arity": 2, "table": [(i+j) % n for i in range(n) for j in range(n)]},
        "mul": {"arity": 2, "table": [(i*j) % n for i in range(n) for j in range(n)]},
        "neg": {"arity": 1, "table": [(-i) % n for i in range(n)]},
        "zero": {"arity": 0, "table": [0]},
        "one": {"arity": 0, "table": [1 % n]},
    }
    return m


def cyclic_group(n):
    if type(n) is not int or n < 1:
        raise ValueError("positive integer group size required")
    m = _base([str(i) for i in range(n)])
    m["ops"] = {
        "mul": {"arity": 2, "table": [(i+j) % n for i in range(n) for j in range(n)]},
        "inv": {"arity": 1, "table": [(-i) % n for i in range(n)]},
        "e": {"arity": 0, "table": [0]},
    }
    return m


def symmetric_group(degree):
    if type(degree) is not int or not 1 <= degree <= 5:
        raise ValueError("explicit symmetric-group generator supports degrees 1..5")
    ps = list(permutations(range(degree)))
    ix = {p: i for i, p in enumerate(ps)}
    m = _base(["("+",".join(str(x) for x in p)+")" for p in ps])
    m["ops"] = {
        "mul": {"arity": 2, "table": [ix[tuple(p[q[i]] for i in range(degree))]
                                         for p in ps for q in ps]},
        "inv": {"arity": 1, "table": [ix[tuple(p.index(i) for i in range(degree))] for p in ps]},
        "e": {"arity": 0, "table": [ix[tuple(range(degree))]]},
    }
    return m


def dihedral_group(rotations):
    if type(rotations) is not int or rotations < 2:
        raise ValueError("at least two rotations required")
    xs = [(a,b) for a in range(rotations) for b in range(2)]
    ix = {x:i for i,x in enumerate(xs)}
    def times(x,y):
        return ((x[0] + (-1 if x[1] else 1)*y[0]) % rotations, (x[1]+y[1]) % 2)
    m = _base([f"r^{a}s^{b}" for a,b in xs])
    m["ops"] = {
        "mul": {"arity":2,"table":[ix[times(x,y)] for x in xs for y in xs]},
        "inv": {"arity":1,"table":[ix[((a if b else -a)%rotations,b)] for a,b in xs]},
        "e": {"arity":0,"table":[0]},
    }
    return m


def finite_circle(n=20):
    """Replace each vertex of the four-point crown by a nonempty chain."""
    if type(n) is not int or n < 4:
        raise ValueError("at least four points required")
    sizes = [n//4 + (i<n%4) for i in range(4)]
    xs = [(b,t) for b in range(4) for t in range(sizes[b])]
    m = _base([f"{'abAB'[b]}:{t}" for b,t in xs])
    m["leq"] = [[int((b==c and t<=u) or (b<2 and c>=2))
                  for c,u in xs] for b,t in xs]
    return m


def modular_lts(lanes=5, phases=6):
    """Independent workflow lanes; the last lane alone can reach bad."""
    if type(lanes) is not int or type(phases) is not int or lanes<2 or phases<2:
        raise ValueError("at least two lanes and two phases required")
    m = _base([f"lane{l}:phase{p}" for l in range(lanes) for p in range(phases)])
    m["edges"] = sorted((l*phases+p,a,t) for l in range(lanes) for p in range(phases)
                         for a,t in [("next",l*phases+min(p+1,phases-1)),
                                     ("reset",l*phases),("idle",l*phases+p)])
    m["edges"] = [list(e) for e in m["edges"]]
    m["observations"] = [sorted([f"phase_{p}"] + (["bad"] if l==lanes-1 and p==phases-1 else []))
                         for l in range(lanes) for p in range(phases)]
    m["must_observations"] = deepcopy(m["observations"])
    m["initial"] = [0]
    return m


def relabel(m, kind, permutation):
    """permutation[i] is the new index of old index i."""
    n=m["size"]
    if sorted(permutation) != list(range(n)):
        raise ValueError("not a permutation")
    inverse=[permutation.index(i) for i in range(n)]
    out=_base([m["labels"][inverse[i]] for i in range(n)])
    if kind in ("group","ring"):
        out["ops"]={}
        for name,op in m["ops"].items():
            arity=op["arity"]
            vals=[]
            for args in product(range(n),repeat=arity):
                index=0
                for a in args:
                    index=index*n+inverse[a]
                vals.append(permutation[op["table"][index]])
            out["ops"][name]={"arity":arity,"table":vals}
    elif kind=="poset":
        out["leq"]=[[m["leq"][inverse[i]][inverse[j]] for j in range(n)] for i in range(n)]
    elif kind=="lts":
        out["edges"]=sorted([permutation[a],act,permutation[b]] for a,act,b in m["edges"])
        out["observations"]=[deepcopy(m["observations"][inverse[i]]) for i in range(n)]
        out["must_observations"]=[deepcopy(m.get("must_observations",m["observations"])[inverse[i]]) for i in range(n)]
        out["initial"]=sorted(permutation[i] for i in m["initial"])
    else:
        raise ValueError("unsupported structure kind")
    return out


def op_value(m, name, *args):
    k=0
    for a in args:
        k=k*m["size"]+a
    return m["ops"][name]["table"][k]


class DisjointSets:
    def __init__(self,n):
        self.parent=list(range(n))

    def find(self,x):
        while self.parent[x]!=x:
            self.parent[x]=self.parent[self.parent[x]]
            x=self.parent[x]
        return x

    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a==b:
            return False
        self.parent[max(a,b)]=min(a,b)
        return True

    def map(self):
        roots=sorted({self.find(i) for i in range(len(self.parent))})
        index={r:i for i,r in enumerate(roots)}
        return [index[self.find(i)] for i in range(len(self.parent))]


def principal_kernel(m,kind,seed):
    n=m["size"]
    if kind=="group":
        e=op_value(m,"e")
        generators={op_value(m,"mul",op_value(m,"mul",g,seed),op_value(m,"inv",g)) for g in range(n)}
        generators |= {op_value(m,"inv",g) for g in list(generators)}
        combine=lambda a,b:op_value(m,"mul",a,b)
    elif kind=="ring":
        e=op_value(m,"zero")
        generators={op_value(m,"mul",op_value(m,"mul",a,seed),b) for a in range(n) for b in range(n)}
        generators |= {op_value(m,"neg",g) for g in list(generators)}
        combine=lambda a,b:op_value(m,"add",a,b)
    else:
        raise ValueError("kernel requires a group or ring")
    found={e}
    pending=deque([e])
    while pending:
        x=pending.popleft()
        for g in generators:
            y=combine(x,g)
            if y not in found:
                found.add(y)
                pending.append(y)
    return frozenset(found)


def kernel_map(m,kind,kernel):
    n=m["size"]
    d=DisjointSets(n)
    name="mul" if kind=="group" else "add"
    for x in range(n):
        for k in kernel:
            d.union(x,op_value(m,name,x,k))
    return d.map()


def algebra_quotient(m,q):
    k=max(q)+1
    blocks=[[i for i,x in enumerate(q) if x==j] for j in range(k)]
    reps=[b[0] for b in blocks]
    out={"size":k,"labels":["{"+",".join(m["labels"][i] for i in b)+"}" for b in blocks],
         "members":[sorted(v for i in b for v in m["members"][i]) for b in blocks],"ops":{}}
    for name,op in m["ops"].items():
        out["ops"][name]={"arity":op["arity"],"table":[q[op_value(m,name,*(reps[i] for i in args))]
                                         for args in product(range(k),repeat=op["arity"])]}
    return out


def algebra_step(m,kind):
    kernels={principal_kernel(m,kind,x) for x in range(m["size"])}
    candidates=[k for k in kernels if len(k)>1]
    if not candidates:
        return None
    kernel=min(candidates,key=lambda k:(len(k),sorted(k)))
    q=kernel_map(m,kind,kernel)
    return algebra_quotient(m,q),{"kind":"congruence","map":q}


def discover_factorization(m,kind):
    n=m["size"]
    kernels={principal_kernel(m,kind,x) for x in range(n)}
    quotients=[]
    for kernel in sorted(kernels,key=lambda k:(len(k),sorted(k))):
        if 1<len(kernel)<n:
            q=kernel_map(m,kind,kernel)
            quotients.append((algebra_quotient(m,q),q))
    possible=[]
    for (a,qa),(b,qb) in combinations(quotients,2):
        if a["size"]*b["size"]==n and len(set(zip(qa,qb)))==n:
            possible.append((a,b,qa,qb))
    if not possible:
        return None
    a,b,qa,qb=min(possible,key=lambda t:(max(t[0]["size"],t[1]["size"]),t[2],t[3]))
    return {"kind":"direct_product","factors":[a,b],"map":[list(x) for x in zip(qa,qb)]}


def beat_step(m):
    n=m["size"]
    leq=m["leq"]
    for x in range(n):
        lower=[i for i in range(n) if i!=x and leq[i][x]]
        upper=[i for i in range(n) if i!=x and leq[x][i]]
        witnesses=[y for y in lower if all(leq[z][y] for z in lower)]
        witnesses += [y for y in upper if all(leq[y][z] for z in upper)]
        if witnesses:
            y=min(witnesses)
            kept=[i for i in range(n) if i!=x]
            ix={old:new for new,old in enumerate(kept)}
            q=[ix[y] if i==x else ix[i] for i in range(n)]
            out={"size":n-1,"labels":[m["labels"][i] for i in kept],
                 "members":[sorted(v for i in range(n) if q[i]==j for v in m["members"][i]) for j in range(n-1)],
                 "leq":[[leq[i][j] for j in kept] for i in kept]}
            return out,{"kind":"beat","map":q,"removed":x,"witness":y}
    return None


def lts_quotient(m,q):
    k=max(q)+1
    blocks=[[i for i,x in enumerate(q) if x==j] for j in range(k)]
    must=m.get("must_observations",m["observations"])
    return {"size":k,
            "labels":["{"+",".join(m["labels"][i] for i in b)+"}" for b in blocks],
            "members":[sorted(v for i in b for v in m["members"][i]) for b in blocks],
            "observations":[sorted(set().union(*(set(m["observations"][i]) for i in b))) for b in blocks],
            "must_observations":[sorted(set.intersection(*(set(must[i]) for i in b))) for b in blocks],
            "edges":[list(t) for t in sorted({(q[a],act,q[b]) for a,act,b in m["edges"]})],
            "initial":sorted({q[i] for i in m["initial"]})}


def is_bisimulation(m,q):
    n=m["size"]
    signatures=[]
    for s in range(n):
        successors=sorted({(act,q[t]) for u,act,t in m["edges"] if u==s})
        signatures.append((tuple(m["observations"][s]),tuple(successors)))
    for a in range(n):
        for b in range(a):
            if q[a]==q[b] and signatures[a]!=signatures[b]:
                return False
    return True


def stable_partition(m,initial_map=None):
    n=m["size"]
    q=initial_map or [0]*n
    while True:
        keys=[]
        for s in range(n):
            keys.append((q[s],tuple(m["observations"][s]),
                         tuple(sorted({(act,q[t]) for u,act,t in m["edges"] if u==s}))))
        indices={}
        new=[]
        for key in keys:
            if key not in indices:
                indices[key]=len(indices)
            new.append(indices[key])
        if new==q:
            return q
        q=new


def lts_step(m):
    n=m["size"]
    transitions={}
    deterministic=True
    for s,a,t in m["edges"]:
        if (s,a) in transitions and transitions[(s,a)]!=t:
            deterministic=False
        transitions[(s,a)]=t
    actions=sorted({a for _,a,_ in m["edges"]})
    candidates=[]
    if deterministic:
        for a,b in combinations(range(n),2):
            d=DisjointSets(n)
            pending=deque([(a,b)])
            valid=True
            while pending and valid:
                x,y=pending.popleft()
                if d.find(x)==d.find(y):
                    continue
                if m["observations"][x]!=m["observations"][y]:
                    valid=False
                    break
                d.union(x,y)
                for action in actions:
                    tx=transitions.get((x,action)); ty=transitions.get((y,action))
                    if (tx is None)!=(ty is None):
                        valid=False
                        break
                    if tx is not None:
                        pending.append((tx,ty))
            if valid:
                q=d.map()
                if max(q)+1<n and is_bisimulation(m,q):
                    candidates.append(q)
    if candidates:
        q=min(candidates,key=lambda v:(-(max(v)+1),v))
    else:
        q=stable_partition(m)
    if max(q)+1==n:
        return None
    return lts_quotient(m,q),{"kind":"bisimulation","map":q}


def reachable(m,initial=None,targets=None):
    pending=deque(m["initial"] if initial is None else initial)
    seen=set(pending)
    while pending:
        x=pending.popleft()
        for s,a,t in m["edges"]:
            if s==x and t not in seen:
                seen.add(t);pending.append(t)
    return sorted(seen) if targets is None else bool(seen & set(targets))


def _first(items):
    return next(iter(items),None)


def producer_ledger(kind,m):
    """Recompute truth from source semantics, independently of checker.py."""
    n=m["size"]
    laws={}
    def law(name,witness):
        laws[name]={"holds":witness is None,"witness":witness}
    if kind=="group":
        mul=lambda a,b:op_value(m,"mul",a,b)
        e=op_value(m,"e")
        law("commutative",_first([a,b] for a in range(n) for b in range(n) if mul(a,b)!=mul(b,a)))
        law("exponent_two",_first([a] for a in range(n) if mul(a,a)!=e))
        law("nontrivial",None if n>1 else [])
    elif kind=="ring":
        mul=lambda a,b:op_value(m,"mul",a,b)
        zero=op_value(m,"zero")
        law("mul_commutative",_first([a,b] for a in range(n) for b in range(n) if mul(a,b)!=mul(b,a)))
        law("no_zero_divisors",_first([a,b] for a in range(n) for b in range(n)
                                     if a!=zero and b!=zero and mul(a,b)==zero))
        nilpotent=None
        for a in range(n):
            if a==zero:
                continue
            value=a
            for k in range(2,n+1):
                value=mul(value,a)
                if value==zero:
                    nilpotent=[a,k]
                    break
            if nilpotent is not None:
                break
        law("reduced",nilpotent)
        law("nontrivial",None if n>1 else [])
    elif kind=="poset":
        leq=m["leq"]
        law("total",_first([a,b] for a in range(n) for b in range(a+1,n) if not leq[a][b] and not leq[b][a]))
        reached={0};pending=[0]
        while pending:
            a=pending.pop()
            for b in range(n):
                if (leq[a][b] or leq[b][a]) and b not in reached:
                    reached.add(b);pending.append(b)
        law("connected",_first([0,b] for b in range(n) if b not in reached))
        least=any(all(leq[a][b] for b in range(n)) for a in range(n))
        greatest=any(all(leq[b][a] for b in range(n)) for a in range(n))
        law("has_least",None if least else [next(b for b in range(n) if not leq[a][b]) for a in range(n)])
        law("has_greatest",None if greatest else [next(b for b in range(n) if not leq[b][a]) for a in range(n)])
    elif kind=="lts":
        successors={a:set() for a in range(n)}
        byaction={a:{} for a in range(n)}
        for s,a,t in m["edges"]:
            successors[s].add(t)
            byaction[s].setdefault(a,set()).add(t)
        law("deterministic",_first([s,a]+sorted(ts)[:2] for s in range(n)
                                  for a,ts in sorted(byaction[s].items()) if len(ts)>1))
        law("deadlock_free",_first([s] for s in range(n) if not successors[s]))
        color=[0]*n
        path=[]
        cycle=None
        def dfs(s):
            nonlocal cycle
            color[s]=1;path.append(s)
            for t in sorted(successors[s]):
                if color[t]==1:
                    cycle=path[path.index(t):]+[t]
                    return True
                if color[t]==0 and dfs(t):
                    return True
            path.pop();color[s]=2
            return False
        for s in range(n):
            if color[s]==0 and dfs(s):
                break
        law("acyclic",cycle)
        pending=deque((s,[s]) for s in sorted(m["initial"]))
        seen=set(m["initial"])
        bad_path=None
        while pending:
            s,path=pending.popleft()
            if "bad" in m["observations"][s] and bad_path is None:
                bad_path=path
            for t in sorted(successors[s]):
                if t not in seen:
                    seen.add(t);pending.append((t,path+[t]))
        law("safe",bad_path)
        law("all_reachable",_first([s] for s in range(n) if s not in seen))
    else:
        raise ValueError("unsupported ledger kind")
    return {"scope":"whole_level","verification_tier":"E","native_membership_tier":"A","laws":laws}


def hasse_edges(m):
    n=m["size"];r=m["leq"]
    return [[a,"≤",b] for a in range(n) for b in range(n) if a!=b and r[a][b]
            and not any(k!=a and k!=b and r[a][k] and r[k][b] for k in range(n))]


def producer_metrics(h):
    levels=h["levels"];kind=h["kind"];n=levels[0]["size"]
    sizes=[m["size"] for m in levels]
    if kind=="group":
        counts=[k*k+k+1 for k in sizes];visible=[k+k*k for k in sizes]
    elif kind=="ring":
        counts=[2*k*k+k+2 for k in sizes];visible=[k+2*k*k for k in sizes]
    elif kind=="poset":
        counts=[k*k for k in sizes];visible=[m["size"]+len(hasse_edges(m)) for m in levels]
    else:
        counts=[3*len(m["edges"])+sum(len(o) for o in m["observations"])+len(m["initial"]) for m in levels]
        visible=[m["size"]+len(m["edges"]) for m in levels]
    blocks={frozenset(b) for m in levels for b in m["members"]}|{frozenset(range(n))}
    depth=max(sum(b<c for c in blocks) for b in blocks)
    max_fiber=max((step["map"].count(j) for step in h["steps"] for j in set(step["map"])),default=1)
    return {"source_size":n,"level_sizes":sizes,"source_table_entries":counts[0],
            "level_table_entries":counts,"visible_marks":visible,"zoom_depth":len(h["steps"]),
            "stored_membership_entries":n*len(levels),"block_tree_nodes":len(blocks),
            "block_tree_edges":len(blocks)-1,"block_tree_depth":depth,"max_fiber_size":max_fiber}


def synthesize(identifier,kind,source):
    if kind not in ("group","ring","poset","lts"):
        raise ValueError("unsupported structure kind")
    h={"id":identifier,"kind":kind,"levels":[deepcopy(source)],"steps":[]}
    while True:
        m=h["levels"][-1]
        if kind in ("group","ring"):
            nxt=algebra_step(m,kind)
        elif kind=="poset":
            nxt=beat_step(m)
        else:
            nxt=lts_step(m)
        if nxt is None:
            break
        target,step=nxt
        h["levels"].append(target);h["steps"].append(step)
    h["ledger"]=[producer_ledger(kind,m) for m in h["levels"]]
    h["metrics"]=producer_metrics(h)
    if kind in ("group","ring"):
        fact=discover_factorization(source,kind)
        if fact is not None:
            h["factorization"]=fact
    return h


def affine_value(expr,n):
    return expr[0]*n+expr[1]


def schematic_counts(kind,parameters,n):
    v={key:affine_value(expr,n) for key,expr in parameters.items()}
    if kind=="rect_shell":
        w,h=v["width"],v["height"]
        return {"width":w,"height":h,"cells":w*h,
                "next_shell":affine_value(parameters["width"],n+1)*affine_value(parameters["height"],n+1)-w*h}
    if kind=="cyclic":
        m=v["modulus"]
        return {"modulus":m,"vertices":m,"arcs":m}
    if kind=="cyclic_product":
        p,q=v["p"],v["q"]
        return {"p":p,"q":q,"vertices":p*q,"arcs":2*p*q}
    if kind=="cube":
        d=v["dimension"]
        return {"dimension":d,"vertices":2**d,"edges":d*2**(d-1)}
    if kind=="path_swaps":
        e,s=v["east"],v["north"]
        return {"east":e,"north":s,"vertices":comb(e+s,e),
                "edges":(e+s-1)*comb(e+s-2,e-1),"dimension":e*s}
    raise ValueError("unsupported schematic kind")


def preview_record(kind,parameters,n):
    counts=schematic_counts(kind,parameters,n)
    raw=json.dumps({"kind":kind,"n":n,"counts":counts},sort_keys=True,separators=(",",":"))
    return {"n":n,"counts":counts,"digest":hashlib.sha256(raw.encode()).hexdigest()}


def schematic(identifier,kind,parameters,n0=1,unit_l_path=False):
    if kind=="rect_shell":
        w=parameters["width"];h=parameters["height"]
        wn=[w[0],w[1]+w[0]];hn=[h[0],h[1]+h[0]]
        pieces=[{"name":"old","x0":[0,0],"x1":w,"y0":[0,0],"y1":h},
                {"name":"right","x0":w,"x1":wn,"y0":[0,0],"y1":h},
                {"name":"top","x0":[0,0],"x1":wn,"y0":h,"y1":hn}]
        cert={"rule":"rect_partition_v1","pieces":pieces,
              "shell_order":"unit_l_path" if unit_l_path else "piece_row_major"}
    else:
        rule,step={"cyclic":("residue_successor_v1","set_injection_replace_wrap"),
                   "cyclic_product":("product_successor_v1","coordinate_set_injections_replace_wraps"),
                   "cube":("cartesian_cube_v1","append_zero_coordinates"),
                   "path_swaps":("ideal_grid_v1","order_ideal_extension")}[kind]
        cert={"rule":rule,"step_type":step}
    return {"id":identifier,"kind":kind,"n0":n0,"parameters":deepcopy(parameters),
            "certificate":cert,"preview":[preview_record(kind,parameters,n) for n in range(n0,13)]}


def refinement_example(m):
    targets=[i for i,o in enumerate(m["observations"]) if "bad" in o]
    if not targets:
        raise ValueError("refinement demo requires a bad target")
    signatures=[tuple(p for p in o if p!="bad") for o in m["observations"]]
    index={}
    q=[]
    for key in signatures:
        if key not in index:
            index[key]=len(index)
        q.append(index[key])
    coarse=lts_quotient(m,q)
    target_classes={q[t] for t in targets}
    queue=deque((s,[s],[]) for s in coarse["initial"])
    visited=set(coarse["initial"])
    trace=None
    while queue:
        s,states,actions=queue.popleft()
        if s in target_classes:
            trace={"states":states,"actions":actions};break
        for u,a,t in sorted(coarse["edges"],key=lambda x:(x[1],x[2])):
            if u==s and t not in visited:
                visited.add(t);queue.append((t,states+[t],actions+[a]))
    if trace is None:
        raise ValueError("no coarse counterexample")
    prefix=sorted(i for i in m["initial"] if q[i]==trace["states"][0])
    prefixes=[prefix]
    for action,block in zip(trace["actions"],trace["states"][1:]):
        prefix=sorted({t for s,a,t in m["edges"] if s in prefix and a==action and q[t]==block})
        prefixes.append(prefix)
    endpoints=sorted(set(prefix)&set(targets))
    if endpoints:
        raise ValueError("coarse trace is concrete; no spurious counterexample")
    split_block=trace["states"][-1]
    split_subset=sorted(t for t in targets if q[t]==split_block)
    splitkeys=[(q[i],i in split_subset) for i in range(m["size"])]
    indices={};seed=[]
    for key in splitkeys:
        if key not in indices:
            indices[key]=len(indices)
        seed.append(indices[key])
    refined_map=stable_partition(m,seed)
    refined=lts_quotient(m,refined_map)
    return {"coarse_map":q,"coarse":coarse,"trace":trace,"targets":targets,
            "prefixes":prefixes,"concrete_endpoints":endpoints,"refined_map":refined_map,
            "refined":refined,"split_block":split_block,"split_subset":split_subset,
            "coarse_reachable":reachable(coarse,targets=target_classes),
            "fine_reachable":reachable(m,targets=targets),
            "refined_reachable":reachable(refined,targets={refined_map[t] for t in targets})}


def pair_warrant(h,step,task,focus):
    q=h["steps"][step]["map"]
    n=len(q)
    if task not in ("coarse_equality","fine_equality"):
        raise ValueError("unsupported pair task")
    cases=[([q[a]==q[b],a==b],q[a]==q[b] if task=="coarse_equality" else a==b)
           for a in range(n) for b in range(n)]
    focus_cues=[q[focus[0]]==q[focus[1]],focus[0]==focus[1]]
    focus_answer=focus_cues[0 if task=="coarse_equality" else 1]
    if not focus_answer:
        raise ValueError("positive-cue warrant requires a true focus answer")
    true=[i for i,c in enumerate(focus_cues) if c]
    minimal=[]
    for k in range(len(true)+1):
        for subset in combinations(true,k):
            if any(set(previous).issubset(subset) for previous in minimal):
                continue
            if all(answer for cues,answer in cases if all(cues[j] for j in subset)):
                minimal.append(list(subset))
    classes=[]
    for j in range(2):
        if not focus_cues[j]:
            classes.append("NotTrue")
        elif all(cues[j] for cues,answer in cases):
            classes.append("Universal")
        elif any(j in subset for subset in minimal):
            classes.append("Discriminative")
        else:
            classes.append("Incidental")
    return {"scope":"finite_ordered_pair_family","case_count":n*n,
            "cue_names":["same_fiber","same_state"],"focus_cues":focus_cues,
            "focus_answer":True,"classes":classes,"minimal_certificates":minimal,
            "layout_eliminable":[False,False],
            "instance_eliminable":[any(not cues[j] for cues,answer in cases) for j in range(2)],
            "semantic_bridge":[all(answer for cues,answer in cases if cues[j]) for j in range(2)]}


def zoom_actions(h,index):
    """Construct a known original index's address in O(number of levels)."""
    if type(index) is not int or not 0<=index<h["levels"][0]["size"]:
        raise ValueError("original index is out of range")
    indices=[index]
    for step in h["steps"]:
        indices.append(step["map"][indices[-1]])
    return [{"type":"hierarchy","id":h["id"]}]+[{"type":"zoom","node":i} for i in reversed(indices[1:])]


def fine_query(h,query):
    """Evaluate exact source queries and return bounded-length viewer addresses.

    The address construction costs O(arity*depth). A graph reachability query
    separately performs a graph search; its computation is not charged as a zoom.
    """
    m=h["levels"][0];n=m["size"];args=query.get("arguments",[])
    if not isinstance(args,list) or any(type(x) is not int or not 0<=x<n for x in args):
        raise ValueError("query arguments must be original indices")
    operation=query.get("operation");relation=query.get("relation")
    if operation is not None:
        if h["kind"] not in ("group","ring") or operation not in m["ops"]:
            raise ValueError("unknown source operation")
        if len(args)!=m["ops"][operation]["arity"]:
            raise ValueError("wrong operation arity")
        value=op_value(m,operation,*args)
        work="indexed operation-table lookup"
    else:
        if len(args)!=2:
            raise ValueError("binary relation query needs two indices")
        a,b=args
        if h["kind"]=="poset" and relation=="leq":
            value=bool(m["leq"][a][b]);work="indexed order-table lookup"
        elif h["kind"]=="lts" and relation=="edge":
            value=[a,query.get("action"),b] in m["edges"];work="exact transition-list scan"
        elif h["kind"]=="lts" and relation=="reachable":
            value=reachable(m,initial=[a],targets=[b]);work="graph search"
        else:
            raise ValueError("unsupported source relation")
    addresses=[zoom_actions(h,x) for x in args]
    return {"hierarchy":h["id"],"source_indices":args,"value":value,"addresses":addresses,
            "zoom_ins":sum(len(address)-1 for address in addresses),"semantic_work":work}


def attach_factor_towers(hierarchies):
    """Append automatically synthesized towers for every discovered factor.

    Each factor's own source indices are rebased to singleton members. The
    parent's coordinate map remains the explicit binding to original indices.
    """
    known={h["id"] for h in hierarchies}
    pending=list(hierarchies)
    for h in pending:
        factorization=h.get("factorization")
        if factorization is None or "hierarchy_ids" in factorization:
            continue
        identifiers=[]
        for j,factor in enumerate(factorization["factors"]):
            identifier=h["id"]+"-factor-"+str(j)
            if identifier in known:
                raise ValueError("factor tower identifier collision")
            known.add(identifier)
            source=deepcopy(factor)
            source["members"]=[[i] for i in range(source["size"])]
            tower=synthesize(identifier,h["kind"],source)
            hierarchies.append(tower);pending.append(tower);identifiers.append(identifier)
        factorization["hierarchy_ids"]=identifiers
    return hierarchies


def development_bundle():
    schematics=[schematic("odd-sum-square","rect_shell",{"width":[1,0],"height":[1,0]},unit_l_path=True),
                schematic("cyclic-even","cyclic",{"modulus":[2,0]}),
                schematic("cyclic-product","cyclic_product",{"p":[1,1],"q":[1,2]}),
                schematic("hypercube","cube",{"dimension":[1,0]}),
                schematic("path-swap-thin","path_swaps",{"east":[1,0],"north":[0,2]})]
    inputs=[("cyclic24","group",cyclic_group(24)),("ring24","ring",cyclic_ring(24)),
            ("ring36","ring",cyclic_ring(36)),("s4","group",symmetric_group(4)),
            ("dihedral24","group",dihedral_group(12)),("finite-circle20","poset",finite_circle(20)),
            ("workflow30","lts",modular_lts(5,6))]
    hierarchies=[synthesize(name,kind,m) for name,kind,m in inputs]
    hierarchies[-1]["refinement"]=refinement_example(inputs[-1][2])
    attach_factor_towers(hierarchies)
    s4=next(h for h in hierarchies if h["id"]=="s4")
    q=s4["steps"][0]["map"]
    a,b=next((a,b) for a in range(len(q)) for b in range(a+1,len(q)) if q[a]==q[b])
    warrants=[]
    for name,step,task,focus in [("coarse-fiber",0,"coarse_equality",[a,b]),
                                 ("fine-fiber",0,"fine_equality",[a,a]),
                                 ("universal-artifact",len(s4["steps"])-1,"fine_equality",[0,0])]:
        warrants.append({"id":name,"hierarchy":"s4","step":step,"task":task,"focus":focus,
                         "claimed":pair_warrant(s4,step,task,focus)})
    return {"schema":"q68-v1","schematics":schematics,"hierarchies":hierarchies,
            "warrants":warrants,
            "deceptions":[{"id":"moser","kind":"moser_power_two","claimed_first_failure":6},
                          {"id":"planar-complete","kind":"complete_graph_planarity","claimed_first_failure":5},
                          {"id":"four-root-prefix","kind":"sample_polynomial_identity",
                           "coefficients":[24,-50,35,-10,1],"tested":[1,2,3,4],"claimed_first_failure":5}]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",default=str(Path(__file__).with_name("certificates.json")))
    parser.add_argument("--input",help="JSON {id,kind,source} for a fresh finite structure")
    parser.add_argument("--query",help="JSON {hierarchy,operation|relation,arguments,action?} for an exact source query")
    parser.add_argument("--bundle",default=str(Path(__file__).with_name("certificates.json")))
    args=parser.parse_args()
    if args.query:
        query=json.loads(args.query)
        bundle=json.loads(Path(args.bundle).read_text())
        h=next((h for h in bundle["hierarchies"] if h["id"]==query.get("hierarchy")),None)
        if h is None:
            parser.error("unknown query hierarchy")
        print(json.dumps(fine_query(h,query),sort_keys=True))
        return
    if args.input:
        source=json.loads(Path(args.input).read_text())
        data={"schema":"q68-v1","schematics":[],"hierarchies":attach_factor_towers([synthesize(source["id"],source["kind"],source["source"])]),"deceptions":[]}
    else:
        data=development_bundle()
    Path(args.output).write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({"written":args.output,"schematics":len(data["schematics"]),"hierarchies":len(data["hierarchies"])}))


if __name__=="__main__":
    main()
