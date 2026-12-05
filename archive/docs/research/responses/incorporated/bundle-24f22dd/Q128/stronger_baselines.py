#!/usr/bin/env python3
"""Reproduce stronger, explicit competitors to the synthesized incidence family.

The characteristic vector is a subject-independent binary code over the native
product.  The ultrametric recipes are intentionally hand-authored comparators:
neither recipe participates in the frozen compiler or pretends to be discovered
by it.  Counts are operation vectors for the exact algorithms below, not human
timings and not an optimum over arbitrary graphical or symbolic programs.

Run with no arguments; only Python's standard library and reference_model are
used.  The sealed family compiler is neither imported nor executed.
"""
from __future__ import annotations

from collections import deque
from itertools import product
import json
from math import prod
from pathlib import Path

from reference_model import filter_rows, native_model, pin_contexts


ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def add(total, work):
    for key, value in work.items():
        total[key] = total.get(key, 0) + value


def native_preparation(source):
    """Actually prepare S, giving an already supplied complete relation its credit."""
    names = [v["name"] for v in source["variables"]]
    domains = [tuple(v["values"]) for v in source["variables"]]
    positions = {name: i for i, name in enumerate(names)}
    constraints = [(tuple(positions[name] for name in c["scope"]),
                    {tuple(row) for row in c["allowed"]}) for c in source["constraints"]]
    work = {
        "native_coordinate_header_reads": len(names),
        "native_domain_value_key_reads": sum(map(len, domains)),
        "native_constraint_record_reads": len(constraints),
        "source_allowed_row_reads": sum(len(c["allowed"]) for c in source["constraints"]),
        "source_allowed_native_value_token_reads": sum(len(c["scope"]) * len(c["allowed"]) for c in source["constraints"]),
        "source_step_record_reads": len(source["variation"].get("steps", [])),
        "source_step_endpoint_native_value_token_reads": 2 * len(names) * len(source["variation"].get("steps", [])),
        "candidate_native_rows": 0,
        "extra_native_constraint_membership_tests": 0,
        "extra_constraint_native_coordinate_reads": 0,
        "focus_native_value_reads": len(names),
        "focus_legality_lookups": 1,
        "locked_native_coordinate_comparisons": 0,
        "step_endpoint_legality_lookups": 0,
        "adjacency_reference_writes": 0,
        "reachable_step_reference_scans": 0,
        "reached_set_membership_tests": 0,
        "retained_alternative_row_references": 0,
    }
    complete = [j for j, (scope, _) in enumerate(constraints)
                if set(scope) == set(range(len(names)))]
    if complete:
        chosen = min(complete, key=lambda j: len(constraints[j][1]))
        scope, rows = constraints[chosen]
        candidates = [tuple(row[scope.index(i)] for i in range(len(names))) for row in sorted(rows)]
        strategy = "Read the supplied full-scope relation; do not charge an invented larger candidate search."
    else:
        chosen = None
        candidates = product(*domains)
        strategy = "Generate the native product and test every supplied native constraint."
    legal = set()
    for row in candidates:
        work["candidate_native_rows"] += 1
        good = True
        for j, (scope, allowed) in enumerate(constraints):
            if j == chosen:
                continue
            work["extra_native_constraint_membership_tests"] += 1
            work["extra_constraint_native_coordinate_reads"] += len(scope)
            if tuple(row[i] for i in scope) not in allowed:
                good = False
                break
        if good:
            legal.add(row)
    focus = tuple(source["focus"][name] for name in names)
    require(focus in legal, "Baseline source focus is not legal")
    locked = [i for i, name in enumerate(names) if name not in source["variation"]["editable"]]
    if source["variation"]["kind"] == "valid_replacement":
        alternatives = set()
        for row in sorted(legal):
            good = True
            for i in locked:
                work["locked_native_coordinate_comparisons"] += 1
                if row[i] != focus[i]:
                    good = False
                    break
            if good:
                alternatives.add(row)
    else:
        adjacency = {}
        for edge in source["variation"]["steps"]:
            left = tuple(edge["from"][name] for name in names)
            right = tuple(edge["to"][name] for name in names)
            work["step_endpoint_legality_lookups"] += 2
            require(left in legal and right in legal, "Illegal native edge endpoint")
            for i in locked:
                work["locked_native_coordinate_comparisons"] += 1
                require(left[i] == right[i], "Step changes a locked native coordinate")
            adjacency.setdefault(left, []).append(right)
            work["adjacency_reference_writes"] += 1
        alternatives = {focus}
        pending = deque([focus])
        while pending:
            row = pending.popleft()
            for target in adjacency.get(row, ()):
                work["reachable_step_reference_scans"] += 1
                work["reached_set_membership_tests"] += 1
                if target not in alternatives:
                    alternatives.add(target)
                    pending.append(target)
    work["retained_alternative_row_references"] = len(alternatives)
    return names, domains, legal, alternatives, work, strategy


