#!/usr/bin/env python3
# Q63 standalone checker. Standard library only; no sibling imports.
"""Independent stdlib-only braid verifier fragment; no sibling imports.

Public entry: verify_braid(c). All other names use the _br_ prefix.
The Artin action is evaluated by substituting individual generators in reverse
word order, independently of the producer's accumulated-image composition.
"""


def _br_need(value, message):
    if not value:
        raise ValueError("braid certificate: " + message)


def _br_keys(record, keys):
    _br_need(type(record) is dict and set(record) == set(keys.split()), "unexpected or missing record fields")


def _br_same(left, right):
    """JSON equality that does not identify true with 1 or 1.0 with 1."""
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(_br_same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(_br_same(a, b) for a, b in zip(left, right))
    return left == right


def _br_valid_word(n, word):
    _br_need(type(n) is int and n >= 2, "invalid strand count")
    _br_need(type(word) is list and all(type(a) is int and 0 < abs(a) < n for a in word), "invalid braid word")


def _br_normal(word):
    answer = []
    for letter in word:
        if answer and letter == -answer[-1]:
            answer.pop()
        else:
            answer.append(letter)
    return answer


def _br_action(n, word):
    _br_valid_word(n, word)
    results = []
    for basis in range(1, n + 1):
        expression = [basis]
        for generator in reversed(word):
            i = abs(generator)
            next_expression = []
            for letter in expression:
                j = abs(letter)
                if generator > 0 and j == i:
                    substituted = [i + 1]
                elif generator > 0 and j == i + 1:
                    substituted = [-i - 1, i, i + 1]
                elif generator < 0 and j == i:
                    substituted = [i, i + 1, -i]
                elif generator < 0 and j == i + 1:
                    substituted = [i]
                else:
                    substituted = [j]
                if letter < 0:
                    substituted = [-a for a in reversed(substituted)]
                for a in substituted:
                    if next_expression and next_expression[-1] == -a:
                        next_expression.pop()
                    else:
                        next_expression.append(a)
            expression = next_expression
        results.append(expression)
    return results


def _br_perm(n, word):
    _br_valid_word(n, word)
    labels = list(range(1, n + 1))
    for generator in word:
        i = abs(generator)
        labels[i - 1:i + 1] = list(reversed(labels[i - 1:i + 1]))
    return labels


def _br_writhe(word):
    return sum((a > 0) - (a < 0) for a in word)


def _br_inv_count(perm):
    return sum(perm[i] > perm[j] for i in range(len(perm)) for j in range(i + 1, len(perm)))


def _br_poly_sum(terms):
    exponents = sorted({e for poly in terms for e, _ in poly})
    answer = []
    for e in exponents:
        coefficient = sum(c for poly in terms for f, c in poly if f == e)
        if coefficient:
            answer.append((e, coefficient))
    return answer


def _br_poly_times(a, b):
    return _br_poly_sum([[(e + f, c * d)] for e, c in a for f, d in b])


def _br_burau(n, word):
    """Independent sparse-polynomial evaluator using two column updates."""
    _br_valid_word(n, word)
    matrix = [[[(0, 1)] if r == c else [] for c in range(n)] for r in range(n)]
    for a in word:
        k = abs(a) - 1
        for row in matrix:
            u, v = row[k], row[k + 1]
            if a > 0:
                row[k] = _br_poly_sum([_br_poly_times(u, [(0, 1), (1, -1)]), v])
                row[k + 1] = _br_poly_times(u, [(1, 1)])
            else:
                row[k] = _br_poly_times(v, [(-1, 1)])
                row[k + 1] = _br_poly_sum([u, _br_poly_times(v, [(-1, -1), (0, 1)])])
    return [[{str(e): c for e, c in poly} for poly in row] for row in matrix]


def _br_closure(n, word):
    perm = _br_perm(n, word)
    classes = []
    seen = set()
    for start in range(1, n + 1):
        if start in seen:
            continue
        orbit, current = set(), start
        while current not in orbit:
            orbit.add(current)
            current = perm[current - 1]
        seen |= orbit
        classes.append(sorted(orbit))
    component = {a: k for k, orbit in enumerate(classes) for a in orbit}
    signs = {}
    labels = list(range(1, n + 1))
    for a in word:
        i = abs(a) - 1
        pair = tuple(sorted((component[labels[i]], component[labels[i + 1]])))
        if pair[0] != pair[1]:
            signs[pair] = signs.get(pair, 0) + ((a > 0) - (a < 0))
        labels[i:i + 2] = list(reversed(labels[i:i + 2]))
    result = [[0 for _ in classes] for _ in classes]
    for (i, j), total in signs.items():
        _br_need(total % 2 == 0, "nonintegral closure linking number")
        result[i][j] = result[j][i] = total // 2
    return {"cycles": classes, "pairwise_linking": result}


def _br_exhaust_minimum(n, word, cap):
    _br_need(type(cap) is int and cap >= 0, "invalid exhaustion cap")
    target_images = _br_action(n, word)
    writhe, permutation, linking = _br_writhe(word), _br_perm(n, word), _br_closure(n, word)
    lower = max(abs(writhe), _br_inv_count(permutation), int(target_images != [[i] for i in range(1, n + 1)]))
    lower += (lower - writhe) % 2
    counters = [0, 0, 0, 0, 0]
    alphabet = list(range(1 - n, 0)) + list(range(1, n))
    radix = len(alphabet)
    def result(status, minimum, witness):
        return {"status": status, "cap": cap, "elementary_lower": lower,
                "lower": minimum, "upper": len(witness), "word": witness,
                "candidate_count": counters[0], "writhe_survivors": counters[1],
                "permutation_survivors": counters[2], "linking_survivors": counters[3],
                "artin_evaluations": counters[4]}
    if lower == len(word):
        return result("EXACT", lower, word[:])
    # Integer ranks enumerate all words lexicographically. Removing words with
    # adjacent inverse letters gives the producer's recursive enumeration.
    for length in range(lower, min(cap, len(word)) + 1, 2):
        for rank in range(radix ** length):
            digits, rest = [], rank
            for _ in range(length):
                digits.append(alphabet[rest % radix])
                rest //= radix
            candidate = list(reversed(digits))
            if any(a == -b for a, b in zip(candidate, candidate[1:])):
                continue
            counters[0] += 1
            if _br_writhe(candidate) != writhe:
                continue
            counters[1] += 1
            if _br_perm(n, candidate) != permutation:
                continue
            counters[2] += 1
            if _br_closure(n, candidate) != linking:
                continue
            counters[3] += 1
            counters[4] += 1
            if _br_action(n, candidate) == target_images:
                return result("EXACT", length, candidate)
    new_lower = max(lower, cap + 1)
    new_lower += (new_lower - writhe) % 2
    return result("UNKNOWN", new_lower, word[:])


def _br_check_bounds(n, word, bounds, images):
    _br_keys(bounds, "writhe_abs permutation_inversions nonidentity lower upper upper_witness exact lower_method exhaustion")
    witness = bounds["upper_witness"]
    _br_valid_word(n, witness)
    _br_need(_br_action(n, witness) == images, "upper-bound witness denotes a different braid")
    w, inversions = abs(_br_writhe(word)), _br_inv_count(_br_perm(n, word))
    nonidentity = images != [[i] for i in range(1, n + 1)]
    lower = max(w, inversions, int(nonidentity))
    lower += (lower - w) % 2
    method, exhaustion = bounds["lower_method"], bounds["exhaustion"]
    if method == "bounded_exhaustion":
        _br_need(type(exhaustion) is dict and "cap" in exhaustion, "missing exhaustive-search transcript")
        expected_exhaustion = _br_exhaust_minimum(n, word, exhaustion["cap"])
        _br_need(_br_same(exhaustion, expected_exhaustion), "exhaustion transcript or minimum is false")
        lower = expected_exhaustion["lower"]
        if expected_exhaustion["status"] == "EXACT":
            _br_need(witness == expected_exhaustion["word"], "incorrect exhaustive shortest word")
    else:
        _br_need(method == "elementary" and exhaustion is None, "unknown crossing lower-bound method")
    expected = {"writhe_abs": w, "permutation_inversions": inversions, "nonidentity": nonidentity,
                "lower": lower, "upper": len(witness), "upper_witness": witness, "exact": lower == len(witness),
                "lower_method": method, "exhaustion": exhaustion}
    _br_need(_br_same(bounds, expected) and lower <= len(witness), "incorrect crossing bound or exactness claim")


def _br_check_example(record):
    _br_keys(record, "id n word artin_images burau_matrix writhe permutation_bottom_labels crossing_count edit_probes crossing_bounds")
    n, word = record["n"], record["word"]
    images = _br_action(n, word)
    _br_need(_br_same(record["artin_images"], images), "wrong Artin images")
    _br_need(_br_same(record["burau_matrix"], _br_burau(n, word)), "wrong Laurent Burau matrix")
    _br_need(_br_same(record["writhe"], _br_writhe(word)), "wrong writhe")
    _br_need(_br_same(record["permutation_bottom_labels"], _br_perm(n, word)), "wrong endpoint permutation")
    _br_need(_br_same(record["crossing_count"], len(word)), "wrong crossing count")
    probes = []
    for k, a in enumerate(word):
        deleted = word[:k] + word[k + 1:]
        flipped = word[:k] + [-a] + word[k + 1:]
        probes.append({"position": k, "deletion_semantic": _br_action(n, deleted) != images,
                       "sign_flip_semantic": _br_action(n, flipped) != images})
    _br_need(_br_same(record["edit_probes"], probes), "incorrect semantic edit probe")
    _br_check_bounds(n, word, record["crossing_bounds"], images)


def _br_check_rewrite(record):
    _br_keys(record, "id n medium initial steps final artin_images burau_matrix")
    n, current, medium = record["n"], record["initial"], record["medium"]
    _br_need(medium in ("plane_signed_projection", "spatial_geometric_braid"), "unknown ambient contract")
    initial_images = _br_action(n, current)
    _br_need(record["steps"], "empty rewrite proof")
    for step in record["steps"]:
        _br_keys(step, "rule offset after tier")
        rule, k, after = step["rule"], step["offset"], step["after"]
        _br_need(type(k) is int and 0 <= k <= len(current), "invalid local rewrite offset")
        _br_valid_word(n, after)
        expected_tier = "A" if medium == "spatial_geometric_braid" or rule == "far_commute" else "L"
        _br_need(step["tier"] == expected_tier, "incorrect A/L tier")
        if rule == "far_commute":
            _br_need(k + 2 <= len(current), "truncated far-commutativity pattern")
            a, b = current[k:k + 2]
            _br_need(abs(abs(a) - abs(b)) >= 2, "adjacent generators cannot far-commute")
            expected = current[:k] + [b, a] + current[k + 2:]
        elif rule == "r2_delete":
            _br_need(k + 2 <= len(current) and current[k] == -current[k + 1], "invalid R2 pair")
            expected = current[:k] + current[k + 2:]
        elif rule == "r2_insert":
            _br_need(len(after) == len(current) + 2 and k + 2 <= len(after), "invalid R2 insertion size")
            a, b = after[k:k + 2]
            _br_need(a == -b, "R2 insertion needs opposite signs")
            expected = current[:k] + [a, b] + current[k:]
        elif rule == "r3":
            _br_need(k + 3 <= len(current), "truncated R3 pattern")
            a, b, c = current[k:k + 3]
            sa, sb, sc = ((q > 0) - (q < 0) for q in (a, b, c))
            _br_need(abs(a) == abs(c) and abs(abs(a) - abs(b)) == 1, "wrong R3 generator indices")
            _br_need(sa == sb or sb == sc, "cyclic over/under pattern is not an R3 move")
            expected = current[:k] + [sc * abs(b), sb * abs(a), sa * abs(b)] + current[k + 3:]
        else:
            raise ValueError("braid certificate: unrecognized local rule")
        _br_need(after == expected, "rewrite changed context or replacement")
        _br_need(_br_action(n, after) == _br_action(n, current), "rewrite changed Artin action")
        _br_need(_br_burau(n, after) == _br_burau(n, current), "rewrite changed Burau matrix")
        current = after
    _br_need(_br_same(current, record["final"]) and _br_same(record["artin_images"], initial_images), "wrong rewrite result")
    _br_need(_br_same(record["burau_matrix"], _br_burau(n, current)), "wrong rewrite Burau matrix")


def _br_check_permutation(record):
    _br_keys(record, "id n word permutation_bottom_labels sign_flip_semantic deletion_semantic shortest_unsigned_word minimum_crossings")
    n, word = record["n"], record["word"]
    perm = _br_perm(n, word)
    _br_need(_br_same(record["permutation_bottom_labels"], perm), "wrong symmetric permutation")
    flips = [_br_perm(n, word[:k] + [-a] + word[k + 1:]) != perm for k, a in enumerate(word)]
    deletions = [_br_perm(n, word[:k] + word[k + 1:]) != perm for k in range(len(word))]
    _br_need(_br_same(record["sign_flip_semantic"], flips) and _br_same(record["deletion_semantic"], deletions), "wrong symmetric edit sensitivity")
    shortest = record["shortest_unsigned_word"]
    _br_valid_word(n, shortest)
    _br_need(all(a > 0 for a in shortest) and _br_perm(n, shortest) == perm, "incorrect symmetric synthesis")
    minimum = _br_inv_count(perm)
    _br_need(_br_same(record["minimum_crossings"], minimum) and minimum == len(shortest), "incorrect permutation crossing minimum")


def _br_expected_contracts():
    return [
        {"id": "plane_signed_projection",
         "ambient": "boundary-fixed orientation-preserving planar ambient isotopy of signed strand diagrams",
         "native_word_rules": ["far_commute"], "local_rules": ["r2_insert", "r2_delete", "r3"],
         "external_complete_equality": "faithful_Artin_free_group_action", "equal_height_disjoint_crossings_allowed": True},
        {"id": "spatial_geometric_braid",
         "ambient": "boundary-fixed isotopy through disjoint height-monotone strands in D2 times [0,1]",
         "native_word_rules": ["far_commute", "r2_insert", "r2_delete", "r3"], "local_rules": [],
         "external_complete_equality": "faithful_Artin_free_group_action", "equal_height_disjoint_crossings_allowed": True},
    ]


def _br_check_counterexamples(records):
    _br_need(type(records) is list and len(records) == 4, "missing mandatory counterexample")
    by_kind = {record.get("kind"): record for record in records}
    _br_need(len(by_kind) == 4, "duplicate counterexample")
    expected = {
        "R2_individual_vs_batch": {"kind": "R2_individual_vs_batch", "n": 3, "word": [1, -1],
            "individual_deletion_semantic": [True, True], "individual_sign_flip_semantic": [True, True],
            "batch_deleted_positions": [0, 1], "batch_semantic": False, "minimum_crossings": 0},
        "writhe_and_linking_incomplete": {"kind": "writhe_and_linking_incomplete", "n": 3,
            "left": [], "right": [1, 1, 2, 2, -1, -1, -2, -2], "writhe_equal": True,
            "permutation_equal": True, "closure_linking_equal": True, "braid_equal": False},
        "symmetric_sign_quotient": {"kind": "symmetric_sign_quotient", "n": 4, "left": [2], "right": [-2],
            "permutation_equal": True, "braid_equal": False},
        "knot_R1_writhe": {"kind": "knot_R1_writhe", "before_gauss": [],
            "after_gauss": [[1, "O", 1], [1, "U", 1]], "writhe_before": 0, "writhe_after": 1,
            "knot_type_preserved": True,
            "scope": "single certified Reidemeister-I curl; no general knot-equivalence algorithm"},
    }
    _br_need(_br_same(by_kind, expected), "altered counterexample contract or conclusion")
    identity = [[1], [2], [3]]
    _br_need(_br_action(3, [1, -1]) == identity, "R2 counterexample failed")
    _br_need(all(_br_action(3, w) != identity for w in ([1], [-1], [1, 1], [-1, -1])), "R2 edit test failed")
    commutator = expected["writhe_and_linking_incomplete"]["right"]
    _br_need(_br_writhe(commutator) == 0 and _br_perm(3, commutator) == [1, 2, 3], "commutator coarse invariant failed")
    _br_need(_br_closure(3, commutator) == _br_closure(3, []), "commutator linking failed")
    _br_need(_br_action(3, commutator) != identity, "commutator is trivial")
    _br_need(_br_perm(4, [2]) == _br_perm(4, [-2]) and _br_action(4, [2]) != _br_action(4, [-2]), "symmetric quotient failed")
    # The empty circle and the one-crossing Gauss code are related by the
    # certified R1 schema. It adds one crossing of sign +1 to the same circle.
    gauss = expected["knot_R1_writhe"]["after_gauss"]
    _br_need(len(gauss) == 2 and gauss[0][0] == gauss[1][0] and {r[1] for r in gauss} == {"O", "U"}
             and gauss[0][2] == gauss[1][2] == 1, "invalid one-crossing R1 code")


def verify_braid(c):
    _br_keys(c, "schema artin_convention contracts law_ledger examples rewrites permutation_controls closure_linking counterexamples boundaries")
    _br_need(c["schema"] == "q63-braid-v1", "unknown schema")
    _br_need(_br_same(c["artin_convention"], {
        "word_order": "left_to_right_top_to_bottom",
        "positive_overstrand": "right_incoming_strand",
        "positive_action": "x_i->x_(i+1); x_(i+1)->x_(i+1)^-1 x_i x_(i+1)",
        "composition": "rho(a1...ak)=rho(a1) o ... o rho(ak); rightmost acts first",
        "permutation": "bottom_slot_to_top_label", "closure": "standard_oriented_braid_closure",
        "burau_positive_block": "[[1-t,t],[1,0]] over Z[t,t^-1]",
        "burau_json": "matrix of exponent-string to nonzero integer coefficient maps"}), "changed action convention")
    _br_need(_br_same(c["contracts"], _br_expected_contracts()), "changed native contract")
    ledger = []
    for medium in ("plane_signed_projection", "spatial_geometric_braid"):
        for law in ("far_commutativity", "inverse_cancellation", "Artin_R3"):
            ledger.append({"medium": medium, "law": law,
                           "tier": "A" if medium == "spatial_geometric_braid" or law == "far_commutativity" else "L"})
        for query, complete in (("writhe", False), ("closure_pairwise_linking", False), ("braid_equality_Artin_action", True)):
            ledger.append({"medium": medium, "query": query, "tier": "E", "complete_braid_invariant": complete})
        ledger.append({"medium": medium, "query": "unreduced_Burau_Laurent_matrix", "tier": "E",
                       "completeness_claim": "not_used_to_decide_braid_equality"})
    _br_need(_br_same(c["law_ledger"], ledger), "incorrect law/evaluator ledger")
    for key in ("examples", "rewrites", "permutation_controls", "closure_linking"):
        _br_need(type(c[key]) is list and c[key], "empty control family")
        ids = [v.get("id") for v in c[key]]
        _br_need(all(type(v) is str for v in ids) and len(set(ids)) == len(ids), "duplicate or invalid control identifiers")
    for record in c["examples"]:
        _br_check_example(record)
    mandatory_examples = {"B3_identity": (3, []), "B3_positive_generator": (3, [1]), "B3_negative_generator": (3, [-1]),
                          "B3_removable_R2_pair": (3, [1, -1]),
                          "B3_positive_R3": (3, [1, 2, 1]), "B3_negative_R3": (3, [-1, -2, -1]),
                          "B3_pure_commutator": (3, [1, 1, 2, 2, -1, -1, -2, -2]),
                          "B4_far_commutation": (4, [1, 3]), "B4_mixed_far_commutation": (4, [1, -3]),
                          "B4_contextual_R3": (4, [3, 1, 2, 1, -3])}
    example_map = {r["id"]: (r["n"], r["word"]) for r in c["examples"]}
    _br_need(all(example_map.get(k) == v for k, v in mandatory_examples.items()), "missing B3/B4 controls")
    _br_need(all(r["crossing_bounds"]["exact"] is True for r in c["examples"] if r["id"] in mandatory_examples),
             "mandatory crossing minimum is not exact")
    for record in c["rewrites"]:
        _br_check_rewrite(record)
    rewrite_ids = {r["id"] for r in c["rewrites"]}
    _br_need({"B4_far_positive_context", "B4_far_mixed_context", "B3_R2_delete", "B4_R2_insert_delete_context",
              "B4_contextual_positive_R3", "B4_contextual_negative_R3", "B4_spatial_R2_R3",
              "B3_R3_ppp", "B3_R3_ppm", "B3_R3_pmm", "B3_R3_mpp", "B3_R3_mmp", "B3_R3_mmm"} <= rewrite_ids,
             "missing contextual or signed local-law controls")
    for record in c["permutation_controls"]:
        _br_check_permutation(record)
    _br_need({r["n"] for r in c["permutation_controls"]} >= {3, 4}, "missing S3/S4 controls")
    for record in c["closure_linking"]:
        _br_keys(record, "id n word closure cycles pairwise_linking")
        _br_need(record["closure"] == "standard_oriented_braid_closure", "undeclared linking closure")
        computed = _br_closure(record["n"], record["word"])
        _br_need(_br_same(record["cycles"], computed["cycles"]) and _br_same(record["pairwise_linking"], computed["pairwise_linking"]), "incorrect closure linking")
    _br_check_counterexamples(c["counterexamples"])
    _br_need(_br_same(c["boundaries"], {
        "Artin_action_complete_for_fixed_n_braid_equality": True,
        "Artin_action_complete_for_link_closure_equivalence": False,
        "writhe_is_unframed_knot_invariant": False,
        "linking_requires_oriented_closure_or_pure_braid_convention": True,
        "bounded_shortest_braid_synthesis": "EXACT_or_UNKNOWN; default word-length cap 8",
        "Burau_implemented": True,
        "Alexander_Garside_implemented": False,
        "Burau_equality_used_as_complete_decider": False,
        "B3_far_commutativity_has_instantiation": False,
        "individual_edit_sensitivity_partitions_crossing_minimum": False}), "incorrect scope claim")
    return {"examples": len(c["examples"]), "rewrites": len(c["rewrites"]),
            "rewrite_steps": sum(len(r["steps"]) for r in c["rewrites"]),
            "semantic_crossing_probes": sum(len(r["edit_probes"]) for r in c["examples"]),
            "permutation_controls": len(c["permutation_controls"]),
            "closure_linking_controls": len(c["closure_linking"]), "counterexamples": len(c["counterexamples"])}


"""Exact incidence certificates. Self-contained; concatenate into checker.py.

Only verify_incidence is public. Every helper/import is prefixed inc_.
The checker accepts certificates, never constructs coordinates or trusts a name.
"""
from collections import Counter as inc_Counter
from fractions import Fraction as inc_Fraction
from itertools import combinations as inc_combinations, product as inc_product
import re as inc_re
from math import isqrt as inc_isqrt


def inc_need(condition, message):
    if not condition:
        raise ValueError("incidence: " + message)


def inc_keys(value, required, optional=()):
    inc_need(type(value) is dict, "expected an object")
    inc_need(set(required) <= set(value) <= set(required) | set(optional),
             "missing or unknown object key")


def inc_int(value, low=0):
    inc_need(type(value) is int and value >= low, "invalid integer")
    return value


def inc_name(value):
    inc_need(type(value) is str and 1 <= len(value) <= 128, "invalid identifier")
    return value


def inc_rat(value):
    inc_need(type(value) is str and len(value) <= 128 and
             inc_re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value),
             "rational must be a canonical integer or fraction string")
    out = inc_Fraction(value)
    inc_need(str(out) == value, "rational is not in canonical form")
    return out



