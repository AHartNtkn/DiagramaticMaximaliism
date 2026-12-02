"""Exact lower subdivisions, tropical duals, and primitive Viro graphs.

This file is also suitable for textual inclusion in an isolated checker.
It has no executable entry point and imports only the Python standard library.
"""

from fractions import Fraction as tv_Fraction
from itertools import combinations as tv_combinations
from math import gcd as tv_gcd


def tv_q(tv_value):
    if type(tv_value) is not str:
        raise ValueError("A rational must be a canonical rational string")
    try:
        tv_result = tv_Fraction(tv_value)
    except (ValueError, ZeroDivisionError) as tv_error:
        raise ValueError("Invalid rational") from tv_error
    if str(tv_result) != tv_value:
        raise ValueError("Noncanonical rational")
    return tv_result


def tv_cross(tv_a, tv_b, tv_c):
    return ((tv_b[0] - tv_a[0]) * (tv_c[1] - tv_a[1])
            - (tv_b[1] - tv_a[1]) * (tv_c[0] - tv_a[0]))


def tv_hull(tv_indices, tv_support):
    tv_order = sorted(set(tv_indices), key=lambda tv_i: tv_support[tv_i][:2])
    if len(tv_order) < 2:
        return tv_order
    tv_low = []
    for tv_i in tv_order:
        while len(tv_low) >= 2 and tv_cross(
                tv_support[tv_low[-2]], tv_support[tv_low[-1]], tv_support[tv_i]) <= 0:
            tv_low.pop()
        tv_low.append(tv_i)
    tv_high = []
    for tv_i in reversed(tv_order):
        while len(tv_high) >= 2 and tv_cross(
                tv_support[tv_high[-2]], tv_support[tv_high[-1]], tv_support[tv_i]) <= 0:
            tv_high.pop()
        tv_high.append(tv_i)
    return tv_low[:-1] + tv_high[:-1]


def tv_area2(tv_cycle, tv_support):
    return sum(tv_support[tv_cycle[tv_k]][0]
               * tv_support[tv_cycle[(tv_k + 1) % len(tv_cycle)]][1]
               - tv_support[tv_cycle[tv_k]][1]
               * tv_support[tv_cycle[(tv_k + 1) % len(tv_cycle)]][0]
               for tv_k in range(len(tv_cycle)))


def tv_plane(tv_a, tv_b, tv_c):
    tv_determinant = tv_cross(tv_a, tv_b, tv_c)
    if tv_determinant == 0:
        return None
    tv_dx1, tv_dy1 = tv_b[0] - tv_a[0], tv_b[1] - tv_a[1]
    tv_dx2, tv_dy2 = tv_c[0] - tv_a[0], tv_c[1] - tv_a[1]
    tv_dw1, tv_dw2 = tv_b[3] - tv_a[3], tv_c[3] - tv_a[3]
    tv_u = (tv_dw1 * tv_dy2 - tv_dw2 * tv_dy1) / tv_determinant
    tv_v = (tv_dx1 * tv_dw2 - tv_dx2 * tv_dw1) / tv_determinant
    return tv_u, tv_v, tv_a[3] - tv_u * tv_a[0] - tv_v * tv_a[1]


def tv_find(tv_parent, tv_i):
    while tv_parent[tv_i] != tv_i:
        tv_parent[tv_i] = tv_parent[tv_parent[tv_i]]
        tv_i = tv_parent[tv_i]
    return tv_i


def tv_union(tv_parent, tv_i, tv_j):
    tv_i, tv_j = tv_find(tv_parent, tv_i), tv_find(tv_parent, tv_j)
    if tv_i != tv_j:
        tv_parent[max(tv_i, tv_j)] = min(tv_i, tv_j)


