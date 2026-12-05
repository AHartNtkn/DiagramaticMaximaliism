#!/usr/bin/env python3
"""Independent Q196 certificate checker (Python 3.10+, standard library).

No producer module is imported.  Native measurements are checked as relations
on pairs of worlds, not by the producer's canonical partition vectors.  Bridge
completeness is checked using generated congruence closure and assignments on
minimal generating sets, not enumeration of all set partitions and quotient
isomorphisms.  Diagnostic runtime counters and wall-clock timings are not
certified; native semantics, complete maximum bridge families, and complete
shortest-probe families are certified.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import deque
from pathlib import Path


class Invalid(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise Invalid(message)


def freeze(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def equivalence(values):
    labels = [freeze(x) for x in values]
    return frozenset((a, b) for a in range(len(labels))
                     for b in range(len(labels)) if labels[a] == labels[b])


def normal_labels(values):
    labels = {}
    answer = []
    for value in values:
        if value not in labels:
            labels[value] = len(labels)
        answer.append(labels[value])
    return tuple(answer)


class Native:
    def __init__(self, record, side):
        self.record = record
        self.side = side
        self.source = record["source"]
        self.kind = self.source["kind"]
        require(record["kind"] == self.kind, side + ": native kind mismatch")
        require(self.kind in ("actions", "measurements"), "Unsupported access kind")
        self.names = self.source["states" if self.kind == "actions" else "worlds"]
        self.size = len(self.names)
        require(self.size > 0 and len(set(map(freeze, self.names))) == self.size,
                side + ": native states/worlds must be nonempty and distinct")
        raw = self.source["primitives" if self.kind == "actions" else "readouts"]
        require(bool(raw), side + ": no supplied primitive")
        self.raw = raw
        for name, vector in raw.items():
            require(len(vector) == self.size, side + ": bad primitive vector")
            if self.kind == "actions":
                require(all(type(x) is int and 0 <= x < self.size for x in vector),
                        side + ": action is not a total transformation")
        self.primitive = {name: self.semantic(vector) for name, vector in raw.items()}
        self.unit = (tuple(range(self.size)) if self.kind == "actions"
                     else frozenset(itertools.product(range(self.size), repeat=2)))
        vectors = record["effects"]
        for vector in vectors:
            require(len(vector) == self.size, side + ": bad effect vector")
            require(all(type(x) is int and 0 <= x < self.size for x in vector),
                    side + ": invalid effect entries")
        self.effects = [self.semantic(vector) for vector in vectors]
        self.n = len(self.effects)
        require(self.n > 0 and record["size"] == self.n, side + ": wrong effect count")
        require(len(set(self.effects)) == self.n, side + ": duplicate effects")
        self.index = {effect: a for a, effect in enumerate(self.effects)}
        require(record["unit"] == 0 and self.effects[0] == self.unit,
                side + ": incorrect identity")
        recipes = record["recipes"]
        require(len(recipes) == self.n, side + ": wrong number of recipes")
        for a, recipe in enumerate(recipes):
            require(all(name in self.primitive for name in recipe),
                    side + ": unknown recipe primitive")
            value = self.unit
            for name in recipe:
                value = self.compose(value, self.primitive[name])
            require(value == self.effects[a], side + ": recipe does not produce effect")
        expected_primitives = {name: self.index.get(effect) for name, effect in self.primitive.items()}
        require(None not in expected_primitives.values(), side + ": primitive effect omitted")
        require(record["primitive_effects"] == expected_primitives,
                side + ": incorrect primitive effect indices")
        self.basis = sorted(set(expected_primitives.values()))
        require(record["primitive_basis"] == self.basis, side + ": incorrect primitive basis")
        self.table = record["table"]
        require(len(self.table) == self.n and all(len(row) == self.n for row in self.table),
                side + ": bad multiplication table dimensions")
        for a, b in itertools.product(range(self.n), repeat=2):
            c = self.table[a][b]
            require(type(c) is int and 0 <= c < self.n, side + ": bad product index")
            require(self.compose(self.effects[a], self.effects[b]) == self.effects[c],
                    side + ": native multiplication disagrees with table")
        # Recipes prove every listed effect is generated. Closure under the
        # supplied primitives proves no generated effect has been omitted.
        reached = {self.unit}
        frontier = [self.unit]
        while frontier:
            value = frontier.pop()
            for primitive in self.primitive.values():
                nxt = self.compose(value, primitive)
                require(nxt in self.index, side + ": effect closure is incomplete")
                if nxt not in reached:
                    reached.add(nxt)
                    frontier.append(nxt)
        require(reached == set(self.effects), side + ": effect closure is not exact")
        extraction = record["extraction"]
        calls = self.n * len(raw) + self.n * self.n
        require(extraction["native_table_entries"] == self.size * len(raw),
                side + ": wrong native table size")
        require(extraction["compose_calls"] == calls and
                extraction["scalar_composition_slots"] == calls * self.size,
                side + ": extraction operation accounting mismatch")

    def semantic(self, vector):
        return tuple(vector) if self.kind == "actions" else equivalence(vector)

    def compose(self, first, second):
        if self.kind == "actions":
            return tuple(second[y] for y in first)
        return first.intersection(second)

    def evaluate(self, word):
        value = self.unit
        for effect in word:
            value = self.compose(value, self.effects[effect])
        return self.index[value]


def table_word(table, letters):
    value = 0
    for letter in letters:
        value = table[value][letter]
    return value


def verify_certificate(native, before, after, certificate):
    p, q = native.effects[before], native.effects[after]
    if before == after:
        require(certificate["kind"] == "exact_equality", "Equality certificate has wrong type")
        require(certificate["vector"] == native.record["effects"][before],
                "Equality certificate has wrong vector")
        return
    if native.kind == "actions":
        require(certificate["kind"] == "distinguishing_state", "Wrong action witness type")
        x = certificate["input_index"]
        require(type(x) is int and 0 <= x < native.size, "Invalid distinguishing input")
        require(p[x] != q[x], "Alleged state does not distinguish native effects")
        require(certificate["input"] == native.names[x] and
                certificate["prefix_output"] == native.names[p[x]] and
                certificate["full_output"] == native.names[q[x]],
                "Action witness native names do not match")
    else:
        require(certificate["kind"] == "distinguishing_worlds", "Wrong measurement witness type")
        pair = certificate["indices"]
        require(len(pair) == 2 and all(type(x) is int and 0 <= x < native.size for x in pair),
                "Invalid distinguishing world pair")
        a, b = pair
        before_agrees = (a, b) in p
        after_agrees = (a, b) in q
        require(before_agrees != after_agrees, "World pair does not distinguish partitions")
        require(certificate["worlds"] == [native.names[a], native.names[b]] and
                certificate["prefix_agrees"] is before_agrees and
                certificate["full_agrees"] is after_agrees,
                "Measurement witness does not match native worlds")


def assignments(native, projection, word):
    letters = sorted(set(word))
    domains = [[a for a in native.basis if projection[a] == c] for c in letters]
    for values in itertools.product(*domains):
        yield dict(zip(letters, values))


def answer_set(native, projection, word, cut):
    answers = set()
    count = 0
    for assignment in assignments(native, projection, word):
        lifted = [assignment[c] for c in word]
        answers.add(native.evaluate(lifted[:cut]) == native.evaluate(lifted))
        count += 1
    return sorted(answers), count


def verify_lift_records(native, projection, probe, side):
    word, cut = probe["word"], probe["cut"]
    letters = sorted(set(word))
    expected = {tuple(assignment[c] for c in letters)
                for assignment in assignments(native, projection, word)}
    seen = set()
    answers = set()
    for record in probe[side + "_lifts"]:
        lift = record["lifts"]
        require(set(lift) == {str(c) for c in letters}, "Lift assignment has wrong alphabet")
        key = tuple(lift[str(c)] for c in letters)
        require(key in expected and key not in seen, "Invalid or repeated lift assignment")
        seen.add(key)
        lifted = [lift[str(c)] for c in word]
        require(record["native_word"] == lifted, "Repeated letters do not reuse their chosen lift")
        before = native.evaluate(lifted[:cut])
        after = native.evaluate(lifted)
        require(record["prefix_effect"] == before and record["full_effect"] == after,
                "Incorrect native probe products")
        equal = before == after
        require(record["equal"] is equal, "Incorrect native answer")
        answers.add(equal)
        verify_certificate(native, before, after, record["certificate"])
    require(seen == expected, "Some consistent primitive-lift assignments are omitted")
    require(probe[side + "_answers"] == sorted(answers), "Wrong complete answer set")
    return len(seen)


def grounding_satisfied(left, right, left_map, right_map, clauses):
    for clause in clauses:
        kind = clause["kind"]
        if kind == "align_primitives":
            a = left.record["primitive_effects"][clause["left"]]
            b = right.record["primitive_effects"][clause["right"]]
            if left_map[a] != right_map[b]:
                return False
        elif kind == "distinguish_primitives":
            side = clause["side"]
            require(side in ("left", "right"), "Invalid grounding side")
            native, mapping = (left, left_map) if side == "left" else (right, right_map)
            require(len(clause["names"]) == 2, "Distinction grounding requires two names")
            a, b = [native.record["primitive_effects"][name] for name in clause["names"]]
            if mapping[a] == mapping[b]:
                return False
        else:
            raise Invalid("Unknown grounding condition")
    return True


def verify_bridge(bridge, left, right, bound, grounding):
    table = bridge["target_table"]
    k = bridge["size"]
    require(type(k) is int and k > 0 and len(table) == k and all(len(row) == k for row in table),
            "Invalid target table dimensions")
    require(all(type(x) is int and 0 <= x < k for row in table for x in row),
            "Invalid target multiplication entries")
    require(all(table[0][a] == a == table[a][0] for a in range(k)), "Target identity is incorrect")
    require(all(table[table[a][b]][c] == table[a][table[b][c]]
                for a, b, c in itertools.product(range(k), repeat=3)), "Target is not associative")
    for side, native in (("left", left), ("right", right)):
        mapping = bridge[side + "_map"]
        require(len(mapping) == native.n and set(mapping) == set(range(k)),
                "Projection is not a surjection of the stated size")
        require(mapping[0] == 0, "Projection does not preserve identity")
        require(all(mapping[native.table[a][b]] == table[mapping[a]][mapping[b]]
                    for a, b in itertools.product(range(native.n), repeat=2)),
                "Projection does not preserve products")
    lm, rm = bridge["left_map"], bridge["right_map"]
    require(grounding_satisfied(left, right, lm, rm, grounding), "Bridge violates grounding")
    alphabet = sorted({lm[a] for a in left.basis}.intersection({rm[b] for b in right.basis}))
    require(bridge["eligible_letters"] == alphabet, "Wrong eligible common-letter set")
    all_lengths = k == left.n == right.n
    require(bridge["all_lengths_agree"] is all_lengths, "Incorrect all-lengths isomorphism claim")
    if all_lengths:
        require(bridge["probes"] == [] and bridge["shortest_length"] is None and
                bridge["checked_by_length"] == [], "An isomorphism bridge reports a residual discrepancy")
        require(bridge.get("absence_reason") ==
                "Both quotient maps are isomorphisms; all eligible equal-effect probes agree.",
                "Wrong all-lengths justification")
        return {"probe_pairs_checked": 0, "certified_lift_records": 0, "all_lengths": 1}
    expected_found = set()
    expected_stats = []
    shortest = None
    all_pairs = 0
    for length in range(1, bound + 1):
        stat = {"length": length, "words": 0, "prefix_pairs": 0,
                "eligible_prefix_pairs": 0, "lift_evaluations": 0,
                "different_answer_sets": 0}
        for word in itertools.product(alphabet, repeat=length):
            stat["words"] += 1
            final = table_word(table, word)
            for cut in range(length):
                stat["prefix_pairs"] += 1
                if table_word(table, word[:cut]) != final:
                    continue
                stat["eligible_prefix_pairs"] += 1
                la, ln = answer_set(left, lm, word, cut)
                ra, rn = answer_set(right, rm, word, cut)
                stat["lift_evaluations"] += ln + rn
                if la != ra:
                    stat["different_answer_sets"] += 1
                    expected_found.add((word, cut))
        expected_stats.append(stat)
        all_pairs += stat["prefix_pairs"]
        if expected_found:
            shortest = length
            break
    require(bridge["checked_by_length"] == expected_stats, "Probe-search statistics do not match exhaustive checking")
    require(bridge["shortest_length"] == shortest, "Wrong shortest-probe length")
    reported = {(tuple(probe["word"]), probe["cut"]) for probe in bridge["probes"]}
    require(len(reported) == len(bridge["probes"]), "Duplicate probe record")
    require(reported == expected_found, "Shortest-probe family is incomplete or incorrect")
    if shortest is None:
        require(bridge.get("absence_reason") == f"No differing answer set in this grammar through length {bound}.",
                "Bounded absence is not labeled correctly")
    lift_count = 0
    for probe in bridge["probes"]:
        require(probe["common_effect"] == table_word(table, probe["word"]),
                "Wrong common quotient effect")
        lift_count += verify_lift_records(left, lm, probe, "left")
        lift_count += verify_lift_records(right, rm, probe, "right")
        require(probe["left_answers"] != probe["right_answers"], "Probe does not distinguish answer sets")
    return {"probe_pairs_checked": all_pairs, "certified_lift_records": lift_count, "all_lengths": 0}


def close_congruence(table, relation, extra_pair=None):
    """Least multiplicative equivalence extending a partition and one pair."""
    n = len(table)
    parent = list(range(n))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def unite(a, b):
        a, b = root(a), root(b)
        if a == b:
            return False
        parent[max(a, b)] = min(a, b)
        return True

    for a, b in itertools.combinations(range(n), 2):
        if relation[a] == relation[b]:
            unite(a, b)
    if extra_pair is not None:
        unite(*extra_pair)
    changed = True
    while changed:
        changed = False
        for a, b in itertools.combinations(range(n), 2):
            if root(a) == root(b):
                for x in range(n):
                    changed = unite(table[a][x], table[b][x]) or changed
                    changed = unite(table[x][a], table[x][b]) or changed
    return normal_labels([root(a) for a in range(n)])


def all_congruences(table):
    identity = tuple(range(len(table)))
    known = {identity}
    queue = deque([identity])
    while queue:
        partition = queue.popleft()
        for a, b in itertools.combinations(range(len(table)), 2):
            if partition[a] != partition[b]:
                result = close_congruence(table, partition, (a, b))
                if result not in known:
                    known.add(result)
                    queue.append(result)
    return sorted(known)


def generating_words(table, generators):
    words = {0: ()}
    queue = deque([0])
    while queue:
        a = queue.popleft()
        for generator in generators:
            b = table[a][generator]
            if b not in words:
                words[b] = words[a] + (generator,)
                queue.append(b)
    return words


def smallest_generating_set(native):
    basis = [a for a in native.basis if a != 0]
    for size in range(len(basis) + 1):
        for generators in itertools.combinations(basis, size):
            words = generating_words(native.table, generators)
            if len(words) == native.n:
                return generators, words
    raise Invalid("Native primitives do not generate the stated monoid")


def all_surjections(native, target, counters):
    generators, words = smallest_generating_set(native)
    k = len(target)
    for images in itertools.product(range(k), repeat=len(generators)):
        counters["generator_assignments"] += 1
        assignment = dict(zip(generators, images))
        mapping = tuple(table_word(target, [assignment[g] for g in words[a]])
                        for a in range(native.n))
        if set(mapping) != set(range(k)):
            continue
        if all(mapping[native.table[a][b]] == target[mapping[a]][mapping[b]]
               for a, b in itertools.product(range(native.n), repeat=2)):
            counters["surjective_homomorphisms"] += 1
            yield mapping


def exhaustive_bridge_check(left, right, grounding, bridges, search):
    """All right kernels + all left generator images exhaust all bridge pairs."""
    lc = all_congruences(left.table)
    rc = all_congruences(right.table)
    counters = {"left_congruences": len(lc), "right_congruences": len(rc),
                "generator_assignments": 0, "surjective_homomorphisms": 0}
    candidates = {}
    for rm in rc:
        k = max(rm) + 1
        reps = [rm.index(c) for c in range(k)]
        target = [[rm[right.table[a][b]] for b in reps] for a in reps]
        for lm in all_surjections(left, target, counters):
            if grounding_satisfied(left, right, lm, rm, grounding):
                candidates[normal_labels(tuple(lm) + tuple(rm))] = k
    maximum = max(candidates.values(), default=None)
    expected = {key for key, k in candidates.items() if k == maximum}
    actual = {normal_labels(tuple(bridge["left_map"]) + tuple(bridge["right_map"]))
              for bridge in bridges}
    require(len(actual) == len(bridges), "Bridge family repeats a simultaneous target-renaming class")
    require(actual == expected, "Maximum bridge family is incomplete or incorrect")
    require(search["maximum_common_size"] == maximum and search["retained_bridges"] == len(expected),
            "Maximum-bridge summary mismatch")
    require(search["left"]["congruences"] == len(lc) and
            search["right"]["congruences"] == len(rc), "Wrong native congruence counts")
    counters["maximum_common_size"] = maximum
    counters["maximum_bridges"] = len(expected)
    counters["all_grounded_bridge_classes"] = len(candidates)
    return counters


def check(data, protocol=None):
    require(data["format"] == "Q196-effects-v1", "Unsupported result format")
    if protocol is not None:
        require(data["protocol_sha256"] == hashlib.sha256(Path(protocol).read_bytes()).hexdigest(),
                "Discovery protocol hash differs")
    bound = data["probe_bound"]
    require(type(bound) is int and bound >= 1, "Invalid probe bound")
    left, right = Native(data["left"], "left"), Native(data["right"], "right")
    require(max(left.n, right.n) <= data["effect_budget"], "Effect budget exceeded")
    grounding = data["grounding"]
    totals = {"probe_pairs_checked": 0, "certified_lift_records": 0, "all_lengths": 0}
    for index, bridge in enumerate(data["bridges"]):
        require(bridge["id"] == index, "Bridge IDs do not match record order")
        stats = verify_bridge(bridge, left, right, bound, grounding)
        for key in totals:
            totals[key] += stats[key]
    complete = exhaustive_bridge_check(left, right, grounding, data["bridges"], data["bridge_search"])
    return {"title": data["title"], "valid": True,
            "effect_sizes": [left.n, right.n], "complete_bridge_check": complete, **totals,
            "scope": "Native semantics; complete maximum bridge family modulo simultaneous target renaming; complete shortest bounded probe family; all lift assignments and witnesses; all-lengths claims when both projections are bijective."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, nargs="+")
    parser.add_argument("--protocol", type=Path, default=None)
    args = parser.parse_args()
    protocol = args.protocol
    if protocol is None:
        sibling = Path(__file__).with_name("PROTOCOL.md")
        if sibling.exists():
            protocol = sibling
    try:
        for path in args.results:
            result = check(json.loads(path.read_text()), protocol)
            print(json.dumps({"file": str(path), **result}, ensure_ascii=False, sort_keys=True))
    except (Invalid, KeyError, IndexError, TypeError) as error:
        parser.exit(1, f"INVALID: {error}\n")


if __name__ == "__main__":
    main()
