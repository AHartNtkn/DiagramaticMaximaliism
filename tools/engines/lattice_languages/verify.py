"""Check the lattice, mark interpretation, one-round rules and target tests from order tables."""

from dataclasses import dataclass
from functools import reduce
from itertools import combinations, product
from operator import and_, or_


class Invalid(ValueError):
    """A claimed judgment disagrees with the source order."""


def require(test, reason):
    if not test:
        raise Invalid(reason)


def index(value, bound):
    return type(value) is int and 0 <= value < bound


@dataclass
class Order:
    leq: list
    meet: list
    join: list
    bottom: int
    top: int

    @classmethod
    def parse(cls, source):
        rel = source['leq']
        n = len(rel)
        require(n and all(isinstance(row, list) and len(row) == n for row in rel),
                "expected a nonempty square order matrix")
        require(all(type(x) is bool for row in rel for x in row), "order entries must be booleans")
        labels = source['labels']
        require(isinstance(labels, list) and len(labels) == n and all(isinstance(x, str) for x in labels),
                "one display label per element required")
        elements = range(n)
        require(all(rel[x][x] for x in elements), "order is not reflexive")
        require(all(not (rel[x][y] and rel[y][x]) for x, y in combinations(elements, 2)),
                "order is not antisymmetric")
        require(all(not (rel[x][y] and rel[y][z]) or rel[x][z]
                    for x, y, z in product(elements, repeat=3)), "order is not transitive")

        def extreme(candidates, greatest):
            winners = [x for x in candidates if all(
                (rel[y][x] if greatest else rel[x][y]) for y in candidates)]
            require(len(winners) == 1, "order lacks a unique required extremum")
            return winners[0]

        meet = [[extreme([z for z in elements if rel[z][x] and rel[z][y]], True)
                 for y in elements] for x in elements]
        join = [[extreme([z for z in elements if rel[x][z] and rel[y][z]], False)
                 for y in elements] for x in elements]
        return cls(rel, meet, join, extreme(elements, False), extreme(elements, True))

    def is_distributive_at(self, x, y, z):
        return self.meet[x][self.join[y][z]] == self.join[self.meet[x][y]][self.meet[x][z]]

    def is_bounded_hom(self, target, f):
        n = len(self.leq)
        return (len(f) == n and all(index(y, len(target.leq)) for y in f)
                and f[self.bottom] == target.bottom and f[self.top] == target.top
                and all(f[self.meet[x][y]] == target.meet[f[x]][f[y]]
                        and f[self.join[x][y]] == target.join[f[x]][f[y]]
                        for x, y in product(range(n), repeat=2)))


def semantic_close(codes, mask):
    """Intersection of all depicted elements lying above every marked probe."""
    return reduce(and_, (c for c in codes if c & mask == mask))


def read_rules(artifact):
    return [(r['premise'], r['conclusion']) for r in artifact['rules']]


def saturate(rules, mask):
    """Apply a simultaneous round so the checker need not trust a compiler rule ordering."""
    while True:
        additions = reduce(or_, (1 << k for p, k in rules if p & mask == p), 0)
        enlarged = mask | additions
        if enlarged == mask:
            return mask
        mask = enlarged


