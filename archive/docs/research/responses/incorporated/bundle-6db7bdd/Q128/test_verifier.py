#!/usr/bin/env python3
"""Mutation controls for independent verification of the round-04 producer.

The producer is invoked only through its published API to generate test data.
Native truth and certificate checks are separate implementations.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

import context_synthesis as producer
from reference_model import digest, native_model, response
from verify_model import (native_from_marks, verify_atlas, verify_commit, verify_model,
                          verify_query, verify_rebase)


ROOT = Path(__file__).resolve().parent
CONTROL_NAMES = ("word", "word-single", "mask", "mask-law", "multisort-dag", "nullary")


class CertificateMutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {name: json.loads((ROOT / "controls" / f"{name}.json").read_text()) for name in CONTROL_NAMES}
        cls.models = {name: producer.compile_source(source) for name, source in cls.sources.items()}

    def rejects(self, name, change):
        model = copy.deepcopy(self.models[name])
        change(model)
        with self.assertRaises((ValueError, KeyError, TypeError, IndexError)):
            verify_model(self.sources[name], model)

    def test_every_control_certificate(self):
        for name in CONTROL_NAMES:
            with self.subTest(control=name):
                self.assertEqual(verify_model(self.sources[name], self.models[name])["status"], "model_verified")

    def test_identity_contracts(self):
        for field in ("schema", "method_sha256", "compiler_sha256", "source_sha256", "algebra_id", "model_id"):
            with self.subTest(field=field):
                self.rejects("mask", lambda m, field=field: m.__setitem__(field, "incorrect"))
        self.rejects("mask", lambda m: m.__setitem__("source", self.sources["mask"]))

    def test_native_record_identity_and_ordered_ports(self):
        self.rejects("mask", lambda m: m["inputs"][0].__setitem__("editable", False))
        self.rejects("word", lambda m: m["nodes"][0]["arguments"].reverse())
        self.rejects("word", lambda m: m["topological_order"].reverse())

    def test_primitive_marks_and_keys(self):
        self.rejects("mask", lambda m: m["primitive_tables"][0]["marks"][0].reverse())
        self.rejects("mask", lambda m: m["primitive_tables"][0]["rows"].pop())
        self.rejects("mask", lambda m: m["primitive_tables"][0]["columns"].__setitem__(0, "1"))
        self.rejects("mask", lambda m: m["primitive_tables"][0]["marks"][0].__setitem__(0, True))
        self.rejects("mask", lambda m: m["primitive_tables"].clear())

    def test_bank_marks_types_bounds_and_witnesses(self):
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["functions"][0]["marks"][0].reverse())
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["functions"][0].__setitem__("output_sort", "unknown"))
        self.rejects("mask", lambda m: m["polynomial_banks"][0].__setitem__("finite_map_bound", 3))
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["functions"][0]["derivation"].__setitem__("value", "1"))
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["functions"].pop())

    def test_complete_pointwise_closure_is_required(self):
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["closure"].pop())
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["closure"].append(copy.deepcopy(m["polynomial_banks"][0]["closure"][0])))
        self.rejects("mask", lambda m: m["polynomial_banks"][0]["closure"][0].__setitem__("function_id", "invented"))

    def test_cyclic_function_certificate_is_not_a_construction(self):
        def corrupt(model):
            bank = model["polynomial_banks"][0]
            function = bank["functions"][0]
            function["derivation"] = {"kind": "apply", "operation": "mask", "arguments": [function["id"]]}
        self.rejects("mask", corrupt)

    def test_actual_scope_profiles_are_complete(self):
        self.rejects("mask", lambda m: m["scope_profiles"].pop())
        self.rejects("mask", lambda m: m["scope_profiles"].append(copy.deepcopy(m["scope_profiles"][0])))
        self.rejects("mask", lambda m: m["scope_profiles"][0].__setitem__("current_value", "1"))
        self.rejects("mask", lambda m: m["scope_profiles"][0]["scope"].clear())

    def test_scope_binding_cannot_be_erased_even_when_outputs_agree(self):
        # The output of this native control is constant. The retained native
        # intervention still depends on which distinct records are edited.
        self.rejects("mask", lambda m: m["scope_profiles"][0]["derivation"]["inputs"].pop())
        def drop_binding(model):
            proof = model["scope_profiles"][0]["derivation"]["inputs"]
            proof[0]["function_id"] = proof[1]["function_id"]
        self.rejects("mask", drop_binding)

    def test_bank_map_is_not_automatically_a_whole_intervention(self):
        def false_repair(model):
            bank = model["polynomial_banks"][0]
            constant_one = next(f["id"] for f in bank["functions"]
                                if f["derivation"] == {"kind": "constant", "value": "1"})
            model["scope_profiles"][0]["function_id"] = constant_one
            model["scope_profiles"][0]["derivation"]["output"] = constant_one
        self.rejects("mask", false_repair)

    def test_function_classes_and_refinement_are_exact(self):
        self.rejects("mask", lambda m: m["profile_groups"][0]["scopes"].pop())
        self.rejects("word", lambda m: m["refinement_trace"][0]["stages"].pop())
        self.rejects("word", lambda m: m["refinement_trace"][0]["stages"][0]["classes"][0]["observed_outputs"].__setitem__(0, "BBBB"))
        self.rejects("word", lambda m: m["refinement_trace"][0]["separating_values"].pop())

    def test_assignment_and_physical_accounting(self):
        self.rejects("mask", lambda m: m["initial_state"]["assignment"].__setitem__("x", "1"))
        self.rejects("mask", lambda m: m["initial_state"].__setitem__("assignment_sha256", "stale"))
        self.rejects("mask", lambda m: m["initial_state"].__setitem__("version", True))
        self.rejects("mask", lambda m: m["physical_cost"].__setitem__("scope_member_references", 0))
        self.rejects("mask", lambda m: m["work"]["discovery"].__setitem__("polynomial_maps_created", 0))

    def test_independent_display_reader_obeys_actual_marks(self):
        model = copy.deepcopy(self.models["mask"])
        self.assertEqual(response(native_from_marks(model), ("x",)), ("0", "0"))
        model["primitive_tables"][0]["marks"][1].reverse()
        # All cached profile graphs remain untouched. The independently decoded
        # primitive marks now denote a different native operation.
        self.assertEqual(response(native_from_marks(model), ("x",)), ("0", "1"))


class DynamicCommitmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {name: json.loads((ROOT / "controls" / f"{name}.json").read_text()) for name in CONTROL_NAMES}
        cls.models = {name: producer.compile_source(source) for name, source in cls.sources.items()}

    def state(self, name):
        return producer.initial_state(self.models[name])

    @staticmethod
    def reseal(result):
        record = result["record"]
        record["record_sha256"] = digest({key: value for key, value in record.items() if key != "record_sha256"})
        result["receipt_sha256"] = digest({key: result[key] for key in ("record", "realizations", "minimal_successful_scopes")})

    def test_native_queries_are_chosen_after_model_construction(self):
        for name in ("word", "mask", "multisort-dag"):
            source, model, state = self.sources[name], self.models[name], self.state(name)
            native = native_model(source)
            for selected, record in native["inputs"].items():
                if not record["editable"]:
                    continue
                for target in native["sorts"][native["output_sort"]]:
                    for mode in ("one", "discover"):
                        specification = {"p": selected, "kind": "achievement", "scope_mode": mode,
                                         "targets": [target], "require_change": True}
                        query = producer.query(model, state, **specification)
                        verify_query(source, model, state, specification, query)

    def test_resealed_operation_record_mutations_are_rejected(self):
        source, model, state = self.sources["mask"], self.models["mask"], self.state("mask")
        specification = {"p": "x", "kind": "substitution", "scope_mode": "chosen", "scope": ["x", "y"], "value": "1"}
        original = producer.query(model, state, **specification)
        changes = [
            lambda q: q["record"].__setitem__("model_id", "another"),
            lambda q: q["record"].__setitem__("algebra_id", "another"),
            lambda q: q["record"].__setitem__("assignment_version", 1),
            lambda q: q["record"].__setitem__("assignment_sha256", "stale"),
            lambda q: q["record"].__setitem__("sort", "wrong"),
            lambda q: q["record"].__setitem__("current_value", "1"),
            lambda q: q["record"].__setitem__("scopes", [["x"]]),
            lambda q: q["record"]["profiles"][0]["derivation"]["inputs"].pop(),
            lambda q: q["realizations"][0]["assignment"].__setitem__("y", "0"),
            lambda q: q["realizations"][0].__setitem__("whole", "1"),
            lambda q: q["record"].__setitem__("requested_value", "0"),
        ]
        for i, change in enumerate(changes):
            with self.subTest(mutation=i):
                damaged = copy.deepcopy(original)
                change(damaged)
                self.reseal(damaged)
                with self.assertRaises((ValueError, KeyError, TypeError)):
                    producer.commit(model, state, damaged)
                with self.assertRaises((ValueError, KeyError, TypeError)):
                    verify_query(source, model, state, specification, damaged)

    def test_false_bank_function_and_lost_choice_are_not_returned(self):
        source, model, state = self.sources["mask"], self.models["mask"], self.state("mask")
        specification = {"p": "x", "kind": "substitution", "scope_mode": "discover", "value": "1"}
        query = producer.query(model, state, **specification)
        with self.assertRaises(ValueError):
            producer.commit(model, state, query)
        damaged = copy.deepcopy(query)
        damaged["realizations"].pop()
        damaged["record"]["available_realizations"].pop()
        self.reseal(damaged)
        with self.assertRaises(ValueError):
            producer.commit(model, state, damaged)
        with self.assertRaises(ValueError):
            verify_query(source, model, state, specification, damaged)
        constant_one = next(f["id"] for f in model["polynomial_banks"][0]["functions"]
                            if f["derivation"] == {"kind": "constant", "value": "1"})
        damaged = copy.deepcopy(query)
        damaged["record"]["profiles"][0]["function_id"] = constant_one
        damaged["record"]["profiles"][0]["derivation"]["output"] = constant_one
        self.reseal(damaged)
        with self.assertRaises(ValueError):
            producer.commit(model, state, damaged, choice_index=0)

    def test_external_commitment_detects_a_coherent_different_query(self):
        source, model, state = self.sources["mask"], self.models["mask"], self.state("mask")
        original = {"p": "x", "kind": "substitution", "scope_mode": "chosen", "scope": ["x", "y"], "value": "1"}
        another = {**original, "scope": ["x"]}
        result = producer.query(model, state, **another)
        # This is a legitimate DIFFERENT command, not a malformed receipt.
        producer.commit(model, state, result)
        with self.assertRaises(ValueError):
            verify_query(source, model, state, original, result)
        # Changing the selected anchor within the same committed set is also a
        # coherent different query. Its full external commitment still differs.
        changed_anchor = producer.query(model, state, **{**original, "p": "y"})
        producer.commit(model, state, changed_anchor)
        with self.assertRaises(ValueError):
            verify_query(source, model, state, original, changed_anchor)

    def test_native_return_reentry_and_stale_context(self):
        source, model, state = self.sources["mask-law"], self.models["mask-law"], self.state("mask-law")
        atlas = producer.derive_profiles(model, state)
        specification = {"p": "x", "kind": "substitution", "scope_mode": "chosen", "scope": ["x", "y"], "value": "1"}
        query = producer.query(model, state, atlas=atlas, **specification)
        result = producer.commit(model, state, query)
        verify_commit(source, model, state, specification, query, result)
        with self.assertRaises(ValueError):
            producer.commit(model, result["state"], query)
        with self.assertRaises(ValueError):
            producer.query(model, result["state"], atlas=atlas, **specification)
        updated_atlas = producer.derive_profiles(model, result["state"])
        verify_atlas(source, model, result["state"], updated_atlas)
        back = {**specification, "value": "0"}
        next_query = producer.query(model, result["state"], atlas=updated_atlas, **back)
        final = producer.commit(model, result["state"], next_query)
        verify_commit(source, model, result["state"], back, next_query, final)
        self.assertEqual(final["state"]["assignment"], state["assignment"])
        self.assertEqual(final["state"]["version"], 2)

    def test_ABAB_original_role_survives_BBBB(self):
        source, model, state = self.sources["word"], self.models["word"], self.state("word")
        scope = ["position0", "position2"]
        specification = {"p": "position0", "kind": "substitution", "scope_mode": "chosen", "scope": scope, "value": "B"}
        query = producer.query(model, state, **specification)
        returned = producer.commit(model, state, query)
        verify_commit(source, model, state, specification, query, returned)
        rebased = producer.rebase(model, returned["state"], returned["record"], preserve="command", scope_policy="retain")
        verify_rebase(source, model, returned["record"], source, model, returned["state"], rebased)
        self.assertEqual(rebased["query"]["record"]["scopes"], [scope])
        old_role = {**specification, "value": "A"}
        old_answer = producer.query(model, returned["state"], **old_role)
        verify_query(source, model, returned["state"], old_role, old_answer)
        self.assertEqual(old_answer["realizations"][0]["whole"], "ABAB")
        new_role = {**old_role, "scope": ["position0", "position1", "position2", "position3"]}
        new_answer = producer.query(model, returned["state"], **new_role)
        verify_query(source, model, returned["state"], new_role, new_answer)
        self.assertEqual(new_answer["realizations"][0]["whole"], "AAAA")

    def test_unresolved_effect_rebase_preserves_origin_branches(self):
        source, model, state = self.sources["word"], self.models["word"], self.state("word")
        specification = {"p": "position0", "kind": "substitution", "scope_mode": "discover", "value": "B"}
        query = producer.query(model, state, **specification)
        rebased = producer.rebase(model, state, query["record"], preserve="effect", scope_policy="retain")
        verify_rebase(source, model, query["record"], source, model, state, rebased, preserve="effect")
        self.assertIsNone(rebased["query"])
        self.assertEqual({q["rebase_origin_realization"]["whole"] for q in rebased["queries"]}, {"BBAB", "BBBB"})
        lost = copy.deepcopy(rebased)
        lost["queries"].pop()
        with self.assertRaises(ValueError):
            verify_rebase(source, model, query["record"], source, model, state, lost, preserve="effect")

    def test_changed_law_separates_command_and_effect(self):
        old_source, old_model, old_state = self.sources["mask"], self.models["mask"], self.state("mask")
        new_source, new_model, new_state = self.sources["mask-law"], self.models["mask-law"], self.state("mask-law")
        specification = {"p": "x", "kind": "substitution", "scope_mode": "one", "value": "1", "require_change": True}
        query = producer.query(old_model, old_state, **specification)
        outcomes = {}
        for preserve in ("command", "effect"):
            result = producer.rebase(new_model, new_state, query["record"], preserve=preserve, scope_policy="retain")
            verify_rebase(old_source, old_model, query["record"], new_source, new_model, new_state, result, preserve=preserve)
            outcomes[preserve] = result
        self.assertEqual(outcomes["command"]["query"]["realizations"][0]["whole"], "1")
        self.assertEqual(outcomes["effect"]["query"]["realizations"], [])

    def test_rebase_rejects_old_scope_that_ceases_to_be_homogeneous(self):
        source, model, state = self.sources["word"], self.models["word"], self.state("word")
        old = producer.query(model, state, "position0", kind="substitution", scope_mode="chosen", scope=["position0", "position2"], value="B")
        once = producer.query(model, state, "position0", kind="substitution", scope_mode="one", value="B")
        returned = producer.commit(model, state, once)
        for preserve in ("command", "effect"):
            result = producer.rebase(model, returned["state"], old["record"], preserve=preserve, scope_policy="retain")
            verify_rebase(source, model, old["record"], source, model, returned["state"], result, preserve=preserve)
            self.assertEqual(result["status"], "not_permitted")

    def test_reference_copy_is_not_an_independently_editable_record(self):
        from test_reference import boolean_circuit
        original = boolean_circuit(6, values=("0", "0"), repeated=True)
        incorrect_unfolding = boolean_circuit(6, values=("0", "0"), repeated=False)
        a, b = native_model(original), native_model(incorrect_unfolding)
        self.assertEqual(response(a, ("p",))[0], response(b, ("p",))[0])
        self.assertNotEqual(response(a, ("p",))[1], response(b, ("p",))[1])


if __name__ == "__main__":
    unittest.main()
