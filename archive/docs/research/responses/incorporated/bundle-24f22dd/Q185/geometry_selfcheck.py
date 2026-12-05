#!/usr/bin/env python3
"""Target-independent checks for exact geometry and dimensional degeneracies."""
from fractions import Fraction as F
import json

from geometry import (
    affine_convex, affine_region, area, canonical_region, common_dimension,
    convex_dimension, convex_hull, contains, decode_region, encode_region,
    intersect_all, intersect_convex, intersect_regions, intersect_segments,
    intersection_certificate, offset_convex, offset_region,
    pairwise_min_dimension, point, rectangle, region, region_dimension,
    union_regions, witness_point,
)


def run():
    checks = []

    def check(name, condition):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    square = rectangle(0, 0, 2, 2)
    check("canonical_hull_discards_duplicate_and_collinear_points",
          convex_hull([(2, 2), (1, 0), (0, 0), (2, 0), (0, 2), (0, 0), (1, 1)]) == square)
    check("empty_dimension", convex_dimension([]) == -1)
    check("point_dimension", convex_dimension([(1, 1)]) == 0)
    check("collinear_dimension", convex_dimension([(2, 2), (0, 0), (1, 1)]) == 1)
    check("square_dimension_and_area", convex_dimension(square) == 2 and area(square) == 4)
    check("closed_point_membership", contains(square, (0, 1)) and not contains(square, (-1, 1)))

    check("proper_rational_segment_crossing",
          intersect_segments((0, 0), (3, 1), (0, 1), (2, 0)) == (point(F(6, 5), F(2, 5)),))
    check("collinear_overlap",
          intersect_segments((0, 0), (4, 0), (1, 0), (6, 0)) == convex_hull([(1, 0), (4, 0)]))
    check("collinear_reversed_endpoints",
          intersect_segments((4, 0), (0, 0), (6, 0), (1, 0)) == convex_hull([(1, 0), (4, 0)]))
    check("segment_point_contact", intersect_segments((0, 0), (1, 1), (1, 1), (2, 0)) == (point(1, 1),))
    check("degenerate_segment_point", intersect_segments((1, 1), (1, 1), (0, 0), (2, 2)) == (point(1, 1),))
    check("parallel_disjoint_segments", intersect_segments((0, 0), (2, 0), (0, 1), (2, 1)) == ())

    clip = intersect_convex(square, convex_hull([(-1, 1), (3, 1), (1, 3)]))
    check("polygon_clipping_vertices", clip == convex_hull([(0, 1), (2, 1), (2, 2), (0, 2)]))
    check("point_polygon_intersection", intersect_convex([(1, 1)], square) == (point(1, 1),))
    check("segment_polygon_clipping", intersect_convex([(-1, 1), (3, 1)], square) == convex_hull([(0, 1), (2, 1)]))
    check("polygon_edge_tangency_dimension_one",
          convex_dimension(intersect_convex(square, rectangle(2, 0, 4, 2))) == 1)
    check("polygon_corner_tangency_dimension_zero",
          intersect_convex(square, rectangle(2, 2, 3, 3)) == (point(2, 2),))
    check("polygon_disjoint_dimension_minus_one",
          convex_dimension(intersect_convex(square, rectangle(3, 0, 4, 1))) == -1)

    left, right = rectangle(-3, -1, -2, 1), rectangle(2, -1, 3, 1)
    disconnected = region(left, right)
    check("union_keeps_a_gap", intersect_regions(disconnected, region(rectangle(-1, -1, 1, 1))) == ())
    check("union_intersection_distributes",
          intersect_regions(disconnected, region(rectangle(-4, 0, 4, 2))) ==
          region(rectangle(-3, 0, -2, 1), rectangle(2, 0, 3, 1)))
    check("union_removes_subsumed_pieces", canonical_region([square, [(1, 1)], square]) == (square,))
    check("union_of_no_pieces_is_empty", union_regions() == ())
    check("intersection_of_no_regions_is_plane", intersect_all([]) is None and common_dimension([]) == 2)
    check("plane_intersection_identity", intersect_regions(None, disconnected) == disconnected)
    check("empty_region_absorbs_intersection", intersect_regions((), disconnected) == ())

    triangle_edges = [region([(0, 0), (2, 0)]), region([(2, 0), (1, 2)]), region([(1, 2), (0, 0)])]
    check("pairwise_contacts_need_not_have_a_common_point",
          pairwise_min_dimension(triangle_edges) == 0 and common_dimension(triangle_edges) == -1)
    third = region(rectangle(-2, F(1, 2), 3, F(3, 2)))
    check("distributed_intersection_associativity",
          intersect_regions(intersect_regions(disconnected, region(square)), third) ==
          intersect_regions(disconnected, intersect_regions(region(square), third)))

    check("rectangle_offset_of_point", offset_convex([(1, 2)], F(1, 2), 1) == rectangle(F(1, 2), 1, F(3, 2), 3))
    check("rectangle_offset_of_segment", offset_convex([(0, 0), (2, 0)], 1, 1) == rectangle(-1, -1, 3, 1))
    check("zero_offset_identity", offset_region(disconnected, 0, 0) == disconnected)
    check("singular_affine_image", affine_convex(square, 1, 0, 0, 0) == convex_hull([(0, 0), (2, 0)]))
    check("affine_reflection_normalizes_orientation", area(affine_convex(square, -1, 0, 0, 1)) == 4)
    check("invertible_affine_plane", affine_region(None, 2, 1, 1, 1) is None)
    check("exact_json_roundtrip", decode_region(encode_region(region(clip, [(F(1, 3), F(2, 7))]))) == region(clip, [(F(1, 3), F(2, 7))]))
    check("empty_has_no_witness", witness_point(()) is None)
    check("whole_plane_has_origin_witness", witness_point(None) == point(0, 0))
    certificate = intersection_certificate([region(square), region(rectangle(1, 1, 3, 3))])
    check("intersection_certificate", certificate["dimension"] == 2 and certificate["witness"] == ["3/2", "3/2"])
    return {"passed": len(checks), "checks": checks}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
