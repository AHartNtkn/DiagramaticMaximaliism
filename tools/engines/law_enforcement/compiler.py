#!/usr/bin/env python3
"""Exact, finite-budget Q87 enforcement compiler. Python standard library only.

No code from the independently implemented checker is imported or executed.
The finite loops are exhaustive algorithms, without heuristic success fallbacks.
"""
import argparse
from collections import deque
from fractions import Fraction as Q
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import sys

if hasattr(sys,"set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


class InputError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InputError(message)


def keys(record, required, optional=()):
    require(type(record) is dict, "expected record")
    require(set(required) <= set(record) <= set(required) | set(optional), "unexpected or missing fields: " + str(sorted(record)))


def rational(value):
    require(type(value) in (int, str), "rational must be integer or canonical rational string")
    try:
        result = Q(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise InputError("invalid rational") from exc
    require(type(value) is int or str(result) == value, "noncanonical rational")
    return result


def vector(value, size=None):
    require(type(value) is list and (size is None or len(value) == size), "invalid vector dimension")
    return [rational(x) for x in value]


def names(records):
    require(type(records) is list, "expected list")
    ids = [r["id"] for r in records]
    require(all(type(i) is str and i for i in ids) and len(set(ids)) == len(ids), "nonunique/invalid record IDs")


def dumpq(xs):
    return [str(x) for x in xs]


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), Q(0))


def solve(matrix, rhs):
    """Invert a square rational matrix; return None exactly when singular."""
    n = len(rhs)
    if n == 0:
        return []
    a = [list(map(Q, row)) + [Q(v)] for row, v in zip(matrix, rhs)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if a[i][j]), None)
        if pivot is None:
            return None
        a[j], a[pivot] = a[pivot], a[j]
        scale = a[j][j]
        a[j] = [x/scale for x in a[j]]
        for i in range(n):
            if i != j and a[i][j]:
                factor = a[i][j]
                a[i] = [x-factor*y for x, y in zip(a[i], a[j])]
    return [a[i][-1] for i in range(n)]


def feasible(a, b, point):
    return all(dot(row, point) <= bound for row, bound in zip(a, b))


def vertices(a, b, dimension):
    found = set()
    for indices in combinations(range(len(a)), dimension):
        point = solve([a[i] for i in indices], [b[i] for i in indices])
        if point is not None and feasible(a, b, point):
            found.add(tuple(point))
    return sorted(found)


def cone_coefficients(normals, target, active, dimension):
    """Find a conic combination using an independent subset of <=d normals."""
    if all(x == 0 for x in target):
        return [Q(0)]*len(normals)
    for count in range(1, min(dimension, len(active))+1):
        for indices in combinations(active, count):
            rows = [normals[i] for i in indices]
            gram = [[dot(u, v) for v in rows] for u in rows]
            coeff = solve(gram, [dot(u, target) for u in rows])
            if coeff is None or any(c < 0 for c in coeff):
                continue
            if any(sum((coeff[k]*rows[k][j] for k in range(count)), Q(0)) != target[j] for j in range(dimension)):
                continue
            result = [Q(0)]*len(normals)
            for i, c in zip(indices, coeff):
                result[i] = c
            return result
    raise InputError("no rational normal-cone witness found")


def polytope(piece):
    keys(piece, ("bounds", "inequalities"))
    require(type(piece["bounds"]) is list and piece["bounds"], "empty polytope dimension")
    d = len(piece["bounds"])
    a, b = [], []
    require(type(piece["inequalities"]) is list, "invalid inequalities")
    for row in piece["inequalities"]:
        keys(row, ("a", "b", "law"))
        require(type(row["law"]) is str and row["law"], "invalid constraint law name")
        a.append(vector(row["a"], d))
        b.append(rational(row["b"]))
    for i, bounds in enumerate(piece["bounds"]):
        lo, hi = vector(bounds, 2)
        require(lo <= hi, "inverted coordinate bounds")
        positive = [Q(int(i == j)) for j in range(d)]
        a.extend([positive, [-v for v in positive]])
        b.extend([hi, -lo])
    require(vertices(a, b, d), "empty legal polytope: projection is undefined")
    return a, b