def tv_graph(tv_endpoints, tv_segments, tv_pairs, tv_removed_boundary, tv_scope):
    tv_parent = list(range(len(tv_endpoints)))
    for tv_i, tv_j in tv_pairs:
        tv_union(tv_parent, tv_i, tv_j)
    tv_classes = {}
    for tv_i in range(len(tv_endpoints)):
        tv_classes.setdefault(tv_find(tv_parent, tv_i), []).append(tv_i)
    tv_preimages = sorted(tv_classes.values())
    tv_node_for = {}
    for tv_i, tv_group in enumerate(tv_preimages):
        for tv_j in tv_group:
            tv_node_for[tv_j] = tv_i
    tv_edges = []
    tv_adjacency = [[] for tv_group in tv_preimages]
    for tv_segment in tv_segments:
        tv_a, tv_b = [tv_node_for[tv_i] for tv_i in tv_segment["endpoints"]]
        tv_i = tv_segment["id"]
        tv_edges.append({"segment": tv_i, "nodes": [tv_a, tv_b]})
        tv_adjacency[tv_a].append(tv_i)
        tv_adjacency[tv_b].append(tv_i)
    tv_nodes = [{"id": tv_i, "preimages": tv_group,
                 "degree": len(tv_adjacency[tv_i]),
                 "point_in_scope": not any(tv_j in tv_removed_boundary
                                            for tv_j in tv_group)}
                for tv_i, tv_group in enumerate(tv_preimages)]
    tv_components = []
    tv_unseen = set(range(len(tv_nodes)))
    while tv_unseen:
        tv_stack = [min(tv_unseen)]
        tv_vertices, tv_used_edges = set(), set()
        while tv_stack:
            tv_i = tv_stack.pop()
            if tv_i in tv_vertices:
                continue
            tv_vertices.add(tv_i)
            tv_unseen.discard(tv_i)
            for tv_e in tv_adjacency[tv_i]:
                tv_used_edges.add(tv_e)
                tv_a, tv_b = tv_edges[tv_e]["nodes"]
                tv_stack.append(tv_b if tv_a == tv_i else tv_a)
        tv_ends = sorted(tv_i for tv_i in tv_vertices
                         if len(tv_adjacency[tv_i]) == 1)
        if any(len(tv_adjacency[tv_i]) not in (1, 2) for tv_i in tv_vertices):
            raise ValueError("Patchwork graph is not a one-dimensional manifold")
        if len(tv_ends) not in (0, 2):
            raise ValueError("Patchwork path has an invalid number of ends")
        tv_start = tv_ends[0] if tv_ends else min(tv_vertices)
        tv_ordered_nodes, tv_ordered_edges = [tv_start], []
        tv_traversed = set()
        tv_current = tv_start
        while True:
            tv_available = sorted(tv_e for tv_e in tv_adjacency[tv_current]
                                  if tv_e not in tv_traversed)
            if not tv_available:
                break
            tv_e = tv_available[0]
            tv_traversed.add(tv_e)
            tv_ordered_edges.append(tv_e)
            tv_a, tv_b = tv_edges[tv_e]["nodes"]
            tv_current = tv_b if tv_a == tv_current else tv_a
            tv_ordered_nodes.append(tv_current)
        if tv_traversed != tv_used_edges:
            raise ValueError("Patchwork cycle traversal is incomplete")
        tv_components.append({
            "id": len(tv_components), "nodes": sorted(tv_vertices),
            "segments": sorted(tv_used_edges), "ends": tv_ends,
            "topology": "open_interval" if tv_ends else "circle",
            "ordered_nodes": tv_ordered_nodes,
            "ordered_segments": tv_ordered_edges,
            "first_betti": len(tv_used_edges) - len(tv_vertices) + 1})
    return {"scope": tv_scope, "nodes": tv_nodes, "segments": tv_edges,
            "components": tv_components, "component_count": len(tv_components),
            "circle_count": sum(tv_c["topology"] == "circle" for tv_c in tv_components),
            "open_interval_count": sum(tv_c["topology"] == "open_interval"
                                       for tv_c in tv_components),
            "removed_boundary_nodes": [tv_n["id"] for tv_n in tv_nodes
                                       if not tv_n["point_in_scope"]]}


