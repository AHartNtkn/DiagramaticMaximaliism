#!/usr/bin/env python3
"""Independent exact mathematical checks for q106.spec/1.

No discovery module is imported.  All finite structural claims are derived
again from the raw signature tables.
"""
import argparse
from itertools import combinations, combinations_with_replacement, product
import json
import math

try:
    from . import verify_carriers
    from . import verify_coupling
except ImportError:
    import verify_carriers
    import verify_coupling


def require(condition, message):
    if not condition:
        raise ValueError(message)


def no_floats(value):
    if isinstance(value, dict):
        for child in value.values():
            no_floats(child)
    elif isinstance(value, list):
        for child in value:
            no_floats(child)
    elif isinstance(value, float):
        raise ValueError("floating-point arithmetic is not permitted")


def validate_source(spec):
    no_floats(spec)
    require(type(spec) is dict and spec.get("schema") == "q106.spec/1", "wrong source schema")
    require(set(spec) <= {"schema", "sorts", "operations", "relations", "policy"}, "unknown source field")
    require(type(spec.get("sorts")) is list and spec["sorts"], "nonempty sorts list required")
    sizes = {}
    for declaration in spec["sorts"]:
        require(type(declaration) is dict and set(declaration) == {"id", "elements"}, "sort declaration fields")
        name, elements = declaration["id"], declaration["elements"]
        require(type(name) is str and name and name not in sizes, "sort identifiers must be distinct nonempty strings")
        require(type(elements) is list and elements and all(type(a) is str and a for a in elements) and len(set(elements)) == len(elements), "sort elements must be distinct nonempty strings")
        sizes[name] = len(elements)
    seen = set()
    for category in ("operations", "relations"):
        require(type(spec.get(category)) is list, "signature category must be a list")
        for declaration in spec[category]:
            fields = {"id", "inputs", "table"} | ({"output"} if category == "operations" else set())
            require(type(declaration) is dict and set(declaration) == fields, "signature declaration fields")
            name, inputs, table = declaration["id"], declaration["inputs"], declaration["table"]
            require(type(name) is str and name and name not in seen, "signature identifiers must be distinct nonempty strings")
            seen.add(name)
            require(type(inputs) is list and all(type(s) is str and s in sizes for s in inputs), "unknown input sort")
            require(len(inputs) in (range(3) if category == "operations" else range(1, 4)), "unsupported signature arity")
            bound = 2
            if category == "operations":
                require(type(declaration["output"]) is str and declaration["output"] in sizes, "unknown output sort")
                bound = sizes[declaration["output"]]
            require(type(table) is list and len(table) == math.prod(sizes[s] for s in inputs), "table has wrong size")
            require(all(type(a) is int and 0 <= a < bound for a in table), "table entry is not a valid integer index")
    require(type(spec.get("policy", {})) is dict, "policy must be a mapping")
    return sizes


def tuples(sizes):
    return product(*(range(size) for size in sizes))


def index_of(values, sizes):
    index = 0
    for value, size in zip(values, sizes):
        index = index * size + value
    return index


def canonical_partition(labels):
    numbering = {}
    return tuple(numbering.setdefault(label, len(numbering)) for label in labels)


def translations(n, operations):
    result = []
    for op in operations:
        if op["arity"] == 1:
            result.append(tuple(op["table"]))
        elif op["arity"] == 2:
            result.extend(tuple(op["table"][a*n+b] for a in range(n)) for b in range(n))
            result.extend(tuple(op["table"][a*n+b] for b in range(n)) for a in range(n))
    return sorted(set(result))


def close_partition(n, unary_maps, seeds):
    roots = list(range(n))

    def find(a):
        while roots[a] != a:
            roots[a] = roots[roots[a]]
            a = roots[a]
        return a

    pending = list(seeds)
    while pending:
        a, b = pending.pop()
        x, y = find(a), find(b)
        if x == y:
            continue
        roots[y] = x
        pending.extend((mapping[a], mapping[b]) for mapping in unary_maps)
    return canonical_partition([find(a) for a in range(n)])