def project_l2(a, b, x):
    d = len(x)
    for count in range(d+1):
        for indices in combinations(range(len(a)), count):
            rows = [a[i] for i in indices]
            gram = [[dot(u, v) for v in rows] for u in rows]
            lam = solve(gram, [2*(dot(a[i], x)-b[i]) for i in indices])
            if lam is None or any(v < 0 for v in lam):
                continue
            point = [x[j]-sum((v*row[j] for v, row in zip(lam, rows)), Q(0))/2 for j in range(d)]
            if not feasible(a, b, point):
                continue
            multipliers = [Q(0)]*len(a)
            for i, v in zip(indices, lam):
                multipliers[i] = v
            value = sum(((u-v)**2 for u, v in zip(x, point)), Q(0))
            return {"point": dumpq(point), "value": str(value), "multipliers": dumpq(multipliers)}
    raise InputError("nonempty bounded polytope lacks projection witness")


def epigraph(a, b, x, metric):
    d = len(x)
    k = d if metric == "l1" else 1
    n = d+k
    rows = [list(row)+[Q(0)]*k for row in a]
    bounds = list(b)
    for i in range(d):
        j = d+i if metric == "l1" else d
        positive = [Q(0)]*n
        negative = [Q(0)]*n
        positive[i], negative[i] = Q(1), Q(-1)
        positive[j] = negative[j] = Q(-1)
        rows.extend([positive, negative])
        bounds.extend([x[i], -x[i]])
    for i in range(k):
        row = [Q(0)]*n
        row[d+i] = Q(-1)
        rows.append(row)
        bounds.append(Q(0))
    return rows, bounds, [Q(0)]*d+[Q(1)]*k


def project_lp(a, b, x, metric):
    rows, bounds, objective = epigraph(a, b, x, metric)
    n, d = len(objective), len(x)
    candidates = vertices(rows, bounds, n)
    require(candidates, "epigraph lacks feasible vertex")
    value = min(dot(objective, p) for p in candidates)
    optimizers = [p for p in candidates if dot(objective, p) == value]
    lp_point = optimizers[0]
    active = [i for i, (row, bound) in enumerate(zip(rows, bounds)) if dot(row, lp_point) == bound]
    multipliers = cone_coefficients(rows, [-v for v in objective], active, n)
    points = sorted(set(p[:d] for p in optimizers))
    return {"point": dumpq(lp_point[:d]), "value": str(value), "points": [dumpq(p) for p in points], "lp_point": dumpq(lp_point), "multipliers": dumpq(multipliers)}


def compile_region(region):
    keys(region, ("id", "pieces", "queries"))
    require(type(region["pieces"]) is list and region["pieces"], "region needs nonempty pieces")
    pieces = [polytope(p) for p in region["pieces"]]
    d = len(pieces[0][0][0])
    require(all(len(a[0]) == d for a, b in pieces), "union dimension mismatch")
    names(region["queries"])
    require(region["queries"], "region requires queries")
    queries = []
    for query in region["queries"]:
        keys(query, ("id", "x", "metric"))
        x = vector(query["x"], d)
        metric = query["metric"]
        require(metric in ("l2sq", "l1", "linf"), "unknown metric")
        violations = [[i for i, (row, bound) in enumerate(zip(a, b)) if dot(row, x) > bound] for a, b in pieces]
        branches = [(project_l2(a,b,x) if metric == "l2sq" else project_lp(a,b,x,metric)) for a,b in pieces]
        value = min(Q(branch["value"]) for branch in branches)
        nearest = set()
        for branch in branches:
            if Q(branch["value"]) == value:
                for p in ([branch["point"]] if metric == "l2sq" else branch["points"]):
                    nearest.add(tuple(map(Q, p)))
        points = [dumpq(p) for p in sorted(nearest)]
        queries.append({"id":query["id"], "metric":metric, "x":dumpq(x), "legal":any(not v for v in violations), "violations":violations, "branches":branches, "value":str(value), "points":points, "unique":len(points)==1, "selected":points[0]})
    return {"id":region["id"], "queries":queries}


def word_key(word, alphabet):
    rank = {s:i for i,s in enumerate(alphabet)}
    return len(word), tuple(rank[s] for s in word)