def tv_projective_nesting(tv_support, tv_cells, tv_edges, tv_sheets,
                          tv_segments, tv_toric, tv_projective):
    tv_piece_keys = []
    for tv_sheet in tv_sheets:
        for tv_cell in tv_cells:
            tv_sign_set = {tv_sheet["signs"][tv_i] for tv_i in tv_cell["vertices"]}
            for tv_sign in sorted(tv_sign_set):
                tv_piece_keys.append((tv_sheet["id"], tv_cell["id"], tv_sign))
    tv_piece_id = {tv_key: tv_i for tv_i, tv_key in enumerate(tv_piece_keys)}
    tv_adjacencies = set()
    for tv_e in tv_edges:
        if len(tv_e["cells"]) == 2:
            tv_c, tv_d = tv_e["cells"]
            for tv_sheet in tv_sheets:
                for tv_u in tv_e["vertices"]:
                    tv_sign = tv_sheet["signs"][tv_u]
                    tv_a = tv_piece_id[(tv_sheet["id"], tv_c, tv_sign)]
                    tv_b = tv_piece_id[(tv_sheet["id"], tv_d, tv_sign)]
                    tv_adjacencies.add((min(tv_a, tv_b), max(tv_a, tv_b), 0))
        else:
            tv_c = tv_e["cells"][0]
            tv_nx, tv_ny = tv_e["inward_primitive"]
            tv_mask = (tv_nx % 2) + 2 * (tv_ny % 2)
            tv_at_infinity = all(tv_support[tv_u][0] + tv_support[tv_u][1]
                                 == tv_projective["degree"] for tv_u in tv_e["vertices"])
            for tv_sheet in tv_sheets:
                tv_s = tv_sheet["id"]
                tv_partner = tv_s ^ tv_mask
                if tv_s > tv_partner:
                    continue
                for tv_u in tv_e["vertices"]:
                    tv_a = tv_piece_id[(tv_s, tv_c, tv_sheet["signs"][tv_u])]
                    tv_b = tv_piece_id[(tv_partner, tv_c,
                                        tv_sheets[tv_partner]["signs"][tv_u])]
                    tv_adjacencies.add((min(tv_a, tv_b), max(tv_a, tv_b),
                                        1 if tv_at_infinity else 0))
    tv_parent = list(range(len(tv_piece_keys)))
    tv_lift_parent = list(range(2 * len(tv_piece_keys)))
    for tv_a, tv_b, tv_deck in sorted(tv_adjacencies):
        tv_union(tv_parent, tv_a, tv_b)
        for tv_sheet in range(2):
            tv_union(tv_lift_parent, 2 * tv_a + tv_sheet,
                     2 * tv_b + (tv_sheet ^ tv_deck))
    tv_classes = {}
    for tv_i in range(len(tv_piece_keys)):
        tv_classes.setdefault(tv_find(tv_parent, tv_i), []).append(tv_i)
    tv_regions = []
    tv_region_for = {}
    for tv_group in sorted(tv_classes.values()):
        tv_i = len(tv_regions)
        for tv_p in tv_group:
            tv_region_for[tv_p] = tv_i
        tv_connected_lift = (tv_find(tv_lift_parent, 2 * tv_group[0])
                             == tv_find(tv_lift_parent, 2 * tv_group[0] + 1))
        tv_regions.append({"id": tv_i, "pieces": tv_group,
                           "sphere_lift_components": 1 if tv_connected_lift else 2})
    tv_component_sides = []
    for tv_component in tv_toric["components"]:
        tv_sides = set()
        for tv_e in tv_component["segments"]:
            tv_segment = tv_segments[tv_e]
            tv_s, tv_c = tv_segment["sheet"], tv_segment["cell"]
            tv_a = tv_region_for[tv_piece_id[(tv_s, tv_c, -1)]]
            tv_b = tv_region_for[tv_piece_id[(tv_s, tv_c, 1)]]
            tv_sides.add(tuple(sorted((tv_a, tv_b))))
        if len(tv_sides) != 1:
            raise ValueError("A projective curve component has inconsistent complementary regions")
        tv_component_sides.append({"component": tv_component["id"],
                                    "regions": list(next(iter(tv_sides)))})
    tv_pseudolines = [tv_c["toric_component"] for tv_c in tv_projective["components"]
                     if tv_c["topology"] == "pseudoline"]
    if tv_pseudolines:
        tv_root_sides = tv_component_sides[tv_pseudolines[0]]["regions"]
        if tv_root_sides[0] != tv_root_sides[1]:
            raise ValueError("A pseudoline must border the same complementary region on both sides")
        tv_root = tv_root_sides[0]
    else:
        tv_nonorientable = [tv_r["id"] for tv_r in tv_regions
                            if tv_r["sphere_lift_components"] == 1]
        if len(tv_nonorientable) != 1:
            raise ValueError("An even-degree patchwork needs one nonorientable exterior region")
        tv_root = tv_nonorientable[0]
    tv_tree = [[] for tv_r in tv_regions]
    for tv_sides, tv_component in zip(tv_component_sides, tv_projective["components"]):
        tv_a, tv_b = tv_sides["regions"]
        if tv_component["topology"] == "oval":
            if tv_a == tv_b:
                raise ValueError("An oval must separate two complementary regions")
            tv_id = tv_component["toric_component"]
            tv_tree[tv_a].append((tv_b, tv_id))
            tv_tree[tv_b].append((tv_a, tv_id))
    tv_visited = {tv_root}
    tv_stack = [(tv_root, None, 0)]
    tv_forest = []
    while tv_stack:
        tv_region, tv_parent_oval, tv_depth = tv_stack.pop()
        for tv_other, tv_oval in sorted(tv_tree[tv_region]):
            if tv_oval == tv_parent_oval:
                continue
            if tv_other in tv_visited:
                raise ValueError("Oval complementary-region adjacency is not a tree")
            tv_visited.add(tv_other)
            tv_forest.append({"component": tv_oval, "parent_oval": tv_parent_oval,
                              "depth": tv_depth, "exterior_region": tv_region,
                              "interior_region": tv_other})
            tv_stack.append((tv_other, tv_oval, tv_depth + 1))
    if len(tv_visited) != len(tv_regions):
        raise ValueError("Complementary-region nesting traversal is incomplete")
    return {"root_region": tv_root,
            "pieces": [{"id": tv_i, "sheet": tv_key[0], "cell": tv_key[1],
                        "sign": tv_key[2]} for tv_i, tv_key in enumerate(tv_piece_keys)],
            "piece_adjacencies": [list(tv_t) for tv_t in sorted(tv_adjacencies)],
            "regions": tv_regions, "component_sides": tv_component_sides,
            "oval_forest": sorted(tv_forest, key=lambda tv_r: tv_r["component"]),
            "pseudoline_components": tv_pseudolines}


