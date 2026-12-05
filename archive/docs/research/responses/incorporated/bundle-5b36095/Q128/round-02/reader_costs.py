#!/usr/bin/env python3
"""Reproduce native readings, selection transport, and explicit cost comparisons.

No convention compiler is imported.  This module consumes its finite native
inputs and independently verified certificates.  Query tables come from the
declared native four-position action, not from desired physical bit meanings.
Fresh terms are drawn by composing the emitted NAND programs; native evaluation
is performed separately, afterwards, only as an assertion.
"""
from __future__ import annotations

from functools import lru_cache
from itertools import product
import json
from pathlib import Path

from independent_check import native, run_nand, figure_row


ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def require(value, message):
    if not value:
        raise AssertionError(message)


def layouts_with_signature(certificate, truths):
    ids = {s["id"] for s in certificate["signatures"] if s["truth_tables"] == list(truths)}
    return [layout for family in certificate["families"] if family["signature"] in ids
            for layout in family["layouts"]]


def predicate_from_answers(answers):
    require(set(answers) <= {0, 1}, "Expected native binary query")
    return sum(answer << i for i, answer in enumerate(answers))


def choose_order(certificate, truths, predicates):
    matches = [layout for layout in layouts_with_signature(certificate, truths)
               if layout["site_order"] == list(predicates)]
    require(len(matches) == 1, "Requested order is not a unique retained layout")
    return matches[0]


def signature_for_layout(certificate, layout):
    family = next(f for f in certificate["families"]
                  if any(x["id"] == layout["id"] for x in f["layouts"]))
    return next(s for s in certificate["signatures"] if s["id"] == family["signature"])


def inspection_analysis(rows, answers):
    """Exact worst-case optimum and one attaining adaptive inspection tree."""
    width = len(rows[0])
    choices = {}

    @lru_cache(None)
    def solve(candidates, unread):
        if len({answers[i] for i in candidates}) <= 1:
            return 0
        best = float("inf")
        for site in unread:
            branches = [tuple(i for i in candidates if rows[i][site] == bit) for bit in (0, 1)]
            if any(not branch for branch in branches):
                continue
            remaining = tuple(j for j in unread if j != site)
            candidate = 1 + max(solve(branch, remaining) for branch in branches)
            if candidate < best:
                best = candidate
                choices[candidates, unread] = site
        return best

    initial, sites = tuple(range(len(rows))), tuple(range(width))
    result = solve(initial, sites)
    require(result != float("inf"), "The query cannot be read from this depiction")

    def policy(candidates, unread):
        cost = solve(candidates, unread)
        if cost == 0:
            return {"answer": answers[candidates[0]], "native_indices": list(candidates), "cost": 0}
        site = choices[candidates, unread]
        remaining = tuple(j for j in unread if j != site)
        branches = [{"observed_bit": bit,
                     "then": policy(tuple(i for i in candidates if rows[i][site] == bit), remaining)}
                    for bit in (0, 1)]
        return {"site": site, "cost": int(cost), "branches": branches}

    return {"minimum_worst_case_inspections": int(result), "policy": policy(initial, sites)}


def minimum_inspections(rows, answers):
    """Numeric compatibility wrapper for the complete inspection analysis."""
    return inspection_analysis(rows, answers)["minimum_worst_case_inspections"]


def inspection_frontier(records, indices):
    """All layouts nondominated on the requested inspection-cost coordinates."""
    vectors = {record["layout"]: tuple(record["cost_vector"][i] for i in indices) for record in records}
    retained = [record for record in records if not any(
        all(a <= b for a, b in zip(other, vectors[record["layout"]])) and
        any(a < b for a, b in zip(other, vectors[record["layout"]]))
        for other in vectors.values())]
    return {"vectors": [list(vector) for vector in sorted({vectors[record["layout"]] for record in retained})],
            "layouts": [record["layout"] for record in retained]}


def atom_predicates(source):
    n = len(source["elements"])
    below = lambda x, y: native(source, "f", x, y) == y
    bottoms = [x for x in range(n) if all(below(x, y) for y in range(n))]
    require(len(bottoms) == 1, "Expected unique native bottom")
    bottom = bottoms[0]
    atoms = [x for x in range(n) if x != bottom and
             all(y in (bottom, x) for y in range(n) if below(y, x))]
    return atoms, [predicate_from_answers([int(below(atom, x)) for x in range(n)]) for atom in atoms]