def partition_pairs(partition):
    first = {}
    pairs = []
    for a, label in enumerate(partition):
        if label in first:
            pairs.append((first[label], a))
        else:
            first[label] = a
    return pairs


def all_congruences(n, operations):
    maps = translations(n, operations)
    identity = tuple(range(n))
    principals = sorted({close_partition(n, maps, [(a, b)]) for a in range(n) for b in range(a + 1, n)})
    principal_pairs = [partition_pairs(partition) for partition in principals]
    known = {identity}
    pending = [identity]
    while pending:
        current = pending.pop()
        seeds = partition_pairs(current)
        for extra in principal_pairs:
            joined = close_partition(n, maps, seeds + extra)
            if joined not in known:
                known.add(joined)
                pending.append(joined)
    return sorted(known)


def compatibility_witness(n, operations, partition):
    for operation in operations:
        images = {}
        for args, output in zip(tuples([n] * operation["arity"]), operation["table"]):
            key = tuple(partition[a] for a in args)
            if key in images and partition[images[key][1]] != partition[output]:
                return {"operation": operation["symbol"], "left": list(images[key][0]), "right": list(args)}
            images[key] = (args, output)
    return None


def finer(first, second):
    images = {}
    for a, b in zip(first, second):
        if a in images and images[a] != b:
            return False
        images[a] = b
    return True


def meet_partitions(partitions, n):
    if not partitions:
        return (0,) * n
    return canonical_partition([tuple(partition[a] for partition in partitions) for a in range(n)])


def quotient(local, partition):
    n = local["n"]
    require(len(partition) == n and canonical_partition(partition) == tuple(partition), "noncanonical quotient map")
    require(compatibility_witness(n, local["operations"], partition) is None, "partition is not an operation congruence")
    qn = max(partition) + 1
    representatives = [partition.index(a) for a in range(qn)]
    operations = []
    for op in local["operations"]:
        operations.append({"symbol": op["symbol"], "arity": op["arity"],
                           "table": [partition[op["table"][index_of([representatives[a] for a in args], [n] * op["arity"])]]
                                     for args in tuples([qn] * op["arity"])]})
    relations = []
    for relation in local.get("relations", []):
        image = {tuple(partition[a] for a in args) for args, value in zip(tuples([n] * relation["arity"]), relation["table"]) if value}
        relations.append({"symbol": relation["symbol"], "arity": relation["arity"],
                          "table": [int(args in image) for args in tuples([qn] * relation["arity"])]})
    return {"n": qn, "operations": operations, "relations": relations}


def rectangular_lift(sizes, table, maps_by_argument):
    rows = list(tuples(sizes))
    positive = [args for args, value in zip(rows, table) if value]
    selections = list(product(*maps_by_argument))
    images = [{tuple(mapping[a] for mapping, a in zip(selection, args)) for args in positive}
              for selection in selections]
    for args, value in zip(rows, table):
        accepted = all(tuple(mapping[a] for mapping, a in zip(selection, args)) in image
                       for selection, image in zip(selections, images))
        if accepted != bool(value):
            return {"holds": False, "counterexample": list(args)}
    return {"holds": True, "counterexample": None}


def kernel_descent(sizes, table, input_maps, output_map):
    observed = {}
    for args, output in zip(tuples(sizes), table):
        key = tuple(mapping[a] for mapping, a in zip(input_maps, args))
        value = output_map[output]
        if key in observed and observed[key][1] != value:
            return {"holds": False, "left": list(observed[key][0]), "right": list(args)}
        observed.setdefault(key, (args, value))
    return {"holds": True, "left": None, "right": None}


DEFAULT_POLICY = {
    "families": ["boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal", "projective"],
    "fields": ["Q", 2, 3, 5, 7], "max_factors": 2, "scalar_limit": 4,
    "max_perm_degree": 6, "max_group_orbits": 2,
    "coupling": ["affine", "lattice", "permute", "simplex", "matrix_action", "projective"]}


