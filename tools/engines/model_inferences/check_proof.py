#!/usr/bin/env python3
"""Independently verify a comparison report against its input brief.

Usage: python verify_certificate.py input.json report.json

No compiler code is imported. Representative terms certify the free algebra.
Unary-translation saturation checks the least premise congruence. Closure under
all legal principal extensions certifies the exhaustive quotient family.
Every reading, native witness, prime guard, and optimal probe tree is checked.
All checks are finite and exact; no cutoff is used.
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache
from itertools import combinations, product
from typing import Any


class InvalidCertificate(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise InvalidCertificate(message)


def flatten(value: Any) -> list[int]:
    if type(value) is int:
        return [value]
    require(isinstance(value, list), "An operation table is not a list of integers")
    result: list[int] = []
    for item in value:
        result.extend(flatten(item))
    return result


class Algebra:
    def __init__(self, data: dict[str, Any]):
        self.size = data["size"]
        require(type(self.size) is int and self.size > 0, "An algebra has invalid size")
        self.operations: dict[str, tuple[int, tuple[int, ...]]] = {}
        for name, operation in data["operations"].items():
            arity = operation["arity"]
            require(type(arity) is int and arity >= 0, "An operation has invalid arity")
            table = tuple(flatten(operation["table"]))
            require(len(table) == self.size**arity, f"Bad table length for {name}")
            require(all(0 <= x < self.size for x in table), f"Bad table value for {name}")
            self.operations[name] = arity, table
        self.signature = {name: arity for name, (arity, _) in self.operations.items()}

    def apply(self, name: str, values: tuple[int, ...]) -> int:
        arity, table = self.operations[name]
        require(len(values) == arity, f"Wrong arity while evaluating {name}")
        index = 0
        for value in values:
            require(0 <= value < self.size, "An argument is outside its algebra")
            index = index * self.size + value
        return table[index]


class Terms:
    def __init__(self, variables: list[str], signature: dict[str, int], aliases: dict[str, Any]):
        self.variables = set(variables)
        self.signature = signature
        self.aliases = aliases

    def parse(self, value: Any, trail: tuple[str, ...] = ()) -> tuple:
        if type(value) is int:
            value = str(value)
        if isinstance(value, str):
            if value in self.variables:
                return ("variable", value)
            if self.signature.get(value) == 0:
                return ("operation", value, ())
            require(value in self.aliases, f"Unknown term name {value!r}")
            require(value not in trail, "Cyclic display alias")
            return self.parse(self.aliases[value], trail + (value,))
        if isinstance(value, dict) and "op" in value:
            value = [value["op"], *value.get("args", [])]
        require(isinstance(value, list) and bool(value), "Invalid term syntax")
        name = value[0]
        require(name in self.signature, f"Unknown operation {name!r}")
        require(len(value) == self.signature[name] + 1, f"Wrong arity for term {name!r}")
        return ("operation", name, tuple(self.parse(v, trail) for v in value[1:]))


def evaluator(algebra: Algebra, valuation: dict[str, int]):
    @lru_cache(maxsize=None)
    def evaluate(term: tuple) -> int:
        if term[0] == "variable":
            return valuation[term[1]]
        return algebra.apply(term[1], tuple(evaluate(t) for t in term[2]))
    return evaluate


def normal_partition(values: list[int] | tuple[int, ...]) -> tuple[int, ...]:
    numbers: dict[int, int] = {}
    return tuple(numbers.setdefault(value, len(numbers)) for value in values)


def validate_projection(source: Algebra, target: Algebra, mapping: list[int] | tuple[int, ...],
                        description: str) -> None:
    require(source.signature == target.signature, description + ": signatures differ")
    require(len(mapping) == source.size, description + ": bad map length")
    require(all(type(x) is int and 0 <= x < target.size for x in mapping),
            description + ": map value is out of range")
    require(set(mapping) == set(range(target.size)), description + ": map is not onto")
    for name, arity in source.signature.items():
        for values in product(range(source.size), repeat=arity):
            left = mapping[source.apply(name, values)]
            right = target.apply(name, tuple(mapping[x] for x in values))
            require(left == right, description + f": map fails to preserve {name}")


class CongruenceChecks:
    """Independent least-congruence saturation by unary translations."""

    def __init__(self, algebra: Algebra):
        self.algebra = algebra
        translations: set[tuple[int, ...]] = set()
        for name, arity in algebra.signature.items():
            for position in range(arity):
                for other_values in product(range(algebra.size), repeat=arity - 1):
                    translations.add(tuple(algebra.apply(
                        name, other_values[:position] + (x,) + other_values[position:]
                    ) for x in range(algebra.size)))
        self.translations = tuple(translations)

    def close(self, pairs: list[tuple[int, int]], base: tuple[int, ...] | None = None) -> tuple[int, ...]:
        parent = list(range(self.algebra.size))
        waiting = deque(pairs)
        if base is not None:
            first: dict[int, int] = {}
            for value, block in enumerate(base):
                if block in first:
                    waiting.append((value, first[block]))
                else:
                    first[block] = value

        def root(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        while waiting:
            left, right = waiting.popleft()
            left, right = root(left), root(right)
            if left == right:
                continue
            parent[max(left, right)] = min(left, right)
            for translation in self.translations:
                waiting.append((translation[left], translation[right]))
        return normal_partition(tuple(root(x) for x in range(self.algebra.size)))


def atomic_pair(relation: str, left: tuple, right: tuple, algebra: Algebra, evaluate):
    x, y = evaluate(left), evaluate(right)
    require(relation in {"eq", "neq", "leq", "nleq"}, "Unknown atomic relation")
    if relation in {"leq", "nleq"}:
        require(algebra.signature.get("meet") == 2, "Order relation lacks binary meet")
        x, y = algebra.apply("meet", (x, y)), x
    return x, y, relation in {"neq", "nleq"}


def check_meet_order(generators: list[Algebra]) -> None:
    for algebra in generators:
        require(algebra.signature.get("meet") == 2, "Order relation lacks binary meet")
        m = lambda a, b: algebra.apply("meet", (a, b))
        for a in range(algebra.size):
            require(m(a, a) == a, "The operation named meet is not idempotent")
            for b in range(algebra.size):
                require(m(a, b) == m(b, a), "The operation named meet is not commutative")
                for c in range(algebra.size):
                    require(m(m(a, b), c) == m(a, m(b, c)),
                            "The operation named meet is not associative")


def verify(spec: dict[str, Any], report: dict[str, Any]) -> dict[str, int | bool]:
    generators = [Algebra(value) for value in spec["generators"]]
    require(bool(generators), "The generators list is empty")
    signature = generators[0].signature
    require(all(g.signature == signature for g in generators), "Generator signatures differ")
    variables = spec["variables"]
    require(len(set(variables)) == len(variables), "Variable names are repeated")
    require(not set(variables) & set(signature), "Variable and operation names overlap")
    display = spec["display"]
    reader = Terms(variables, signature, display)
    displayed = {name: reader.parse(term) for name, term in display.items()}
    require(report["signature"] == signature, "Report signature differs from the brief")
    require(report["variables"] == variables, "Report variables differ from the brief")
    require({name: reader.parse(term) for name, term in report["display"].items()} == displayed,
            "Report display differs from the brief")

    free = Algebra(report["free"])
    require(free.signature == signature, "Free-algebra signature differs")
    free_terms = [reader.parse(t) for t in report["free"]["representative_terms"]]
    require(len(free_terms) == free.size, "Wrong number of free representative terms")
    coordinates = []
    expected_blocks = []
    for raw, generator in zip(spec["generators"], generators):
        start = len(coordinates)
        for values in product(range(generator.size), repeat=len(variables)):
            coordinates.append((generator, evaluator(generator, dict(zip(variables, values)))))
        expected_blocks.append({"generator": str(raw.get("name", "generator")),
                                "offset": start, "length": len(coordinates) - start})
    require(report["free"]["generator_blocks"] == expected_blocks, "Incorrect coordinate blocks")
    vectors = [tuple(evaluate(term) for _, evaluate in coordinates) for term in free_terms]
    require(len(set(vectors)) == free.size, "Two free elements have the same term function")
    vector_index = {v: i for i, v in enumerate(vectors)}
    free_variables: dict[str, int] = {}
    for variable in variables:
        projection_vector = tuple(evaluate(("variable", variable)) for _, evaluate in coordinates)
        require(projection_vector in vector_index, "A generating projection is missing")
        free_variables[variable] = vector_index[projection_vector]
    for name, arity in signature.items():
        for values in product(range(free.size), repeat=arity):
            pointwise = tuple(generator.apply(name, tuple(vectors[v][index] for v in values))
                              for index, (generator, _) in enumerate(coordinates))
            require(vectors[free.apply(name, values)] == pointwise,
                    f"Free table fails pointwise closure for {name}")
    eval_free = evaluator(free, free_variables)
    require(all(eval_free(term) == index for index, term in enumerate(free_terms)),
            "Free representative-term readback is wrong")

    equalities: list[tuple[int, int]] = []
    distinctions: list[tuple[int, int]] = []
    original_observations = []
    uses_order = False
    for relation, pairs in spec.get("observations", {}).items():
        uses_order |= relation in {"leq", "nleq"}
        for index, (left_raw, right_raw) in enumerate(pairs):
            left, right = reader.parse(left_raw), reader.parse(right_raw)
            x, y, inverted = atomic_pair(relation, left, right, free, eval_free)
            (distinctions if inverted else equalities).append((x, y))
            original_observations.append((f"observation:{relation}:{index}", relation, left, right))
    observed_report = [(o["id"], o["relation"], reader.parse(o["left"]), reader.parse(o["right"]))
                       for o in report["observations"]]
    require(observed_report == original_observations, "Report observations differ from input")
    expected_premise = CongruenceChecks(free).close(equalities)
    premise_data = report["premise_quotient"]
    premise = Algebra(premise_data)
    projection = premise_data["map_from_free"]
    validate_projection(free, premise, projection, "Premise quotient")
    require(normal_partition(projection) == expected_premise,
            "Premise quotient imposes too many or too few equalities")
    premise_variables = {v: projection[x] for v, x in free_variables.items()}
    require(premise_data["variables"] == premise_variables, "Premise variable readback is wrong")
    eval_premise = evaluator(premise, premise_variables)
    premise_terms = [reader.parse(t) for t in premise_data["representative_terms"]]
    require(len(premise_terms) == premise.size, "Wrong number of premise representative terms")
    require(all(eval_premise(t) == i for i, t in enumerate(premise_terms)),
            "Premise representative-term readback is wrong")
    required_distinctions = [(projection[x], projection[y]) for x, y in distinctions]
    inconsistent = any(x == y for x, y in required_distinctions)
    require(type(report["consistent"]) is bool and report["consistent"] == (not inconsistent),
            "Incorrect consistency conclusion")
    require(report["statistics"]["free_size"] == free.size, "Incorrect free-size statistic")
    require(report["statistics"]["premise_quotient_size"] == premise.size,
            "Incorrect premise-size statistic")
    worlds = report["worlds"]
    require(report["statistics"]["legal_quotients"] == len(worlds), "Incorrect quotient-count statistic")
    if inconsistent:
        require(not worlds and not report["candidates"] and not report["probes"],
                "An inconsistent brief has usable readings")
        return {"verified": True, "consistent": False, "free_size": free.size,
                "premise_size": premise.size, "legal_quotients": 0, "candidate_count": 0}

    partitions: list[tuple[int, ...]] = []
    for index, world in enumerate(worlds):
        require(world["id"] == index, "World IDs must equal list positions")
        partition = tuple(world["congruence"])
        require(partition == normal_partition(partition),
                f"World {index} does not use canonical congruence labels")
        native = Algebra(world["native_algebra"])
        validate_projection(premise, native, partition, f"World {index}")
        require(all(partition[x] != partition[y] for x, y in required_distinctions),
                f"World {index} violates a required distinction")
        partitions.append(normal_partition(partition))
        values = {v: partition[x] for v, x in premise_variables.items()}
        require(world["variables"] == values, f"World {index} has incorrect variable readback")
        require(world["display_values"] == {name: partition[eval_premise(t)] for name, t in displayed.items()},
                f"World {index} has incorrect display readback")
        native_terms = [reader.parse(t) for t in world["representative_terms"]]
        eval_native = evaluator(native, values)
        require(len(native_terms) == native.size and
                all(eval_native(term) == i for i, term in enumerate(native_terms)),
                f"World {index} has incorrect representative-term readback")
    partition_set = set(partitions)
    require(len(partition_set) == len(partitions), "A quotient is listed twice")
    require(tuple(range(premise.size)) in partition_set, "The legal identity congruence is missing")
    saturation = CongruenceChecks(premise)
    extension_checks = 0
    for partition in partitions:
        representatives = [partition.index(block) for block in range(max(partition) + 1)]
        for left, right in combinations(representatives, 2):
            extension = saturation.close([(left, right)], partition)
            extension_checks += 1
            if all(extension[x] != extension[y] for x, y in required_distinctions):
                require(extension in partition_set, "A legal principal extension is missing")

    raw_probes = spec.get("probes")
    if raw_probes is None:
        raw_probes = [{"id": f"eq:{a}:{b}", "relation": "eq", "left": a, "right": b}
                      for a, b in combinations(displayed, 2)]
    expected_probes = [(str(p.get("id", f"probe_{i}")), p.get("relation", "eq"),
                        reader.parse(p["left"]), reader.parse(p["right"]))
                       for i, p in enumerate(raw_probes)]
    actual_probes = [(p["id"], p["relation"], reader.parse(p["left"]), reader.parse(p["right"]))
                     for p in report["probes"]]
    require(actual_probes == expected_probes, "Reported probes differ from input")
    probe_ids = [p[0] for p in expected_probes]
    require(len(set(probe_ids)) == len(probe_ids), "Probe IDs repeat")
    probe_index = {name: i for i, name in enumerate(probe_ids)}
    probe_pairs = [atomic_pair(relation, left, right, premise, eval_premise)
                   for _, relation, left, right in expected_probes]
    uses_order |= any(p[1] in {"leq", "nleq"} for p in expected_probes)
    profiles = [tuple((partition[x] != partition[y]) if inverted else (partition[x] == partition[y])
                      for x, y, inverted in probe_pairs) for partition in partitions]
    for world, profile in zip(worlds, profiles):
        require(world["probe_values"] == dict(zip(probe_ids, profile)), "Incorrect native probe values")
    world_count = len(worlds)
    all_worlds = (1 << world_count) - 1
    probe_masks = [sum(1 << w for w in range(world_count) if profiles[w][p])
                   for p in range(len(probe_ids))]
    relation_names = spec.get("candidate_relations", ["eq", "neq", "leq"]
                              if signature.get("meet") == 2 else ["eq", "neq"])
    expected_inventory = []
    for relation in relation_names:
        uses_order |= relation in {"leq", "nleq"}
        name_pairs = (combinations(displayed, 2) if relation in {"eq", "neq"} else
                      ((a, b) for a in displayed for b in displayed if a != b))
        expected_inventory.extend((relation, a, b) for a, b in name_pairs)
    actual_inventory = [(c["relation"], c["display_left"], c["display_right"])
                        for c in report["candidates"]]
    require(actual_inventory == expected_inventory, "Candidate inventory is incomplete or changed")
    if uses_order:
        check_meet_order(generators)

    def clause_mask(clause: tuple[tuple[int, bool], ...]) -> int:
        remaining = all_worlds
        for p, value in clause:
            remaining &= probe_masks[p] if value else all_worlds ^ probe_masks[p]
        return remaining

    @lru_cache(maxsize=None)
    def all_prime_guards(truth: int) -> frozenset[tuple[tuple[int, bool], ...]]:
        primes: set[tuple[tuple[int, bool], ...]] = set()

        def visit(position: int, remaining: int, clause: tuple[tuple[int, bool], ...]) -> None:
            if remaining & truth == 0:
                return
            if remaining & (all_worlds ^ truth) == 0:
                if all(clause_mask(clause[:i] + clause[i + 1:]) & (all_worlds ^ truth)
                       for i in range(len(clause))):
                    primes.add(clause)
                return
            if position == len(probe_ids):
                return
            visit(position + 1, remaining, clause)
            for value in (False, True):
                selected = probe_masks[position] if value else all_worlds ^ probe_masks[position]
                visit(position + 1, remaining & selected, clause + ((position, value),))

        visit(0, all_worlds, ())
        return frozenset(primes)

    @lru_cache(maxsize=None)
    def possible_with_depth(truth: int, remaining: int, depth: int) -> bool:
        if remaining & truth == 0 or remaining & (all_worlds ^ truth) == 0:
            return True
        if depth == 0:
            return False
        for mask in probe_masks:
            yes, no = remaining & mask, remaining & (all_worlds ^ mask)
            if yes and no and possible_with_depth(truth, yes, depth - 1) and \
                    possible_with_depth(truth, no, depth - 1):
                return True
        return False

    def check_tree(tree: dict[str, Any], remaining: int, truth: int) -> int:
        if "result" in tree:
            require(type(tree["result"]) is bool, "Decision-tree result is not Boolean")
            require((remaining & (all_worlds ^ truth) == 0) if tree["result"] else
                    (remaining & truth == 0), "Decision-tree leaf gives a false reading")
            return 0
        require(tree.get("probe") in probe_index, "Decision tree uses an unauthorized probe")
        mask = probe_masks[probe_index[tree["probe"]]]
        yes, no = remaining & mask, remaining & (all_worlds ^ mask)
        require(bool(yes) and bool(no), "Decision tree has an unreachable branch")
        return 1 + max(check_tree(tree["true"], yes, truth), check_tree(tree["false"], no, truth))

    truth_sets: set[int] = set()
    for candidate in report["candidates"]:
        relation = candidate["relation"]
        left_name, right_name = candidate["display_left"], candidate["display_right"]
        require(candidate["id"] == f"{relation}:{left_name}:{right_name}", "Incorrect candidate ID")
        require(reader.parse(candidate["left"]) == displayed[left_name] and
                reader.parse(candidate["right"]) == displayed[right_name], "Candidate terms changed")
        x, y, inverted = atomic_pair(relation, displayed[left_name], displayed[right_name], premise, eval_premise)
        true_worlds = [i for i, p in enumerate(partitions) if (p[x] != p[y]) == inverted]
        false_worlds = [i for i in range(world_count) if i not in true_worlds]
        truth = sum(1 << i for i in true_worlds)
        truth_sets.add(truth)
        require(candidate["positive_worlds"] == true_worlds and candidate["negative_worlds"] == false_worlds,
                "Candidate truth table is incorrect")
        status = "forced" if not false_worlds else ("refuted" if not true_worlds else "conditional")
        require(candidate["status"] == status, "Candidate status is incorrect")
        for label, indices in (("positive_witness", true_worlds), ("negative_witness", false_worlds)):
            require(candidate[label] in indices if indices else candidate[label] is None,
                    "A candidate witness has the wrong truth value")
        grouped: dict[tuple[bool, ...], list[int]] = {}
        for w, profile in enumerate(profiles):
            grouped.setdefault(profile, []).append(w)
        safe = {profile for profile, ws in grouped.items() if all(w in true_worlds for w in ws)}
        mixed = {profile for profile, ws in grouped.items()
                 if any(w in true_worlds for w in ws) and any(w in false_worlds for w in ws)}
        guard = candidate["guard"]
        require(guard["complete_on_realized_profiles"] is True and
                guard["all_inclusion_minimal_nonvacuous_conjunctions"] is True,
                "Guard lacks the required exact semantics")
        require({tuple(p) for p in guard["safe_profiles"]} == safe, "Safe probe profiles are wrong")
        require({tuple(p["profile"]) for p in guard["mixed_profiles"]} == mixed,
                "Mixed probe profiles are wrong")
        for entry in guard["mixed_profiles"]:
            yes, no = entry["positive_world"], entry["negative_world"]
            require(yes in true_worlds and no in false_worlds and
                    profiles[yes] == profiles[no] == tuple(entry["profile"]),
                    "A mixed-profile witness fails")
        actual_clauses = []
        for clause in guard["clauses"]:
            literals = []
            for literal in clause:
                require(literal["probe"] in probe_index and type(literal["value"]) is bool,
                        "Invalid guard literal")
                literals.append((probe_index[literal["probe"]], literal["value"]))
            require(len({p for p, _ in literals}) == len(literals), "A guard repeats a probe")
            actual_clauses.append(tuple(sorted(literals)))
        require(len(set(actual_clauses)) == len(actual_clauses), "A guard conjunction repeats")
        require(frozenset(actual_clauses) == all_prime_guards(truth),
                "Guard conjunctions are not exactly all nonvacuous prime guards")
        guarded = 0
        for clause in actual_clauses:
            guarded |= clause_mask(clause)
        require(all(bool(guarded & (1 << w)) == (profiles[w] in safe) for w in range(world_count)),
                "Guard is not the weakest sufficient condition on realized profiles")
        decision = candidate["decision_tree"]
        if mixed:
            require(decision["possible"] is False and decision["depth"] is None,
                    "A mixed profile was claimed decidable by the probes")
            pair = decision["indistinguishable_worlds"]
            require(len(pair) == 2 and pair[0] in true_worlds and pair[1] in false_worlds and
                    profiles[pair[0]] == profiles[pair[1]], "Invalid impossibility witness")
        else:
            require(decision["possible"] is True, "A separable candidate was declared impossible")
            depth = check_tree(decision["tree"], all_worlds, truth)
            require(decision["depth"] == depth, "Reported decision-tree depth is incorrect")
            require(depth == 0 or not possible_with_depth(truth, all_worlds, depth - 1),
                    "The decision tree is not optimal in worst-case depth")
    require(report["statistics"]["candidate_count"] == len(expected_inventory), "Wrong candidate count")
    require(report["statistics"]["distinct_candidate_truth_sets"] == len(truth_sets),
            "Wrong distinct-truth-set count")
    return {"verified": True, "consistent": True, "free_size": free.size,
            "premise_size": premise.size, "legal_quotients": world_count,
            "principal_extension_checks": extension_checks, "candidate_count": len(expected_inventory),
            "distinct_candidate_truth_sets": len(truth_sets), "probe_count": len(probe_ids)}