def inc_sign(value):
    return (value > 0) - (value < 0)


def inc_radical_sign(a, b, d):
    """Sign of a+b*sqrt(d), using ordered-field arithmetic only; d >= 0."""
    inc_need(d >= 0, "negative squared radical")
    if d == 0 or b == 0:
        return inc_sign(a)
    if a == 0:
        return inc_sign(b)
    if inc_sign(a) == inc_sign(b):
        return inc_sign(a)
    comparison = inc_sign(a * a - b * b * d)
    return inc_sign(a) * comparison


class inc_Quadratic:
    """Exact a+b*sqrt(d) in a fixed real quadratic field."""
    __slots__ = ("a", "b", "d")

    def __init__(self, a, b, d):
        self.a, self.b, self.d = inc_Fraction(a), inc_Fraction(b), d

    def inc_coerce(self, other):
        if isinstance(other, inc_Quadratic):
            inc_need(other.d == self.d, "mixed quadratic fields")
            return other
        if type(other) is int or isinstance(other, inc_Fraction):
            return inc_Quadratic(other, 0, self.d)
        return NotImplemented

    def __add__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_Quadratic(self.a + other.a, self.b + other.b, self.d)

    __radd__ = __add__

    def __neg__(self):
        return inc_Quadratic(-self.a, -self.b, self.d)

    def __sub__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else self + (-other)

    def __rsub__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else other + (-self)

    def __mul__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_Quadratic(self.a * other.a + self.d * self.b * other.b,
                             self.a * other.b + self.b * other.a, self.d)

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        denominator = other.a * other.a - self.d * other.b * other.b
        inc_need(denominator != 0, "division by zero in quadratic field")
        return inc_Quadratic((self.a * other.a - self.d * self.b * other.b) / denominator,
                             (self.b * other.a - self.a * other.b) / denominator, self.d)

    def __rtruediv__(self, other):
        other = self.inc_coerce(other)
        return NotImplemented if other is NotImplemented else other / self

    def __pow__(self, exponent):
        inc_need(type(exponent) is int and exponent >= 0, "unsupported quadratic-field power")
        value = inc_Quadratic(1, 0, self.d)
        for _ in range(exponent):
            value = value * self
        return value

    def __eq__(self, other):
        other = self.inc_coerce(other)
        return False if other is NotImplemented else self.a == other.a and self.b == other.b

    def __hash__(self):
        if self.b == 0:
            return hash(self.a)
        return hash((self.a, self.b, self.d))

    def inc_compare(self, other):
        other = self.inc_coerce(other)
        if other is NotImplemented:
            return NotImplemented
        return inc_radical_sign(self.a - other.a, self.b - other.b, self.d)

    def __lt__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value < 0

    def __le__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value <= 0

    def __gt__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value > 0

    def __ge__(self, other):
        value = self.inc_compare(other)
        return NotImplemented if value is NotImplemented else value >= 0

    def __bool__(self):
        return self.a != 0 or self.b != 0