def characteristic_vector(names, domains, alternatives):
    """No per-tuple key table: addresses use the native ordered product."""
    radices = list(map(len, domains))
    bits = [int(tuple(row) in alternatives) for row in product(*domains)]
    return {
        "native_coordinates": list(names),
        "ordered_native_domains": [list(domain) for domain in domains],
        "radices": radices,
        "membership_bits": bits,
        "address_rule": "a_0=0; a_(i+1)=a_i*|D_i|+index_D_i(x_i). The final a_n indexes the bit. The rightmost coordinate varies fastest.",
        "inverse_rule": "For i=n-1 down to 0, (q,r)=divmod(address,|D_i|); decode x_i=D_i[r] and continue with address=q.",
        "construction": {
            "stored_binary_sites": len(bits),
            "binary_membership_writes": len(bits),
            "product_candidate_tuples": len(bits),
            "generated_native_coordinate_values": len(bits) * len(names),
            "alternative_set_membership_lookups": len(bits),
            "native_coordinate_header_tokens": len(names),
            "ordered_native_domain_key_tokens": sum(radices),
            "radix_integer_tokens": len(radices),
            "per_tuple_identity_key_tokens": 0,
            "address_decoder_recipe_supplied": 1,
        },
        "scope": "A generic finite binary code with a derived ordered tuple address. This is outside the native-coordinate projection-pane grammar, as are packed record codes. It uses the same binary mark alphabet; its tuple-address decoder and keys are explicitly priced. No cross-grammar optimum is asserted.",
    }


def read_characteristic(code, pins):
    names = code["native_coordinates"]
    domains = code["ordered_native_domains"]
    require(len(code["membership_bits"]) == prod(map(len, domains)), "Characteristic-vector length differs from native product")
    indices = [(names.index(name), value) for name, value in pins.items()]
    work = {
        "binary_site_inspections": 0,
        "native_coordinate_header_reads": len(names),
        "native_domain_value_key_reads": sum(map(len, domains)),
        "radix_integer_reads": len(domains),
        "address_decoder_recipe_reads": 1,
        "marked_tuple_address_decodings": 0,
        "integer_divmod_operations": 0,
        "native_domain_index_lookups": 0,
        "pin_native_value_comparisons": 0,
        "decoded_native_values_written": 0,
    }
    answer = []
    for address, bit in enumerate(code["membership_bits"]):
        work["binary_site_inspections"] += 1
        require(type(bit) is int and bit in (0, 1), "Characteristic site is not a bit")
        if not bit:
            continue
        work["marked_tuple_address_decodings"] += 1
        row = [None] * len(names)
        quotient = address
        for i in reversed(range(len(names))):
            quotient, remainder = divmod(quotient, len(domains[i]))
            work["integer_divmod_operations"] += 1
            row[i] = domains[i][remainder]
            work["native_domain_index_lookups"] += 1
        require(quotient == 0, "Characteristic address exceeds the native product")
        good = True
        for i, value in indices:
            work["pin_native_value_comparisons"] += 1
            if row[i] != value:
                good = False
                break
        if good:
            answer.append(tuple(row))
            work["decoded_native_values_written"] += len(names)
    return answer, work


