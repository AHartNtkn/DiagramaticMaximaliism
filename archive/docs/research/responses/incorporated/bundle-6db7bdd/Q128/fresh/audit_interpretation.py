#!/usr/bin/env python3
"""Post-construction native interpretation; does not compile or select queries.

Compares directly enumerated native route scores against the already frozen
models' response incidence marks. All 31 nonempty scopes are audited.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from verify_native import HERE, INPUT_IDS, VALUES, directed_routes, load, native_whole, require, sha

EVIDENCE = HERE.parent
ROLE_ORDER = ("neither", "route_only", "cut_only", "route_and_cut")
ROLE_LABELS = {
    "neither": "Neither",
    "route_only": "Route, no cut",
    "cut_only": "Cut, no route",
    "route_and_cut": "Route and cut",
}
MODEL_NAMES = ("capped-paths-base", "capped-paths-expanded", "capped-paths-minimax")


def scope_key(scope):
    positions = {identifier: i for i, identifier in enumerate(INPUT_IDS)}
    ordered = tuple(sorted(scope, key=positions.__getitem__))
    return len(ordered), tuple(positions[x] for x in ordered)


def canonical_scope(scope):
    require(len(scope) == len(set(scope)), "duplicated ID in stored scope")
    require(set(scope) <= set(INPUT_IDS), "unknown native ID in stored scope")
    return tuple(x for x in INPUT_IDS if x in set(scope))


def decoded_function(function):
    require(function["output_sort"] == "score", "wrong response result sort")
    require(function["rows"] == [[x] for x in VALUES], "unexpected replacement keys")
    require(set(function["columns"]) == set(VALUES), "unexpected output keys")
    require(len(function["marks"]) == len(VALUES), "wrong response row count")
    answer = []
    for row in function["marks"]:
        require(len(row) == len(function["columns"]), "wrong incidence row width")
        require(all(type(bit) is int and bit in (0, 1) for bit in row), "nonbinary incidence site")
        require(sum(row) == 1, "response must mark one output per replacement")
        answer.append(function["columns"][row.index(1)])
    return tuple(answer)


def read_compiled_profiles(model):
    banks = [bank for bank in model["polynomial_banks"] if bank["input_sort"] == "score"]
    require(len(banks) == 1, "one native source sort required")
    decoded = {f["id"]: decoded_function(f) for f in banks[0]["functions"]}
    profiles = {}
    for profile in model["scope_profiles"]:
        require(profile["sort"] == "score" and profile["current_value"] == "1", "unexpected profile context")
        key = canonical_scope(profile["scope"])
        require(key and key not in profiles, "empty or duplicated scope profile")
        profiles[key] = decoded[profile["function_id"]]
    grouped = {}
    for group in model["profile_groups"]:
        require(group["sort"] == "score", "wrong response group type")
        value = decoded[group["function_id"]]
        for scope in group["scopes"]:
            key = canonical_scope(scope)
            require(key not in grouped, "scope repeated across compiled classes")
            grouped[key] = value
    require(grouped == profiles, "compiled group membership differs from profile maps")
    return profiles


def native_response(scope, law, network):
    return tuple(native_whole({edge: value if edge in scope else "1" for edge in INPUT_IDS}, law, network)
                 for value in VALUES)


def role_name(route, cut):
    return "route_and_cut" if route and cut else "route_only" if route else "cut_only" if cut else "neither"


def rendered_scope(scope):
    return "{" + ", ".join(scope) + "}"


def rendered_response(response):
    return "(" + ", ".join(response) + ")"


def generate_markdown(result):
    lines = [
        "# Native interpretation audit made after construction",
        "",
        "This audit was requested after the native sources, compiled models, and their hashes had been fixed. It names native meanings of already constructed response classes. It supplied neither a native input nor an independently selected late query, and it changes no source, model, compiler, or reader. The generic compiler uses no path or cut predicate. `audit_interpretation.py` derives the following predicates from the native adjacency relation and compares every scope with the frozen models' incidence marks.",
        "",
        "Run `python fresh/audit_interpretation.py` from the evidence directory. Exact model hashes, all scope lists, the cross-table, and checks are in `interpretation-results.json`.",
        "",
        "## Context and native predicates",
        "",
        "Every result in this audit refers to the initial assignment in which all five native edge-cost records have category `1`. After an edit, these classifications require a new derivation; they are not context-independent labels for the edge sets.",
        "",
        "Direct enumeration from `native-network.json` gives precisely these s-to-t routes:",
        "",
    ]
    lines += ["- `" + " → ".join(route) + "` (edge IDs in route order)." for route in result["native_routes"]]
    lines += [
        "",
        "For a nonempty edit scope K, define R(K) by the existence of a native route whose every edge ID is a member of K. Define C(K) by K having a nonempty intersection with the edge-ID set of every native route. Thus removing K disconnects s from t. Here an *edge cut* means such a route-hitting set; it need not be an inclusion-minimal cut, nor exactly the outgoing edge boundary of a vertex subset.",
        "",
        "The inclusion-minimal scopes satisfying R are exactly the three route edge sets. The inclusion-minimal scopes satisfying C are " + ", ".join("`" + rendered_scope(scope) + "`" for scope in result["minimal_cuts"]) + ". These lists are independently computed, not passed to the compiler.",
        "",
        "## Minimax law: the response is exactly the route/cut signature",
        "",
        "List response values in the fixed replacement order `(0, 1, 2+)`.",
        "",
        "At replacement `0`, a route has maximum cost zero exactly when every one of its edges is edited. A zero-scored route exists exactly when R(K) holds. Otherwise every route has an unedited unit-cost edge, so the optimum is `1`. At replacement `1`, the assignment remains all ones, and the optimum is `1`. At replacement `2+`, a route has score `2+` exactly when at least one of its edges is edited. Every route has that score exactly when C(K) holds; otherwise an untouched route still has score `1`. Consequently",
        "",
        "\\[F^{\\max}_K(0)=\\begin{cases}0&R(K),\\\\1&\\neg R(K),\\end{cases}\\qquad F^{\\max}_K(1)=1,\\qquad F^{\\max}_K(2+)=\\begin{cases}2+&C(K),\\\\1&\\neg C(K).\\end{cases}\\]",
        "",
        "The four truth-value pairs yield four distinct complete responses, so these two native predicates characterize the exact compiled response classes at this assignment:",
        "",
        "| Native condition | Response at `(0,1,2+)` | Number of scopes |",
        "| --- | --- | ---: |",
    ]
    for role in result["minimax_classes"]:
        lines.append("| " + ROLE_LABELS[role["role"]] + " | `" + rendered_response(role["response"]) + "` | " + str(role["count"]) + " |")
    lines += [
        "",
        "There are 15 scopes satisfying R: inclusion-exclusion on the three route edge sets gives `8 + 8 + 4 - 2 - 2 - 2 + 1 = 15`. Exactly four of them fail C: `{su,ut}`, `{su,ut,uv}`, `{sv,vt}`, `{sv,vt,uv}`. A scope with the three-edge route automatically hits both two-edge routes. For the first two-edge route to be included while a route remains untouched, neither edge of the other two-edge route may be selected; the symmetric argument gives the other two cases. Hence 11 scopes satisfy both predicates. The complete enumeration gives six cut-only scopes and ten scopes satisfying neither predicate.",
        "",
        "## Capped sum law: route detection remains; the cut distinction disappears",
        "",
        "At replacement `0`, the integer cost of a native route is the number of its unedited edges. The minimum is zero exactly when R(K) holds. Suppose R(K) fails. If K meets either two-edge route, its cost becomes one, and no route can have cost zero. The optimum is therefore `1`. The only nonempty K meeting neither two-edge route is `{uv}`; the two short routes still cost two and the long route also costs two. Its capped optimum is `2+`.",
        "",
        "At replacement `1`, every native route has at least two unit-cost edges, so the capped optimum is `2+`. At replacement `2+`, every edge costs at least one and every route still has at least two edges, so the capped optimum remains `2+`, independently of the cut predicate. Therefore",
        "",
        "\\[F^{+}_K=(0,2+,2+)\\text{ if }R(K);\\quad F^{+}_{\\{uv\\}}=(2+,2+,2+);\\quad F^{+}_K=(1,2+,2+)\\text{ otherwise}.\\]",
        "",
        "| Sum-law response | Number of scopes |",
        "| --- | ---: |",
    ]
    for group in result["sum_classes"]:
        lines.append("| `" + rendered_response(group["response"]) + "` | " + str(group["count"]) + " |")
    lines += [
        "",
        "## The two class partitions are incomparable",
        "",
        "Losing the cut distinction does not make the entire sum-law partition a coarsening of the minimax partition. The minimax neither-class also splits: `{uv}` has constant sum response `2+`, while its other nine scopes have sum response `(1,2+,2+)`. Conversely, the sum-law route class merges minimax route-only and route-and-cut scopes. The exact intersection sizes are:",
        "",
        "| Minimax class | Sum `(0,2+,2+)` | Sum `(1,2+,2+)` | Sum `(2+,2+,2+)` |",
        "| --- | ---: | ---: | ---: |",
    ]
    for row in result["partition_cross_table"]:
        lines.append("| " + ROLE_LABELS[row["minimax_role"]] + " | " + " | ".join(str(x) for x in row["counts"]) + " |")
    lines += [
        "",
        "## Every scope and its complete native response",
        "",
        "All 31 nonempty scopes are listed below. This table records the post-construction audit; it is not an extra answer table used by the interactive reader. `yes` in R means that an entire route's edge set is a subset of K. `yes` in C means that K intersects all three route edge sets.",
        "",
        "| Native scope K | R(K) | C(K) | Sum response | Minimax response |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in result["scopes"]:
        lines.append("| `" + rendered_scope(row["scope"]) + "` | " + ("yes" if row["includes_route"] else "no") + " | " + ("yes" if row["hits_every_route"] else "no") + " | `" + rendered_response(row["sum_response"]) + "` | `" + rendered_response(row["minimax_response"]) + "` |")
    lines += [
        "",
        "## What the experiment establishes",
        "",
        "The compiler had already constructed the complete response functions and their scope equivalence classes from native operation tables and reference propagation. This later native audit identifies those particular classes with path/cut predicates. The input supplied the directed topology and its scalar scoring calculation, as required to define the native problem; it supplied no scope classification, route/cut signature, or selected target. The method did supply the general intervention grammar and unary-response constructor. Thus the experiment derives this particular native behavioral classification within a fixed constructor; it does not infer an unrestricted ontology or an unrecorded history.",
        "",
        "Equal signatures still do not identify native edits. Distinct scopes with a genuine replacement change different edge records even when the whole scalar score agrees. Exact native return must retain K. The scalar optimum and this signature do not specify a unique optimizing route.",
        "",
        "The executable audit checks native path evaluation independently, then decodes the frozen compiled function incidence marks and verifies every stored scope and every compiled group membership. It imports only the independent native evaluator, not the compiler or reader. It checks all 93 scope/replacement combinations per model, including the alternate presentation, for 279 comparisons. Selection-source and model hashes are checked before these comparisons. No later query is selected, omitted, or replaced by this audit.",
        "",
    ]
    return "\n".join(lines)


def main():
    selection = load("selection-commit.json")
    freeze = load("model-freeze.json")
    require(sha(HERE / "selection-commit.json") == freeze["selection_commit_sha256"], "selection manifest changed")
    for name, digest in selection["files"].items():
        require(sha(HERE / name) == digest, "selection source changed: " + name)
    require(sha(EVIDENCE / "context_synthesis.py") == freeze["compiler_sha256"], "sealed compiler changed")
    model_hashes = {}
    for record in freeze["models"]:
        path = EVIDENCE / record["path"]
        require(sha(path) == record["sha256"], "frozen model changed: " + record["path"])
        model_hashes[path.stem] = record["sha256"]
    models = {name: json.loads((EVIDENCE / "models" / (name + ".json")).read_text()) for name in MODEL_NAMES}
    for model in models.values():
        require(model["initial_state"]["assignment"] == {edge: "1" for edge in INPUT_IDS}, "unexpected initial assignment")
    profiles = {name: read_compiled_profiles(model) for name, model in models.items()}
    network = load("native-network.json")
    routes = directed_routes(network)
    route_sets = [set(route) for route in routes]
    scopes = [scope for size in range(1, len(INPUT_IDS) + 1) for scope in combinations(INPUT_IDS, size)]
    for mapping in profiles.values():
        require(set(mapping) == set(scopes), "compiled scope coverage differs from all nonempty scopes")
    rows = []
    role_groups = defaultdict(list)
    sum_groups = defaultdict(list)
    comparisons = 0
    for scope in scopes:
        selected = set(scope)
        has_route = any(route <= selected for route in route_sets)
        is_cut = all(bool(route & selected) for route in route_sets)
        role = role_name(has_route, is_cut)
        sum_response = native_response(selected, "sum", network)
        minimax_response = native_response(selected, "maximum", network)
        expected_minimax = ("0" if has_route else "1", "1", "2+" if is_cut else "1")
        expected_sum = ("0" if has_route else "2+" if selected == {"uv"} else "1", "2+", "2+")
        require(minimax_response == expected_minimax, "minimax native role formula failed")
        require(sum_response == expected_sum, "sum native role formula failed")
        for name in MODEL_NAMES:
            expected = minimax_response if name.endswith("minimax") else sum_response
            require(profiles[name][scope] == expected, "frozen incidence response disagrees with native routes")
            comparisons += len(VALUES)
        role_groups[role].append(list(scope))
        sum_groups[sum_response].append(list(scope))
        rows.append({"scope": list(scope), "includes_route": has_route, "hits_every_route": is_cut,
                     "minimax_role": role, "sum_response": list(sum_response), "minimax_response": list(minimax_response)})
    expected_counts = {"neither": 10, "route_only": 4, "cut_only": 6, "route_and_cut": 11}
    require({key: len(value) for key, value in role_groups.items()} == expected_counts, "native role counts changed")
    base_responses = [("0", "2+", "2+"), ("1", "2+", "2+"), ("2+", "2+", "2+")]
    require([len(sum_groups[value]) for value in base_responses] == [15, 15, 1], "base class counts changed")
    cuts = [set(row["scope"]) for row in rows if row["hits_every_route"]]
    minimal_cuts = sorted((canonical_scope(cut) for cut in cuts if not any(other < cut for other in cuts)), key=scope_key)
    minimax_classes = []
    cross = []
    for role in ROLE_ORDER:
        members = [row for row in rows if row["minimax_role"] == role]
        minimax_classes.append({"role": role, "response": members[0]["minimax_response"],
                                "count": len(members), "scopes": role_groups[role]})
        cross.append({"minimax_role": role,
                      "counts": [sum(tuple(row["sum_response"]) == response for row in members) for response in base_responses]})
    result = {
        "schema": "q128-04.post-construction-native-interpretation/1",
        "status": "passed",
        "temporal_status": "post-construction interpretation, not a source input or independently selected late query",
        "selection_manifest_sha256": sha(HERE / "selection-commit.json"),
        "model_freeze_sha256": sha(HERE / "model-freeze.json"),
        "model_freeze_utc": freeze["committed_utc"],
        "model_sha256": model_hashes,
        "audit_script_sha256": sha(Path(__file__).resolve()),
        "selection_sources_unchanged": True,
        "models_and_compiler_unchanged": True,
        "compiler_or_reader_imported": False,
        "query_instance_selected": False,
        "initial_assignment": {edge: "1" for edge in INPUT_IDS},
        "replacement_order": list(VALUES),
        "native_routes": [list(route) for route in routes],
        "edge_cut_meaning": "A scope intersects every directed s-to-t route; no minimality or exact vertex-boundary claim.",
        "minimal_cuts": [list(scope) for scope in minimal_cuts],
        "scope_count": len(scopes),
        "scope_replacement_comparisons_per_model": len(scopes) * len(VALUES),
        "total_scope_replacement_comparisons": comparisons,
        "minimax_classes": minimax_classes,
        "sum_classes": [{"response": list(value), "count": len(sum_groups[value]), "scopes": sum_groups[value]} for value in base_responses],
        "partition_cross_table_column_order": [list(value) for value in base_responses],
        "partition_cross_table": cross,
        "partitions_comparable_by_refinement": False,
        "scopes": rows,
    }
    (HERE / "interpretation-results.json").write_text(json.dumps(result, indent=2) + "\n")
    (HERE / "interpretation-audit.md").write_text(generate_markdown(result))
    print(json.dumps({"status": result["status"], "scope_count": len(scopes),
                      "comparisons": comparisons, "minimax_counts": expected_counts,
                      "sum_counts": [len(sum_groups[value]) for value in base_responses],
                      "partition_cross_table": cross,
                      "results_sha256": sha(HERE / "interpretation-results.json"),
                      "markdown_sha256": sha(HERE / "interpretation-audit.md"),
                      "audit_sha256": result["audit_script_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