def normalize_policy(source):
    require(set(source) <= set(DEFAULT_POLICY), "unknown policy key")
    policy = {key: list(value) if isinstance(value, list) else value for key, value in DEFAULT_POLICY.items()}
    policy.update(source)
    for key in ("families", "coupling"):
        require(type(policy[key]) is list and all(type(value) is str and value in DEFAULT_POLICY[key] for value in policy[key])
                and len(set(policy[key])) == len(policy[key]), "unknown or repeated policy alternative")
    require(type(policy["fields"]) is list and len(set(policy["fields"])) == len(policy["fields"]), "invalid field policy")
    for declared in policy["fields"]:
        require(declared == "Q" or (type(declared) is int and declared >= 2 and all(declared % divisor for divisor in range(2, math.isqrt(declared)+1))), "policy field is not Q or prime")
    for key in ("max_factors", "scalar_limit", "max_perm_degree", "max_group_orbits"):
        require(type(policy[key]) is int and policy[key] >= (1 if key == "max_factors" else 0), "invalid finite enumeration bound")
    return policy


def local_source(spec, sort_id):
    size = len(next(sort["elements"] for sort in spec["sorts"] if sort["id"] == sort_id))
    return {"n": size,
            "operations": [{"symbol": op["id"], "arity": len(op["inputs"]), "table": op["table"]}
                           for op in spec["operations"] if op["output"] == sort_id and all(s == sort_id for s in op["inputs"])],
            "relations": [{"symbol": relation["id"], "arity": len(relation["inputs"]), "table": relation["table"]}
                          for relation in spec["relations"] if all(s == sort_id for s in relation["inputs"])]}


def relation_lift(spec, relation, selected):
    sizes = {sort["id"]: len(sort["elements"]) for sort in spec["sorts"]}
    distinct = list(dict.fromkeys(relation["inputs"]))
    rows = list(tuples([sizes[s] for s in relation["inputs"]]))
    projected = []
    strong = []
    for choice in product(*(selected[s] for s in distinct)):
        mapping = dict(zip(distinct, choice))
        maps = [mapping[s] for s in relation["inputs"]]
        positive = {tuple(partition[a] for partition, a in zip(maps, args)) for args, value in zip(rows, relation["table"]) if value}
        negative = {tuple(partition[a] for partition, a in zip(maps, args)) for args, value in zip(rows, relation["table"]) if not value}
        projected.append((maps, positive))
        strong.append(positive.isdisjoint(negative))
    counterexample = next((list(args) for args, value in zip(rows, relation["table"]) if not value and
                          all(tuple(partition[a] for partition, a in zip(maps, args)) in positive for maps, positive in projected)), None)
    return {"id": relation["id"], "lifts": counterexample is None, "strong": strong,
            "image_sizes": [len(positive) for _, positive in projected], "witness": counterexample}


def structural_catalogue(spec, policy):
    sizes = {sort["id"]: len(sort["elements"]) for sort in spec["sorts"]}
    partitions_by_sort = {}
    reports = []
    for sort in spec["sorts"]:
        name, n = sort["id"], len(sort["elements"])
        local = local_source(spec, name)
        partitions = all_congruences(n, local["operations"])
        partitions_by_sort[name] = partitions
        records = []
        for partition in partitions:
            require(compatibility_witness(n, local["operations"], partition) is None, "internal independent congruence calculation")
            size = max(partition)+1
            representatives = [partition.index(i) for i in range(size)]
            larger = [other for other in partitions if other != partition and finer(partition, other)]
            monolith = next(([a, b] for a, b in combinations(range(size), 2)
                             if all(other[representatives[a]] == other[representatives[b]] for other in larger)), None)
            records.append({"partition": list(partition), "quotient_size": size, "si": monolith is not None, "monolith": monolith})
        eligible = [index for index, partition in enumerate(partitions) if max(partition) > 0]
        choices = [(0,)] if n == 1 else [choice for count in range(1, policy["max_factors"]+1)
                                       for choice in combinations_with_replacement(eligible, count)
                                       if meet_partitions([partitions[index] for index in choice], n) == tuple(range(n))]
        decompositions = []
        for choice in choices:
            selected = [partitions[index] for index in choice]
            lifts = [relation_lift(spec, relation, {name: selected}) for relation in spec["relations"] if all(s == name for s in relation["inputs"])]
            decompositions.append({"quotients": list(choice), "direct": math.prod(max(partition)+1 for partition in selected) == n,
                                   "relations": lifts})
        reports.append({"id": name, "congruences": records, "decompositions": decompositions})
    edges = set()
    descent = []
    for operation in spec["operations"]:
        if all(s == operation["output"] for s in operation["inputs"]):
            continue
        edges.update((s, operation["output"]) for s in operation["inputs"])
        choices = product(*(range(len(partitions_by_sort[s])) for s in operation["inputs"]), range(len(partitions_by_sort[operation["output"]])))
        for selected in choices:
            inputs, output = selected[:-1], selected[-1]
            result = kernel_descent([sizes[s] for s in operation["inputs"]], operation["table"],
                                    [partitions_by_sort[s][index] for s, index in zip(operation["inputs"], inputs)],
                                    partitions_by_sort[operation["output"]][output])
            witness = None if result["holds"] else [result["left"], result["right"]]
            descent.append({"id": operation["id"], "inputs": list(inputs), "output": output,
                            "descends": result["holds"], "witness": witness})
    return {"sorts": reports, "dependency_edges": [list(edge) for edge in sorted(edges)], "cross_descent": descent}