def read_addressed_characteristic(code, pins):
    """Use the same marks, addressing only tuples compatible with the active pins."""
    names = code["native_coordinates"]
    domains = code["ordered_native_domains"]
    radices = list(map(len, domains))
    require(len(code["membership_bits"]) == prod(radices), "Characteristic-vector length differs from native product")
    ranks = [{value: rank for rank, value in enumerate(domain)} for domain in domains]
    work = {
        "binary_site_inspections": 0,
        "native_coordinate_header_reads": len(names),
        "native_domain_value_key_reads": sum(radices),
        "native_key_index_entries": sum(radices),
        "radix_integer_reads": len(radices),
        "address_encoder_recipe_reads": 1,
        "pinned_native_value_index_lookups": 0,
        "candidate_rank_tuples": 0,
        "generated_coordinate_ranks": 0,
        "integer_address_multiplications": 0,
        "integer_address_additions": 0,
        "native_domain_index_lookups": 0,
        "decoded_native_values_written": 0,
    }
    allowed_ranks = []
    for i, name in enumerate(names):
        if name in pins:
            work["pinned_native_value_index_lookups"] += 1
            allowed_ranks.append((ranks[i][pins[name]],))
        else:
            allowed_ranks.append(range(radices[i]))
    answer = []
    for digits in product(*allowed_ranks):
        work["candidate_rank_tuples"] += 1
        work["generated_coordinate_ranks"] += len(names)
        address = digits[0] if digits else 0
        for i in range(1, len(digits)):
            address = address * radices[i] + digits[i]
            work["integer_address_multiplications"] += 1
            work["integer_address_additions"] += 1
        bit = code["membership_bits"][address]
        work["binary_site_inspections"] += 1
        require(type(bit) is int and bit in (0, 1), "Characteristic site is not a bit")
        if bit:
            answer.append(tuple(domains[i][rank] for i, rank in enumerate(digits)))
            work["native_domain_index_lookups"] += len(names)
            work["decoded_native_values_written"] += len(names)
    return answer, work


def native_law(values, work):
    """Hand-authored case analysis equivalent to all three strong inequalities."""
    x, y, z = values
    work["native_law_calls"] = work.get("native_law_calls", 0) + 1
    work["numeric_less_than_comparisons"] = work.get("numeric_less_than_comparisons", 0) + 1
    if x < y:
        work["numeric_equality_comparisons"] = work.get("numeric_equality_comparisons", 0) + 1
        return z == y
    work["numeric_greater_than_comparisons"] = work.get("numeric_greater_than_comparisons", 0) + 1
    if x > y:
        work["numeric_equality_comparisons"] = work.get("numeric_equality_comparisons", 0) + 1
        return z == x
    work["numeric_less_equal_comparisons"] = work.get("numeric_less_equal_comparisons", 0) + 1
    return z <= x


def maximum(values, work):
    result = values[0]
    for value in values[1:]:
        work["numeric_maximum_comparisons"] = work.get("numeric_maximum_comparisons", 0) + 1
        if value > result:
            result = value
    return result


def symbolic_prelude(model, decode_numeric=True):
    work = {
        "native_coordinate_header_reads": 3,
        "native_domain_value_key_reads": 9,
        "native_value_to_integer_decodings": 9 if decode_numeric else 0,
        "native_law_recipe_reads": 1,
        "pin_domain_restrictions": 0,
        "native_product_candidates": 0,
        "generated_native_coordinate_values": 0,
        "decoded_native_values_written": 0,
    }
    numeric = {value: int(value) for domain in model["domains"] for value in domain} if decode_numeric else {}
    return numeric, work


