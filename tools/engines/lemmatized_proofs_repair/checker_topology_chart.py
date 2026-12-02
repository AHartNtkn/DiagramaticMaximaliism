"""Independent verification of topology and affine-grid certificates.

This file imports arithmetic from checker_math only.  In particular, it does
not call either synthesizer, their parsing helpers, or their search routines.
"""
from fractions import Fraction
from itertools import combinations, product

if __package__:
    from .checker_math import need, q, matrix_rank, nullspace, transpose
else:
    from checker_math import need, q, matrix_rank, nullspace, transpose


def _vertex_order(vertex):
    need(type(vertex) is int or (isinstance(vertex, str) and vertex), "invalid simplicial vertex")
    return (0, vertex) if type(vertex) is int else (1, vertex)


def _faces(listed):
    need(isinstance(listed, list) and listed, "nonempty complex required")
    all_faces = set()
    for simplex in listed:
        need(isinstance(simplex, list) and simplex, "invalid listed simplex")
        ordered = tuple(sorted(simplex, key=_vertex_order))
        need(len(set(ordered)) == len(ordered), "repeated simplex vertex")
        for size in range(1, len(ordered) + 1):
            for face in combinations(ordered, size):
                all_faces.add(face)
    layers = {}
    for face in all_faces:
        layers.setdefault(len(face) - 1, []).append(face)
    for layer in layers.values():
        layer.sort(key=lambda face: tuple(_vertex_order(v) for v in face))
    return layers


def _incidence(layers, degree):
    faces, simplices = layers.get(degree - 1, []), layers.get(degree, [])
    matrix = []
    for face in faces:
        row = []
        for simplex in simplices:
            coefficient = sum((-1) ** j for j in range(len(simplex))
                              if simplex[:j] + simplex[j + 1:] == face)
            row.append(Fraction(coefficient))
        matrix.append(row)
    return matrix


def _verify_homology(spec, certificate):
    x, k = _faces(spec["simplices"]), _faces(spec["subcomplex"])
    need(all(simplex in x.get(degree, []) for degree, layer in k.items() for simplex in layer),
         "input is not a subcomplex inclusion")
    length = max(x) + 1
    nx = [len(x.get(i, [])) for i in range(length)]
    nk = [len(k.get(i, [])) for i in range(length)]
    dx = [_incidence(x, i) for i in range(length + 1)]
    dk = [_incidence(k, i) for i in range(length + 1)]
    rx, rk = list(map(matrix_rank, dx)), list(map(matrix_rank, dk))
    bx = [nx[i] - rx[i] - rx[i + 1] for i in range(length)]
    bk = [nk[i] - rk[i] - rk[i + 1] for i in range(length)]
    inclusion = []
    for degree in range(length):
        cycle_images = []
        for cycle in nullspace(dk[degree], nk[degree]):
            values = dict(zip(k.get(degree, []), cycle))
            cycle_images.append([values.get(simplex, Fraction(0)) for simplex in x[degree]])
        boundaries = transpose(dx[degree + 1], nx[degree + 1] if degree + 1 < length else 0)
        inclusion.append(matrix_rank(boundaries + cycle_images) - matrix_rank(boundaries))
    expected = {"simplex_counts_X": nx, "simplex_counts_K": nk,
                "boundary_ranks_X": rx, "boundary_ranks_K": rk,
                "betti_X": bx, "betti_K": bk, "inclusion_ranks": inclusion,
                "obstructed_degrees": [i for i in range(length) if inclusion[i] < bk[i]]}
    for name, value in expected.items():
        need(certificate.get(name) == value, "incorrect homology field: " + name)
    return x, k, dx, dk, bx, bk, inclusion, expected["obstructed_degrees"]