COST_AXES = ["stored_scalar_coordinates", "negative_native_within_laws",
             "negative_native_cross_laws", "factor_count", "internal_seams"]
SCOPE = ("Exact Pareto frontier of the declared finite structural and coupling catalogue; "
         "external laws are transported on the injective joint image, not claimed native. "
         "Enumeration may be exponential; no global geometry optimality claim.")


def flat_coordinates(factors, element):
    return tuple(verify_carriers.rational(value) if type(value) is list else value
                 for factor in factors for value in factor["coordinates"][element])


def native_relation_catalogue(spec, selected, lifts):
    sizes = {sort["id"]: len(sort["elements"]) for sort in spec["sorts"]}
    lift_map = {lift["id"]: lift for lift in lifts}
    result = []
    for relation in spec["relations"]:
        inputs, table = relation["inputs"], relation["table"]
        arity, descriptor = len(inputs), None
        if not any(table):
            descriptor = {"kind": "false"}
        elif all(table):
            descriptor = {"kind": "true"}
        elif len(set(inputs)) == 1 and lift_map[relation["id"]]["lifts"]:
            tests = []
            for i, factor in enumerate(selected[inputs[0]]):
                native = next((native for native in factor["carrier"]["relations"] if native["symbol"] == relation["id"]), None)
                if native is None:
                    break
                tests.append({"factors": [i]*arity, "native": native})
            if len(tests) == len(selected[inputs[0]]):
                descriptor = {"kind": "factorwise", "tests": tests}
        if descriptor is None and len(set(inputs)) == 1:
            rows = [[flat_coordinates(selected[s], a) for s, a in zip(inputs, args)]
                    for args in tuples([sizes[s] for s in inputs])]
            for first, second in combinations(range(arity), 2):
                if table == [int(row[first] == row[second]) for row in rows]:
                    descriptor = {"kind": "coordinate_equal", "arguments": [first, second]}
                    break
            if descriptor is None and arity > 1 and table == [int(all(vector == row[0] for vector in row[1:])) for row in rows]:
                descriptor = {"kind": "coordinate_all_equal"}
            if descriptor is None and arity == 2 and all(factor["carrier"]["domain"]["kind"] == "chain_product" for factor in selected[inputs[0]]):
                if table == [int(all(a <= b for a, b in zip(row[0], row[1]))) for row in rows]:
                    descriptor = {"kind": "coordinate_le"}
                elif table == [int(all(a >= b for a, b in zip(row[0], row[1]))) for row in rows]:
                    descriptor = {"kind": "coordinate_ge"}
        if descriptor is not None:
            result.append({"id": relation["id"], "descriptor": descriptor})
    return result


