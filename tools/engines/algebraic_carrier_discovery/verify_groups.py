"""Independent mathematical verification for permutation and orthogonal reports.

This module neither imports discovery nor calls its recognition routines.
"""
from fractions import Fraction
from itertools import permutations, product
from math import factorial, isqrt


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _rational(value):
    _require(isinstance(value, list) and len(value) == 2
             and all(type(a) is int for a in value) and value[1] > 0, "Invalid rational scalar")
    result = Fraction(*value)
    _require([result.numerator, result.denominator] == value, "Noncanonical rational scalar")
    return result


def _multiply(a, b, dimensions):
    if dimensions is None:
        return tuple(a[b[i]] for i in range(len(a)))
    answer, offset = [], 0
    for r in dimensions:
        for i in range(r):
            for j in range(r):
                answer.append(sum(a[offset+i*r+k]*b[offset+k*r+j] for k in range(r)))
        offset += r*r
    return tuple(answer)


def _identity(dimensions, degree):
    if dimensions is None:
        return tuple(range(degree))
    return tuple(Fraction(int(i == j)) for r in dimensions for i in range(r) for j in range(r))


def _inverse(a, dimensions):
    if dimensions is None:
        result = [0]*len(a)
        for i, x in enumerate(a):
            result[x] = i
        return tuple(result)
    # Solve each matrix inverse by exact Gauss-Jordan elimination.  This is an
    # independent calculation, rather than trusting the asserted Gram form.
    output, offset = [], 0
    for r in dimensions:
        work = [[a[offset+i*r+j] for j in range(r)]
                + [Fraction(int(i == j)) for j in range(r)] for i in range(r)]
        for j in range(r):
            pivots = [i for i in range(j, r) if work[i][j]]
            _require(pivots, "Singular matrix in a group carrier")
            i = pivots[0]
            work[j], work[i] = work[i], work[j]
            factor = work[j][j]
            work[j] = [x/factor for x in work[j]]
            for i in range(r):
                if i != j and work[i][j]:
                    factor = work[i][j]
                    work[i] = [x-factor*y for x, y in zip(work[i], work[j])]
        output.extend(work[i][r+j] for i in range(r) for j in range(r))
        offset += r*r
    return tuple(output)


def _native(op, args, identity, dimensions, decode):
    k = op["kind"]
    if k == "group_identity":
        return identity
    if k == "constant":
        return decode(op["value"])
    if k == "projection":
        return args[op["argument"]]
    if k == "group_inverse":
        return _inverse(args[0], dimensions)
    if k == "group_multiply":
        return _multiply(args[1], args[0], dimensions) if op.get("reverse") else _multiply(args[0], args[1], dimensions)
    raise ValueError("Undeclared group native operation")


def _word_normal(term, descriptors, constants, mul, inverse, identity):
    def reduce(seq):
        result = []
        for t in seq:
            if t[0] == "c" and t[1] == identity:
                continue
            if result and t[0] == result[-1][0] == "c":
                a = mul[result.pop()[1]][t[1]]
                if a != identity:
                    result.append(("c", a))
            elif (result and t[0] == result[-1][0] == "v" and t[1] == result[-1][1]
                  and t[2] + result[-1][2] == 0):
                result.pop()
            else:
                result.append(t)
        return result
    if term[0] == "v":
        return [("v", term[1], 1)]
    op = descriptors[term[1]]
    k = op["kind"]
    if k == "group_identity":
        return []
    if k == "constant":
        return [("c", constants[term[1]])]
    if k == "projection":
        return _word_normal(term[op["argument"]+2], descriptors, constants, mul, inverse, identity)
    ws = [_word_normal(t, descriptors, constants, mul, inverse, identity) for t in term[2:]]
    if k == "group_inverse":
        return reduce([("c", inverse[t[1]]) if t[0] == "c" else ("v", t[1], -t[2])
                       for t in reversed(ws[0])])
    if op.get("reverse"):
        ws.reverse()
    return reduce(ws[0]+ws[1])