def _verify_cup(certificate, data):
    x, k, dx, dk, bx, bk, inclusion, unused_defects = data
    degrees = certificate["degrees"]
    need(isinstance(degrees, list) and len(degrees) == 2
         and all(type(d) is int and d > 0 for d in degrees), "invalid cup degrees")
    p, r = degrees
    need(p + r < len(bx), "cup degree exceeds the complex dimension")
    need(bx[p] == bk[p] == inclusion[p] and bx[r] == bk[r] == inclusion[r],
         "cohomology lifts are not unique in both degrees")
    first = list(map(q, certificate["first_cochain_X"]))
    second = list(map(q, certificate["second_cochain_X"]))
    need(len(first) == len(x[p]) and len(second) == len(x[r]), "wrong cochain dimension")
    for degree, cochain in ((p, first), (r, second)):
        for boundary in transpose(dx[degree + 1], len(x.get(degree + 1, []))):
            need(sum(a * b for a, b in zip(cochain, boundary)) == 0, "cup input is not a cocycle")
    first_values, second_values = dict(zip(x[p], first)), dict(zip(x[r], second))
    values = [first_values[s[:p + 1]] * second_values[s[p:]] for s in x[p + r]]
    need(list(map(q, certificate["cup_cochain_X"])) == values, "incorrect Alexander-Whitney product")
    cup_values = dict(zip(x[p + r], values))
    restriction = [cup_values[s] for s in k.get(p + r, [])]
    need(list(map(q, certificate["restricted_cup_K"])) == restriction, "incorrect cup restriction")
    need(matrix_rank(dx[p + r] + [values]) > matrix_rank(dx[p + r]),
         "the ambient cup class vanishes")
    need(matrix_rank(dk[p + r] + [restriction]) == matrix_rank(dk[p + r]),
         "the restricted cup class does not vanish")


def _verify_blocks(spec, certificate):
    dimensions = spec["blocks"]
    need(isinstance(dimensions, list) and dimensions
         and all(type(d) is int and d >= 2 for d in dimensions), "invalid block dimensions")
    n, top = sum(dimensions), sum(d - 1 for d in dimensions)
    if "variables" in spec:
        names = spec["variables"]
        need(isinstance(names, list) and len(names) == n and len(set(names)) == n
             and all(isinstance(name, str) and name for name in names), "invalid coordinate names")
    betti = [0] * (top + 1)
    for subset in product((False, True), repeat=len(dimensions)):
        betti[sum(d - 1 for d, selected in zip(dimensions, subset) if selected)] += 1
    strata = []
    for states in product(("zero", "interior", "boundary"), repeat=len(dimensions)):
        if any(state == "zero" for state in states):
            dimension = sum({"zero": 0, "interior": d, "boundary": d - 1}[state]
                            for d, state in zip(dimensions, states))
            strata.append({"states": list(states), "dimension": dimension})
    expected = {
        "blocks": dimensions, "ambient_dimension": n, "target_dimension": top,
        "target_betti": betti, "generator_degrees": [d - 1 for d in dimensions],
        "cohomology_rule": "square_zero_generators_with_graded_commutativity",
        "top_generator_product_nonzero": True,
        "uncut_obstruction_degree": min(dimensions) - 1,
        "radial_map_rule": "block_i_divided_by_positive_sqrt_of_its_squared_norm",
        "cut_rule": "union_of_zero_blocks",
        "zero_block_locus_dimensions": [n - d for d in dimensions],
        "cut_dimension": n - min(dimensions), "cut_codimension": min(dimensions),
        "cut_strata": strata,
        "optimality_class": "relatively_closed_semialgebraic_cuts_disjoint_from_target",
        "minimum_cut_dimension": n - min(dimensions),
        "maximum_cut_codimension": min(dimensions),
        "optimality_homology_degree": min(dimensions) - 1,
    }
    for name, value in expected.items():
        need(certificate.get(name) == value, "incorrect block theorem field: " + name)


