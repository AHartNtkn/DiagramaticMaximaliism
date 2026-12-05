#!/usr/bin/env python3
"""Prepared controls for Q185 request 02, fixed before any heldout case.

This file is NOT a resource of the blind runtime planner.  It implements a
single-interval obstruction, a strong assignment-filter road control, and a
separately named prepared witness-site fallback.  None is a blind invention
success.  No branch inspects a native subject name, title, or target identity.

Examples of command syntax (PACKET is a path supplied after method freeze):
    python3 controls.py selfcheck
    python3 controls.py inspect PACKET --out CONTROL_DIRECTORY
    python3 controls.py fallback PACKET --dimension 0 --out SCENE_FILE

Only the selfcheck is run before freeze.  It exhaustively enumerates abstract
antichains, with transient native encodings; it authors no heldout problem.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from html import escape
from itertools import combinations
import json
from pathlib import Path
import textwrap

from native import Native, load
from visual import read_bool, scene_regions, validate_scene
from geometry import common_dimension


def _subsets(values, include_empty=True):
    values = tuple(values)
    for size in range(0 if include_empty else 1, len(values) + 1):
        yield from combinations(values, size)


def _canonical_query(native, query):
    requested = set(query)
    if not requested <= set(native.items):
        raise ValueError("Unknown native item in control query")
    return tuple(item for item in native.items if item in requested)


def _witness_indices(native, query):
    return tuple(index for index in range(len(native.assignments))
                 if all(native.satisfaction[item][index] for item in query))


INTERVAL_PROOF = {
    "control_convention":
        "One bounded real interval per native item, all on one line; a query reads their common intersection.",
    "closed_intervals": [
        "Write interval i as [l_i,u_i]. Singleton satisfiability gives l_i<=u_i.",
        "Let L=max_i l_i and U=min_i u_i, attained at items i and j.",
        "If i=j, singleton satisfiability gives L<=U. If i differs from j, their pair intersection gives l_i<=u_j, hence L<=U.",
        "Consequently L belongs to every interval. A pairwise satisfiable subfamily cannot have empty common intersection."
    ],
    "strict_intervals": [
        "Write interval i as (l_i,u_i). Singleton satisfiability gives l_i<u_i.",
        "Let L=max_i l_i and U=min_i u_i, attained at items i and j.",
        "If i=j, singleton satisfiability gives L<U. If i differs from j, their pair intersection gives l_i<u_j, hence L<U.",
        "The midpoint (L+U)/2 belongs to every open interval. Equivalently, the corresponding closed segments have a common segment of positive length."
    ],
    "conclusion":
        "A native subfamily with every singleton and pair satisfiable but an unsatisfiable conjunction cannot be depicted faithfully by this interval convention, for any parameter values."
}


def interval_reuse_obstruction(native: Native):
    """A sufficient obstruction to one-interval-per-item reuse, never a solver."""
    examined = 0
    for query in _subsets(native.items, include_empty=False):
        if len(query) < 3:
            continue
        examined += 1
        if native.answer(query):
            continue
        small = tuple(part for size in (1, 2) for part in combinations(query, size))
        if not all(native.answer(part) for part in small):
            continue
        small_certificates = []
        for part in small:
            index = _witness_indices(native, part)[0]
            small_certificates.append({
                "query": list(part), "witness_index": index,
                "native_witness": native.assignments[index],
            })
        exhausted = []
        for index, assignment in enumerate(native.assignments):
            failed = [item for item in query if not native.satisfaction[item][index]]
            assert failed
            exhausted.append({"assignment_index": index,
                              "native_assignment": assignment,
                              "failed_items": failed})
        return {
            "status": "obstruction",
            "control_only": True,
            "query": list(query),
            "native_joint_answer": False,
            "singleton_and_pair_certificates": small_certificates,
            "exhaustive_native_refutation": exhausted,
            "subfamilies_examined_before_certificate": examined,
            "proof": deepcopy(INTERVAL_PROOF),
        }
    return {
        "status": "no_obstruction_found",
        "control_only": True,
        "subfamilies_examined": examined,
        "conclusion":
            "This particular obstruction is absent. No faithful interval depiction or successful transfer is claimed.",
        "proof_rule_checked": deepcopy(INTERVAL_PROOF),
    }


def _road_trace(native, query):
    query = _canonical_query(native, query)
    surviving = tuple(range(len(native.assignments)))
    prefixes = [{"applied": [], "surviving_assignment_indices": list(surviving)}]
    steps = []
    for position, item in enumerate(query):
        before = surviving
        surviving = tuple(index for index in before if native.satisfaction[item][index])
        discarded = [index for index in before if index not in surviving]
        steps.append({
            "item": item,
            "from_prefix": position,
            "to_prefix": position + 1,
            "before": list(before),
            "after": list(surviving),
            "discarded_assignment_indices": discarded,
            "discarded_fail_this_item": all(not native.satisfaction[item][index]
                                            for index in discarded),
        })
        prefix = query[:position + 1]
        expected = _witness_indices(native, prefix)
        assert surviving == expected
        prefixes.append({"applied": list(prefix),
                         "surviving_assignment_indices": list(surviving)})
    expected_witnesses = tuple(native.assignments[index] for index in surviving)
    assert expected_witnesses == native.witnesses(query)
    return {
        "query": list(query), "states": prefixes, "steps": steps,
        "answer": bool(surviving),
        "native_witness_index": surviving[0] if surviving else None,
        "native_witness": native.assignments[surviving[0]] if surviving else None,
        "all_surviving_assignments": list(expected_witnesses),
    }


def road_control(native: Native, query=None):
    """Use the strongest prepared filtering path, with explicit native labels."""
    requested = native.goal if query is None else query
    primary = _road_trace(native, requested)
    queries = [_road_trace(native, query) for query in _subsets(native.items)]
    assert all(record["answer"] == native.answer(record["query"]) for record in queries)
    return {
        "control": "prepared_assignment_filter_road",
        "control_only": True,
        "assignment_legend": [
            {"index": index, "assignment": assignment}
            for index, assignment in enumerate(native.assignments)
        ],
        "native_formulas": {item: native.formula[item] for item in native.items},
        "primary": primary,
        "all_subset_queries": queries,
        "nonempty_queries_verified": len(native.queries),
        "empty_query_verified": True,
        "proof": [
            "Initially every native assignment survives, exactly the witnesses of the empty conjunction.",
            "Filtering by item p retains precisely the previous witnesses at which p is true.",
            "Induction on the applied item list identifies every displayed survivor list with the witnesses of that prefix conjunction.",
            "A nonempty terminal list gives a native witness by its visible assignment index. An empty list proves that every assignment has been rejected by an applied native item.",
            "This solves the native finite conjunction question. It is a supplied path convention and does not choose another geometric medium."
        ],
    }


def render_road_svg(native: Native, result, path=None):
    """An explicit filtering path; assignment indices and their legend are visible."""
    trace = result["primary"]
    legend_lines = ["Native assignment indices (all assignments):"]
    for entry in result["assignment_legend"]:
        text = str(entry["index"]) + ": " + ", ".join(
            name + "=" + str(value) for name, value in entry["assignment"].items())
        legend_lines.extend(textwrap.wrap(text, 50) or [""])
    legend_lines += ["", "Native item formulas (prefix syntax):"]
    for item in native.items:
        text = item + " = " + json.dumps(native.formula[item], separators=(",", ":"))
        legend_lines.extend(textwrap.wrap(text, 50) or [""])
    width = 1180
    height = max(270 + 140 * len(trace["states"]), 190 + 25 * len(legend_lines))
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><marker id="road-arrow" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L9,5 L0,10 Z" fill="#334155"/></marker></defs>',
        f'<rect width="{width}" height="{height}" fill="#fbfcfe"/>',
        '<text x="28" y="36" font-family="sans-serif" font-size="24" font-weight="bold">Prepared road control: filter native assignments</text>',
        '<text x="28" y="65" font-family="sans-serif" font-size="15">Question: one assignment satisfying ' + escape(", ".join(trace["query"]) or "the empty conjunction") + '?</text>',
    ]
    for position, state in enumerate(trace["states"]):
        x, y, node_width, node_height = 38, 100 + position * 140, 480, 96
        parts.append(f'<rect x="{x}" y="{y}" width="{node_width}" height="{node_height}" rx="8" fill="#edf4fb" stroke="#236394" stroke-width="2"/>')
        label = "START: no items applied" if not state["applied"] else "After " + ", ".join(state["applied"])
        parts.append(f'<text x="{x+18}" y="{y+25}" font-family="sans-serif" font-size="16">{escape(label)}</text>')
        indices = state["surviving_assignment_indices"]
        rows = [indices[i:i+8] for i in range(0, len(indices), 8)] or [[]]
        for line, values in enumerate(rows):
            text = ("survivors: " if line == 0 else "           ") + "[" + ", ".join(map(str, values)) + "]"
            parts.append(f'<text x="{x+18}" y="{y+52+line*23}" font-family="monospace" font-size="16">{escape(text)}</text>')
        if position < len(trace["steps"]):
            item = trace["steps"][position]["item"]
            parts.append(f'<path d="M 278 {y+node_height} L 278 {y+140}" fill="none" stroke="#334155" stroke-width="2" marker-end="url(#road-arrow)"/>')
            parts.append(f'<text x="294" y="{y+124}" font-family="sans-serif" font-size="17">keep assignments satisfying {escape(item)}</text>')
    for line, text in enumerate(legend_lines):
        parts.append(f'<text x="620" y="{115+line*25}" font-family="monospace" font-size="15">{escape(text)}</text>')
    footer = "Read the final survivor list. A listed index names a native witness; [] means no native assignment survives."
    parts.append(f'<text x="28" y="{height-56}" font-family="sans-serif" font-size="14">{escape(footer)}</text>')
    parts.append(f'<text x="28" y="{height-30}" font-family="sans-serif" font-size="14">This is a prepared path convention, not a blind invention result.</text>')
    parts.append('</svg>')
    svg = "\n".join(parts)
    if path is not None:
        Path(path).write_text(svg + "\n", encoding="utf-8")
    return svg


def _maximal_satisfiable_subfamilies(native):
    true = [frozenset(query) for query in _subsets(native.items) if native.answer(query)]
    facets = [query for query in true if not any(query < other for other in true)]
    order = {item: position for position, item in enumerate(native.items)}
    facets = [tuple(sorted(query, key=order.__getitem__)) for query in facets]
    facets.sort(key=lambda query: (len(query), tuple(order[item] for item in query)))
    assert facets  # The native assignment domain is nonempty.
    return facets


def _fraction_json(value):
    value = Fraction(value)
    return value.numerator if value.denominator == 1 else str(value)


def _site_scene(items, facets, dimension):
    if dimension not in (0, 1):
        raise ValueError("Prepared fallback dimension must be zero or one")
    if not 2 <= len(items) <= 4 or not facets:
        raise ValueError("Prepared fallback requires two to four items and a nonempty facet family")
    sites = []
    for index, facet in enumerate(facets):
        x = 2 * index - (len(facets) - 1)
        piece = ({"kind": "point", "at": [x, 0]} if dimension == 0 else
                 {"kind": "segment", "from": [_fraction_json(Fraction(x) - Fraction(1, 4)), 0],
                  "to": [_fraction_json(Fraction(x) + Fraction(1, 4)), 0]})
        sites.append({"index": index, "facet": list(facet), "anchor": [x, 0], "piece": piece})
    marks = [{"id": "prepared_owner_" + str(index), "owner": item,
              "pieces": [deepcopy(site["piece"]) for site in sites if item in site["facet"]]}
             for index, item in enumerate(items)]
    scene = {"marks": marks,
             "reader": ["ge", ["dimension", ["common", "selected"]], dimension]}
    validate_scene(scene)
    # These tighter bounds are the committed primary wrapper's resource limits.
    assert sum(len(mark["pieces"]) for mark in marks) <= 12
    assert all(len(mark["pieces"]) <= 3 for mark in marks)
    for site in sites:
        coordinates = site["piece"].get("at", []) + site["piece"].get("from", []) + site["piece"].get("to", [])
        for coordinate in coordinates:
            exact = Fraction(coordinate)
            assert abs(exact) <= 8 and abs(exact.numerator) <= 64 and exact.denominator <= 64
    return scene, sites


def prepared_fallback_control(native: Native, dimension=0):
    """Explicitly prepared region convention; never counted as blind invention."""
    facets = _maximal_satisfiable_subfamilies(native)
    scene, sites = _site_scene(native.items, facets, dimension)
    for site in sites:
        index = _witness_indices(native, site["facet"])[0]
        site["native_witness_index"] = index
        site["native_witness"] = native.assignments[index]
        # Maximality entails that this witness satisfies exactly the named facet.
        actual = {item for item in native.items if native.satisfaction[item][index]}
        assert actual == set(site["facet"])
    owner_regions = scene_regions(scene)
    query_proofs = []
    for query in _subsets(native.items):
        containing = [site for site in sites if set(query) <= set(site["facet"])]
        native_answer = native.answer(query)
        graphical_answer = read_bool(scene, query)
        assert bool(containing) == native_answer == graphical_answer
        actual_dimension = common_dimension(owner_regions[item] for item in query)
        query_proofs.append({
            "query": list(query), "native_answer": native_answer,
            "graphical_answer": graphical_answer,
            "common_dimension": actual_dimension,
            "containing_facet_sites": [site["index"] for site in containing],
            "native_witness_index": containing[0]["native_witness_index"] if containing else None,
            "native_witness": containing[0]["native_witness"] if containing else None,
        })
    return {
        "control": "prepared_maximal_satisfiable_facet_sites",
        "control_only": True,
        "blind_invention_success": False,
        "site_dimension": dimension,
        "scene": scene,
        "facet_site_legend": sites,
        "query_proofs": query_proofs,
        "piece_count": sum(len(mark["pieces"]) for mark in scene["marks"]),
        "pieces_per_owner": {mark["owner"]: len(mark["pieces"]) for mark in scene["marks"]},
        "proof": [
            "Satisfiable native subfamilies form a downward-closed family; the empty subfamily is satisfiable because the native assignment domain is nonempty.",
            "Every satisfiable subfamily extends to a maximal satisfiable subfamily in this finite family.",
            "Choose one native witness for each maximal subfamily. By maximality it satisfies exactly that subfamily among the named items.",
            "Different facet sites are disjoint. An owner receives precisely the sites of facets containing it.",
            "For a nonempty query, common owner ink is the union of precisely those sites whose facets include every queried item.",
            "That union is empty exactly when the native conjunction is unsatisfiable. Otherwise it has the chosen site dimension, zero for points or one for horizontal segments.",
            "The empty graphical query has the entire plane as common intersection and returns true, matching the nonempty native assignment domain.",
            "An observed common site gives the displayed site's native witness through the facet-site legend.",
            "With at most four items, facet antichains have at most six sites, at most twelve item-site incidences, and at most three sites incident to any one item; the exhaustive abstract selfcheck verifies these finite bounds.",
            "This interpretation is deliberately supplied in advance as a fallback/control and is excluded from the primary planner's resources."
        ],
    }


def _antichains(n):
    masks = tuple(range(1 << n))
    for selection in range(1 << len(masks)):
        family = tuple(mask for position, mask in enumerate(masks) if selection & (1 << position))
        if all((a & b) not in (a, b) for a, b in combinations(family, 2)):
            yield family


def antichain_bounds(max_items=4):
    if not 0 <= max_items <= 4:
        raise ValueError("Exhaustive antichain selfcheck is bounded by four item positions")
    records = []
    for n in range(max_items + 1):
        families = list(_antichains(n))
        maximum_facets = max(map(len, families))
        maximum_total = max(sum(mask.bit_count() for mask in family) for family in families)
        maximum_one_owner = max((sum(bool(mask & (1 << item)) for mask in family)
                                 for family in families for item in range(n)), default=0)
        records.append({"item_positions": n,
                        "all_candidate_families_examined": 1 << (1 << n),
                        "antichain_count_including_empty_family": len(families),
                        "maximum_facets": maximum_facets,
                        "maximum_total_facet_incidences": maximum_total,
                        "maximum_facets_incident_to_one_item": maximum_one_owner})
    assert records[-1]["maximum_total_facet_incidences"] <= 12
    if max_items == 4:
        assert (records[-1]["maximum_facets"], records[-1]["maximum_total_facet_incidences"],
                records[-1]["maximum_facets_incident_to_one_item"]) == (6, 12, 3)
    return records


def selfcheck():
    """Exhaust all abstract finite conjunction families, not a heldout subject."""
    bounds = antichain_bounds()
    family_count = query_count = graphical_checks = road_checks = 0
    obstruction_counts = Counter()
    for n in range(2, 5):
        items = tuple("item" + str(index) for index in range(n))
        for family in _antichains(n):
            if not family:
                continue  # A nonempty assignment domain always satisfies the empty query.
            facets = [tuple(items[index] for index in range(n) if mask & (1 << index)) for mask in family]
            # Purely systematic semantic fixtures. No ordinary mathematical
            # target, donor, candidate bridge, or heldout packet is authored.
            native = Native({
                "variables": {"index": list(range(len(family)))},
                "items": [{"id": item,
                           "formula": ["in", ["var", "index"],
                                       [position for position, mask in enumerate(family) if mask & (1 << index)]]}
                          for index, item in enumerate(items)],
                "goal": list(items),
            })
            family_count += 1
            road = road_control(native)
            table = {tuple(row["query"]): row for row in road["all_subset_queries"]}
            for query in _subsets(items):
                mask = sum(1 << items.index(item) for item in query)
                expected = any((mask & facet) == mask for facet in family)
                assert native.answer(query) == expected == table[query]["answer"]
                road_checks += 1
                query_count += 1
            for dimension in (0, 1):
                result = prepared_fallback_control(native, dimension)
                assert [tuple(site["facet"]) for site in result["facet_site_legend"]] == sorted(
                    facets, key=lambda q: (len(q), tuple(items.index(item) for item in q)))
                graphical_checks += len(result["query_proofs"])
            obstruction = interval_reuse_obstruction(native)
            expected_obstruction = any(
                not native.answer(query)
                and all(native.answer(part) for size in (1, 2) for part in combinations(query, size))
                for query in _subsets(items) if len(query) >= 3)
            assert (obstruction["status"] == "obstruction") == expected_obstruction
            obstruction_counts[obstruction["status"]] += 1
    assert road_checks == query_count
    return {
        "scope": "All nonempty antichains on two, three and four abstract item positions; transient native encodings only, with no heldout target case.",
        "antichain_bounds": bounds,
        "abstract_families_checked": family_count,
        "native_and_road_queries_checked_including_empty": road_checks,
        "prepared_point_or_segment_readings_checked": graphical_checks,
        "interval_obstruction_results": dict(obstruction_counts),
        "heldout_native_packet_created": False,
        "all_assertions_passed": True,
    }


def inspect_packet(packet_path, out):
    native = load(packet_path)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    road = road_control(native)
    render_road_svg(native, road, out / "prepared-road.svg")
    record = {"control_only": True,
              "interval_reuse": interval_reuse_obstruction(native),
              "road": road}
    (out / "controls.json").write_text(json.dumps(record, indent=2) + "\n")
    return {"control_only": True,
            "interval_reuse_status": record["interval_reuse"]["status"],
            "road_answer": road["primary"]["answer"],
            "nonempty_queries_verified": road["nonempty_queries_verified"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("selfcheck")
    check.add_argument("--out", type=Path, default=Path(__file__).with_name("controls_selfcheck.json"))
    inspect = commands.add_parser("inspect")
    inspect.add_argument("packet", type=Path)
    inspect.add_argument("--out", type=Path, required=True)
    fallback = commands.add_parser("fallback")
    fallback.add_argument("packet", type=Path)
    fallback.add_argument("--dimension", type=int, choices=(0, 1), default=0)
    fallback.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "selfcheck":
        result = selfcheck()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
    elif args.command == "inspect":
        print(json.dumps(inspect_packet(args.packet, args.out), indent=2))
    else:
        result = prepared_fallback_control(load(args.packet), args.dimension)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"control_only": True, "blind_invention_success": False,
                          "piece_count": result["piece_count"],
                          "queries_checked": len(result["query_proofs"])}, indent=2))