def _group_data(spec, symbol):
    n = len(spec["elements"])
    choices = [o for o in spec["operations"] if o["symbol"] == symbol and o["arity"] == 2]
    _require(len(choices) == 1, "Proof names no unique binary group operation")
    table = choices[0]["table"]
    mul = [table[i*n:(i+1)*n] for i in range(n)]
    units = [e for e in range(n) if all(mul[e][a] == a == mul[a][e] for a in range(n))]
    _require(len(units) == 1, "No unique group identity")
    e = units[0]
    inv = []
    for a in range(n):
        candidates = [b for b in range(n) if mul[a][b] == mul[b][a] == e]
        _require(len(candidates) == 1, "No unique inverse")
        inv.append(candidates[0])
    _require(all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                 for a in range(n) for b in range(n) for c in range(n)), "Nonassociative claimed group")
    return mul, e, inv


def _action_proof(proof, mul, e, inv, matrix):
    n = len(mul)
    _require(proof.get("kind") == "coset_action", "Unknown group action proof")
    _require(proof.get("identity") == e and proof.get("inverses") == inv, "Incorrect identity/inverses")
    coordinates = [[] for _ in range(n)]
    degrees, kernels, offset = [], [], 0
    for subgroup in proof["subgroups"]:
        h = set(subgroup)
        _require(subgroup == sorted(h) and h and h <= set(range(n)), "Invalid subgroup indices")
        _require(e in h and all(inv[a] in h for a in h)
                 and all(mul[a][b] in h for a in h for b in h), "Invalid subgroup")
        cosets, at = [], {}
        for g in range(n):
            if g not in at:
                c = frozenset(mul[g][a] for a in h)
                _require(not set(at) & c, "Cosets are not disjoint")
                i = len(cosets)
                cosets.append(c)
                at.update({a: i for a in c})
        reps = [min(c) for c in cosets]
        action = [[at[mul[g][a]] for a in reps] for g in range(n)]
        k = len(cosets)
        degrees.append(k)
        kernels.append([g for g in range(n) if action[g] == list(range(k))])
        for g in range(n):
            if matrix:
                r = k-1
                coordinates[g].extend(Fraction(int(i == action[g][j])-int(i == action[g][-1]))
                                      for i in range(r) for j in range(r))
            else:
                coordinates[g].extend(a+offset for a in action[g])
        offset += k
    _require(degrees == proof["degrees"] and kernels == proof["kernels"], "Incorrect action degree/kernel")
    kernel = set(range(n))
    for k in kernels:
        kernel.intersection_update(k)
    _require(kernel == {e}, "Coset actions are not jointly faithful")
    bound = 0
    while factorial(bound) < n:
        bound += 1
    _require(proof.get("factorial_lower_bound") == bound, "Incorrect factorial degree bound")
    _require(proof.get("degree_minimum_certified") is (sum(degrees) == bound), "Incorrect minimum-degree assertion")
    return [tuple(row) for row in coordinates], degrees


def _relations(spec, candidate, coordinates):
    n = len(coordinates)
    _require(len(candidate["relations"]) == len(spec["relations"]), "Missing group relation")
    for source, native in zip(spec["relations"], candidate["relations"]):
        _require((source["symbol"], source["arity"]) == (native["symbol"], native["arity"]), "Relation symbol/arity mismatch")
        kind = native["kind"]
        actual = []
        for args in product(range(n), repeat=source["arity"]):
            if kind == "true":
                value = True
            elif kind == "false":
                value = False
            elif kind == "equality":
                i, j = native["arguments"]
                value = coordinates[args[i]] == coordinates[args[j]]
            elif kind == "all_equal":
                value = len({coordinates[a] for a in args}) == 1
            else:
                raise ValueError("Unknown group native relation")
            actual.append(int(value))
        _require(actual == source["table"], "Native group relation mismatch")