def eval_native_term(source, term):
    if isinstance(term, str):
        return source["elements"].index(term)
    op, left, right = term
    return native(source, op, eval_native_term(source, left), eval_native_term(source, right))


def eval_physical_term(certificate, layout, term):
    """No native operation-table lookup occurs in this physical evaluator."""
    signature = signature_for_layout(certificate, layout)
    source = certificate["source"]
    width = len(layout["site_order"])
    traces = []

    def evaluate(t):
        if isinstance(t, str):
            return layout["source_masks"][source["elements"].index(t)]
        op, left_term, right_term = t
        left, right = evaluate(left_term), evaluate(right_term)
        program = signature["operations"][op]["nand_program"]
        result, gates = run_nand(program, left, right, width)
        traces.append({"operation": op, "input_rows": [figure_row(left, width), figure_row(right, width)],
                       "gate_trace": gates, "output_row": figure_row(result, width)})
        return result

    output = evaluate(term)
    return output, traces


def check_fresh_terms(certificate, layout):
    source = certificate["source"]
    names = source["elements"]
    operations = certificate["use"]
    terms = [name for name in names]
    terms.extend((op, left, right) for op in operations for left in names for right in names)
    # These composite terms require sequential physical execution on intermediate
    # native-operation outputs; they are not merely isolated table-entry tests.
    terms.extend((op, (operations[0], a, b), (operations[-1], b, c))
                 for op in operations for a, b, c in product(names, repeat=3))
    for term in terms:
        actual, _ = eval_physical_term(certificate, layout, term)
        expected_native = eval_native_term(source, term)
        require(actual == layout["source_masks"][expected_native], "Fresh-term physical execution differs from native semantics")
    representative = (operations[0], (operations[-1], names[0], names[-1]), names[1])
    result, traces = eval_physical_term(certificate, layout, representative)
    inverse = {mask: names[i] for i, mask in enumerate(layout["source_masks"])}
    require(len(inverse) == len(names), "Cannot uniquely decode this convention")
    return {"layout": layout["id"], "terms_checked": len(terms), "term": representative,
            "physical_trace": traces, "read_native_result": inverse[result],
            "construction_method": "Compose emitted physical NAND programs first; evaluate native tables separately only for checking."}


def boolean_readings(certificate):
    source = certificate["source"]
    names = source["elements"]
    atoms, predicates = atom_predicates(source)
    require([names[i] for i in atoms] == ["e", "g", "h"], "Unexpected independently derived atoms")
    positive = choose_order(certificate, (14, 8), predicates)
    negative = choose_order(certificate, (8, 14), [(1 << len(names)) - 1 - p for p in predicates])
    a, other, g, bottom = map(names.index, ("a", "f", "g", "b"))
    meet_program = signature_for_layout(certificate, positive)["operations"]["g"]["nand_program"]
    output, trace = run_nand(meet_program, positive["source_masks"][a], positive["source_masks"][other], 3)
    require(output == positive["source_masks"][g], "Figure's final mark does not denote the native meet")
    p = predicates[0]
    query = lambda i: p >> i & 1
    preimage = [i for i in range(len(names)) if query(i) == 1]
    require([names[i] for i in preimage] == ["a", "c", "d", "e"], "Incorrect quotient preimage")
    same_bitmap = positive["source_masks"][a]
    collision = next(i for i, code in enumerate(negative["source_masks"]) if code == same_bitmap)
    require(names[collision] == "h", "Unexpected cross-convention bitmap collision")
    related_inputs = [(x, y, native(source, "f", x, y))
                      for x, y in product(range(len(names)), repeat=2)
                      if query(native(source, "f", x, y)) == 1]
    # Keep the output binding z while transferring the selected bit to its
    # complementary portrayal; then join with the native operation relation.
    transported_output = {z for z in range(len(names))
                          if (negative["source_masks"][z] & 1) == 0}
    joined = [(x, y, z) for x, y, z in related_inputs if z in transported_output]
    require(joined == related_inputs and len(joined) == 48, "Joint relation was lost in selection transport")
    left_marginal = sorted({x for x, _, _ in joined})
    right_marginal = sorted({y for _, y, _ in joined})
    product_pairs = set(product(left_marginal, right_marginal))
    valid_pairs = {(x, y) for x, y, _ in joined}
    false_pairs = sorted(product_pairs - valid_pairs)
    require(len(product_pairs) == 64 and len(false_pairs) == 16 and
            all(query(x) == query(y) == 0 for x, y in false_pairs), "Incorrect loss-of-correlation witness")
    projection_consequence = {
        "a_meet_f": names[native(source, "g", a, other)],
        "e_meet_f": names[native(source, "g", names.index("e"), other)],
    }
    require(projection_consequence == {"a_meet_f": "g", "e_meet_f": "b"}, "Quotient witness is invalid")
    full = (1 << 3) - 1
    require(all((positive["source_masks"][i] ^ full) == negative["source_masks"][i]
                for i in range(len(names))), "Faithful translation is not bitwise complement")
    return {"positive_layout": positive["id"], "negative_layout": negative["id"],
            "atom_meanings": [names[i] for i in atoms],
            "positive_rows": dict(zip(names, (figure_row(x, 3) for x in positive["source_masks"]))),
            "negative_rows": dict(zip(names, (figure_row(x, 3) for x in negative["source_masks"]))),
            "meet_figure": {"input_ids": ["a", "f"], "gate_trace": trace, "result_row": figure_row(output, 3), "marked_atom": "g"},
            "same_value_translation": "One NAND with both inputs equal to the selected board; same native binding retained.",
            "quotient_one_preimage": [names[i] for i in preimage],
            "quotient_to_negative_rows": {names[i]: figure_row(negative["source_masks"][i], 3) for i in preimage},
            "retained_a_binding_to_negative_row": figure_row(negative["source_masks"][a], 3),
            "identical_bitmap_different_native_values": {"row": figure_row(same_bitmap, 3), "positive": "a", "negative": names[collision]},
            "lost_information_changes_native_answer": projection_consequence,
            "join_input_relation": {"selected_output_predicate": "e <= join(x,y)", "joint_triples": [[names[x], names[y], names[z]] for x, y, z in joined],
                                    "native_pairs": len(joined), "marginal_product_pairs": len(product_pairs),
                                    "spurious_pairs_if_marginals_reset": [[names[x], names[y]] for x, y in false_pairs]},
            "fresh_terms": check_fresh_terms(certificate, positive)}


