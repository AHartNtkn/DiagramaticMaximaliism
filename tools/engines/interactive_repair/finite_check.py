"""Independent exhaustive checker for the declared finite synthesis language.

Only grammar validation is imported from the producer's input module. In
particular, command observations are tested by searching the synchronized pair
graph, separately for every pair. The Pareto calculation compares objective
classes and retains every realizing concrete candidate.
"""
import json
from collections import deque
from fractions import Fraction as Q
from itertools import combinations, permutations, product


def key(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def check_equal(subject, actual, expected):
    # JSON equality here keeps booleans distinct from integer counts.
    if key(actual) == key(expected):
        return
    if isinstance(actual, dict) and isinstance(expected, dict):
        if set(actual) != set(expected):
            extra = sorted(set(actual) - set(expected))
            missing = sorted(set(expected) - set(actual))
            raise ValueError(f"{subject} has extra fields {extra} and missing fields {missing}")
        for name, value in expected.items():
            check_equal(f"{subject}.{name}", actual[name], value)
    if isinstance(actual, list) and isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError(f"{subject} has length {len(actual)}, expected {len(expected)}")
        for i, (a, b) in enumerate(zip(actual, expected)):
            check_equal(f"{subject}[{i}]", a, b)
    raise ValueError(f"{subject} has value {actual!r}, expected {expected!r}")


def sorted_json(values):
    return sorted(values, key=key)


def labels(domain, signature):
    indices = {}
    result = {}
    for s in domain:
        indices.setdefault(signature(s), str(len(indices)))
        result[s] = indices[signature(s)]
    return result


def valid(repair, ambient, legal):
    return (isinstance(repair, dict) and all(repair.get(s) in legal for s in ambient)
            and all(repair.get(c) == c for c in legal))


def repair_maps(spec):
    m, c = spec["states"], spec["legal"]
    choice = spec["design"]["repairs"]
    if choice == "all":
        holes = [s for s in m if s not in c]
        for values in product(c, repeat=len(holes)):
            yield dict(zip(c, c)) | dict(zip(holes, values))
    elif choice == "fixed":
        r = spec["baseline"]["repair"]
        yield r
    else:
        yield from choice


def observation_maps(spec):
    c, obs = spec["legal"], spec["observation"]
    if spec["design"]["observations"] == "fixed":
        yield labels(c, obs.__getitem__)
        return

    # A partition is uniquely determined by its restrictions to the original
    # fibres. Insert each new state into an existing compatible block or a new
    # block; block order is the order of earliest membership.
    assignment, origins = {}, []
    def extend(i):
        if i == len(c):
            yield dict(assignment)
            return
        s = c[i]
        for j, old in enumerate(origins):
            if old == obs[s]:
                assignment[s] = str(j)
                yield from extend(i + 1)
        assignment[s] = str(len(origins))
        origins.append(obs[s])
        yield from extend(i + 1)
        origins.pop()
        del assignment[s]
    yield from extend(0)


def induced(view, repair, m, c):
    projected_legal = [view[s] for s in c]
    # Nonempty fibres over view(M); a simultaneous solution exists precisely
    # when each set below is a singleton.
    if not valid(repair, m, c):
        return {x: x if x in projected_legal else projected_legal[0] for x in view.values()}
    images = {v: set() for v in view.values()}
    for s in m:
        images[view[s]].add(view[repair[s]])
    if all(len(v) == 1 for v in images.values()):
        return {x: next(iter(y)) for x, y in images.items()}
    return {x: x if x in projected_legal else projected_legal[0] for x in images}


def view_maps(spec, repair):
    m, c = spec["states"], spec["legal"]
    choices = []
    for view in spec["views"]:
        p = view["projection"]
        options = [labels(m, p.__getitem__)]
        if view["enrich"] and valid(repair, m, c):
            refined = labels(m, lambda s: (p[s], p[repair[s]]))
            if refined != options[0]:
                options.append(refined)
        choices.append([dict(id=view["id"], projection=q, repair=induced(q, repair, m, c))
                        for q in options])
    for row in product(*choices):
        yield list(row)


def cue_maps(spec, obs):
    c = spec["legal"]
    blocks = list(dict.fromkeys(obs.values()))
    opts = []
    for cue in spec["cues"]:
        meaning = set(cue["meaning"])
        bound = meaning & set(cue["test"]) if cue["mode"] == "strengthen" else meaning
        eligible = [v for v in blocks if all(s in bound for s in c if obs[s] == v)]
        results = []
        for n in range(len(eligible) + 1):
            for chosen in combinations(eligible, n):
                trues = [s for s in c if obs[s] in chosen]
                if cue["mode"] == "exact" and set(trues) != meaning:
                    continue
                if not set(cue["required_true"]).issubset(trues):
                    continue
                if cue["task_pure"] and len({spec["task"][s] for s in trues}) != 1:
                    continue
                results.append(trues)
        opts.append(results)
    for values in product(*opts):
        yield dict(zip((cue["id"] for cue in spec["cues"]), values))


def snap(x, h):
    return (x / h + Q(1, 2)) // 1


def cell_sites(lo, hi, h):
    sites = []
    for j in range(snap(lo,h), snap(hi,h) + 1):
        center = h * j
        left, right = max(lo, center-h/2), min(hi, center+h/2)
        sites.append(center if lo <= center <= hi else (left+right)/2)
    return sites


def extrema_geometries(c, g, sites):
    # Enumerate displayed columns directly. Interpolation at every legal
    # state's relative coordinate gives the unique affine function with
    # the chosen endpoint images.
    columns = zip(*(tuple(map(Q,g[s])) for s in c))
    options = []
    for column in columns:
        lo, hi = min(column), max(column)
        if lo == hi:
            options.append([tuple(str(site) for _ in c) for site in sites])
        else:
            options.append([
                tuple(str(left + (right-left)*(x-lo)/(hi-lo)) for x in column)
                for left,right in combinations(sites,2)])
    yield {s: [str(Q(x)) for x in g[s]] for s in c}
    for selected in product(*options):
        yield {s: [column[i] for column in selected] for i,s in enumerate(c)}


def geometry_maps(spec):
    d, c = spec["design"], spec["legal"]
    if d["geometry"] == "affine":
        g = spec["geometry"]
        if d["charts"] == "grid_extrema":
            lo, hi = map(Q, spec["viewport"])
            yield from extrema_geometries(c, g, cell_sites(lo, hi, Q(spec["grid"])))
            return
        for chart in d["charts"]:
            def image(s):
                return [str(Q(b) + sum(Q(a)*Q(x) for a,x in zip(row,g[s])))
                        for b,row in zip(chart["offset"], chart["matrix"])]
            yield {s: image(s) for s in c}
    else:
        lo, hi = map(Q, spec["viewport"])
        site = cell_sites(lo, hi, Q(spec["grid"]))
        tasks = list(dict.fromkeys(spec["task"][s] for s in c))
        for dimension in range(1, d["max_dimension"]+1):
            if len(tasks) > len(site)**dimension:
                continue
            for assignment in permutations(product(site, repeat=dimension), len(tasks)):
                by_task = dict(zip(tasks, assignment))
                yield {s: list(map(str, by_task[spec["task"][s]])) for s in c}


def command_maps(spec, repair):
    command_sets = []
    mode = spec["design"]["gestures"]
    c = spec["legal"]
    for name in ("gestures", "coupled"):
        commands = []
        for cmd in spec[name]:
            trans = cmd["transition"]
            if mode != "fixed":
                trans = {s: None if trans[s] is None else repair.get(trans[s]) for s in c}
            commands.append(dict(id=cmd["id"], transition=trans))
        if mode == "complete" and name == "gestures":
            commands += [dict(id="@target:" + s, transition=dict.fromkeys(c, s)) for s in c]
        command_sets.append(commands)
    return command_sets


def candidates(spec):
    for r in repair_maps(spec):
        gestures, coupled = command_maps(spec, r)
        for obs in observation_maps(spec):
            for cues in cue_maps(spec, obs):
                for views in view_maps(spec, r):
                    for geom in geometry_maps(spec):
                        yield dict(repair=r, observation=obs, views=views, cue_tests=cues,
                                   geometry=geom, gestures=gestures, coupled=coupled)


def baseline_candidate(spec):
    base = spec["baseline"]
    if base is None:
        return None
    c = spec["legal"]
    views = []
    for v in spec["views"]:
        p = v["projection"]
        legal_labels = [p[s] for s in c]
        repair = base["view_repairs"].get(v["id"])
        if repair is None:
            repair = {x: x if x in legal_labels else legal_labels[0] for x in p.values()}
        views.append(dict(id=v["id"], projection=p, repair=repair))
    return dict(repair=base["repair"], observation=spec["observation"], views=views,
                cue_tests={v["id"]: [s for s in c if s in v["test"]] for v in spec["cues"]},
                geometry={s: list(map(lambda x: str(Q(x)), spec["geometry"][s])) for s in c},
                gestures=spec["gestures"], coupled=spec["coupled"])


def step(command, s, legal):
    target = command["transition"][s]
    if target is None:
        return "refuse", s
    if target not in legal:
        return "error", s
    return "ok", target


def reachable_observations(s, commands, legal, obs):
    visited, todo = {s}, [s]
    while todo:
        v = todo.pop()
        for command in commands:
            _, w = step(command, v, legal)
            if w not in visited:
                visited.add(w)
                todo.append(w)
    return frozenset(obs[v] for v in visited)


def trace_diff(a, b, commands, legal, obs):
    todo, visited = deque([(a,b)]), {(a,b)}
    while todo:
        x, y = todo.popleft()
        if obs[x] != obs[y]:
            return True
        for command in commands:
            sx, xx = step(command, x, legal)
            sy, yy = step(command, y, legal)
            if sx != sy:
                return True
            if (xx,yy) not in visited:
                visited.add((xx,yy))
                todo.append((xx,yy))
    return False


def evaluate(spec, candidate):
    m, c, tasks = spec["states"], spec["legal"], spec["task"]
    design = spec["design"]
    r, o = candidate["repair"], candidate["observation"]
    q, failures, hard = {}, [], []

    def fail(kind, mandatory=True, **items):
        rec = {"kind": kind, **items}
        failures.append(rec)
        if mandatory:
            hard.append(rec)

    q["valid_retraction"] = valid(r, m, c)
    for s in m:
        if r.get(s) not in c:
            fail("repair_range", state=s, target=r.get(s))
    for s in c:
        if r.get(s) != s:
            fail("repair_fixed", state=s, target=r.get(s))
    baseline = spec["baseline"]
    q["repair_fidelity"] = sorted_json(s for s in spec["preserve_repair"]
        if baseline is not None and r.get(s) in c and r[s] == baseline["repair"].get(s))

    a, al, ale = [], [], []
    local = valid(spec["local_repair"], m, c)
    for law in spec["laws"]:
        truth = set(law["truth"])
        if set(m) <= truth:
            a.append(law["id"])
            al.append(law["id"])
            ale.append(law["id"])
        elif set(c) <= truth:
            if local:
                al.append(law["id"])
            if local or q["valid_retraction"]:
                ale.append(law["id"])
        for s in c:
            if s not in truth:
                fail("law", law["required"], id=law["id"], state=s)
    q.update(laws_A=sorted_json(a), laws_AL=sorted_json(al), laws_ALE=sorted_json(ale))
    satisfied = []
    for constraint in spec["repair_constraints"]:
        image = [r.get(s) for s in constraint["sources"]]
        if image in constraint["allowed"]:
            satisfied.append(constraint["id"])
        else:
            fail("constraint", constraint["required"], id=constraint["id"], targets=image)
    q["constraints"] = sorted_json(satisfied)

    commuting = []
    q["view_size"] = 0
    for v, declaration in zip(candidate["views"], spec["views"]):
        p, repair = v["projection"], v["repair"]
        legal_image = {p[s] for s in c}
        all_image = set(p.values())
        q["view_size"] += len(all_image)
        mark = len(failures)
        req, vid = declaration["required"], v["id"]
        for x in all_image:
            if repair.get(x) not in legal_image:
                fail("view_range", req, id=vid, value=x, target=repair.get(x))
            if x in legal_image and repair.get(x) != x:
                fail("view_fixed", req, id=vid, value=x, target=repair.get(x))
        for s in m:
            left, right = p.get(r.get(s)), repair.get(p[s])
            if left is None or right is None or left != right:
                fail("view_commutation", req, id=vid, state=s, left=left, right=right)
        if mark == len(failures):
            commuting.append(vid)
    q["commuting_views"] = sorted_json(commuting)
    q["observation_size"] = len(set(o.values()))

    evidence, wrong, cue_sets = [], [], []
    mark = len(failures)
    pairs = list(combinations(c,2))
    for cue in spec["cues"]:
        cid = cue["id"]
        test = set(candidate["cue_tests"][cid])
        meaning = set(cue["meaning"])
        cue_sets.append(test)
        for s in c:
            if s in test:
                if s in meaning:
                    evidence.append([cid,s])
                else:
                    wrong.append([cid,s])
                    fail("cue_warrant", id=cid, state=s)
            if s in cue["required_true"] and s not in test:
                fail("cue_required", id=cid, state=s)
        for u,v in pairs:
            if o[u] == o[v] and ((u in test) != (v in test)):
                fail("cue_observable", id=cid, pair=[u,v])
        if ((cue["mode"] == "strengthen" and not test <= set(cue["test"]))
                or (cue["mode"] == "exact" and test != meaning)):
            fail("cue_mode", id=cid)
        if cue["task_pure"] and len({tasks[s] for s in test}) != 1:
            fail("cue_task_pure", id=cid)
    q.update(cue_sound=len(failures)==mark, cue_evidence=sorted_json(evidence),
             unwarranted=sorted_json(wrong))
    cert = []
    for s in c:
        positives = [test for test in cue_sets if s in test]
        if all(tasks[t] == tasks[s] or any(t not in test for test in positives) for t in c):
            cert.append(s)
        else:
            fail("cue_task", design["require_cue_task"], state=s)
    q["cue_certified"] = sorted_json(cert)

    gestures, coupled = candidate["gestures"], candidate["coupled"]
    capabilities = []
    for alphabet, cmds in (("ordinary",gestures), ("coupled",coupled)):
        for cmd in cmds:
            for s in c:
                status, _ = step(cmd, s, c)
                if status == "error":
                    fail("gesture_illegal", alphabet=alphabet,id=cmd["id"],state=s,
                         target=cmd["transition"][s])
                elif status == "ok":
                    capabilities.append([alphabet,cmd["id"],s])
    q["capabilities"] = sorted_json(capabilities)
    reach = {s: reachable_observations(s, gestures, c, o) for s in c}
    q["E0"] = sorted_json([u,v] for u,v in pairs if o[u] != o[v])
    q["E1"] = sorted_json([u,v] for u,v in pairs if (o[u],reach[u]) != (o[v],reach[v]))
    q["E2"] = sorted_json([u,v] for u,v in pairs if trace_diff(u,v,gestures,c,o))
    q["E3"] = sorted_json([u,v] for u,v in pairs if trace_diff(u,v,gestures+coupled,c,o))

    geom = {s: tuple(map(Q, candidate["geometry"][s])) for s in c}
    lo, hi = map(Q, spec["viewport"])
    h = Q(spec["grid"])
    snap_vectors = {s: tuple(snap(x,h) for x in geom[s]) for s in c}
    margins, separations = [], []
    q.update(dimension=len(geom[c[0]]), viewport_ok=True, grid_adequate=True,
             observation_adequate=True)
    for s in c:
        for j,(x,k) in enumerate(zip(geom[s], snap_vectors[s])):
            margins.append(h/2 - abs(x-k*h))
            if not lo <= x <= hi:
                q["viewport_ok"] = False
                fail("viewport", state=s, coordinate=j, value=str(x))
    for u,v in pairs:
        if tasks[u] == tasks[v]:
            continue
        separations.append(max(abs(x-y) for x,y in zip(geom[u],geom[v]))/2)
        if snap_vectors[u] == snap_vectors[v]:
            q["grid_adequate"] = False
            fail("grid_collision", design["require_grid"], pair=[u,v], value=list(snap_vectors[u]))
        if o[u] == o[v]:
            q["observation_adequate"] = False
            fail("observation_collision",design["require_observation_task"],pair=[u,v])
    q["grid_margin"] = str(min(margins))
    q["task_radius"] = str(min(separations)) if separations else "inf"
    if spec.get("points") is not None:
        q["voronoi_margin"] = None
        if q["valid_retraction"]:
            coord = {s: tuple(map(Q,spec["points"][s])) for s in m}
            margins = []
            for s in m:
                x, chosen = coord[s], coord[r[s]]
                for z in c:
                    if z == r[s]:
                        continue
                    competitor = coord[z]
                    gap = sum((a-b)**2 - (a-d)**2 for a,b,d in zip(x,competitor,chosen))
                    normal = 2*sum(abs(b-d) for b,d in zip(competitor,chosen))
                    margins.append(gap/normal)
            q["voronoi_margin"] = str(min(margins)) if margins else "inf"
    q["contract_satisfied"] = not hard
    return dict(quality=q, failures=sorted_json(failures), hard_failures=sorted_json(hard))


REVERSE = {"view_size", "observation_size", "dimension", "unwarranted"}


def compare_value(a, b):
    if a == b:
        return "equal"
    if a is None or b is None:
        return "incomparable"
    if isinstance(a, list):
        x, y = {key(v) for v in a}, {key(v) for v in b}
        if x == y:
            return "equal"
        if x < y:
            return "worse"
        if x > y:
            return "better"
        return "incomparable"
    if isinstance(a, str):
        if a == "inf":
            return "better"
        if b == "inf":
            return "worse"
        a, b = Q(a), Q(b)
    return "better" if a > b else "worse"


def difference(a,b):
    if isinstance(a,list):
        left, right = {key(v): v for v in a}, {key(v): v for v in b}
        return dict(gained=[left[k] for k in sorted(left.keys()-right.keys())],
                    lost=[right[k] for k in sorted(right.keys()-left.keys())])
    if a == b:
        return "0"
    if a is None or b is None:
        return None
    if a == "inf":
        return "inf"
    if b == "inf":
        return "-inf"
    return str(Q(a)-Q(b))


def compare(after, before, detailed=True):
    coordinates = {}
    for name in after:
        a, b = after[name], before[name]
        coordinates[name] = compare_value(b,a) if name in REVERSE else compare_value(a,b)
    directions = set(coordinates.values()) - {"equal"}
    relation = "incomparable"
    if not directions:
        relation = "equivalent"
    elif directions == {"better"}:
        relation = "dominates"
    elif directions == {"worse"}:
        relation = "dominated"
    result = dict(coordinates=coordinates, relation=relation)
    if detailed:
        changes = {}
        for name,a in after.items():
            b = before[name]
            delta = difference(b,a) if name in REVERSE else difference(a,b)
            changes[name] = dict(before=b,after=a,improvement=delta)
        result["changes"] = changes
    return result


def witnesses(spec, baseline, generated, admissible, improves):
    m, c, tasks = spec["states"], spec["legal"], spec["task"]
    proofs = []
    for law in spec["laws"]:
        if law["required"]:
            proofs.extend(dict(kind="legal_law_counterexample",law=law["id"],state=s)
                          for s in c if s not in law["truth"])
    for s in m:
        requirements = []
        possible = set(c)
        for view in spec["views"]:
            if view["required"] and not view["enrich"]:
                p = view["projection"]
                choices = [u for u in c if p[u] == p[s]]
                if choices:
                    possible.intersection_update(choices)
                    requirements.append(dict(view=view["id"],value=p[s],targets=choices))
        if requirements and not possible:
            proofs.append(dict(kind="coupled_view_conflict",state=s,requirements=requirements))
    if baseline and baseline["audit"]["quality"]["valid_retraction"]:
        r = baseline["candidate"]["repair"]
        for v in spec["views"]:
            p = v["projection"]
            for a,b in combinations(m,2):
                if p[a] == p[b] and p[r[a]] != p[r[b]]:
                    proofs.append(dict(kind="fixed_repair_fiber",view=v["id"],pair=[a,b],
                                       projected=p[a],repaired=[p[r[a]],p[r[b]]]))
    obs = spec["observation"]
    for cue in spec["cues"]:
        if cue["mode"] == "exact":
            truth = cue["meaning"]
            for a,b in combinations(c,2):
                if obs[a] == obs[b] and ((a in truth) != (b in truth)):
                    proofs.append(dict(kind="observation_kernel",cue=cue["id"],pair=[a,b]))
    design = spec["design"]
    if design["geometry"] == "affine":
        if design["charts"] == "grid_extrema":
            dims = {len(spec["geometry"][c[0]])}
        else:
            dims = {len(chart["matrix"]) for chart in design["charts"]}
        for a,b in combinations(c,2):
            if tasks[a] != tasks[b] and list(map(Q,spec["geometry"][a])) == list(map(Q,spec["geometry"][b])):
                proofs.append(dict(kind="affine_kernel",pair=[a,b]))
    else:
        dims = range(1,design["max_dimension"] + 1)
    h = Q(spec["grid"])
    lo, hi = map(Q,spec["viewport"])
    count = snap(hi,h) - snap(lo,h) + 1
    n = len(set(tasks.values()))
    for d in dims:
        cells = count**d
        if n > cells:
            proofs.append(dict(kind="packing",dimension=d,task_classes=n,cells=cells))
    if not admissible:
        proofs.append(dict(kind="finite_exhaustion",generated=generated,admissible=0))
    if baseline and not improves:
        proofs.append(dict(kind="no_cost_free",generated=generated,admissible=admissible,dominators=0))
    return sorted_json(proofs)


def check(spec, report):
    """Raise ValueError on a false claim; return True on a complete valid result."""
    from finite_input import normalize, no_floats
    spec = normalize(spec)
    no_floats(report)
    if not isinstance(report, dict):
        raise ValueError("result must be a JSON record")
    header = dict(schema="q103.finite.result/1",id=spec["id"],
                  scope="exhaustive declared finite design contract")
    if set(report) != set(header) | {"baseline","counts","frontier","obstructions","status"}:
        raise ValueError("wrong finite report fields")
    for name,value in header.items():
        check_equal(name, report[name], value)
    base = baseline_candidate(spec)
    baseline = None if base is None else dict(candidate=base, audit=evaluate(spec,base))
    check_equal("baseline", report["baseline"], baseline)

    # Group equal objective tuples. Determine maximal tuples independently
    # from pairwise comparisons; every candidate in each maximal class belongs
    # to the requested concrete frontier.
    seen, groups = set(), {}
    admissible, improves = 0, False
    for candidate in candidates(spec):
        identity = key(candidate)
        if identity in seen:
            continue
        seen.add(identity)
        audit = evaluate(spec,candidate)
        if audit["hard_failures"]:
            continue
        admissible += 1
        quality = audit["quality"]
        code = key(quality)
        if code not in groups:
            delta = None if baseline is None else compare(quality, baseline["audit"]["quality"])
            if delta and delta["relation"] == "dominates":
                improves = True
            groups[code] = (quality, delta, [])
        _, delta, members = groups[code]
        members.append((identity, dict(candidate=candidate, audit=audit, comparison=delta)))

    maxima = []
    for code,(quality,delta,members) in groups.items():
        if all(other_code == code or compare(other[0],quality,False)["relation"] != "dominates"
               for other_code,other in groups.items()):
            maxima.extend(members)
    frontier = [row for _,row in sorted(maxima, key=lambda x: x[0])]
    counts = dict(generated=len(seen), admissible=admissible, frontier=len(frontier))
    check_equal("exhaustive counts", report["counts"], counts)
    check_equal("complete nondominated frontier", report["frontier"], frontier)
    proofs = witnesses(spec,baseline,len(seen),admissible,improves)
    check_equal("obstruction witnesses", report["obstructions"], proofs)
    if not admissible:
        status = "infeasible"
    elif baseline is None:
        status = "synthesized"
    elif improves:
        status = "strict_repair"
    elif not baseline["audit"]["hard_failures"]:
        status = "already_pareto"
    else:
        status = "tradeoff_only"
    check_equal("status",report["status"],status)
    return True