def native_law_query(model, pins, steps_mode):
    """Restrict generation by pins first; do not scan all 27 candidates blindly."""
    numeric, work = symbolic_prelude(model)
    domains = []
    for name, domain in zip(model["names"], model["domains"]):
        if name in pins:
            domains.append((pins[name],))
            work["pin_domain_restrictions"] += 1
        else:
            domains.append(domain)
    focus_maximum = None
    if steps_mode:
        work["native_focus_value_reads"] = 3
        work["native_focus_integer_lookups"] = 3
        work["native_step_invariant_recipe_reads"] = 1
        focus_maximum = maximum([numeric[v] for v in model["focus"]], work)
    answer = []
    for row in product(*domains):
        work["native_product_candidates"] += 1
        work["generated_native_coordinate_values"] += 3
        work["native_integer_map_lookups"] = work.get("native_integer_map_lookups", 0) + 3
        values = [numeric[v] for v in row]
        if not native_law(values, work):
            continue
        if steps_mode:
            h = maximum(values, work)
            work["native_diameter_equality_comparisons"] = work.get("native_diameter_equality_comparisons", 0) + 1
            if h != focus_maximum:
                continue
        answer.append(tuple(row))
        work["decoded_native_values_written"] += 3
    return answer, work


def native_parametric_query(model, pins, steps_mode):
    """Generate each metric once from (diameter, low coordinate, lower value)."""
    numeric, work = symbolic_prelude(model, decode_numeric=steps_mode)
    work["native_parametric_generator_recipe_reads"] = 1
    work["native_law_recipe_reads"] = 0
    work["native_product_candidates"] = 0
    work["generator_diameter_choices"] = 0
    work["generator_lower_value_choices"] = 0
    work["generator_coordinate_choices"] = 0
    work["pin_native_value_comparisons"] = 0
    keys = model["domains"][0]
    if steps_mode:
        work["native_focus_value_reads"] = 3
        work["native_focus_integer_lookups"] = 3
        work["native_step_invariant_recipe_reads"] = 1
        diameter = maximum([numeric[v] for v in model["focus"]], work)
        work["diameter_native_key_lookup"] = 1
        choices = [(keys.index(str(diameter)), str(diameter))]
    else:
        choices = list(enumerate(keys))
    candidates = []
    for rank, h in choices:
        work["generator_diameter_choices"] += 1
        candidates.append((h, h, h))
        for lower in keys[:rank]:
            work["generator_lower_value_choices"] += 1
            for i in range(3):
                work["generator_coordinate_choices"] += 1
                row = [h, h, h]
                row[i] = lower
                candidates.append(tuple(row))
    answer = []
    checks = [(model["names"].index(name), value) for name, value in pins.items()]
    for row in candidates:
        work["native_product_candidates"] += 1
        work["generated_native_coordinate_values"] += 3
        good = True
        for i, value in checks:
            work["pin_native_value_comparisons"] += 1
            if row[i] != value:
                good = False
                break
        if good:
            answer.append(row)
            work["decoded_native_values_written"] += 3
    return answer, work


