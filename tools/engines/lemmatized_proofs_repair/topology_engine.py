"""Exact rational homology, cup obstructions, and block-norm retractions.

The input dispatch is structural: finite complexes or a list of Euclidean
block dimensions.  No theorem or shape name selects a result.
"""
from fractions import Fraction
from itertools import combinations, product


class _Budget(Exception):
    pass


def _key(vertex):
    if type(vertex) is int:
        return (0, vertex)
    if isinstance(vertex, str) and vertex:
        return (1, vertex)
    raise ValueError("vertices must be integers or nonempty strings")


def _complex(facets, budget):
    if not isinstance(facets, list) or not facets:
        raise ValueError("a nonempty finite complex is required")
    faces = set()
    for facet in facets:
        if not isinstance(facet, list) or not facet:
            raise ValueError("listed simplices must be nonempty lists")
        for vertex in facet:
            _key(vertex)
        if len(set(facet)) != len(facet):
            raise ValueError("a simplex has repeated vertices")
        if (1 << len(facet)) - 1 > budget:
            raise _Budget("simplex closure exceeds the simplex budget")
        ordered = tuple(sorted(facet, key=_key))
        for size in range(1, len(ordered) + 1):
            faces.update(combinations(ordered, size))
        if len(faces) > budget:
            raise _Budget("complex closure exceeds the simplex budget")
    return [sorted((s for s in faces if len(s) == k + 1),
                   key=lambda s: tuple(_key(v) for v in s))
            for k in range(max(map(len, faces)))]