def klein_readings(certificate):
    source = certificate["source"]
    names = source["elements"]
    # Separately declared native permutation action.  It supplies query semantics,
    # not a renderer, coordinate meaning, or physical truth-function assignment.
    actions = {"e": [0, 1, 2, 3], "u": [1, 0, 2, 3], "v": [0, 1, 3, 2], "w": [1, 0, 3, 2]}
    for left, right in product(range(4), repeat=2):
        composite = [actions[names[left]][actions[names[right]][i]] for i in range(4)]
        require(composite == actions[names[native(source, "f", left, right)]], "Native action does not preserve multiplication")
    track = [actions[name][0] for name in names]
    track_two = [actions[name][2] for name in names]
    parity = [sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 for p in (actions[name] for name in names)]
    second_track = [int(actions[name][2] != 2) for name in names]
    track_p, parity_p, second_p = map(predicate_from_answers, (track, parity, second_track))
    first = choose_order(certificate, (6,), (track_p, second_p))
    second = choose_order(certificate, (6,), (parity_p, second_p))
    third = choose_order(certificate, (6,), (track_p, parity_p))
    query_tables = {"image_of_position_0": track, "image_of_position_2": track_two, "permutation_parity": parity}
    query_order = list(query_tables)
    all_costs = []
    for family in certificate["families"]:
        for layout in family["layouts"]:
            analyses = {query: inspection_analysis(layout["source_rows"], answers)
                        for query, answers in query_tables.items()}
            all_costs.append({"layout": layout["id"], "signature": family["signature"],
                              "site_order": layout["site_order"],
                              "cost_vector": [analyses[query]["minimum_worst_case_inspections"] for query in query_order],
                              "inspection_analyses": analyses})
    require(len(all_costs) == certificate["statistics"]["minimum_layouts"] == 12,
            "The inspection comparison did not cover all twelve emitted Klein layouts")
    by_layout = {record["layout"]: record for record in all_costs}
    costs = []
    for label, layout in (("I", first), ("II", second), ("III", third)):
        vector = by_layout[layout["id"]]["cost_vector"]
        costs.append({"view": label, "layout": layout["id"],
                      "rows": dict(zip(names, (figure_row(x, 2) for x in layout["source_masks"]))),
                      "track_position_zero_minimum_inspections": vector[0],
                      "track_position_two_minimum_inspections": vector[1],
                      "permutation_parity_minimum_inspections": vector[2],
                      "cost_vector": vector})
    require([row["cost_vector"] for row in costs] == [[1, 1, 2], [2, 1, 1], [1, 2, 1]],
            "The three faithful native bases do not have the checked query costs")
    frontier = inspection_frontier(all_costs, (0, 1, 2))
    require({tuple(vector) for vector in frontier["vectors"]} == {(1, 1, 2), (2, 1, 1), (1, 2, 1)}
            and len(frontier["layouts"]) == 12, "The full family inspection frontier changed")
    two_query_frontier = inspection_frontier(all_costs, (0, 2))
    two_query_frontier["queries"] = [query_order[0], query_order[2]]
    two_query_frontier["named_views"] = [row["view"] for row in costs if row["layout"] in two_query_frontier["layouts"]]
    require(two_query_frontier["vectors"] == [[1, 1]] and two_query_frontier["named_views"] == ["III"],
            "The original two-query comparison omitted its dominating third view")
    workloads = []
    for indices, expected_view in (((0, 1), "I"), ((1, 2), "II"), ((0, 2), "III")):
        totals = {row["layout"]: sum(row["cost_vector"][i] for i in indices) for row in all_costs}
        minimum = min(totals.values())
        optimal = [layout for layout, cost in totals.items() if cost == minimum]
        named = [row["view"] for row in costs if row["layout"] in optimal]
        require(minimum == 2 and named == [expected_view], "A two-query workload selected the wrong basis")
        workloads.append({"queries": [query_order[i] for i in indices], "weights": [1, 1],
                          "minimum_total_inspections": minimum, "layouts": optimal, "named_views": named})
    translation = []
    for name, left, right, last in zip(names, first["source_rows"], second["source_rows"], third["source_rows"]):
        require([left[0] ^ left[1], left[1]] == right, "Basis-change translation is invalid")
        require([left[0], left[0] ^ left[1]] == last, "Third-basis translation is invalid")
        translation.append({"native": name, "I": left, "II": right, "III": last})
    # A deliberately larger candidate makes the minimum-site boundary visible.
    # It is constructed from admitted native predicates, not inserted into the
    # compiler's complete family of minimum bases.
    larger_order = [track_p, second_p, parity_p]
    xor_signature = signature_for_layout(certificate, first)
    require(set(larger_order) <= set(xor_signature["predicate_masks"]),
            "The larger candidate uses a predicate outside the admitted XOR signature")
    larger_codes = [sum((predicate >> x & 1) << site for site, predicate in enumerate(larger_order))
                    for x in range(len(names))]
    larger_rows = [[code >> site & 1 for site in range(3)] for code in larger_codes]
    larger_program = xor_signature["operations"]["f"]["nand_program"]
    for a, b in product(range(len(names)), repeat=2):
        actual, _ = run_nand(larger_program, larger_codes[a], larger_codes[b], 3)
        require(actual == larger_codes[native(source, "f", a, b)],
                "The larger native basis failed physical multiplication")
    larger_analyses = {query: inspection_analysis(larger_rows, answers)
                       for query, answers in query_tables.items()}
    larger_vector = [larger_analyses[query]["minimum_worst_case_inspections"] for query in query_order]
    require([figure_row(code, 3) for code in larger_codes] == ["000", "101", "011", "110"]
            and larger_vector == [1, 1, 1] and sum(code.bit_length() for code in larger_codes) == 8
            and larger_program["gate_count"] == 4, "The larger candidate's declared tradeoff is wrong")
    larger_candidate = {
        "scope": "An independently checked redundant three-site candidate; excluded from the compiler's minimum-basis family.",
        "site_order": larger_order,
        "site_meanings": [{"predicate_mask": p, "true_elements": [names[x] for x in range(len(names)) if p >> x & 1]}
                          for p in larger_order],
        "rows": dict(zip(names, (figure_row(code, 3) for code in larger_codes))),
        "sites": 3, "total_extent": 8, "nand_gates": larger_program["gate_count"],
        "operation_pairs_checked": 16, "cost_vector": larger_vector,
        "inspection_analyses": larger_analyses,
    }
    effect = lambda word: _word_effect(source, word)
    histories = [[], ["u", "u"]]
    require(effect(histories[0]) == effect(histories[1]) == names.index("e"), "History/effect counterexample failed")
    require(actions["e"][0] == actions["v"][0] and actions["e"][2] != actions["v"][2], "Single-position quotient counterexample failed")
    return {"native_actions": actions, "query_tables": query_tables, "query_order": query_order,
            "action_law_pairs_checked": 16, "views": costs, "faithful_translation": translation,
            "all_layout_inspection_costs": all_costs, "three_query_frontier": frontier,
            "original_two_query_frontier": two_query_frontier, "workload_examples": workloads,
            "inspection_comparison_scope": "All twelve emitted minimum-site, minimum-extent layouts; "
                "the coordinates are independent paid-site inspection minima. Native operation gate costs are separate.",
            "larger_basis_candidate": larger_candidate,
            "history_effect_witness": {"histories": histories, "effects": ["e", "e"],
                                       "last_actual_action": [None, "u"], "effects_after_actual_undo": [None, "u"]},
            "position_quotient_witness": {"native_effects": ["e", "v"], "same_image_of_0": 0, "different_images_of_2": [2, 3]},
            "fresh_terms": check_fresh_terms(certificate, first)}