def inc_coordinate(value, quadratic_field):
    if quadratic_field is None:
        return inc_rat(value)
    inc_need(type(value) is list and len(value) == 2, "quadratic coordinate must be [a,b]")
    return inc_Quadratic(inc_rat(value[0]), inc_rat(value[1]), quadratic_field)


def inc_roots_in_unit_interval(a, b, c):
    """Return (transverse roots, tangent roots) of a*t^2+b*t+c, a>0."""
    inc_need(a > 0, "quadratic leading coefficient must be positive")
    discriminant = b * b - 4 * a * c
    if discriminant < 0:
        return 0, 0
    if discriminant == 0:
        root = -b / (2 * a)
        return 0, int(0 <= root <= 1)
    count = 0
    for radical_sign in (-1, 1):
        if inc_radical_sign(-b, radical_sign, discriminant) >= 0 and \
           inc_radical_sign(-b - 2 * a, radical_sign, discriminant) <= 0:
            count += 1
    return count, 0


def inc_intersections(coords, primitives, blocks):
    """Count unmarked primitive-pair intersections, not distinct locations."""
    out = {"segment_segment_crossings": 0, "segment_circle_crossings": 0,
           "segment_circle_tangencies": 0, "circle_circle_crossings": 0,
           "circle_circle_tangencies": 0, "marked_pair_intersections": 0}
    for i, j in inc_combinations(range(len(primitives)), 2):
        first, second = primitives[i], primitives[j]
        marked = len(blocks[i] & blocks[j])
        out["marked_pair_intersections"] += marked
        if first[0] == second[0] == "segment":
            a, b = (coords[k] for k in first[1])
            c, d = (coords[k] for k in second[1])
            vx, vy, wx, wy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
            denominator = vx * wy - vy * wx
            if denominator == 0:
                inc_need(inc_det(a, b, c) != 0, "coincident straight supports")
                total = 0
            else:
                t = ((c[0] - a[0]) * wy - (c[1] - a[1]) * wx) / denominator
                u = ((c[0] - a[0]) * vy - (c[1] - a[1]) * vx) / denominator
                total = int(0 <= t <= 1 and 0 <= u <= 1)
            inc_need(total >= marked, "marked line intersection missing from segments")
            out["segment_segment_crossings"] += total - marked
        elif first[0] == second[0] == "circle":
            u1, v1, w1 = first[1]
            u2, v2, w2 = second[1]
            lx, ly, lc = u1 - u2, v1 - v2, w1 - w2
            if lx == ly == 0:
                inc_need(lc != 0, "coincident circles")
                cross, touch = 0, 0
            else:
                x, y = (-lc / lx, 0) if lx != 0 else (0, -lc / ly)
                dx, dy = -ly, lx
                qa = dx * dx + dy * dy
                qb = 2 * x * dx + 2 * y * dy + u1 * dx + v1 * dy
                qc = x * x + y * y + u1 * x + v1 * y + w1
                discriminant = qb * qb - 4 * qa * qc
                cross, touch = (2, 0) if discriminant > 0 else ((0, 1) if discriminant == 0 else (0, 0))
            inc_need(cross + touch >= marked, "missing marked circle intersection")
            out["circle_circle_crossings"] += cross - marked if cross else 0
            out["circle_circle_tangencies"] += touch - marked if touch else 0
        else:
            seg, circle = (first, second) if first[0] == "segment" else (second, first)
            a, b = (coords[k] for k in seg[1])
            dx, dy = b[0] - a[0], b[1] - a[1]
            x, y = a
            u, v, w = circle[1]
            qa = dx * dx + dy * dy
            qb = 2 * x * dx + 2 * y * dy + u * dx + v * dy
            qc = x * x + y * y + u * x + v * y + w
            cross, touch = inc_roots_in_unit_interval(qa, qb, qc)
            inc_need(cross + touch >= marked, "missing marked line-circle intersection")
            out["segment_circle_crossings"] += cross - marked if cross else 0
            out["segment_circle_tangencies"] += touch - marked if touch else 0
    out["unmarked_pair_crossings"] = sum(out[k] for k in ("segment_segment_crossings", "segment_circle_crossings", "circle_circle_crossings"))
    out["unmarked_pair_tangencies"] = out["segment_circle_tangencies"] + out["circle_circle_tangencies"]
    return out


def inc_perm_list(obj, n):
    inc_keys(obj, ("order", "permutations"))
    inc_int(obj["order"], 1)
    inc_need(type(obj["permutations"]) is list, "permutations must be a list")
    found = []
    for p in obj["permutations"]:
        inc_need(type(p) is list and len(p) == n and
                 all(type(i) is int for i in p) and set(p) == set(range(n)),
                 "not a point permutation")
        found.append(tuple(p))
    inc_need(len(set(found)) == len(found) == obj["order"],
             "duplicate permutations or incorrect group order")
    inc_need(found == sorted(found), "permutation list must be lexicographically sorted")
    return found


def inc_all_automorphisms(n, blocks):
    """Exact backtracking using restricted-block multisets at every depth."""
    inc_need(n <= 12, "automorphism enumeration supports at most 12 points")
    family = [frozenset(b) for b in blocks]
    signatures = [tuple(sorted(len(b) for b in family if i in b)) for i in range(n)]
    mapping = {}
    used = set()
    result = []

    def inc_recurse():
        if len(mapping) == n:
            result.append(tuple(mapping[i] for i in range(n)))
            return
        # This ordering changes only the search, not the accepted permutations.
        i = min((j for j in range(n) if j not in mapping),
                key=lambda j: (sum(signatures[j] == signatures[k] for k in range(n)
                                   if k not in used), j))
        for image in range(n):
            if image in used or signatures[i] != signatures[image]:
                continue
            mapping[i] = image
            used.add(image)
            left = inc_Counter((len(b), tuple(sorted(mapping[p] for p in b if p in mapping)))
                               for b in family)
            right = inc_Counter((len(b), tuple(sorted(p for p in b if p in used)))
                                for b in family)
            if left == right:
                inc_recurse()
            used.remove(image)
            del mapping[i]

    inc_recurse()
    return sorted(result)


def inc_finite_model(model, points, blocks):
    inc_keys(model, ("geometry", "modulus", "point_coordinates"))
    p = inc_int(model["modulus"], 2)
    inc_need(p <= 31 and all(p % d for d in range(2, p) if d * d <= p),
             "finite-model modulus must be a prime at most 31")
    geom = model["geometry"]
    inc_need(geom in ("affine_plane", "projective_plane"), "unknown finite model")
    dimension = 2 if geom == "affine_plane" else 3
    coords = model["point_coordinates"]
    inc_need(type(coords) is list and len(coords) == len(points), "finite point count mismatch")
    vectors = []
    for v in coords:
        inc_need(type(v) is list and len(v) == dimension and
                 all(type(a) is int and 0 <= a < p for a in v),
                 "invalid finite-field coordinate")
        vectors.append(tuple(v))
    inc_need(len(set(vectors)) == len(vectors), "duplicate finite-field points")
    if geom == "affine_plane":
        expected_points = set(inc_product(range(p), repeat=2))
        normals = [(0, 1)] + [(1, a) for a in range(p)]
        expected_blocks = {frozenset(i for i, v in enumerate(vectors)
                                    if sum(a * b for a, b in zip(normal, v)) % p == c)
                           for normal in normals for c in range(p)}
    else:
        def inc_normalized(v):
            return any(v) and next(a for a in v if a) == 1
        expected_points = {v for v in inc_product(range(p), repeat=3) if inc_normalized(v)}
        expected_blocks = {frozenset(i for i, v in enumerate(vectors)
                                    if sum(a * b for a, b in zip(normal, v)) % p == 0)
                           for normal in expected_points}
    inc_need(set(vectors) == expected_points, "finite-model point list is incomplete")
    inc_need(set(map(frozenset, blocks)) == expected_blocks, "finite-model lines do not match")


def inc_sg(cert, points, block_names, blocks):
    inc_keys(cert, ("pair_cover", "noncollinear"))
    pindex = {p: i for i, p in enumerate(points)}
    bindex = {b: i for i, b in enumerate(block_names)}
    inc_need(type(cert["pair_cover"]) is list, "SG pair cover must be a list")
    covered = set()
    for entry in cert["pair_cover"]:
        inc_need(type(entry) is list and len(entry) == 3, "invalid SG cover entry")
        a, b, line = entry
        inc_need(type(a) is str and type(b) is str and type(line) is str and
                 a in pindex and b in pindex and line in bindex, "unknown SG identifier")
        i, j = pindex[a], pindex[b]
        inc_need(i < j and (i, j) not in covered, "duplicate or unordered SG pair")
        block = blocks[bindex[line]]
        inc_need(i in block and j in block and len(block) >= 3,
                 "SG pair lacks a third collinear point")
        covered.add((i, j))
    inc_need(covered == set(inc_combinations(range(len(points)), 2)), "SG cover is incomplete")
    witness = cert["noncollinear"]
    inc_keys(witness, ("block", "on", "off"))
    inc_need(type(witness["block"]) is str and witness["block"] in bindex,
             "unknown SG noncollinearity block")
    on = witness["on"]
    off = witness["off"]
    inc_need(type(on) is list and len(on) == 2 and all(type(a) is str for a in on)
             and on[0] != on[1] and all(a in pindex for a in on)
             and type(off) is str and off in pindex, "invalid noncollinearity witness")
    block = blocks[bindex[witness["block"]]]
    inc_need(all(pindex[a] in block for a in on) and pindex[off] not in block,
             "noncollinearity is not forced by exact supporting-line incidence")
    return {"method": "sylvester_gallai", "pair_count": len(covered),
            "straight_realizable": False}


def inc_pseudoline(cert, points, blocks):
    inc_keys(cert, ("point_count", "edge_count", "euler_characteristic", "simple_edge_bound"))
    for key in cert:
        inc_int(cert[key], 0)
    n = len(points)
    inc_need(n >= 3 and all(len(b) >= 3 for b in blocks),
             "pseudoline subdivision needs at least three points per line")
    inc_need(all(len(a & b) == 1 for a, b in inc_combinations(blocks, 2)),
             "each two projective pseudolines must meet at exactly one declared point")
    inc_need(all(sum(i in b for b in blocks) >= 2 for i in range(n)),
             "every declared point must be an intersection")
    edges = sum(map(len, blocks))
    inc_need(cert == {"point_count": n, "edge_count": edges,
                      "euler_characteristic": 1, "simple_edge_bound": 3 * n - 3},
             "incorrect projective-plane Euler arithmetic")
    inc_need(edges > 3 * n - 3, "projective-plane edge bound is not violated")
    return {"method": "projective_pseudoline_simple_graph_euler", "vertices": n,
            "edges": edges, "upper_edge_bound": 3 * n - 3, "realizable": False}