def check_topology(spec, result):
    """Verify every mathematical topology claim; return None on success."""
    certificates = result.get("certificates", [])
    if not certificates:
        need(result.get("status") in ("INCONCLUSIVE", "INVALID_INPUT"),
             "certified topology result has no certificate")
        return None
    if "blocks" in spec:
        need(len(certificates) == 1 and certificates[0]["rule"] == "block_norm_product_retraction",
             "wrong block theorem certificate")
        _verify_blocks(spec, certificates[0])
        need(result["status"] == "CERTIFIED"
             and result["conclusion"] == "RETRACTION_AFTER_MINIMUM_DIMENSION_CUT",
             "incorrect block conclusion")
        return None
    need(certificates[0]["rule"] == "simplicial_homology", "homology computation is missing")
    data = _verify_homology(spec, certificates[0])
    obstructed = bool(data[-1])
    for certificate in certificates[1:]:
        need(certificate["rule"] == "unique_lift_cup_obstruction", "unsupported topology certificate")
        _verify_cup(certificate, data)
        obstructed = True
    need(result["status"] == ("CERTIFIED" if obstructed else "INCONCLUSIVE"),
         "unsupported topology status")
    need(result["conclusion"] == ("NO_CONTINUOUS_RETRACTION" if obstructed else "OBSTRUCTIONS_NOT_DETECTED"),
         "unsupported topology conclusion")
    return None


def _read_pair(values):
    need(isinstance(values, list) and len(values) == 2, "two coordinates required")
    return list(map(q, values))


def _labels_equal(first, second):
    return type(first) is type(second) and first == second