def normalize(word, basis, indices):
    path = []
    while True:
        chosen = next(((pos, i) for pos in range(len(word)) for i in indices if word.startswith(basis[i]["lhs"], pos)), None)
        if chosen is None:
            return word, path
        pos, i = chosen
        rule = basis[i]
        path.append({"rule":i, "position":pos})
        word = word[:pos]+rule["rhs"]+word[pos+len(rule["lhs"]):]


def critical_pairs(basis, indices):
    result = []
    for i in indices:
        for j in indices:
            u, v = basis[i]["lhs"], basis[j]["lhs"]
            for offset in range(-len(v)+1, len(u)):
                start, end = min(0, offset), max(len(u), offset+len(v))
                letters = {}
                consistent = True
                for pos, ch in list(enumerate(u))+[(offset+k,c) for k,c in enumerate(v)]:
                    if pos in letters and letters[pos] != ch:
                        consistent = False
                        break
                    letters[pos] = ch
                if not consistent:
                    continue
                word = "".join(letters[k] for k in range(start,end))
                pi, pj = -start, offset-start
                left = word[:pi]+basis[i]["rhs"]+word[pi+len(u):]
                right = word[:pj]+basis[j]["rhs"]+word[pj+len(v):]
                ln, lp = normalize(left,basis,indices)
                rn, rp = normalize(right,basis,indices)
                result.append({"i":i,"j":j,"offset":offset,"word":word,"left":left,"right":right,"left_path":lp,"right_path":rp,"left_nf":ln,"right_nf":rn})
    return result


def monoid_representatives(monoid, alphabet):
    keys(monoid, ("table", "identity", "generators"))
    table = monoid["table"]
    require(type(table) is list and table, "empty monoid table")
    n = len(table)
    require(all(type(row) is list and len(row)==n and all(type(v) is int and 0<=v<n for v in row) for row in table), "invalid monoid table")
    e = monoid["identity"]
    require(type(e) is int and 0<=e<n, "invalid identity")
    require(all(table[e][i]==i and table[i][e]==i for i in range(n)), "identity law fails")
    require(all(table[table[i][j]][k]==table[i][table[j][k]] for i in range(n) for j in range(n) for k in range(n)), "associativity fails")
    generators = monoid["generators"]
    require(type(generators) is dict and set(generators)==set(alphabet) and all(type(v) is int and 0<=v<n for v in generators.values()), "invalid generator map")
    reps = {e:""}
    queue = deque([e])
    while queue:
        m = queue.popleft()
        for ch in alphabet:
            target = table[m][generators[ch]]
            if target not in reps:
                reps[target] = reps[m]+ch
                queue.append(target)
    require(len(reps)==n, "generators do not generate the stated monoid")
    return [reps[i] for i in range(n)]


def evaluate(word, monoid):
    state = monoid["identity"]
    for ch in word:
        state = monoid["table"][state][monoid["generators"][ch]]
    return state


def compile_candidate(system, indices, reps):
    basis, alphabet = system["basis"], system["alphabet"]
    failure = next((i for i in indices if word_key(basis[i]["rhs"],alphabet)>=word_key(basis[i]["lhs"],alphabet)), None)
    report = {"indices":list(indices),"terminating":failure is None,"measure_failure":failure,"sound":None,"unsound_rule":None,"critical_pairs":[],"confluent":None,"normal_forms":None,"closure":None,"complete":None,"accepted":False}
    if failure is not None:
        return report
    peaks = critical_pairs(basis,indices)
    confluent = all(p["left_nf"]==p["right_nf"] for p in peaks)
    report.update(critical_pairs=peaks,confluent=confluent)
    if "monoid" in system:
        monoid = system["monoid"]
        unsound = next((i for i in indices if evaluate(basis[i]["lhs"],monoid)!=evaluate(basis[i]["rhs"],monoid)),None)
        forms = [normalize(w,basis,indices)[0] for w in reps]
        closure=[]
        for m, form in enumerate(forms):
            for letter in alphabet:
                start = form+letter
                target = forms[monoid["table"][m][monoid["generators"][letter]]]
                nf,path = normalize(start,basis,indices)
                closure.append({"m":m,"letter":letter,"start":start,"target":target,"path":path,"nf":nf})
        complete = unsound is None and confluent and len(set(forms))==len(forms) and all(c["nf"]==c["target"] for c in closure)
        report.update(sound=unsound is None,unsound_rule=unsound,normal_forms=forms,closure=closure,complete=complete,accepted=complete)
    else:
        report["accepted"] = confluent
    return report


