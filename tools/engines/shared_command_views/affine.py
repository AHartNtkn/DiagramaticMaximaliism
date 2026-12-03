"""Exact common quotients for raw tables with named elementary abelian translations.

A row space in reduced row echelon form identifies a subspace. Reducing a vector
modulo those rows gives its unique coset label. Matrices below store columns.
The two coordinate charts are independently reconstructed from command edges.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from itertools import combinations, groupby, product
from math import isqrt

from partitions import Model


def _add(x, y, p):
    return tuple((a + b) % p for a, b in zip(x, y))


def _sub(x, y, p):
    return tuple((a - b) % p for a, b in zip(x, y))


def _add_multiple(x, y, coefficient, p):
    return tuple((a + coefficient * b) % p for a, b in zip(x, y))


def _units(r):
    return tuple(tuple(int(i == j) for i in range(r)) for j in range(r))


def _rref(rows, ncols, p):
    """Pivot the first ncols columns, performing operations on entire rows."""
    matrix = [tuple(a % p for a in row) for row in rows]
    pivots = []
    for j in range(ncols):
        i = len(pivots)
        k = next((k for k in range(i, len(matrix)) if matrix[k][j]), None)
        if k is None:
            continue
        matrix[i], matrix[k] = matrix[k], matrix[i]
        scale = pow(matrix[i][j], -1, p)
        matrix[i] = tuple(a * scale % p for a in matrix[i])
        for k, row in enumerate(matrix):
            if k != i and row[j]:
                matrix[k] = _add_multiple(row, matrix[i], -row[j], p)
        pivots.append(j)
    return tuple(matrix), tuple(pivots)


def _basis(rows, r, p):
    matrix, pivots = _rref(rows, r, p)
    return matrix[:len(pivots)]


def reduce_coset(x, basis, p):
    """Canonical representative of x + span(basis), given an RREF basis."""
    for row in basis:
        pivot = next(j for j, a in enumerate(row) if a)
        if x[pivot]:
            x = _add_multiple(x, row, -x[pivot], p)
    return x


def _included(small, large, p):
    return all(not any(reduce_coset(row, large, p)) for row in small)


def _apply(columns, x, p):
    return tuple(sum(a * col[i] for a, col in zip(x, columns)) % p
                 for i in range(len(x)))


def _solve(rows, r, p):
    """Return (particular solution, nullspace basis), or None if inconsistent."""
    matrix, pivots = _rref(rows, r, p)
    if any(row[-1] for row in matrix[len(pivots):]):
        return None
    particular = [0] * r
    for i, j in enumerate(pivots):
        particular[j] = matrix[i][-1]
    null = []
    for j in range(r):
        if j not in pivots:
            v = [0] * r
            v[j] = 1
            for i, pivot in enumerate(pivots):
                v[pivot] = -matrix[i][j] % p
            null.append(tuple(v))
    return tuple(particular), _basis(null, r, p)


def _subspaces(r, p):
    """Generate each subspace once from its possible RREF pivot/free entries."""
    for dim in range(r + 1):
        for pivots in combinations(range(r), dim):
            variable = [(i, j) for i, pivot in enumerate(pivots)
                        for j in range(pivot + 1, r) if j not in pivots]
            for coeffs in product(range(p), repeat=len(variable)):
                rows = [[int(j == pivot) for j in range(r)] for pivot in pivots]
                for (i, j), a in zip(variable, coeffs):
                    rows[i][j] = a
                yield tuple(tuple(row) for row in rows)


def _prime_power(n):
    if n <= 1:
        return None
    p = next((d for d in range(2, isqrt(n) + 1) if n % d == 0), n)
    r = 0
    while n % p == 0:
        n //= p
        r += 1
    return (p, r) if n == 1 else None


@dataclass(frozen=True)
class AffineCommand:
    name: str
    left_linear: tuple
    left_constant: tuple
    right_linear: tuple
    right_constant: tuple


@dataclass(frozen=True)
class Certificate:
    p: int
    r: int
    translations: tuple
    left_coords: tuple
    right_coords: tuple
    extras: tuple

    def vectors(self):
        return product(range(self.p), repeat=self.r)


def _chart(model, symbols, p, r):
    """Locally assign origin 0 and require every named generator edge x -> x+e_i."""
    coords = [None] * model.size
    coords[0] = (0,) * r
    seen = {coords[0]}
    pending = deque([0])
    tables = [model.tables[i] for i in symbols]
    while pending:
        s = pending.popleft()
        for j, table in enumerate(tables):
            candidate = list(coords[s])
            candidate[j] = (candidate[j] + 1) % p
            candidate = tuple(candidate)
            target = table[s]
            if coords[target] is not None:
                if coords[target] != candidate:
                    return None
            else:
                if candidate in seen:
                    return None
                coords[target] = candidate
                seen.add(candidate)
                pending.append(target)
    return tuple(coords) if len(seen) == model.size else None


def _fit(table, coords, by_coord, p, r):
    constant = coords[table[by_coord[(0,) * r]]]
    linear = tuple(_sub(coords[table[by_coord[e]]], constant, p) for e in _units(r))
    if any(coords[table[i]] != _add(_apply(linear, x, p), constant, p)
           for i, x in enumerate(coords)):
        return None
    return linear, constant


def recognize(left, right):
    """Discover a certificate, returning None when the structural method does not apply."""
    if left.commands != right.commands:
        raise ValueError("the named command alphabets differ")
    if left.size != right.size:
        return None
    power = _prime_power(left.size)
    if power is None:
        return None
    p, r = power
    for symbols in combinations(range(len(left.commands)), r):
        ac = _chart(left, symbols, p, r)
        if ac is None:
            continue
        bc = _chart(right, symbols, p, r)
        if bc is None:
            continue
        ai = {x: i for i, x in enumerate(ac)}
        bi = {x: i for i, x in enumerate(bc)}
        extras = []
        for j, name in enumerate(left.commands):
            if j in symbols:
                continue
            a = _fit(left.tables[j], ac, ai, p, r)
            b = _fit(right.tables[j], bc, bi, p, r)
            if a is None or b is None:
                break
            extras.append(AffineCommand(name, *a, *b))
        else:
            return Certificate(p, r, tuple(left.commands[j] for j in symbols),
                               ac, bc, tuple(extras))
    return None


def _stable_span(cert, rows):
    basis = _basis(rows, cert.r, cert.p)
    while True:
        images = [_apply(op.left_linear, row, cert.p)
                  for op in cert.extras for row in basis]
        enlarged = _basis((*basis, *images), cert.r, cert.p)
        if len(enlarged) == len(basis):
            return basis
        basis = enlarged


def _common_linear_kernel(cert):
    return _stable_span(cert, (_sub(a, b, cert.p) for op in cert.extras
                               for a, b in zip(op.left_linear, op.right_linear)))


def _errors(cert, delta):
    for op in cert.extras:
        lhs = _add(_apply(op.left_linear, delta, cert.p), op.left_constant, cert.p)
        rhs = _add(delta, op.right_constant, cert.p)
        yield _sub(lhs, rhs, cert.p)


@dataclass(frozen=True, order=True)
class Witness:
    kernel: tuple
    phase: tuple


def _witness_refines(fine, coarse, p):
    return _included(fine.kernel, coarse.kernel, p) and not any(
        reduce_coset(_sub(fine.phase, coarse.phase, p), coarse.kernel, p))


def _minimal_candidates(cert):
    mandatory = _common_linear_kernel(cert)
    candidates = set()
    for delta in cert.vectors():
        kernel = _stable_span(cert, (*mandatory, *_errors(cert, delta)))
        candidates.add(Witness(kernel, reduce_coset(delta, kernel, cert.p)))
    return candidates


def structural_finest_witnesses(cert):
    """Return inclusion-minimal witnessed partitions without materializing them."""
    minimal = []
    ordered = sorted(_minimal_candidates(cert), key=lambda w: (len(w.kernel), w))
    # Distinct witnesses of equal kernel dimension cannot refine each other.
    for _, layer in groupby(ordered, key=lambda w: len(w.kernel)):
        keep = [w for w in layer
                if not any(_witness_refines(other, w, cert.p) for other in minimal)]
        minimal.extend(keep)
    return tuple(minimal)


def maximal_kernels(cert):
    """Return the inclusion-minimal feasible kernels (the maximal target types)."""
    minimal = []
    for kernel in sorted({w.kernel for w in _minimal_candidates(cert)}, key=lambda h: (len(h), h)):
        if not any(_included(other, kernel, cert.p) for other in minimal):
            minimal.append(kernel)
    return tuple(minimal)


def witness_partition(cert, witness):
    """Materialize canonical block labels on A then B; only needed if explicitly requested."""
    xlabels = [reduce_coset(x, witness.kernel, cert.p) for x in cert.left_coords]
    ylabels = [reduce_coset(_add(y, witness.phase, cert.p), witness.kernel, cert.p)
               for y in cert.right_coords]
    ids = {}
    return tuple(ids.setdefault(z, len(ids)) for z in (*xlabels, *ylabels))


def structural_finest(cert):
    return tuple(sorted(witness_partition(cert, w) for w in structural_finest_witnesses(cert)))


def _phase_system(cert, kernel):
    # Reduce each column modulo H; residue coordinates give scalar linear equations.
    if any(not _included((_sub(a, b, cert.p) for a, b in
                          zip(op.left_linear, op.right_linear)), kernel, cert.p)
           or not _included((_apply(op.left_linear, h, cert.p) for h in kernel),
                            kernel, cert.p) for op in cert.extras):
        return None
    equations = []
    for op in cert.extras:
        columns = [reduce_coset(_sub(c, e, cert.p), kernel, cert.p)
                   for c, e in zip(op.left_linear, _units(cert.r))]
        rhs = reduce_coset(_sub(op.right_constant, op.left_constant, cert.p), kernel, cert.p)
        equations.extend(tuple(c[i] for c in columns) + (rhs[i],) for i in range(cert.r))
    return _solve(equations, cert.r, cert.p)


def _vectors_in_basis(basis, r, p):
    for coefficients in product(range(p), repeat=len(basis)):
        v = (0,) * r
        for k, b in zip(coefficients, basis):
            v = _add_multiple(v, b, k, p)
        yield v


@dataclass(frozen=True)
class AffineView:
    """Exact target H, admissible phase coset, and displayed labels on each side."""
    cert: Certificate
    kernel: tuple
    phase_origin: tuple
    phase_space: tuple
    left_unanchored: tuple
    right_unanchored: tuple
    left_anchored: tuple
    right_anchored: tuple
    _initial_partners: dict
    _anchored_partners: dict

    @classmethod
    def build(cls, cert, kernel):
        checked = tuple(tuple(row) for row in kernel)
        if any(len(row) != cert.r for row in checked):
            raise ValueError("kernel vector has the wrong number of coordinates")
        kernel = _basis(checked, cert.r, cert.p)
        system = _phase_system(cert, kernel)
        if system is None:
            raise ValueError("this kernel does not give a common target type")
        origin, space = system
        la = tuple(reduce_coset(x, kernel, cert.p) for x in cert.left_coords)
        ra = tuple(reduce_coset(y, kernel, cert.p) for y in cert.right_coords)
        lu = tuple(reduce_coset(x, space, cert.p) for x in cert.left_coords)
        ru = tuple(reduce_coset(_add(y, origin, cert.p), space, cert.p)
                   for y in cert.right_coords)
        def index(labels):
            groups = defaultdict(list)
            for j, label in enumerate(labels):
                groups[label].append(j)
            return {label: tuple(states) for label, states in groups.items()}
        return cls(cert, kernel, origin, space, lu, ru, la, ra, index(ru), index(ra))

    @property
    def phase_count(self):
        return self.cert.p ** (len(self.phase_space) - len(self.kernel))

    def target_shifts(self):
        """All simultaneous target automorphisms, as translation vectors."""
        quotient = _basis((reduce_coset(w, self.kernel, self.cert.p)
                           for w in self.phase_space), self.cert.r, self.cert.p)
        yield from _vectors_in_basis(quotient, self.cert.r, self.cert.p)

    def witnesses(self):
        origin = reduce_coset(self.phase_origin, self.kernel, self.cert.p)
        for displacement in self.target_shifts():
            yield Witness(self.kernel, _add(origin, displacement, self.cert.p))

    def start(self):
        return AnchorSelection(self, None)


@dataclass(frozen=True)
class AnchorSelection:
    """None phase means all admissible phases; an accepted pair determines one phase."""
    view: AffineView
    phase: tuple | None

    @property
    def remaining(self):
        """Number of retained classes under simultaneous target isomorphism."""
        return self.view.phase_count if self.phase is None else 1

    @property
    def literal_count(self):
        """Number of retained map pairs to the fixed quotient with its vector labels."""
        return self.remaining * self.view.phase_count

    def witnesses(self):
        if self.phase is None:
            yield from self.view.witnesses()
        else:
            yield Witness(self.view.kernel, self.phase)

    def literal_maps(self):
        """Materialize only on request; yield (left-map, right-map) as tuples of labels."""
        p = self.view.cert.p
        for witness in self.witnesses():
            for t in self.view.target_shifts():
                right_shift = _add(t, witness.phase, p)
                yield (tuple(_add(x, t, p) for x in self.view.left_anchored),
                       tuple(_add(y, right_shift, p) for y in self.view.right_anchored))

    def _left_label(self, left):
        if type(left) is not int or not 0 <= left < len(self.view.left_anchored):
            raise ValueError("left row index out of range")
        if self.phase is None:
            return self.view.left_unanchored[left]
        return _sub(self.view.left_anchored[left], self.phase, self.view.cert.p)

    def _right_label(self, right):
        if type(right) is not int or not 0 <= right < len(self.view.right_anchored):
            raise ValueError("right row index out of range")
        labels = self.view.right_unanchored if self.phase is None else self.view.right_anchored
        return labels[right]

    def _mark_space(self):
        return self.view.phase_space if self.phase is None else self.view.kernel

    @property
    def mark_bits(self):
        """Sharp fixed-width one-way cost for testing a new pair."""
        label_count = self.view.cert.p ** (self.view.cert.r - len(self._mark_space()))
        return (label_count - 1).bit_length()

    def _pack(self, label):
        pivots = {next(i for i, value in enumerate(row) if value)
                  for row in self._mark_space()}
        token = 0
        for i, digit in enumerate(label):
            if i not in pivots:
                token = self.view.cert.p * token + digit
        return token

    def left_mark(self, left):
        return self._pack(self._left_label(left))

    def right_mark(self, right):
        return self._pack(self._right_label(right))

    def possible(self, left, right):
        return self._left_label(left) == self._right_label(right)

    def partners(self, left):
        index = self.view._initial_partners if self.phase is None else self.view._anchored_partners
        return index[self._left_label(left)]

    def forced(self, left, right):
        return self.possible(left, right) and self.remaining == 1

    def retain(self, left, right):
        if not self.possible(left, right):
            return None
        if self.phase is not None:
            return self
        delta = _sub(self.view.left_anchored[left], self.view.right_anchored[right],
                     self.view.cert.p)
        return AnchorSelection(self.view, delta)


def structural_partitions(cert):
    """All witnessed common partitions, by small-case subspace enumeration."""
    partitions = []
    for kernel in _subspaces(cert.r, cert.p):
        if _phase_system(cert, kernel) is None:
            continue
        view = AffineView.build(cert, kernel)
        partitions.extend(witness_partition(cert, w) for w in view.witnesses())
    return tuple(sorted(partitions))


def family(p, k=1):
    """Build raw p^(2k+1)-state examples; k=1 uses four named commands for every p."""
    if p < 2 or any(p % d == 0 for d in range(2, isqrt(p) + 1)) or k < 1:
        raise ValueError("p must be prime and k positive")
    r = 2 * k + 1
    points = tuple(product(range(p), repeat=r))
    indices = {point: i for i, point in enumerate(points)}
    width = len(str(r))
    commands = tuple(f't{i:0{width}d}' for i in range(r)) + ('f',)
    translations = tuple(tuple(indices[_add(x, e, p)] for x in points) for e in _units(r))
    def raw(side, z_shift):
        def f(x):
            u, v, z = x[:k], x[k:2*k], x[-1]
            return _add(u, v, p) + v + ((z + z_shift) % p,)
        return Model(tuple(f'{side}{i}' for i in range(len(points))), commands,
                     translations + (tuple(indices[f(x)] for x in points),))
    return raw('a', 0), raw('b', -1)