def inc_det(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def inc_distance2(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def inc_local_relations(coords, primitives, blocks):
    """Necessary topological invariants, not a complete isotopy decision."""
    endpoint_flags = set()
    intersection_flags = set()
    for j, primitive in enumerate(primitives):
        if primitive[0] == "segment":
            for i in primitive[1]:
                endpoint_flags.add((j, i))
    for a, b in inc_combinations(range(len(primitives)), 2):
        pa, pb = primitives[a], primitives[b]
        if pa[0] == "segment" and pb[0] == "segment":
            continue
        for i in blocks[a] & blocks[b]:
            x, y = coords[i]
            if pa[0] == "circle" and pb[0] == "circle":
                u1, v1, _ = pa[1]
                u2, v2, _ = pb[1]
                derivative = (2 * x + u1) * (2 * y + v2) - (2 * y + v1) * (2 * x + u2)
            else:
                seg = pa if pa[0] == "segment" else pb
                circ = pb if pa[0] == "segment" else pa
                if i in seg[1]:
                    continue
                s, t = (coords[k] for k in seg[1])
                dx, dy = t[0] - s[0], t[1] - s[1]
                u, v, _ = circ[1]
                derivative = (2 * x + u) * dx + (2 * y + v) * dy
            intersection_flags.add((min(a, b), max(a, b), i,
                                    "touch" if derivative == 0 else "cross"))
    return endpoint_flags, intersection_flags


def inc_realization(realization, points, block_names, blocks, automorphisms, has_sg):
    inc_keys(realization, ("id", "decoder", "points", "primitives", "curved_count",
                           "noncollinear", "symmetry", "intersection_counts"), ("curve_minimum", "quadratic_field"))
    inc_name(realization["id"])
    inc_need(realization["decoder"] == "marked_point_on_support", "unsupported incidence decoder")
    inc_keys(realization["points"], points)
    quadratic_field = realization.get("quadratic_field")
    if quadratic_field is not None:
        inc_need(type(quadratic_field) is int and 2 <= quadratic_field <= 31 and
                 inc_isqrt(quadratic_field) ** 2 != quadratic_field, "invalid real quadratic field")
    coords = []
    for name in points:
        xy = realization["points"][name]
        inc_need(type(xy) is list and len(xy) == 2, "coordinate must be a rational pair")
        coords.append(tuple(inc_coordinate(value, quadratic_field) for value in xy))
    inc_need(len(set(coords)) == len(coords), "geometric points must be distinct")
    pindex = {p: i for i, p in enumerate(points)}
    noncollinear = realization["noncollinear"]
    inc_need(type(noncollinear) is list and len(noncollinear) == 3 and
             all(type(p) is str and p in pindex for p in noncollinear),
             "invalid geometric noncollinearity triple")
    inc_need(inc_det(*(coords[pindex[p]] for p in noncollinear)) != 0,
             "geometric witness is collinear")
    inc_keys(realization["primitives"], block_names)
    primitive_data = []
    for name, members in zip(block_names, blocks):
        p = realization["primitives"][name]
        inc_need(type(p) is dict and p.get("kind") in ("segment", "circle"),
                 "unsupported primitive kind")
        if p["kind"] == "segment":
            inc_keys(p, ("kind", "endpoints"))
            endpoints = p["endpoints"]
            inc_need(type(endpoints) is list and len(endpoints) == 2 and
                     all(type(a) is str and a in pindex for a in endpoints)
                     and endpoints[0] != endpoints[1], "invalid segment endpoints")
            ends = tuple(pindex[a] for a in endpoints)
            inc_need(set(ends) <= members, "segment endpoints must be incident marked points")
            a, b = (coords[i] for i in ends)
            length2 = inc_distance2(a, b)
            for i, point in enumerate(coords):
                on_support = inc_det(a, b, point) == 0
                inc_need(on_support == (i in members), "false or missing supporting-line incidence")
                if i in members:
                    tnum = sum((point[k] - a[k]) * (b[k] - a[k]) for k in range(2))
                    inc_need(0 <= tnum <= length2, "segment fails to span an incident point")
            primitive_data.append(("segment", ends))
        else:
            inc_keys(p, ("kind", "equation"))
            eq = p["equation"]
            inc_need(type(eq) is list and len(eq) == 3, "circle needs three normalized coefficients")
            u, v, w = map(inc_rat, eq)
            inc_need(u * u + v * v - 4 * w > 0, "circle radius must be positive")
            inc_need(len(members) >= 3 and any(inc_det(*(coords[i] for i in triple)) != 0
                                             for triple in inc_combinations(sorted(members), 3)),
                     "circle must have three noncollinear incident points")
            for i, (x, y) in enumerate(coords):
                inc_need((x * x + y * y + u * x + v * y + w == 0) == (i in members),
                         "false or missing circle incidence")
            primitive_data.append(("circle", (u, v, w)))
    intersection_counts = inc_intersections(coords, primitive_data, blocks)
    inc_keys(realization["intersection_counts"], intersection_counts)
    inc_need(all(type(v) is int and v >= 0 for v in realization["intersection_counts"].values())
             and realization["intersection_counts"] == intersection_counts,
             "incorrect unmarked primitive-pair intersection counts")
    curved = sum(p[0] == "circle" for p in primitive_data)
    inc_need(type(realization["curved_count"]) is int and realization["curved_count"] == curved,
             "incorrect curved primitive count")
    family_index = {b: i for i, b in enumerate(blocks)}
    kinds = [p[0] for p in primitive_data]
    distances = [[inc_distance2(a, b) for b in coords] for a in coords]
    endpoints, local = inc_local_relations(coords, primitive_data, blocks)
    colored, metric, topology_upper = [], [], []
    for perm in automorphisms:
        line_perm = [family_index[frozenset(perm[i] for i in block)] for block in blocks]
        if any(kinds[j] != kinds[line_perm[j]] for j in range(len(blocks))):
            continue
        colored.append(perm)
        endpoint_image = {(line_perm[j], perm[i]) for j, i in endpoints}
        local_image = {(min(line_perm[a], line_perm[b]), max(line_perm[a], line_perm[b]),
                        perm[i], kind) for a, b, i, kind in local}
        if endpoint_image == endpoints and local_image == local:
            topology_upper.append(perm)
        if endpoint_image == endpoints and all(distances[i][j] == distances[perm[i]][perm[j]]
                                               for i in range(len(points)) for j in range(i)):
            metric.append(perm)
    symmetry = realization["symmetry"]
    inc_keys(symmetry, ("primitive_colored", "euclidean"), ("topological",))
    inc_need(inc_perm_list(symmetry["primitive_colored"], len(points)) == colored,
             "incorrect primitive-colored combinatorial subgroup")
    inc_need(inc_perm_list(symmetry["euclidean"], len(points)) == metric,
             "incorrect Euclidean visual automorphism subgroup")
    topology_result = {"status": "not_certified", "lower_bound": len(metric),
                       "upper_bound": len(topology_upper)}
    if "topological" in symmetry:
        top = symmetry["topological"]
        inc_keys(top, ("order", "permutations", "proof"))
        inc_need(top["proof"] == "local_invariants_equal_isometries", "unknown topological-group proof")
        inc_need(topology_upper == metric, "topological bounds do not coincide")
        inc_need(inc_perm_list({"order": top["order"], "permutations": top["permutations"]},
                              len(points)) == metric, "incorrect topological visual group")
        topology_result = {"status": "exact", "order": len(metric)}
    minimum_result = None
    if "curve_minimum" in realization:
        minimum = realization["curve_minimum"]
        inc_keys(minimum, ("method", "value"))
        inc_int(minimum["value"], 0)
        if minimum["method"] == "sg_plus_upper":
            inc_need(has_sg and minimum["value"] == curved == 1,
                     "SG lower bound and curved upper bound do not meet at one")
        else:
            inc_need(minimum["method"] == "nonnegative_plus_upper" and minimum["value"] == curved == 0,
                     "invalid zero-curvature optimum proof")
        minimum_result = minimum["value"]
    return {"id": realization["id"], "curved_count": curved,
            "curve_minimum": minimum_result, "exact_incidence": True,
            "coordinate_field": "Q" if quadratic_field is None else "Q(sqrt(" + str(quadratic_field) + "))",
            "intersection_counts": intersection_counts,
            "primitive_colored_order": len(colored), "euclidean_order": len(metric),
            "topological": topology_result}


def verify_incidence(c):
    """Validate a q63.incidence.v1 certificate; return only recomputed facts."""
    inc_keys(c, ("schema", "kind", "id", "points", "blocks", "automorphisms", "realizations"),
             ("finite_model", "sg_obstruction", "pseudoline_obstruction"))
    inc_need(c["schema"] == "q63.incidence.v1" and c["kind"] == "incidence", "wrong schema or kind")
    inc_name(c["id"])
    points = c["points"]
    inc_need(type(points) is list and 3 <= len(points) <= 12, "point count must lie between 3 and 12")
    for point in points:
        inc_name(point)
    inc_need(len(set(points)) == len(points), "duplicate point identifier")
    index = {p: i for i, p in enumerate(points)}
    inc_need(type(c["blocks"]) is list and len(c["blocks"]) >= 2, "at least two blocks required")
    block_names, blocks = [], []
    seen_pairs = set()
    for block in c["blocks"]:
        inc_keys(block, ("id", "points"))
        name = inc_name(block["id"])
        inc_need(name not in block_names, "duplicate block identifier")
        members = block["points"]
        inc_need(type(members) is list and len(members) >= 2 and
                 all(type(p) is str and p in index for p in members) and
                 len(set(members)) == len(members), "invalid block point list")
        b = frozenset(index[p] for p in members)
        pairs = set(inc_combinations(sorted(b), 2))
        inc_need(not (pairs & seen_pairs), "two blocks cannot contain the same point pair")
        seen_pairs |= pairs
        block_names.append(name)
        blocks.append(b)
    if "finite_model" in c:
        inc_finite_model(c["finite_model"], points, blocks)
    automorphisms = inc_all_automorphisms(len(points), blocks)
    inc_need(inc_perm_list(c["automorphisms"], len(points)) == automorphisms,
             "claimed automorphism group is not exhaustive and exact")
    sg = inc_sg(c["sg_obstruction"], points, block_names, blocks) if "sg_obstruction" in c else None
    pseudoline = inc_pseudoline(c["pseudoline_obstruction"], points, blocks) if "pseudoline_obstruction" in c else None
    inc_need(type(c["realizations"]) is list, "realizations must be a list")
    ids, realizations = set(), []
    for r in c["realizations"]:
        result = inc_realization(r, points, block_names, blocks, automorphisms, sg is not None)
        inc_need(result["id"] not in ids, "duplicate realization identifier")
        ids.add(result["id"])
        realizations.append(result)
    inc_need(sg is not None or pseudoline is not None or realizations,
             "certificate makes no checked mathematical claim")
    return {"id": c["id"], "point_count": len(points), "block_count": len(blocks),
            "automorphism_order": len(automorphisms), "sg_obstruction": sg,
            "pseudoline_obstruction": pseudoline, "realizations": realizations}


"""Exact finite graph certificates; safe to concatenate into an isolated checker.

Every mathematical decision uses integers, finite permutations, or Fraction.
No graph-name lookup participates in verification.  All helpers are prefixed.
"""
import collections as graph_collections
import functools as graph_functools
import itertools as graph_itertools
import re as graph_re
from fractions import Fraction as GraphFraction


def graph_require(condition, message):
    if not condition:
        raise ValueError("graph certificate: " + message)


def graph_json_equal(actual, expected):
    """JSON equality that never identifies bool, int and float values."""
    if type(actual) is not type(expected):
        return False
    if type(expected) is list:
        return len(actual) == len(expected) and all(graph_json_equal(a, b) for a, b in zip(actual, expected))
    if type(expected) is dict:
        return (actual.keys() == expected.keys()
                and all(graph_json_equal(actual[key], expected[key]) for key in expected))
    return actual == expected


def graph_adjacency(n, edges):
    adjacency = [[] for _ in range(n)]
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    return [sorted(row) for row in adjacency]


def graph_components(n, edges):
    adjacency = graph_adjacency(n, edges)
    unseen = set(range(n))
    components = []
    while unseen:
        start = min(unseen)
        unseen.remove(start)
        reached = {start}
        todo = [start]
        while todo:
            for v in adjacency[todo.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    reached.add(v)
                    todo.append(v)
        components.append(reached)
    return components


def graph_validate(n, edges):
    graph_require(type(n) is int and 3 <= n <= 40, "vertex count must be an integer in [3,40]")
    graph_require(type(edges) is list and 1 <= len(edges) <= 100, "invalid edge list")
    for edge in edges:
        graph_require(type(edge) is list and len(edge) == 2, "edges must be pairs")
        u, v = edge
        graph_require(type(u) is int and type(v) is int and 0 <= u < v < n,
                      "edge endpoints must be distinct canonical vertex indices")
    graph_require(edges == sorted(edges) and len({tuple(e) for e in edges}) == len(edges),
                  "edge list must be sorted and simple")
    graph_require(len(graph_components(n, edges)) == 1, "graph must be connected")


def graph_face_walks(rotation):
    """Cycles of (u,v) -> (v,next_v(u)); rotations have already been validated."""
    successor = {}
    for u, neighbors in enumerate(rotation):
        for i, v in enumerate(neighbors):
            successor[v, u] = (u, neighbors[(i + 1) % len(neighbors)])
    unseen = set(successor)
    faces = []
    while unseen:
        dart = min(unseen)
        face = []
        while dart in unseen:
            unseen.remove(dart)
            face.append(dart)
            dart = successor[dart]
        graph_require(dart == face[0], "face permutation did not close")
        faces.append(face)
    return faces


def graph_rotation_characteristic(n, edges, rotation):
    graph_require(type(rotation) is list and len(rotation) == n, "rotation has wrong vertex count")
    adjacency = graph_adjacency(n, edges)
    for neighbors, expected in zip(rotation, adjacency):
        graph_require(type(neighbors) is list and all(type(v) is int for v in neighbors),
                      "rotation rows must be lists of integer vertices")
        graph_require(sorted(neighbors) == expected, "rotation row is not the full neighbor set")
    graph_require(len(graph_components(n, edges)) == 1, "cellular rotation must be connected")
    return n - len(edges) + len(graph_face_walks(rotation))


def graph_girth(n, edges):
    adjacency = graph_adjacency(n, edges)
    girth = n + 1
    for start in range(n):
        distance = [-1] * n
        parent = [-1] * n
        distance[start] = 0
        todo = graph_collections.deque([start])
        while todo:
            u = todo.popleft()
            for v in adjacency[u]:
                if distance[v] < 0:
                    distance[v] = distance[u] + 1
                    parent[v] = u
                    todo.append(v)
                elif parent[u] != v:
                    girth = min(girth, distance[u] + distance[v] + 1)
    return None if girth == n + 1 else girth


def graph_girth_lower_bound(n, edges):
    girth = graph_girth(n, edges)
    if girth is None:
        return 0
    numerator = len(edges) * (girth - 2) - girth * (n - 2)
    return max(0, -((-numerator) // (girth - 2)))


def graph_genus_lower_bound(n, edges):
    girth = graph_girth(n, edges)
    if girth is None:
        return 0
    numerator = len(edges) * (girth - 2) - girth * (n - 2)
    return max(0, -((-numerator) // (2 * girth)))


@graph_functools.lru_cache(maxsize=32)
def graph_automorphisms_cached(n, edges, colors):
    adjacency = [set(row) for row in graph_adjacency(n, edges)]
    distances = []
    for start in range(n):
        ds = [-1] * n
        ds[start] = 0
        todo = graph_collections.deque([start])
        while todo:
            u = todo.popleft()
            for v in adjacency[u]:
                if ds[v] < 0:
                    ds[v] = ds[u] + 1
                    todo.append(v)
        distances.append(ds)
    signatures = [(colors[u], len(adjacency[u]), tuple(sorted(distances[u]))) for u in range(n)]
    candidate_base = [[v for v in range(n) if signatures[u] == signatures[v]] for u in range(n)]
    mapping = [-1] * n
    used = set()
    result = []

    def visit():
        if len(used) == n:
            result.append(tuple(mapping))
            return
        assigned = [u for u in range(n) if mapping[u] >= 0]
        selected = None
        candidates = None
        for u in range(n):
            if mapping[u] >= 0:
                continue
            options = [v for v in candidate_base[u] if v not in used
                       and all(distances[u][a] == distances[v][mapping[a]] for a in assigned)]
            if not options:
                return
            if candidates is None or len(options) < len(candidates):
                selected, candidates = u, options
                if len(options) == 1:
                    break
        for v in candidates:
            mapping[selected] = v
            used.add(v)
            visit()
            used.remove(v)
            mapping[selected] = -1

    visit()
    return tuple(sorted(result))


def graph_automorphisms(n, edges, colors=None):
    if colors is None:
        colors = [0] * n
    graph_require(len(colors) == n, "color list has wrong length")
    return [list(p) for p in graph_automorphisms_cached(n, tuple(map(tuple, edges)), tuple(colors))]


def graph_cyclic_equal(a, b):
    if len(a) != len(b):
        return False
    return not a or any(a == b[i:] + b[:i] for i in range(len(b)))


def graph_preserves_rotation(permutation, rotation):
    forward = True
    backward = True
    for u, neighbors in enumerate(rotation):
        images = [permutation[v] for v in neighbors]
        target = rotation[permutation[u]]
        forward = forward and graph_cyclic_equal(images, target)
        backward = backward and graph_cyclic_equal(images, list(reversed(target)))
    return forward or backward


def graph_planarization(n, edges, planar):
    crossings = planar["crossings"]
    orders = planar["edge_crossing_orders"]
    graph_require(type(crossings) is list and len(crossings) <= 16, "invalid crossing list")
    graph_require(type(planar["claimed_crossings"]) is int
                  and planar["claimed_crossings"] == len(crossings), "crossing count mismatch")
    graph_require(type(orders) is list and len(orders) == len(edges), "crossing orders have wrong length")
    expected = [set() for _ in edges]
    seen_pairs = set()
    for i, pair in enumerate(crossings):
        graph_require(type(pair) is list and len(pair) == 2
                      and all(type(e) is int for e in pair), "invalid crossing edge pair")
        a, b = pair
        graph_require(0 <= a < b < len(edges), "crossing edge indices must be canonical")
        graph_require(not (set(edges[a]) & set(edges[b])), "crossing edges must be independent")
        graph_require(tuple(pair) not in seen_pairs, "an edge pair may cross only once")
        seen_pairs.add(tuple(pair))
        expected[a].add(i)
        expected[b].add(i)
    paths = []
    planar_edges = []
    strand_pairs = [[] for _ in crossings]
    for i, ((u, v), order) in enumerate(zip(edges, orders)):
        graph_require(type(order) is list and all(type(k) is int for k in order), "invalid crossing order")
        graph_require(len(order) == len(set(order)) and set(order) == expected[i],
                      "crossing order does not match declared incident crossings")
        path = [u] + [n + k for k in order] + [v]
        paths.append(path)
        for a, b in zip(path, path[1:]):
            planar_edges.append(sorted([a, b]))
        for j, k in enumerate(order, start=1):
            strand_pairs[k].append([path[j - 1], path[j + 1]])
    graph_require(len(set(map(tuple, planar_edges))) == len(planar_edges),
                  "planarization would have duplicate segments")
    planar_edges.sort()
    rotation = planar["rotation"]
    graph_require(graph_rotation_characteristic(n + len(crossings), planar_edges, rotation) == 2,
                  "planarization rotation is not cellular on the sphere")
    outer_face = planar.get("outer_face")
    graph_require(type(outer_face) is list and all(type(u) is int for u in outer_face)
                  and any(graph_cyclic_equal(outer_face, [u for u, v in face])
                          for face in graph_face_walks(rotation)),
                  "plane witness must designate one face as the outer face")
    for i, pairs in enumerate(strand_pairs):
        row = rotation[n + i]
        graph_require(len(row) == 4 and len(pairs) == 2, "crossing vertex must have valence four")
        for a, b in pairs:
            graph_require((row.index(a) - row.index(b)) % 4 == 2,
                          "strands do not alternate at a declared crossing")
    return planar_edges, paths


def graph_rational(value):
    graph_require(type(value) is str and graph_re.fullmatch(r"-?\d+(?:/[1-9]\d*)?", value) is not None,
                  "coordinates must be rational strings")
    result = GraphFraction(value)
    graph_require(str(result) == value, "rational coordinate is not in reduced canonical form")
    return result


def graph_orientation(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def graph_point_on_segment(p, a, b):
    return (graph_orientation(a, b, p) == 0
            and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
            and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))


def graph_segments_intersect(a, b, c, d):
    x, y = graph_orientation(a, b, c), graph_orientation(a, b, d)
    z, w = graph_orientation(c, d, a), graph_orientation(c, d, b)
    if x * y < 0 and z * w < 0:
        return True
    return ((x == 0 and graph_point_on_segment(c, a, b))
            or (y == 0 and graph_point_on_segment(d, a, b))
            or (z == 0 and graph_point_on_segment(a, c, d))
            or (w == 0 and graph_point_on_segment(b, c, d)))


def graph_polar_compare(a, b):
    ha = int(a[1] < 0 or (a[1] == 0 and a[0] < 0))
    hb = int(b[1] < 0 or (b[1] == 0 and b[0] < 0))
    if ha != hb:
        return -1 if ha < hb else 1
    cross = a[0] * b[1] - a[1] * b[0]
    return -1 if cross > 0 else (1 if cross < 0 else 0)


def graph_check_positions(edges, rotation, encoded_positions, outer_face=None):
    graph_require(type(encoded_positions) is list and len(encoded_positions) == len(rotation),
                  "coordinate count differs from planarization vertex count")
    graph_require(all(type(p) is list and len(p) == 2 for p in encoded_positions), "invalid coordinate pair")
    positions = [tuple(map(graph_rational, p)) for p in encoded_positions]
    graph_require(len(set(positions)) == len(positions), "distinct vertices have equal coordinates")
    for a, b in edges:
        for v in range(len(positions)):
            if v not in (a, b):
                graph_require(not graph_point_on_segment(positions[v], positions[a], positions[b]),
                              "segment passes through a nonincident vertex")
    for i, (a, b) in enumerate(edges):
        for c, d in edges[i + 1:]:
            if not ({a, b} & {c, d}):
                graph_require(not graph_segments_intersect(positions[a], positions[b], positions[c], positions[d]),
                              "undeclared segment intersection")
    geometric_rotation = []
    for u, neighbors in enumerate(rotation):
        vectors = {v: (positions[v][0] - positions[u][0], positions[v][1] - positions[u][1]) for v in neighbors}
        ordered = sorted(neighbors, key=graph_functools.cmp_to_key(lambda a, b: graph_polar_compare(vectors[a], vectors[b])))
        geometric_rotation.append(ordered)
    forward = all(graph_cyclic_equal(a, b) for a, b in zip(rotation, geometric_rotation))
    backward = all(graph_cyclic_equal(a, list(reversed(b))) for a, b in zip(rotation, geometric_rotation))
    graph_require(forward or backward, "coordinates do not realize the certified global rotation")
    if outer_face is not None:
        sign = 1 if forward else -1
        geometric_outer_faces = []
        for face in graph_face_walks(rotation):
            area = sum(positions[u][0] * positions[v][1] - positions[v][0] * positions[u][1]
                       for u, v in face)
            if sign * area > 0:
                geometric_outer_faces.append([u for u, v in face])
        graph_require(len(geometric_outer_faces) == 1
                      and graph_cyclic_equal(outer_face, geometric_outer_faces[0]),
                      "declared outer face is not the unbounded geometric face")
    return positions


def graph_rotation_candidates(n, edges, genus=0, audit=None, required_face_length=None):
    """Enumerate every oriented cyclic rotation, modulo simultaneous reversal.

    At the first vertex of degree >=3, second < last chooses exactly one
    representative of each reversal pair.  Other local orders are exhaustive.
    """
    adjacency = graph_adjacency(n, edges)
    graph_require(all(adjacency), "rotation enumeration requires no isolated vertices")
    choices = []
    fixed_reflection = False
    for neighbors in adjacency:
        rows = [[neighbors[0]] + list(p) for p in graph_itertools.permutations(neighbors[1:])]
        if len(neighbors) >= 3 and not fixed_reflection:
            rows = [row for row in rows if row[1] < row[-1]]
            fixed_reflection = True
        choices.append(rows)
    darts = [(u, v) for u, neighbors in enumerate(adjacency) for v in neighbors]
    dart_id = {dart: i for i, dart in enumerate(darts)}
    changes = []
    for u, rows in enumerate(choices):
        changes.append([[(dart_id[v, u], dart_id[u, row[(j + 1) % len(row)]])
                         for j, v in enumerate(row)] for row in rows])
    successor = [0] * len(darts)
    target_faces = 2 - 2 * genus - n + len(edges)
    if target_faces < 1:
        return
    for indices in graph_itertools.product(*(range(len(rows)) for rows in choices)):
        if audit is not None:
            audit["rotation_assignments"] += 1
        for u, choice in enumerate(indices):
            for a, b in changes[u][choice]:
                successor[a] = b
        seen = [False] * len(darts)
        face_count = 0
        possible = True
        for dart in range(len(darts)):
            if seen[dart]:
                continue
            face_count += 1
            if face_count > target_faces:
                possible = False
                break
            at = dart
            length = 0
            while not seen[at]:
                seen[at] = True
                length += 1
                at = successor[at]
                if required_face_length is not None and length > required_face_length:
                    possible = False
                    break
            if not possible or (required_face_length is not None and length != required_face_length):
                possible = False
                break
        if possible and face_count == target_faces:
            yield [list(choices[u][choice]) for u, choice in enumerate(indices)]


def graph_edge_orbits(n, edges, k, automorphisms):
    edge_id = {tuple(e): i for i, e in enumerate(edges)}
    maps = [[edge_id[tuple(sorted((p[u], p[v])))] for u, v in edges] for p in automorphisms]
    pending = set(graph_itertools.combinations(range(len(edges)), k))
    while pending:
        representative = min(pending)
        orbit = {tuple(sorted(em[i] for i in representative)) for em in maps}
        graph_require(orbit <= pending, "edge-deletion orbit partition is inconsistent")
        pending.difference_update(orbit)
        yield representative, len(orbit)


def graph_one_crossing_insertions(rotation, missing_edge, crossed_edge, audit=None):
    """All planar placements of one new edge crossing the specified edge once."""
    u, v = missing_edge
    a, b = crossed_edge
    if {u, v} & {a, b} or b not in rotation[a]:
        return
    faces = graph_face_walks(rotation)
    face_id = {dart: i for i, face in enumerate(faces) for dart in face}
    for left, right in ((u, v), (v, u)):
        left_slots = [i for i, previous in enumerate(rotation[left]) if face_id[previous, left] == face_id[a, b]]
        right_slots = [i for i, previous in enumerate(rotation[right]) if face_id[previous, right] == face_id[b, a]]
        for li in left_slots:
            for ri in right_slots:
                if audit is not None:
                    audit["insertion_candidates"] += 1
                x = len(rotation)
                result = [list(row) for row in rotation] + [[a, left, b, right]]
                result[a][result[a].index(b)] = x
                result[b][result[b].index(a)] = x
                result[left].insert(li + 1, x)
                result[right].insert(ri + 1, x)
                edges_count = sum(map(len, result)) // 2
                if len(result) - edges_count + len(graph_face_walks(result)) == 2:
                    if audit is not None:
                        audit["planar_insertions"] += 1
                    yield result


def graph_reinsert_matching(rotation, edges, missing, audit=None):
    available = [i for i in range(len(edges)) if i not in missing]

    def visit(current, remaining, used, crossing_pairs):
        if not remaining:
            return current, crossing_pairs
        edge = remaining[0]
        for target in available:
            if target in used:
                continue
            for inserted in graph_one_crossing_insertions(current, edges[edge], edges[target], audit):
                result = visit(inserted, remaining[1:], used | {target}, crossing_pairs + [sorted([edge, target])])
                if result is not None:
                    return result
        return None

    return visit(rotation, list(missing), set(), [])


def graph_dense_component_obstruction(n, edges):
    """A disconnected candidate is safely rejected only by an explicit girth bound."""
    for vertices in graph_components(n, edges):
        relabel = {u: i for i, u in enumerate(sorted(vertices))}
        component_edges = [[relabel[u], relabel[v]] for u, v in edges if u in vertices]
        if len(vertices) >= 3 and graph_girth_lower_bound(len(vertices), component_edges) > 0:
            return True
    return False


def graph_matching_search(n, edges, k, automorphisms, prove_absence=False):
    audit = {"deleted_edges": k, "deletion_sets": 0, "deletion_orbits": 0,
             "disconnected_obstructions": 0, "rotation_assignments": 0,
             "planar_rotation_systems": 0, "insertion_candidates": 0,
             "planar_insertions": 0, "successful_reinsertions": 0}
    girth = graph_girth(n, edges)
    for removed, orbit_size in graph_edge_orbits(n, edges, k, automorphisms):
        audit["deletion_sets"] += orbit_size
        audit["deletion_orbits"] += 1
        remaining = [e for i, e in enumerate(edges) if i not in removed]
        if len(graph_components(n, remaining)) != 1:
            if graph_dense_component_obstruction(n, remaining):
                audit["disconnected_obstructions"] += 1
                continue
            graph_require(not prove_absence, "disconnected deletion base is outside this finite proof method")
            continue
        face_length = None
        if girth is not None and 2 * len(remaining) == girth * (2 - n + len(remaining)):
            face_length = girth
        for rotation in graph_rotation_candidates(n, remaining, audit=audit, required_face_length=face_length):
            audit["planar_rotation_systems"] += 1
            result = graph_reinsert_matching(rotation, edges, removed, audit)
            if result is not None:
                audit["successful_reinsertions"] += 1
                return result, audit
    return None, audit


@graph_functools.lru_cache(maxsize=8)
def graph_matching_absence_cached(n, immutable_edges, k):
    edges = [list(e) for e in immutable_edges]
    graph_require(graph_girth_lower_bound(n, edges) >= k,
                  "matching reduction requires a proved skewness lower bound")
    automorphisms = graph_automorphisms(n, edges)
    result, audit = graph_matching_search(n, edges, k, automorphisms, prove_absence=True)
    graph_require(result is None, "a drawing contradicts the claimed crossing lower bound")
    return tuple(sorted(audit.items()))


def graph_visual_symmetries(n, edges, planar, surface_rotation, automorphisms, positions=None):
    edge_id = {tuple(e): i for i, e in enumerate(edges)}
    crossings = planar["crossings"]
    crossing_id = {tuple(pair): i for i, pair in enumerate(crossings)}
    plane_group = []
    isometries = []
    surface_group = []
    for p in automorphisms:
        if graph_preserves_rotation(p, surface_rotation):
            surface_group.append(p)
        edge_map = [edge_id[tuple(sorted((p[u], p[v])))] for u, v in edges]
        image_crossings = [tuple(sorted((edge_map[a], edge_map[b]))) for a, b in crossings]
        if any(pair not in crossing_id for pair in image_crossings):
            continue
        extension = list(p) + [n + crossing_id[pair] for pair in image_crossings]
        route_preserved = True
        for i, (u, v) in enumerate(edges):
            mapped_order = [crossing_id[image_crossings[k]] for k in planar["edge_crossing_orders"][i]]
            if p[u] > p[v]:
                mapped_order.reverse()
            if mapped_order != planar["edge_crossing_orders"][edge_map[i]]:
                route_preserved = False
                break
        if not route_preserved or not graph_preserves_rotation(extension, planar["rotation"]):
            continue
        if "outer_face" in planar:
            image_face = [extension[u] for u in planar["outer_face"]]
            if not (graph_cyclic_equal(image_face, planar["outer_face"])
                    or graph_cyclic_equal(image_face, list(reversed(planar["outer_face"])))):
                continue
        plane_group.append(p)
        if positions is not None:
            preserved = True
            for u in range(len(positions)):
                for v in range(u):
                    d = sum((positions[u][j] - positions[v][j]) ** 2 for j in range(2))
                    image_d = sum((positions[extension[u]][j] - positions[extension[v]][j]) ** 2 for j in range(2))
                    if d != image_d:
                        preserved = False
                        break
                if not preserved:
                    break
            if preserved:
                isometries.append(p)
    return plane_group, surface_group, isometries


def verify_graph(c):
    graph_require(type(c) is dict and c.get("kind") == "graph", "wrong certificate kind")
    n, edges = c["n"], c["edges"]
    graph_validate(n, edges)
    planar_edges, paths = graph_planarization(n, edges, c["planar"])
    positions = None
    if "positions" in c["planar"]:
        graph_require("outer_face" in c["planar"], "geometric plane witness must declare its outer face")
        positions = graph_check_positions(planar_edges, c["planar"]["rotation"],
                                         c["planar"]["positions"], c["planar"]["outer_face"])
    surface = c["surface"]
    genus = surface["genus"]
    graph_require(type(genus) is int and genus >= 0, "genus must be a nonnegative integer")
    graph_require(graph_rotation_characteristic(n, edges, surface["rotation"]) == 2 - 2 * genus,
                  "surface rotation and claimed genus disagree")
    genus_lower = graph_genus_lower_bound(n, edges)
    graph_require(genus == genus_lower, "claimed minimum genus has no matching lower bound")
    lower = c["lower_bound"]
    girth = graph_girth(n, edges)
    base_lower = graph_girth_lower_bound(n, edges)
    graph_require(graph_json_equal(lower["girth"], girth), "claimed girth differs from exact shortest-cycle search")
    graph_require(type(lower["value"]) is int, "crossing lower bound must be integral")
    if lower["method"] == "girth-deletion":
        graph_require(lower["value"] == base_lower, "girth-deletion bound is wrong")
    elif lower["method"] == "exhaustive-matching-extension":
        k = lower["value"] - 1
        graph_require(1 <= k <= 3 and base_lower >= k, "unsupported or unjustified exhaustive bound")
        audit = dict(graph_matching_absence_cached(n, tuple(map(tuple, edges)), k))
        graph_require(graph_json_equal(lower["audit"], audit), "exhaustive enumeration audit differs")
    else:
        raise ValueError("graph certificate: unknown lower-bound proof method")
    graph_require(lower["value"] == c["planar"]["claimed_crossings"],
                  "crossing minimum requires equal certified lower and upper bounds")
    automorphisms = graph_automorphisms(n, edges)
    symmetry = c["symmetry"]
    graph_require(symmetry["ambient_group"] == "cellular-map homeomorphisms, allowing global orientation reversal; plane maps fix the outer face",
                  "unsupported visual symmetry ambient group")
    graph_require(graph_json_equal(symmetry["automorphisms"], automorphisms), "graph automorphism list is not complete and exact")
    plane_group, surface_group, isometries = graph_visual_symmetries(
        n, edges, c["planar"], surface["rotation"], automorphisms, positions)
    graph_require(graph_json_equal(symmetry["plane_automorphisms"], plane_group), "plane map symmetry list differs")
    graph_require(graph_json_equal(symmetry["surface_automorphisms"], surface_group), "surface map symmetry list differs")
    graph_require(graph_json_equal(symmetry["plane_euclidean_isometries"], isometries), "Euclidean plane symmetry list differs")
    typed_order = None
    typed_plane_order = None
    typed_surface_order = None
    if "vertex_colors" in c:
        colors = c["vertex_colors"]
        graph_require(type(colors) is list and len(colors) == n and all(type(x) is int for x in colors),
                      "vertex colors must be integral and total")
        typed = graph_automorphisms(n, edges, colors)
        graph_require(graph_json_equal(symmetry["color_preserving_automorphisms"], typed), "typed graph automorphism list differs")
        typed_order = len(typed)
        typed_set = set(map(tuple, typed))
        typed_plane = [p for p in plane_group if tuple(p) in typed_set]
        typed_surface = [p for p in surface_group if tuple(p) in typed_set]
        graph_require(graph_json_equal(symmetry["color_preserving_plane_automorphisms"], typed_plane),
                      "typed plane symmetry list differs")
        graph_require(graph_json_equal(symmetry["color_preserving_surface_automorphisms"], typed_surface),
                      "typed surface symmetry list differs")
        typed_plane_order = len(typed_plane)
        typed_surface_order = len(typed_surface)
    if "incidental_example" in c:
        example = c["incidental_example"]
        example_edges, _ = graph_planarization(n, edges, example)
        if "positions" in example:
            graph_check_positions(example_edges, example["rotation"], example["positions"], example.get("outer_face"))
        graph_require(example["claimed_crossings"] > lower["value"],
                      "eliminable crossing example must exceed the proved minimum")
    return {"id": c.get("id"), "crossing_number": lower["value"], "genus": genus,
            "girth": girth, "vertices": n, "edges": len(edges),
            "planarization_faces": len(graph_face_walks(c["planar"]["rotation"])),
            "surface_faces": len(graph_face_walks(surface["rotation"])),
            "automorphism_order": len(automorphisms), "typed_automorphism_order": typed_order,
            "typed_plane_map_symmetry_order": typed_plane_order,
            "typed_surface_map_symmetry_order": typed_surface_order,
            "plane_map_symmetry_order": len(plane_group), "surface_map_symmetry_order": len(surface_group),
            "plane_euclidean_symmetry_order": len(isometries),
            "verified_rational_drawing": positions is not None}


"""Verifier for finite protocol certificates; independent of producer algorithms."""
import itertools as pv_itertools
import json as pv_json
from fractions import Fraction as PVFraction


def pv_need(condition, message):
    if not condition:
        raise ValueError(message)


def pv_reader(answers, probes):
    size = len(answers)
    pv_need(size > 0 and all(len(p) == size for p in probes), 'reader domain/probe mismatch')
    memo = {}
    def solve(mask):
        if mask in memo:
            return memo[mask]
        indices = [i for i in range(size) if mask >> i & 1]
        if len({pv_token(answers[i]) for i in indices}) <= 1:
            memo[mask] = 0
            return 0
        best = None
        for p in probes:
            partitions = {}
            for i in indices:
                k = pv_token(p[i])
                partitions[k] = partitions.get(k, 0) | (1 << i)
            if len(partitions) <= 1:
                continue
            ds = [solve(m) for m in partitions.values()]
            if None not in ds:
                proposed = 1 + max(ds)
                best = proposed if best is None else min(best, proposed)
        memo[mask] = best
        return best
    return solve((1 << size) - 1)


def verify_protocol(cert):
    model, claimed = cert['model'], cert['result']
    states = model['states']
    pv_need(isinstance(states, list) and states, 'empty finite family')
    names = [s['id'] for s in states]
    pv_need(all(isinstance(x, str) for x in names) and len(set(names)) == len(names), 'invalid ids')
    n = len(names); idx = {x:i for i,x in enumerate(names)}
    cues = len(states[0]['cues'])
    for s in states:
        pv_need(isinstance(s['semantic'],str), 'invalid semantic id')
        pv_need(type(s['burden']) is int and s['burden'] >= 0, 'invalid feature count')
        pv_need(len(s['cues']) == cues and all(type(v) is bool for v in s['cues']), 'invalid cue vector')
    r = [[i == j for j in range(n)] for i in range(n)]
    edge_set = set()
    for e in model['moves']:
        pv_need(len(e) == 2 and all(x in idx for x in e), 'bad move')
        a,b = (idx[x] for x in e)
        pv_need(states[a]['semantic'] == states[b]['semantic'], 'unsound legal move')
        r[a][b] = True; edge_set.add(tuple(e))
    for k in range(n):
        for i in range(n):
            if r[i][k]:
                for j in range(n):
                    r[i][j] = r[i][j] or r[k][j]
    pv_need(set(claimed['states']) == set(names), 'state reports incomplete')
    for i,s in enumerate(states):
        a = claimed['states'][names[i]]
        mu = min(t['burden'] for t in states if t['semantic'] == s['semantic'])
        nu = min(states[j]['burden'] for j in range(n) if r[i][j])
        expected = {'fiber_minimum':mu,'sector_minimum':nu,'sector_gap':nu-mu,'removable_excess':s['burden']-nu}
        pv_need(all(type(a[k]) is int for k in expected),'count claims must be integers')
        pv_need({k:a[k] for k in expected} == expected, 'false count decomposition')
        path = a['path_to_minimum']
        pv_need(path and path[0] == names[i] and all(x in idx for x in path), 'bad witness path')
        pv_need(all((x,y) in edge_set for x,y in zip(path,path[1:])), 'illegal witness step')
        pv_need(states[idx[path[-1]]]['burden'] == nu, 'path misses sector minimum')
    sensitive=[]
    for e in model['edits']:
        pv_need(len(e)==2 and all(x in idx for x in e), 'bad edit')
        sensitive.append(states[idx[e[0]]]['semantic'] != states[idx[e[1]]]['semantic'])
    pv_need(all(type(x) is bool for x in claimed['edits']) and claimed['edits'] == sensitive, 'false semantic edit classification')
    pv_need(model['target'] in idx, 'bad target')
    target = states[idx[model['target']]]
    positive = [j for j,v in enumerate(target['cues']) if v]
    wrong = [s for s in states if pv_token(s['answer']) != pv_token(target['answer'])]
    sufficient = set()
    for bits in range(1 << len(positive)):
        choice = frozenset(positive[j] for j in range(len(positive)) if bits >> j & 1)
        if all(any(not s['cues'][j] for j in choice) for s in wrong):
            sufficient.add(choice)
    minimal = {c for c in sufficient if not any(d < c for d in sufficient)}
    pv_need(all(all(type(j) is int for j in v) for v in claimed['minimal_certificates']), 'certificate indices must be integers')
    actual = {frozenset(v) for v in claimed['minimal_certificates']}
    pv_need(len(actual)==len(claimed['minimal_certificates']) and actual==minimal, 'false minimal certificates')
    union = set().union(*minimal) if minimal else set()
    expected=[]
    for j in range(cues):
        expected.append('NotTrue' if not target['cues'][j] else
                        'Universal' if all(s['cues'][j] for s in states) else
                        'Discriminative' if j in union else 'Incidental')
    pv_need(expected == claimed['warrant'], 'false Q58 warrants')
    answers = [s['answer'] for s in states]
    scalar = model['scalar_probes']; spatial = model['spatial_probes']
    expected = {'scalar':pv_reader(answers,scalar), 'scalar_plus_spatial':pv_reader(answers,scalar+spatial)}
    pv_need(all(v is None or type(v) is int for v in claimed['reader'].values()) and claimed['reader']==expected, 'false optimal reader cost')
    return {'id':cert['id'],'states':n,'reader':expected,'warrant':claimed['warrant']}


def pv_group(perms):
    pv_need(isinstance(perms,list) and perms, 'empty symmetry list')
    group = {tuple(x) for x in perms}
    n = len(perms[0])
    pv_need(len(group)==len(perms) and tuple(range(n)) in group, 'group identity/duplicates')
    for a in group:
        pv_need(len(a)==n and all(type(v) is int for v in a) and set(a)==set(range(n)), 'invalid permutation')
        for b in group:
            pv_need(tuple(a[b[i]] for i in range(n)) in group, 'symmetries not closed')
    return group


def verify_pareto(cert):
    rows = cert['candidates']
    pv_need(rows and len({r['id'] for r in rows})==len(rows), 'invalid Pareto ids')
    data=[]
    for r in rows:
        pv_need(all(type(x) in (str,int) for x in r['costs']), 'Pareto costs must be exact rationals')
        costs=tuple(PVFraction(x) for x in r['costs'])
        pv_need(all(v>=0 for v in costs), 'negative cost')
        data.append((costs,set(r['laws']),pv_group(r['symmetries'])))
    pv_need(len({len(d[0]) for d in data})==1, 'cost dimension mismatch')
    pv_need(len({len(next(iter(d[2]))) for d in data})==1, 'symmetry action mismatch')
    frontier=[]
    for j,(costs,laws,group) in enumerate(data):
        dominated=False
        for k,(other,olaws,ogroup) in enumerate(data):
            if k != j and all(a<=b for a,b in zip(other,costs)) and laws<=olaws and group<=ogroup:
                if costs!=other or laws!=olaws or group!=ogroup:
                    dominated=True
        if not dominated:
            frontier.append(rows[j]['id'])
    pv_need(cert['frontier']==frontier, 'false Pareto frontier')
    return {'id':cert['id'],'frontier':frontier}


def verify_spatial_graph(cert):
    n=cert['n']; edges=cert['edges']; points=cert['points']
    pv_need(type(n) is int and n>=1 and len(points)==n,'bad spatial graph order')
    pv_need(all(len(p)==3 and all(type(x) is int for x in p) for p in points),'spatial coordinates must be exact integers')
    pv_need(points==[[i,i*i,i*i*i] for i in range(n)], 'spatial graph is not declared moment curve')
    normalized=set()
    for e in edges:
        pv_need(len(e)==2 and all(type(x) is int and 0<=x<n for x in e) and e[0]!=e[1], 'invalid spatial edge')
        normalized.add(tuple(sorted(e)))
    pv_need(len(normalized)==len(edges), 'duplicate spatial edge')
    # Vandermonde determinant is nonzero for every four distinct parameters.
    # For three points the (1,t,t²) minor is likewise nonzero.
    for selected in pv_itertools.combinations(range(n),4):
        det=1
        for a,b in pv_itertools.combinations(selected,2):det*=b-a
        pv_need(det!=0,'coplanar disjoint spatial segments')
    pv_need(type(cert['crossings']) is int and type(cert['ambient_dimension']) is int and cert['crossings']==0 and cert['ambient_dimension']==3,'false spatial burden')
    return {'id':cert['id'],'crossings':0,'ambient_dimension':3}


def verify_incidence_readers(incidence, readers, view_index=0):
    pv_need([c['id'] for c in readers]==['point_on_support','levi_marked_star_connectivity'], 'reader catalogue changed')
    labels=incidence['points'];blocks=incidence['blocks'];view=incidence['realizations'][view_index]
    xy={p:tuple(pv_q(x) for x in view['points'][p]) for p in labels}
    direct=[];stars=[];expected=[];case_ids=[]
    max_degree=max(len(b['points']) for b in blocks)
    for b in blocks:
        primitive=view['primitives'][b['id']]
        if primitive['kind']=='circle':
            coeff=[pv_q('1')]+list(map(pv_q,primitive['equation']))
        else:
            u,v=(xy[p] for p in primitive['endpoints'])
            coeff=[pv_q('0'),pv_qplus(u[1],pv_qminus(v[1])),pv_qplus(v[0],pv_qminus(u[0])),pv_qplus(pv_qtimes(u[0],v[1]),pv_qminus(pv_qtimes(v[0],u[1]))) ]
        endpoints=sorted(labels.index(p) for p in b['points'])
        for p in labels:
            x,y=xy[p]
            val=pv_qsum([pv_qtimes(coeff[0],pv_qsum([pv_qtimes(x,x),pv_qtimes(y,y)])),pv_qtimes(coeff[1],x),pv_qtimes(coeff[2],y),coeff[3]])
            answer=(val==pv_q('0'))
            pv_need(answer==(p in b['points']), 'reader incidence bridge false')
            direct.append([pv_qcode(x),pv_qcode(y)]+list(map(pv_qcode,coeff)))
            # Geometric star: apex=(0,2), endpoints=(i,0), highlighted p=(j,0).
            # The apex cannot be a selected point; incidence iff one endpoint equals j.
            j=labels.index(p)
            connected=any(j==i for i in endpoints)
            pv_need(connected==answer,'star connectivity bridge false')
            stars.append([j]+endpoints+[None]*(max_degree-len(endpoints)))
            expected.append(answer);case_ids.append(b['id']+':'+p)
    reports=[]
    for cert,rows in zip(readers,[direct,stars]):
        model=cert['model']
        wanted=[{'id':key,'semantic':key,'burden':0,'answer':value,'cues':[value]} for key,value in zip(case_ids,expected)]
        pv_need(pv_token(model['states'])==pv_token(wanted) and model['moves']==[] and model['edits']==[], 'reader states altered')
        pv_need(pv_token(model['scalar_probes'])==pv_token([list(c) for c in zip(*rows)]), 'reader scalar probes altered')
        pv_need(pv_token(model['spatial_probes'])==pv_token([expected]), 'reader spatial probes altered')
        pv_need(model['target']==case_ids[expected.index(True)], 'reader target changed')
        pv_need(cert['primitive']==cert['id'],'unknown spatial primitive')
        pv_need(cert['selector_contract']=='the chosen mark and chosen primitive/star are visibly highlighted; labels are opaque, not numeric probes','reader selector changed')
        reports.append(verify_protocol(cert))
    return reports


def pv_q(value):
    if isinstance(value,list):
        pv_need(len(value)==2, 'bad quadratic scalar')
        return (PVFraction(value[0]),PVFraction(value[1]))
    return (PVFraction(value),PVFraction(0))


def pv_qplus(x,y):return (x[0]+y[0],x[1]+y[1])


def pv_qminus(x):return (-x[0],-x[1])


def pv_qtimes(x,y):return (x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0])


def pv_qsum(values):
    a=b=PVFraction(0)
    for x,y in values:a+=x;b+=y
    return (a,b)


def pv_qcode(x):return str(x[0]) if x[1]==0 else [str(x[0]),str(x[1])]


def pv_token(value):
    return pv_json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)


from math import comb as fm_comb
from fractions import Fraction as FMQ


def fm_assert(condition,message):
    if not condition:raise ValueError('Fano motion: '+message)


def fm_layout(t):
    t=FMQ(t)
    y=4-4*t;circle=-(25*t*t-32*t+16)/(4-4*t)
    return {'points':{'A':['0','4'],'B':['-3','0'],'C':['3','0'],'D':['0','0'],
                      'E':[str(3*t),str(y)],'F':[str(-3*t),str(y)],'O':['0',str(y/(1+t))]},
            'circle':['0',str(circle),'0']}


def verify_fano_motion(cert, fano):
    fm_assert(all(type(cert[k]) is int for k in ['triangle_family_minimum_crossings','outside_apices_sector_minimum','start_crossings','end_crossings']), 'counts must be integers')
    fm_assert(type(cert['decomposition']) is list and all(type(v) is int for v in cert['decomposition']), 'decomposition counts must be integers')
    fm_assert(cert['kind']=='fano_motion' and cert['parameter_interval']==['2/5','1/2'],'wrong family interval')
    fm_assert(cert['start_parameter']=='1/2' and cert['end_parameter']=='2/5','wrong endpoints')
    expected={'t':[0,1],'one_minus_t':[1,-1],'one_plus_t':[1,1],
              'apex_outside':[16,-25],'center_inside':[16,-23,25]}
    fm_assert(set(cert['positive_polynomials'])==set(expected),'missing positivity facts')
    a,b=FMQ(2,5),FMQ(1,2)
    for key,c in expected.items():
        row=cert['positive_polynomials'][key];n=len(c)-1
        fm_assert(row['power_coefficients']==list(map(str,c)),'wrong family polynomial')
        fm_assert(all(type(v) is str and str(FMQ(v))==v for v in row['bernstein_coefficients']), 'noncanonical Bernstein rational')
        # Recover power coefficients in t from submitted Bernstein coefficients.
        beta=list(map(FMQ,row['bernstein_coefficients']))
        fm_assert(len(beta)==n+1 and all(v>0 for v in beta),'not a strict Bernstein positivity certificate')
        for t in [a+(b-a)*FMQ(j,n+1) for j in range(n+1)]:
            u=(t-a)/(b-a)
            from_power=sum(FMQ(c[i])*t**i for i in range(n+1))
            from_bernstein=sum(beta[k]*fm_comb(n,k)*u**k*(1-u)**(n-k) for k in range(n+1))
            fm_assert(from_power==from_bernstein,'Bernstein polynomial differs')
    for key,t in [('start','1/2'),('end','2/5'),('lower_witness','5/6')]:
        fm_assert(cert[key]==fm_layout(t),'wrong parameterized coordinates')
    fm_assert(cert['lower_witness_parameter']=='5/6','wrong lower witness parameter')
    by_id={v['id']:v for v in fano['realizations']}
    for key,name,count in [('start','six_segments_one_circle',5),('end','rational_incircle_three_crossings',3),
                           ('lower_witness','rational_apex_inside_two_crossings',2)]:
        r=by_id[name]
        fm_assert(r['points']==cert[key]['points'],'motion endpoint not linked to incidence certificate')
        circles=[v['equation'] for v in r['primitives'].values() if v['kind']=='circle']
        fm_assert(circles==[cert[key]['circle']],'motion circle not linked')
        fm_assert(r['intersection_counts']['unmarked_pair_crossings']==count,'motion endpoint crossing count differs')
    fm_assert(cert['triangle_family_minimum_crossings']==2 and cert['outside_apices_sector_minimum']==3,
              'wrong triangle-family lower bound')
    fm_assert(cert['start_crossings']==5 and cert['end_crossings']==3 and cert['decomposition']==[2,1,2],
              'wrong family/sector/excess decomposition')
    # The exact family lower-bound theorem is proved in PROOFS.md:
    # O lies in the open disk; at most one triangle vertex does; each outside
    # vertex supplies a distinct unmarked circle crossing on its segment to O.
    return {'triangle_family_minimum':2,'outside_sector_minimum':3,'start_count':5,'end_count':3,'decomposition':[2,1,2]}


import json as bv_json


def bv_need(condition,message):
    if not condition:raise ValueError('bundle: '+message)


def bv_equal(a,b):
    return bv_json.dumps(a,sort_keys=True,separators=(',',':'))==bv_json.dumps(b,sort_keys=True,separators=(',',':'))


def bv_levi(fano,graph,bridge):
    pmap=bridge['point_vertices'];bmap=bridge['block_vertices']
    n=len(fano['points'])
    bv_need(len(pmap)==n and len(bmap)==len(fano['blocks']), 'bridge arity')
    bv_need(all(type(x) is int for x in pmap+bmap) and sorted(pmap+bmap)==list(range(graph['n'])),'bridge not a typed vertex bijection')
    pindex={p:i for i,p in enumerate(fano['points'])}
    expected={tuple(sorted([pmap[pindex[p]],bmap[j]])) for j,b in enumerate(fano['blocks']) for p in b['points']}
    bv_need(expected==set(map(tuple,graph['edges'])),'Levi bridge changes incidence')
    colors=graph['vertex_colors']
    bv_need(all(colors[v]==0 for v in pmap) and all(colors[v]==1 for v in bmap),'Levi bridge ignores point/line types')


def bv_induce(group,bridge):
    vertices=bridge['point_vertices'];inverse={v:i for i,v in enumerate(vertices)}
    return sorted([inverse[p[v]] for v in vertices] for p in group if all(p[v] in inverse for v in vertices))


def bv_spatial_group(graph,spatial):
    pts=spatial['points'];n=len(pts)
    distances=[[sum((pts[i][k]-pts[j][k])**2 for k in range(3)) for j in range(n)] for i in range(n)]
    return [p for p in graph['symmetry']['automorphisms'] if all(distances[i][j]==distances[p[i]][p[j]] for i in range(n) for j in range(n))]


def bv_expected_comparisons(c):
    fano=c['incidence'][0];graphs=c['graphs'];heawood=next(g for g in graphs if g['id']=='Heawood');readers=c['readers'];bridge=c['levi_bridge']
    rows=[]
    for i,v in enumerate(fano['realizations']):
        cost=readers[i]['workloads'][0]['result']['reader']
        rows.append({'id':v['id'],'costs':[v['intersection_counts']['unmarked_pair_crossings'],v['curved_count'],0,2,0,cost['scalar'],cost['scalar_plus_spatial']],
                     'laws':[],'symmetries':v['symmetry']['euclidean']['permutations'],
                     'source':{'kind':'incidence','id':fano['id'],'realization':v['id'],'symmetry_group':'Euclidean isometries'}})
    lc=readers[0]['workloads'][1]['result']['reader']
    for medium,count,genus,group in [('Levi_plane',heawood['planar']['claimed_crossings'],0,heawood['symmetry']['color_preserving_plane_automorphisms']),
                                   ('Levi_torus',0,heawood['surface']['genus'],heawood['symmetry']['color_preserving_surface_automorphisms'])]:
        rows.append({'id':medium,'costs':[count,0,genus,2,7,lc['scalar'],lc['scalar_plus_spatial']],
                     'laws':[],'symmetries':bv_induce(group,bridge),
                     'source':{'kind':'graph','id':'Heawood','symmetry_group':'typed cellular-map homeomorphisms'}})
    expected=[{'id':'Fano_media','subject':fano['id'],'cost_axes':['unmarked_crossings','curved_direct_supports','handles','ambient_dimension','missing_direct_line_supports','scalar_calls','spatial_calls'],'candidates':rows}]
    for g,s in zip(graphs,c['spatial_graphs']):
        rows=[{'id':'plane','costs':[g['planar']['claimed_crossings'],0,2],'laws':[],
               'symmetries':g['symmetry']['plane_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'plane-map homeomorphisms fixing outer face'}},
              {'id':'surface','costs':[0,g['surface']['genus'],2],'laws':[],
               'symmetries':g['symmetry']['surface_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'surface-map homeomorphisms'}},
              {'id':'R3','costs':[0,0,3],'laws':[],'symmetries':bv_spatial_group(g,s),
               'source':{'kind':'spatial_graph','id':s['id'],'symmetry_group':'Euclidean isometries'}}]
        expected.append({'id':g['id']+'_media','subject':g['id'],'cost_axes':['nonvertex_crossings','handles','ambient_dimension'],'candidates':rows})
    ex={r['id']:r for r in c['braids']['examples']}
    pair=ex['B3_removable_R2_pair'];identity=ex['B3_identity']
    bv_need(pair['crossing_bounds']['exact'] and pair['crossing_bounds']['lower']==0 and identity['word']==[],'braid comparison lacks exact zero minimum')
    ledger=c['braids']['law_ledger']
    ambient={medium:[r['law'] for r in ledger if r.get('medium')==medium and r.get('tier')=='A' and 'law' in r]
             for medium in ['plane_signed_projection','spatial_geometric_braid']}
    rows=[{'id':'plane_R2_pair','costs':[pair['crossing_count'],2],'laws':ambient['plane_signed_projection'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_removable_R2_pair','symmetry_group':'pointwise-fixed labeled endpoints'}},
          {'id':'plane_identity','costs':[0,2],'laws':ambient['plane_signed_projection'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}},
          {'id':'spatial_identity','costs':[0,3],'laws':ambient['spatial_geometric_braid'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}}]
    expected.append({'id':'identity_braid_media','subject':'identity_in_B3','cost_axes':['removable_projection_crossing_excess','ambient_dimension'],'candidates':rows})
    return expected


def verify_bundle(c):
    bv_need(c['schema']=='q63.bundle.v1','unknown schema')
    bv_need(set(c)=={'schema','incidence','graphs','braids','levi_bridge','readers','spatial_graphs','finite_protocols','fano_motion','comparisons'},'unknown/missing bundle fields')
    bv_need([x['id'] for x in c['incidence']]==['fano_pg_2_2','affine_ag_2_3','pappus_9_3','desargues_10_3'],'missing incidence controls')
    bv_need([x['id'] for x in c['graphs']]==['K4','K5','K33','Heawood','MobiusKantor'],'missing graph controls')
    for i,geometry,prime in [(0,'projective_plane',2),(1,'affine_plane',3)]:
        record=c['incidence'][i]
        bv_need('sg_obstruction' in record and record['finite_model']['geometry']==geometry and record['finite_model']['modulus']==prime,'mandatory SG/finite geometry control missing')
    for i,n in [(0,4),(1,5)]:
        g=c['graphs'][i]
        bv_need(g['n']==n and g['edges']==[[u,v] for u in range(n) for v in range(u+1,n)],'complete-graph control changed')
    g=c['graphs'][2]
    bv_need(g['n']==6 and g['edges']==[[u,v] for u in range(3) for v in range(3,6)],'K3,3 control changed')
    mk=sorted({tuple(sorted(e)) for i in range(8) for e in [(i,(i+1)%8),(i,i+8),(i+8,8+(i+3)%8)]})
    bv_need(c['graphs'][4]['n']==16 and c['graphs'][4]['edges']==list(map(list,mk)),'Mobius-Kantor control changed')
    incidence_reports=[verify_incidence(x) for x in c['incidence']]
    graph_reports=[verify_graph(x) for x in c['graphs']]
    braid_report=verify_braid(c['braids'])
    fano=c['incidence'][0];heawood=c['graphs'][3]
    bv_levi(fano,heawood,c['levi_bridge'])
    bv_need(len(c['readers'])==len(fano['realizations']),'reader realization coverage')
    reader_reports=[]
    for i,row in enumerate(c['readers']):
        bv_need(row['realization']==fano['realizations'][i]['id'],'wrong reader realization')
        reader_reports.append(verify_incidence_readers(fano,row['workloads'],i))
    motion=verify_fano_motion(c['fano_motion'],fano)
    bv_need(len(c['spatial_graphs'])==len(c['graphs']),'spatial witness coverage')
    for s,g in zip(c['spatial_graphs'],c['graphs']):
        bv_need(s['n']==g['n'] and bv_equal(s['edges'],g['edges']) and s['id']==g['id']+'_R3','spatial witness changes subject')
        verify_spatial_graph(s)
    finite=[verify_protocol(x) for x in c['finite_protocols']]
    expected=bv_expected_comparisons(c)
    bv_need(len(c['comparisons'])==len(expected),'Pareto comparison coverage')
    comparisons=[]
    for actual,wanted in zip(c['comparisons'],expected):
        fields={k:v for k,v in actual.items() if k!='frontier'}
        bv_need(bv_equal(fields,wanted),'Pareto row not derived from verified domain records')
        comparisons.append(verify_pareto(actual))
    return {'status':'VERIFIED','schema':c['schema'],'incidence':incidence_reports,'graphs':graph_reports,
            'braids':braid_report,'readers':reader_reports,'finite_protocols':finite,'fano_motion':motion,
            'comparisons':comparisons,'spatial_graphs':len(c['spatial_graphs'])}


import argparse as cli_argparse
import hashlib as cli_hashlib
import pathlib as cli_pathlib
import sys as cli_sys


def cli_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError('duplicate JSON key: '+key)
        result[key]=value
    return result


def cli_no_float(text):
    raise ValueError('floating-point/NaN/Infinity value forbidden in exact certificate: '+text)


def cli_load(path):
    return bv_json.loads(path.read_text(),parse_float=cli_no_float,parse_constant=cli_no_float,object_pairs_hook=cli_pairs)


def cli_manifest(path):
    manifest=cli_load(path);base=path.resolve().parent
    bv_need(manifest['schema']=='q63.freeze.v1' and manifest['files'],'invalid freeze manifest')
    for relative,expected in manifest['files'].items():
        p=base/relative
        bv_need(p.resolve().is_relative_to(base),'manifest path escapes package')
        bv_need(p.is_file() and cli_hashlib.sha256(p.read_bytes()).hexdigest()==expected,'hash mismatch: '+relative)
    return {'status':'MANIFEST_VERIFIED','files':len(manifest['files']),'manifest_sha256':cli_hashlib.sha256(path.read_bytes()).hexdigest()}


def cli_main():
    parser=cli_argparse.ArgumentParser(description='Q63 exact independent replay checker; standard library only')
    parser.add_argument('certificate',nargs='?',type=cli_pathlib.Path,default=cli_pathlib.Path(__file__).with_name('reports')/'training.json')
    parser.add_argument('--manifest',type=cli_pathlib.Path)
    parser.add_argument('--output',type=cli_pathlib.Path)
    args=parser.parse_args()
    try:
        manifest=cli_manifest(args.manifest) if args.manifest else None
        c=cli_load(args.certificate)
        if c.get('schema')=='q63.bundle.v1':result=verify_bundle(c)
        elif c.get('kind')=='graph':result={'status':'VERIFIED','graph':verify_graph(c)}
        elif c.get('kind')=='incidence':result={'status':'VERIFIED','incidence':verify_incidence(c)}
        elif c.get('schema')=='q63-braid-v1':result={'status':'VERIFIED','braids':verify_braid(c)}
        else:raise ValueError('unsupported certificate kind or UNKNOWN search result')
        if manifest:result['manifest']=manifest
        result['isolated_mode']=bool(cli_sys.flags.isolated)
        parent=cli_pathlib.Path(__file__).resolve().parent
        sibling_imports=[]
        for name,module in cli_sys.modules.items():
            location=getattr(module,'__file__',None)
            if name!='__main__' and location and cli_pathlib.Path(location).resolve().parent==parent:
                sibling_imports.append(name)
        bv_need(not sibling_imports,'checker imported a sibling module')
        result['sibling_imports']=sibling_imports
        text=bv_json.dumps(result,indent=2,sort_keys=True)+'\n'
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
        print(text,end='')
        return 0
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OverflowError,RecursionError) as error:
        print(bv_json.dumps({'status':'REJECTED','error':str(error)}),file=cli_sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(cli_main())
