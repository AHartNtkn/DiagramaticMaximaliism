#!/usr/bin/env python3
"""Decide whether singleton wire models have one common faithful interpretation.

Usage:
    python3 tools/singleton_wires.py input.json
    python3 tools/singleton_wires.py - < input.json
    python3 tools/singleton_wires.py < input.json
    python3 tools/singleton_wires.py --self-test

Input JSON:
    {
      "signature": {"f": [1, 1], "g": [1, 1]},
      "models": [
        {"f": true, "g": false},
        {"f": false, "g": true}
      ]
    }

An arity [m, n] means m input wires and n output wires. A Boolean table is
true for the unique nonempty relation and false for the empty relation.
Generator names must be nonempty strings; arities must be nonnegative
integers. Each model must specify exactly the signature's generators.
Model indices in the result are zero-based.

The result is either a faithful singleton model, whose alphabet size 1 is
minimal, or a counterexample for every supplied model. Each counterexample
gives two compressed straight-line programs with the same boundary. To
execute a block {"generator": g, "repetitions": c}, apply g to the first
m_g current wires c times, leaving every other current wire as an identity.
The returned common input arity guarantees that these operations are valid.

Why this is a decision procedure:
* Singleton source models equate the two-wire identity and transposition,
  so any faithful model must also have a singleton alphabet.
* Tensor cancellation and the subproduct criterion imply that a
  singleton representation exists exactly when one supplied model is
  faithful: in a minimal faithful subfamily, all diagrams have synchronized
  emptiness, and singleton relations are determined by emptiness.
* A diagram's Boolean value depends only on its generator support S.
* Supports S and T admit diagrams with a common boundary exactly when
  sum((n_g-m_g)*x_g for g in S) equals
  sum((n_g-m_g)*y_g for g in T), with every x_g,y_g positive.
  Any such multisets can be executed after choosing enough initial wires.

The homogeneous equation for a support pair has a positive integer solution
exactly when its signed coefficient list is all zero or has both signs.
The implementation exhausts the finite support pairs and constructs exact
integer witnesses using that criterion. The worst-case support enumeration
is exponential in the number of generators.
"""

from __future__ import annotations

import argparse
import json
import sys
import unittest


def parallel_multiplicities(
    deltas: list[int], left_support: int, right_support: int
) -> tuple[list[int], list[int]] | None:
    """Return positive-on-support multiplicities with equal net wire changes.

    Write the equation as sum(c_j*z_j)=0 with all z_j positive. If the
    nonzero coefficients have only one sign, no solution is possible. If
    both signs occur, let P be the sum of positive coefficients and N the
    sum of absolute negative coefficients. Assign multiplicity N to every
    positive coefficient, P to every negative coefficient, and 1 to zeros.
    The resulting sum is P*N-N*P=0. If every coefficient is zero, use 1.
    """
    left_indices = [j for j in range(len(deltas)) if left_support & (1 << j)]
    right_indices = [j for j in range(len(deltas)) if right_support & (1 << j)]
    coefficients = [deltas[j] for j in left_indices]
    coefficients += [-deltas[j] for j in right_indices]
    positive_sum = sum(value for value in coefficients if value > 0)
    negative_sum = sum(-value for value in coefficients if value < 0)
    if bool(positive_sum) != bool(negative_sum):
        return None
    counts = [negative_sum if value > 0 else positive_sum if value < 0 else 1
              for value in coefficients]
    left = [0] * len(deltas)
    right = [0] * len(deltas)
    for offset, j in enumerate(left_indices):
        left[j] = counts[offset]
    for offset, j in enumerate(right_indices, start=len(left_indices)):
        right[j] = counts[offset]
    return left, right


def required_input_arity(
    arities: list[tuple[int, int]], multiplicities: list[int]
) -> tuple[int, int]:
    """Return least initial width for signature-order blocks, and net change."""
    needed = 0
    change = 0
    for (inputs, outputs), count in zip(arities, multiplicities):
        if count == 0:
            continue
        delta = outputs - inputs
        lowest_before = change + min(0, (count - 1) * delta)
        needed = max(needed, inputs - lowest_before)
        change += count * delta
    return needed, change


def validate_instance(data: object) -> tuple[list[str], list[tuple[int, int]], list[dict]]:
    if not isinstance(data, dict):
        raise ValueError("the input must be a JSON object")
    if set(data) != {"signature", "models"}:
        raise ValueError("the input must have exactly 'signature' and 'models' keys")
    signature = data["signature"]
    models = data["models"]
    if not isinstance(signature, dict):
        raise ValueError("'signature' must map generator names to [input_arity, output_arity]")
    if not isinstance(models, list) or not models:
        raise ValueError("'models' must be a nonempty list")
    names = list(signature)
    arities = []
    for name, arity in signature.items():
        if not isinstance(name, str) or not name:
            raise ValueError("every generator name must be a nonempty string")
        if not isinstance(arity, (list, tuple)) or len(arity) != 2:
            raise ValueError(f"arity for {name!r} must be a pair")
        if any(type(value) is not int or value < 0 for value in arity):
            raise ValueError(f"arity for {name!r} must consist of nonnegative integers")
        arities.append((arity[0], arity[1]))
    for i, model in enumerate(models):
        if not isinstance(model, dict) or set(model) != set(signature):
            raise ValueError(f"model {i} must give exactly the signature's generator tables")
        if any(type(model[name]) is not bool for name in names):
            raise ValueError(f"model {i} tables must be JSON booleans")
    return names, arities, models