def tv_viro(tv_support, tv_cells, tv_edges, tv_newton):
    tv_nonprimitive = [tv_c["id"] for tv_c in tv_cells if not tv_c["unimodular"]]
    if tv_nonprimitive:
        return {"status": "unsupported_nonprimitive_subdivision",
                "nonprimitive_cells": tv_nonprimitive,
                "topology_claim": None}
    tv_sheets = []
    tv_lookup_edge = {tuple(tv_e["vertices"]): tv_e["id"] for tv_e in tv_edges}
    tv_segment_specs = []
    tv_endpoint_keys = set()
    for tv_sheet in range(4):
        tv_a, tv_b = tv_sheet % 2, tv_sheet // 2
        tv_signs = [(1 if tv_t[2] > 0 else -1)
                    * (-1 if (tv_a * tv_t[0] + tv_b * tv_t[1]) % 2 else 1)
                    for tv_t in tv_support]
        tv_sheets.append({"id": tv_sheet, "bits": [tv_a, tv_b],
                          "orthant": [1 - 2 * tv_a, 1 - 2 * tv_b],
                          "signs": tv_signs})
        for tv_cell in tv_cells:
            tv_crossed = []
            for tv_i in range(3):
                tv_u, tv_v = tv_cell["vertices"][tv_i], tv_cell["vertices"][(tv_i + 1) % 3]
                if tv_signs[tv_u] != tv_signs[tv_v]:
                    tv_e = tv_lookup_edge[tuple(sorted((tv_u, tv_v)))]
                    tv_key = (tv_sheet, tv_e)
                    tv_endpoint_keys.add(tv_key)
                    tv_crossed.append(tv_key)
            if len(tv_crossed) == 2:
                tv_segment_specs.append((tv_sheet, tv_cell["id"], sorted(tv_crossed)))
            elif tv_crossed:
                raise ValueError("A signed triangle has an invalid cut")
    tv_endpoint_order = sorted(tv_endpoint_keys)
    tv_endpoint_ids = {tv_key: tv_i for tv_i, tv_key in enumerate(tv_endpoint_order)}
    tv_endpoints = []
    for tv_i, (tv_sheet, tv_e) in enumerate(tv_endpoint_order):
        tv_u, tv_v = [tv_support[tv_j] for tv_j in tv_edges[tv_e]["vertices"]]
        tv_x = tv_Fraction(tv_u[0] + tv_v[0], 2)
        tv_y = tv_Fraction(tv_u[1] + tv_v[1], 2)
        tv_sx, tv_sy = tv_sheets[tv_sheet]["orthant"]
        tv_endpoints.append({"id": tv_i, "sheet": tv_sheet, "edge": tv_e,
                             "point": [str(tv_x), str(tv_y)],
                             "reflected_point": [str(tv_sx * tv_x), str(tv_sy * tv_y)],
                             "boundary": len(tv_edges[tv_e]["cells"]) == 1})
    tv_segments = [{"id": tv_i, "sheet": tv_sheet, "cell": tv_cell,
                    "endpoints": [tv_endpoint_ids[tv_key] for tv_key in tv_keys]}
                   for tv_i, (tv_sheet, tv_cell, tv_keys) in enumerate(tv_segment_specs)]
    tv_gluings = []
    tv_toric_pairs, tv_affine_pairs = [], []
    tv_affine_joined, tv_infinity_endpoints = set(), set()
    for tv_e in tv_edges:
        if len(tv_e["cells"]) != 1:
            continue
        tv_nx, tv_ny = tv_e["inward_primitive"]
        tv_mask = (tv_nx % 2) + 2 * (tv_ny % 2)
        if tv_mask == 0:
            raise ValueError("A primitive boundary normal cannot have even coordinates")
        tv_u, tv_v = [tv_support[tv_j] for tv_j in tv_e["vertices"]]
        if tv_u[0] == 0 and tv_v[0] == 0:
            tv_kind = "x_zero"
        elif tv_u[1] == 0 and tv_v[1] == 0:
            tv_kind = "y_zero"
        else:
            tv_kind = "other_toric_boundary"
        for tv_sheet in range(4):
            tv_key = (tv_sheet, tv_e["id"])
            if tv_key not in tv_endpoint_ids:
                continue
            tv_partner = (tv_sheet ^ tv_mask, tv_e["id"])
            if tv_partner not in tv_endpoint_ids:
                raise ValueError("Boundary sign-change pairing is inconsistent")
            tv_i, tv_j = tv_endpoint_ids[tv_key], tv_endpoint_ids[tv_partner]
            if tv_i > tv_j:
                continue
            tv_pair = [tv_i, tv_j]
            tv_toric_pairs.append(tv_pair)
            if tv_kind in ("x_zero", "y_zero"):
                tv_affine_pairs.append(tv_pair)
                tv_affine_joined.update(tv_pair)
            else:
                tv_infinity_endpoints.update(tv_pair)
            tv_gluings.append({"edge": tv_e["id"], "endpoints": tv_pair,
                               "primitive_normal": [tv_nx, tv_ny],
                               "normal_parity": [tv_nx % 2, tv_ny % 2],
                               "boundary_kind": tv_kind})
    tv_boundary = {tv_e["id"] for tv_e in tv_endpoints if tv_e["boundary"]}
    tv_torus = tv_graph(tv_endpoints, tv_segments, [], tv_boundary, "real_torus")
    tv_toric = tv_graph(tv_endpoints, tv_segments, tv_toric_pairs, set(),
                       "real_toric_compactification")
    if tv_toric["open_interval_count"]:
        raise ValueError("A compact primitive patchwork has an unpaired end")
    tv_has_constant = any(tv_t[0] == 0 and tv_t[1] == 0 for tv_t in tv_support)
    if tv_has_constant:
        tv_affine = tv_graph(tv_endpoints, tv_segments, tv_affine_pairs,
                            tv_boundary - tv_affine_joined, "real_affine_plane")
    else:
        tv_affine = {"status": "unsupported_without_nonzero_constant",
                     "reason": "Additional coordinate-axis strata require separate algebraic certification"}
    tv_projective = {"status": "not_standard_degree_triangle"}
    tv_degree = tv_newton["standard_degree"]
    if tv_degree is not None:
        tv_components = []
        for tv_c in tv_toric["components"]:
            tv_infinity_nodes = [tv_i for tv_i in tv_c["nodes"]
                                 if any(tv_j in tv_infinity_endpoints
                                        for tv_j in tv_toric["nodes"][tv_i]["preimages"])]
            tv_parity = len(tv_infinity_nodes) % 2
            tv_components.append({"toric_component": tv_c["id"],
                                   "infinity_intersections": tv_infinity_nodes,
                                   "mod_two_homology": tv_parity,
                                   "topology": "pseudoline" if tv_parity else "oval"})
        tv_ovals = sum(tv_c["topology"] == "oval" for tv_c in tv_components)
        tv_pseudolines = sum(tv_c["topology"] == "pseudoline" for tv_c in tv_components)
        if tv_pseudolines > 1 or tv_pseudolines != tv_degree % 2:
            raise ValueError("Projective patchwork violates degree parity")
        tv_projective = {"status": "certified", "degree": tv_degree,
                         "components": tv_components, "component_count": len(tv_components),
                         "oval_count": tv_ovals, "pseudoline_count": tv_pseudolines,
                         "gluing": "coordinate axes joined; outer diamond boundary identified antipodally"}
        tv_projective["nesting"] = tv_projective_nesting(
            tv_support, tv_cells, tv_edges, tv_sheets, tv_segments, tv_toric, tv_projective)
    tv_denominator = 1
    for tv_t in tv_support:
        tv_denominator = (tv_denominator * tv_t[3].denominator
                          // tv_gcd(tv_denominator, tv_t[3].denominator))
    tv_minimum = min(tv_t[3] for tv_t in tv_support)
    tv_exponents = [tv_denominator * (tv_t[3] - tv_minimum) for tv_t in tv_support]
    if any(tv_e.denominator != 1 for tv_e in tv_exponents):
        raise ValueError("Family weights did not become integers")
    tv_bound = tv_newton["interior_lattice_points"] + 1
    if tv_toric["component_count"] > tv_bound:
        raise ValueError("Primitive regular patchwork violates Harnack's bound")
    return {"status": "certified_primitive_patchwork",
            "asymptotic_family": {"parameter": "s", "weight_denominator": tv_denominator,
                                   "removed_weight": str(tv_minimum),
                                   "integer_exponents": [tv_e.numerator for tv_e in tv_exponents],
                                   "quantifier": "exists epsilon>0, for every 0<s<epsilon",
                                   "finite_parameter_certified": False},
            "sheets": tv_sheets, "endpoints": tv_endpoints, "segments": tv_segments,
            "boundary_gluings": tv_gluings, "real_torus": tv_torus,
            "affine_plane": tv_affine, "real_toric": tv_toric,
            "projective": tv_projective,
            "harnack": {"genus": tv_newton["interior_lattice_points"],
                         "bound": tv_bound, "component_count": tv_toric["component_count"],
                         "satisfies_bound": True,
                         "maximal": tv_toric["component_count"] == tv_bound}}


def tv_dispatch(tv_job):
    if type(tv_job) is not dict or tv_job.get("kind") != "tropical":
        raise ValueError("Expected a tropical job")
    if set(tv_job) - {"kind", "terms", "viro"}:
        raise ValueError("Unknown tropical job field")
    tv_terms = tv_job.get("terms")
    if type(tv_terms) is not list or len(tv_terms) < 3:
        raise ValueError("A tropical job needs a two-dimensional finite support")
    if type(tv_job.get("viro", True)) is not bool:
        raise ValueError("viro must be a boolean")
    tv_support = []
    tv_seen = set()
    for tv_t in tv_terms:
        if type(tv_t) is not list or len(tv_t) != 4:
            raise ValueError("Each term is [i,j,coefficient,weight]")
        tv_i, tv_j = tv_t[:2]
        if type(tv_i) is not int or type(tv_j) is not int or tv_i < 0 or tv_j < 0:
            raise ValueError("Exponents must be nonnegative integers")
        if (tv_i, tv_j) in tv_seen:
            raise ValueError("Duplicate support exponent")
        tv_seen.add((tv_i, tv_j))
        tv_c, tv_w = tv_q(tv_t[2]), tv_q(tv_t[3])
        if tv_c == 0:
            raise ValueError("Zero coefficients must be removed from the support")
        tv_support.append((tv_i, tv_j, tv_c, tv_w))
    tv_support.sort(key=lambda tv_t: tv_t[:2])
    tv_hull_vertices = tv_hull(range(len(tv_support)), tv_support)
    if len(tv_hull_vertices) < 3:
        raise ValueError("The Newton polygon must have affine dimension two")
    tv_polygon_area = tv_area2(tv_hull_vertices, tv_support)
    tv_boundary_length = 0
    for tv_i in range(len(tv_hull_vertices)):
        tv_a = tv_support[tv_hull_vertices[tv_i]]
        tv_b = tv_support[tv_hull_vertices[(tv_i + 1) % len(tv_hull_vertices)]]
        tv_boundary_length += tv_gcd(abs(tv_b[0] - tv_a[0]), abs(tv_b[1] - tv_a[1]))
    tv_pick_numerator = tv_polygon_area - tv_boundary_length + 2
    if tv_pick_numerator < 0 or tv_pick_numerator % 2:
        raise ValueError("Invalid lattice polygon data")
    tv_degree = None
    if len(tv_hull_vertices) == 3:
        tv_coordinates = [tv_support[tv_i][:2] for tv_i in tv_hull_vertices]
        if (tv_coordinates[0] == (0, 0) and tv_coordinates[1][1] == 0
                and tv_coordinates[2][0] == 0
                and tv_coordinates[1][0] == tv_coordinates[2][1]):
            tv_degree = tv_coordinates[1][0]
    tv_newton = {"vertices": tv_hull_vertices, "normalized_area": tv_polygon_area,
                 "boundary_lattice_points": tv_boundary_length,
                 "interior_lattice_points": tv_pick_numerator // 2,
                 "standard_degree": tv_degree}
    tv_planes = {}
    for tv_indices in tv_combinations(range(len(tv_support)), 3):
        tv_p = tv_plane(*(tv_support[tv_i] for tv_i in tv_indices))
        if tv_p is None or tv_p in tv_planes:
            continue
        tv_a, tv_b, tv_c = tv_p
        tv_slacks = [tv_t[3] - tv_a * tv_t[0] - tv_b * tv_t[1] - tv_c
                     for tv_t in tv_support]
        if any(tv_s < 0 for tv_s in tv_slacks):
            continue
        tv_equal = [tv_i for tv_i, tv_s in enumerate(tv_slacks) if tv_s == 0]
        tv_vertices = tv_hull(tv_equal, tv_support)
        tv_planes[tv_p] = (tv_vertices, tv_equal, tv_slacks)
    tv_cells = []
    tv_vertex_coordinates = []
    for tv_p, (tv_vertices, tv_equal, tv_slacks) in sorted(
            tv_planes.items(), key=lambda tv_item: tuple(tv_item[1][0])):
        tv_a2 = tv_area2(tv_vertices, tv_support)
        tv_cells.append({"id": len(tv_cells), "vertices": tv_vertices,
                         "support_on_plane": tv_equal,
                         "plane": [str(tv_q_) for tv_q_ in tv_p],
                         "support_slacks": [str(tv_s) for tv_s in tv_slacks],
                         "normalized_area": tv_a2,
                         "unimodular": len(tv_vertices) == 3 and tv_a2 == 1})
        tv_vertex_coordinates.append((-tv_p[0], -tv_p[1]))
    if not tv_cells or sum(tv_c["normalized_area"] for tv_c in tv_cells) != tv_polygon_area:
        raise ValueError("Lower cells do not tile the Newton polygon")
    tv_incidence = {}
    for tv_cell in tv_cells:
        tv_vertices = tv_cell["vertices"]
        for tv_i in range(len(tv_vertices)):
            tv_u, tv_v = tv_vertices[tv_i], tv_vertices[(tv_i + 1) % len(tv_vertices)]
            tv_key = tuple(sorted((tv_u, tv_v)))
            tv_incidence.setdefault(tv_key, []).append((tv_cell["id"], tv_u, tv_v))
    tv_edges = []
    tv_tropical_edges = []
    tv_balancing = [[] for tv_cell in tv_cells]
    tv_dual_parent = list(range(len(tv_cells)))
    for tv_key, tv_incident in sorted(tv_incidence.items()):
        if len(tv_incident) not in (1, 2):
            raise ValueError("A subdivision edge has invalid cell incidence")
        tv_id = len(tv_edges)
        tv_cell, tv_u, tv_v = tv_incident[0]
        tv_a, tv_b = tv_support[tv_u], tv_support[tv_v]
        tv_dx, tv_dy = tv_b[0] - tv_a[0], tv_b[1] - tv_a[1]
        tv_multiplicity = tv_gcd(abs(tv_dx), abs(tv_dy))
        tv_normal = [-tv_dy // tv_multiplicity, tv_dx // tv_multiplicity]
        tv_record = {"id": tv_id, "vertices": list(tv_key),
                      "cells": [tv_t[0] for tv_t in tv_incident],
                      "lattice_length": tv_multiplicity}
        tv_tropical = {"id": tv_id, "dual_edge": tv_id,
                        "weight": tv_multiplicity,
                        "primitive_direction": tv_normal,
                        "from_vertex": tv_cell}
        if len(tv_incident) == 1:
            tv_record["inward_primitive"] = tv_normal
            tv_tropical.update({"kind": "ray", "to_vertex": None})
        else:
            tv_other = tv_incident[1][0]
            tv_step = [tv_vertex_coordinates[tv_other][tv_k]
                       - tv_vertex_coordinates[tv_cell][tv_k] for tv_k in range(2)]
            tv_k = 0 if tv_normal[0] else 1
            tv_scale = tv_step[tv_k] / tv_normal[tv_k]
            if tv_scale <= 0 or any(tv_step[tv_k] != tv_scale * tv_normal[tv_k]
                                    for tv_k in range(2)):
                raise ValueError("Dual edge direction does not agree with the lower hull")
            tv_tropical.update({"kind": "bounded", "to_vertex": tv_other,
                                 "parameter_length": str(tv_scale)})
            tv_union(tv_dual_parent, tv_cell, tv_other)
        for tv_cell_i, tv_u_i, tv_v_i in tv_incident:
            tv_a_i, tv_b_i = tv_support[tv_u_i], tv_support[tv_v_i]
            tv_dx_i, tv_dy_i = tv_b_i[0] - tv_a_i[0], tv_b_i[1] - tv_a_i[1]
            tv_balancing[tv_cell_i].append({
                "edge": tv_id, "weight": tv_multiplicity,
                "outgoing_primitive": [-tv_dy_i // tv_multiplicity,
                                        tv_dx_i // tv_multiplicity],
                "weighted_vector": [-tv_dy_i, tv_dx_i]})
        tv_edges.append(tv_record)
        tv_tropical_edges.append(tv_tropical)
    tv_tropical_vertices = []
    for tv_i, tv_xy in enumerate(tv_vertex_coordinates):
        tv_balance = [sum(tv_t["weighted_vector"][tv_k] for tv_t in tv_balancing[tv_i])
                      for tv_k in range(2)]
        if tv_balance != [0, 0]:
            raise ValueError("Tropical balancing failed")
        tv_tropical_vertices.append({"id": tv_i, "dual_cell": tv_i,
                                     "point": [str(tv_x) for tv_x in tv_xy],
                                     "incident": tv_balancing[tv_i],
                                     "balance": tv_balance})
    tv_components = len({tv_find(tv_dual_parent, tv_i) for tv_i in range(len(tv_cells))})
    tv_bounded = sum(tv_e["kind"] == "bounded" for tv_e in tv_tropical_edges)
    tv_output = {"kind": "tropical",
                 "convention": "min(weight + i*X + j*Y)",
                 "terms": [[tv_t[0], tv_t[1], str(tv_t[2]), str(tv_t[3])]
                           for tv_t in tv_support],
                 "newton": tv_newton,
                 "subdivision": {"cells": tv_cells, "edges": tv_edges,
                                  "unimodular": all(tv_c["unimodular"] for tv_c in tv_cells)},
                 "tropical": {"vertices": tv_tropical_vertices, "edges": tv_tropical_edges,
                               "component_count": tv_components,
                               "bounded_cycle_rank": tv_bounded - len(tv_cells) + tv_components}}
    tv_output["viro"] = (tv_viro(tv_support, tv_cells, tv_edges, tv_newton)
                         if tv_job.get("viro", True) else {"status": "not_requested"})
    return tv_output
