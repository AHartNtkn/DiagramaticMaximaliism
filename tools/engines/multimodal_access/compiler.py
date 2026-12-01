#!/usr/bin/env python3
"""Exact finite multi-modality compiler. Python standard library only."""
import argparse
import copy
import hashlib
import heapq
import itertools
import json
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

SCOPE = {
    "mathematical": "Exact finite declared states, native calls, projections, costs, candidate layouts, and guarded edits.",
    "empirical_assumptions": [],
    "empirical_claims": [],
    "optimality_domain": "Declared repaired layouts; per-task worst-case costs summed with fresh starts.",
    "bridge_domain": "Canonical full structured editing views, not projected viewport observations."
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key: " + key)
        result[key] = value
    return result


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                      parse_float=lambda _: (_ for _ in ()).throw(ValueError("floats are not exact inputs")),
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite JSON number")))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def numeric(x):
    require(type(x) is int or isinstance(x, Fraction), "expected exact number, not Boolean")
    return Fraction(x)


def integer(x):
    q = numeric(x)
    require(q.denominator == 1, "expected integral value")
    return q.numerator


def boolean(x):
    require(type(x) is bool, "expected Boolean")
    return x


def semantic_json(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else {"rational": rational(value)}
    if isinstance(value, list):
        return [semantic_json(x) for x in value]
    return value


def rational(value):
    q = numeric(value)
    return f"{q.numerator}/{q.denominator}"


def equal(a, b):
    return canonical(semantic_json(a)) == canonical(semantic_json(b))


def validate_semantic_constant(value):
    if type(value) is dict:
        require(set(value)=={"rational"} and type(value["rational"]) is str,"invalid semantic rational")
        try: q=Fraction(value["rational"])
        except (ValueError,ZeroDivisionError) as exc: raise ValueError("invalid semantic rational") from exc
        require(value["rational"]==rational(q) and q.denominator!=1,"noncanonical semantic rational")
    elif type(value) is list:
        for item in value: validate_semantic_constant(item)
    else:
        require(value is None or type(value) in (bool,int,str),"invalid semantic constant")


def evaluate(expr, state):
    if not isinstance(expr, list):
        require(expr is None or type(expr) in (int, bool, str), "invalid literal")
        return expr
    require(expr and isinstance(expr[0], str), "invalid expression")
    op, args = expr[0], expr[1:]
    if op == "var":
        require(len(args) == 1 and isinstance(args[0], str) and args[0] in state, "unknown variable")
        return state[args[0]]
    if op == "rat":
        require(len(args) == 2 and all(type(a) is int for a in args) and args[1] > 0, "invalid rational")
        return Fraction(*args)
    if op == "if":
        require(len(args) == 3, "if arity")
        return evaluate(args[1] if boolean(evaluate(args[0], state)) else args[2], state)
    vals = [evaluate(a, state) for a in args]
    if op == "list":
        return vals
    if op in ("eq", "ne", "lt", "le", "sub", "div", "mod", "xor"):
        require(len(vals) == 2, "binary arity")
        a, b = vals
        if op == "eq": return equal(a, b)
        if op == "ne": return not equal(a, b)
        if op == "xor": return boolean(a) != boolean(b)
        a, b = numeric(a), numeric(b)
        if op == "lt": return a < b
        if op == "le": return a <= b
        if op == "sub": return a - b
        if op == "div":
            require(b != 0, "division by zero")
            return a / b
        if op == "mod":
            a, b = integer(a), integer(b)
            require(b > 0, "mod divisor must be positive")
            return a % b
    if op == "not":
        require(len(vals) == 1, "not arity")
        return not boolean(vals[0])
    if op in ("and", "or"):
        bs = [boolean(x) for x in vals]
        return all(bs) if op == "and" else any(bs)
    if op in ("add", "mul", "min", "max"):
        ns = [numeric(x) for x in vals]
        if op == "add": return sum(ns, Fraction(0))
        if op == "mul": return math.prod(ns, start=Fraction(1))
        require(ns, "min/max need arguments")
        return min(ns) if op == "min" else max(ns)
    raise ValueError("unknown operation: " + op)


def expression_syntax(expr, variables):
    if not isinstance(expr, list):
        require(expr is None or type(expr) in (int, bool, str), "invalid expression literal")
        return
    require(expr and type(expr[0]) is str, "empty expression")
    op, args = expr[0], expr[1:]
    if op == "var":
        require(len(args) == 1 and type(args[0]) is str and args[0] in variables, "unknown variable")
        return
    if op == "rat":
        require(len(args) == 2 and all(type(x) is int for x in args) and args[1] > 0, "invalid rat")
        return
    arities = {"if":3,"not":1,"eq":2,"ne":2,"lt":2,"le":2,"sub":2,"div":2,"mod":2,"xor":2}
    require(op in set(arities) | {"add","mul","min","max","and","or","list"}, "unknown expression opcode")
    if op in arities: require(len(args) == arities[op], "expression arity")
    if op in ("min","max"): require(len(args)>0, "empty extremum")
    for a in args: expression_syntax(a, variables)


def ids(records, label):
    require(isinstance(records, list), label + " must be a list")
    names = [x["id"] for x in records]
    require(all(type(n) is str and n for n in names), "invalid " + label + " ID")
    require(len(set(names)) == len(names), "duplicate " + label + " ID")
    return names


def validate(subject):
    required = {"schema","id","title","description","variables","constraint","entities","witnesses",
                "actions","tasks","laws","layouts","summary"}
    require(set(subject)==required and subject["schema"]=="q88-subject-1", "subject schema")
    for key in ("id","title","description"):
        require(type(subject[key]) is str and (key!="id" or bool(subject[key])), "invalid " + key)
    require(type(subject["variables"]) is list and type(subject["summary"]) is list,"variable/summary list")
    names = [x["name"] for x in subject["variables"]]
    require(names and all(type(x) is str and x for x in names) and len(set(names))==len(names), "variable names")
    for var in subject["variables"]:
        ds = var["domain"]
        require(set(var)=={"name","domain"} and isinstance(ds,list) and ds and
                all(type(x) is int for x in ds) and len(set(ds))==len(ds), "integer domains")
    entity_ids = ids(subject["entities"], "entity")
    witness_ids = ids(subject["witnesses"], "witness")
    action_ids = ids(subject["actions"], "action")
    task_ids = ids(subject["tasks"], "task")
    ids(subject["laws"], "law")
    require(entity_ids and task_ids and subject["layouts"], "empty declaration section")
    require("noop" not in action_ids, "noop is reserved")
    ids(subject["layouts"], "layout")
    expressions = [subject["constraint"], *subject["summary"]]
    for e in subject["entities"]:
        require(set(e)=={"id","label","kind","value","incidence"}, "entity fields")
        require(type(e["label"]) is str,"entity label")
        require(e["kind"] in ("point","edge","token"), "entity kind")
        require(isinstance(e["incidence"],list) and all(x in entity_ids for x in e["incidence"]), "entity incidence")
        if e["kind"]=="point": require(not e["incidence"],"point incidence must be empty")
        if e["kind"]=="edge": require(len(e["incidence"])==2, "edge needs two endpoints")
        expressions.append(e["value"])
    for w in subject["witnesses"]:
        require(set(w)=={"id","label","kind","when","value","incidence"}, "witness fields")
        require(type(w["label"]) is str and type(w["kind"]) is str and w["kind"],"witness label/kind")
        require(isinstance(w["incidence"],list) and all(x in entity_ids for x in w["incidence"]), "witness incidence")
        expressions += [w["when"],w["value"]]
    for a in subject["actions"]:
        require(set(a)=={"id","label","guard","updates","witnesses"}, "action fields")
        require(type(a["label"]) is str,"action label")
        require(isinstance(a["updates"],dict) and set(a["updates"])<=set(names), "action variable")
        require(isinstance(a["witnesses"],list) and all(w in witness_ids for w in a["witnesses"]), "action witness")
        expressions += [a["guard"],*a["updates"].values()]
    for task in subject["tasks"]:
        require(set(task)=={"id","label","expr"}, "task fields")
        require(type(task["label"]) is str,"task label")
        expressions.append(task["expr"])
    for law in subject["laws"]:
        require(set(law)=={"id","expr"}, "law fields")
        expressions.append(law["expr"])
    for layout in subject["layouts"]:
        require(set(layout)=={"id","label","attrs","visual","sequential","access","redundancy","claims","epsilon"}, "layout fields")
        require(type(layout["label"]) is str,"layout label")
        require(set(layout["attrs"])==set(entity_ids), "layout entity coverage")
        for at in layout["attrs"].values():
            require(set(at)=={"x","y","hue","number","shape"}, "attribute fields")
            expressions += list(at.values())
        expression_syntax(layout["epsilon"], [])
        require(numeric(evaluate(layout["epsilon"],{}))>0, "epsilon must be positive")
        access = layout["access"]
        require(set(access)=={"root","nodes","entity_sites"}, "access fields")
        node_ids = ids(access["nodes"], "access node")
        require(access["root"] in node_ids and set(access["entity_sites"])==set(entity_ids), "access coverage")
        sites = list(access["entity_sites"].values())
        require(all(x in node_ids for x in sites) and len(set(sites))==len(sites), "distinct entity sites")
        parents = {}
        children = {}
        for n in access["nodes"]:
            require(set(n)=={"id","children"} and isinstance(n["children"],list), "access node fields")
            require(len(set(n["children"]))==len(n["children"]), "duplicate child")
            children[n["id"]] = n["children"]
            for ch in n["children"]:
                require(ch in node_ids and ch not in parents, "invalid child or multiple parents")
                parents[ch]=n["id"]
        require(access["root"] not in parents and set(parents)==set(node_ids)-{access["root"]}, "rooted tree")
        seen=set(); stack=[access["root"]]
        while stack:
            n=stack.pop(); require(n not in seen, "access cycle"); seen.add(n); stack.extend(children[n])
        require(seen==set(node_ids), "disconnected accessibility tree")
        for mode in ("visual","sequential"):
            ids(layout[mode], mode+" probe")
            for p in layout[mode]:
                op=p["op"]; extra={"site"} if mode=="sequential" else set()
                if mode=="sequential": require(op=="attr", "nonlocal sequential read")
                if op=="attr":
                    require(set(p)=={"id","op","entity","attr"}|extra and p["entity"] in entity_ids
                        and p["attr"] in ("x","y","hue","number","shape"), "attr probe")
                elif op in ("same_x","same_y","same_hue","collinear"):
                    require(set(p)=={"id","op","entities"} and type(p["entities"]) is list and len(p["entities"])>=(3 if op=="collinear" else 2)
                            and all(x in entity_ids for x in p["entities"]), "geometric selectors")
                elif op in ("le_x","le_y"):
                    require(set(p)=={"id","op","left","right"} and p["left"] in entity_ids and p["right"] in entity_ids, "order selectors")
                elif op=="in_rect":
                    require(set(p)=={"id","op","point","low","high"} and all(p[x] in entity_ids for x in ("point","low","high")), "rectangle selectors")
                else: raise ValueError("unknown probe operation")
                if mode=="sequential": require(p["site"]==access["entity_sites"][p["entity"]], "probe is not at entity site")
        ids(layout["redundancy"], "redundancy")
        targets=[]
        for r in layout["redundancy"]:
            require(set(r)=={"id","entity","expr"} and r["entity"] in entity_ids, "redundancy fields")
            targets.append(r["entity"]); expressions.append(r["expr"])
        require(len(set(targets))==len(targets), "multiple repairs to same entity")
        ids(layout["claims"], "claim")
        for c in layout["claims"]:
            require(set(c)=={"id","probe","task","answer"} and c["probe"] in [p["id"] for p in layout["visual"]]
                    and c["task"] in task_ids, "claim reference")
            validate_semantic_constant(c["answer"])
    for expr in expressions: expression_syntax(expr, names)


def enumerate_states(subject):
    vs=subject["variables"]
    result=[]
    for values in itertools.product(*(v["domain"] for v in vs)):
        state=dict(zip((v["name"] for v in vs), values))
        if boolean(evaluate(subject["constraint"],state)): result.append(state)
    require(len(result)>=2, "need at least two legal states")
    return result


def scene(layout, state, repair):
    result={}
    for name, template in layout["attrs"].items():
        a={k:evaluate(e,state) for k,e in template.items()}
        require(type(a["hue"]) is str, "hue is a string")
        shape=integer(a["shape"]); require(shape>=0,"negative shape")
        result[name]={"x":rational(a["x"]),"y":rational(a["y"]),"hue":a["hue"],
                      "number":None if a["number"] is None else integer(a["number"]),"shape":shape}
    for r in layout["redundancy"]:
        value=integer(evaluate(r["expr"],state)); require(value>=0,"negative redundant shape")
        if r["id"] in repair: result[r["entity"]]["shape"]=value
    return result


def project(source, mode, epsilon):
    require(mode in ("full","hue","grid","both"), "projection mode")
    epsilon=numeric(epsilon); require(epsilon>0,"epsilon")
    result=copy.deepcopy(source)
    for a in result.values():
        if mode in ("hue","both") and a["hue"] in ("red","green"): a["hue"]="merged"
        if mode in ("grid","both"):
            for axis in ("x","y"): a[axis]=rational(Fraction(a[axis])//epsilon)
    return result


def read_probe(p, sc):
    op=p["op"]
    if op=="attr": return sc[p["entity"]][p["attr"]]
    if op in ("same_x","same_y","same_hue"):
        attr=op[5:]; vals=[sc[n][attr] for n in p["entities"]]
        return all(x==vals[0] for x in vals)
    if op=="collinear":
        pts=[(Fraction(sc[n]["x"]),Fraction(sc[n]["y"])) for n in p["entities"]]
        return all((b[0]-a[0])*(c[1]-a[1])==(b[1]-a[1])*(c[0]-a[0])
                   for a,b,c in itertools.combinations(pts,3))
    if op in ("le_x","le_y"):
        axis=op[3:]; return Fraction(sc[p["left"]][axis])<=Fraction(sc[p["right"]][axis])
    if op=="in_rect":
        for axis in ("x","y"):
            lo=Fraction(sc[p["low"]][axis]); hi=Fraction(sc[p["high"]][axis])
            require(lo<=hi,"reversed rectangle")
        return all(Fraction(sc[p["low"]][axis])<=Fraction(sc[p["point"]][axis])<=Fraction(sc[p["high"]][axis]) for axis in ("x","y"))
    raise ValueError("unknown probe")


def observations(scenes, probes, mode="full", epsilon=Fraction(1)):
    return [[read_probe(p,project(s,mode,epsilon)) for p in probes] for s in scenes]


def partition(rows):
    groups={}
    for i,row in enumerate(rows): groups.setdefault(canonical(row),[]).append(i)
    return list(groups.values())


def adequate(rows, answers):
    return all(len({canonical(answers[i]) for i in group})==1 for group in partition(rows))


def audit(rows, answers, tasks, claims, probes):
    parts=partition(rows); collisions=[]
    for i,j in itertools.combinations(range(len(rows)),2):
        if canonical(rows[i])==canonical(rows[j]) and canonical(answers[i])!=canonical(answers[j]):
            collisions.append(dict(left=i,right=j,tasks=[t["id"] for k,t in enumerate(tasks)
                    if canonical(answers[i][k])!=canonical(answers[j][k])]))
    verdicts=[]; pids=[p["id"] for p in probes]; tids=[t["id"] for t in tasks]
    for c in claims:
        pi=pids.index(c["probe"]); qi=tids.index(c["task"])
        require(all(type(row[pi]) is bool for row in rows), "claim antecedent is not Boolean")
        bad=next((i for i,row in enumerate(rows) if row[pi] and canonical(answers[i][qi])!=canonical(c["answer"])),None)
        verdicts.append(dict(id=c["id"],sound=bad is None,counterexample=bad))
    return dict(adequate=not collisions,observations=rows,partition=parts,collisions=collisions,claims=verdicts)


def distances(access):
    graph={n["id"]:{} for n in access["nodes"]}
    for n in access["nodes"]:
        p=n["id"]; cs=n["children"]
        for j,c in enumerate(cs):
            graph[p][c]=min(graph[p].get(c,math.inf),j+1); graph[c][p]=1
            if j:
                graph[c][cs[j-1]]=1; graph[cs[j-1]][c]=1
    result={}
    for source in graph:
        ds={v:math.inf for v in graph}; ds[source]=0; queue=[(0,source)]
        while queue:
            cost,u=heapq.heappop(queue)
            if cost!=ds[u]: continue
            for v,w in graph[u].items():
                if cost+w<ds[v]: ds[v]=cost+w; heapq.heappush(queue,(cost+w,v))
        result[source]=ds
    return result


def solve(rows, answers, probes, access=None):
    """Recursive optimal decision programs; each informative call shrinks belief."""
    ds=distances(access) if access else None
    root=access["root"] if access else ""
    sites=[p["site"] if access else "" for p in probes]
    qkeys=[canonical(a) for a in answers]
    keys=[[canonical(v) for v in row] for row in rows]

    @lru_cache(None)
    def go(belief, pos):
        if len({qkeys[i] for i in belief})==1:
            return 0,dict(answer=answers[belief[0]],cost=0)
        best=math.inf; tree=dict(impossible=True,cost=None)
        for pidx,p in enumerate(probes):
            branches={}
            for i in belief: branches.setdefault(keys[i][pidx],[]).append(i)
            if len(branches)<2: continue
            cost=(ds[pos][sites[pidx]] if ds else 0)+1
            children=[]; tail=0
            for key,bs in sorted(branches.items()):
                childcost,child=go(tuple(bs),sites[pidx]); tail=max(tail,childcost)
                children.append(dict(value=rows[bs[0]][pidx],tree=child))
            cost+=tail
            if cost<best:
                best=cost; tree=dict(probe=p["id"],cost=int(cost),branches=children)
        return best,tree
    cost,tree=go(tuple(range(len(rows))),root)
    return (None if math.isinf(cost) else int(cost)),tree


def synthesize(layout, states, answers):
    pool=layout["redundancy"]; eps=evaluate(layout["epsilon"],{})
    for size in range(len(pool)+1):
        admitted=[]
        for subset in itertools.combinations(range(len(pool)),size):
            chosen=[pool[i]["id"] for i in subset]
            ss=[scene(layout,s,chosen) for s in states]
            modes=[observations(ss,layout["visual"]),observations(ss,layout["sequential"]),
                   observations(ss,layout["visual"],"both",eps)]
            if all(adequate(rows,answers) for rows in modes): admitted.append(chosen)
        if admitted: return admitted[0],admitted
    raise ValueError("no adequate redundant encoding for layout " + layout["id"])


def to_linear(view):
    children=[]
    for group,tag in (("entities","entity"),("witnesses","witness"),("actions","action")):
        children.append(dict(tag=group,children=[dict(tag=tag,key=r["id"],
            fields=copy.deepcopy({k:v for k,v in r.items() if k!="id"})) for r in view[group]]))
    return dict(tag="subject",context=copy.deepcopy(view["context"]),children=children,access=copy.deepcopy(view["access"]))


def from_linear(linear):
    require(set(linear)=={"tag","context","children","access"} and linear["tag"]=="subject", "linear root")
    require(len(linear["children"])==3,"linear groups")
    result=dict(context=copy.deepcopy(linear["context"]),access=copy.deepcopy(linear["access"]))
    for group,tag,node in zip(("entities","witnesses","actions"),("entity","witness","action"),linear["children"]):
        require(set(node)=={"tag","children"} and node["tag"]==group,"linear group")
        records=[]
        for r in node["children"]:
            require(set(r)=={"tag","key","fields"} and r["tag"]==tag and "id" not in r["fields"],"linear record")
            records.append(dict(id=r["key"],**copy.deepcopy(r["fields"])))
        result[group]=records
    return result


def make_views(subject, layout, states, scenes):
    state_index={canonical(s):i for i,s in enumerate(states)}
    result=[]
    for si,s in enumerate(states):
        entities=[dict(id=e["id"],label=e["label"],kind=e["kind"],incidence=e["incidence"],
                       value=semantic_json(evaluate(e["value"],s)),attrs=scenes[si][e["id"]]) for e in subject["entities"]]
        witnesses=[dict(id=w["id"],label=w["label"],kind=w["kind"],incidence=w["incidence"],
            active=boolean(evaluate(w["when"],s)),value=semantic_json(evaluate(w["value"],s))) for w in subject["witnesses"]]
        actions=[]
        for j,a in enumerate(subject["actions"]):
            if not boolean(evaluate(a["guard"],s)): continue
            target=dict(s,**{name:integer(evaluate(expr,s)) for name,expr in a["updates"].items()})
            require(canonical(target) in state_index,"guarded action leaves legal state space")
            actions.append(dict(id=a["id"],label=a["label"],source=si,target=state_index[canonical(target)],
                witnesses=a["witnesses"],anchor=[rational(80+120*j),rational(420)]))
        vis=dict(context=dict(world=subject["id"],layout=layout["id"],state=si,values=s),
                 entities=entities,witnesses=witnesses,actions=actions,access=layout["access"])
        result.append(dict(visual=copy.deepcopy(vis),linear=to_linear(vis)))
    return result


def check_lens(bridge):
    vs=[x["visual"] for x in bridge]; ls=[x["linear"] for x in bridge]; n=len(bridge)
    vk={canonical(v):i for i,v in enumerate(vs)}; lk={canonical(l):i for i,l in enumerate(ls)}
    require(len(vk)==n and len(lk)==n,"noninjective structured view")
    get=[lk[canonical(to_linear(v))] for v in vs]
    put=[[vk[canonical(from_linear(l))] for l in ls] for _ in vs]
    inverse=all(from_linear(to_linear(v))==v for v in vs) and all(to_linear(from_linear(l))==l for l in ls)
    getput=all(put[i][get[i]]==i for i in range(n))
    putget=all(get[put[i][j]]==j for i in range(n) for j in range(n))
    putput=all(put[put[i][j]][k]==put[i][k] for i in range(n) for j in range(n) for k in range(n))
    commute=True
    for i,v in enumerate(vs):
        lin=from_linear(ls[get[i]])
        if lin["actions"]!=v["actions"]: commute=False
        for a in v["actions"]:
            if a["source"]!=i or not 0<=a["target"]<n: commute=False
            elif to_linear(vs[a["target"]])!=ls[get[a["target"]]]: commute=False
    focus=[["e:"+r["id"] for r in v["entities"]]+["w:"+r["id"] for r in v["witnesses"]]+
           ["a:"+r["id"] for r in v["actions"]] for v in vs]
    require(inverse and getput and putget and putput and commute,"bridge law failure")
    return dict(get=get,put=put,getput=getput,putget=putget,putput=putput,inverse=inverse,actions_commute=commute,focus_ids=focus)


def pareto(layouts):
    names=[l["id"] for l in layouts]
    values=[[math.inf if x is None else x for x in l["vector"]] for l in layouts]
    front=[names[i] for i,a in enumerate(values) if not any(all(x<=y for x,y in zip(b,a)) and
           any(x<y for x,y in zip(b,a)) for b in values)]
    minima={m:[names[i] for i,a in enumerate(values) if a[j]==min(v[j] for v in values)]
            for j,m in enumerate(("vis","seq","coarse"))}
    joint=[n for n in names if all(n in mins for mins in minima.values())]
    inversions=[[names[i],names[j]] for i,a in enumerate(values) for j,b in enumerate(values) if a[0]<b[0] and a[1]>b[1]]
    return dict(front=front,minimizers=minima,simultaneous=joint,inversions=inversions)


def summary_report(subject, states, answers, bridge):
    observations_=[[semantic_json(evaluate(e,s)) for e in subject["summary"]] for s in states]
    sem=[]
    for r in bridge:
        v=r["visual"]
        es=[{k:x for k,x in e.items() if k!="attrs"} for e in v["entities"]]
        acts=[dict(id=a["id"],label=a["label"],target=states[a["target"]],witnesses=a["witnesses"]) for a in v["actions"]]
        sem.append([es,v["witnesses"],acts])
    collisions=[]; state_collisions=[]
    for i,j in itertools.combinations(range(len(states)),2):
        if canonical(observations_[i])!=canonical(observations_[j]): continue
        state_collisions.append(dict(left=i,right=j))
        if canonical(sem[i])==canonical(sem[j]) and canonical(answers[i])==canonical(answers[j]): continue
        collisions.append(dict(left=i,right=j,tasks=[t["id"] for k,t in enumerate(subject["tasks"])
            if canonical(answers[i][k])!=canonical(answers[j][k])],witnesses=[w["id"] for k,w in enumerate(subject["witnesses"])
            if canonical(bridge[i]["visual"]["witnesses"][k])!=canonical(bridge[j]["visual"]["witnesses"][k])]))
    return dict(observations=observations_,collisions=collisions,state_injective=not state_collisions,state_collisions=state_collisions)


def compile_subject(subject):
    validate(subject)
    states=enumerate_states(subject)
    answers=[[semantic_json(evaluate(t["expr"],s)) for t in subject["tasks"]] for s in states]
    require(len({canonical(row) for row in answers})>1,"all tasks are constant")
    for law in subject["laws"]:
        require(all(boolean(evaluate(law["expr"],s)) for s in states), "false declared law: "+law["id"])
    layouts=[]
    for layout in subject["layouts"]:
        repair,minimal=synthesize(layout,states,answers)
        ss={"raw":[scene(layout,s,[]) for s in states],"repaired":[scene(layout,s,repair) for s in states]}
        eps=evaluate(layout["epsilon"],{}); audits={}
        for encoding in ("raw","repaired"):
            for projection in ("full","hue","grid","both"):
                rows=observations(ss[encoding],layout["visual"],projection,eps)
                audits[projection+"/"+encoding]=audit(rows,answers,subject["tasks"],layout["claims"],layout["visual"])
            rows=observations(ss[encoding],layout["sequential"])
            audits["seq/"+encoding]=audit(rows,answers,subject["tasks"],[],layout["sequential"])
        costs={}; policies={}
        for modality,key in (("vis","full/repaired"),("seq","seq/repaired"),("coarse","both/repaired")):
            ps=layout["sequential"] if modality=="seq" else layout["visual"]
            solved=[solve(audits[key]["observations"],[row[q] for row in answers],ps,
                          layout["access"] if modality=="seq" else None) for q in range(len(subject["tasks"]))]
            costs[modality]=[x[0] for x in solved]; policies[modality]=[x[1] for x in solved]
        vector=[None if None in costs[m] else sum(costs[m]) for m in ("vis","seq","coarse")]
        bridge=make_views(subject,layout,states,ss["repaired"])
        layouts.append(dict(id=layout["id"],repair=repair,minimal_repairs=minimal,scenes=ss,audits=audits,
            costs=costs,policies=policies,vector=vector,bridge=bridge,lens=check_lens(bridge)))
    return dict(schema="q88-certificate-1",scope=copy.deepcopy(SCOPE),subject_hash=hashlib.sha256(canonical(subject).encode()).hexdigest(),
                subject=subject["id"],states=states,answers=answers,laws=[x["id"] for x in subject["laws"]],
                layouts=layouts,pareto=pareto(layouts),summary=summary_report(subject,states,answers,layouts[0]["bridge"]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subject"); parser.add_argument("--out")
    args=parser.parse_args()
    result=compile_subject(load_json(args.subject))
    output=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)+"\n"
    if args.out:
        path=Path(args.out); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(output,encoding="utf-8")
        print(json.dumps({"status":"compiled","subject":result["subject"],"states":len(result["states"]),
                          "vectors":{l["id"]:l["vector"] for l in result["layouts"]}}))
    else: print(output,end="")


if __name__=="__main__":
    main()