def verify_joint_relation(relation, descriptor, selected, sizes):
    kind, inputs = descriptor["kind"], relation["inputs"]
    for args, value in zip(tuples([sizes[s] for s in inputs]), relation["table"]):
        if kind in ("true", "false"):
            actual = kind == "true"
        elif kind == "factorwise":
            actual = True
            for test in descriptor["tests"]:
                factors = [selected[s][i] for s, i in zip(inputs, test["factors"])]
                vectors = [factor["coordinates"][a] for factor, a in zip(factors, args)]
                actual = actual and verify_carriers.relation_value(factors[0]["carrier"]["domain"], test["native"], vectors)
        else:
            vectors = [flat_coordinates(selected[s], a) for s, a in zip(inputs, args)]
            if kind == "coordinate_equal":
                first, second = descriptor["arguments"]
                actual = vectors[first] == vectors[second]
            elif kind == "coordinate_all_equal":
                actual = all(vector == vectors[0] for vector in vectors[1:])
            elif kind == "coordinate_le":
                actual = all(a <= b for a, b in zip(*vectors))
            elif kind == "coordinate_ge":
                actual = all(a >= b for a, b in zip(*vectors))
            else:
                raise ValueError("unknown joint relation primitive")
        require(bool(value) == actual, "joint native predicate equivalence fails")


def rational_cycle_obstructions(spec, operation, selected, sizes):
    if len(operation["inputs"]) != 2:
        return []
    result = []
    for argument, name in enumerate(operation["inputs"]):
        if name != operation["output"] or len(selected[name]) != 1:
            continue
        factor = selected[name][0]
        candidate = factor["carrier"]
        if candidate["domain"]["kind"] != "Q" or candidate["dimension"] != 1:
            continue
        other = 1-argument
        found = None
        for fixed in range(sizes[operation["inputs"][other]]):
            mapping = []
            for a in range(sizes[name]):
                args = [a, fixed] if argument == 0 else [fixed, a]
                mapping.append(operation["table"][index_of(args, [sizes[s] for s in operation["inputs"]])])
            for start in range(sizes[name]):
                cycle, at = [], start
                while at not in cycle:
                    cycle.append(at)
                    at = mapping[at]
                if at == start and len(cycle) >= 3 and len({factor["partition"][a] for a in cycle}) == len(cycle):
                    found = {"kind": "rational_line_cycle", "output_factor": 0,
                             "target_argument": argument, "fixed": fixed, "cycle": cycle,
                             "scope": "affine maps over Q on a one-dimensional target"}
                    break
            if found is not None:
                break
        if found is not None:
            result.append(found)
    return result


def coupling_catalogue(spec, operation, selected, sizes, policy):
    sources = [selected[s] for s in operation["inputs"]]
    targets = selected[operation["output"]]
    input_sizes = [sizes[s] for s in operation["inputs"]]
    alternatives = [verify_coupling.primitive_kinds(input_sizes, operation["table"], sources, target, policy) for target in targets]
    failed = [i for i, choices in enumerate(alternatives) if not choices]
    if failed:
        obstructions = [{"kind": "coupling_catalogue_empty", "output_factors": failed,
                         "scope": "the declared finite typed primitive catalogue"}]
        obstructions.extend(rational_cycle_obstructions(spec, operation, selected, sizes))
        return set(), obstructions
    possible = {frozenset().union(*(verify_coupling.support(kind) for kind in choices)) for choices in product(*alternatives)}
    minimal = {support for support in possible if not any(other < support for other in possible)}
    return minimal, []


def dominates(first, second):
    numeric = all(a <= b for a, b in zip(first[0], second[0]))
    a, b = frozenset(first[1]), frozenset(second[1])
    return numeric and a <= b and (first[0] != second[0] or a < b)


