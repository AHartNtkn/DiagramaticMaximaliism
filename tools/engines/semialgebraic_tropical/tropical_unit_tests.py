"""Independent exact-coordinate checks for the tropical and Viro subsystem."""

from fractions import Fraction as tvt_Fraction
from pathlib import Path as tvt_Path
import ast as tvt_ast
import json as tvt_json
import random as tvt_random
import runpy as tvt_runpy
import time as tvt_time


def tvt_require(tvt_condition, tvt_message):
    if not tvt_condition:
        raise RuntimeError(tvt_message)


def tvt_coordinate_components(tvt_viro, tvt_degree, tvt_scope):
    """Build graphs by coordinates, without primitive normals or union-find."""
    tvt_adjacency = {}
    tvt_segment_endpoints = {}
    for tvt_segment in tvt_viro["segments"]:
        tvt_keys = []
        for tvt_eid in tvt_segment["endpoints"]:
            tvt_ep = tvt_viro["endpoints"][tvt_eid]
            tvt_p = tuple(tvt_Fraction(tvt_q) for tvt_q in tvt_ep["reflected_point"])
            if tvt_scope == "torus":
                tvt_key = (tvt_ep["sheet"], tvt_p)
            elif tvt_scope == "affine":
                tvt_key = tvt_p
            else:
                tvt_key = (min(tvt_p, (-tvt_p[0], -tvt_p[1]))
                           if abs(tvt_p[0]) + abs(tvt_p[1]) == tvt_degree else tvt_p)
            tvt_keys.append(tvt_key)
        tvt_a, tvt_b = tvt_keys
        tvt_sid = tvt_segment["id"]
        tvt_segment_endpoints[tvt_sid] = (tvt_a, tvt_b)
        tvt_adjacency.setdefault(tvt_a, []).append((tvt_b, tvt_sid))
        tvt_adjacency.setdefault(tvt_b, []).append((tvt_a, tvt_sid))
    tvt_unseen = set(tvt_adjacency)
    tvt_components = []
    while tvt_unseen:
        tvt_start = min(tvt_unseen)
        tvt_unseen.remove(tvt_start)
        tvt_stack, tvt_nodes, tvt_segments = [tvt_start], set(), set()
        while tvt_stack:
            tvt_node = tvt_stack.pop()
            tvt_nodes.add(tvt_node)
            for tvt_other, tvt_eid in tvt_adjacency[tvt_node]:
                tvt_segments.add(tvt_eid)
                if tvt_other in tvt_unseen:
                    tvt_unseen.remove(tvt_other)
                    tvt_stack.append(tvt_other)
        tvt_ends = sum(len(tvt_adjacency[tvt_node]) == 1 for tvt_node in tvt_nodes)
        tvt_require(tvt_ends in (0, 2), "Independent coordinate graph has invalid ends")
        tvt_parity = (sum(abs(tvt_node[0]) + abs(tvt_node[1]) == tvt_degree
                          for tvt_node in tvt_nodes) % 2
                       if tvt_scope == "projective" else None)
        tvt_components.append({"segments": sorted(tvt_segments),
                               "topology": "open_interval" if tvt_ends else "circle",
                               "parity": tvt_parity})
    return sorted(tvt_components, key=lambda tvt_c: tvt_c["segments"])


def tvt_check_graphs(tvt_viro, tvt_degree):
    for tvt_scope, tvt_key in (("torus", "real_torus"), ("affine", "affine_plane"),
                               ("projective", "real_toric")):
        tvt_actual = tvt_coordinate_components(tvt_viro, tvt_degree, tvt_scope)
        tvt_expected = sorted(tvt_viro[tvt_key]["components"],
                              key=lambda tvt_c: tvt_c["segments"])
        tvt_require(len(tvt_actual) == len(tvt_expected), "Scope component count mismatch")
        for tvt_a, tvt_e in zip(tvt_actual, tvt_expected):
            tvt_require(tvt_a["segments"] == tvt_e["segments"],
                        "Coordinate and incidence quotients disagree on component membership")
            tvt_require(tvt_a["topology"] == tvt_e["topology"],
                        "Coordinate and incidence quotients disagree on open ends")
            if tvt_scope == "projective":
                tvt_p = tvt_viro["projective"]["components"][tvt_e["id"]]
                tvt_require(tvt_a["parity"] == tvt_p["mod_two_homology"],
                            "Independent antipodal crossing parity mismatch")