def solve_instance(data: object) -> dict:
    names, arities, models = validate_instance(data)
    deltas = [outputs - inputs for inputs, outputs in arities]
    false_masks = [
        sum(1 << j for j, name in enumerate(names) if not model[name])
        for model in models
    ]
    truths = [
        sum(1 << i for i, false_mask in enumerate(false_masks) if not support & false_mask)
        for support in range(1 << len(names))
    ]
    alive = set(range(len(models)))
    counterexamples: dict[int, dict] = {}

    for left_support, left_truth in enumerate(truths):
        for right_support in range(left_support + 1, len(truths)):
            right_truth = truths[right_support]
            if left_truth == right_truth:
                continue
            collapsed = [
                i for i in sorted(alive)
                if ((left_truth >> i) & 1) == ((right_truth >> i) & 1)
            ]
            if not collapsed:
                continue
            multiplicities = parallel_multiplicities(deltas, left_support, right_support)
            if multiplicities is None:
                continue
            left_counts, right_counts = multiplicities
            left_needed, change = required_input_arity(arities, left_counts)
            right_needed, right_change = required_input_arity(arities, right_counts)
            assert change == right_change
            common_input = max(left_needed, right_needed)

            def describe(counts: list[int], truth: int) -> dict:
                return {
                    "support": [name for name, count in zip(names, counts) if count],
                    "multiplicities": {
                        name: count for name, count in zip(names, counts) if count
                    },
                    "program": [
                        {"generator": name, "repetitions": count}
                        for name, count in zip(names, counts) if count
                    ],
                    "joint_truth": [bool((truth >> i) & 1) for i in range(len(models))],
                }

            certificate = {
                "boundary": {"inputs": common_input, "outputs": common_input + change},
                "left": describe(left_counts, left_truth),
                "right": describe(right_counts, right_truth),
            }
            for i in collapsed:
                counterexamples[i] = {"model_index": i, **certificate}
                alive.remove(i)
            if not alive:
                return {
                    "exists": False,
                    "minimum_alphabet_size": None,
                    "reason": "No supplied singleton model reflects the joint kernel.",
                    "counterexamples": [counterexamples[i] for i in range(len(models))],
                }

    chosen = min(alive)
    return {
        "exists": True,
        "minimum_alphabet_size": 1,
        "alphabet": [0],
        "model_index": chosen,
        "generator_tables": dict(models[chosen]),
        "faithful_model_indices": sorted(alive),
    }


