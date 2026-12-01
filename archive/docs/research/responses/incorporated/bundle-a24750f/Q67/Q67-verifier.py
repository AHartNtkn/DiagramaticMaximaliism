#!/usr/bin/env python3
"""Q67: standalone exact certificate verifier, Python standard library only.
See PROOFS.md for universal proofs and exact native-interface assumptions.
"""


"""Exact Q67 foundation controls; only Python standard-library dependencies.

The public interface is f_cases() and f_analyze(spec). No expected-answer field
is read. Rational values are returned as integer-or-fraction strings.
"""

import itertools as f_itertools
import json as f_json
import math as f_math
from fractions import Fraction as f_Fraction


def f_rat(value):
    if isinstance(value, bool):
        raise ValueError("Booleans are not rational coordinates")
    if isinstance(value, (int, str, f_Fraction)):
        return f_Fraction(value)
    raise ValueError("Rational inputs must be integer or fraction strings")


def f_rational_json(value):
    value = f_Fraction(value)
    return str(value.numerator) if value.denominator == 1 else str(value)


def f_rank(rows):
    if not rows:
        return 0
    matrix = [[f_rat(value) for value in row] for row in rows]
    width = len(matrix[0])
    if any(len(row) != width for row in matrix):
        raise ValueError("Ragged matrix")
    pivot_row = 0
    for column in range(width):
        pivot = next((i for i in range(pivot_row, len(matrix))
                      if matrix[i][column] != 0), None)
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        divisor = matrix[pivot_row][column]
        matrix[pivot_row] = [entry / divisor for entry in matrix[pivot_row]]
        for i in range(len(matrix)):
            if i != pivot_row and matrix[i][column] != 0:
                multiple = matrix[i][column]
                matrix[i] = [left - multiple * right
                             for left, right in zip(matrix[i], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def f_linear_solution(rows, values):
    """Return one rational solution, or None; free variables are set to zero."""
    if not rows or len(rows) != len(values):
        raise ValueError("A nonempty system with one RHS per row is required")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("Ragged linear system")
    matrix = [[f_rat(x) for x in row] + [f_rat(y)]
              for row, y in zip(rows, values)]
    pivot_row = 0
    pivots = []
    for column in range(width):
        pivot = next((i for i in range(pivot_row, len(matrix))
                      if matrix[i][column] != 0), None)
        if pivot is None:
            continue
        matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
        divisor = matrix[pivot_row][column]
        matrix[pivot_row] = [entry / divisor for entry in matrix[pivot_row]]
        for i in range(len(matrix)):
            if i != pivot_row and matrix[i][column] != 0:
                multiple = matrix[i][column]
                matrix[i] = [left - multiple * right
                             for left, right in zip(matrix[i], matrix[pivot_row])]
        pivots.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    for row in matrix:
        if all(entry == 0 for entry in row[:width]) and row[width] != 0:
            return None
    solution = [f_Fraction(0) for _ in range(width)]
    for i, column in enumerate(pivots):
        solution[column] = matrix[i][width]
    if any(sum(f_rat(a) * b for a, b in zip(row, solution)) != f_rat(value)
           for row, value in zip(rows, values)):
        raise AssertionError("Internal linear-solution failure")
    return solution


def f_affine_map(source, target):
    if len(source) != len(target) or not source:
        raise ValueError("Affine source and target need matching nonempty state lists")
    rows = [[1] + list(point) for point in source]
    target_dimension = len(target[0])
    coefficients = []
    for column in range(target_dimension):
        solution = f_linear_solution(rows, [point[column] for point in target])
        if solution is None:
            return None
        coefficients.append(solution)
    for source_point, target_point in zip(source, target):
        image = [sum(a * b for a, b in zip(coefficient, [1] + list(source_point)))
                 for coefficient in coefficients]
        if image != list(target_point):
            raise AssertionError("Affine map does not have the claimed state action")
    return coefficients


def f_chain_analysis(spec):
    placements = spec.get("placements")
    if not isinstance(placements, list) or not placements:
        raise ValueError("placements must be a nonempty list")
    states = len(placements[0])
    if states < 1:
        raise ValueError("The chain must be nonempty")
    normalized = []
    dimensions = []
    native_identity_checks = 0
    for placement in placements:
        if len(placement) != states or not isinstance(placement[0], list):
            raise ValueError("Every placement must encode the same chain")
        dimension = len(placement[0])
        points = [tuple(f_rat(value) for value in point) for point in placement]
        if any(len(point) != dimension for point in points):
            raise ValueError("Ragged placement")
        if len(set(points)) != states:
            raise ValueError("Exact preparation is not injective")
        for i in range(states):
            for j in range(states):
                coordinate_leq = all(a <= b for a, b in zip(points[i], points[j]))
                if coordinate_leq != (i <= j):
                    raise ValueError("Placement does not reflect the semantic chain")
                native_meet = tuple(min(a, b) for a, b in zip(points[i], points[j]))
                native_join = tuple(max(a, b) for a, b in zip(points[i], points[j]))
                if native_meet != points[min(i, j)] or native_join != points[max(i, j)]:
                    raise AssertionError("Native min/max does not commute with preparation")
                native_identity_checks += 2
        for a, b, c in f_itertools.product(points, repeat=3):
            meet_ab = tuple(min(x, y) for x, y in zip(a, b))
            join_ab = tuple(max(x, y) for x, y in zip(a, b))
            meet_bc = tuple(min(x, y) for x, y in zip(b, c))
            join_bc = tuple(max(x, y) for x, y in zip(b, c))
            equations = [
                (tuple(min(x, y) for x, y in zip(meet_ab, c)),
                 tuple(min(x, y) for x, y in zip(a, meet_bc))),
                (tuple(max(x, y) for x, y in zip(join_ab, c)),
                 tuple(max(x, y) for x, y in zip(a, join_bc))),
                (tuple(min(x, y) for x, y in zip(a, join_bc)),
                 tuple(max(min(x, y), min(x, z)) for x, y, z in zip(a, b, c))),
                (tuple(max(x, y) for x, y in zip(a, meet_bc)),
                 tuple(min(max(x, y), max(x, z)) for x, y, z in zip(a, b, c))),
                (tuple(min(x, max(x, y)) for x, y in zip(a, b)), a),
                (tuple(max(x, min(x, y)) for x, y in zip(a, b)), a),
            ]
            if any(left != right for left, right in equations):
                raise AssertionError("A native lattice identity failed")
            native_identity_checks += len(equations)
        dimensions.append(f_rank([[1] + list(point) for point in points]) - 1)
        normalized.append(points)
    arrows = []
    coefficient_certificates = []
    for source in normalized:
        arrow_row = []
        certificate_row = []
        for target in normalized:
            coefficients = f_affine_map(source, target)
            arrow_row.append(coefficients is not None)
            certificate_row.append(None if coefficients is None else
                                   [[f_rational_json(value) for value in row]
                                    for row in coefficients])
        arrows.append(arrow_row)
        coefficient_certificates.append(certificate_row)
    minimum_dimension = 0 if states == 1 else 1
    minimum_indices = [i for i, value in enumerate(dimensions)
                       if value == minimum_dimension]
    incomparable = [[i, j] for i, j in f_itertools.combinations(minimum_indices, 2)
                    if not arrows[i][j] and not arrows[j][i]]
    return {
        "kind": "affine_chain",
        "states": states,
        "affine_dimensions": dimensions,
        "minimum_dimension": minimum_dimension,
        "global_initial_dimension": states - 1,
        "globally_initial_placements": [i for i, value in enumerate(dimensions)
                                        if value == states - 1],
        "affine_arrows": arrows,
        "affine_map_coefficients": coefficient_certificates,
        "incomparable_minimum_pairs": incomparable,
        "exact_round_trips": True,
        "native_identity_checks": native_identity_checks,
    }


def f_xor_analysis(spec):
    rank = spec.get("rank", 2)
    if type(rank) is not int or not 1 <= rank <= 3:
        raise ValueError("Exhaustive XOR controls support ranks 1 through 3")
    if spec.get("surjective_coordinates", True) is not True:
        raise ValueError("This native class requires informative, onto coordinates")
    states = list(f_itertools.product((0, 1), repeat=rank))
    index = {state: i for i, state in enumerate(states)}
    operation = [[index[tuple(x ^ y for x, y in zip(a, b))] for b in states]
                 for a in states]
    all_functions = 0
    homomorphisms = []
    for function in f_itertools.product((0, 1), repeat=len(states)):
        all_functions += 1
        if function[0] != 0:
            continue
        if all(function[operation[i][j]] == (function[i] ^ function[j])
               for i in range(len(states)) for j in range(len(states))):
            homomorphisms.append(function)
    informative = [function for function in homomorphisms if set(function) == {0, 1}]
    kernels = [[[i, j] for i in range(len(states)) for j in range(len(states))
                if function[i] == function[j]] for function in informative]
    separating = []
    for size in range(1, len(informative) + 1):
        for family in f_itertools.combinations(range(len(informative)), size):
            images = [tuple(informative[column][i] for column in family)
                      for i in range(len(states))]
            injective = len(set(images)) == len(states)
            diagonal_intersection = all(
                (all(informative[column][i] == informative[column][j]
                     for column in family)) == (i == j)
                for i in range(len(states)) for j in range(len(states)))
            if injective != diagonal_intersection:
                raise AssertionError("Congruence criterion disagrees with direct injection")
            if injective:
                separating.append(family)
    if not separating:
        raise AssertionError("Boolean vector coordinates should separate source states")
    minimum = min(map(len, separating))
    minimal = [family for family in separating if len(family) == minimum]
    full = tuple(range(len(informative)))
    presentations = minimal + ([] if full in minimal else [full])
    arrows = []
    witnesses = []
    checked_coordinate_maps = 0
    for source_family in presentations:
        source_images = [tuple(informative[column][i] for column in source_family)
                         for i in range(len(states))]
        arrow_row = []
        witness_row = []
        for target_family in presentations:
            target_images = [tuple(informative[column][i] for column in target_family)
                             for i in range(len(states))]
            valid = []
            for selection in f_itertools.product(range(len(source_family)),
                                                repeat=len(target_family)):
                checked_coordinate_maps += 1
                if all(tuple(source_image[column] for column in selection) == target_image
                       for source_image, target_image in zip(source_images, target_images)):
                    valid.append(selection)
            if (len(valid) != 0) != set(target_family).issubset(source_family):
                raise AssertionError("Coordinate factor criterion disagrees with enumeration")
            if len(valid) > 1:
                raise AssertionError("Distinct coordinate functions lost factor uniqueness")
            arrow_row.append(len(valid))
            witness_row.append(None if not valid else list(valid[0]))
        arrows.append(arrow_row)
        witnesses.append(witness_row)
    initial_indices = [i for i, row in enumerate(arrows) if all(count == 1 for count in row)]
    incomparable = [[i, j] for i, j in f_itertools.combinations(range(len(minimal)), 2)
                    if arrows[i][j] == 0 and arrows[j][i] == 0]
    full_images = [tuple(function[i] for function in informative)
                   for i in range(len(states))]
    for i in range(len(states)):
        for j in range(len(states)):
            component_result = tuple(a ^ b for a, b in zip(full_images[i], full_images[j]))
            if component_result != full_images[operation[i][j]]:
                raise AssertionError("Evaluation image is not a native XOR subalgebra")
    return {
        "kind": "xor_coordinates",
        "rank": rank,
        "states": [list(state) for state in states],
        "functions_exhausted": all_functions,
        "homomorphism_count": len(homomorphisms),
        "informative_homomorphisms": [list(function) for function in informative],
        "kernels": kernels,
        "minimum_coordinates": minimum,
        "minimum_families": [list(family) for family in minimal],
        "presentations": [list(family) for family in presentations],
        "coordinate_arrow_counts": arrows,
        "coordinate_arrow_witnesses": witnesses,
        "incomparable_minimum_pairs": incomparable,
        "initial_presentation_indices": initial_indices,
        "initial_coordinates": len(informative),
        "evaluation_image": [list(image) for image in full_images],
        "evaluation_image_size": len(set(full_images)),
        "full_product_size": 2 ** len(informative),
        "coordinate_maps_exhausted": checked_coordinate_maps,
        "kernel_intersection_is_diagonal": True,
        "native_image_closure": True,
    }


def f_profile_cover(spec):
    laws = spec.get("laws")
    profiles = spec.get("profiles")
    if not isinstance(laws, list) or len(set(laws)) != len(laws):
        raise ValueError("laws must be a list of distinct identifiers")
    if len(laws) > 8:
        raise ValueError("Exhaustive profile controls support at most eight packages")
    if not isinstance(profiles, list):
        raise ValueError("profiles must be a list")
    universe = frozenset(laws)
    sets = [frozenset(profile) for profile in profiles]
    if any(not profile.issubset(universe) for profile in sets):
        raise ValueError("A profile refers to an undeclared package")
    minimum = None
    covers = []
    cover_search_counts = []
    for size in range(len(sets) + 1):
        examined = 0
        found = []
        for selection in f_itertools.combinations(range(len(sets)), size):
            examined += 1
            union = frozenset().union(*(sets[i] for i in selection))
            if union == universe:
                found.append(selection)
        cover_search_counts.append(examined)
        if found:
            minimum = size
            covers = found
            break
    hyperedges = [[i for i, profile in enumerate(sets) if law in profile] for law in laws]
    transversals = []
    transversal_minimum = None
    for size in range(len(sets) + 1):
        found = []
        for selection in f_itertools.combinations(range(len(sets)), size):
            selected = set(selection)
            if all(selected.intersection(edge) for edge in hyperedges):
                found.append(selection)
        if found:
            transversal_minimum = size
            transversals = found
            break
    if minimum != transversal_minimum or covers != transversals:
        raise AssertionError("Cover and transversal computations disagree")
    feasible_subsets = {frozenset()}
    for size in range(1, len(laws) + 1):
        for subset in f_itertools.combinations(laws, size):
            subset = frozenset(subset)
            if any(subset.issubset(profile) for profile in sets):
                feasible_subsets.add(subset)
    forbidden = []
    for size in range(1, len(laws) + 1):
        for subset in f_itertools.combinations(laws, size):
            subset = frozenset(subset)
            if (subset not in feasible_subsets and
                    all(subset - {law} in feasible_subsets for law in subset)):
                forbidden.append(subset)
    coloring_minimum = None
    coloring = None
    for colors in range(len(laws) + 1):
        if colors == 0 and laws:
            continue
        for assignment in f_itertools.product(range(colors), repeat=len(laws)):
            if all(len({assignment[laws.index(law)] for law in edge}) > 1
                   for edge in forbidden):
                classes = [frozenset(laws[i] for i in range(len(laws))
                                     if assignment[i] == color) for color in range(colors)]
                if not all(group in feasible_subsets for group in classes):
                    raise AssertionError("Forbidden hyperedges failed to characterize feasibility")
                coloring_minimum = colors
                coloring = list(assignment)
                break
        if coloring_minimum is not None:
            break
    if minimum != coloring_minimum:
        raise AssertionError("Cover and forbidden-hyperedge coloring minima disagree")
    decoded_states = spec.get("decoders", [])
    synchronization = None
    if decoded_states:
        count = len(decoded_states[0])
        target = set(range(count))
        if count == 0 or any(len(decoder) != count or
                             any(type(value) is not int for value in decoder) or
                             set(decoder) != target
                             for decoder in decoded_states):
            raise ValueError("Every finite decoder must biject onto the same nonempty state set")
        sections = [[decoder.index(state) for state in range(count)]
                    for decoder in decoded_states]
        raw_count = count ** len(decoded_states)
        synchronized = []
        for raw in f_itertools.product(range(count), repeat=len(decoded_states)):
            outputs = [decoded_states[i][raw[i]] for i in range(len(decoded_states))]
            if len(set(outputs)) == 1:
                synchronized.append(raw)
                reconstructed = tuple(section[outputs[0]] for section in sections)
                if reconstructed != raw:
                    raise AssertionError("Synchronized exactness failed")
        expected = {tuple(section[state] for section in sections) for state in range(count)}
        if set(synchronized) != expected:
            raise AssertionError("Synchronized coverage failed")
        synchronization = {
            "independent_product_states": raw_count,
            "synchronized_states": [list(raw) for raw in synchronized],
            "semantic_states": count,
            "exact_round_trips": True,
        }
    return {
        "kind": "pane_cover",
        "minimum_panes": minimum,
        "minimum_covers": [list(cover) for cover in covers],
        "requirement_hyperedges": hyperedges,
        "transversal_number": transversal_minimum,
        "minimal_forbidden_law_sets": [[law for law in laws if law in edge]
                                       for edge in forbidden],
        "forbidden_hypergraph_chromatic_number": coloring_minimum,
        "minimum_coloring": coloring,
        "cover_search_counts": cover_search_counts,
        "synchronization": synchronization,
    }


def f_mean_split(spec):
    dimension = spec.get("affine_dimension", 2)
    if type(dimension) is not int or not 1 <= dimension <= 8:
        raise ValueError("Coefficient controls support dimensions 1 through 8")
    unknowns = 2 * dimension * dimension + dimension
    equations = []
    right_sides = []
    for i in range(dimension):
        for j in range(dimension):
            first = i * dimension + j
            second = dimension * dimension + first
            symmetry = [0] * unknowns
            symmetry[first], symmetry[second] = 1, -1
            equations.append(symmetry)
            right_sides.append(0)
            idempotence = [0] * unknowns
            idempotence[first], idempotence[second] = 1, 1
            equations.append(idempotence)
            right_sides.append(int(i == j))
        constant = [0] * unknowns
        constant[2 * dimension * dimension + i] = 1
        equations.append(constant)
        right_sides.append(0)
    rank = f_rank(equations)
    solution = f_linear_solution(equations, right_sides)
    if rank != unknowns or solution is None:
        raise AssertionError("Affine commutative idempotent operation was not uniquely determined")
    first_matrix = [solution[i * dimension:(i + 1) * dimension] for i in range(dimension)]
    second_matrix = [solution[dimension * dimension + i * dimension:
                              dimension * dimension + (i + 1) * dimension]
                     for i in range(dimension)]
    constants = solution[2 * dimension * dimension:]
    midpoint = [[f_Fraction(int(i == j), 2) for j in range(dimension)]
                for i in range(dimension)]
    if first_matrix != midpoint or second_matrix != midpoint or any(constants):
        raise AssertionError("Affine rigidity coefficient solution is incorrect")
    x, y = [f_rat(value) for value in spec.get("states", [1, 4])]
    if x <= 0 or y <= 0:
        raise ValueError("Both semantic inputs must be positive")
    arithmetic = (x + y) / 2
    geometric_squared = x * y
    gap = arithmetic * arithmetic - geometric_squared
    if gap != (x - y) ** 2 / 4:
        raise AssertionError("Arithmetic/geometric separation identity failed")
    numerator_root = f_math.isqrt(geometric_squared.numerator)
    denominator_root = f_math.isqrt(geometric_squared.denominator)
    geometric = None
    if (numerator_root * numerator_root == geometric_squared.numerator and
            denominator_root * denominator_root == geometric_squared.denominator):
        geometric = f_Fraction(numerator_root, denominator_root)
    first_exponent, second_exponent = spec.get("synchronization_exponents", [0, 2])
    if any(type(value) is not int for value in (first_exponent, second_exponent)):
        raise ValueError("Synchronization exponents must be integers")
    if (first_exponent + second_exponent) % 2:
        raise ValueError("Choose exponents with an integral average for an exact rational graph control")
    u_first = f_Fraction(2) ** first_exponent
    u_second = f_Fraction(2) ** second_exponent
    t_mid = f_Fraction(first_exponent + second_exponent, 2)
    u_mid = (u_first + u_second) / 2
    exp_t_mid = f_Fraction(2) ** int(t_mid)
    return {
        "kind": "affine_mean_split",
        "affine_dimension_checked": dimension,
        "coefficient_unknowns": unknowns,
        "coefficient_constraint_rank": rank,
        "unique_native_binary_map": "midpoint",
        "left_matrix": [[f_rational_json(value) for value in row] for row in first_matrix],
        "right_matrix": [[f_rational_json(value) for value in row] for row in second_matrix],
        "constant": [f_rational_json(value) for value in constants],
        "states": [f_rational_json(x), f_rational_json(y)],
        "arithmetic_mean": f_rational_json(arithmetic),
        "geometric_mean": None if geometric is None else f_rational_json(geometric),
        "geometric_mean_squared": f_rational_json(geometric_squared),
        "squared_mean_gap": f_rational_json(gap),
        "supplied_pair_is_obstruction": gap > 0,
        "minimum_panes_for_full_positive_real_subject": 2,
        "synchronized_graph_midpoint": [f_rational_json(t_mid), f_rational_json(u_mid)],
        "exp_of_midpoint_log_coordinate": f_rational_json(exp_t_mid),
        "synchronized_graph_midpoint_is_legal": u_mid == exp_t_mid,
    }


def f_translation_metric_split(spec):
    base = f_rat(spec.get("base", 2))
    scale = f_rat(spec.get("metric_scale", 1))
    if base <= 0 or base == 1 or scale <= 0:
        raise ValueError("Use a positive nonunit base and positive metric unit conversion")
    states = [f_Fraction(1), base, base * base]
    first_norm = scale * abs(base - 1)
    forced_second_norm = 2 * first_norm
    required_second_norm = scale * abs(base * base - 1)
    exponents = spec.get("exponents", [-2, -1, 0, 1, 2])
    if not isinstance(exponents, list) or any(type(exponent) is not int for exponent in exponents):
        raise ValueError("Synchronization probes use integer exponents")
    checks = []
    for first, second in f_itertools.product(exponents, repeat=2):
        left = base ** (first + second)
        right = (base ** first) * (base ** second)
        if left != right:
            raise AssertionError("Multiplicative/logarithmic synchronization identity failed")
        checks.append([first, second, f_rational_json(left)])
    if forced_second_norm == required_second_norm:
        raise AssertionError("Positive nonunit base should witness the obstruction")
    return {
        "kind": "translation_metric_split",
        "states": [f_rational_json(state) for state in states],
        "metric_scale": f_rational_json(scale),
        "first_displacement_norm": f_rational_json(first_norm),
        "group_forced_second_displacement_norm": f_rational_json(forced_second_norm),
        "metric_required_second_displacement_norm": f_rational_json(required_second_norm),
        "single_pane_obstruction": True,
        "minimum_panes": 2,
        "exact_power_synchronization_checks": checks,
    }


def f_order_analysis(spec):
    count = spec.get("states")
    if type(count) is not int or not 1 <= count <= 6:
        raise ValueError("Exact order controls support one through six states")
    relation = [[i == j for j in range(count)] for i in range(count)]
    for edge in spec.get("strict_edges", []):
        if (not isinstance(edge, list) or len(edge) != 2 or
                any(type(vertex) is not int or not 0 <= vertex < count for vertex in edge)):
            raise ValueError("Each strict edge must be a pair of state indices")
        first, second = edge
        if first == second:
            raise ValueError("A strict edge cannot be reflexive")
        relation[first][second] = True
    for middle in range(count):
        for first in range(count):
            for second in range(count):
                relation[first][second] = (relation[first][second] or
                                          (relation[first][middle] and relation[middle][second]))
    if any(i != j and relation[i][j] and relation[j][i]
           for i in range(count) for j in range(count)):
        raise ValueError("Strict input edges contain a directed cycle")
    extensions = []
    ranks = []
    for order in f_itertools.permutations(range(count)):
        position = [0] * count
        for place, state in enumerate(order):
            position[state] = place
        if all(not relation[i][j] or position[i] <= position[j]
               for i in range(count) for j in range(count)):
            extensions.append(order)
            ranks.append(position)
    if not extensions:
        raise AssertionError("A finite acyclic relation has no enumerated linear extension")
    missing_pairs = [(i, j) for i in range(count) for j in range(count) if not relation[i][j]]
    full_mask = (1 << len(missing_pairs)) - 1
    reversal_masks = []
    for position in ranks:
        mask = 0
        for bit, (i, j) in enumerate(missing_pairs):
            if position[i] > position[j]:
                mask |= 1 << bit
        reversal_masks.append(mask)
    minimum = None
    chosen = None
    exhaustive_counts = []
    # R^0 is a one-state ordered set.  The geometric minimum for a singleton
    # is therefore zero, while the conventional positive order dimension is 1.
    first_size = 0 if count == 1 else 1
    for size in range(first_size, min(count, len(extensions)) + 1):
        examined = 0
        for selection in f_itertools.combinations(range(len(extensions)), size):
            examined += 1
            union = 0
            for item in selection:
                union |= reversal_masks[item]
            if union == full_mask:
                minimum, chosen = size, selection
                break
        exhaustive_counts.append(examined)
        if minimum is not None:
            break
    if minimum is None:
        raise AssertionError("Finite poset did not realize within the universal n-coordinate bound")
    coordinates = [[ranks[item][state] + 1 for item in chosen] for state in range(count)]
    comparisons = 0
    for first in range(count):
        for second in range(count):
            native = all(a <= b for a, b in zip(coordinates[first], coordinates[second]))
            if native != relation[first][second]:
                raise AssertionError("Minimum realizer failed coordinate-order reflection")
            comparisons += 1
    return {
        "kind": "order_dimension",
        "states": count,
        "order_relation": relation,
        "linear_extension_count": len(extensions),
        "minimum_dimension": minimum,
        "positive_coordinate_order_dimension": max(1, minimum),
        "minimum_realizer": [list(extensions[item]) for item in chosen],
        "rank_coordinates": coordinates,
        "candidate_families_examined_by_size": exhaustive_counts,
        "native_comparisons_checked": comparisons,
        "exact_order_reflection": True,
    }


def f_cases():
    return [
        {"id": "affine_chain_initial_vs_minimum", "kind": "affine_chain",
         "placements": [[[0], [1], [2]], [[0], [1], [3]], [[0, 0], [1, 0], [1, 1]]]},
        {"id": "xor_native_coordinate_incomparability", "kind": "xor_coordinates",
         "rank": 2, "surjective_coordinates": True},
        {"id": "pane_cover_cycle5", "kind": "pane_cover",
         "laws": ["a", "b", "c", "d", "e"],
         "profiles": [["a", "c"], ["a", "d"], ["b", "d"], ["b", "e"], ["c", "e"]],
         "decoders": [[0, 1, 2], [2, 0, 1], [1, 2, 0]]},
        {"id": "pane_cover_triple_obstruction", "kind": "pane_cover",
         "laws": ["a", "b", "c"], "profiles": [["a", "b"], ["a", "c"], ["b", "c"]]},
        {"id": "affine_arithmetic_geometric_mean_split", "kind": "affine_mean_split",
         "affine_dimension": 3, "states": [1, 4], "synchronization_exponents": [0, 2]},
        {"id": "multiplicative_translation_metric_split", "kind": "translation_metric_split",
         "base": 2, "metric_scale": 1, "exponents": [-2, -1, 0, 1, 2]},
        {"id": "standard_example_s3_order_dimension", "kind": "order_dimension",
         "states": 6, "strict_edges": [[i, 3 + j] for i in range(3) for j in range(3) if i != j]},
    ]


def f_analyze(spec):
    if not isinstance(spec, dict):
        raise ValueError("A case specification must be a JSON dictionary")
    kind = spec.get("kind")
    analyzers = {
        "affine_chain": f_chain_analysis,
        "xor_coordinates": f_xor_analysis,
        "pane_cover": f_profile_cover,
        "affine_mean_split": f_mean_split,
        "translation_metric_split": f_translation_metric_split,
        "order_dimension": f_order_analysis,
    }
    if kind not in analyzers:
        raise ValueError("Unknown foundation case kind: " + str(kind))
    result = analyzers[kind](spec)
    if "id" in spec:
        result["id"] = spec["id"]
    return result


def f_selftest():
    results = [f_analyze(spec) for spec in f_cases()]
    chain, xor, cycle, triple, mean, metric, order = results
    assert chain["affine_dimensions"] == [1, 1, 2]
    assert chain["minimum_dimension"] == 1 and chain["global_initial_dimension"] == 2
    assert chain["affine_arrows"] == [[True, False, False], [False, True, False], [True, True, True]]
    assert chain["incomparable_minimum_pairs"] == [[0, 1]]
    assert xor["functions_exhausted"] == 16 and xor["homomorphism_count"] == 4
    assert xor["minimum_coordinates"] == 2 and xor["initial_coordinates"] == 3
    assert len(xor["minimum_families"]) == 3 and len(xor["incomparable_minimum_pairs"]) == 3
    assert xor["evaluation_image_size"] == 4 and xor["full_product_size"] == 8
    assert cycle["minimum_panes"] == 3 and cycle["transversal_number"] == 3
    assert cycle["forbidden_hypergraph_chromatic_number"] == 3
    assert len(cycle["synchronization"]["synchronized_states"]) == 3
    assert triple["minimum_panes"] == 2
    assert triple["minimal_forbidden_law_sets"] == [["a", "b", "c"]]
    assert mean["coefficient_unknowns"] == mean["coefficient_constraint_rank"] == 21
    assert mean["arithmetic_mean"] == "5/2" and mean["geometric_mean"] == "2"
    assert mean["supplied_pair_is_obstruction"] and not mean["synchronized_graph_midpoint_is_legal"]
    assert metric["group_forced_second_displacement_norm"] == "2"
    assert metric["metric_required_second_displacement_norm"] == "3"
    assert order["minimum_dimension"] == 3 and order["linear_extension_count"] == 48
    mutations = []
    forged_chain = f_cases()[0]
    forged_chain["placements"][1] = [[0], [1], [2]]
    mutations.append(f_analyze(forged_chain)["incomparable_minimum_pairs"] == [])
    forged_split = f_cases()[4]
    forged_split["states"] = [4, 4]
    mutations.append(not f_analyze(forged_split)["supplied_pair_is_obstruction"])
    forged_cover = f_cases()[2]
    forged_cover["profiles"].append(forged_cover["laws"][:])
    mutations.append(f_analyze(forged_cover)["minimum_panes"] == 1)
    forged_order = f_cases()[6]
    forged_order["strict_edges"].extend([[0, 3], [1, 4], [2, 5]])
    mutations.append(f_analyze(forged_order)["minimum_dimension"] == 2)
    for forged in [
        {"kind": "affine_chain", "placements": [[[0], [0], [1]]]},
        {"kind": "pane_cover", "laws": ["a"], "profiles": [["a"]], "decoders": [[0, 0]]},
        {"kind": "order_dimension", "states": 2, "strict_edges": [[0, 1], [1, 0]]},
        {"kind": "translation_metric_split", "base": 1},
        {"kind": "affine_mean_split", "states": [0, 4]},
    ]:
        try:
            f_analyze(forged)
        except ValueError:
            mutations.append(True)
        else:
            mutations.append(False)
    assert all(mutations)
    return {"status": "ok", "cases": len(results), "mutation_checks": len(mutations), "results": results}




"""Exact finite inverse checks. All inputs are formal tables, never subject names."""

import itertools as d_itertools
import math as d_math


def d_int(value, lower=0):
    if type(value) is not int or value < lower:
        raise ValueError("expected an integer at least %s" % lower)
    return value


def d_table(table, size=None):
    if not isinstance(table, list) or not table:
        raise ValueError("a binary operation needs a nonempty square table")
    n = len(table) if size is None else size
    if len(table) != n or any(not isinstance(row, list) or len(row) != n for row in table):
        raise ValueError("binary table has wrong shape")
    if any(type(x) is not int or not 0 <= x < n for row in table for x in row):
        raise ValueError("binary table has an out-of-domain value")
    return n


def d_algebra_data(data):
    n = d_int(data["size"], 1)
    ops = data["operations"]
    if not isinstance(ops, list):
        raise ValueError("operations must be a list")
    seen = set()
    for op in ops:
        symbol = op["symbol"]
        if not isinstance(symbol, str) or symbol in seen:
            raise ValueError("operation symbols must be distinct strings")
        seen.add(symbol)
        arity = d_int(op["arity"])
        values = op["table"]
        if not isinstance(values, list) or len(values) != n ** arity:
            raise ValueError("operation table has wrong arity/shape")
        if any(type(x) is not int or not 0 <= x < n for x in values):
            raise ValueError("operation table value is outside its domain")
    return n, ops


def d_eval(op, args, n):
    index = 0
    for x in args:
        index = index * n + x
    return op["table"][index]


def d_kernel(mapping):
    labels = {}
    return [labels.setdefault(x, len(labels)) for x in mapping]


def d_partitions(n):
    def d_extend(prefix, biggest):
        if len(prefix) == n:
            yield prefix
            return
        for label in range(biggest + 2):
            yield from d_extend(prefix + [label], max(biggest, label))
    yield from d_extend([0], 0)


def d_congruences(data):
    n, ops = d_algebra_data(data)
    result = []
    for partition in d_partitions(n):
        compatible = True
        for op in ops:
            images = {}
            for args in d_itertools.product(range(n), repeat=op["arity"]):
                key = tuple(partition[x] for x in args)
                value = partition[d_eval(op, args, n)]
                if key in images and images[key] != value:
                    compatible = False
                    break
                images[key] = value
            if not compatible:
                break
        if compatible:
            result.append(partition)
    return result


def d_quotient(data, partition):
    n, ops = d_algebra_data(data)
    q = max(partition) + 1
    representatives = [partition.index(i) for i in range(q)]
    qops = []
    for op in ops:
        values = [partition[d_eval(op, tuple(representatives[i] for i in args), n)]
                  for args in d_itertools.product(range(q), repeat=op["arity"])]
        qops.append({"symbol": op["symbol"], "arity": op["arity"], "table": values})
    return {"size": q, "operations": qops}


def d_homomorphisms(source, target):
    n, ops = d_algebra_data(source)
    m, tops = d_algebra_data(target)
    by_name = {op["symbol"]: op for op in tops}
    if {(op["symbol"], op["arity"]) for op in ops} != {(op["symbol"], op["arity"]) for op in tops}:
        raise ValueError("factor and source signatures differ")
    constants = {}
    for op in ops:
        if op["arity"] == 0:
            a, b = op["table"][0], by_name[op["symbol"]]["table"][0]
            if a in constants and constants[a] != b:
                return []
            constants[a] = b
    choices = [[constants[x]] if x in constants else range(m) for x in range(n)]
    result = []
    for mapping in d_itertools.product(*choices):
        good = True
        for op in ops:
            top = by_name[op["symbol"]]
            for args in d_itertools.product(range(n), repeat=op["arity"]):
                if mapping[d_eval(op, args, n)] != d_eval(top, tuple(mapping[x] for x in args), m):
                    good = False
                    break
            if not good:
                break
        if good:
            result.append(list(mapping))
    return result


def d_min_cover(masks, full, costs=None):
    """Exact weighted set cover by dynamic programming over unions."""
    costs = [1] * len(masks) if costs is None else costs
    if full == 0:
        return {"cost": 0, "chosen": []}
    best_for_mask = {}
    for i, mask in enumerate(masks):
        if mask and (mask not in best_for_mask or costs[i] < costs[best_for_mask[mask]]):
            best_for_mask[mask] = i
    reachable = {0: (0, ())}
    for i in best_for_mask.values():
        for state, (cost, chosen) in list(reachable.items()):
            new = state | masks[i]
            candidate = (cost + costs[i], chosen + (i,))
            if new not in reachable or candidate < reachable[new]:
                reachable[new] = candidate
    if full not in reachable:
        return None
    cost, chosen = reachable[full]
    return {"cost": cost, "chosen": list(chosen)}


def d_binary_laws(table):
    n = d_table(table)
    values = set(range(n))
    witnesses = {}
    for a in range(n):
        if set(table[a]) != values and "left_cancellation" not in witnesses:
            for b, c in d_itertools.combinations(range(n), 2):
                if table[a][b] == table[a][c]:
                    witnesses["left_cancellation"] = [a, b, c]
                    break
        if {table[b][a] for b in range(n)} != values and "right_cancellation" not in witnesses:
            for b, c in d_itertools.combinations(range(n), 2):
                if table[b][a] == table[c][a]:
                    witnesses["right_cancellation"] = [b, c, a]
                    break
        if table[a][a] != a and "idempotence" not in witnesses:
            witnesses["idempotence"] = [a, table[a][a]]
        for b in range(n):
            if table[a][b] != table[b][a] and "commutativity" not in witnesses:
                witnesses["commutativity"] = [a, b, table[a][b], table[b][a]]
            for c in range(n):
                left, right = table[table[a][b]][c], table[a][table[b][c]]
                if left != right and "associativity" not in witnesses:
                    witnesses["associativity"] = [a, b, c, left, right]
                left, right = table[table[a][b]][c], table[table[a][c]][table[b][c]]
                if left != right and "right_self_distributivity" not in witnesses:
                    witnesses["right_self_distributivity"] = [a, b, c, left, right]
    identities = [e for e in range(n) if all(table[e][x] == x == table[x][e] for x in range(n))]
    keys = ["left_cancellation", "right_cancellation", "idempotence", "commutativity", "associativity", "right_self_distributivity"]
    return {**{key: key not in witnesses for key in keys}, "two_sided_identities": identities,
            "counterexamples": witnesses}


def d_ring_report(data, roles):
    n, ops = d_algebra_data(data)
    by_name = {op["symbol"]: op for op in ops}
    required = {"add": 2, "mul": 2, "neg": 1, "zero": 0, "one": 0}
    for role, arity in required.items():
        if role not in roles or roles[role] not in by_name or by_name[roles[role]]["arity"] != arity:
            raise ValueError("ring role has missing symbol or wrong arity: " + role)
    add = [by_name[roles["add"]]["table"][i*n:(i+1)*n] for i in range(n)]
    mul = [by_name[roles["mul"]]["table"][i*n:(i+1)*n] for i in range(n)]
    neg = by_name[roles["neg"]]["table"]
    zero, one = by_name[roles["zero"]]["table"][0], by_name[roles["one"]]["table"][0]
    alaws, mlaws = d_binary_laws(add), d_binary_laws(mul)
    failures = []
    for key in ["associativity", "commutativity"]:
        if not alaws[key]:
            failures.append({"law": "add_" + key, "witness": alaws["counterexamples"][key]})
        if not mlaws[key]:
            failures.append({"law": "mul_" + key, "witness": mlaws["counterexamples"][key]})
    for x in range(n):
        if add[zero][x] != x or add[x][zero] != x or add[x][neg[x]] != zero or add[neg[x]][x] != zero:
            failures.append({"law": "additive_group", "witness": [x]})
        if mul[one][x] != x or mul[x][one] != x:
            failures.append({"law": "multiplicative_unit", "witness": [x]})
    for x, y, z in d_itertools.product(range(n), repeat=3):
        if mul[x][add[y][z]] != add[mul[x][y]][mul[x][z]] or mul[add[x][y]][z] != add[mul[x][z]][mul[y][z]]:
            failures.append({"law": "distributivity", "witness": [x, y, z]})
            break
    if failures:
        return {"commutative_unital_ring": False, "failures": failures}
    nilpotents = []
    for x in range(n):
        if x == zero:
            continue
        power, visited, exponent = x, set(), 1
        while power not in visited:
            if power == zero:
                nilpotents.append({"element": x, "exponent": exponent})
                break
            visited.add(power)
            power = mul[power][x]
            exponent += 1
    field = zero != one and all(any(mul[x][y] == one for y in range(n)) for x in range(n) if x != zero)
    return {"commutative_unital_ring": True, "reduced": not nilpotents,
            "field": field, "nonzero_nilpotents": nilpotents,
            "idempotents": [x for x in range(n) if mul[x][x] == x]}


def d_finite_ring_field_product(data, roles, congruences, ring_report):
    """Classify the declared ring reduct, independently of an allowed factor list."""
    n, ops = d_algebra_data(data)
    ring_symbols = set(roles.values())
    ring_ops = [op for op in ops if op["symbol"] in ring_symbols]
    ring_data = {"size": n, "operations": ring_ops}
    extra_symbols = [op["symbol"] for op in ops if op["symbol"] not in ring_symbols]
    ring_congruences = d_congruences(ring_data) if extra_symbols else congruences
    field_quotients = []
    for partition in ring_congruences:
        quotient = d_quotient(ring_data, partition)
        quotient_report = d_ring_report(quotient, roles)
        if quotient_report.get("field"):
            field_quotients.append({"partition": partition, "quotient": quotient})
    coordinates = [tuple(item["partition"][x] for item in field_quotients) for x in range(n)]
    image_size = len(set(coordinates))
    product_size = d_math.prod(item["quotient"]["size"] for item in field_quotients)
    injective = image_size == n
    surjective = image_size == product_size
    if injective != ring_report["reduced"] or not surjective:
        raise AssertionError("finite reduced-ring classification cross-check failed")
    quotient_zeros, quotient_ones = [], []
    for item in field_quotients:
        by_name = {op["symbol"]: op for op in item["quotient"]["operations"]}
        quotient_zeros.append(by_name[roles["zero"]]["table"][0])
        quotient_ones.append(by_name[roles["one"]]["table"][0])
    source_zero = next(op["table"][0] for op in ring_ops if op["symbol"] == roles["zero"])
    zero_fiber = [x for x, coordinate in enumerate(coordinates) if coordinate == tuple(quotient_zeros)]
    nilradical = {source_zero} | {item["element"] for item in ring_report["nonzero_nilpotents"]}
    if set(zero_fiber) != nilradical:
        raise AssertionError("field-quotient kernel and nilpotent enumeration disagree")
    primitive_idempotents = None
    primitive_factor_sizes = None
    if injective and surjective:
        inverse = {coordinate: x for x, coordinate in enumerate(coordinates)}
        primitive_idempotents = []
        for i in range(len(field_quotients)):
            unit_vector = list(quotient_zeros)
            unit_vector[i] = quotient_ones[i]
            primitive_idempotents.append(inverse[tuple(unit_vector)])
        source_ops = {op["symbol"]: op for op in ring_ops}
        add, mul = source_ops[roles["add"]], source_ops[roles["mul"]]
        zero = source_ops[roles["zero"]]["table"][0]
        one = source_ops[roles["one"]]["table"][0]
        total = zero
        for i, element in enumerate(primitive_idempotents):
            if element == zero or d_eval(mul, (element, element), n) != element:
                raise AssertionError("primitive field-factor idempotent is invalid")
            total = d_eval(add, (total, element), n)
            for j, other in enumerate(primitive_idempotents):
                if i != j and d_eval(mul, (element, other), n) != zero:
                    raise AssertionError("field-factor idempotents are not orthogonal")
        if total != one:
            raise AssertionError("field-factor idempotents do not sum to the unit")
        primitive_factor_sizes = [len({d_eval(mul, (element, x), n) for x in range(n)})
                                  for element in primitive_idempotents]
        if primitive_factor_sizes != [item["quotient"]["size"] for item in field_quotients]:
            raise AssertionError("primitive factor and field quotient cardinalities disagree")
    return {"signature": "declared_ring_reduct", "extra_operations_not_claimed": extra_symbols,
            "ring_reduct_congruence_count": len(ring_congruences),
            "field_quotients": field_quotients, "field_quotient_count": len(field_quotients),
            "canonical_coordinates": [list(c) for c in coordinates],
            "canonical_product_cardinality": product_size, "canonical_image_cardinality": image_size,
            "canonical_injective": injective, "canonical_surjective": surjective,
            "canonical_zero_fiber": zero_fiber, "nilradical_equals_canonical_kernel": True,
            "embeds_in_some_field_product": injective,
            "isomorphic_to_field_product": injective and surjective,
            "minimum_field_coordinates": len(field_quotients) if injective else None,
            "primitive_orthogonal_idempotents": primitive_idempotents,
            "primitive_factor_cardinalities": primitive_factor_sizes}


def d_algebra(spec):
    source = spec["source"]
    n, ops = d_algebra_data(source)
    factors = spec.get("allowed_factors", [])
    pairs = list(d_itertools.combinations(range(n), 2))
    full = (1 << len(pairs)) - 1
    homs = []
    masks = []
    for i, factor in enumerate(factors):
        for mapping in d_homomorphisms(source, factor):
            mask = sum(1 << k for k, (x, y) in enumerate(pairs) if mapping[x] != mapping[y])
            homs.append({"factor": i, "mapping": mapping, "kernel": d_kernel(mapping), "separation_mask": mask})
            masks.append(mask)
    optimum = d_min_cover(masks, full)
    total_mask = 0
    for mask in masks:
        total_mask |= mask
    congruences = d_congruences(source)
    record = {"kind": "algebra", "valid": True, "size": n,
              "congruences": [{"partition": p, "quotient": d_quotient(source, p)} for p in congruences],
              "homomorphisms": homs, "coordinate_embedding_exists": optimum is not None,
              "minimum_coordinates": None if optimum is None else optimum["cost"],
              "unseparated_pairs": [list(pair) for k, pair in enumerate(pairs) if not (total_mask >> k) & 1]}
    if optimum is not None:
        chosen = [homs[i] for i in optimum["chosen"]]
        coordinates = [[h["mapping"][x] for h in chosen] for x in range(n)]
        target_size = d_math.prod(factors[h["factor"]]["size"] for h in chosen)
        record["minimum_embedding"] = {"coordinates": coordinates, "maps": chosen,
                                       "full_product_coverage": target_size == n,
                                       "product_cardinality": target_size}
    decompositions = []
    proper = [p for p in congruences if 1 < max(p) + 1 < n]
    for k in range(2, n.bit_length()):
        for family in d_itertools.combinations(proper, k):
            sizes = [max(p) + 1 for p in family]
            if d_math.prod(sizes) != n:
                continue
            coordinates = [tuple(p[x] for p in family) for x in range(n)]
            if len(set(coordinates)) == n:
                decompositions.append({"quotient_sizes": sizes, "partitions": list(family),
                                       "coordinates": [list(x) for x in coordinates]})
    record["nontrivial_product_decompositions"] = decompositions
    full_products = []
    nontrivial_homs = [i for i, h in enumerate(homs) if factors[h["factor"]]["size"] > 1]
    if n == 1:
        full_products.append({"homomorphism_indices": [], "factor_sizes": [], "coordinates": [[]]})
    for k in range(1, n.bit_length()):
        for chosen in d_itertools.combinations(nontrivial_homs, k):
            factor_sizes = [factors[homs[i]["factor"]]["size"] for i in chosen]
            if d_math.prod(factor_sizes) != n:
                continue
            coordinates = [tuple(homs[i]["mapping"][x] for i in chosen) for x in range(n)]
            if len(set(coordinates)) == n:
                full_products.append({"homomorphism_indices": list(chosen), "factor_sizes": factor_sizes,
                                      "coordinates": [list(c) for c in coordinates]})
    record["full_allowed_product_exists"] = bool(full_products)
    record["minimum_full_product_coordinates"] = min((len(p["factor_sizes"]) for p in full_products), default=None)
    record["full_allowed_product_witnesses"] = full_products
    if "ring_roles" in spec:
        source_ring = d_ring_report(source, spec["ring_roles"])
        factor_rings = [d_ring_report(f, spec["ring_roles"]) for f in factors]
        record["source_ring"] = source_ring
        record["factor_rings"] = factor_rings
        record["nilpotent_obstructs_any_reduced_ring_product"] = bool(source_ring.get("nonzero_nilpotents"))
        record["field_product_classification"] = (d_finite_ring_field_product(source, spec["ring_roles"], congruences, source_ring)
                                                  if source_ring["commutative_unital_ring"] else
                                                  {"applicable": False, "reason": "declared ring reduct is not a commutative unital ring"})
    return record


def d_graph(spec):
    n = d_int(spec["size"], 1)
    edges, seen = [], set()
    for edge in spec["edges"]:
        if not isinstance(edge, list) or len(edge) != 2:
            raise ValueError("each edge must be a pair")
        a, b = edge
        if type(a) is not int or type(b) is not int or not 0 <= a < n or not 0 <= b < n or a == b:
            raise ValueError("graph must be simple and have in-domain vertices")
        pair = tuple(sorted(edge))
        if pair in seen:
            raise ValueError("duplicate undirected edge")
        seen.add(pair)
        edges.append(pair)
    adjacent = [[] for _ in range(n)]
    for a, b in edges:
        adjacent[a].append(b)
        adjacent[b].append(a)
    distances = []
    for source in range(n):
        dist = [None] * n
        dist[source] = 0
        queue = [source]
        for a in queue:
            for b in adjacent[a]:
                if dist[b] is None:
                    dist[b] = dist[a] + 1
                    queue.append(b)
        distances.append(dist)
    base = {"kind": "graph", "valid": True, "distances": distances}
    if any(x is None for x in distances[0]):
        return {**base, "partial_cube": False, "minimum_dimension": None,
                "obstruction": {"type": "disconnected", "vertices": [0, distances[0].index(None)]}}
    bad_edge = next(((a, b) for a, b in edges if distances[0][a] % 2 == distances[0][b] % 2), None)
    if bad_edge is not None:
        return {**base, "partial_cube": False, "minimum_dimension": None,
                "obstruction": {"type": "not_bipartite", "root": 0, "edge": list(bad_edge),
                                "root_distances": [distances[0][x] for x in bad_edge]}}
    cuts = {}
    convex_failure = None
    all_mask = (1 << n) - 1
    for a, b in edges:
        mask = sum(1 << x for x in range(n) if distances[x][a] < distances[x][b])
        canonical = min(mask, all_mask ^ mask)
        cuts.setdefault(canonical, []).append([a, b])
        for side in (mask, all_mask ^ mask):
            members = [x for x in range(n) if (side >> x) & 1]
            for x, y in d_itertools.combinations(members, 2):
                for z in range(n):
                    if not ((side >> z) & 1) and distances[x][z] + distances[z][y] == distances[x][y]:
                        if convex_failure is None:
                            convex_failure = {"type": "nonconvex_semicube", "edge": [a, b],
                                              "side": members, "geodesic_triple": [x, z, y],
                                              "distances": [distances[x][z], distances[z][y], distances[x][y]]}
    cut_masks = sorted(cuts)
    coordinates = [[(mask >> x) & 1 for mask in cut_masks] for x in range(n)]
    mismatch = None
    for x, y in d_itertools.combinations(range(n), 2):
        hamming = sum(a != b for a, b in zip(coordinates[x], coordinates[y]))
        if hamming != distances[x][y]:
            mismatch = {"vertices": [x, y], "graph_distance": distances[x][y], "hamming_distance": hamming}
            break
    isometric = mismatch is None
    if isometric != (convex_failure is None):
        raise AssertionError("semicube theorem cross-check failed")
    return {**base, "partial_cube": isometric, "minimum_dimension": len(cuts) if isometric else None,
            "cuts": [{"side": [x for x in range(n) if (mask >> x) & 1], "edges": cuts[mask]} for mask in cut_masks],
            "coordinates": coordinates, "obstruction": convex_failure, "distance_mismatch": mismatch}


def d_poset(spec):
    n = d_int(spec["size"], 1)
    pairs = spec["order"]
    if any(not isinstance(p, list) or len(p) != 2 or any(type(x) is not int or not 0 <= x < n for x in p) for p in pairs):
        raise ValueError("order relation has an invalid pair")
    relation = set(map(tuple, pairs))
    if len(relation) != len(pairs):
        raise ValueError("duplicate relation pair")
    if any((x, x) not in relation for x in range(n)):
        raise ValueError("relation is not reflexive")
    if any(x != y and (y, x) in relation for x, y in relation):
        raise ValueError("relation is not antisymmetric")
    if any((x, z) not in relation for x, y in relation for a, z in relation if a == y):
        raise ValueError("relation is not transitive")
    extensions = []
    for permutation in d_itertools.permutations(range(n)):
        ranks = [permutation.index(x) for x in range(n)]
        if all(ranks[x] <= ranks[y] for x, y in relation):
            extensions.append((list(permutation), ranks))
    incomparable = [(x, y) for x in range(n) for y in range(n) if x != y and (x, y) not in relation and (y, x) not in relation]
    masks = [sum(1 << i for i, (x, y) in enumerate(incomparable) if ranks[x] > ranks[y]) for _, ranks in extensions]
    optimum = d_min_cover(masks, (1 << len(incomparable)) - 1)
    chosen = optimum["chosen"] or [0]
    realizer = [extensions[i][0] for i in chosen]
    coordinates = [[extensions[i][1][x] for i in chosen] for x in range(n)]
    reflected = all(((x, y) in relation) == all(a <= b for a, b in zip(coordinates[x], coordinates[y]))
                    for x in range(n) for y in range(n))
    if not reflected:
        raise AssertionError("realizer does not reflect order")
    hasse = [[x, y] for x, y in sorted(relation) if x != y and not any(z != x and z != y and (x, z) in relation and (z, y) in relation for z in range(n))]
    opens = [[x for x in range(n) if (mask >> x) & 1] for mask in range(1 << n)
             if all(not ((mask >> x) & 1) or ((mask >> y) & 1) for x, y in relation)]
    return {"kind": "poset", "valid": True, "dimension": len(chosen), "linear_extension_count": len(extensions),
            "realizer": realizer, "coordinates": coordinates, "hasse_edges": hasse,
            "minimum_coordinate_dimension": 0 if n == 1 else len(chosen),
            "minimum_coordinate_embedding": [[]] if n == 1 else coordinates,
            "alexandrov_open_sets": opens, "hausdorff": len(opens) == 1 << n,
            "dimension_convention": "positive number of chains, including singleton posets"}


def d_group_actions(table, identity):
    n = len(table)
    subgroups = []
    for mask in range(1 << n):
        if not ((mask >> identity) & 1):
            continue
        subset = [x for x in range(n) if (mask >> x) & 1]
        if any(not ((mask >> table[x][y]) & 1) for x in subset for y in subset):
            continue
        cosets = sorted({tuple(sorted(table[g][h] for h in subset)) for g in range(n)})
        coset_index = {coset: i for i, coset in enumerate(cosets)}
        actions = [[coset_index[tuple(sorted(table[g][x] for x in coset))] for coset in cosets] for g in range(n)]
        kernel = [g for g in range(n) if actions[g] == list(range(len(cosets)))]
        separates = sum(1 << g for g in range(n) if g not in kernel)
        subgroups.append({"subgroup": subset, "cosets": [list(c) for c in cosets], "actions": actions,
                          "kernel": kernel, "degree": len(cosets), "separation_mask": separates})
    full = ((1 << n) - 1) ^ (1 << identity)
    optimum = d_min_cover([s["separation_mask"] for s in subgroups], full, [s["degree"] for s in subgroups])
    chosen = [subgroups[i] for i in optimum["chosen"]]
    permutations = [[] for _ in range(n)]
    offset = 0
    for orbit in chosen:
        for g in range(n):
            permutations[g].extend(offset + x for x in orbit["actions"][g])
        offset += orbit["degree"]
    if len({tuple(p) for p in permutations}) != n:
        raise AssertionError("constructed group action is not faithful")
    if any([permutations[g][permutations[h][x]] for x in range(offset)] != permutations[table[g][h]] for g in range(n) for h in range(n)):
        raise AssertionError("constructed group action does not preserve composition")
    return {"minimum_permutation_degree": optimum["cost"], "permutations": permutations,
            "selected_orbits": chosen, "all_subgroup_orbit_options": subgroups}


def d_loop(spec):
    table = spec["table"]
    n = d_table(table)
    laws = d_binary_laws(table)
    latin = laws["left_cancellation"] and laws["right_cancellation"]
    loop = latin and bool(laws["two_sided_identities"])
    group = loop and laws["associativity"]
    net_points = [[x, y, table[x][y]] for x in range(n) for y in range(n)]
    result = {"kind": "loop", "valid": True, "laws": laws, "latin": latin, "loop": loop,
              "three_net_incidence_valid": latin, "three_net_points": net_points,
              "faithful_composition_matching_exists": group,
              "left_translation_matching": table,
              "regular_translation_respects_composition": laws["associativity"]}
    if group:
        result.update(d_group_actions(table, laws["two_sided_identities"][0]))
    else:
        result["minimum_permutation_degree"] = None
    return result


def d_permutation_rows(spec):
    table = spec["table"]
    laws = d_binary_laws(table)
    return {"kind": "permutation_rows", "valid": laws["left_cancellation"], "laws": laws,
            "uniformly_absorbed_laws": ["left_cancellation"],
            "listed_laws_not_uniform": ["right_cancellation", "commutativity", "associativity",
                                        "two_sided_unit", "idempotence", "right_self_distributivity"]}


def d_compositions(total, count):
    if count == 0:
        if total == 0:
            yield ()
        return
    for first in range(total + 1):
        for rest in d_compositions(total - first, count - 1):
            yield (first,) + rest


def d_category_data(spec):
    k = d_int(spec["objects"], 1)
    source, target, identities, comp = spec["source"], spec["target"], spec["identities"], spec["composition"]
    n = len(source)
    if len(target) != n or len(identities) != k or n < k:
        raise ValueError("category sort lengths disagree")
    if any(type(x) is not int or not 0 <= x < k for x in source + target):
        raise ValueError("arrow endpoint outside the object sort")
    if any(type(x) is not int or not 0 <= x < n for x in identities):
        raise ValueError("identity outside arrow sort")
    if len(comp) != n or any(not isinstance(row, list) or len(row) != n for row in comp):
        raise ValueError("composition table has wrong shape")
    for a in range(k):
        if source[identities[a]] != a or target[identities[a]] != a:
            raise ValueError("identity has incorrect endpoints")
    for f in range(n):
        for g in range(n):
            h = comp[f][g]
            if source[f] == target[g]:
                if type(h) is not int or not 0 <= h < n or source[h] != source[g] or target[h] != target[f]:
                    raise ValueError("composable pair has invalid result")
            elif h is not None:
                raise ValueError("noncomposable pair has a defined result")
        if comp[identities[target[f]]][f] != f or comp[f][identities[source[f]]] != f:
            raise ValueError("identity law fails")
    for f, g, h in d_itertools.product(range(n), repeat=3):
        if source[f] == target[g] and source[g] == target[h] and comp[comp[f][g]][h] != comp[f][comp[g][h]]:
            raise ValueError("category associativity fails")
    return k, n, source, target, identities, comp


def d_functor_check(spec, sizes, maps):
    k, n, source, target, identities, comp = d_category_data(spec)
    if len(sizes) != k or any(type(x) is not int or x < 0 for x in sizes) or len(maps) != n:
        return False
    for f in range(n):
        if len(maps[f]) != sizes[source[f]] or any(type(x) is not int or not 0 <= x < sizes[target[f]] for x in maps[f]):
            return False
    if any(maps[identities[a]] != list(range(sizes[a])) for a in range(k)):
        return False
    for f in range(n):
        for g in range(n):
            if f != g and source[f] == source[g] and target[f] == target[g] and maps[f] == maps[g]:
                return False
            if comp[f][g] is not None and [maps[f][x] for x in maps[g]] != maps[comp[f][g]]:
                return False
    return True


def d_faithful_functor_of_sizes(spec, sizes):
    k, n, source, target, identities, comp = d_category_data(spec)
    hom_counts = {(a, b): sum(source[f] == a and target[f] == b for f in range(n)) for a in range(k) for b in range(k)}
    if any(count > sizes[b] ** sizes[a] for (a, b), count in hom_counts.items()):
        return None
    possible = []
    for f in range(n):
        if f in identities:
            possible.append([tuple(range(sizes[source[f]]))])
        else:
            possible.append(list(d_itertools.product(range(sizes[target[f]]), repeat=sizes[source[f]])))
    order = sorted(range(n), key=lambda f: (len(possible[f]), f))
    assigned = {}
    def d_search(index):
        if index == n:
            return [list(assigned[f]) for f in range(n)]
        f = order[index]
        for mapping in possible[f]:
            if any(source[f] == source[g] and target[f] == target[g] and mapping == other for g, other in assigned.items()):
                continue
            assigned[f] = mapping
            good = True
            for a, amap in assigned.items():
                for b, bmap in assigned.items():
                    h = comp[a][b]
                    if h is not None and h in assigned and tuple(amap[x] for x in bmap) != assigned[h]:
                        good = False
                        break
                if not good:
                    break
            if good:
                answer = d_search(index + 1)
                if answer is not None:
                    return answer
            del assigned[f]
        return None
    return d_search(0)


def d_category(spec):
    k, n, source, target, identities, comp = d_category_data(spec)
    generators = spec.get("native_generators", [])
    if not isinstance(generators, list) or any(type(f) is not int or not 0 <= f < n for f in generators):
        raise ValueError("native generators must be in-domain arrow indices")
    incoming = [[f for f in range(n) if target[f] == a] for a in range(k)]
    yoneda_maps = [[incoming[target[f]].index(comp[f][g]) for g in incoming[source[f]]] for f in range(n)]
    sizes = list(map(len, incoming))
    if not d_functor_check(spec, sizes, yoneda_maps):
        raise AssertionError("Yoneda representation verification failed")
    minimum = None
    attempted = []
    for total in range(n + 1):
        for candidate in d_compositions(total, k):
            maps = d_faithful_functor_of_sizes(spec, candidate)
            attempted.append({"sizes": list(candidate), "exists": maps is not None})
            if maps is not None:
                minimum = {"total_elements": total, "sizes": list(candidate), "maps": maps}
                break
        if minimum is not None:
            break
    if minimum is None or not d_functor_check(spec, minimum["sizes"], minimum["maps"]):
        raise AssertionError("finite faithful functor search missed Yoneda upper bound")
    mapped_arrows = [(source[f], target[f], tuple(minimum["maps"][f])) for f in range(n)]
    generated = {mapped_arrows[f] for f in identities + generators}
    while True:
        expanded = set(generated)
        for fsource, ftarget, fvalues in generated:
            for gsource, gtarget, gvalues in generated:
                if fsource == gtarget:
                    expanded.add((gsource, ftarget, tuple(fvalues[x] for x in gvalues)))
        if expanded == generated:
            break
        generated = expanded
    if not generated.issubset(set(mapped_arrows)):
        raise AssertionError("native generated functions escaped a verified functor image")
    return {"kind": "category", "valid": True,
            "defined_compositions": sum(x is not None for row in comp for x in row),
            "yoneda": {"sets_of_incoming_arrows": incoming, "sizes": sizes, "maps": yoneda_maps},
            "minimum_typed_function_realization": minimum, "lower_size_search": attempted,
            "native_generators": list(generators),
            "generated_native_arrow_count": len(generated),
            "generated_native_arrows": [{"source": a, "target": b, "values": list(values)} for a, b, values in sorted(generated)],
            "native_generator_exact_coverage": generated == set(mapped_arrows),
            "native_structural_laws": ["typed_partial_composability", "associativity", "identity"],
            "ground_table_equations_checked": True, "q01_one_copy_glue_ground_realization": n == k}


def d_alexander(spec):
    if ("scalar" in spec) != ("scalar_field" in spec):
        raise ValueError("scalar and scalar_field must be supplied together")
    add, zero, automorphism = spec["addition"], spec["zero"], spec["automorphism"]
    n = d_table(add)
    if type(zero) is not int or not 0 <= zero < n:
        raise ValueError("invalid additive zero")
    laws = d_binary_laws(add)
    if not laws["associativity"] or not laws["commutativity"] or zero not in laws["two_sided_identities"] or not laws["left_cancellation"]:
        raise ValueError("addition is not an abelian group operation")
    if not isinstance(automorphism, list) or len(automorphism) != n or any(type(x) is not int for x in automorphism) or set(automorphism) != set(range(n)):
        raise ValueError("declared automorphism is not a permutation")
    if any(automorphism[add[x][y]] != add[automorphism[x]][automorphism[y]] for x in range(n) for y in range(n)):
        raise ValueError("declared permutation does not preserve addition")
    negatives = [next(y for y in range(n) if add[x][y] == zero) for x in range(n)]
    difference = [add[y][negatives[automorphism[y]]] for y in range(n)]
    table = [[add[automorphism[x]][difference[y]] for y in range(n)] for x in range(n)]
    if "claimed_table" in spec:
        d_table(spec["claimed_table"], n)
        if spec["claimed_table"] != table:
            raise ValueError("claimed quandle table differs from the native Alexander operation")
    qlaws = d_binary_laws(table)
    if not qlaws["idempotence"] or not qlaws["right_cancellation"] or not qlaws["right_self_distributivity"]:
        raise AssertionError("Alexander identities failed")
    result = {"kind": "alexander", "valid": True, "table": table, "laws": qlaws,
              "one_minus_automorphism": difference, "latin": len(set(difference)) == n,
              "uniformly_absorbed_laws": ["idempotence", "right_cancellation", "right_self_distributivity"],
              "native_dimension": None}
    if "scalar_field" in spec:
        field = spec["scalar_field"]
        mul, one = field["multiplication"], field["one"]
        d_table(mul, n)
        if type(one) is not int or not 0 <= one < n:
            raise ValueError("invalid scalar-field multiplicative unit")
        roles = {s: s for s in ("add", "mul", "neg", "zero", "one")}
        field_data = {"size": n, "operations": [
            {"symbol": "add", "arity": 2, "table": [x for row in add for x in row]},
            {"symbol": "mul", "arity": 2, "table": [x for row in mul for x in row]},
            {"symbol": "neg", "arity": 1, "table": negatives},
            {"symbol": "zero", "arity": 0, "table": [zero]},
            {"symbol": "one", "arity": 0, "table": [one]}]}
        report = d_ring_report(field_data, roles)
        scalar = spec["scalar"]
        if type(scalar) is not int or not 0 <= scalar < n or not report.get("field"):
            raise ValueError("declared scalar system is not a field")
        if automorphism != mul[scalar]:
            raise ValueError("automorphism is not multiplication by the declared scalar")
        result["scalar_field_verified"] = report
        characteristic, repeated = 1, one
        while repeated != zero:
            repeated = add[repeated][one]
            characteristic += 1
        span = {zero: ()}
        basis = []
        for vector in range(n):
            if vector in span:
                continue
            basis.append(vector)
            multiples, current = [], zero
            for _ in range(characteristic):
                multiples.append(current)
                current = add[current][vector]
            extended = {}
            for old, coordinates in span.items():
                for coefficient, multiple in enumerate(multiples):
                    element = add[old][multiple]
                    if element in extended:
                        raise AssertionError("selected prime-field basis is dependent")
                    extended[element] = coordinates + (coefficient,)
            span = extended
        coordinates = [list(span[x]) for x in range(n)]
        dimension = len(basis)
        if characteristic ** dimension != n:
            raise AssertionError("prime-field dimension cardinality mismatch")
        result["native_dimension"] = {"field_cardinality": n, "minimum_affine_coordinates": 1,
                                      "lower_bound": "a zero-dimensional vector space has one element",
                                      "prime_field_cardinality": characteristic,
                                      "minimum_prime_field_coordinates": dimension,
                                      "prime_field_basis": basis,
                                      "prime_field_coordinates": coordinates,
                                      "automorphism_matrix_over_prime_field": [[coordinates[automorphism[b]][i] for b in basis] for i in range(dimension)]}
    return result


def d_additive_orders(add, zero):
    n = len(add)
    orders = []
    for x in range(n):
        current, order = x, 1
        while current != zero:
            current = add[current][x]
            order += 1
            if order > n:
                raise AssertionError("a finite additive group element has invalid order")
        orders.append(order)
    return orders


def d_prime_coordinates(add, zero, automorphism):
    """Recover vector coordinates exactly when the additive group is elementary abelian."""
    n = len(add)
    if n == 1:
        return {"exists": True, "characteristic": 2, "minimum_dimension": 0,
                "basis": [], "coordinates": [[]], "automorphism_matrix": [],
                "obstruction": None}
    orders = d_additive_orders(add, zero)
    first = next(x for x in range(n) if x != zero)
    p = orders[first]
    if any(p % divisor == 0 for divisor in range(2, d_math.isqrt(p) + 1)):
        return {"exists": False, "characteristic": None, "minimum_dimension": None,
                "obstruction": {"type": "nonprime_additive_order", "element": first, "order": p},
                "element_orders": orders}
    exceptional = next((x for x in range(n) if x != zero and orders[x] != p), None)
    if exceptional is not None:
        return {"exists": False, "characteristic": None, "minimum_dimension": None,
                "obstruction": {"type": "unequal_nonzero_additive_orders",
                                "elements": [first, exceptional], "orders": [p, orders[exceptional]]},
                "element_orders": orders}
    span, basis = {zero: ()}, []
    for vector in range(n):
        if vector in span:
            continue
        basis.append(vector)
        multiples, current = [], zero
        for _ in range(p):
            multiples.append(current)
            current = add[current][vector]
        extended = {}
        for old, coordinates in span.items():
            for coefficient, multiple in enumerate(multiples):
                element = add[old][multiple]
                if element in extended:
                    raise AssertionError("recovered prime-field basis is dependent")
                extended[element] = coordinates + (coefficient,)
        span = extended
    coordinates = [list(span[x]) for x in range(n)]
    dimension = len(basis)
    if p ** dimension != n:
        raise AssertionError("recovered prime-field coordinates have incorrect cardinality")
    if any(coordinates[add[x][y]] != [(a + b) % p for a, b in zip(coordinates[x], coordinates[y])]
           for x in range(n) for y in range(n)):
        raise AssertionError("recovered coordinates do not preserve addition")
    matrix = [[coordinates[automorphism[b]][i] for b in basis] for i in range(dimension)]
    if any(coordinates[automorphism[x]] != [sum(matrix[i][j] * coordinates[x][j]
                                               for j in range(dimension)) % p
                                          for i in range(dimension)] for x in range(n)):
        raise AssertionError("recovered matrix does not implement the automorphism")
    return {"exists": True, "characteristic": p, "minimum_dimension": dimension,
            "basis": basis, "coordinates": coordinates, "automorphism_matrix": matrix,
            "element_orders": orders, "obstruction": None}


def d_cyclic_coordinates(add, zero, automorphism, source_table):
    """Construct a full product of modular cyclic groups and native residue matrices."""
    n = len(add)
    orders = d_additive_orders(add, zero)

    def decompose(elements):
        if len(elements) == 1:
            return [], [], {zero: []}, []
        generator = min(elements, key=lambda x: (-orders[x], x))
        modulus = orders[generator]
        if any(modulus % orders[x] for x in elements):
            raise AssertionError("maximum element order does not annihilate the abelian subgroup")
        multiples, current = [], zero
        for _ in range(modulus):
            multiples.append(current)
            current = add[current][generator]
        residue = {x: i for i, x in enumerate(multiples)}
        extensions = []
        while len(residue) < len(elements):
            new_generator = next(x for x in elements if x not in residue)
            current, quotient_order = new_generator, 1
            while current not in residue:
                current = add[current][new_generator]
                quotient_order += 1
                if quotient_order > modulus:
                    raise AssertionError("quotient element order exceeded subgroup exponent")
            target = residue[current]
            image = next((y for y in range(modulus)
                          if (quotient_order * y) % modulus == target), None)
            if image is None:
                raise AssertionError("cyclic retraction extension congruence has no solution")
            old = residue
            residue = {}
            h_multiple = zero
            for coefficient in range(quotient_order):
                for x, value in old.items():
                    extended_element = add[x][h_multiple]
                    if extended_element in residue:
                        raise AssertionError("cosets in the retraction extension overlap")
                    residue[extended_element] = (value + coefficient * image) % modulus
                h_multiple = add[h_multiple][new_generator]
            extensions.append({"adjoined_state": new_generator, "quotient_order": quotient_order,
                               "image_of_multiple": target, "chosen_residue": image,
                               "subgroup_size_before": len(old), "subgroup_size_after": len(residue)})
        if set(residue) != set(elements) or residue[generator] != 1:
            raise AssertionError("constructed cyclic retraction has an incorrect domain or generator image")
        if any(residue[add[x][y]] != (residue[x] + residue[y]) % modulus
               for x in elements for y in elements):
            raise AssertionError("constructed cyclic retraction is not additive")
        kernel = [x for x in elements if residue[x] == 0]
        if len(elements) != modulus * len(kernel):
            raise AssertionError("cyclic splitting cardinality is incorrect")
        tail_moduli, tail_generators, tail_coordinates, tail_stages = decompose(kernel)
        coordinates = {}
        for x in elements:
            residual = add[x][multiples[(-residue[x]) % modulus]]
            coordinates[x] = [residue[x]] + tail_coordinates[residual]
        stage = {"subgroup_states": elements, "generator": generator, "order": modulus,
                 "retraction": [[x, residue[x]] for x in elements], "kernel_states": kernel,
                 "extension_steps": extensions}
        return [modulus] + tail_moduli, [generator] + tail_generators, coordinates, [stage] + tail_stages

    moduli, generators, mapping, stages = decompose(list(range(n)))
    coordinates = [mapping[x] for x in range(n)]
    inverse = {tuple(coordinates[x]): x for x in range(n)}
    if len(inverse) != n or d_math.prod(moduli) != n:
        raise AssertionError("cyclic coordinates are not bijective onto the full product")
    if any(coordinates[add[x][y]] != [(a + b) % m for a, b, m in zip(coordinates[x], coordinates[y], moduli)]
           for x in range(n) for y in range(n)):
        raise AssertionError("cyclic coordinates do not preserve addition")
    negatives = [next(y for y in range(n) if add[x][y] == zero) for x in range(n)]
    difference = [add[x][negatives[automorphism[x]]] for x in range(n)]
    if len(set(difference)) != n:
        raise AssertionError("Latin affine difference map is not a permutation")
    permutations = [automorphism, [automorphism.index(x) for x in range(n)],
                    difference, [difference.index(x) for x in range(n)]]
    matrices = [[[coordinates[permutation[g]][i] for g in generators] for i in range(len(moduli))]
                for permutation in permutations]

    def apply_matrix(matrix, vector):
        return [sum(coefficient * entry for coefficient, entry in zip(row, vector)) % modulus
                for row, modulus in zip(matrix, moduli)]

    for permutation, matrix in zip(permutations, matrices):
        if any(moduli[j] * matrix[i][j] % moduli[i] for i in range(len(moduli)) for j in range(len(moduli))):
            raise AssertionError("residue matrix does not respect cyclic coordinate periods")
        if any(apply_matrix(matrix, coordinates[x]) != coordinates[permutation[x]] for x in range(n)):
            raise AssertionError("native residue matrix differs from its source automorphism")
    for x in range(n):
        for first, second in ((matrices[0], matrices[1]), (matrices[1], matrices[0]),
                              (matrices[2], matrices[3]), (matrices[3], matrices[2])):
            if apply_matrix(first, apply_matrix(second, coordinates[x])) != coordinates[x]:
                raise AssertionError("native residue inverse matrices do not compose to identity")
    for x, y in d_itertools.product(range(n), repeat=2):
        tx, sy = apply_matrix(matrices[0], coordinates[x]), apply_matrix(matrices[2], coordinates[y])
        native = [(a+b) % m for a, b, m in zip(tx, sy, moduli)]
        if native != coordinates[source_table[x][y]]:
            raise AssertionError("native modular operation does not reconstruct the source table")
    decoding = [{"coordinates": list(coordinate), "state": inverse[coordinate]}
                for coordinate in d_itertools.product(*(range(m) for m in moduli))]
    if any(left % right for left, right in zip(moduli, moduli[1:])):
        raise AssertionError("maximal-order splitting did not produce a divisibility chain")
    torsion_certificate = None
    if moduli:
        last = moduli[-1]
        prime = next((p for p in range(2, d_math.isqrt(last) + 1) if last % p == 0), last)
        torsion = []
        for x in range(n):
            multiple = zero
            for _ in range(prime):
                multiple = add[multiple][x]
            if multiple == zero:
                torsion.append(x)
        if len(torsion) != prime ** len(moduli):
            raise AssertionError("prime-torsion count does not certify the cyclic coordinate lower bound")
        torsion_certificate = {"prime": prime, "states": torsion, "cardinality": len(torsion),
                               "maximum_torsion_per_cyclic_coordinate": prime,
                               "forced_coordinate_lower_bound": len(moduli)}
    return {"moduli": moduli, "generators": generators, "coordinates": coordinates,
            "decoding": decoding, "full_product_cardinality": d_math.prod(moduli),
            "factor_count": len(moduli), "coordinate_count_is_claimed_minimum": True,
            "minimum_cyclic_coordinates": len(moduli),
            "invariant_factor_divisibility_verified": True,
            "p_torsion_lower_bound": torsion_certificate,
            "cyclic_splitting_certificates": stages, "automorphism_matrix": matrices[0],
            "automorphism_inverse_matrix": matrices[1], "one_minus_automorphism_matrix": matrices[2],
            "one_minus_automorphism_inverse_matrix": matrices[3], "matrix_periods_verified": True,
            "native_operation_reconstruction_verified": True,
            "native_arithmetic": "coordinatewise addition modulo each modulus; integer residue matrices"}


def d_latin_affine(spec):
    """Complete table-only inverse for the finite Latin Alexander interface."""
    table = spec["table"]
    n = d_table(table)
    origin = spec.get("origin", 0)
    if type(origin) is not int or not 0 <= origin < n:
        raise ValueError("origin must be an in-domain integer state")
    laws = d_binary_laws(table)
    result = {"kind": "latin_affine", "valid": True, "origin": origin,
              "source_laws": laws, "latin_affine_realization_exists": False,
              "prime_field_coordinates": None, "reconstruction_verified": False}
    for law in ("idempotence", "left_cancellation", "right_cancellation"):
        if not laws[law]:
            return {**result, "obstruction": {"law": law, "witness": laws["counterexamples"][law]}}
    right = [table[x][origin] for x in range(n)]
    left = table[origin][:]
    right_inverse = [right.index(x) for x in range(n)]
    left_inverse = [left.index(x) for x in range(n)]
    add = [[table[right_inverse[x]][left_inverse[y]] for y in range(n)] for x in range(n)]
    additive_laws = d_binary_laws(add)
    if origin not in additive_laws["two_sided_identities"] or not additive_laws["left_cancellation"] or not additive_laws["right_cancellation"]:
        raise AssertionError("the pointed principal isotope is not a loop")
    result.update({"recovered_addition": add, "recovered_automorphism": right,
                   "left_translation_at_origin": left,
                   "inverse_right_translation": right_inverse,
                   "inverse_left_translation": left_inverse,
                   "recovered_addition_laws": additive_laws})
    for law in ("commutativity", "associativity"):
        if not additive_laws[law]:
            return {**result, "obstruction": {"law": "addition_" + law,
                                               "witness": additive_laws["counterexamples"][law]}}
    for x, y in d_itertools.product(range(n), repeat=2):
        lhs, rhs = right[add[x][y]], add[right[x]][right[y]]
        if lhs != rhs:
            return {**result, "obstruction": {"law": "automorphism_additivity",
                                               "witness": [x, y, lhs, rhs]}}
    negatives = [next(y for y in range(n) if add[x][y] == origin) for x in range(n)]
    difference = [add[x][negatives[right[x]]] for x in range(n)]
    if difference != left:
        raise AssertionError("idempotence did not force I minus the recovered automorphism")
    reconstructed = [[add[right[x]][difference[y]] for y in range(n)] for x in range(n)]
    if reconstructed != table or not laws["right_self_distributivity"]:
        raise AssertionError("recovered Alexander formula does not reproduce the source")
    return {**result, "latin_affine_realization_exists": True, "obstruction": None,
            "reconstruction_verified": True, "reconstructed_table": reconstructed,
            "one_minus_automorphism": difference,
            "pointed_additive_structure_unique": True,
            "prime_field_coordinates": d_prime_coordinates(add, origin, right),
            "cyclic_coordinates": d_cyclic_coordinates(add, origin, right, table)}


def d_exact_equal(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return set(left) == set(right) and all(d_exact_equal(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(d_exact_equal(a, b) for a, b in zip(left, right))
    return left == right


def d_analyze(spec):
    handlers = {"algebra": d_algebra, "graph": d_graph, "poset": d_poset,
                "loop": d_loop, "permutation_rows": d_permutation_rows,
                "category": d_category, "alexander": d_alexander,
                "latin_affine": d_latin_affine}
    if not isinstance(spec, dict) or spec.get("kind") not in handlers:
        raise ValueError("unknown discrete specification kind")
    result = handlers[spec["kind"]](spec)
    failures = []
    for claim in spec.get("claims", []):
        if set(claim) != {"path", "equals"} or not isinstance(claim["path"], list) or not claim["path"]:
            raise ValueError("claims require a nonempty result path and an exact equals value")
        actual = result
        try:
            for key in claim["path"]:
                if type(actual) is dict:
                    if type(key) is not str:
                        raise KeyError("dictionary keys must be strings")
                elif type(actual) is list:
                    if type(key) is not int or not 0 <= key < len(actual):
                        raise IndexError("array index must be a nonnegative in-domain integer")
                else:
                    raise TypeError("a claim path cannot traverse a scalar")
                actual = actual[key]
        except (KeyError, IndexError, TypeError):
            failures.append({"path": claim["path"], "error": "unknown result path"})
            continue
        if not d_exact_equal(actual, claim["equals"]):
            failures.append({"path": claim["path"], "claimed": claim["equals"], "computed": actual})
    result["claims_verified"] = not failures
    result["claim_failures"] = failures
    return result


def d_modular_ring(n):
    return {"size": n, "operations": [
        {"symbol": "add", "arity": 2, "table": [(x+y) % n for x in range(n) for y in range(n)]},
        {"symbol": "mul", "arity": 2, "table": [(x*y) % n for x in range(n) for y in range(n)]},
        {"symbol": "neg", "arity": 1, "table": [(-x) % n for x in range(n)]},
        {"symbol": "zero", "arity": 0, "table": [0]},
        {"symbol": "one", "arity": 0, "table": [1 % n]}]}


def d_cases():
    roles = {s: s for s in ("add", "mul", "neg", "zero", "one")}
    loop5 = [[0,1,2,3,4],[1,0,3,4,2],[2,3,4,0,1],[3,4,1,2,0],[4,2,0,1,3]]
    circle = [[x,x] for x in range(4)] + [[x,y] for x in [0,1] for y in [2,3]]
    category = {"kind": "category", "objects": 2,
                "source": [0,1,1,0,0], "target": [0,1,0,1,0], "identities": [0,1],
                "native_generators": [2,3],
                "composition": [[0,None,2,None,4], [None,1,None,3,None],
                                [None,2,None,4,None], [3,None,1,None,3],
                                [4,None,2,None,4]]}
    return [
        {"id": "Z6_CRT", "kind": "algebra", "source": d_modular_ring(6),
         "allowed_factors": [d_modular_ring(2), d_modular_ring(3)], "ring_roles": roles,
         "claims": [{"path": ["minimum_coordinates"], "equals": 2},
                    {"path": ["field_product_classification", "minimum_field_coordinates"], "equals": 2},
                    {"path": ["minimum_embedding", "full_product_coverage"], "equals": True}]},
        {"id": "Z4_reduced_factor_obstruction", "kind": "algebra", "source": d_modular_ring(4),
         "allowed_factors": [d_modular_ring(2), d_modular_ring(3)], "ring_roles": roles,
         "claims": [{"path": ["coordinate_embedding_exists"], "equals": False},
                    {"path": ["field_product_classification", "minimum_field_coordinates"], "equals": None},
                    {"path": ["nilpotent_obstructs_any_reduced_ring_product"], "equals": True}]},
        {"id": "Z4_native_factor", "kind": "algebra", "source": d_modular_ring(4),
         "allowed_factors": [d_modular_ring(4)], "ring_roles": roles,
         "claims": [{"path": ["minimum_coordinates"], "equals": 1}]},
        {"id": "cyclic_loop_5", "kind": "loop", "table": [[(x+y)%5 for y in range(5)] for x in range(5)],
         "claims": [{"path": ["minimum_permutation_degree"], "equals": 5},
                    {"path": ["faithful_composition_matching_exists"], "equals": True}]},
        {"id": "nonassociative_loop_5", "kind": "loop", "table": loop5,
         "claims": [{"path": ["three_net_incidence_valid"], "equals": True},
                    {"path": ["faithful_composition_matching_exists"], "equals": False}]},
        {"id": "finite_circle_order", "kind": "poset", "size": 4, "order": circle,
         "claims": [{"path": ["dimension"], "equals": 2}, {"path": ["hausdorff"], "equals": False}]},
        {"id": "circle_hasse_metric", "kind": "graph", "size": 4,
         "edges": [[x,y] for x in [0,1] for y in [2,3]],
         "claims": [{"path": ["partial_cube"], "equals": True}, {"path": ["minimum_dimension"], "equals": 2}]},
        {"id": "cycle_6", "kind": "graph", "size": 6, "edges": [[x,(x+1)%6] for x in range(6)],
         "claims": [{"path": ["minimum_dimension"], "equals": 3}]},
        {"id": "K23_not_partial_cube", "kind": "graph", "size": 5,
         "edges": [[x,y] for x in [0,1] for y in [2,3,4]],
         "claims": [{"path": ["partial_cube"], "equals": False}]},
        {"id": "triangle_not_partial_cube", "kind": "graph", "size": 3, "edges": [[0,1],[1,2],[2,0]],
         "claims": [{"path": ["partial_cube"], "equals": False}]},
        {"id": "split_retraction", **category,
         "claims": [{"path": ["minimum_typed_function_realization", "total_elements"], "equals": 3},
                    {"path": ["defined_compositions"], "equals": 13},
                    {"path": ["generated_native_arrow_count"], "equals": 5},
                    {"path": ["native_generator_exact_coverage"], "equals": True},
                    {"path": ["q01_one_copy_glue_ground_realization"], "equals": False}]},
        {"id": "tetrahedral_alexander", "kind": "alexander", "addition": [[x^y for y in range(4)] for x in range(4)],
         "zero": 0, "automorphism": [0,2,3,1], "scalar": 2,
         "scalar_field": {"multiplication": [[0,0,0,0],[0,1,2,3],[0,2,3,1],[0,3,1,2]], "one": 1},
         "claimed_table": [[0,3,1,2],[2,1,3,0],[3,0,2,1],[1,2,0,3]],
         "claims": [{"path": ["laws", "right_self_distributivity"], "equals": True},
                    {"path": ["native_dimension", "minimum_affine_coordinates"], "equals": 1}]},
        {"id": "permutation_row_countercode", "kind": "permutation_rows", "table": [[1,0],[1,0]],
         "claims": [{"path": ["valid"], "equals": True},
                    {"path": ["laws", "right_cancellation"], "equals": False},
                    {"path": ["laws", "right_self_distributivity"], "equals": False}]},
        {"id": "tetrahedral_table_inverse", "kind": "latin_affine", "origin": 0,
         "table": [[0,3,1,2],[2,1,3,0],[3,0,2,1],[1,2,0,3]],
         "claims": [{"path": ["latin_affine_realization_exists"], "equals": True},
                    {"path": ["recovered_automorphism"], "equals": [0,2,3,1]},
                    {"path": ["prime_field_coordinates", "minimum_dimension"], "equals": 2}]},
        {"id": "nonaffine_idempotent_latin", "kind": "latin_affine", "origin": 0,
         "table": [[0,2,1,4,3],[3,1,4,2,0],[4,3,2,0,1],[1,4,0,3,2],[2,0,3,1,4]],
         "claims": [{"path": ["source_laws", "idempotence"], "equals": True},
                    {"path": ["latin_affine_realization_exists"], "equals": False},
                    {"path": ["obstruction", "law"], "equals": "addition_commutativity"}]},
        {"id": "cyclic_nine_table_inverse", "kind": "latin_affine", "origin": 2,
         "table": [[(2*x-y)%9 for y in range(9)] for x in range(9)],
         "claims": [{"path": ["latin_affine_realization_exists"], "equals": True},
                    {"path": ["prime_field_coordinates", "exists"], "equals": False},
                    {"path": ["cyclic_coordinates", "moduli"], "equals": [9]},
                    {"path": ["cyclic_coordinates", "minimum_cyclic_coordinates"], "equals": 1},
                    {"path": ["cyclic_coordinates", "automorphism_matrix"], "equals": [[2]]},
                    {"path": ["cyclic_coordinates", "native_operation_reconstruction_verified"], "equals": True}]}
    ]


"""Exact rational/polyhedral and logarithmic certificate routines for Q67."""
from fractions import Fraction as p_F
from itertools import combinations as p_combinations, permutations as p_permutations
from math import gcd as p_gcd


def p_Q(value):
    if isinstance(value, (bool, float)) or not isinstance(value, (int, str, p_F)):
        raise ValueError('Rationals must be integers or exact fraction strings')
    try:
        return p_F(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError('Invalid exact rational') from exc


def p_matrix(rows, allow_empty=False):
    if not isinstance(rows, list) or (not rows and not allow_empty):
        raise ValueError('Expected a nonempty matrix')
    if not rows:
        return []
    if not all(isinstance(r, list) and len(r) == len(rows[0]) for r in rows):
        raise ValueError('Matrix must be rectangular')
    return [[p_Q(x) for x in r] for r in rows]


def p_rref(rows):
    a = [list(map(p_F, row)) for row in rows]
    if not a:
        return a, []
    n = len(a[0])
    pivots, r = [], 0
    for j in range(n):
        pivot = next((i for i in range(r, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        z = a[r][j]
        a[r] = [x / z for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][j]:
                z = a[i][j]
                a[i] = [x - z * y for x, y in zip(a[i], a[r])]
        pivots.append(j)
        r += 1
        if r == len(a):
            break
    return a, pivots


def p_rank(rows):
    return len(p_rref(rows)[1])


def p_affdim(points):
    if not points:
        raise ValueError('Affine dimension requires a nonempty point set')
    return p_rank([[p_F(1)] + list(row) for row in points]) - 1


def p_inverse(a):
    n = len(a)
    if not n or any(len(row) != n for row in a):
        raise ValueError('Inverse requires a square matrix')
    aug = [list(row) + [p_F(i == j) for j in range(n)] for i, row in enumerate(a)]
    red, pivots = p_rref(aug)
    if pivots[:n] != list(range(n)):
        raise ValueError('Singular matrix')
    return [row[n:] for row in red]


def p_affine_report(spec):
    points = p_matrix(spec['points'])
    m, n = len(points), len(points[0])
    rank = p_affdim(points)
    dependency = None
    if rank != m - 1:
        a = [[p_F(1)] * m] + [[points[i][j] for i in range(m)] for j in range(n)]
        red, pivots = p_rref(a)
        free = next(j for j in range(m) if j not in pivots)
        kernel = [p_F(0)] * m
        kernel[free] = 1
        for i, j in enumerate(pivots):
            kernel[j] = -red[i][free]
        total = sum(x for x in kernel if x > 0)
        left = [max(x, p_F(0)) / total for x in kernel]
        right = [max(-x, p_F(0)) / total for x in kernel]
        mean = [sum(left[i] * points[i][j] for i in range(m)) for j in range(n)]
        if mean != [sum(right[i] * points[i][j] for i in range(m)) for j in range(n)]:
            raise ArithmeticError('Invalid affine dependence')
        dependency = {'left_weights':list(map(str, left)), 'right_weights':list(map(str, right)),
                      'same_mean':list(map(str, mean))}
    return {'minimum_mean_dimension':rank, 'minimum_distribution_dimension':m - 1,
            'distribution_readout_injective':rank == m - 1, 'dependence':dependency}


def p_faces_report(spec):
    raw = spec['incidence']
    if not isinstance(raw, list) or not raw or any(not isinstance(r, list) for r in raw):
        raise ValueError('Incidence must have at least one row')
    n, m = len(raw), len(raw[0])
    if any(len(r) != m or any(type(x) is not int or x not in (0, 1) for x in r) for r in raw):
        raise ValueError('Incidence must be rectangular binary data')
    if n > 16 or m > 16:
        raise ValueError('Exhaustive face certificate mode supports at most 16 rows/columns')
    masks = [sum(x << j for j, x in enumerate(row)) for row in raw]
    intents = set(masks)
    closure = set(intents)
    while True:
        expanded = closure | {a & b for a in closure for b in closure}
        if expanded == closure:
            break
        closure = expanded
    full = (1 << m) - 1
    horns, denials = [], []
    for antecedent in range(1 << m):
        supporting = [v for v in masks if v & antecedent == antecedent]
        if not supporting:
            denials.append(antecedent)
        else:
            common = full
            for v in supporting:
                common &= v
            horns.append((antecedent, common))
    horn_models = {t for t in range(1 << m)
                   if all(t & a != a for a in denials)
                   and all(t & a != a or t & b == b for a, b in horns)}
    if closure != horn_models:
        raise ArithmeticError('Horn/face signature disagreement')
    supports = [{i for i in range(n) if raw[i][j]} for j in range(m)]
    if 'slack' in spec:
        slack = p_matrix(spec['slack'])
        if len(slack) != n or len(slack[0]) != m:
            raise ValueError('Slack dimensions disagree with incidence')
    elif all(len(s) in (0, 1, n) for s in supports):
        slack = [[p_F(0 if len(s) == n else 1 if not s else (i - next(iter(s))) ** 2)
                  for s in supports] for i in range(n)]
    else:
        slack = [[p_F(1 - x) for x in row] for row in raw]
    if any((slack[i][j] != 0 if raw[i][j] else slack[i][j] <= 0)
           for i in range(n) for j in range(m)):
        raise ValueError('Slack zeros/strict positive entries disagree with incidence')
    upper = p_affdim(slack)
    lower = int(len(intents) > 1)
    proper = {tuple(sorted(s)) for s in supports if 0 < len(s) < n}
    if len(proper) >= 3:
        lower = max(lower, 2)
    diagonal = {'rows':[], 'columns':[]}
    for k in range(n, 1, -1):
        found = False
        for rows in p_combinations(range(n), k):
            cols = []
            for i in rows:
                j = next((j for j in range(m) if raw[i][j] == 0 and
                          all(raw[l][j] == 1 for l in rows if l != i)), None)
                if j is None:
                    break
                cols.append(j)
            if len(cols) == k:
                diagonal = {'rows':list(rows), 'columns':cols}
                lower = max(lower, k - 1)
                found = True
                break
        if found:
            break
    for t in closure:
        rows = [i for i, v in enumerate(masks) if v & t == t]
        mean = [sum(slack[i][j] for i in rows) / len(rows) for j in range(m)]
        signature = sum((int(mean[j] == 0) << j) for j in range(m))
        if signature != t:
            raise ArithmeticError('Face section is not a right inverse')
    encode = lambda t: [(t >> j) & 1 for j in range(m)]
    return {'face_signatures':sorted(map(encode, closure)),
            'new_signatures':sorted(map(encode, closure - intents)),
            'horn_model_count':len(horn_models), 'original_signature_exclusion':closure == intents,
            'right_inverse_verified':True, 'point_to_signature_injective':upper == 0,
            'slack':[[str(x) for x in row] for row in slack],
            'dimension_lower_bound':lower, 'dimension_upper_bound':upper,
            'minimum_dimension':upper if upper == lower else None,
            'diagonal_minor_certificate':diagonal,
            'distinct_proper_marked_faces':len(proper)}


def p_polymatroid_report(spec):
    values = list(map(p_Q, spec['values']))
    size = len(values)
    if not size or size & (size - 1) or values[0] != 0:
        raise ValueError('Normalized set function requires 2^n values and f(empty)=0')
    n = size.bit_length() - 1
    if n > 8:
        raise ValueError('Exhaustive permutation mode supports n<=8')
    sub_witness, monotone_witness = None, None
    for a in range(size):
        for b in range(size):
            gap = values[a] + values[b] - values[a & b] - values[a | b]
            if gap < 0 and sub_witness is None:
                sub_witness = {'A':a, 'B':b, 'gap':str(gap)}
            if a & b == a and values[a] > values[b] and monotone_witness is None:
                monotone_witness = {'A':a, 'B':b, 'gap':str(values[b] - values[a])}
    result = {'submodular':sub_witness is None, 'monotone':monotone_witness is None,
              'polymatroid':sub_witness is None and monotone_witness is None,
              'submodularity_witness':sub_witness, 'monotonicity_witness':monotone_witness}
    if sub_witness is not None:
        return result
    vertices = set()
    for order in p_permutations(range(n)):
        prefix = 0
        vertex = [p_F(0)] * n
        for i in order:
            enlarged = prefix | (1 << i)
            vertex[i] = values[enlarged] - values[prefix]
            prefix = enlarged
        vertices.add(tuple(vertex))
    points = sorted(vertices)
    for a in range(size):
        if max(sum(v[i] for i in range(n) if a >> i & 1) for v in points) != values[a]:
            raise ArithmeticError('Greedy support recovery failed')
    result.update(greedy_vertices=[[str(x) for x in v] for v in points],
                  base_affine_dimension=p_affdim(points), support_recovered=True)
    return result


def p_polytope_edges(points):
    """All exposed one-dimensional faces, with rational exposure/Farkas proofs."""
    n = len(points[0])
    lines, edges, nonedges = set(), [], []
    for first, second in p_combinations(range(len(points)), 2):
        anchor = points[first]
        direction = [b - a for a, b in zip(anchor, points[second])]
        pivot = next(i for i, value in enumerate(direction) if value)
        on_line = tuple(i for i, point in enumerate(points)
                        if all((point[j] - anchor[j]) * direction[pivot] ==
                               (point[pivot] - anchor[pivot]) * direction[j]
                               for j in range(n)))
        if on_line in lines:
            continue
        lines.add(on_line)
        endpoints = sorted((min(on_line, key=lambda i: points[i][pivot]),
                            max(on_line, key=lambda i: points[i][pivot])))
        a = [direction, [-x for x in direction]]
        b = [0, 0]
        for i, point in enumerate(points):
            if i not in on_line:
                a.append([x - y for x, y in zip(point, anchor)])
                b.append(-1)
        certificate = p_polyhedron_report({'A':a, 'b':b})
        if not certificate['feasible']:
            nonedges.append({'pair':endpoints, 'marked_indices_on_line':list(on_line),
                             'farkas':certificate['farkas']})
            continue
        normal = list(map(p_Q, certificate['point']))
        level = sum(x * y for x, y in zip(normal, anchor))
        exposed = [i for i, point in enumerate(points)
                   if sum(x * y for x, y in zip(normal, point)) == level]
        if exposed != list(on_line):
            raise ArithmeticError('Edge exposure has the wrong equality set')
        u, v = (points[i] for i in endpoints)
        difference = [y - x for x, y in zip(u, v)]
        active = [i for i, value in enumerate(difference) if value]
        root = len(active) == 2 and sum(difference) == 0
        edges.append({'vertex_indices':endpoints,
                      'marked_indices_on_edge':list(on_line),
                      'direction':list(map(str, difference)),
                      'root_direction':root,
                      'root_coordinates':active if root else None,
                      'exposing_normal':list(map(str, normal)),
                      'support_value':str(level)})
    return edges, nonedges


def p_submodular_polytope_report(spec):
    points = sorted(set(map(tuple, p_matrix(spec['points']))))
    n = len(points[0])
    if n > 6 or len(points) > 12:
        raise ValueError('Exact edge/prefix mode supports at most 6 coordinates and 12 distinct marked points')
    totals = [sum(point) for point in points]
    dimension = p_affdim(points)
    result = {'marked_points':[[str(x) for x in point] for point in points],
              'minimum_affine_dimension':dimension,
              'constant_total':len(set(totals)) == 1}
    if not result['constant_total']:
        other = next(i for i, value in enumerate(totals) if value != totals[0])
        result.update(native_submodular_base=False,
                      obstruction={'kind':'unequal_total_sum', 'marked_indices':[0, other],
                                   'totals':[str(totals[0]), str(totals[other])]})
        return result
    values = [max(sum(point[i] for i in range(n) if mask >> i & 1) for point in points)
              for mask in range(1 << n)]
    support = p_polymatroid_report({'values':values})
    witnesses, obstruction = [], None
    for permutation in p_permutations(range(n)):
        prefix, common, masks, maxima = 0, set(range(len(points))), [], []
        for coordinate in permutation:
            prefix |= 1 << coordinate
            maximizing = [i for i, point in enumerate(points)
                          if sum(point[j] for j in range(n) if prefix >> j & 1) == values[prefix]]
            masks.append(prefix)
            maxima.append(maximizing)
            common.intersection_update(maximizing)
        if common:
            witnesses.append({'permutation':list(permutation), 'marked_index':min(common)})
        elif obstruction is None:
            obstruction = {'permutation':list(permutation), 'prefix_masks':masks,
                           'maximizing_marked_indices':maxima, 'common_marked_indices':[]}
    compatible = obstruction is None
    edges, nonedges = p_polytope_edges(points)
    root_edges = all(edge['root_direction'] for edge in edges)
    if compatible != root_edges:
        raise ArithmeticError('Independent prefix and edge characterizations disagree')
    if compatible and not support['submodular']:
        raise ArithmeticError('Prefix geometry did not produce a submodular support function')
    missing = None
    if support['submodular']:
        greedy = [tuple(map(p_Q, point)) for point in support['greedy_vertices']]
        missing = [[str(x) for x in point] for point in greedy if point not in points]
        if compatible != (not missing):
            raise ArithmeticError('Greedy hull equality disagrees with prefix compatibility')
        if compatible and support['base_affine_dimension'] != dimension:
            raise ArithmeticError('Canonical base dimension disagrees with input hull')
    result.update(total_sum=str(totals[0]),
                  native_submodular_base=compatible,
                  support_values=list(map(str, values)),
                  support_function_submodular=support['submodular'],
                  submodularity_witness=support['submodularity_witness'],
                  support_function_monotone=support['monotone'],
                  prefix_compatible=compatible,
                  prefix_witnesses=witnesses,
                  prefix_obstruction=obstruction,
                  edge_directions_are_roots=root_edges,
                  edges=edges, nonedge_certificates=nonedges,
                  canonical_base_equals_input_hull=compatible,
                  missing_canonical_greedy_points=missing)
    return result


def p_factor(number):
    factors, divisor = {}, 2
    while divisor * divisor <= number:
        while number % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            number //= divisor
        divisor = 3 if divisor == 2 else divisor + 2
    if number > 1:
        factors[number] = factors.get(number, 0) + 1
    return factors


def p_log_add(a, b, scale=p_F(1)):
    result = dict(a)
    for prime, coefficient in b.items():
        result[prime] = result.get(prime, p_F(0)) + scale * coefficient
        if not result[prime]:
            del result[prime]
    return result


def p_entropy(probabilities):
    result = {}
    for probability in probabilities:
        if probability:
            for number, sign in [(probability.denominator, 1), (probability.numerator, -1)]:
                for prime, exponent in p_factor(number).items():
                    result = p_log_add(result, {prime:probability * exponent * sign})
    return result


def p_log_sign(form):
    denominator = 1
    for coefficient in form.values():
        denominator = denominator * coefficient.denominator // p_gcd(denominator, coefficient.denominator)
    numerator, divisor = 1, 1
    for prime, coefficient in form.items():
        exponent = int(coefficient * denominator)
        if exponent > 0:
            numerator *= prime ** exponent
        else:
            divisor *= prime ** (-exponent)
    return (numerator > divisor) - (numerator < divisor)


def p_log_json(form):
    return {str(prime):str(coefficient) for prime, coefficient in sorted(form.items())}


def p_venn_inverse():
    matrix = [[p_F(bool(a & b)) for b in range(1, 8)] for a in range(1, 8)]
    inverse = p_inverse(matrix)
    for left, right in ((matrix, inverse), (inverse, matrix)):
        for i in range(7):
            for j in range(7):
                if sum(left[i][k] * right[k][j] for k in range(7)) != int(i == j):
                    raise ArithmeticError('Venn matrix inverse product failed')
    return inverse


def p_entropy_report(spec):
    p = list(map(p_Q, spec['probabilities']))
    if len(p) != 8 or any(x < 0 for x in p) or sum(p) != 1:
        raise ValueError('Binary triple requires eight nonnegative probabilities summing to one')
    h = [{}]
    for mask in range(1, 8):
        marginal = {}
        for assignment, probability in enumerate(p):
            key = assignment & mask
            marginal[key] = marginal.get(key, p_F(0)) + probability
        h.append(p_entropy(marginal.values()))
    inv = p_venn_inverse()
    atoms = []
    for row in inv:
        form = {}
        for coefficient, entropy in zip(row, h[1:]):
            form = p_log_add(form, entropy, coefficient)
        atoms.append(form)
    shannon = True
    for a in range(8):
        for b in range(8):
            sub = p_log_add(p_log_add(h[a], h[b]), p_log_add(h[a & b], h[a | b]), p_F(-1))
            if p_log_sign(sub) < 0:
                shannon = False
            if a & b == a and p_log_sign(p_log_add(h[b], h[a], p_F(-1))) < 0:
                shannon = False
    if not shannon:
        raise ArithmeticError('Computed rational probability violates a Shannon inequality')
    rational_h = all(set(form) <= {2} for form in h)
    rational_atoms = all(set(form) <= {2} for form in atoms)
    return {'entropy_bits':[str(form.get(2, p_F(0))) for form in h[1:]] if rational_h else None,
            'entropy_log2_primes':list(map(p_log_json, h[1:])),
            'venn_atoms_bits':[str(form.get(2, p_F(0))) for form in atoms] if rational_atoms else None,
            'venn_atoms_log2_primes':list(map(p_log_json, atoms)),
            'venn_atom_signs':list(map(p_log_sign, atoms)),
            'nonnegative_venn':all(p_log_sign(form) >= 0 for form in atoms),
            'shannon':True, 'full_probability_dimension':7,
            'probability_face_dimension':sum(x > 0 for x in p) - 1,
            'entropy_decoding_is_probability_injection':False}


def p_entropy_ray_report(spec):
    scale = p_Q(spec['scale'])
    if scale < 0:
        raise ValueError('Entropy-ray scale must be nonnegative')
    h = [0, scale, scale, 2 * scale, scale, 2 * scale, 2 * scale, 2 * scale]
    polymatroid = p_polymatroid_report({'values':[str(x) for x in h]})
    integer = scale.denominator == 1
    return {'scale':str(scale), 'entropy_bits':[str(x) for x in h[1:]],
            'shannon':polymatroid['polymatroid'],
            'finite_valued_entropic':integer, 'binary_entropic':scale in (0, 1),
            'required_alphabet_size':2 ** int(scale) if integer else None,
            'obstruction':None if integer else 'Uniform supports require scale=log2(integer); rational scale is nonintegral'}


def p_shannon_three_report(spec):
    h = list(map(p_Q, spec['entropy']))
    if len(h) != 7:
        raise ValueError('Three-variable entropy vectors have seven coordinates')
    atoms = [sum(a * b for a, b in zip(row, h)) for row in p_venn_inverse()]
    singleton = [atoms[i] for i in (0, 1, 3)]
    pairs = [atoms[i] for i in (2, 4, 5)]
    triple = atoms[6]
    elemental = singleton + pairs + [x + triple for x in pairs]
    valid = min(elemental) >= 0
    result = {'cone_membership':valid, 'venn_atoms_bits':list(map(str, atoms)),
              'elemental_slacks':list(map(str, elemental)), 'cone_affine_dimension':7}
    if not valid:
        result['negative_elemental_index'] = next(i for i, value in enumerate(elemental) if value < 0)
        return result
    xor_weight = max(-triple, p_F(0))
    coefficients = singleton + [x - xor_weight for x in pairs] + [max(triple, p_F(0)), xor_weight]
    atom_rays = []
    for i in (0, 1, 3, 2, 4, 5, 6):
        atom_rays.append([p_F(j == i) for j in range(7)])
    atom_rays.append([p_F(x) for x in (0, 0, 1, 0, 1, 1, -1)])
    if p_rank(atom_rays[:7]) != 7:
        raise ArithmeticError('Shannon cone generators do not span dimension seven')
    if [sum(coefficients[i] * atom_rays[i][j] for i in range(8)) for j in range(7)] != atoms:
        raise ArithmeticError('Shannon cone decomposition failed')
    result['eight_ray_coefficients'] = list(map(str, coefficients))
    result['eight_ray_order'] = ['unique-X','unique-Y','unique-Z','copy-XY','copy-XZ','copy-YZ','copy-XYZ','XOR']
    return result


def p_fm_eliminate(constraints, dimension):
    for a, b, certificate in constraints:
        if not any(a) and b < 0:
            return None, (a, b, certificate)
    if dimension == 0:
        return [], None
    positive = [row for row in constraints if row[0][-1] > 0]
    negative = [row for row in constraints if row[0][-1] < 0]
    reduced = [(a[:-1], b, proof) for a, b, proof in constraints if a[-1] == 0]
    for a, b, proof in positive:
        for c, d, proof2 in negative:
            u, v = -c[-1], a[-1]
            reduced.append(([u * x + v * y for x, y in zip(a[:-1], c[:-1])], u * b + v * d,
                            [u * x + v * y for x, y in zip(proof, proof2)]))
    point, contradiction = p_fm_eliminate(reduced, dimension - 1)
    if contradiction is not None:
        return None, contradiction
    lower, upper = None, None
    for a, b, proof in constraints:
        if a[-1]:
            bound = (b - sum(x * y for x, y in zip(a[:-1], point))) / a[-1]
            if a[-1] < 0:
                lower = bound if lower is None else max(lower, bound)
            else:
                upper = bound if upper is None else min(upper, bound)
    value = p_F(0)
    if lower is not None:
        value = max(value, lower)
    if upper is not None:
        value = min(value, upper)
    if lower is not None and value < lower:
        raise ArithmeticError('Fourier-Motzkin reconstruction failed')
    return point + [value], None


def p_polyhedron_report(spec):
    a = p_matrix(spec['A'], allow_empty=True)
    b = list(map(p_Q, spec['b']))
    m = len(a)
    declared = spec.get('dimension')
    if 'dimension' in spec and (type(declared) is not int or declared < 0):
        raise ValueError('Polyhedron dimension must be a nonnegative integer')
    if not a and declared is None:
        raise ValueError('An empty inequality matrix requires an explicit dimension')
    n = len(a[0]) if a else declared
    if declared is not None and declared != n:
        raise ValueError('Declared dimension disagrees with matrix width')
    if len(b) != m:
        raise ValueError('One bound is required per matrix row')
    constraints = [(row, bound, [p_F(i == j) for j in range(m)]) for i, (row, bound) in enumerate(zip(a, b))]
    point, bad = p_fm_eliminate(constraints, n)
    if bad is None:
        if not all(sum(x * y for x, y in zip(row, point)) <= bound for row, bound in zip(a, b)):
            raise ArithmeticError('Invalid polyhedron witness')
        return {'feasible':True, 'point':list(map(str, point)), 'farkas':None}
    coefficients = bad[2]
    if any(x < 0 for x in coefficients):
        raise ArithmeticError('Negative Farkas multiplier')
    if any(sum(coefficients[i] * a[i][j] for i in range(m)) for j in range(n)):
        raise ArithmeticError('Farkas coefficients do not cancel')
    rhs = sum(x * y for x, y in zip(coefficients, b))
    if rhs >= 0:
        raise ArithmeticError('Farkas certificate is not contradictory')
    return {'feasible':False, 'point':None,
            'farkas':{'multipliers':list(map(str, coefficients)), 'rhs':str(rhs)}}


def p_analyze(spec):
    if spec.get('kind') != 'convex':
        raise ValueError('Expected kind=convex')
    dispatch = {'affine_points':p_affine_report, 'faces':p_faces_report,
                'polymatroid':p_polymatroid_report, 'entropy_three':p_entropy_report,
                'entropy_ray':p_entropy_ray_report, 'shannon_three':p_shannon_three_report,
                'polyhedron':p_polyhedron_report, 'submodular_polytope':p_submodular_polytope_report}
    model = spec.get('model')
    if model not in dispatch:
        raise ValueError('Unsupported convex native interface')
    return dispatch[model](spec)


def p_cases():
    return [
        {'kind':'convex','id':'affine-three-points','model':'affine_points','points':[[0],[1],[2]]},
        {'kind':'convex','id':'binary-probability-simplex','model':'affine_points',
         'points':[[int(i == j) for j in range(8)] for i in range(8)]},
        {'kind':'convex','id':'two-valued-face-totality-obstruction','model':'faces','incidence':[[1,0],[0,1]]},
        {'kind':'convex','id':'four-complement-faces','model':'faces',
         'incidence':[[int(i != j) for j in range(4)] for i in range(4)]},
        {'kind':'convex','id':'four-singleton-faces','model':'faces',
         'incidence':[[int(i == j) for j in range(4)] for i in range(4)]},
        {'kind':'convex','id':'xor-polymatroid','model':'polymatroid','values':[0,1,1,2,1,2,2,2]},
        {'kind':'convex','id':'copy-polymatroid','model':'polymatroid','values':[0,1,1,1,1,1,1,1]},
        {'kind':'convex','id':'independent-polymatroid','model':'polymatroid','values':[0,1,1,2,1,2,2,3]},
        {'kind':'convex','id':'submodularity-obstruction','model':'polymatroid','values':[0,1,1,3]},
        {'kind':'convex','id':'xor-probability','model':'entropy_three',
         'probabilities':['1/4',0,0,'1/4',0,'1/4','1/4',0]},
        {'kind':'convex','id':'copy-probability','model':'entropy_three',
         'probabilities':['1/2',0,0,0,0,0,0,'1/2']},
        {'kind':'convex','id':'non-dyadic-copy','model':'entropy_three',
         'probabilities':['1/3',0,0,0,0,0,0,'2/3']},
        {'kind':'convex','id':'half-xor-nonentropic','model':'entropy_ray','scale':'1/2'},
        {'kind':'convex','id':'half-xor-shannon-decomposition','model':'shannon_three',
         'entropy':['1/2','1/2',1,'1/2',1,1,1]},
        {'kind':'convex','id':'double-xor-nonbinary','model':'entropy_ray','scale':2},
        {'kind':'convex','id':'inconsistent-affine-halfspaces','model':'polyhedron','A':[[1],[-1]],'b':[0,-1]},
        {'kind':'convex','id':'consistent-affine-halfspaces','model':'polyhedron','A':[[1],[-1]],'b':[2,-1]},
        {'kind':'convex','id':'xor-polytope-inverse','model':'submodular_polytope',
         'points':[[1,1,0],[1,0,1],[0,1,1]]},
        {'kind':'convex','id':'submodular-support-insufficient','model':'submodular_polytope',
         'points':[[0,0,4],[1,1,2]]},
        {'kind':'convex','id':'empty-affine-halfspaces','model':'polyhedron',
         'A':[],'b':[],'dimension':3},
    ]


"""Exact polynomial controls for Q67; only the Python standard library is used.

Public API: c_cases() -> list[dict], c_analyze(spec: dict) -> dict.
Polynomial JSON is [[rational_coefficient, exponent_list], ...].  Coefficients
are integers or strings of the form a or a/b; floating point is rejected.
The executable certifies the stated polynomial identities and the hypotheses
of the explicit model theorems.  It is not an arbitrary smooth-flow solver.
"""

import fractions as c_fractions
import itertools as c_itertools
import math as c_math
import re as c_re


def c_fraction(value):
    if type(value) is int:
        return c_fractions.Fraction(value)
    if type(value) is str and c_re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value):
        return c_fractions.Fraction(value)
    raise ValueError("a rational must be an integer or an exact integer/fraction string")


def c_qstr(value):
    value = c_fractions.Fraction(value)
    return str(value.numerator) if value.denominator == 1 else str(value.numerator) + "/" + str(value.denominator)


def c_poly(n, raw):
    if type(n) is not int or n < 0 or type(raw) is not list:
        raise ValueError("a polynomial needs a nonnegative dimension and a list of terms")
    result = {}
    for term in raw:
        if type(term) is not list or len(term) != 2:
            raise ValueError("a polynomial term must be [coefficient, exponents]")
        coefficient = c_fraction(term[0])
        powers = term[1]
        if type(powers) is not list or len(powers) != n or any(type(p) is not int or p < 0 for p in powers):
            raise ValueError("exponents must be nonnegative integers of the declared dimension")
        powers = tuple(powers)
        result[powers] = result.get(powers, c_fractions.Fraction(0)) + coefficient
        if result[powers] == 0:
            del result[powers]
    return result


def c_jsonpoly(poly):
    return [[c_qstr(coefficient), list(powers)] for powers, coefficient in sorted(poly.items())]


def c_const(n, value):
    value = c_fractions.Fraction(value)
    return {} if value == 0 else {(0,) * n: value}


def c_var(n, index):
    if type(index) is not int or not 0 <= index < n:
        raise ValueError("variable index is outside the polynomial dimension")
    powers = [0] * n
    powers[index] = 1
    return {tuple(powers): c_fractions.Fraction(1)}


def c_add(*polys):
    result = {}
    for poly in polys:
        for powers, coefficient in poly.items():
            result[powers] = result.get(powers, c_fractions.Fraction(0)) + coefficient
            if result[powers] == 0:
                del result[powers]
    return result


def c_scale(coefficient, poly):
    coefficient = c_fractions.Fraction(coefficient)
    return {powers: coefficient * value for powers, value in poly.items() if coefficient * value != 0}


def c_mul(left, right):
    result = {}
    for p, a in left.items():
        for q, b in right.items():
            if len(p) != len(q):
                raise ValueError("cannot multiply polynomials of different dimensions")
            powers = tuple(i + j for i, j in zip(p, q))
            result[powers] = result.get(powers, c_fractions.Fraction(0)) + a * b
            if result[powers] == 0:
                del result[powers]
    return result


def c_pow(poly, exponent, n):
    if type(exponent) is not int or exponent < 0:
        raise ValueError("polynomial powers must be nonnegative integers")
    result = c_const(n, 1)
    factor = poly
    while exponent:
        if exponent % 2:
            result = c_mul(result, factor)
        factor = c_mul(factor, factor)
        exponent //= 2
    return result


def c_diff(poly, index):
    result = {}
    for powers, coefficient in poly.items():
        if not 0 <= index < len(powers):
            raise ValueError("derivative index is outside the polynomial dimension")
        if powers[index]:
            new_powers = list(powers)
            new_powers[index] -= 1
            result[tuple(new_powers)] = coefficient * powers[index]
    return result


def c_lie(poly, vector_field):
    return c_add(*(c_mul(c_diff(poly, i), component) for i, component in enumerate(vector_field)))


def c_bracket(left, right):
    if len(left) != len(right):
        raise ValueError("vector fields must have equal dimensions")
    return [c_add(c_lie(right[i], left), c_scale(-1, c_lie(left[i], right))) for i in range(len(left))]


def c_divergence(vector_field):
    return c_add(*(c_diff(component, i) for i, component in enumerate(vector_field)))


def c_eval(poly, point):
    value = c_fractions.Fraction(0)
    for powers, coefficient in poly.items():
        if len(powers) != len(point):
            raise ValueError("evaluation point has wrong dimension")
        term = coefficient
        for x, exponent in zip(point, powers):
            term *= c_fractions.Fraction(x) ** exponent
        value += term
    return value


def c_compose(poly, substitutions, output_dimension):
    """Exact polynomial substitution used by the relation certificates."""
    result = {}
    for powers, coefficient in poly.items():
        if len(powers) != len(substitutions):
            raise ValueError("polynomial substitution has the wrong arity")
        term = c_const(output_dimension, coefficient)
        for exponent, substitution in zip(powers, substitutions):
            term = c_mul(term, c_pow(substitution, exponent, output_dimension))
        result = c_add(result, term)
    return result


def c_det(matrix, n):
    size = len(matrix)
    if any(len(row) != size for row in matrix):
        raise ValueError("determinant requires a square matrix")
    if size == 0:
        return c_const(n, 1)
    if size == 1:
        return matrix[0][0]
    result = {}
    for j in range(size):
        submatrix = [[matrix[i][k] for k in range(size) if k != j] for i in range(1, size)]
        result = c_add(result, c_scale((-1) ** j, c_mul(matrix[0][j], c_det(submatrix, n))))
    return result


def c_variables(spec):
    variables = spec.get("variables")
    if type(variables) is not list or any(type(v) is not str or not v for v in variables) or len(set(variables)) != len(variables):
        raise ValueError("variables must be distinct nonempty strings")
    return len(variables)


def c_vector(n, raw):
    if type(raw) is not list or len(raw) != n:
        raise ValueError("a vector field must have one polynomial per coordinate")
    return [c_poly(n, component) for component in raw]


def c_constant_nonzero(poly, n):
    return len(poly) == 1 and (0,) * n in poly and poly[(0,) * n] != 0


def c_rank_data(integrals, n, witness=None):
    k = len(integrals)
    jacobian = [[c_diff(h, i) for i in range(n)] for h in integrals]
    minors = []
    if k <= n:
        for columns in c_itertools.combinations(range(n), k):
            minors.append(c_det([[row[i] for i in columns] for row in jacobian], n))
    square_sum = c_add(*(c_mul(minor, minor) for minor in minors))
    regular_nonempty = bool(square_sum)
    global_submersion = True if c_constant_nonzero(square_sum, n) else (False if not square_sum else None)
    point_json = None
    if witness is not None:
        if type(witness) is not list or len(witness) != n:
            raise ValueError("rank-drop witness has wrong dimension")
        point = [c_fraction(x) for x in witness]
        if c_eval(square_sum, point) != 0:
            raise ValueError("claimed rank-drop point has full rank")
        global_submersion = False
        point_json = [c_qstr(x) for x in point]
    return {
        "ambient_dimension": n,
        "candidate_integral_count": k,
        "maximal_minor_square_sum": c_jsonpoly(square_sum),
        "regular_domain_nonempty": regular_nonempty,
        "regular_domain": "all points" if global_submersion is True else ("sum of squared maximal minors > 0" if regular_nonempty else "empty"),
        "global_submersion": global_submersion,
        "rank_drop_witness": point_json,
        "fiber_dimension_on_regular_domain": n - k if regular_nonempty else None,
    }


def c_flow_data(spec, integrals=None):
    n = c_variables(spec)
    vector_field = c_vector(n, spec.get("vector_field"))
    if integrals is None:
        raw_integrals = spec.get("integrals")
        if type(raw_integrals) is not list:
            raise ValueError("integrals must be a list of polynomial candidates")
        integrals = [c_poly(n, h) for h in raw_integrals]
    derivatives = [c_lie(h, vector_field) for h in integrals]
    return vector_field, integrals, {
        "lie_derivatives": [c_jsonpoly(poly) for poly in derivatives],
        "all_integrals_preserved": all(not poly for poly in derivatives),
        "divergence": c_jsonpoly(c_divergence(vector_field)),
        "rank": c_rank_data(integrals, n, spec.get("rank_drop_witness")),
    }


def c_exact_equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(c_exact_equal(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(c_exact_equal(a, b) for a, b in zip(left, right))
    return left == right


def c_check_claims(spec, result):
    if "claims" in spec:
        claims = spec["claims"]
        if type(claims) is not dict:
            raise ValueError("claims must be a dictionary of result keys")
        for key, value in claims.items():
            if key not in result or not c_exact_equal(value, result[key]):
                raise ValueError("recomputed result rejects claim: " + str(key))
    if "certificate" in spec and not c_exact_equal(spec["certificate"], result):
        raise ValueError("certificate differs from the recomputed result")
    return result


def c_require_keys(spec, allowed):
    common = {"kind", "id", "model", "claims", "certificate", "pane_count"}
    if set(spec) - common - set(allowed):
        raise ValueError("unknown specification keys: " + ", ".join(sorted(set(spec) - common - set(allowed))))


def c_quartic(spec):
    c_require_keys(spec, {"variables", "vector_field", "hamiltonian", "gamma", "rank_drop_witness"})
    if c_variables(spec) != 2:
        raise ValueError("quartic phase space has two coordinates")
    gamma = c_fraction(spec.get("gamma"))
    q, p = c_var(2, 0), c_var(2, 1)
    h = c_poly(2, spec.get("hamiltonian"))
    expected_h = c_add(c_scale(c_fractions.Fraction(1, 2), c_pow(p, 2, 2)), c_scale(c_fractions.Fraction(1, 4), c_pow(q, 4, 2)), c_scale(c_fractions.Fraction(-1, 2), c_pow(q, 2, 2)))
    expected_x = [p, c_add(q, c_scale(-1, c_pow(q, 3, 2)), c_scale(-gamma, p))]
    vector_field, _, result = c_flow_data(spec, [h])
    if h != expected_h or vector_field != expected_x:
        raise ValueError("declared quartic Hamiltonian or vector field is not the specified model")
    derivative = c_lie(h, vector_field)
    expected_derivative = c_scale(-gamma, c_pow(p, 2, 2))
    if derivative != expected_derivative:
        raise ValueError("quartic derivative identity failed")
    well_square = c_add(c_pow(q, 2, 2), c_const(2, -1))
    shifted_sos = c_add(c_scale(c_fractions.Fraction(1, 2), c_pow(p, 2, 2)), c_scale(c_fractions.Fraction(1, 4), c_pow(well_square, 2, 2)))
    if c_add(h, c_const(2, c_fractions.Fraction(1, 4))) != shifted_sos:
        raise ValueError("quartic lower-bound identity failed")
    q_gradient_factorization = c_mul(q, c_mul(c_add(q, c_const(2, -1)), c_add(q, c_const(2, 1))))
    if c_diff(h, 0) != q_gradient_factorization or c_diff(h, 1) != p:
        raise ValueError("quartic critical-point factorization failed")
    equilibria = []
    for q_value in (-1, 0, 1):
        point = [c_fractions.Fraction(q_value), c_fractions.Fraction(0)]
        if any(c_eval(component, point) != 0 for component in vector_field):
            raise ValueError("quartic equilibrium check failed")
        equilibria.append({"point": [c_qstr(x) for x in point], "energy": c_qstr(c_eval(h, point))})
    result.update({
        "gamma": c_qstr(gamma),
        "energy_conserved": not derivative,
        "all_energy_sublevels_forward_invariant": gamma >= 0,
        "energy_derivative_sign": "zero" if gamma == 0 else ("nonpositive" if gamma > 0 else "nonnegative"),
        "derivative_at_q0_p1": c_qstr(c_eval(derivative, [0, 1])),
        "constant_energy_trajectories": "all trajectories" if gamma == 0 else "equilibria only",
        "standard_area_hamiltonian": not c_divergence(vector_field),
        "equilibria": equilibria,
        "energy_lower_bound": "-1/4",
        "timed_ode_absorbed_by_level_traces": False,
        "faithful_phase_embedding_minimum_dimension": 2,
        "additional_panes_change_energy_conservation": False,
    })
    return result


def c_hopf_native_flow_identities():
    """Clear denominators in the logistic ODE and composition identities.

    E = exp(-2*mu*t), F = exp(-2*mu*u).  Their positive-time domain
    and denominator signs are proved in C6, not guessed by numerical tests.
    """
    initial, mu, exponential, future_exponential = [c_var(4, i) for i in range(4)]
    difference = c_add(mu, c_scale(-1, initial))
    numerator = c_mul(mu, initial)
    denominator = c_add(initial, c_mul(difference, exponential))
    exponential_derivative = c_scale(-2, c_mul(mu, exponential))
    denominator_derivative = c_mul(c_diff(denominator, 2), exponential_derivative)
    time_numerator = c_scale(-1, c_mul(numerator, denominator_derivative))
    ode_numerator = c_scale(2, c_mul(numerator, c_add(c_mul(mu, denominator), c_scale(-1, numerator))))
    ode_residual = c_add(time_numerator, c_scale(-1, ode_numerator))
    combined_denominator = c_add(initial, c_mul(difference, c_mul(exponential, future_exponential)))
    second_denominator = c_add(numerator, c_mul(c_add(c_mul(mu, denominator), c_scale(-1, numerator)), future_exponential))
    semigroup_residual = c_add(c_mul(c_mul(mu, numerator), combined_denominator), c_scale(-1, c_mul(numerator, second_denominator)))
    initial_denominator = c_add(initial, difference)
    initial_residual = c_add(numerator, c_scale(-1, c_mul(initial, initial_denominator)))
    initial0, time0, future0 = [c_var(3, i) for i in range(3)]
    denominator0 = c_add(c_const(3, 1), c_scale(2, c_mul(initial0, time0)))
    time_numerator0 = c_scale(-1, c_mul(initial0, c_diff(denominator0, 1)))
    ode_numerator0 = c_scale(-2, c_mul(initial0, initial0))
    ode_residual0 = c_add(time_numerator0, c_scale(-1, ode_numerator0))
    second_denominator0 = c_add(denominator0, c_scale(2, c_mul(initial0, future0)))
    combined_denominator0 = c_add(c_const(3, 1), c_scale(2, c_mul(initial0, c_add(time0, future0))))
    semigroup_residual0 = c_mul(initial0, c_add(combined_denominator0, c_scale(-1, second_denominator0)))
    if ode_residual or semigroup_residual or initial_residual or ode_residual0 or semigroup_residual0:
        raise ValueError("Hopf native-flow rational identities failed")
    return {
        "nonzero_mu_variables": ["R0", "mu", "E", "F"],
        "radial_numerator": c_jsonpoly(numerator),
        "radial_denominator": c_jsonpoly(denominator),
        "time_derivative_numerator": c_jsonpoly(time_numerator),
        "ode_right_hand_numerator": c_jsonpoly(ode_numerator),
        "initial_condition_residual": c_jsonpoly(initial_residual),
        "ode_residual": c_jsonpoly(ode_residual),
        "semigroup_residual": c_jsonpoly(semigroup_residual),
        "zero_mu_variables": ["R0", "t", "u"],
        "zero_mu_radial_denominator": c_jsonpoly(denominator0),
        "zero_mu_ode_residual": c_jsonpoly(ode_residual0),
        "zero_mu_semigroup_residual": c_jsonpoly(semigroup_residual0),
        "forward_domain": "R0 > 0, t >= 0; origin defined separately",
        "timed_ode_absorbed_by_declared_logistic_rotation_protocol": True,
    }


def c_hopf(spec):
    c_require_keys(spec, {"variables", "vector_field", "mu", "radius_squared", "rank_drop_witness"})
    if c_variables(spec) != 2:
        raise ValueError("Hopf phase space has two coordinates")
    mu = c_fraction(spec.get("mu"))
    x, y = c_var(2, 0), c_var(2, 1)
    radius = c_poly(2, spec.get("radius_squared"))
    expected_radius = c_add(c_pow(x, 2, 2), c_pow(y, 2, 2))
    expected_field = [c_add(c_scale(mu, x), c_scale(-1, y), c_scale(-1, c_mul(x, expected_radius))), c_add(x, c_scale(mu, y), c_scale(-1, c_mul(y, expected_radius)))]
    vector_field, _, result = c_flow_data(spec, [radius])
    if radius != expected_radius or vector_field != expected_field:
        raise ValueError("declared Hopf field or radial map is not the specified model")
    radial_derivative = c_lie(radius, vector_field)
    expected_derivative = c_scale(2, c_mul(radius, c_add(c_const(2, mu), c_scale(-1, radius))))
    angular_numerator = c_add(c_mul(x, vector_field[1]), c_scale(-1, c_mul(y, vector_field[0])))
    rotation = [c_scale(-1, y), x]
    symmetry_bracket = c_bracket(rotation, vector_field)
    if radial_derivative != expected_derivative or angular_numerator != radius or any(symmetry_bracket):
        raise ValueError("Hopf radial, equilibrium, or rotation identity failed")
    difference = c_add(radius, c_const(2, -mu))
    lyapunov = c_pow(difference, 2, 2)
    lyapunov_derivative = c_lie(lyapunov, vector_field)
    sos_terms = [c_mul(x, difference), c_mul(y, difference)]
    negative_derivative = c_add(*(c_scale(4, c_pow(term, 2, 2)) for term in sos_terms))
    if c_scale(-1, lyapunov_derivative) != negative_derivative:
        raise ValueError("Hopf Lyapunov sum-of-squares identity failed")
    divergence = c_divergence(vector_field)
    if divergence != c_add(c_const(2, 2 * mu), c_scale(-4, radius)) or not divergence:
        raise ValueError("Hopf divergence obstruction failed")
    if any(c_eval(component, [0, 0]) != 0 for component in vector_field):
        raise ValueError("Hopf origin is not an equilibrium")
    result.update({
        "mu": c_qstr(mu),
        "radial_derivative": c_jsonpoly(radial_derivative),
        "angular_numerator": c_jsonpoly(angular_numerator),
        "rotation_bracket": [c_jsonpoly(poly) for poly in symmetry_bracket],
        "unique_equilibrium": ["0", "0"],
        "radial_lyapunov": c_jsonpoly(lyapunov),
        "radial_lyapunov_derivative": c_jsonpoly(lyapunov_derivative),
        "negative_lyapunov_derivative_sos": [{"weight": "4", "square": c_jsonpoly(poly)} for poly in sos_terms],
        "standard_area_hamiltonian": False,
        "nonzero_periodic_orbit": {"radius_squared": c_qstr(mu), "period": "2*pi", "orbitally_asymptotically_stable": True} if mu > 0 else None,
        "origin_stability": "unstable" if mu > 0 else "asymptotically stable",
        "origin_regime": "repelling linearization" if mu > 0 else ("exponential attraction" if mu < 0 else "algebraic attraction"),
        "global_real_angle_chart": False,
        "regular_symmetry_quotient_dimension": 1,
        "quotient_map_injective": False,
        "quotient_submersion_at_origin": False,
        "faithful_phase_embedding_minimum_dimension": 2,
        "periodic_orbit_embedding_minimum_dimension": 2 if mu > 0 else None,
        "first_integral_submersion_on_entire_cycle_neighborhood": False if mu > 0 else None,
        "flow_leaf_relation_closed_near_cycle": False if mu > 0 else None,
        "nonclosed_leaf_relation_sequence": {
            "initial_radius_squared": c_qstr(2 * mu),
            "limit_radius_squared": c_qstr(mu),
            "times": "2*pi*j, j -> infinity",
            "positive_radial_offset_numerator_coefficient": c_qstr(mu * mu),
            "limit_point_on_distinct_cycle_leaf": True,
        } if mu > 0 else None,
        "native_forward_flow": c_hopf_native_flow_identities(),
    })
    return result


def c_distribution(spec):
    c_require_keys(spec, {"variables", "frame", "annihilator", "obstruction_point"})
    n = c_variables(spec)
    if n != 3 or type(spec.get("frame")) is not list or len(spec["frame"]) != 2:
        raise ValueError("this distribution control requires two fields in three dimensions")
    left, right = [c_vector(n, field) for field in spec["frame"]]
    alpha = c_vector(n, spec.get("annihilator"))
    pairings = [c_add(*(c_mul(a, v) for a, v in zip(alpha, field))) for field in (left, right)]
    if any(pairings):
        raise ValueError("annihilator does not annihilate the proposed frame")
    minors = [c_add(c_mul(left[i], right[j]), c_scale(-1, c_mul(left[j], right[i]))) for i, j in c_itertools.combinations(range(n), 2)]
    if not any(c_constant_nonzero(minor, n) for minor in minors):
        raise ValueError("global frame rank needs a nonzero constant minor in this certificate format")
    if not any(c_constant_nonzero(component, n) for component in alpha):
        raise ValueError("global annihilator rank needs a nonzero constant coordinate in this certificate format")
    bracket = c_bracket(left, right)
    pairing = c_add(*(c_mul(a, b) for a, b in zip(alpha, bracket)))
    witness = spec.get("obstruction_point")
    witness_value = None
    if pairing:
        if type(witness) is not list or len(witness) != n:
            raise ValueError("a noninvolutivity certificate needs a rational witness point")
        point = [c_fraction(x) for x in witness]
        witness_value = c_eval(pairing, point)
        if witness_value == 0:
            raise ValueError("bracket obstruction vanishes at the proposed witness")
    elif witness is not None:
        raise ValueError("an involutive distribution cannot have an obstruction witness")
    return {
        "distribution_rank": 2,
        "codimension": 1,
        "frame_annihilator_pairings": [c_jsonpoly(poly) for poly in pairings],
        "bracket": [c_jsonpoly(poly) for poly in bracket],
        "bracket_annihilator_pairing": c_jsonpoly(pairing),
        "involutive": not pairing,
        "local_level_set_foliation_at_every_point": not pairing,
        "obstruction_value": c_qstr(witness_value) if witness_value is not None else None,
    }


def c_torus(spec):
    c_require_keys(spec, {"radicand"})
    radicand = spec.get("radicand")
    if type(radicand) is not int or radicand < 0:
        raise ValueError("torus slope is sqrt(d) for a nonnegative integer d")
    root = c_math.isqrt(radicand)
    irrational = root * root != radicand
    return {
        "radicand": radicand,
        "slope_irrational": irrational,
        "distribution_rank": 1,
        "involutive": True,
        "local_integral_submersion_exists": True,
        "all_orbits_dense": irrational,
        "nonconstant_continuous_first_integral_exists": not irrational,
        "hausdorff_leaf_quotient": not irrational,
        "leaf_relation_closed": not irrational,
        "global_leaf_submersion_exists": not irrational,
        "global_real_integral_submersion_exists": False,
        "smooth_leaf_quotient": None if irrational else "circle",
        "faithful_torus_embedding_minimum_dimension": 3,
    }


def c_circle_bundle_foliation(spec):
    c_require_keys(spec, {"holonomy_sign"})
    sign = spec.get("holonomy_sign")
    if type(sign) is not int or sign not in (-1, 1):
        raise ValueError("circle-bundle holonomy_sign must be the integer -1 or 1")
    a, b = c_var(2, 0), c_var(2, 1)
    relation = (c_add(c_pow(b, 2, 2), c_scale(-1, c_pow(a, 2, 2))) if sign == -1
                else c_add(b, c_scale(-1, a)))
    t = c_var(1, 0)
    branches = [[t, t], [t, c_scale(sign, t)]]
    branch_residuals = [c_compose(relation, branch, 1) for branch in branches]
    if any(branch_residuals):
        raise ValueError("circle-bundle transversal relation identity failed")
    determinant = sign - 1
    if sign * sign != 1 or (sign == -1) != (determinant != 0):
        raise ValueError("circle-bundle holonomy obstruction identity failed")
    return {
        "holonomy_sign": sign,
        "distribution_rank": 1,
        "involutive": True,
        "all_leaves_closed": True,
        "central_leaf_period": 1,
        "noncentral_leaf_period": 1 if sign == 1 else 2,
        "hausdorff_leaf_quotient": True,
        "leaf_quotient_topology": "(-1,1)" if sign == 1 else "[0,1)",
        "leaf_relation_closed": True,
        "leaf_relation_embedded": sign == 1,
        "global_leaf_submersion_exists": sign == 1,
        "transversal_relation_variables": ["a", "b"],
        "transversal_relation_equation": c_jsonpoly(relation),
        "transversal_branch_residuals": [c_jsonpoly(poly) for poly in branch_residuals],
        "transversal_relation_dimension": 1,
        "transversal_branch_tangent_determinant": c_qstr(determinant),
        "differentiated_return_coefficient": c_qstr(determinant),
        "every_first_integral_derivative_zero_on_central_leaf": sign == -1,
    }


def c_translation_relation_certificate():
    u, v, target_u, target_v = [c_var(4, i) for i in range(4)]
    relation = c_add(u, c_scale(-1, target_u))
    a, b, c = [c_var(3, i) for i in range(3)]
    parameterization = [a, b, a, c]
    inverse_indices = [0, 1, 3]
    equation_residual = c_compose(relation, parameterization, 3)
    inverse_residuals = [c_add(parameterization[index], c_scale(-1, variable))
                         for index, variable in zip(inverse_indices, (a, b, c))]
    jacobian = [[c_diff(poly, i) for i in range(3)] for poly in parameterization]
    embedding_minor = c_det([jacobian[i] for i in inverse_indices], 3)
    first_minor = c_det([[jacobian[i][j] for j in (0, 1)] for i in (0, 1)], 3)
    second_minor = c_det([[jacobian[i][j] for j in (0, 2)] for i in (2, 3)], 3)
    inverse_parameterization = [u, v, target_v]
    image_inverse_residuals = [c_add(c_compose(poly, inverse_parameterization, 4), c_scale(-1, coordinate))
                               for poly, coordinate in zip(parameterization, (u, v, target_u, target_v))]
    if (equation_residual or any(inverse_residuals)
            or image_inverse_residuals != [{}, {}, relation, {}]
            or any(minor != c_const(3, 1) for minor in (embedding_minor, first_minor, second_minor))):
        raise ValueError("translation quotient relation certificate failed")
    return {
        "ambient_pair_variables": ["u", "v", "target_u", "target_v"],
        "relation_equation": c_jsonpoly(relation),
        "parameter_variables": ["u", "v", "target_v"],
        "parameterization": [c_jsonpoly(poly) for poly in parameterization],
        "inverse_projection_indices": inverse_indices,
        "equation_after_parameterization": c_jsonpoly(equation_residual),
        "parameter_inverse_residuals": [c_jsonpoly(poly) for poly in inverse_residuals],
        "image_inverse_residuals": [c_jsonpoly(poly) for poly in image_inverse_residuals],
        "embedding_rank_minor": c_jsonpoly(embedding_minor),
        "first_projection_rank_minor": c_jsonpoly(first_minor),
        "second_projection_rank_minor": c_jsonpoly(second_minor),
        "closed_embedded_relation": True,
        "both_projections_submersive": True,
        "relation_dimension": 3,
        "quotient_dimension": 1,
    }


def c_translation_quotient(spec):
    c_require_keys(spec, {"variables", "vector_field", "projection", "generator"})
    if c_variables(spec) != 2:
        raise ValueError("translation quotient uses coordinates (u,v)")
    vector_field = c_vector(2, spec.get("vector_field"))
    projection = c_poly(2, spec.get("projection"))
    generator = c_vector(2, spec.get("generator"))
    if projection != c_var(2, 0) or generator != [{}, c_const(2, 1)]:
        raise ValueError("this quotient is q(u,v)=u under v-translations")
    projected_derivative = c_lie(projection, vector_field)
    bracket = c_bracket(generator, vector_field)
    projectable = not c_diff(projected_derivative, 1)
    return {
        "projectable": projectable,
        "equivariant": not any(bracket),
        "projected_derivative": c_jsonpoly(projected_derivative),
        "symmetry_bracket": [c_jsonpoly(poly) for poly in bracket],
        "quotient_map_injective": False,
        "phase_dimension": 2,
        "quotient_dimension": 1,
        "orbit_relation_certificate": c_translation_relation_certificate(),
    }


def c_singular_level(spec):
    c_require_keys(spec, {"variables", "vector_field", "level_map", "level"})
    if c_variables(spec) != 1:
        raise ValueError("singular-level control uses one coordinate")
    h = c_poly(1, spec.get("level_map"))
    vector_field = c_vector(1, spec.get("vector_field"))
    level = c_fraction(spec.get("level"))
    if h != c_pow(c_var(1, 0), 2, 1) or vector_field != [c_const(1, 1)] or level != 0:
        raise ValueError("singular-level model is H(q)=q^2, X=1, E=0")
    derivative = c_lie(h, vector_field)
    return {
        "lie_derivative": c_jsonpoly(derivative),
        "derivative_on_singular_level": c_qstr(c_eval(derivative, [0])),
        "regular_level": False,
        "singular_level_invariant": False,
        "initial_point": "0",
        "solution_at_time_one": "1",
        "level_map_at_time_one": c_qstr(c_eval(h, [1])),
    }


def c_analyze(spec):
    if type(spec) is not dict or spec.get("kind") != "continuous":
        raise ValueError("expected a continuous specification")
    if "id" in spec and type(spec["id"]) is not str:
        raise ValueError("id must be a string")
    if "pane_count" in spec and (type(spec["pane_count"]) is not int or spec["pane_count"] < 1):
        raise ValueError("pane_count must be a positive integer")
    model = spec.get("model")
    if model == "polynomial_flow":
        c_require_keys(spec, {"variables", "vector_field", "integrals", "rank_drop_witness"})
        _, _, data = c_flow_data(spec)
    elif model == "quartic":
        data = c_quartic(spec)
    elif model == "hopf":
        data = c_hopf(spec)
    elif model == "distribution":
        data = c_distribution(spec)
    elif model == "torus_sqrt_flow":
        data = c_torus(spec)
    elif model == "circle_bundle_foliation":
        data = c_circle_bundle_foliation(spec)
    elif model == "translation_quotient":
        data = c_translation_quotient(spec)
    elif model == "singular_level":
        data = c_singular_level(spec)
    else:
        raise ValueError("unsupported continuous model")
    result = {"kind": "continuous", "id": spec.get("id"), "model": model}
    result.update(data)
    return c_check_claims(spec, result)


def c_quartic_case(name, gamma):
    q, p = c_var(2, 0), c_var(2, 1)
    gamma = c_fraction(gamma)
    h = c_add(c_scale(c_fractions.Fraction(1, 2), c_pow(p, 2, 2)), c_scale(c_fractions.Fraction(1, 4), c_pow(q, 4, 2)), c_scale(c_fractions.Fraction(-1, 2), c_pow(q, 2, 2)))
    field = [p, c_add(q, c_scale(-1, c_pow(q, 3, 2)), c_scale(-gamma, p))]
    return {"kind": "continuous", "id": name, "model": "quartic", "variables": ["q", "p"], "gamma": c_qstr(gamma), "hamiltonian": c_jsonpoly(h), "vector_field": [c_jsonpoly(poly) for poly in field], "rank_drop_witness": ["0", "0"]}


def c_hopf_case(name, mu):
    x, y = c_var(2, 0), c_var(2, 1)
    mu = c_fraction(mu)
    radius = c_add(c_pow(x, 2, 2), c_pow(y, 2, 2))
    field = [c_add(c_scale(mu, x), c_scale(-1, y), c_scale(-1, c_mul(x, radius))), c_add(x, c_scale(mu, y), c_scale(-1, c_mul(y, radius)))]
    return {"kind": "continuous", "id": name, "model": "hopf", "variables": ["x", "y"], "mu": c_qstr(mu), "radius_squared": c_jsonpoly(radius), "vector_field": [c_jsonpoly(poly) for poly in field], "rank_drop_witness": ["0", "0"]}


def c_cases():
    cases = [
        c_quartic_case("quartic_conservative", "0"),
        c_quartic_case("quartic_damped", "1"),
        c_quartic_case("quartic_antidamped", "-1"),
        c_hopf_case("hopf_positive", "1"),
        c_hopf_case("hopf_zero", "0"),
        c_hopf_case("hopf_negative", "-1"),
    ]
    x3, y3, z3 = [c_var(3, i) for i in range(3)]
    one3 = c_const(3, 1)
    radius3 = c_add(c_pow(x3, 2, 3), c_pow(y3, 2, 3))
    cases.extend([
        {"kind": "continuous", "id": "contact_bracket", "model": "distribution", "variables": ["x", "y", "z"], "frame": [[c_jsonpoly(one3), [], []], [[], c_jsonpoly(one3), c_jsonpoly(x3)]], "annihilator": [[], c_jsonpoly(c_scale(-1, x3)), c_jsonpoly(one3)], "obstruction_point": ["0", "0", "0"]},
        {"kind": "continuous", "id": "irrational_torus", "model": "torus_sqrt_flow", "radicand": 2},
        {"kind": "continuous", "id": "rational_torus", "model": "torus_sqrt_flow", "radicand": 4},
        {"kind": "continuous", "id": "mobius_closed_leaf_obstruction", "model": "circle_bundle_foliation", "holonomy_sign": -1},
        {"kind": "continuous", "id": "cylinder_simple_foliation", "model": "circle_bundle_foliation", "holonomy_sign": 1},
        {"kind": "continuous", "id": "projectable_not_equivariant", "model": "translation_quotient", "variables": ["u", "v"], "projection": c_jsonpoly(c_var(2, 0)), "generator": [[], c_jsonpoly(c_const(2, 1))], "vector_field": [c_jsonpoly(c_const(2, 1)), c_jsonpoly(c_var(2, 1))]},
        {"kind": "continuous", "id": "joint_integrals", "model": "polynomial_flow", "variables": ["x", "y", "z"], "vector_field": [c_jsonpoly(c_scale(-1, y3)), c_jsonpoly(x3), []], "integrals": [c_jsonpoly(radius3), c_jsonpoly(z3)], "rank_drop_witness": ["0", "0", "0"]},
        {"kind": "continuous", "id": "singular_level", "model": "singular_level", "variables": ["q"], "vector_field": [c_jsonpoly(c_const(1, 1))], "level_map": c_jsonpoly(c_pow(c_var(1, 0), 2, 1)), "level": "0"},
        {"kind": "continuous", "id": "zero_integral_rank", "model": "polynomial_flow", "variables": ["x"], "vector_field": [c_jsonpoly(c_const(1, 1))], "integrals": [[]]},
        {"kind": "continuous", "id": "zero_vector_full_integrals", "model": "polynomial_flow", "variables": ["x", "y"], "vector_field": [[], []], "integrals": [c_jsonpoly(c_var(2, 0)), c_jsonpoly(c_var(2, 1))]},
        {"kind": "continuous", "id": "zero_dimension", "model": "polynomial_flow", "variables": [], "vector_field": [], "integrals": []},
    ])
    # A stationary parameter coordinate makes each identity an exact identity
    # in the parameter, not a finite sample of parameter values.
    quartic_h3 = c_add(c_scale(c_fractions.Fraction(1, 2), c_pow(y3, 2, 3)), c_scale(c_fractions.Fraction(1, 4), c_pow(x3, 4, 3)), c_scale(c_fractions.Fraction(-1, 2), c_pow(x3, 2, 3)))
    quartic_x3 = [y3, c_add(x3, c_scale(-1, c_pow(x3, 3, 3)), c_scale(-1, c_mul(z3, y3))), {}]
    hopf_x3 = [c_add(c_mul(z3, x3), c_scale(-1, y3), c_scale(-1, c_mul(x3, radius3))), c_add(x3, c_mul(z3, y3), c_scale(-1, c_mul(y3, radius3))), {}]
    hopf_v3 = c_pow(c_add(radius3, c_scale(-1, z3)), 2, 3)
    cases.extend([
        {"kind": "continuous", "id": "quartic_parameter_identity", "model": "polynomial_flow", "variables": ["q", "p", "gamma"], "vector_field": [c_jsonpoly(poly) for poly in quartic_x3], "integrals": [c_jsonpoly(quartic_h3)]},
        {"kind": "continuous", "id": "hopf_parameter_identity", "model": "polynomial_flow", "variables": ["x", "y", "mu"], "vector_field": [c_jsonpoly(poly) for poly in hopf_x3], "integrals": [c_jsonpoly(radius3), c_jsonpoly(hopf_v3)]},
    ])
    return cases



# Standalone CLI and certificate boundary.
import argparse as q_argparse
import copy as q_copy
import hashlib as q_hashlib
import json as q_json
import pathlib as q_pathlib
import sys as q_sys


def q_equal(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(q_equal(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(q_equal(a, b) for a, b in zip(left, right))
    return left == right


def q_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def q_forbidden_number(value):
    raise ValueError('use exact integers or fraction strings, not ' + value)


def q_loads(text):
    return q_json.loads(text, object_pairs_hook=q_pairs, parse_float=q_forbidden_number,
                        parse_constant=q_forbidden_number)


def q_hash(spec):
    raw = q_json.dumps(spec, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')
    return q_hashlib.sha256(raw).hexdigest()


def q_path(result, path):
    if not isinstance(path, list) or not path:
        raise ValueError('a claim needs a nonempty result path')
    value = result
    try:
        for key in path:
            if type(value) not in (dict, list):
                raise ValueError('result paths may traverse only JSON objects and arrays')
            if type(value) is list and (type(key) is not int or not 0 <= key < len(value)):
                raise ValueError('invalid array index in result claim')
            if type(value) is dict and type(key) is not str:
                raise ValueError('dictionary result paths require string keys')
            value = value[key]
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError('unknown result path: ' + repr(path)) from exc
    return value


def q_validate_fields(spec):
    if type(spec) is not dict or type(spec.get('kind')) is not str:
        raise ValueError('each specification must be an object with a kind')
    if 'id' in spec and type(spec['id']) is not str:
        raise ValueError('id must be a string')
    common = {'id', 'kind', 'claims', 'certificate'}
    fields = {
        'affine_chain': {'placements'},
        'xor_coordinates': {'rank','surjective_coordinates'},
        'pane_cover': {'laws','profiles','decoders'},
        'affine_mean_split': {'affine_dimension','states','synchronization_exponents'},
        'translation_metric_split': {'base','metric_scale','exponents'},
        'order_dimension': {'states','strict_edges'},
        'algebra': {'source','allowed_factors','ring_roles'},
        'graph': {'size','edges'},
        'poset': {'size','order'},
        'loop': {'table'},
        'permutation_rows': {'table'},
        'latin_affine': {'table','origin'},
        'category': {'objects','source','target','identities','composition','native_generators'},
        'alexander': {'addition','zero','automorphism','scalar','scalar_field','claimed_table'},
    }
    kind = spec['kind']
    if kind == 'convex':
        models = {'affine_points':{'points'}, 'submodular_polytope':{'points'}, 'faces':{'incidence','slack'},
                  'polymatroid':{'values'}, 'entropy_three':{'probabilities'},
                  'entropy_ray':{'scale'}, 'shannon_three':{'entropy'}, 'polyhedron':{'A','b','dimension'}}
        model = spec.get('model')
        if model not in models:
            raise ValueError('unsupported convex model')
        allowed = common | {'model'} | models[model]
    elif kind == 'continuous':
        # The continuous analyzer independently validates its model-specific keys.
        return
    elif kind in fields:
        allowed = common | fields[kind]
    else:
        raise ValueError('unsupported native interface kind: ' + kind)
    unknown = set(spec) - allowed
    if unknown:
        raise ValueError('unsupported specification keys: ' + ', '.join(sorted(unknown)))
    if kind == 'algebra':
        for algebra in [spec.get('source')] + spec.get('allowed_factors', []):
            if type(algebra) is not dict or set(algebra) != {'size','operations'}:
                raise ValueError('algebras require exactly size and operations')
            if type(algebra['operations']) is not list:
                raise ValueError('operations must be a list')
            for operation in algebra['operations']:
                if type(operation) is not dict or set(operation) != {'symbol','arity','table'}:
                    raise ValueError('operations require exactly symbol, arity and table')
        if 'ring_roles' in spec and set(spec['ring_roles']) != {'add','mul','neg','zero','one'}:
            raise ValueError('ring_roles must name exactly five ring primitives')
    if kind == 'alexander' and 'scalar_field' in spec:
        if type(spec['scalar_field']) is not dict or set(spec['scalar_field']) != {'multiplication','one'}:
            raise ValueError('scalar_field requires exactly multiplication and one')


def q_analyze(spec):
    q_validate_fields(spec)
    clean = {key:value for key, value in spec.items() if key not in {'claims','certificate'}}
    kind = clean['kind']
    if kind == 'convex':
        result = p_analyze(clean)
    elif kind == 'continuous':
        result = c_analyze(clean)
    elif kind in {'affine_chain','xor_coordinates','pane_cover','affine_mean_split',
                  'translation_metric_split','order_dimension'}:
        result = f_analyze(clean)
    else:
        result = d_analyze(clean)
    claims = spec.get('claims', [])
    if type(claims) is dict:
        claims = [{'path':[key], 'equals':value} for key, value in claims.items()]
    if type(claims) is not list:
        raise ValueError('claims must be a mapping or a list of exact path claims')
    for claim in claims:
        if type(claim) is not dict or set(claim) != {'path','equals'}:
            raise ValueError('a claim requires exactly path and equals')
        actual = q_path(result, claim['path'])
        if not q_equal(actual, claim['equals']):
            raise ValueError('recomputed result rejects claim at ' + repr(claim['path']))
    if 'certificate' in spec and not q_equal(result, spec['certificate']):
        raise ValueError('supplied certificate differs from the recomputed result')
    return result


def q_cases():
    return f_cases() + d_cases() + p_cases() + c_cases()


def q_specs(data):
    if type(data) is dict and 'schema' in data:
        if set(data) != {'schema','cases'} or data['schema'] != 'Q67.specifications.v1':
            raise ValueError('unsupported specification bundle schema')
        cases = data['cases']
    elif type(data) is list:
        cases = data
    elif type(data) is dict:
        cases = [data]
    else:
        raise ValueError('expected one specification or a specification bundle')
    if type(cases) is not list or not cases:
        raise ValueError('specification batches must be nonempty')
    ids = [case.get('id') for case in cases if type(case) is dict and 'id' in case]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate case identifiers')
    for case in cases:
        q_validate_fields(case)
    return cases


def q_record(spec):
    return {'spec':q_copy.deepcopy(spec), 'spec_sha256':q_hash(spec), 'result':q_analyze(spec)}


def q_verify_record(record, original=None):
    if type(record) is not dict or set(record) != {'spec','spec_sha256','result'}:
        raise ValueError('certificate record requires exactly spec, spec_sha256 and result')
    if record['spec_sha256'] != q_hash(record['spec']):
        raise ValueError('specification hash mismatch')
    if original is not None and not q_equal(original, record['spec']):
        raise ValueError('certificate is not for the supplied original specification')
    computed = q_analyze(record['spec'])
    if not q_equal(computed, record['result']):
        raise ValueError('certificate differs from exact recomputation')
    return True


def q_expected_checks():
    return [
        ('affine_chain_initial_vs_minimum',['affine_dimensions'],[1,1,2]),
        ('affine_chain_initial_vs_minimum',['minimum_dimension'],1),
        ('affine_chain_initial_vs_minimum',['global_initial_dimension'],2),
        ('affine_chain_initial_vs_minimum',['affine_arrows'],[[True,False,False],[False,True,False],[True,True,True]]),
        ('xor_native_coordinate_incomparability',['minimum_coordinates'],2),
        ('xor_native_coordinate_incomparability',['initial_coordinates'],3),
        ('xor_native_coordinate_incomparability',['evaluation_image_size'],4),
        ('xor_native_coordinate_incomparability',['full_product_size'],8),
        ('pane_cover_cycle5',['minimum_panes'],3),
        ('pane_cover_triple_obstruction',['minimum_panes'],2),
        ('pane_cover_triple_obstruction',['minimal_forbidden_law_sets'],[['a','b','c']]),
        ('affine_arithmetic_geometric_mean_split',['arithmetic_mean'],'5/2'),
        ('affine_arithmetic_geometric_mean_split',['geometric_mean'],'2'),
        ('affine_arithmetic_geometric_mean_split',['minimum_panes_for_full_positive_real_subject'],2),
        ('affine_arithmetic_geometric_mean_split',['synchronized_graph_midpoint_is_legal'],False),
        ('multiplicative_translation_metric_split',['group_forced_second_displacement_norm'],'2'),
        ('multiplicative_translation_metric_split',['metric_required_second_displacement_norm'],'3'),
        ('standard_example_s3_order_dimension',['minimum_dimension'],3),
        ('standard_example_s3_order_dimension',['linear_extension_count'],48),
        ('Z6_CRT',['minimum_coordinates'],2),
        ('Z6_CRT',['full_allowed_product_exists'],True),
        ('Z6_CRT',['source_ring','reduced'],True),
        ('Z6_CRT',['field_product_classification','minimum_field_coordinates'],2),
        ('Z4_reduced_factor_obstruction',['coordinate_embedding_exists'],False),
        ('Z4_reduced_factor_obstruction',['source_ring','nonzero_nilpotents'],[{'element':2,'exponent':2}]),
        ('Z4_reduced_factor_obstruction',['field_product_classification','minimum_field_coordinates'],None),
        ('Z4_native_factor',['minimum_coordinates'],1),
        ('cyclic_loop_5',['minimum_permutation_degree'],5),
        ('nonassociative_loop_5',['three_net_incidence_valid'],True),
        ('nonassociative_loop_5',['faithful_composition_matching_exists'],False),
        ('nonassociative_loop_5',['laws','counterexamples','associativity'],[1,1,2,2,4]),
        ('finite_circle_order',['dimension'],2),
        ('finite_circle_order',['hausdorff'],False),
        ('circle_hasse_metric',['minimum_dimension'],2),
        ('cycle_6',['minimum_dimension'],3),
        ('K23_not_partial_cube',['partial_cube'],False),
        ('triangle_not_partial_cube',['partial_cube'],False),
        ('split_retraction',['minimum_typed_function_realization','total_elements'],3),
        ('split_retraction',['defined_compositions'],13),
        ('split_retraction',['generated_native_arrow_count'],5),
        ('split_retraction',['native_generator_exact_coverage'],True),
        ('tetrahedral_alexander',['laws','right_self_distributivity'],True),
        ('tetrahedral_alexander',['native_dimension','minimum_affine_coordinates'],1),
        ('tetrahedral_alexander',['native_dimension','minimum_prime_field_coordinates'],2),
        ('permutation_row_countercode',['laws','right_self_distributivity'],False),
        ('tetrahedral_table_inverse',['latin_affine_realization_exists'],True),
        ('tetrahedral_table_inverse',['recovered_automorphism'],[0,2,3,1]),
        ('tetrahedral_table_inverse',['reconstruction_verified'],True),
        ('tetrahedral_table_inverse',['prime_field_coordinates','minimum_dimension'],2),
        ('nonaffine_idempotent_latin',['latin_affine_realization_exists'],False),
        ('nonaffine_idempotent_latin',['obstruction','law'],'addition_commutativity'),
        ('nonaffine_idempotent_latin',['obstruction','witness'],[1,2,4,3]),
        ('cyclic_nine_table_inverse',['latin_affine_realization_exists'],True),
        ('cyclic_nine_table_inverse',['prime_field_coordinates','exists'],False),
        ('cyclic_nine_table_inverse',['cyclic_coordinates','moduli'],[9]),
        ('cyclic_nine_table_inverse',['cyclic_coordinates','automorphism_matrix'],[[2]]),
        ('cyclic_nine_table_inverse',['cyclic_coordinates','automorphism_inverse_matrix'],[[5]]),
        ('cyclic_nine_table_inverse',['cyclic_coordinates','native_operation_reconstruction_verified'],True),
        ('cyclic_nine_table_inverse',['cyclic_coordinates','minimum_cyclic_coordinates'],1),
        ('tetrahedral_table_inverse',['cyclic_coordinates','minimum_cyclic_coordinates'],2),
        ('tetrahedral_table_inverse',['cyclic_coordinates','coordinate_count_is_claimed_minimum'],True),
        ('affine-three-points',['minimum_mean_dimension'],1),
        ('affine-three-points',['minimum_distribution_dimension'],2),
        ('binary-probability-simplex',['minimum_mean_dimension'],7),
        ('two-valued-face-totality-obstruction',['new_signatures'],[[0,0]]),
        ('four-complement-faces',['minimum_dimension'],3),
        ('four-singleton-faces',['minimum_dimension'],2),
        ('xor-polymatroid',['base_affine_dimension'],2),
        ('copy-polymatroid',['base_affine_dimension'],2),
        ('independent-polymatroid',['base_affine_dimension'],0),
        ('submodularity-obstruction',['submodular'],False),
        ('xor-probability',['venn_atoms_bits'],['0','0','1','0','1','1','-1']),
        ('copy-probability',['venn_atoms_bits'],['0','0','0','0','0','0','1']),
        ('non-dyadic-copy',['entropy_log2_primes',0],{'2':'-2/3','3':'1'}),
        ('half-xor-nonentropic',['finite_valued_entropic'],False),
        ('half-xor-shannon-decomposition',['eight_ray_coefficients'],['0','0','0','0','0','0','0','1/2']),
        ('double-xor-nonbinary',['required_alphabet_size'],4),
        ('inconsistent-affine-halfspaces',['farkas'],{'multipliers':['1','1'],'rhs':'-1'}),
        ('consistent-affine-halfspaces',['point'],['1']),
        ('xor-polytope-inverse',['prefix_compatible'],True),
        ('xor-polytope-inverse',['edge_directions_are_roots'],True),
        ('xor-polytope-inverse',['canonical_base_equals_input_hull'],True),
        ('xor-polytope-inverse',['support_values'],['0','1','1','2','1','2','2','2']),
        ('xor-polytope-inverse',['minimum_affine_dimension'],2),
        ('submodular-support-insufficient',['support_function_submodular'],True),
        ('submodular-support-insufficient',['prefix_compatible'],False),
        ('submodular-support-insufficient',['edge_directions_are_roots'],False),
        ('submodular-support-insufficient',['canonical_base_equals_input_hull'],False),
        ('empty-affine-halfspaces',['point'],['0','0','0']),
        ('quartic_conservative',['energy_conserved'],True),
        ('quartic_damped',['energy_conserved'],False),
        ('quartic_damped',['all_energy_sublevels_forward_invariant'],True),
        ('quartic_damped',['derivative_at_q0_p1'],'-1'),
        ('quartic_antidamped',['all_energy_sublevels_forward_invariant'],False),
        ('hopf_positive',['unique_equilibrium'],['0','0']),
        ('hopf_positive',['nonzero_periodic_orbit','radius_squared'],'1'),
        ('hopf_positive',['standard_area_hamiltonian'],False),
        ('hopf_positive',['quotient_map_injective'],False),
        ('hopf_zero',['origin_regime'],'algebraic attraction'),
        ('hopf_negative',['nonzero_periodic_orbit'],None),
        ('contact_bracket',['involutive'],False),
        ('contact_bracket',['obstruction_value'],'1'),
        ('irrational_torus',['local_integral_submersion_exists'],True),
        ('irrational_torus',['nonconstant_continuous_first_integral_exists'],False),
        ('rational_torus',['smooth_leaf_quotient'],'circle'),
        ('mobius_closed_leaf_obstruction',['all_leaves_closed'],True),
        ('mobius_closed_leaf_obstruction',['hausdorff_leaf_quotient'],True),
        ('mobius_closed_leaf_obstruction',['leaf_relation_closed'],True),
        ('mobius_closed_leaf_obstruction',['leaf_relation_embedded'],False),
        ('mobius_closed_leaf_obstruction',['global_leaf_submersion_exists'],False),
        ('mobius_closed_leaf_obstruction',['transversal_branch_tangent_determinant'],'-2'),
        ('cylinder_simple_foliation',['global_leaf_submersion_exists'],True),
        ('hopf_positive',['flow_leaf_relation_closed_near_cycle'],False),
        ('projectable_not_equivariant',['projectable'],True),
        ('projectable_not_equivariant',['equivariant'],False),
        ('projectable_not_equivariant',['orbit_relation_certificate','closed_embedded_relation'],True),
        ('projectable_not_equivariant',['orbit_relation_certificate','both_projections_submersive'],True),
        ('joint_integrals',['all_integrals_preserved'],True),
        ('joint_integrals',['rank','fiber_dimension_on_regular_domain'],1),
        ('singular_level',['singular_level_invariant'],False),
        ('zero_integral_rank',['rank','regular_domain_nonempty'],False),
        ('zero_vector_full_integrals',['rank','global_submersion'],True),
        ('zero_dimension',['rank','fiber_dimension_on_regular_domain'],0),
        ('quartic_parameter_identity',['lie_derivatives'],[[['-1',[0,2,1]]]]),
        ('hopf_parameter_identity',['all_integrals_preserved'],False),
    ]


def q_mutate_one(result):
    changed = q_copy.deepcopy(result)
    def mutate(value):
        if type(value) is dict:
            # Prefer a dimension/feasibility field over labels or diagnostic counts.
            keys = sorted(value, key=lambda key: (not any(s in key for s in
                          ('minimum','dimension','exist','conserv','inject','submodular','nonnegative')), key))
            for key in keys:
                if key in {'kind','id','model'}:
                    continue
                if type(value[key]) is bool:
                    value[key] = not value[key]
                    return True
                if type(value[key]) is int:
                    value[key] += 1
                    return True
                if type(value[key]) in (dict, list) and mutate(value[key]):
                    return True
        if type(value) is list:
            for i, entry in enumerate(value):
                if type(entry) is bool:
                    value[i] = not entry
                    return True
                if type(entry) is int:
                    value[i] += 1
                    return True
                if type(entry) in (dict, list) and mutate(entry):
                    return True
        return False
    if not mutate(changed):
        changed['forged_absorption_claim'] = True
    return changed


def q_selftest():
    cases = q_cases()
    records = [q_record(spec) for spec in cases]
    by_id = {record['spec']['id']:record['result'] for record in records}
    checks = q_expected_checks()
    for case_id, path, expected in checks:
        if not q_equal(q_path(by_id[case_id], path), expected):
            raise ValueError('independent control failed: ' + case_id + ' ' + repr(path))
    rejected = 0
    for record in records:
        forged = q_copy.deepcopy(record)
        forged['result'] = q_mutate_one(forged['result'])
        try:
            q_verify_record(forged)
        except ValueError:
            rejected += 1
        else:
            raise ValueError('forged certificate was accepted')
    return {'status':'ok', 'cases':len(cases), 'benchmark_groups':8,
            'independent_expected_assertions':len(checks), 'rejected_mutations':rejected,
            'arithmetic':'exact integers, fractions, polynomial coefficients and prime-log forms',
            'unrestricted_synthesis_claimed':False}


def q_main(argv=None):
    parser = q_argparse.ArgumentParser(description='Exact Q67 finite and symbolic certificate verifier; Python stdlib only.')
    subparsers = parser.add_subparsers(dest='command')
    subparsers.add_parser('self-test', help='replay all formal controls and certificate mutations')
    subparsers.add_parser('examples', help='print the complete formal specification bundle')
    analysis = subparsers.add_parser('analyze', help='compute exact certificates from specifications')
    analysis.add_argument('path')
    verification = subparsers.add_parser('verify', help='reject any result differing from exact recomputation')
    verification.add_argument('path')
    verification.add_argument('--specifications', help='bind certificates to an independently supplied original specification file')
    args = parser.parse_args(argv)
    try:
        if args.command is None or args.command == 'self-test':
            output = q_selftest()
        elif args.command == 'examples':
            output = {'schema':'Q67.specifications.v1', 'cases':q_cases()}
        elif args.command == 'analyze':
            specs = q_specs(q_loads(q_pathlib.Path(args.path).read_text(encoding='utf-8')))
            output = {'schema':'Q67.certificates.v1', 'records':[q_record(spec) for spec in specs]}
        else:
            bundle = q_loads(q_pathlib.Path(args.path).read_text(encoding='utf-8'))
            if type(bundle) is not dict or set(bundle) != {'schema','records'} or bundle['schema'] != 'Q67.certificates.v1':
                raise ValueError('unsupported certificate bundle schema')
            records = bundle['records']
            if type(records) is not list or not records:
                raise ValueError('certificate records must be a nonempty list')
            originals = None
            if args.specifications:
                originals = q_specs(q_loads(q_pathlib.Path(args.specifications).read_text(encoding='utf-8')))
                if len(originals) != len(records):
                    raise ValueError('certificate/specification counts differ')
            for i, record in enumerate(records):
                q_verify_record(record, None if originals is None else originals[i])
            output = {'status':'ok', 'verified_records':len(records), 'bound_to_original_specifications':originals is not None}
        print(q_json.dumps(output, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, ArithmeticError, AssertionError, OSError) as exc:
        print(q_json.dumps({'status':'rejected','reason':str(exc)}, sort_keys=True), file=q_sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(q_main())