def _candidate(spec, c):
    n = len(spec["elements"])
    d = c["dimension"]
    _require(type(d) is int and 0 < d < n, "Group carrier fails strict scalar compression")
    _require(len(c["coordinates"]) == n and all(len(v) == d for v in c["coordinates"]), "Coordinate shape mismatch")
    domain = c["domain"]
    matrix = c["family"] == "orthogonal"
    if c["family"] == "permutation":
        _require(domain == {"kind": "permutation", "degree": d}, "Invalid permutation domain")
        dimensions = None
        decode = lambda row: tuple(row)
        coordinates = [decode(row) for row in c["coordinates"]]
        _require(all(sorted(v) == list(range(d)) for v in coordinates), "A coordinate is not a permutation")
    elif matrix:
        _require(domain.get("kind") == "orthogonal_blocks" and domain.get("field") == "Q", "Invalid orthogonal domain")
        dimensions = [b["size"] for b in domain["blocks"]]
        _require(all(type(r) is int and r > 0 for r in dimensions) and sum(r*r for r in dimensions) == d, "Incorrect matrix storage dimension")
        _require(domain.get("action_rank") == sum(dimensions), "Incorrect action rank")
        for b in domain["blocks"]:
            r = b["size"]
            _require(b["gram"] == [[[1+int(i == j), 1] for j in range(r)] for i in range(r)], "Incorrect reduced-permutation Gram matrix")
        decode = lambda row: tuple(_rational(x) for x in row)
        coordinates = [decode(row) for row in c["coordinates"]]
        for v in coordinates:
            offset = 0
            for r in dimensions:
                for i in range(r):
                    for j in range(r):
                        s = sum(v[offset+a*r+i]*(1+int(a == b))*v[offset+b*r+j]
                                for a in range(r) for b in range(r))
                        _require(s == 1+int(i == j), "Matrix does not preserve its exact Gram form")
                offset += r*r
    else:
        raise ValueError("Unknown group family")
    _require(len(set(coordinates)) == n, "Nonfaithful group coordinates")
    proof = c["proof"]
    mul, e, inv = _group_data(spec, proof["group_operation"])
    expected, degrees = _action_proof(proof, mul, e, inv, matrix)
    _require(coordinates == expected, "Coordinates do not follow the certified coset actions")
    if matrix:
        _require(dimensions == [k-1 for k in degrees if k > 1], "Block dimensions do not match coset orbits")
    identity = _identity(dimensions, d)
    _require(len(c["operations"]) == len(spec["operations"]), "Missing native group operation")
    descriptors, constants = {}, {}
    for source, native in zip(spec["operations"], c["operations"]):
        _require((source["symbol"], source["arity"]) == (native["symbol"], native["arity"]), "Operation symbol/arity mismatch")
        kind = native["kind"]
        _require(kind in {"group_multiply", "group_inverse", "group_identity", "constant", "projection"}, "Unknown native operation")
        if kind == "group_multiply":
            _require(native["arity"] == 2, "Wrong multiplication arity")
        if kind == "group_inverse":
            _require(native["arity"] == 1, "Wrong inverse arity")
        if kind == "projection":
            _require(type(native["argument"]) is int and 0 <= native["argument"] < native["arity"], "Wrong projection argument")
        actual = [_native(native, tuple(coordinates[a] for a in args), identity, dimensions, decode)
                  for args in product(range(n), repeat=source["arity"])]
        _require(actual == [coordinates[a] for a in source["table"]], "Native group operation mismatch")
        descriptors[native["symbol"]] = native
        if kind == "constant":
            constants[native["symbol"]] = source["table"][0]
    _relations(spec, c, coordinates)
    equations = spec.get("equations", [])
    _require(c["absorbed"] == list(range(len(equations))) and len(proof["laws"]) == len(equations), "Missing ambient law certificate")
    def eval_term(term, assignment):
        if term[0] == "v":
            return assignment[term[1]]
        return _native(descriptors[term[1]], tuple(eval_term(t, assignment) for t in term[2:]), identity, dimensions, decode)
    for eq, certificate in zip(equations, proof["laws"]):
        if certificate["method"] == "group_word":
            left = _word_normal(eq["left"], descriptors, constants, mul, inv, e)
            right = _word_normal(eq["right"], descriptors, constants, mul, inv, e)
            _require(left == right and certificate.get("normal_form") == [list(t) for t in left], "Invalid universal group word proof")
        elif certificate["method"] == "finite_symmetric_group":
            _require(not matrix, "Finite permutation proof cannot certify an infinite orthogonal domain")
            left = _word_normal(eq["left"], descriptors, constants, mul, inv, e)
            right = _word_normal(eq["right"], descriptors, constants, mul, inv, e)
            _require(all(token[0] != "c" for token in left + right),
                     "Finite group law fallback requires constant-free reduced words")
            count = factorial(d)**eq["variables"]
            _require(count <= 200000 and certificate.get("assignment_count") == count, "Invalid ambient finite-check bound")
            ambient = list(permutations(range(d)))
            _require(all(eval_term(eq["left"], a) == eval_term(eq["right"], a)
                         for a in product(ambient, repeat=eq["variables"])), "Law fails on the full permutation domain")
        else:
            raise ValueError("Unknown ambient group law proof")
    expected_cost = {"scalar_slots": d, "multiplication_steps": sum(r**3 for r in dimensions) if matrix else d,
                     "action_rank": sum(dimensions) if matrix else d}
    _require(c.get("structural_cost") == expected_cost, "Incorrect group structural cost metadata")