def check_chart(spec, result):
    """Check exact viewport support, all task cells, margins, and Pareto order."""
    if result.get("status") == "INVALID_INPUT":
        need(not result.get("candidates") and not result.get("certificates"),
             "invalid result carries unchecked chart claims")
        return None
    matrix = [_read_pair(row) for row in spec["matrix"]]
    need(len(matrix) == 2 and matrix[0][1] == matrix[1][0], "symmetric matrix required")
    a, b, c = matrix[0][0], matrix[0][1], matrix[1][1]
    determinant = a * c - b * b
    need(a > 0 and determinant > 0, "quadratic matrix is not positive definite")
    center = _read_pair(spec.get("center", [0, 0]))
    widths, steps = _read_pair(spec["half_widths"]), _read_pair(spec["steps"])
    need(all(x > 0 for x in widths + steps), "invalid viewport or grid step")
    counts_q = [2 * h / step for h, step in zip(widths, steps)]
    need(all(v.denominator == 1 for v in counts_q), "nonintegral grid cell count")
    counts = [v.numerator for v in counts_q]
    offsets = [[x - y for x, y in zip(_read_pair(point), center)] for point in spec["points"]]
    labels = spec["labels"]
    need(offsets and len(labels) == len(offsets) and all(type(v) in (str, int) for v in labels),
         "invalid task labels")
    values = [a * x * x + 2 * b * x * y + c * y * y for x, y in offsets]
    need(list(map(q, result["point_quadratic_values"])) == values, "incorrect task quadratic values")
    if "variables" in spec:
        need(isinstance(spec["variables"], list) and len(spec["variables"]) == 2
             and len(set(spec["variables"])) == 2
             and all(isinstance(v, str) and v for v in spec["variables"]), "invalid coordinate names")
    diagonal_status = "INCONCLUSIVE"
    need(len(result.get("certificates", [])) <= 1, "duplicated diagonal decisions")
    for certificate in result.get("certificates", []):
        need(counts == [2, 2] and certificate["counts"] == counts,
             "the sign-cell diagonal theorem requires two central cells per axis")
        cells = [[int(v >= 0) for v in p] for p in offsets]
        if certificate["rule"] == "central_grid_diagonal_obstruction":
            pair = certificate["pair"]
            need(isinstance(pair, list) and len(pair) == 2
                 and all(type(i) is int and 0 <= i < len(offsets) for i in pair)
                 and pair[0] != pair[1], "invalid diagonal obstruction pair")
            i, j = pair
            need(not _labels_equal(labels[i], labels[j]) and cells[i] == cells[j]
                 and certificate["cell"] == cells[i], "no universal diagonal collision for this pair")
            diagonal_status = "OBSTRUCTED"
        elif certificate["rule"] == "central_grid_diagonal_feasibility":
            need(certificate["cells"] == cells
                 and all(_labels_equal(labels[i], labels[j]) or cells[i] != cells[j]
                         for i, j in combinations(range(len(offsets)), 2)),
                 "diagonal cells do not separate the labels")
            diagonal_status = "CERTIFIED"
        else:
            raise ValueError("unsupported diagonal certificate")
    need(result["diagonal_status"] == diagonal_status, "incorrect diagonal status")
    costs = []
    for candidate in result.get("candidates", []):
        rows = [_read_pair(row) for row in candidate["matrix"]]
        need(len(rows) == 2, "chart matrix must have two rows")
        (u, v), (w, z) = rows
        det = u * z - v * w
        need(bool(det), "singular affine chart")
        support = [(c * r * r - 2 * b * r * s + a * s * s) / determinant for r, s in rows]
        need(list(map(q, candidate["row_support_squared"])) == support, "incorrect ellipsoid support")
        radii = _read_pair(candidate["row_radius_bounds"])
        need(all(radius >= 0 and radius * radius >= value and radius <= width
                 for radius, value, width in zip(radii, support, widths)), "uncertified viewport radius")
        transformed = [[r * x + s * y for r, s in rows] for x, y in offsets]
        need([_read_pair(point) for point in candidate["transformed_points"]] == transformed,
             "incorrect transformed task points")
        need(all(abs(value) <= width for point in transformed for value, width in zip(point, widths)),
             "task point lies outside the viewport")
        cells = [[min((value + width) // step, count - 1)
                  for value, width, step, count in zip(point, widths, steps, counts)]
                 for point in transformed]
        need(candidate["cells"] == cells, "incorrect grid cells")
        need(all(_labels_equal(labels[i], labels[j]) or cells[i] != cells[j]
                 for i, j in combinations(range(len(labels)), 2)), "affine task-label collision")
        clearance = min(min(value + width - cell * step, (cell + 1) * step - value - width)
                        for point, index in zip(transformed, cells)
                        for value, width, step, cell in zip(point, widths, steps, index))
        viewport_clearance = min(width - max(radius, max(abs(point[i]) for point in transformed))
                                 for i, (width, radius) in enumerate(zip(widths, radii)))
        conorm = abs(det) / max(abs(z) + abs(v), abs(w) + abs(u))
        need(q(candidate["grid_margin"]) == clearance, "incorrect finite-task grid clearance")
        need(q(candidate["viewport_margin"]) == viewport_clearance, "incorrect viewport clearance bound")
        need(q(candidate["conorm_inf"]) == conorm, "incorrect infinity co-norm")
        changed = int(rows != [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]])
        cost = [Fraction(changed), -conorm, -clearance]
        need(list(map(q, candidate["cost"])) == cost, "incorrect affine Pareto cost")
        costs.append(cost)
    frontier = []
    for i, current in enumerate(costs):
        dominated = any(all(a <= b for a, b in zip(other, current))
                        and any(a < b for a, b in zip(other, current)) for other in costs)
        if not dominated:
            frontier.append(i)
    need(result["frontier_indices"] == frontier, "incorrect finite catalogue Pareto frontier")
    need(result["pareto_scope"] == "listed_finite_rational_affine_catalogue", "unbounded Pareto claim")
    if costs:
        need(result["status"] == "CERTIFIED", "verified affine charts have an inconsistent status")
        expected = "STRICT_AFFINE_SEPARATION" if diagonal_status == "OBSTRUCTED" else "AFFINE_GRID_CHART_FOUND"
        need(result["conclusion"] == expected, "incorrect affine conclusion")
    else:
        need(result["status"] == "INCONCLUSIVE" and result["conclusion"] == "NO_AFFINE_CHART_FOUND",
             "finite affine search failure is not a universal obstruction")
    return None