def compile_rewrite(system):
    keys(system, ("id","alphabet","mode","basis"), ("monoid",))
    alphabet = system["alphabet"]
    require(type(alphabet) is list and alphabet and all(type(c) is str and len(c)==1 for c in alphabet) and len(set(alphabet))==len(alphabet), "invalid alphabet")
    require(system["mode"] in ("synthesize","verify"), "unknown rewrite mode")
    require(type(system["basis"]) is list, "basis must be a list")
    require(system["mode"]!="synthesize" or "monoid" in system, "synthesis requires finite semantic monoid")
    for rule in system["basis"]:
        keys(rule,("lhs","rhs"))
        require(type(rule["lhs"]) is str and rule["lhs"] and type(rule["rhs"]) is str and set(rule["lhs"]+rule["rhs"])<=set(alphabet), "invalid word rule")
    reps = monoid_representatives(system["monoid"],alphabet) if "monoid" in system else None
    n = len(system["basis"])
    candidates = []
    selected = None
    subsets = (indices for k in range(n+1) for indices in combinations(range(n),k)) if system["mode"]=="synthesize" else [tuple(range(n))]
    for indices in subsets:
        candidate = compile_candidate(system,indices,reps)
        candidates.append(candidate)
        if candidate["accepted"]:
            selected = list(indices)
            break
    return {"id":system["id"],"mode":system["mode"],"selected":selected,"candidates":candidates}


def compile_discrete(problem):
    keys(problem,("id","states","edges","legal","queries","metric"))
    names(problem["states"])
    require(problem["states"], "discrete state list is empty")
    states={}
    d=None
    for state in problem["states"]:
        keys(state,("id","coordinates"))
        coordinates=vector(state["coordinates"],d)
        require(coordinates, "empty discrete coordinate vector")
        d=len(coordinates)
        states[state["id"]]=coordinates
    require(problem["metric"] in ("hamming","graph"), "unknown discrete metric")
    for name in ("legal","queries"):
        require(type(problem[name]) is list and all(type(s) is str and s in states for s in problem[name]) and len(set(problem[name]))==len(problem[name]), "invalid "+name)
    adjacency={s:set() for s in states}
    require(type(problem["edges"]) is list, "invalid edges")
    seen=set()
    for edge in problem["edges"]:
        require(type(edge) is list and len(edge)==2 and all(type(s) is str and s in states for s in edge) and edge[0]!=edge[1], "invalid edge")
        u,v=edge
        pair=tuple(sorted(edge))
        require(pair not in seen,"duplicate edge")
        seen.add(pair)
        adjacency[u].add(v)
        adjacency[v].add(u)
    legal=set(problem["legal"])
    queries=[]
    for state in problem["queries"]:
        parent={state:None}
        if problem["metric"]=="hamming":
            distances={s:sum(x!=y for x,y in zip(states[state],p)) for s,p in states.items()}
        else:
            distances={state:0}
            queue=deque([state])
            while queue:
                u=queue.popleft()
                for v in sorted(adjacency[u]):
                    if v not in distances:
                        distances[v]=distances[u]+1
                        parent[v]=u
                        queue.append(v)
        available=legal & set(distances)
        distance=min((distances[v] for v in available),default=None)
        nearest=sorted(v for v in available if distances[v]==distance)
        path=None
        if nearest and problem["metric"]=="graph":
            v=nearest[0]
            path=[]
            while v is not None:
                path.append(v)
                v=parent[v]
            path.reverse()
        queries.append({"id":state,"legal":state in legal,"distance":distance,"nearest":nearest,"unique":len(nearest)==1,"path":path})
    return {"id":problem["id"],"queries":queries}