def verify_artifact(data, exhaustive=True):
    """Set exhaustive=False to skip powerset-wide directness and minimal-rule completeness."""
    order = Order.parse(data['source'])
    n = len(order.leq)
    elements = range(n)
    for key in ('bottom', 'top'):
        if key in data:
            require(index(data[key], n) and data[key] == getattr(order, key),
                    f"incorrect cached {key}")
    for key in ('meet', 'join'):
        if key in data:
            table = data[key]
            require(table == getattr(order, key) and all(index(x, n) for row in table for x in row),
                    f"incorrect cached {key} table")
    basis, codes = data['basis'], data['codes']
    m = len(basis)
    space = 1 << m
    require(all(index(j, n) for j in basis) and len(set(basis)) == m, "invalid basis indices")

    # Compare every lower pair of principal ideals. A one-element difference
    # forces that exact principal probe in any family which separates the pair.
    ideals = [{z for z in elements if order.leq[z][x]} for x in elements]
    forced = set()
    for lower, upper in product(ideals, repeat=2):
        if lower < upper and len(upper - lower) == 1:
            forced.update(upper - lower)
    require(set(basis) == forced, "basis differs from the forced principal probes")
    expected = [sum(1 << b for b, j in enumerate(basis) if j in ideal) for ideal in ideals]
    require(len(codes) == n and all(index(c, space) for c in codes) and codes == expected,
            "code differs from the principal-probe selection")
    require(len(set(codes)) == n, "forced probes fail to separate all elements")

    rules = read_rules(data)
    for p, k in rules:
        require(index(p, space) and index(k, m), "rule index or mask out of range")
        bit = 1 << k
        require(not p & bit and semantic_close(codes, p) & bit, "trivial or unsound rule")
        for b in range(m):
            if p & (1 << b):
                require(not semantic_close(codes, p ^ (1 << b)) & bit,
                        "rule premise has a sound proper subset")
    require(len(set(rules)) == len(rules), "duplicate rule")

    require(saturate(rules, 0) == codes[order.bottom], "incorrect empty join")
    for b, j in enumerate(basis):
        require(saturate(rules, 1 << b) == codes[j], "incorrect principal selection")
    for x, y in product(elements, repeat=2):
        require((codes[x] & codes[y]) == codes[order.meet[x][y]], "incorrect graphical meet")
        require(saturate(rules, codes[x] | codes[y]) == codes[order.join[x][y]],
                "incorrect graphical join")
        require((codes[x] & codes[y] == codes[x]) == order.leq[x][y], "incorrect inclusion")
    if exhaustive:
        expected_rules = set()
        closures = [semantic_close(codes, s) for s in range(space)]
        for s, hull in enumerate(closures):
            heads = reduce(or_, (1 << b for p, b in rules if p & s == p), 0)
            require(s | heads == hull, f"incorrect one-round closure on mask {s}")
            require(saturate(rules, s) == hull, f"incorrect saturation on mask {s}")
            for b in range(m):
                bit = 1 << b
                if s & bit or not hull & bit:
                    continue
                if all(not closures[s ^ (1 << i)] & bit for i in range(m) if s & (1 << i)):
                    expected_rules.add((s, b))
        require(set(rules) == expected_rules, "missing minimal rule premises")

    distributive = all(order.is_distributive_at(*t) for t in product(elements, repeat=3))
    require(data['distributive'] is distributive, "wrong distributivity classification")
    union_correct = all((codes[x] | codes[y]) == codes[order.join[x][y]]
                        for x, y in product(elements, repeat=2))
    require(union_correct == distributive, "union license disagrees with source distributivity")
    witness = data['witness']
    if distributive:
        # Every join-irreducible is join-prime here. This verifies the whole
        # direct basis even in --no-subsets mode without traversing a powerset.
        unary = {(1 << b, k) for b, j in enumerate(basis) for k, q in enumerate(basis)
                 if b != k and order.leq[q][j]}
        require(set(rules) == unary, "incorrect direct unary basis for a distributive source")
        require(witness is None, "unexpected distributivity counterexample")
    else:
        require(isinstance(witness, list) and len(witness) == 3 and all(index(x, n) for x in witness)
                and not order.is_distributive_at(*witness), "invalid distributivity counterexample")
    return {'elements': n, 'basis_size': m, 'rules': len(rules), 'element_pairs': n * n,
            'subsets': space if exhaustive else 0}


def verify_map(domain, codomain, data):
    """Verify an arrow between two previously verified artifacts. The map CLI verifies both."""
    ds, cs = Order.parse(domain['source']), Order.parse(codomain['source'])
    f, columns = data['function'], data['columns']
    require(ds.is_bounded_hom(cs, f), "function is not a bounded lattice homomorphism")
    require(all(index(c, 1 << len(codomain['basis'])) for c in columns)
            and columns == [codomain['codes'][f[j]] for j in domain['basis']],
            "incorrect transport columns")
    for s, y in zip(domain['codes'], f):
        raw = reduce(or_, (c for b, c in enumerate(columns) if s & (1 << b)), 0)
        require(semantic_close(codomain['codes'], raw) == codomain['codes'][y],
                "selection transport disagrees with source denotation")

    # A test is sufficient and necessary exactly when its truth vector over the
    # depicted source elements equals the transported target bit's truth vector.
    # This bypasses the compiler's join-generation algorithm for test premises.
    tests = data['tests']
    m, t = len(domain['basis']), len(codomain['basis'])
    require(len(tests) == t, "expected one local-test certificate per target bit")
    candidates = range(1 << m)
    examined = 0
    for b, test in enumerate(tests):
        require(index(test['target'], t) and test['target'] == b, "target must be the target bit index")
        truth = [bool(codomain['codes'][y] & (1 << b)) for y in f]
        h = test['threshold']
        require(index(h, len(f)) and truth == ds.leq[h], "threshold violates the adjunction")
        if domain["distributive"]:
            # In the ideal representation of a finite distributive lattice,
            # a conjunction generates the threshold iff it lies in the ideal
            # and contains every maximal point of that ideal.
            below = [(i, j) for i, j in enumerate(domain["basis"]) if ds.leq[j][h]]
            maximal = [i for i, j in below if all(k == j or not ds.leq[j][k] for _, k in below)]
            minimal = {sum(1 << i for i in maximal)}
        else:
            valid = {p for p in candidates if all(v == (p & c == p)
                                                   for c, v in zip(domain["codes"], truth))}
            examined += len(candidates)
            minimal = {p for p in valid if not any(other != p and other & p == other for other in valid)}
        cost = min(map(int.bit_count, minimal))
        minimum = {p for p in minimal if p.bit_count() == cost}
        if codomain['distributive']:
            require(len(minimal) == 1 and cost == 1,
                    "a distributive target probe must pull back to one source probe")
        for key, expected in [('minimal', minimal), ('minimum', minimum)]:
            reported = test[key]
            require(isinstance(reported, list) and all(index(p, 1 << m) for p in reported)
                    and len(reported) == len(expected) and set(reported) == expected,
                    f"incorrect {key} tests for target bit {b}")
    return {'mapped_elements': len(f), 'columns': len(columns), 'test_masks_examined': examined}