def validate_native_recipe(source, model):
    """Charge the actual finite conformance audit, separate from recipe discovery."""
    require(model["names"] == ["d_AB", "d_AC", "d_BC"], "Native-law comparator is specifically the documented ultrametric baseline")
    require(model["domains"] == [("1", "2", "3")] * 3, "Native-law comparator requires the documented ordered numeric domains")
    require(model["editable"] == {0, 1, 2}, "Native-law comparator assumes all distances editable")
    work = {
        "hand_authored_predicate_recipes_supplied": 1,
        "hand_authored_generator_recipes_supplied": 1,
        "hand_authored_reachability_proofs_supplied": int(source["variation"]["kind"] == "native_steps"),
        "native_product_candidates": 0,
        "native_value_to_integer_decodings": 0,
        "source_legality_membership_comparisons": 0,
        "original_inequality_maximum_comparisons": 0,
        "original_inequality_bound_comparisons": 0,
        "source_native_step_records_read": len(model["edges"]),
        "source_step_endpoint_native_value_tokens_read": 6 * len(model["edges"]),
        "legal_ordered_endpoint_pairs_checked": 0,
        "endpoint_coordinate_equality_comparisons": 0,
        "step_relation_membership_comparisons": 0,
        "generated_relation_rows": 0,
        "generated_relation_native_value_entries": 0,
        "reader_cached_relation_rows": 0,
    }
    generated = set()
    for row in model["universe"]:
        work["native_product_candidates"] += 1
        values = tuple(map(int, row))
        work["native_value_to_integer_decodings"] += 3
        derived = native_law(values, work)
        original = True
        for i in range(3):
            other = [values[j] for j in range(3) if j != i]
            work["original_inequality_maximum_comparisons"] += 1
            bound = other[0] if other[0] >= other[1] else other[1]
            work["original_inequality_bound_comparisons"] += 1
            if values[i] > bound:
                original = False
                break
        require(derived == original, "Case-analysis recipe disagrees with the original strong inequalities")
        work["source_legality_membership_comparisons"] += 1
        require(derived == (row in model["legal"]), "The native source table is not the stated ultrametric relation")
        if derived:
            generated.add(row)
    work["generated_relation_rows"] = len(generated)
    work["generated_relation_native_value_entries"] = 3 * len(generated)
    if source["variation"]["kind"] == "native_steps":
        supplied = set(model["edges"])
        for left, right in product(sorted(generated), repeat=2):
            work["legal_ordered_endpoint_pairs_checked"] += 1
            work["endpoint_coordinate_equality_comparisons"] += 3
            licensed = sum(x != y for x, y in zip(left, right)) == 1
            work["step_relation_membership_comparisons"] += 1
            require(licensed == ((left, right) in supplied), "Supplied steps are not exactly all legal one-distance replacements")
        work["native_value_to_integer_decodings"] += 3
        h = maximum(tuple(map(int, model["focus"])), work)
        predicted = set()
        for row in sorted(generated):
            work["native_value_to_integer_decodings"] += 3
            row_h = maximum(tuple(map(int, row)), work)
            work["native_diameter_equality_comparisons"] = work.get("native_diameter_equality_comparisons", 0) + 1
            if row_h == h:
                predicted.add(row)
    else:
        predicted = generated
    require(predicted == set(model["alternatives"]), "Native invariant prediction disagrees with independent reachability")
    return work


def native_law_routes(model):
    """Construct actual supplied-step witnesses using the proved diameter rule."""
    focus = model["focus"]
    h = str(max(map(int, focus)))
    hub = (h, h, h)
    edge_refs = {edge: i for i, edge in enumerate(model["edges"])}
    work = {"native_focus_value_reads": 3,
            "native_value_to_integer_decodings": 3,
            "numeric_maximum_comparisons": 2,
            "native_endpoint_coordinate_comparisons": 0,
            "native_step_index_record_reads": len(model["edges"]),
            "native_step_index_endpoint_value_reads": 6 * len(model["edges"]),
            "native_step_index_reference_writes": len(model["edges"]),
            "native_path_stage_value_entries": 0,
            "native_path_stage_bindings": 0,
            "supplied_native_edge_reference_lookups": 0,
            "supplied_native_edge_references": 0}
    records = []
    for target in sorted(model["alternatives"]):
        work["native_endpoint_coordinate_comparisons"] += 3
        changed = sum(a != b for a, b in zip(focus, target))
        path = (focus,) if changed == 0 else (focus, target) if changed == 1 else (focus, hub, target)
        refs = []
        for left, right in zip(path, path[1:]):
            work["supplied_native_edge_reference_lookups"] += 1
            require((left, right) in edge_refs, "Native-law route includes an unsupplied step")
            refs.append(edge_refs[(left, right)])
        work["native_path_stage_bindings"] += len(path)
        work["native_path_stage_value_entries"] += 3 * len(path)
        work["supplied_native_edge_references"] += len(refs)
        records.append({"target": list(target), "path": [list(row) for row in path],
                        "supplied_step_indices": refs})
    return {"recipe": "Return the focus for itself; if one coordinate differs, use that supplied edge; otherwise route through the equilateral triple of the fixed focus diameter.",
            "work": work, "routes": records,
            "storage_scope": "Native path records are additional evidence. If displayed by the incidence painter, every stage needs nine binary sites, three native headers per route and the explicit step references. The characteristic vector itself encodes endpoints only."}