def compile_ledger(ledger, systems, reports):
    keys(ledger,("id","states","laws","native","local","external"),("local_rewrite",))
    names(ledger["states"])
    names(ledger["laws"])
    require(ledger["states"], "empty ledger states")
    states={}
    d=None
    for state in ledger["states"]:
        keys(state,("id","values"))
        values=vector(state["values"],d)
        require(values,"empty state values")
        d=len(values)
        states[state["id"]]=values
    native=ledger["native"]
    require(type(native) is list and native and all(type(i) is str and i in states for i in native) and len(set(native))==len(native),"invalid native states")
    maps={}
    for field in ("local","external"):
        require(type(ledger[field]) is list,"invalid protocol map")
        mapping={}
        for edge in ledger[field]:
            keys(edge,("from","to"))
            require(type(edge["from"]) is str and edge["from"] in native and edge["from"] not in mapping and type(edge["to"]) is str and edge["to"] in states,"invalid protocol edge")
            mapping[edge["from"]]=edge["to"]
        require(set(mapping)==set(native),"protocol is not total on native states")
        maps[field]=mapping
    if "local_rewrite" in ledger:
        binding=ledger["local_rewrite"]
        keys(binding,("rewrite_id","words"))
        rid=binding["rewrite_id"]
        require(rid in systems and reports[rid]["selected"] is not None,"local rewrite binding has no accepted system")
        words=binding["words"]
        require(type(words) is dict and set(words)==set(states) and all(type(w) is str and set(w)<=set(systems[rid]["alphabet"]) for w in words.values()) and len(set(words.values()))==len(words),"invalid word binding")
        for state in native:
            nf,_=normalize(words[state],systems[rid]["basis"],reports[rid]["selected"])
            require(nf==words[maps["local"][state]],"local map disagrees with rewrite normalization")
    else:
        require(all(k==v for k,v in maps["local"].items()),"nonidentity local map needs rewrite evidence")
    output=[]
    for law in ledger["laws"]:
        keys(law,("id","a","b"))
        a,b=vector(law["a"],d),rational(law["b"])
        failures=[]
        for targets in (native,[maps["local"][s] for s in native],[maps["external"][s] for s in native]):
            failures.append(sorted({s for s in targets if dot(a,states[s])>b}))
        require(failures[0] or not failures[1],"local protocol breaks a native law")
        require(failures[1] or not failures[2],"external protocol breaks a local/native law")
        tier=next((label for label,f in zip(("A","L","E"),failures) if not f),"U")
        output.append({"id":law["id"],"tier":tier,"native_failures":failures[0],"local_failures":failures[1],"external_failures":failures[2]})
    return {"id":ledger["id"],"laws":output}


def compile_pareto(problem, ledger_reports=None, rewrite_reports=None):
    keys(problem,("id","designs"))
    names(problem["designs"])
    rows={}
    for design in problem["designs"]:
        keys(design,("id","coverage","cost"),("ledger_id","anchors","rewrite_id"))
        coverage=design["coverage"]
        require(type(coverage) is list and all(type(s) is str and s for s in coverage) and len(set(coverage))==len(coverage),"invalid coverage")
        cost=vector(design["cost"],4)
        require(all(v>=0 for v in cost),"negative objective value")
        if "ledger_id" in design:
            lid=design["ledger_id"]
            require(type(lid) is str and ledger_reports is not None and lid in ledger_reports,"unknown ledger binding")
            supported={law["id"] for law in ledger_reports[lid]["laws"] if law["tier"]!="U"}
            require(set(coverage)==supported,"Pareto law coverage disagrees with ledger")
        if "rewrite_id" in design:
            rid=design["rewrite_id"]
            require(type(rid) is str and rewrite_reports is not None and rid in rewrite_reports and rewrite_reports[rid]["selected"] is not None,"unknown or unsupported rewrite binding")
            require(cost[1]==len(rewrite_reports[rid]["selected"]),"rewrite cost disagrees with selected system")
        if "anchors" in design:
            require(type(design["anchors"]) is list and len(design["anchors"])>=2,"anchor list needs two targets")
            anchors=[vector(p) for p in design["anchors"]]
            d=len(anchors[0])
            require(d>0 and all(len(p)==d for p in anchors),"invalid anchor dimensions")
            distances=[max(abs(x-y) for x,y in zip(p,q)) for i,p in enumerate(anchors) for q in anchors[i+1:]]
            diameter=max(distances)
            require(diameter>0,"normalized margin is undefined at zero diameter")
            margin=min(distances)/(2*diameter)
            require(cost[0]==d and cost[3]==margin,"dimension or normalized margin disagrees with anchors")
        rows[design["id"]]=(set(coverage),cost[:3]+[-cost[3]])
    dominance=[]
    for better in sorted(rows):
        for worse in sorted(rows):
            if better==worse:
                continue
            laws,cost=rows[better]
            other,values=rows[worse]
            if laws>=other and all(x<=y for x,y in zip(cost,values)) and (laws>other or any(x<y for x,y in zip(cost,values))):
                dominance.append({"better":better,"worse":worse})
    dominated={p["worse"] for p in dominance}
    return {"id":problem["id"],"frontier":sorted(set(rows)-dominated),"dominance":dominance}


