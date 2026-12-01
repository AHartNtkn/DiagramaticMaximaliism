#!/usr/bin/env python3
"""Exact Q63 braid controls and certificates. Python standard library only."""

import argparse
import itertools
import json
from pathlib import Path


BRAID_CONVENTION = {
    "word_order": "left_to_right_top_to_bottom",
    "positive_overstrand": "right_incoming_strand",
    "positive_action": "x_i->x_(i+1); x_(i+1)->x_(i+1)^-1 x_i x_(i+1)",
    "composition": "rho(a1...ak)=rho(a1) o ... o rho(ak); rightmost acts first",
    "permutation": "bottom_slot_to_top_label",
    "closure": "standard_oriented_braid_closure",
    "burau_positive_block": "[[1-t,t],[1,0]] over Z[t,t^-1]",
    "burau_json": "matrix of exponent-string to nonzero integer coefficient maps",
}


def braid_reduce(word):
    stack = []
    for a in word:
        if stack and stack[-1] == -a:
            stack.pop()
        else:
            stack.append(a)
    return stack


def braid_inverse(word):
    return [-a for a in reversed(word)]


def braid_substitute(word, images):
    out = []
    for a in word:
        out.extend(images[a - 1] if a > 0 else braid_inverse(images[-a - 1]))
    return braid_reduce(out)


def braid_validate_word(n, word):
    if type(n) is not int or n < 2:
        raise ValueError("n must be an integer at least 2")
    if not isinstance(word, list) or any(type(a) is not int or not 1 <= abs(a) < n for a in word):
        raise ValueError("letters must be nonzero integers of absolute value below n")


def braid_artin(n, word):
    """Compose generator automorphisms by substituting accumulated images."""
    braid_validate_word(n, word)
    images = [[j] for j in range(1, n + 1)]
    for a in word:
        i = abs(a)
        generator = [[j] for j in range(1, n + 1)]
        if a > 0:
            generator[i - 1] = [i + 1]
            generator[i] = [-(i + 1), i, i + 1]
        else:
            generator[i - 1] = [i, i + 1, -i]
            generator[i] = [i]
        images = [braid_substitute(v, images) for v in generator]
    return images


def braid_permutation(n, word):
    braid_validate_word(n, word)
    labels = list(range(1, n + 1))
    for a in word:
        k = abs(a) - 1
        labels[k], labels[k + 1] = labels[k + 1], labels[k]
    return labels


def braid_laurent_add(a, b):
    result = dict(a)
    for exponent, coefficient in b.items():
        result[exponent] = result.get(exponent, 0) + coefficient
    return {e: c for e, c in result.items() if c}


def braid_laurent_multiply(a, b):
    result = {}
    for e, c in a.items():
        for f, d in b.items():
            result[e + f] = result.get(e + f, 0) + c * d
    return {e: c for e, c in result.items() if c}


def braid_burau(n, word):
    """Unreduced Burau matrix, exact Laurent polynomials, no specialization."""
    braid_validate_word(n, word)
    matrix = [[{0: 1} if i == j else {} for j in range(n)] for i in range(n)]
    for a in word:
        i = abs(a) - 1
        generator = [[{0: 1} if r == s else {} for s in range(n)] for r in range(n)]
        block = [[{0: 1, 1: -1}, {1: 1}], [{0: 1}, {}]] if a > 0 else [[{}, {0: 1}], [{-1: 1}, {0: 1, -1: -1}]]
        for r in range(2):
            for s in range(2):
                generator[i + r][i + s] = block[r][s]
        product = [[{} for _ in range(n)] for _ in range(n)]
        for r in range(n):
            for s in range(n):
                for k in range(n):
                    product[r][s] = braid_laurent_add(product[r][s], braid_laurent_multiply(matrix[r][k], generator[k][s]))
        matrix = product
    return [[{str(e): c for e, c in sorted(p.items())} for p in row] for row in matrix]