def _word_effect(source, word):
    result = source["elements"].index("e")
    for generator in word:
        result = native(source, "f", result, source["elements"].index(generator))
    return result


def cost_accounting(certificates):
    # This tariff is explicitly a physical procedure, not an experimentally
    # measured human time model.  Native table access is granted its strongest
    # indexed lookup baseline; no artificial scan cost is imposed on it.
    tariff = {
        "native_input_binding_each": 1,
        "encoding_per_input": "1 code-row lookup + d predicate-bit reads + d site writes",
        "nand_per_gate": "1 operand registration + 2d site reads + d site writes = 3d+1",
        "native_output_decode": "d output-site reads + 1 inverse-code lookup + 1 answer emission = d+2",
        "fresh_gate_realization_total": "2 + 2(1+2d) + g(3d+1) + (d+2) = 5d+6+g(3d+1)",
        "direct_indexed_native_table": "2 input bindings + 1 pair-entry lookup + 1 value read + 1 answer emission = 5",
        "chain_extent_choice_total": "2 bindings + 2(1+2d) encoding + 1 extent comparison + 1 board selection + 1 retained-ID emission = 4d+7",
        "legend_scope": "Legend/program learning, codebook storage, and discovery are additional one-time costs, not silently zero.",
    }
    rows = []
    for name, certificate in certificates.items():
        for signature in certificate["signatures"]:
            if signature["minimum_sites"] is None:
                continue
            d = signature["minimum_sites"]
            for operation in certificate["use"]:
                gates = signature["operations"][operation]["nand_gates"]
                rows.append({"case": name, "signature": signature["truth_tables"], "native_operation": operation,
                             "sites": d, "nand_gates": gates,
                             "fresh_synthesized_diagram": 5*d + 6 + gates*(3*d+1),
                             "fresh_supplied_identical_diagram": 5*d + 6 + gates*(3*d+1),
                             "direct_indexed_native_table": 5})
    finding = {name: certificate["finding_work"] for name, certificate in certificates.items()}
    return {"tariff": tariff, "per_operation_rows": rows, "finding_work_by_case": finding,
            "chain_valid_extent_choice_fresh_cost": 19,
            "lifecycle": "D_find + D_learn + D_store + sum(D_encode + D_use + D_decode + D_update)",
            "supplied_recipe_baseline": "A supplied identical verified recipe ties every use cost here. Its finding cost is a recipe lookup plus any required validation; it need not repeat predicate discovery.",
            "conclusion": "No execution-time or end-to-end cost advantage over the strongest supplied recipe or direct indexed tables is claimed. Synthesis supplies the missing recipe and its exact domain of validity."}


def main():
    certificates = {name: load(name + "-certificate.json") for name in ("chain4", "boolean3", "klein4", "m3", "m3-f", "s3")}
    result = {"boolean": boolean_readings(certificates["boolean3"]),
              "klein": klein_readings(certificates["klein4"]),
              "costs": cost_accounting(certificates)}
    for name in ("chain4", "m3-f"):
        result[name] = {"fresh_terms": check_fresh_terms(certificates[name], certificates[name]["families"][0]["layouts"][0])}
    path = ROOT / "reader-results.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"written": str(path), "klein_query_costs": [[v["track_position_zero_minimum_inspections"], v["permutation_parity_minimum_inspections"]] for v in result["klein"]["views"]],
                      "klein_three_query_frontier": result["klein"]["three_query_frontier"]["vectors"],
                      "joint_selection_pairs": len(result["boolean"]["join_input_relation"]["joint_triples"]),
                      "fresh_terms_checked": sum(value["fresh_terms"]["terms_checked"] for key, value in result.items() if key != "costs")}))


if __name__ == "__main__":
    main()