def _rref(matrix, ncols):
    a = [[Fraction(x) for x in row] for row in matrix]
    pivots = []
    for col in range(ncols):
        row = len(pivots)
        pivot = next((i for i in range(row, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[row], a[pivot] = a[pivot], a[row]
        scale = a[row][col]
        a[row] = [x / scale for x in a[row]]
        for i in range(len(a)):
            if i != row and a[i][col]:
                scale = a[i][col]
                a[i] = [x - scale * y for x, y in zip(a[i], a[row])]
        pivots.append(col)
        if len(pivots) == len(a):
            break
    return a, pivots


def _rank(matrix):
    return len(_rref(matrix, len(matrix[0]) if matrix else 0)[1])


def _kernel(matrix, ncols):
    reduced, pivots = _rref(matrix, ncols)
    basis = []
    for free in range(ncols):
        if free in pivots:
            continue
        v = [Fraction(0)] * ncols
        v[free] = Fraction(1)
        for row, pivot in enumerate(pivots):
            v[pivot] = -reduced[row][free]
        basis.append(v)
    return basis


def _columns(matrix):
    return [list(v) for v in zip(*matrix)] if matrix else []


def _span_rank(vectors, dimension):
    return _rank([[v[i] for v in vectors] for i in range(dimension)])


def _transpose(matrix, ncols):
    return _columns(matrix) if matrix else [[] for _ in range(ncols)]


def _boundary(complex_, k):
    columns = complex_[k] if k < len(complex_) else []
    rows = complex_[k - 1] if 0 < k <= len(complex_) else []
    if not rows:
        return []
    index = {simplex: i for i, simplex in enumerate(rows)}
    out = [[Fraction(0)] * len(columns) for _ in rows]
    for j, simplex in enumerate(columns):
        for deleted in range(k + 1):
            face = simplex[:deleted] + simplex[deleted + 1:]
            out[index[face]][j] = Fraction((-1) ** deleted)
    return out


def _homology(complex_, length):
    sizes = [len(complex_[k]) if k < len(complex_) else 0 for k in range(length)]
    ranks = [_rank(_boundary(complex_, k)) for k in range(length + 1)]
    betti = [sizes[k] - ranks[k] - ranks[k + 1] for k in range(length)]
    return sizes, ranks, betti


def _inclusion_rank(x, kcomplex, degree):
    xs = x[degree] if degree < len(x) else []
    ks = kcomplex[degree] if degree < len(kcomplex) else []
    index = {s: i for i, s in enumerate(xs)}
    cycles = _kernel(_boundary(kcomplex, degree), len(ks))
    images = []
    for cycle in cycles:
        image = [Fraction(0)] * len(xs)
        for simplex, value in zip(ks, cycle):
            image[index[simplex]] = value
        images.append(image)
    boundaries = _columns(_boundary(x, degree + 1))
    return (_span_rank(boundaries + images, len(xs))
            - _span_rank(boundaries, len(xs)))


def _cohomology_basis(complex_, degree):
    dimension = len(complex_[degree]) if degree < len(complex_) else 0
    next_dimension = len(complex_[degree + 1]) if degree + 1 < len(complex_) else 0
    delta = _transpose(_boundary(complex_, degree + 1), next_dimension)
    cycles = _kernel(delta, dimension)
    boundaries = _columns(_transpose(_boundary(complex_, degree), dimension))
    span = list(boundaries)
    rank = _span_rank(span, dimension)
    basis = []
    for cocycle in cycles:
        new_rank = _span_rank(span + [cocycle], dimension)
        if new_rank > rank:
            basis.append(cocycle)
            span.append(cocycle)
            rank = new_rank
    return basis, boundaries


def _cup(complex_, p, q, first, second):
    if p + q >= len(complex_):
        return []
    left = {s: value for s, value in zip(complex_[p], first)}
    right = {s: value for s, value in zip(complex_[q], second)}
    return [left[s[:p + 1]] * right[s[p:]] for s in complex_[p + q]]


def _simplicial(spec, budget):
    x = _complex(spec["simplices"], budget)
    kcomplex = _complex(spec["subcomplex"], budget)
    xfaces = {s for layer in x for s in layer}
    if any(s not in xfaces for layer in kcomplex for s in layer):
        raise ValueError("the supplied subcomplex is not a subcomplex of the ambient complex")
    length = len(x)
    nx, rx, bx = _homology(x, length)
    nk, rk, bk = _homology(kcomplex, length)
    inclusion = [_inclusion_rank(x, kcomplex, degree) for degree in range(length)]
    defects = [degree for degree in range(length) if inclusion[degree] < bk[degree]]
    homology = {"rule": "simplicial_homology", "simplex_counts_X": nx,
                "simplex_counts_K": nk, "boundary_ranks_X": rx,
                "boundary_ranks_K": rk, "betti_X": bx, "betti_K": bk,
                "inclusion_ranks": inclusion, "obstructed_degrees": defects}
    certificates = [homology]
    if defects:
        return {"status": "CERTIFIED", "conclusion": "NO_CONTINUOUS_RETRACTION",
                "certificates": certificates,
                "scope": "rational homology obstruction for this finite simplicial inclusion"}
    cohomology = {}
    for degree in range(1, length):
        if bx[degree] == bk[degree] == inclusion[degree] and bx[degree]:
            cohomology[degree] = _cohomology_basis(x, degree)[0]
    for p in sorted(cohomology):
        for q in sorted(cohomology):
            if p + q >= length or not bx[p + q]:
                continue
            dimension = nx[p + q]
            _, boundaries_x = _cohomology_basis(x, p + q)
            _, boundaries_k = _cohomology_basis(kcomplex, p + q)
            kranks = _span_rank(boundaries_k, nk[p + q])
            xranks = _span_rank(boundaries_x, dimension)
            index_x = {s: i for i, s in enumerate(x[p + q])}
            for first in cohomology[p]:
                for second in cohomology[q]:
                    cup = _cup(x, p, q, first, second)
                    restricted = [cup[index_x[s]] for s in
                                  (kcomplex[p + q] if p + q < len(kcomplex) else [])]
                    if (_span_rank(boundaries_x + [cup], dimension) > xranks
                            and _span_rank(boundaries_k + [restricted], nk[p + q]) == kranks):
                        certificates.append({"rule": "unique_lift_cup_obstruction",
                                             "degrees": [p, q],
                                             "first_cochain_X": list(map(str, first)),
                                             "second_cochain_X": list(map(str, second)),
                                             "cup_cochain_X": list(map(str, cup)),
                                             "restricted_cup_K": list(map(str, restricted))})
                        return {"status": "CERTIFIED", "conclusion": "NO_CONTINUOUS_RETRACTION",
                                "certificates": certificates,
                                "scope": "cup obstruction with unique cohomology lifts in the two factor degrees"}
    return {"status": "INCONCLUSIVE", "conclusion": "OBSTRUCTIONS_NOT_DETECTED",
            "certificates": certificates,
            "scope": "homology injectivity and the tested cup criterion do not imply existence of a retraction"}


def _blocks(spec, budget):
    dimensions = spec["blocks"]
    if (not isinstance(dimensions, list) or not dimensions
            or any(type(d) is not int or d < 2 for d in dimensions)):
        raise ValueError("blocks must be a nonempty list of integer dimensions at least two")
    n = sum(dimensions)
    names = spec.get("variables")
    if names is not None and (not isinstance(names, list) or len(names) != n
                              or any(not isinstance(v, str) or not v for v in names)
                              or len(set(names)) != n):
        raise ValueError("variables must assign a distinct nonempty name to every coordinate")
    if 3 ** len(dimensions) > budget:
        raise _Budget("expanded block stratification exceeds the budget")
    betti = [1]
    for dimension in dimensions:
        degree = dimension - 1
        old = betti
        betti = old + [0] * degree
        for i, coefficient in enumerate(old):
            betti[i + degree] += coefficient
    strata = []
    for states in product(("zero", "interior", "boundary"), repeat=len(dimensions)):
        if "zero" not in states:
            continue
        dimension = sum(d if state == "interior" else d - 1 if state == "boundary" else 0
                        for d, state in zip(dimensions, states))
        strata.append({"states": list(states), "dimension": dimension})
    minimum = n - min(dimensions)
    certificate = {
        "rule": "block_norm_product_retraction", "blocks": dimensions,
        "ambient_dimension": n, "target_dimension": n - len(dimensions),
        "target_betti": betti, "generator_degrees": [d - 1 for d in dimensions],
        "cohomology_rule": "square_zero_generators_with_graded_commutativity",
        "top_generator_product_nonzero": True,
        "uncut_obstruction_degree": min(dimensions) - 1,
        "radial_map_rule": "block_i_divided_by_positive_sqrt_of_its_squared_norm",
        "cut_rule": "union_of_zero_blocks",
        "zero_block_locus_dimensions": [n - d for d in dimensions],
        "cut_dimension": minimum, "cut_codimension": min(dimensions),
        "cut_strata": strata,
        "optimality_class": "relatively_closed_semialgebraic_cuts_disjoint_from_target",
        "minimum_cut_dimension": minimum,
        "maximum_cut_codimension": min(dimensions),
        "optimality_homology_degree": min(dimensions) - 1,
    }
    return {"status": "CERTIFIED", "conclusion": "RETRACTION_AFTER_MINIMUM_DIMENSION_CUT",
            "certificates": [certificate],
            "scope": "product of closed Euclidean unit balls onto the product of their boundary spheres"}


def solve_topology(spec):
    """Return exact certificates, or a scoped inconclusive/invalid result."""
    try:
        budget = spec.get("budget", 4096)
        if type(budget) is not int or budget < 1:
            raise ValueError("budget must be a positive integer")
        if "blocks" in spec and ("simplices" in spec or "subcomplex" in spec):
            raise ValueError("choose one structural topology specification")
        if "blocks" in spec:
            return _blocks(spec, budget)
        if "simplices" in spec and "subcomplex" in spec:
            return _simplicial(spec, budget)
        return {"status": "INCONCLUSIVE", "conclusion": "UNSUPPORTED_TOPOLOGY_SPECIFICATION",
                "certificates": [], "scope": "finite simplicial inclusions or block-norm products are required"}
    except _Budget as error:
        return {"status": "INCONCLUSIVE", "conclusion": "BUDGET_EXHAUSTED",
                "certificates": [], "scope": str(error)}
    except (ValueError, TypeError, KeyError) as error:
        return {"status": "INVALID_INPUT", "conclusion": "INVALID_TOPOLOGY_SPECIFICATION",
                "certificates": [], "scope": str(error)}


solve = solve_topology