def run_case(stem):
    source = json.loads((ROOT / "fresh" / f"{stem}.json").read_text())
    model = native_model(source)
    names, domains, legal, alternatives, preparation, strategy = native_preparation(source)
    require(legal == set(model["legal"]) and alternatives == set(model["alternatives"]), "Baseline preparation disagrees with independent native semantics")
    code = characteristic_vector(names, domains, alternatives)
    require(len(code["membership_bits"]) == prod(map(len, domains)), "Wrong characteristic-vector size")
    # A changed membership site must change the decoded native set exactly at
    # that site's native address; this detects any cached-source answer oracle.
    for address, row in enumerate(product(*domains)):
        changed = {**code, "membership_bits": list(code["membership_bits"])}
        changed["membership_bits"][address] ^= 1
        decoded, _ = read_characteristic(changed, {})
        require(set(decoded) == alternatives.symmetric_difference({tuple(row)}), "Characteristic reader is not reading the actual membership site")
        addressed_decoded, _ = read_addressed_characteristic(changed, {})
        require(set(addressed_decoded) == alternatives.symmetric_difference({tuple(row)}), "Addressed characteristic reader is not reading the actual membership site")
    audit = validate_native_recipe(source, model)
    steps_mode = source["variation"]["kind"] == "native_steps"
    totals = {"characteristic_vector": {}, "addressed_characteristic_vector": {},
              "native_law": {}, "native_parametric_generator": {}}
    contexts = []
    for pins in pin_contexts(model):
        expected = filter_rows(model, model["alternatives"], pins)
        actual, work = read_characteristic(code, pins)
        require(frozenset(actual) == expected, "Characteristic reader gives wrong native answers")
        addressed_actual, addressed_work = read_addressed_characteristic(code, pins)
        require(frozenset(addressed_actual) == expected, "Addressed characteristic reader gives wrong native answers")
        law_actual, law_work = native_law_query(model, pins, steps_mode)
        require(frozenset(law_actual) == expected, "Hand-authored predicate gives wrong native answers")
        generated_actual, generated_work = native_parametric_query(model, pins, steps_mode)
        require(frozenset(generated_actual) == expected and len(generated_actual) == len(expected), "Hand-authored native generator repeats or loses a native answer")
        add(totals["characteristic_vector"], work)
        add(totals["addressed_characteristic_vector"], addressed_work)
        add(totals["native_law"], law_work)
        add(totals["native_parametric_generator"], generated_work)
        contexts.append({"pins": pins, "native_answers": [list(row) for row in sorted(expected)],
                         "characteristic_vector_work": work,
                         "addressed_characteristic_vector_work": addressed_work,
                         "native_law_work": law_work,
                         "native_parametric_generator_work": generated_work})
    return {
        "source": f"fresh/{stem}.json",
        "native_product_size": len(model["universe"]),
        "legal_native_values": len(model["legal"]),
        "allowed_alternatives": len(model["alternatives"]),
        "characteristic_vector": code,
        "native_relation_preparation": {"strategy": strategy, "work": preparation},
        "hand_authored_recipe_conformance_audit": audit,
        "hand_authored_native_routes": native_law_routes(model) if steps_mode else None,
        "checks": {"pin_contexts": len(contexts),
                   "individual_membership_bit_mutations_checked": len(code["membership_bits"]),
                   "returned_native_witnesses": sum(len(row["native_answers"]) for row in contexts),
                   "all_characteristic_vector_native_answers_match": True,
                   "all_addressed_characteristic_vector_native_answers_match": True,
                   "all_native_law_answers_match": True,
                   "all_native_parametric_generator_answers_match": True},
        "all_context_use_totals": totals,
        "contexts": contexts,
    }


