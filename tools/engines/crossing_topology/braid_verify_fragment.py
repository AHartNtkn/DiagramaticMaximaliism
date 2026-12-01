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