def canonical(source):
    return json.dumps(source,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("utf-8")


def compile_document(source):
    keys(source,("schema","id","rewrites","regions","discrete","ledgers","pareto"))
    require(source["schema"]=="q87.enforcement/1", "unsupported schema")
    require(type(source["id"]) is str and source["id"],"invalid source id")
    for field in ("rewrites","regions","discrete","ledgers","pareto"):
        names(source[field])
    rewrite_reports=[compile_rewrite(s) for s in source["rewrites"]]
    systems={s["id"]:s for s in source["rewrites"]}
    reports={r["id"]:r for r in rewrite_reports}
    ledger_reports=[compile_ledger(l,systems,reports) for l in source["ledgers"]]
    ledgers={l["id"]:l for l in ledger_reports}
    return {"schema":"q87.certificate/1","id":source["id"],"source_sha256":hashlib.sha256(canonical(source)).hexdigest(),"rewrites":rewrite_reports,"regions":[compile_region(r) for r in source["regions"]],"discrete":[compile_discrete(d) for d in source["discrete"]],"ledgers":ledger_reports,"pareto":[compile_pareto(p,ledgers,reports) for p in source["pareto"]]}


def load_json(text):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,"duplicate JSON key: "+key)
            result[key]=value
        return result
    def bad_number(value):
        raise InputError("noninteger JSON numeric literal: "+value)
    return json.loads(text,object_pairs_hook=pairs,parse_float=bad_number,parse_constant=bad_number)


def render_workbench(source, certificate):
    root=Path(__file__).resolve().parent
    shell=(root/"workbench-shell.html").read_text(encoding="utf-8")
    engine=(root/"workbench.js").read_text(encoding="utf-8")
    require("</script" not in engine.lower(), "unsafe script closing tag in engine")
    # Escaping '<' prevents input strings from closing the JSON script element.
    safe=lambda value:json.dumps(value,ensure_ascii=True,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    for marker in ("__SOURCE_JSON__","__CERT_JSON__","__WORKBENCH_JS__"):
        require(shell.count(marker)==1,"workbench marker missing or repeated")
    replacements={"__SOURCE_JSON__":safe(source),"__CERT_JSON__":safe(certificate),"__WORKBENCH_JS__":engine}
    return re.sub(r"__SOURCE_JSON__|__CERT_JSON__|__WORKBENCH_JS__",lambda match:replacements[match.group(0)],shell)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--out",required=True,type=Path)
    parser.add_argument("--html",type=Path)
    args=parser.parse_args()
    try:
        source=load_json(args.source.read_text(encoding="utf-8"))
        report=compile_document(source)
        args.out.write_text(json.dumps(report,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
        if args.html:
            args.html.write_text(render_workbench(source,report),encoding="utf-8")
    except (InputError, ValueError, TypeError, KeyError, OSError) as error:
        print(json.dumps({"status":"rejected","reason":str(error)}),file=sys.stderr)
        return 1
    print(json.dumps({"status":"compiled","id":source["id"],"source_sha256":report["source_sha256"],"certificate":str(args.out),"html":str(args.html) if args.html else None}))
    return 0


if __name__=="__main__":
    sys.exit(main())