def run():
    cases = {stem: run_case(stem) for stem in ("ultrametric-replacement", "ultrametric-steps")}
    result = {
        "schema": "q128-03.stronger-baselines/1",
        "status": "all_stronger_baselines_passed",
        "measurement_contract": {
            "units": "Integer event counts for the explicit loops and readers in stronger_baselines.py. Event types are not assigned equal perceptual time; vectors must not be silently summed into empirical speed claims.",
            "reading": "Each pin context is a cold query. The full-scan characteristic reader reads every bit, reloads headers/domain keys/radices, decodes each marked address by divmod, then filters by pins. The stronger addressed reader reloads the same keys and builds explicit rank indices, generates only pin-compatible rank tuples, charges mixed-radix address arithmetic and inspects those sites; accepted tuples are decoded from the native domain keys. The direct predicate also generates only candidates compatible with pins. The parametric generator generates every native alternative once and filters by pins. No cached answer relation is used by either native-law query or by either characteristic reader.",
            "discovery": "The characteristic layout/address convention is one supplied generic recipe. The ultrametric case analysis, canonical generator, and diameter reachability proof are supplied human mathematical work, not discoveries of the frozen compiler. Recipe counts and finite conformance-audit operations are reported; elapsed human discovery time is unknown and is not zero.",
            "preparation": "Actual source-to-S preparation and characteristic-code creation are charged separately. The supplied full-scope native relation is read directly. The symbolic recipe conformance audit constructs the legal relation and verifies every supplied step condition; that finite audit relation is not retained as a free query oracle.",
            "labels": "The characteristic code uses three distinct native coordinate headers, all nine ordered domain entries, three radix integers, and one generic address rule. No full native tuple or witness-ID lookup table accompanies it. Array position is the address convention.",
            "scope": "This comparison strengthens the available baselines; it does not establish a minimum over arbitrary codes, native programs, or diagrams. Exact sites+headers optimality remains confined to the frozen native-coordinate incidence grammar.",
            "routes": "Endpoint query counts exclude the separately charged supplied-step witnesses. The characteristic vector requires the same native step evidence as any exact endpoint display. The hand-authored invariant recipe also constructs and checks an explicit path to each reachable native endpoint; those path records are reported separately.",
        },
        "hand_authored_recipe": {
            "native_predicate": "For (x,y,z): if x<y return z=y; else if x>y return z=x; else return z<=x.",
            "stored_predicate_comparison_sites": 5,
            "stored_predicate_conditional_sites": 2,
            "predicate_proof": "If x<y, y<=max(x,z) forces z>=y and z<=max(x,y)=y forces z=y; the third inequality then holds. The x>y case is symmetric. If x=y, the first two inequalities are automatic and the last is exactly z<=x. Thus the recipe is equivalent to all three published strong triangle inequalities.",
            "native_generator": "For each diameter h, emit (h,h,h); for each native l<h and each one of the three coordinates, emit the triple with l at that coordinate and h at the other two. Each ultrametric is emitted exactly once, since its maximum occurs at least twice.",
            "step_assumption": "The supplied directed relation consists of every pair of valid triples differing in exactly one distance, in both directions; all three distances are editable. The finite conformance audit checks this condition, not merely the reachable set.",
            "step_invariant_proof": "A valid triple's maximum occurs at least twice. A one-coordinate change cannot lower that maximum, because another coordinate still has it; raising above it would make a unique maximum and violate an inequality. Conversely, every valid triple of diameter h can reach (h,h,h) by raising its sole lower coordinate, and can be reached from (h,h,h) by lowering its chosen coordinate. Hence the alternatives from focus are exactly the legal triples of the focus diameter. These two-edge routes are an additional hand-authored native witness, not temporal permissions inferred from the endpoint set.",
            "fresh_human_translation": "Native decimal keys 1,2,3 are read as integers; d_AB,d_AC,d_BC are the three pair distances. This subject-specific arithmetic interpretation belongs to the baseline and is absent from the frozen compiler.",
        },
        "cases": cases,
    }
    (ROOT / "stronger-baselines.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    summary = {"status": result["status"], "cases": {name: {
        "pin_contexts": case["checks"]["pin_contexts"],
        "native_alternatives": case["allowed_alternatives"],
        "characteristic_binary_sites": case["characteristic_vector"]["construction"]["stored_binary_sites"],
        "all_context_use_totals": case["all_context_use_totals"],
    } for name, case in cases.items()}}
    print(json.dumps(summary, indent=2, sort_keys=True))
    return result


if __name__ == "__main__":
    run()