def braid_inversions(permutation):
    return sum(a > b for i, a in enumerate(permutation) for b in permutation[i + 1:])


def braid_writhe(word):
    return sum(1 if a > 0 else -1 for a in word)


def braid_shortest_permutation_word(permutation):
    """An exact minimal adjacent-transposition word, by insertion sorting."""
    labels = list(range(1, len(permutation) + 1))
    word = []
    for target, label in enumerate(permutation):
        position = labels.index(label)
        while position > target:
            word.append(position)
            labels[position - 1], labels[position] = labels[position], labels[position - 1]
            position -= 1
    return word


def braid_closure(n, word):
    perm = braid_permutation(n, word)
    remaining = set(range(1, n + 1))
    cycles = []
    while remaining:
        start = min(remaining)
        cycle, vertex = [], start
        while vertex not in cycle:
            cycle.append(vertex)
            remaining.remove(vertex)
            vertex = perm[vertex - 1]
        cycles.append(sorted(cycle))
    owner = {vertex: i for i, cycle in enumerate(cycles) for vertex in cycle}
    labels = list(range(1, n + 1))
    sums = [[0] * len(cycles) for _ in cycles]
    for a in word:
        k = abs(a) - 1
        u, v = owner[labels[k]], owner[labels[k + 1]]
        if u != v:
            sums[u][v] += 1 if a > 0 else -1
            sums[v][u] += 1 if a > 0 else -1
        labels[k], labels[k + 1] = labels[k + 1], labels[k]
    if any(value % 2 for row in sums for value in row):
        raise ArithmeticError("odd signed crossing sum between closed components")
    return {"cycles": cycles, "pairwise_linking": [[v // 2 for v in row] for row in sums]}


def braid_elementary_lower(n, word, images=None):
    if images is None:
        images = braid_artin(n, word)
    lower = max(abs(braid_writhe(word)), braid_inversions(braid_permutation(n, word)))
    if images != [[i] for i in range(1, n + 1)]:
        lower = max(1, lower)
    return lower + (lower - braid_writhe(word)) % 2


def braid_freely_reduced_words(n, length):
    alphabet = list(range(1 - n, 0)) + list(range(1, n))
    def extend(prefix):
        if len(prefix) == length:
            yield prefix
            return
        for a in alphabet:
            if not prefix or a != -prefix[-1]:
                yield from extend(prefix + [a])
    yield from extend([])


def braid_synthesize_shortest(n, word, cap=8):
    """Exact bounded synthesis. UNKNOWN means no equal word up to the cap.

    Exhaustion uses only necessary filters before the complete Artin test.
    Every shortest word is freely reduced, so this enumeration is exhaustive.
    """
    braid_validate_word(n, word)
    if type(cap) is not int or cap < 0:
        raise ValueError("the length cap must be a nonnegative integer")
    target = braid_artin(n, word)
    target_writhe, target_perm, target_link = braid_writhe(word), braid_permutation(n, word), braid_closure(n, word)
    lower = braid_elementary_lower(n, word, target)
    stats = {"candidate_count": 0, "writhe_survivors": 0, "permutation_survivors": 0,
             "linking_survivors": 0, "artin_evaluations": 0}
    if lower == len(word):
        return {"status": "EXACT", "cap": cap, "elementary_lower": lower,
                "lower": lower, "upper": lower, "word": word[:], **stats}
    for length in range(lower, min(cap, len(word)) + 1, 2):
        for candidate in braid_freely_reduced_words(n, length):
            stats["candidate_count"] += 1
            if braid_writhe(candidate) != target_writhe:
                continue
            stats["writhe_survivors"] += 1
            if braid_permutation(n, candidate) != target_perm:
                continue
            stats["permutation_survivors"] += 1
            if braid_closure(n, candidate) != target_link:
                continue
            stats["linking_survivors"] += 1
            stats["artin_evaluations"] += 1
            if braid_artin(n, candidate) == target:
                return {"status": "EXACT", "cap": cap, "elementary_lower": lower,
                        "lower": length, "upper": length, "word": candidate, **stats}
    no_equal_below = max(lower, cap + 1)
    no_equal_below += (no_equal_below - target_writhe) % 2
    return {"status": "UNKNOWN", "cap": cap, "elementary_lower": lower,
            "lower": no_equal_below, "upper": len(word), "word": word[:], **stats}


def braid_bounds(n, word, equivalent_word=None, exhaust_cap=None):
    witness = list(word if equivalent_word is None else equivalent_word)
    images = braid_artin(n, word)
    if braid_artin(n, witness) != images:
        raise ValueError("claimed upper-bound word denotes a different braid")
    lower = braid_elementary_lower(n, word, images)
    method, exhaustion = "elementary", None
    if exhaust_cap is not None and lower < len(witness):
        method = "bounded_exhaustion"
        exhaustion = braid_synthesize_shortest(n, word, exhaust_cap)
        lower = exhaustion["lower"]
        if exhaustion["status"] == "EXACT":
            witness = exhaustion["word"]
    return {
        "writhe_abs": abs(braid_writhe(word)),
        "permutation_inversions": braid_inversions(braid_permutation(n, word)),
        "nonidentity": images != [[i] for i in range(1, n + 1)],
        "lower": lower,
        "upper": len(witness),
        "upper_witness": witness,
        "exact": lower == len(witness),
        "lower_method": method,
        "exhaustion": exhaustion,
    }


def braid_example(identifier, n, word, equivalent_word=None, exhaust_cap=None):
    images = braid_artin(n, word)
    probes = []
    for k in range(len(word)):
        deleted = word[:k] + word[k + 1:]
        flipped = word[:k] + [-word[k]] + word[k + 1:]
        probes.append({
            "position": k,
            "deletion_semantic": braid_artin(n, deleted) != images,
            "sign_flip_semantic": braid_artin(n, flipped) != images,
        })
    return {
        "id": identifier, "n": n, "word": word,
        "artin_images": images,
        "burau_matrix": braid_burau(n, word),
        "writhe": braid_writhe(word),
        "permutation_bottom_labels": braid_permutation(n, word),
        "crossing_count": len(word), "edit_probes": probes,
        "crossing_bounds": braid_bounds(n, word, equivalent_word, exhaust_cap),
    }


def braid_step(word, rule, offset, insertion=None):
    if rule == "far_commute":
        a, b = word[offset:offset + 2]
        if abs(abs(a) - abs(b)) < 2:
            raise ValueError("crossings are not far apart")
        new = word[:offset] + [b, a] + word[offset + 2:]
    elif rule == "r2_delete":
        a, b = word[offset:offset + 2]
        if a != -b:
            raise ValueError("R2 deletion needs an inverse pair")
        new = word[:offset] + word[offset + 2:]
    elif rule == "r2_insert":
        if type(insertion) is not int or insertion == 0:
            raise ValueError("R2 insertion needs a signed generator")
        new = word[:offset] + [insertion, -insertion] + word[offset:]
    elif rule == "r3":
        a, b, c = word[offset:offset + 3]
        sa, sb, sc = (1 if q > 0 else -1 for q in (a, b, c))
        if abs(a) != abs(c) or abs(abs(a) - abs(b)) != 1 or not (sa == sb or sb == sc):
            raise ValueError("not an oriented Reidemeister III braid pattern")
        new = word[:offset] + [sc * abs(b), sb * abs(a), sa * abs(b)] + word[offset + 3:]
    else:
        raise ValueError("unknown rewrite")
    step = {"rule": rule, "offset": offset, "after": new,
            "tier": "A" if rule == "far_commute" else "L"}
    return new, step


def braid_rewrite(identifier, n, initial, operations, medium="plane_signed_projection"):
    current, steps = initial[:], []
    for operation in operations:
        current, step = braid_step(current, *operation)
        if medium == "spatial_geometric_braid":
            step["tier"] = "A"
        steps.append(step)
    if braid_artin(n, current) != braid_artin(n, initial):
        raise ArithmeticError("rewrite changed the braid")
    return {"id": identifier, "n": n, "medium": medium, "initial": initial,
            "steps": steps, "final": current, "artin_images": braid_artin(n, initial),
            "burau_matrix": braid_burau(n, initial)}


def braid_contracts():
    return [
        {"id": "plane_signed_projection",
         "ambient": "boundary-fixed orientation-preserving planar ambient isotopy of signed strand diagrams",
         "native_word_rules": ["far_commute"],
         "local_rules": ["r2_insert", "r2_delete", "r3"],
         "external_complete_equality": "faithful_Artin_free_group_action",
         "equal_height_disjoint_crossings_allowed": True},
        {"id": "spatial_geometric_braid",
         "ambient": "boundary-fixed isotopy through disjoint height-monotone strands in D2 times [0,1]",
         "native_word_rules": ["far_commute", "r2_insert", "r2_delete", "r3"],
         "local_rules": [],
         "external_complete_equality": "faithful_Artin_free_group_action",
         "equal_height_disjoint_crossings_allowed": True},
    ]


def braid_ledger():
    rows = []
    for medium in ("plane_signed_projection", "spatial_geometric_braid"):
        for law in ("far_commutativity", "inverse_cancellation", "Artin_R3"):
            rows.append({"medium": medium, "law": law,
                         "tier": "A" if medium == "spatial_geometric_braid" or law == "far_commutativity" else "L"})
        for query, complete in (("writhe", False), ("closure_pairwise_linking", False), ("braid_equality_Artin_action", True)):
            rows.append({"medium": medium, "query": query, "tier": "E", "complete_braid_invariant": complete})
        rows.append({"medium": medium, "query": "unreduced_Burau_Laurent_matrix", "tier": "E",
                     "completeness_claim": "not_used_to_decide_braid_equality"})
    return rows


def braid_permutation_control(identifier, n, word):
    perm = braid_permutation(n, word)
    return {"id": identifier, "n": n, "word": word,
            "permutation_bottom_labels": perm,
            "sign_flip_semantic": [braid_permutation(n, word[:k] + [-a] + word[k + 1:]) != perm for k, a in enumerate(word)],
            "deletion_semantic": [braid_permutation(n, word[:k] + word[k + 1:]) != perm for k in range(len(word))],
            "shortest_unsigned_word": braid_shortest_permutation_word(perm),
            "minimum_crossings": braid_inversions(perm)}


def braid_generate():
    commutator = [1, 1, 2, 2, -1, -1, -2, -2]
    examples = [
        braid_example("B3_identity", 3, []),
        braid_example("B3_positive_generator", 3, [1]),
        braid_example("B3_negative_generator", 3, [-1]),
        braid_example("B3_removable_R2_pair", 3, [1, -1], []),
        braid_example("B3_positive_R3", 3, [1, 2, 1]),
        braid_example("B3_negative_R3", 3, [-1, -2, -1]),
        braid_example("B3_pure_commutator", 3, commutator, exhaust_cap=8),
        braid_example("B4_far_commutation", 4, [1, 3]),
        braid_example("B4_mixed_far_commutation", 4, [1, -3]),
        braid_example("B4_contextual_R3", 4, [3, 1, 2, 1, -3]),
    ]
    rewrites = [
        braid_rewrite("B4_far_positive_context", 4, [2, 1, 3, -2], [("far_commute", 1)]),
        braid_rewrite("B4_far_mixed_context", 4, [-2, -1, 3, 2], [("far_commute", 1)]),
        braid_rewrite("B3_R2_delete", 3, [1, -1], [("r2_delete", 0)]),
        braid_rewrite("B4_R2_insert_delete_context", 4, [2, 3], [("r2_insert", 1, -1), ("r2_delete", 1)]),
        braid_rewrite("B4_contextual_positive_R3", 4, [3, 1, 2, 1, -3], [("r3", 1)]),
        braid_rewrite("B4_contextual_negative_R3", 4, [-3, -1, -2, -1, 3], [("r3", 1)]),
        braid_rewrite("B4_spatial_R2_R3", 4, [3, 1, 2, 1, -3], [("r3", 1), ("r2_insert", 2, 2)], "spatial_geometric_braid"),
    ]
    for signs in itertools.product((1, -1), repeat=3):
        a, b, c = signs
        if a == b or b == c:
            rewrites.append(braid_rewrite("B3_R3_" + "".join("p" if s > 0 else "m" for s in signs),
                                          3, [a, 2 * b, c], [("r3", 0)]))
    permutations = [
        braid_permutation_control("S3_generator", 3, [1]),
        braid_permutation_control("S3_square", 3, [1, 1]),
        braid_permutation_control("S3_R3", 3, [-1, 2, -1]),
        braid_permutation_control("S4_mixed", 4, [1, -3, 2, -1, 2]),
        braid_permutation_control("S4_square", 4, [-2, -2]),
    ]
    closure = []
    for identifier, n, word in (("three_component_unlink", 3, []), ("Hopf_plus_unknot", 3, [1, 1]),
                                ("pure_commutator", 3, commutator), ("one_component_closure", 3, [1, 2]),
                                ("four_strand_mixed", 4, [1, 1, -3, -3])):
        closure.append({"id": identifier, "n": n, "word": word,
                        "closure": "standard_oriented_braid_closure", **braid_closure(n, word)})
    counterexamples = [
        {"kind": "R2_individual_vs_batch", "n": 3, "word": [1, -1],
         "individual_deletion_semantic": [True, True], "individual_sign_flip_semantic": [True, True],
         "batch_deleted_positions": [0, 1], "batch_semantic": False, "minimum_crossings": 0},
        {"kind": "writhe_and_linking_incomplete", "n": 3, "left": [], "right": commutator,
         "writhe_equal": True, "permutation_equal": True, "closure_linking_equal": True, "braid_equal": False},
        {"kind": "symmetric_sign_quotient", "n": 4, "left": [2], "right": [-2],
         "permutation_equal": True, "braid_equal": False},
        {"kind": "knot_R1_writhe", "before_gauss": [], "after_gauss": [[1, "O", 1], [1, "U", 1]],
         "writhe_before": 0, "writhe_after": 1, "knot_type_preserved": True,
         "scope": "single certified Reidemeister-I curl; no general knot-equivalence algorithm"},
    ]
    return {"schema": "q63-braid-v1", "artin_convention": BRAID_CONVENTION,
            "contracts": braid_contracts(), "law_ledger": braid_ledger(),
            "examples": examples, "rewrites": rewrites, "permutation_controls": permutations,
            "closure_linking": closure, "counterexamples": counterexamples,
            "boundaries": {
                "Artin_action_complete_for_fixed_n_braid_equality": True,
                "Artin_action_complete_for_link_closure_equivalence": False,
                "writhe_is_unframed_knot_invariant": False,
                "linking_requires_oriented_closure_or_pure_braid_convention": True,
                "bounded_shortest_braid_synthesis": "EXACT_or_UNKNOWN; default word-length cap 8",
                "Burau_implemented": True,
                "Alexander_Garside_implemented": False,
                "Burau_equality_used_as_complete_decider": False,
                "B3_far_commutativity_has_instantiation": False,
                "individual_edit_sensitivity_partitions_crossing_minimum": False,
            }}


def braid_main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=str(Path(__file__).with_name("braid_data.json")))
    args = parser.parse_args()
    data = braid_generate()
    Path(args.output).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "generated", "examples": len(data["examples"]),
                      "rewrites": len(data["rewrites"]), "output": str(args.output)}))


if __name__ == "__main__":
    braid_main()