def _check(spec, certificate):
    sizes = validate_source(spec)
    policy = normalize_policy(spec.get("policy", {}))
    no_floats(certificate)
    require(type(certificate) is dict and set(certificate) == {
        "schema", "policy", "scope", "cost_axes", "structure", "factors", "candidates",
        "coupling_obstructions", "obstructions", "frontier"}, "certificate root fields")
    require(certificate["schema"] == "q106.certificate/1", "wrong certificate schema")
    require(certificate["policy"] == policy and certificate["cost_axes"] == COST_AXES and certificate["scope"] == SCOPE, "certificate policy or objective scope")
    analysis = structural_catalogue(spec, policy)
    require(certificate["structure"] == analysis, "incorrect or incomplete structural catalogue")
    reports = {report["id"]: report for report in analysis["sorts"]}
    expected_factor_ids = [(report["id"], i) for report in analysis["sorts"] for i in range(len(report["congruences"]))]
    require(type(certificate["factors"]) is list and [(factor["sort"], factor["quotient"]) for factor in certificate["factors"]] == expected_factor_ids,
            "quotient factor report list is incomplete")
    factor_map, verified = {}, set()
    for factor in certificate["factors"]:
        require(set(factor) == {"sort", "quotient", "candidates", "obstructions"}, "factor report fields")
        name, index = factor["sort"], factor["quotient"]
        local = quotient(local_source(spec, name), reports[name]["congruences"][index]["partition"])
        key = verify_carriers.canonical([local, factor["candidates"], factor["obstructions"]])
        if key not in verified:
            verify_carriers.verify_report(local, factor, policy)
            verified.add(key)
        factor_map[name, index] = factor
    options, empty_sorts = [], []
    for sort in spec["sorts"]:
        name = sort["id"]
        choices = []
        for d, decomposition in enumerate(reports[name]["decompositions"]):
            pools = [factor_map[name, q]["candidates"] for q in decomposition["quotients"]]
            for selection in product(*(range(len(pool)) for pool in pools)):
                record = {"id": name, "decomposition": d, "carriers": list(selection)}
                factors = []
                for q, pool, c in zip(decomposition["quotients"], pools, selection):
                    partition = reports[name]["congruences"][q]["partition"]
                    candidate = pool[c]
                    factors.append({"partition": partition, "carrier": candidate,
                                    "coordinates": [candidate["coordinates"][partition[a]] for a in range(sizes[name])]})
                require(len({verify_carriers.canonical([factor["coordinates"][a] for factor in factors]) for a in range(sizes[name])}) == sizes[name], "joint factor map is not injective")
                choices.append((record, factors))
        options.append(choices)
        if not choices:
            empty_sorts.append(name)
    local_operations = [operation for operation in spec["operations"] if all(s == operation["output"] for s in operation["inputs"])]
    cross_operations = [operation for operation in spec["operations"] if not all(s == operation["output"] for s in operation["inputs"])]
    relations = {relation["id"]: relation for relation in spec["relations"]}
    configuration_data, expected_profiles = {}, set()
    expected_coupling_obstructions = []
    for choice in product(*options):
        records = [record for record, _ in choice]
        config_key = verify_carriers.canonical(records)
        selected = {record["id"]: factors for record, factors in choice}
        lifts = [relation_lift(spec, relation, {name: [factor["partition"] for factor in factors] for name, factors in selected.items()}) for relation in spec["relations"]]
        native = native_relation_catalogue(spec, selected, lifts)
        for record in native:
            verify_joint_relation(relations[record["id"]], record["descriptor"], selected, sizes)
        within = len(local_operations)+sum(len(set(relations[record["id"]]["inputs"])) == 1 for record in native)
        cross_relations = sum(len(set(relations[record["id"]]["inputs"])) > 1 for record in native)
        dimension = sum(factor["carrier"]["dimension"] for factors in selected.values() for factor in factors)
        factor_count = sum(len(factors) for factors in selected.values())
        seams = factor_count-len(selected)
        families = frozenset("family:"+factor["carrier"]["family"] for factors in selected.values() for factor in factors)
        alternatives = []
        for operation in cross_operations:
            supports, obstructions = coupling_catalogue(spec, operation, selected, sizes, policy)
            alternatives.append([None]+sorted(supports, key=lambda support: tuple(sorted(support))))
            if obstructions:
                expected_coupling_obstructions.append({"sorts": records, "id": operation["id"], "obstructions": obstructions})
        for selected_supports in product(*alternatives):
            native_indices = tuple(i for i, support in enumerate(selected_supports) if support is not None)
            grammar = families.union(*(support for support in selected_supports if support is not None))
            expected_profiles.add((config_key, native_indices, tuple(sorted(grammar))))
        configuration_data[config_key] = (selected, lifts, native, [dimension, -within, -cross_relations, factor_count, seams], families)
    require(certificate["coupling_obstructions"] == expected_coupling_obstructions, "incorrect coupling obstruction or omitted failed configuration")
    expected_empty = ([{"kind": "joint_catalogue_empty", "sorts": empty_sorts,
                        "scope": "no carrier assignment to a separating bounded quotient multiset"}] if empty_sorts else [])
    require(certificate["obstructions"] == expected_empty, "incorrect joint empty-catalogue obstruction")
    actual_profiles, checked_plans = set(), {}
    objective_profiles = []
    require(type(certificate["candidates"]) is list, "joint candidates must be a list")
    for candidate in certificate["candidates"]:
        require(set(candidate) == {"sorts", "cross", "native_relations", "relation_lifting", "cost", "grammar"}, "joint candidate fields")
        config_key = verify_carriers.canonical(candidate["sorts"])
        require(config_key in configuration_data, "joint assignment is outside the complete factor catalogue")
        selected, lifts, native, base_cost, families = configuration_data[config_key]
        require(candidate["relation_lifting"] == lifts, "incorrect joint relational lifting witness")
        require(candidate["native_relations"] == native, "incomplete or incorrect native joint relations")
        require(len(candidate["cross"]) == len(cross_operations), "missing cross law record")
        used, native_indices = families, []
        for i, (operation, record) in enumerate(zip(cross_operations, candidate["cross"])):
            require(set(record) == {"id", "plan"} and record["id"] == operation["id"], "cross law signature")
            if record["plan"] is None:
                continue
            native_indices.append(i)
            plan_key = (config_key, i, verify_carriers.canonical(record["plan"]))
            if plan_key not in checked_plans:
                checked_plans[plan_key] = verify_coupling.verify_plan([sizes[s] for s in operation["inputs"]], operation["table"],
                    [selected[s] for s in operation["inputs"]], selected[operation["output"]], record["plan"], policy)
            used |= checked_plans[plan_key]
        cost = base_cost[:]
        cost[2] -= len(native_indices)
        require(candidate["cost"] == cost and all(type(value) is int for value in candidate["cost"]), "incorrect joint resource profile")
        require(candidate["grammar"] == sorted(used), "incorrect primitive-support set")
        profile = (config_key, tuple(native_indices), tuple(candidate["grammar"]))
        require(profile not in actual_profiles, "duplicate equivalent joint catalogue profile")
        actual_profiles.add(profile)
        objective_profiles.append((tuple(cost), tuple(candidate["grammar"])))
    require(actual_profiles == expected_profiles, "joint catalogue completeness failed: a factor assignment or coupling profile was omitted")
    distinct = set(objective_profiles)
    nondominated = {profile for profile in distinct if not any(dominates(other, profile) for other in distinct)}
    expected_frontier = [i for i, profile in enumerate(objective_profiles) if profile in nondominated]
    require(certificate["frontier"] == expected_frontier and all(type(i) is int for i in certificate["frontier"]), "incorrect complete Pareto frontier")
    return True


def check(raw_spec, certificate):
    """Return True, or raise ValueError for a false or incomplete certificate."""
    try:
        return _check(raw_spec, certificate)
    except (KeyError, TypeError, IndexError, ZeroDivisionError, AttributeError) as error:
        raise ValueError("malformed specification or certificate: "+str(error)) from error


def read_json(path):
    def reject_number(token):
        raise ValueError("noninteger JSON number: "+token)
    def unique_fields(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "repeated JSON field: "+key)
            result[key] = value
        return result
    with open(path, encoding="utf-8") as stream:
        return json.load(stream, parse_float=reject_number, parse_constant=reject_number, object_pairs_hook=unique_fields)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification")
    parser.add_argument("certificate")
    args = parser.parse_args()
    try:
        check(read_json(args.specification), read_json(args.certificate))
        print(json.dumps({"verified": True, "scope": "complete declared structural and coupling catalogue; every native law and Pareto profile"}))
    except (ValueError, OSError) as error:
        parser.exit(2, "Q106 verification error: "+str(error)+"\n")


if __name__ == "__main__":
    main()
