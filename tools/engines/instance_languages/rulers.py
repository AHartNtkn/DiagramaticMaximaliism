"""Subject-independent compilation of separating predicates to ordered rulers.

Python 3.10+, standard library only. Supports are integer bitsets of source
indices. Neither names nor native operation signatures enter this compiler.
"""
from collections import deque
from itertools import combinations


def compile_profile(n, supports):
    """Return minimum positive-threshold rulers and a maximum-antichain witness."""
    if not isinstance(n, int) or n < 1:
        raise ValueError("A profile needs a positive number of states")
    supports = list(supports)
    full = (1 << n) - 1
    if any(type(s) is not int or not 0 < s < full for s in supports):
        raise ValueError("Predicates must be nonconstant subsets of the state set")
    if len(set(supports)) != len(supports):
        raise ValueError("Equal predicates must be identified before compilation")
    m = len(supports)
    codes = [sum(((s >> x) & 1) << j for j, s in enumerate(supports))
             for x in range(n)]
    if len(set(codes)) != n:
        raise ValueError("Predicates do not separate all source states")
    # A precedes B iff truth of B entails truth of A, and not conversely.
    adj = [[b for b in range(m)
            if supports[a] != supports[b]
            and supports[a] & supports[b] == supports[b]] for a in range(m)]
    match_r = [-1] * m

    def augment(a, seen):
        for b in adj[a]:
            if b in seen:
                continue
            seen.add(b)
            if match_r[b] == -1 or augment(match_r[b], seen):
                match_r[b] = a
                return True
        return False

    for a in range(m):
        augment(a, set())
    successor = {a: b for b, a in enumerate(match_r) if a != -1}
    predecessor = {b: a for a, b in successor.items()}
    chains = []
    for a in range(m):
        if a in predecessor:
            continue
        chain = [a]
        while chain[-1] in successor:
            chain.append(successor[chain[-1]])
        chains.append(chain)
    if sorted(a for c in chains for a in c) != list(range(m)):
        raise AssertionError("A strict inclusion relation cannot produce a cycle")
    # Alternating reachability supplies a minimum cover and a maximum antichain.
    zl = set(range(m)) - set(successor)
    zr = set()
    queue = deque(zl)
    while queue:
        a = queue.popleft()
        for b in adj[a]:
            if successor.get(a) == b or b in zr:
                continue
            zr.add(b)
            if match_r[b] != -1 and match_r[b] not in zl:
                zl.add(match_r[b])
                queue.append(match_r[b])
    antichain = sorted(zl - zr)
    if len(antichain) != len(chains):
        raise AssertionError("Matching/antichain certificate sizes differ")
    for a, b in combinations(antichain, 2):
        if (supports[a] & supports[b]) in (supports[a], supports[b]):
            raise AssertionError("Reported antichain has comparable predicates")
    coordinates = [positions(chains, code) for code in codes]
    for code, point in zip(codes, coordinates):
        if expand(chains, point) != code:
            raise AssertionError("Ruler readback failed")
    return {"n": n, "supports": supports, "codes": codes, "chains": chains,
            "coordinates": coordinates, "width": len(chains),
            "antichain": antichain,
            "matching": [[a, b] for a, b in sorted(successor.items())]}


def positions(chains, code):
    """Compress a prefix-valid selection to a position on each ruler."""
    vocabulary = 0
    for chain in chains:
        for p in chain:
            if type(p) is not int or p < 0 or vocabulary & (1 << p):
                raise ValueError("Chains must partition distinct nonnegative predicate indices")
            vocabulary |= 1 << p
    if type(code) is not int or code < 0 or code & ~vocabulary:
        raise ValueError("Selection exceeds the predicate vocabulary")
    answer = []
    for chain in chains:
        bits = [(code >> p) & 1 for p in chain]
        k = sum(bits)
        if bits != [1] * k + [0] * (len(chain) - k):
            raise ValueError("Selection is not a prefix on every ruler")
        answer.append(k)
    return answer


def expand(chains, point):
    """Read the exact selected predicates from ruler positions."""
    if len(chains) != len(point):
        raise ValueError("One position is required for each ruler")
    code = 0
    for chain, k in zip(chains, point):
        if type(k) is not int or not 0 <= k <= len(chain):
            raise ValueError("A marker must occupy a labelled integer position")
        for p in chain[:k]:
            code |= 1 << p
    return code


def l1(a, b):
    if len(a) != len(b):
        raise ValueError("Dimension mismatch")
    return sum(abs(x - y) for x, y in zip(a, b))


def compile_metric(distance, certificate, orientation="roots", max_cuts=18):
    """Use the same compiler with native metric complement freedoms.

    roots: exact minimum over orientations zeroed at a source state.
    all: exact minimum over all 2^m choices; exponential, explicitly bounded.
    """
    n, cuts = certificate["n"], certificate["cuts"]
    m = len(cuts)
    full = (1 << n) - 1
    if orientation == "roots":
        candidates = [(r, [full ^ s if (s >> r) & 1 else s for s in cuts])
                      for r in range(n)]
    elif orientation == "all":
        if m > max_cuts:
            raise ValueError("All-orientation search exceeds max_cuts")
        candidates = ((flip, [full ^ s if (flip >> j) & 1 else s
                             for j, s in enumerate(cuts)])
                      for flip in range(1 << m))
    else:
        raise ValueError("orientation must be roots or all")
    best = None
    tested = 0
    for key, supports in candidates:
        candidate = compile_profile(n, supports)
        tested += 1
        if best is None or candidate["width"] < best["width"]:
            best = dict(candidate, orientation_key=key)
    if best is None:
        raise AssertionError("No orientation considered")
    for x in range(n):
        for y in range(n):
            if l1(best["coordinates"][x], best["coordinates"][y]) != distance[x][y]:
                raise AssertionError("Metric distance readback failed")
    best["orientation_policy"] = orientation
    best["orientations_tested"] = tested
    return best