class SingletonSolverTests(unittest.TestCase):
    def check_certificate(self, data: dict, result: dict) -> None:
        self.assertFalse(result["exists"])
        self.assertEqual(len(result["counterexamples"]), len(data["models"]))
        for certificate in result["counterexamples"]:
            candidate = certificate["model_index"]
            boundary = certificate["boundary"]
            values = []
            for side in ("left", "right"):
                description = certificate[side]
                width = boundary["inputs"]
                seen = set()
                truth = [True] * len(data["models"])
                for block in description["program"]:
                    name, count = block["generator"], block["repetitions"]
                    self.assertGreater(count, 0)
                    inputs, outputs = data["signature"][name]
                    for _ in range(count):
                        self.assertGreaterEqual(width, inputs)
                        width += outputs - inputs
                    seen.add(name)
                    truth = [value and model[name] for value, model in zip(truth, data["models"])]
                self.assertEqual(width, boundary["outputs"])
                self.assertEqual(seen, set(description["support"]))
                self.assertEqual(truth, description["joint_truth"])
                values.append(truth)
            self.assertNotEqual(values[0], values[1])
            self.assertEqual(values[0][candidate], values[1][candidate])

    def test_scalar_negative_control(self) -> None:
        data = {"signature": {"s": [0, 0], "t": [0, 0]},
                "models": [{"s": True, "t": False}, {"s": False, "t": True}]}
        self.check_certificate(data, solve_instance(data))

    def test_unary_negative_control(self) -> None:
        data = {"signature": {"f": [1, 1], "g": [1, 1]},
                "models": [{"f": True, "g": False}, {"f": False, "g": True}]}
        self.check_certificate(data, solve_instance(data))

    def test_thin_false_split_positive(self) -> None:
        data = {"signature": {"split": [1, 2]},
                "models": [{"split": False}, {"split": True}]}
        result = solve_instance(data)
        self.assertTrue(result["exists"])
        self.assertEqual(result["minimum_alphabet_size"], 1)
        self.assertEqual(result["faithful_model_indices"], [0, 1])

    def test_total_singleton_positive(self) -> None:
        data = {"signature": {"start": [0, 2], "join": [2, 1], "end": [1, 0]},
                "models": [{"start": True, "join": True, "end": True}]}
        self.assertTrue(solve_instance(data)["exists"])

    def test_mixed_deltas_with_zero_and_redundant_model(self) -> None:
        data = {"signature": {"up": [0, 1], "down": [1, 0], "zero": [1, 1]},
                "models": [{"up": True, "down": True, "zero": False},
                           {"up": True, "down": True, "zero": True}]}
        result = solve_instance(data)
        self.assertTrue(result["exists"])
        self.assertEqual(result["faithful_model_indices"], [0])

    def test_positive_deltas_negative(self) -> None:
        data = {"signature": {"p": [0, 2], "q": [0, 3]},
                "models": [{"p": True, "q": False}, {"p": False, "q": True}]}
        self.check_certificate(data, solve_instance(data))

    def test_negative_deltas_negative(self) -> None:
        data = {"signature": {"p": [2, 0], "q": [3, 0]},
                "models": [{"p": True, "q": False}, {"p": False, "q": True}]}
        self.check_certificate(data, solve_instance(data))

    def test_mixed_sign_deltas_negative(self) -> None:
        data = {"signature": {"up": [0, 1], "down": [1, 0]},
                "models": [{"up": True, "down": False}, {"up": False, "down": True}]}
        self.check_certificate(data, solve_instance(data))

    def test_empty_signature(self) -> None:
        result = solve_instance({"signature": {}, "models": [{}, {}]})
        self.assertEqual(result["faithful_model_indices"], [0, 1])

    def test_support_arithmetic(self) -> None:
        feasible = [([], 0, 0), ([0, 0], 1, 2), ([2, 3], 1, 2),
                    ([-2, -3], 1, 2), ([4, -6], 3, 0), ([4, -6], 0, 3),
                    ([0, 4, -6], 7, 0), ([5, -7], 3, 3)]
        for deltas, left_support, right_support in feasible:
            with self.subTest(deltas=deltas, left=left_support, right=right_support):
                answer = parallel_multiplicities(deltas, left_support, right_support)
                self.assertIsNotNone(answer)
                left, right = answer
                self.assertEqual(sum(d * x for d, x in zip(deltas, left)),
                                 sum(d * y for d, y in zip(deltas, right)))
                for counts, support in ((left, left_support), (right, right_support)):
                    self.assertEqual(sum(1 << j for j, count in enumerate(counts) if count), support)
                    self.assertTrue(all(count >= 0 for count in counts))
        infeasible = [([2, 3], 3, 0), ([-2, -3], 0, 3),
                      ([2, -3], 1, 2), ([0, 2], 2, 1)]
        for deltas, left_support, right_support in infeasible:
            with self.subTest(deltas=deltas, left=left_support, right=right_support):
                self.assertIsNone(parallel_multiplicities(deltas, left_support, right_support))

    def test_positive_support_multiplicities(self) -> None:
        left, right = parallel_multiplicities([2, 3], 1, 2)
        self.assertEqual(left, [3, 0])
        self.assertEqual(right, [0, 2])
        self.assertIsNone(parallel_multiplicities([2, 3], 1, 0))

    def test_input_validation(self) -> None:
        bad_inputs = [None, {}, {"signature": {}, "models": []},
                      {"signature": {"f": [True, 1]}, "models": [{"f": True}]},
                      {"signature": {"f": [1, -1]}, "models": [{"f": True}]},
                      {"signature": {"f": [1, 1]}, "models": [{"f": 1}]},
                      {"signature": {"f": [1, 1]}, "models": [{}]}]
        for data in bad_inputs:
            with self.subTest(data=data), self.assertRaises(ValueError):
                solve_instance(data)

    def test_cli_stdin_and_dash_alias(self) -> None:
        from pathlib import Path
        import subprocess
        data = {"signature": {"f": [1, 1], "g": [1, 1]},
                "models": [{"f": True, "g": False}, {"f": False, "g": True}]}
        script = str(Path(__file__).resolve())
        for extra_args in (["-"], []):
            with self.subTest(args=extra_args):
                run = subprocess.run(
                    [sys.executable, script, *extra_args],
                    input=json.dumps(data), text=True, capture_output=True, check=False,
                )
                self.assertEqual(run.returncode, 0, run.stderr)
                self.check_certificate(data, json.loads(run.stdout))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="input JSON file; use '-' or omit to read standard input")
    parser.add_argument("--self-test", action="store_true", help="run the built-in verification suite")
    arguments = parser.parse_args(argv)
    if arguments.self_test:
        if arguments.input:
            parser.error("do not combine an input file with --self-test")
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SingletonSolverTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    try:
        if arguments.input and arguments.input != "-":
            with open(arguments.input, encoding="utf-8") as stream:
                data = json.load(stream)
        else:
            data = json.load(sys.stdin)
        result = solve_instance(data)
    except (OSError, ValueError) as error:
        parser.exit(2, f"error: {error}\n")
    json.dump(result, sys.stdout, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