def tvt_main():
    tvt_begin = tvt_time.perf_counter_ns()
    tvt_folder = tvt_Path(__file__).resolve().parent
    tvt_source = tvt_folder / "tropical_part.py"
    tvt_namespace = tvt_runpy.run_path(str(tvt_source))
    for tvt_node in tvt_ast.walk(tvt_ast.parse(tvt_source.read_text(encoding="utf-8"))):
        tvt_require(not isinstance(tvt_node, tvt_ast.Assert), "Assertion in tropical source")
        if isinstance(tvt_node, tvt_ast.Constant):
            tvt_require(type(tvt_node.value).__name__ != "float", "Nonrational source literal")
        if isinstance(tvt_node, (tvt_ast.FunctionDef, tvt_ast.ClassDef)):
            tvt_require(tvt_node.name.startswith("tv_"), "Unprefixed public declaration")
    tvt_dispatch = tvt_namespace["tv_dispatch"]
    tvt_viro = tvt_namespace["tv_viro"]
    tvt_points = [(tvt_i, tvt_j) for tvt_i in range(4) for tvt_j in range(4 - tvt_i)]
    tvt_terms = [[tvt_i, tvt_j, "1", str(tvt_i * tvt_i + tvt_i * tvt_j + tvt_j * tvt_j)]
                 for tvt_i, tvt_j in tvt_points]
    tvt_base = tvt_dispatch({"kind": "tropical", "terms": tvt_terms})
    tvt_require(len(tvt_base["subdivision"]["cells"]) == 9, "Expected nine cubic triangles")
    tvt_require(tvt_base["subdivision"]["unimodular"], "Cubic subdivision is not primitive")
    tvt_require(tvt_base["tropical"]["bounded_cycle_rank"] == 1, "Wrong cubic tropical cycle rank")
    tvt_histogram = {}
    for tvt_mask in range(1024):
        tvt_support = [(tvt_i, tvt_j,
                        tvt_Fraction(-1 if (tvt_mask >> tvt_z) & 1 else 1),
                        tvt_Fraction(tvt_i * tvt_i + tvt_i * tvt_j + tvt_j * tvt_j))
                       for tvt_z, (tvt_i, tvt_j) in enumerate(tvt_points)]
        tvt_v = tvt_viro(tvt_support, tvt_base["subdivision"]["cells"],
                         tvt_base["subdivision"]["edges"], tvt_base["newton"])
        tvt_check_graphs(tvt_v, 3)
        tvt_count = tvt_v["projective"]["component_count"]
        tvt_histogram[tvt_count] = tvt_histogram.get(tvt_count, 0) + 1
    tvt_require(tvt_histogram == {1: 512, 2: 512}, "Cubic sign classification changed")
    tvt_rng = tvt_random.Random(7919)
    for tvt_degree in (1, 2, 4, 5):
        tvt_terms_d = [[tvt_i, tvt_j, "1", str(tvt_i * tvt_i + tvt_i * tvt_j + tvt_j * tvt_j)]
                       for tvt_i in range(tvt_degree + 1)
                       for tvt_j in range(tvt_degree + 1 - tvt_i)]
        tvt_c = tvt_dispatch({"kind": "tropical", "terms": tvt_terms_d})
        for tvt_unused in range(12):
            tvt_support = [(tvt_t[0], tvt_t[1], tvt_Fraction(tvt_rng.choice((-1, 1))),
                            tvt_Fraction(tvt_t[3])) for tvt_t in tvt_terms_d]
            tvt_v = tvt_viro(tvt_support, tvt_c["subdivision"]["cells"],
                             tvt_c["subdivision"]["edges"], tvt_c["newton"])
            tvt_check_graphs(tvt_v, tvt_degree)
    for tvt_unused in range(25):
        tvt_weighted = [[tvt_i, tvt_j, str(tvt_rng.choice((-2, 1, 3))),
                         str(tvt_Fraction(tvt_rng.randrange(-12, 13), tvt_rng.randrange(1, 5)))]
                        for tvt_i in range(4) for tvt_j in range(4)]
        tvt_c = tvt_dispatch({"kind": "tropical", "terms": tvt_weighted})
        tvt_require(sum(tvt_cell["normalized_area"] for tvt_cell in tvt_c["subdivision"]["cells"])
                    == 18, "Rational-weight lower hull fails area conservation")
    tvt_coarse = tvt_dispatch({"kind": "tropical", "terms": [
        [0, 0, "1", "0"], [0, 2, "-1", "0"], [2, 0, "-1", "0"],
        [2, 2, "1", "0"], [1, 1, "1", "1"]]})
    tvt_require(len(tvt_coarse["subdivision"]["cells"]) == 1, "Coplanar face was split")
    tvt_require(len(tvt_coarse["subdivision"]["cells"][0]["vertices"]) == 4,
                "Coplanar quadrilateral was not retained")
    tvt_require(all(tvt_e["weight"] == 2 for tvt_e in tvt_coarse["tropical"]["edges"]),
                "Lattice multiplicity was discarded")
    tvt_require(tvt_coarse["viro"]["status"] == "unsupported_nonprimitive_subdivision",
                "Nonprimitive topology was claimed")
    tvt_require(tvt_dispatch({"kind": "tropical", "terms": list(reversed(tvt_terms))}) == tvt_base,
                "Canonical support permutation changed the certificate")
    tvt_good = [[0, 0, "1", "0"], [1, 0, "1", "0"], [0, 1, "1", "0"]]
    tvt_bad_jobs = [
        {"kind": "tropical", "terms": [[0, 0, "1", "0"], [1, 0, "1", "0"], [0, 1, "0", "0"]]},
        {"kind": "tropical", "terms": [[0, 0, "1", "0"], [1, 0, "1", "0"], [0, 1, "1.0", "0"]]},
        {"kind": "tropical", "terms": [[0, 0, "1", "0"], [1, 0, "1", "0"], [2, 0, "1", "0"]]},
        {"kind": "tropical", "terms": tvt_good, "extra": 1},
        {"kind": "tropical", "terms": tvt_good, "viro": 1},
        {"kind": "tropical", "terms": tvt_good + [[0, 0, "-1", "0"]]},
        {"kind": "tropical", "terms": [[False, 0, "1", "0"], [1, 0, "1", "0"], [0, 1, "1", "0"]]},
    ]
    for tvt_bad in tvt_bad_jobs:
        try:
            tvt_dispatch(tvt_bad)
        except ValueError:
            pass
        else:
            raise RuntimeError("Malformed tropical job was accepted")
    tvt_without_constant = tvt_dispatch({"kind": "tropical", "terms": [
        [1, 0, "1", "0"], [0, 1, "1", "0"], [1, 1, "1", "0"]]})
    tvt_require(tvt_without_constant["viro"]["affine_plane"]["status"]
                == "unsupported_without_nonzero_constant",
                "Affine origin stratum was silently omitted")
    tvt_example_path = tvt_folder / "tropical_examples.json"
    if tvt_example_path.exists():
        tvt_examples = tvt_json.loads(tvt_example_path.read_text(encoding="utf-8"))
        for tvt_example in tvt_examples["examples"]:
            tvt_require(tvt_dispatch(tvt_example["job"]) == tvt_example["certificate"],
                        "Saved tropical certificate differs from exact replay")
    tvt_elapsed = (tvt_time.perf_counter_ns() - tvt_begin) // 1000000
    print("tropical_unit_tests: passed 1024 cubic sign assignments, 48 other sign cases, "
          "25 rational hulls, scope/parity/malformed checks; milliseconds=" + str(tvt_elapsed))


if __name__ == "__main__":
    tvt_main()