def verify(spec, report):
    for obstruction in report.get("obstructions", []):
        _require(obstruction.get("kind") == "prime_power_order_bound"
                 and obstruction.get("family") == "permutation", "Unknown group obstruction")
        mul, e, inv = _group_data(spec, obstruction["group_operation"])
        n, p, k, g = len(mul), obstruction["prime"], obstruction["exponent"], obstruction["element"]
        _require(type(p) is int and p >= 2 and all(p % d for d in range(2, isqrt(p)+1))
                 and type(k) is int and k >= 1 and p**k == n, "Invalid prime-power degree obstruction")
        _require(type(g) is int and 0 <= g < n, "Invalid generator index")
        powers, a = [], e
        for _ in range(n):
            powers.append(a)
            a = mul[a][g]
        _require(a == e and len(set(powers)) == n, "Claimed prime-power-order element does not have that order")
        _require(obstruction.get("order") == obstruction.get("minimum_degree") == n
                 and obstruction.get("strict_degree_upper_bound") == n-1, "Incorrect permutation obstruction bound")
    summary = report.get("summary", {})
    _require(set(summary) <= {"group_operation", "identity", "inverses", "order",
                              "inner_automorphism_orbits", "automorphism_scope", "runtime_ns"},
             "Group summary makes an undeclared invariant claim")
    if "group_operation" in summary:
        mul, e, inv = _group_data(spec, summary["group_operation"])
        n = len(mul)
        _require(summary.get("identity") == e and summary.get("inverses") == inv
                 and summary.get("order") == n, "Invalid group summary")
        unseen, orbits = set(range(n)), []
        while unseen:
            a = min(unseen)
            orbit = sorted({mul[mul[g][a]][inv[g]] for g in range(n)})
            orbits.append(orbit)
            unseen.difference_update(orbit)
        _require(summary.get("inner_automorphism_orbits") == orbits, "Incorrect inner automorphism orbits")
        _require(summary.get("automorphism_scope") == "Inner automorphisms of the recognized group reduct only; full source Aut was not computed.",
                 "Unverified full-automorphism claim")
    for candidate in report.get("candidates", []):
        _candidate(spec, candidate)
    return True
