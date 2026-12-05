#!/usr/bin/env python3
"""Read synthesized guards using only the declared certificate producers.

Native JSON is a reproducible provider fixture, not public metadata granted to
the simulated reader. This monitor never evaluates the input question and never
uses an instance's hidden type or expected answer to select an observation.
The source and prior are declared assumptions; reproduce.py checks them against
the whole native fixture in a separate, explicitly stronger baseline.
"""
from __future__ import annotations

from typing import Any, Iterable

from observation_compiler import (
    realize_powerset_feature, search_powerset_feature,
    validate_powerset_native, verify_powerset_feature_certificate,
)
from vector_adapter import (
    native_data, realize_feature, search_vector_feature,
    verify_feature_certificate,
)


def certificate_value(certificate: dict[str, Any]) -> bool:
    result = certificate.get("value", certificate.get("answer"))
    if type(result) is not bool:
        raise ValueError("A native observation certificate needs a Boolean result")
    return result


def verify_observation(feature, native, certificate):
    if native["kind"] == "powerset":
        return verify_powerset_feature_certificate(feature, native, certificate)
    return verify_feature_certificate(feature, native, certificate)


def matched_guard(report, observations):
    for label in ("true", "false"):
        for clause in report["access_analysis"][label + "_certificates"]["clauses"]:
            if all(observations.get(literal["feature"]) is literal["value"]
                   for literal in clause):
                return label == "true", clause
    return None, None


def run_reader(report: dict[str, Any], native: dict[str, Any],
               samples: list[Any] | None = None) -> dict[str, Any]:
    """Execute an input-derived monitor on one finite access prefix.

    Under a stream contract, calling again with a longer persistent prefix
    performs a further finite search. Unknown is not a negative observation.
    Under the total contracts the generated observations terminate. Source and
    prior validation are not smuggled in as observations of the question.
    """
    if not report.get("consistent"):
        raise ValueError("An inconsistent prior has no legal native instance")
    if native["kind"] != report["source"]["kind"]:
        raise ValueError("Source and native fixture differ")
    if native["kind"] == "powerset":
        validate_powerset_native(native, report["source"])
    else:
        p, _, values, _ = native_data(native)
        if p != report["source"]["p"]:
            raise ValueError("Source and native field differ")
    if set(report["variables"]) != set(native["variables"]):
        raise ValueError("Selected native names differ from the compiled input")

    access = report["access"]["kind"]
    samples = [] if samples is None else samples
    features = {feature["id"]: feature for feature in report["derived_features"]}
    clauses = [clause for polarity in ("true", "false")
               for clause in report["access_analysis"][polarity + "_certificates"]["clauses"]]
    needed = {literal["feature"] for clause in clauses for literal in clause}
    total = set(report["access_analysis"]["total_features"])
    positive = set(report["access_analysis"]["positive_witness_only_features"])
    # Public, formula-derived order. It does not depend on hidden native values.
    order = sorted(needed, key=lambda key: (
        features[key]["required_access"] != "named", key not in total, key))
    observations: dict[str, bool] = {}
    receipts = []
    unfinished = []
    steps = []
    answer, guard = matched_guard(report, observations)
    for key in order:
        if answer is not None:
            break
        feature = features[key]
        # Do not spend work on a literal after every guard using it is refuted.
        live = [clause for clause in clauses if not any(
            lit["feature"] in observations and observations[lit["feature"]] is not lit["value"]
            for lit in clause)]
        if not any(any(lit["feature"] == key for lit in clause) for clause in live):
            continue
        if key in total:
            certificate = (realize_powerset_feature(feature, native, access)
                           if native["kind"] == "powerset" else
                           realize_feature(feature, native, access))
        elif key in positive:
            result = (search_powerset_feature(feature, native, samples)
                      if native["kind"] == "powerset" else
                      search_vector_feature(feature, native, samples))
            if result["status"] == "unknown":
                unfinished.append(result)
                continue
            certificate = result["certificate"]
        else:
            raise AssertionError("A synthesized guard requests unavailable evidence")
        if not verify_observation(feature, native, certificate):
            raise AssertionError("Native certificate verification failed")
        value = certificate_value(certificate)
        observations[key] = value
        receipts.append(certificate)
        answer, guard = matched_guard(report, observations)
        remaining = [tp["id"] for tp in report["types"] if all(
            tp["feature_values"][name] is truth for name, truth in observations.items())]
        if not remaining:
            raise ValueError("Observed facts contradict the declared prior or source")
        steps.append({"observed_feature": key, "value": value,
                      "remaining_legal_types": remaining, "answer": answer})

    compatible = [tp for tp in report["types"] if all(
        tp["feature_values"][key] is value for key, value in observations.items())]
    possible_answers = sorted({tp["answer"] for tp in compatible})
    if answer is not None and possible_answers != [answer]:
        raise AssertionError("Synthesized guard is not sound on all compatible types")
    countermodels = []
    if answer is None:
        for value in possible_answers:
            tp = next(tp for tp in compatible if tp["answer"] is value)
            countermodels.append({"answer": value, "type_id": tp["id"], "native": tp["native"]})
    return {
        "access": access, "status": "certified" if answer is not None else "unknown",
        "answer": answer, "scope": "entire model in the declared source class, assuming the prior",
        "observations": observations, "matched_guard": guard,
        "certificates": receipts, "unfinished_searches": unfinished, "steps": steps,
        "remaining_type_ids": [tp["id"] for tp in compatible],
        "possible_answers": possible_answers,
        "compatible_native_answers": countermodels,
        "uses_task_answer_oracle": False,
        "sample_count": len(samples) if access == "set_stream" else None,
    }


def monitor_stream(report: dict[str, Any], native: dict[str, Any],
                   supply: Iterable[Any]) -> dict[str, Any]:
    """Monitor a persistent native-element supply until a guard is certified.

    On a live fair supply, this terminates exactly where the synthesized
    certificate cover guarantees it. Ending a Python iterator is only a pause
    in the supplied prefix; it never authorizes ambient exhaustion.
    """
    if report["access"]["kind"] != "set_stream":
        raise ValueError("This monitor requires the ambient-element stream contract")
    prefix = []
    reading = run_reader(report, native, prefix)
    if reading["answer"] is not None:
        return reading
    for sample in supply:
        prefix.append(sample)
        reading = run_reader(report, native, prefix)
        if reading["answer"] is not None:
            return reading
    reading["supply_state"] = "prefix ended without a model-completeness assertion"
    return reading
