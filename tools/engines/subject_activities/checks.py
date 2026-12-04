"""Read native certificates and independently check the permitted token arrangements."""
from itertools import combinations, permutations

from activities import Source, scalar, norm


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def subsets(items):
    for size in range(len(items) + 1):
        for entries in combinations(items, size):
            yield frozenset(entries)


def native_proof(s, target, premises, proof, positive):
    e = s.labels.index(target)
    if s.kind == "graph":
        endpoints = {r["id"]: (r["u"], r["v"]) for r in s.edges}
        start, end = endpoints[target]
        if positive:
            vertices, edges = proof["vertices"], proof["edges"]
            ensure(proof["kind"] == "path" and len(vertices) == len(edges) + 1
                   and vertices[0] == start and vertices[-1] == end and set(edges) <= premises
                   and all({*endpoints[edge]} == {a,b}
                           for a,b,edge in zip(vertices, vertices[1:], edges)), "Invalid native path")
        else:
            colors = proof["values"]
            ensure(proof["kind"] == "vertex_coloring" and set(colors) == set(s.vertices)
                   and colors[start] != colors[end] and proof["target_endpoints"] == [start,end]
                   and all(colors[endpoints[i][0]] == colors[endpoints[i][1]] for i in premises),
                   "Coloring does not separate target endpoints")
    elif s.kind == "vectors":
        if positive:
            coefficients = proof["coefficients"]
            ensure(proof["kind"] == "linear_combination" and set(coefficients) <= premises,
                   "Combination uses an unavailable measurement")
            for j in range(s.dimension):
                total = sum(scalar(c,s.p) * s.vectors[s.labels.index(label)][j] for label,c in coefficients.items())
                ensure(norm(total,s.p) == s.vectors[e][j], "Wrong combination value")
        else:
            z = [scalar(x,s.p) for x in proof["coordinates"]]
            ensure(proof["kind"] == "annihilating_functional" and len(z) == s.dimension,
                   "Invalid functional")
            def value(label):
                return norm(sum(x*y for x,y in zip(s.vectors[s.labels.index(label)], z)), s.p)
            ensure(all(value(i) == 0 for i in premises) and value(target) == proof["target_value"] == 1
                   and proof["retained_values"] == 0, "Functional fails its native reading")
    else:
        mask = sum(1 << s.labels.index(p) for p in premises)
        eligible = [i for i,row in enumerate(s.truth_rows) if row & mask == mask]
        if positive:
            ensure(proof["kind"] == "finite_entailment" and proof["satisfying_valuation_indices"] == eligible
                   and proof["vacuous"] is (not eligible) and all(s.truth_rows[i] & (1<<e) for i in eligible),
                   "Incorrect finite logical consequence")
        else:
            i = proof["index"]
            ensure(proof["kind"] == "valuation" and i in eligible and not s.truth_rows[i] & (1<<e)
                   and proof["true_atoms"] == s.names(s.truth_rows[i]), "Incorrect countervaluation")


def audit(data, report, k):
    s = Source(data)
    ensure(report["source"] == data and report["policy"] == "all minimal positive and negative entailment certificates",
           "Unknown input or activity policy")
    families = report["families"]
    ensure(sorted(f["target"] for f in families) == sorted(s.labels), "Missing target")
    requirements, expected_status = {}, []
    for family in families:
        target = family["target"]
        available = set(s.labels) - {target}
        groups = {}
        for kind, key in [("W","supports"), ("B","blockers")]:
            groups[kind] = set()
            for record in family[key]:
                chosen = frozenset(record["elements"])
                ensure(len(chosen) == len(record["elements"]) and chosen <= available and chosen not in groups[kind],
                       "Invalid or duplicate certificate")
                groups[kind].add(chosen)
                positive = kind == "W"
                premises = chosen if positive else available - chosen
                if not positive:
                    ensure(set(record["retained"]) == premises, "Wrong remaining native assertions")
                native_proof(s,target,premises,record["witness" if positive else "countermodel"],positive)
                edit = "remove" if positive else "restore"
                checks = record["minimality"]
                ensure(sorted(c[edit] for c in checks) == sorted(chosen), "Missing minimality evidence")
                for c in checks:
                    amended = premises - {c[edit]} if positive else premises | {c[edit]}
                    native_proof(s,target,amended,c["countermodel" if positive else "witness"],not positive)
            if groups[kind] and groups[kind] != {frozenset()}:
                requirements[kind+":"+target] = groups[kind]
        for premises in subsets(available):
            entails = any(w <= premises for w in groups["W"])
            fails = any(d.isdisjoint(premises) for d in groups["B"])
            ensure(entails != fails, "Certificates leave an entailment undecided or contradictory")
        if not groups["W"]:
            expected_status.append({"target":target,"status":"no_alternative_entailment","blocking_deletion":[]})
        if frozenset() in groups["W"]:
            expected_status.append({"target":target,"status":"entailed_without_premises","blocking_deletion":None})
    ensure(sorted(report["statuses"], key=lambda r:r["target"]) == sorted(expected_status,key=lambda r:r["target"]),
           "Wrong trivial or unavailable target status")
    caps = report["active_capabilities"]
    ensure(sorted(c["id"] for c in caps) == sorted(requirements), "Missing capability")
    for c in caps:
        ensure(c["id"] == c["kind"]+":"+c["target"] and
               {frozenset(r) for r in c["required_sets"]} == requirements[c["id"]], "Incorrect capability")
    display = report["display"]
    ensure(type(k) is int and k >= 1 and display["interval_budget"] == k, "Wrong interval budget")
    def profile(order):
        pos = {label:i for i,label in enumerate(order)}
        def accessible(subset):
            indices = {pos[label] for label in subset}
            return sum(i-1 not in indices for i in indices) <= k
        return frozenset(c for c, sets in requirements.items() if all(accessible(r) for r in sets))
    counts = {}
    for order in permutations(s.labels):
        p = profile(order)
        counts[p] = counts.get(p,0) + 1
    ensure(display["orders_checked"] == sum(counts.values()) and display["distinct_profiles"] == len(counts),
           "Wrong number of line arrangements")
    maximal = {p for p in counts if not any(p < other for other in counts)}
    cards = display["maximal_profiles"]
    ensure(len(cards) == len(maximal) and {frozenset(c["capabilities"]) for c in cards} == maximal,
           "Incorrect maximal choices")
    for c in cards:
        order = c["order"]
        ensure(sorted(order) == sorted(s.labels) and profile(order) == set(c["capabilities"]) and
               c["orders_with_exact_profile"] == counts[profile(order)], "Line fails its promised selection")
    feasible = {part for p in maximal for part in subsets(p)}
    blocked = {part for part in subsets(requirements) if part not in feasible and
               all(part - {cap} in feasible for cap in part)}
    ensure({frozenset(m) for m in display["minimal_infeasible_bundles"]} == blocked, "Incomplete conflicts")
    grouped = {}
    for cap in requirements:
        signature = frozenset(p for p in counts if cap in p)
        grouped.setdefault(signature,set()).add(cap)
    ensure({frozenset(g) for g in grouped.values() if len(g)>1} ==
           {frozenset(g) for g in display["device_equivalent_capabilities"]}, "Incorrect decision equivalence")
