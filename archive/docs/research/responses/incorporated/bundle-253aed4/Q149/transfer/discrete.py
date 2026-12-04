#!/usr/bin/env python3
"""Compile native finite renaming problems to integer affine equations.

The input supplies tokens, relations/scores, and a finite witness formula.
It supplies no automorphisms, case partition, affine chart, or obstruction.
This frontend derives those finite data but does not decide the integer
compatibility problem.  That decision is made by the shared affine solver.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path


class SourceError(ValueError):
    pass


class UnsupportedAffineAction(ValueError):
    pass


def signature(source):
    return hashlib.sha256(json.dumps(source, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def rational(value):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise SourceError("Scores must be integers or rational strings")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise SourceError("Invalid rational score") from exc


def token_term(term, env, token_ids):
    if isinstance(term, str) and term in env:
        return env[term]
    if isinstance(term, dict) and set(term) == {"token"}:
        if term["token"] not in token_ids:
            raise SourceError("Unknown literal token")
        return token_ids[term["token"]]
    raise SourceError("A token term must be an assigned variable or {token: name}")


def eval_formula(formula, env, model):
    if isinstance(formula, bool):
        return formula
    if not isinstance(formula, dict) or len(formula) != 1:
        raise SourceError("A formula is a boolean or a one-key operation record")
    op, args = next(iter(formula.items()))
    if op in ("and", "or"):
        if not isinstance(args, list):
            raise SourceError("and/or require a list")
        values = [eval_formula(x, env, model) for x in args]
        return all(values) if op == "and" else any(values)
    if op == "not":
        return not eval_formula(args, env, model)
    if op in ("eq", "ne"):
        if not isinstance(args, list) or len(args) != 2:
            raise SourceError("eq/ne require two token terms")
        a, b = [token_term(x, env, model["token_ids"]) for x in args]
        return a == b if op == "eq" else a != b
    if op == "rel":
        if not isinstance(args, list) or not args or args[0] not in model["relations"]:
            raise SourceError("rel requires a known relation name followed by terms")
        arity, relation = model["relations"][args[0]]
        if len(args) != arity + 1:
            raise SourceError("Wrong relation arity in witness formula")
        return tuple(token_term(x, env, model["token_ids"]) for x in args[1:]) in relation
    if op in ("score_lt", "score_le", "score_eq"):
        if not isinstance(args, list) or len(args) != 3 or args[0] not in model["scores"]:
            raise SourceError("Score comparison requires attribute and two token terms")
        values = model["scores"][args[0]]
        a, b = [values[token_term(x, env, model["token_ids"])] for x in args[1:]]
        return a < b if op == "score_lt" else a <= b if op == "score_le" else a == b
    if op in ("exists", "forall"):
        if not isinstance(args, dict) or set(args) != {"variable", "formula"}:
            raise SourceError("A quantifier needs variable and formula")
        variable = args["variable"]
        if not isinstance(variable, str) or variable in env:
            raise SourceError("A quantified variable must be fresh")
        values = [eval_formula(args["formula"], dict(env, **{variable: i}), model)
                  for i in range(len(model["tokens"]))]
        return any(values) if op == "exists" else all(values)
    raise SourceError(f"Unknown finite-formula operation {op}")


def literal_tokens(value):
    if isinstance(value, dict):
        if set(value) == {"token"}:
            return [value["token"]]
        return [x for key in sorted(value) for x in literal_tokens(value[key])]
    if isinstance(value, list):
        return [x for part in value for x in literal_tokens(part)]
    return []


def parse_source(source):
    tokens = source.get("tokens")
    if not isinstance(tokens, list) or not tokens or any(not isinstance(x, str) for x in tokens) \
            or len(set(tokens)) != len(tokens):
        raise SourceError("tokens must be a nonempty list of distinct strings")
    token_ids = {name: i for i, name in enumerate(tokens)}
    relations = {}
    for name, record in source.get("relations", {}).items():
        if not isinstance(name, str) or not isinstance(record, dict):
            raise SourceError("Relations must be named records")
        arity = record.get("arity")
        if type(arity) is not int or arity < 0:
            raise SourceError("Relation arity must be a nonnegative integer")
        tuples = set()
        for row in record.get("tuples", []):
            if not isinstance(row, list) or len(row) != arity or any(t not in token_ids for t in row):
                raise SourceError("Invalid native relation tuple")
            tuples.add(tuple(token_ids[t] for t in row))
        relations[name] = (arity, frozenset(tuples))
    scores = {}
    for name, values in source.get("scores", {}).items():
        if not isinstance(values, dict) or set(values) != set(tokens):
            raise SourceError("Every score attribute must give exactly one value per token")
        scores[name] = tuple(rational(values[t]) for t in tokens)
    witness = source.get("witness", {"variables": ["mark"], "formula": True})
    variables = witness.get("variables")
    if not isinstance(variables, list) or not variables or any(not isinstance(x, str) for x in variables) \
            or len(set(variables)) != len(variables):
        raise SourceError("Witness variables must be distinct names")
    stages = witness.get("stages")
    if stages is not None and (not isinstance(stages, list) or len(stages) != len(variables)):
        raise SourceError("There must be one witness stage per variable")
    formula = witness.get("formula", True)
    constants = literal_tokens(witness)
    if any(x not in token_ids for x in constants):
        raise SourceError("Unknown token constant in witness formula")
    mode = source.get("compatibility", {}).get("mode", "all_renamings")
    if mode not in ("all_renamings", "identity_frame"):
        raise SourceError("Compatibility mode must be all_renamings or identity_frame")
    model = {"tokens": tokens, "token_ids": token_ids, "relations": relations,
             "scores": scores, "variables": variables, "constants": [token_ids[x] for x in constants],
             "mode": mode}
    prefixes = [()]
    for level, variable in enumerate(variables):
        next_prefixes = []
        for prefix in prefixes:
            for value in range(len(tokens)):
                candidate = prefix + (value,)
                env = dict(zip(variables[:level+1], candidate))
                if stages is None or eval_formula(stages[level], env, model):
                    next_prefixes.append(candidate)
        prefixes = next_prefixes
    legal = [w for w in prefixes if eval_formula(formula, dict(zip(variables, w)), model)]
    if not legal:
        raise SourceError("The source has no pointwise legal complete witness tuple")
    model["legal"] = legal
    return model


def profiles(model):
    unary = [(name, tuples) for name, (arity, tuples) in sorted(model["relations"].items()) if arity == 1]
    return [tuple(model["scores"][name][i] for name in sorted(model["scores"]))
            + tuple(int((i,) in tuples) for name, tuples in unary)
            + tuple(int(i == c) for c in model["constants"])
            for i in range(len(model["tokens"]))]


def profile_groups(model):
    pp = profiles(model)
    return [tuple(i for i, p in enumerate(pp) if p == key) for key in sorted(set(pp))]


def candidate_orders(model):
    """Canonical-index to native-index orders; invariant profiles are sorted."""
    groups = profile_groups(model)
    for choices in itertools.product(*(itertools.permutations(group) for group in groups)):
        yield tuple(x for group in choices for x in group)


def inverse(permutation):
    result = [0] * len(permutation)
    for i, j in enumerate(permutation):
        result[j] = i
    return tuple(result)


def canonical_key(model, order):
    relabel = inverse(order)
    return (tuple(tuple(model["scores"][name][i] for i in order) for name in sorted(model["scores"])),
            tuple(relabel[i] for i in model["constants"]),
            tuple((name, arity, tuple(sorted(tuple(relabel[i] for i in row) for row in relation)))
                  for name, (arity, relation) in sorted(model["relations"].items())))


def canonicalize(model):
    best_order = None
    best_key = None
    checked = 0
    for order in candidate_orders(model):
        checked += 1
        key = canonical_key(model, order)
        if best_key is None or key < best_key:
            best_key, best_order = key, order
    relabel = inverse(best_order)
    native = {
        "relations": {name: {"arity": arity, "tuples": [list(row) for row in sorted(
            tuple(relabel[i] for i in row) for row in relation)]}
            for name, (arity, relation) in sorted(model["relations"].items())},
        "scores": {name: [str(values[i]) for i in best_order]
                   for name, values in sorted(model["scores"].items())},
        "constants": [relabel[i] for i in model["constants"]],
        "token_count": len(best_order),
    }
    return best_order, relabel, native, checked


def automorphisms(model):
    n = len(model["tokens"])
    if model["mode"] == "identity_frame":
        return [tuple(range(n))], 1
    groups = profile_groups(model)
    autos = []
    checked = 0
    nonunary = [relation for arity, relation in model["relations"].values() if arity != 1]
    for choices in itertools.product(*(itertools.permutations(group) for group in groups)):
        checked += 1
        permutation = list(range(n))
        for original, images in zip(groups, choices):
            for i, j in zip(original, images):
                permutation[i] = j
        if all(all(tuple(permutation[i] for i in row) in relation for row in relation)
               for relation in nonunary):
            autos.append(tuple(permutation))
    return sorted(autos), checked


def compose(first, second):
    return tuple(first[second[i]] for i in range(len(first)))


def generated_group(generators, n):
    identity = tuple(range(n))
    found = {identity}
    queue = [identity]
    for current in queue:
        for generator in generators:
            candidate = compose(generator, current)
            if candidate not in found:
                found.add(candidate)
                queue.append(candidate)
    return found


def generators_for(autos, n):
    selected = []
    subgroup = {tuple(range(n))}
    for permutation in autos:
        if permutation not in subgroup:
            selected.append(permutation)
            subgroup = generated_group(selected, n)
    if subgroup != set(autos):
        raise AssertionError("Automorphism closure mismatch")
    return selected


def prime_power(number):
    if number == 1:
        return 2, 0
    prime = next((d for d in range(2, number+1) if number % d == 0), None)
    exponent = 0
    residue = number
    while residue % prime == 0:
        residue //= prime
        exponent += 1
    if residue != 1:
        raise UnsupportedAffineAction("Witness count is not a prime power")
    return prime, exponent


def affine_action(action, chart, prime, dimension):
    by_coordinate = {point: i for i, point in enumerate(chart)}
    zero = (0,) * dimension
    translation = chart[action[by_coordinate[zero]]]
    columns = []
    for j in range(dimension):
        basis = tuple(int(i == j) for i in range(dimension))
        image = chart[action[by_coordinate[basis]]]
        columns.append(tuple((image[i]-translation[i]) % prime for i in range(dimension)))
    matrix = [[columns[j][i] for j in range(dimension)] for i in range(dimension)]
    for i, point in enumerate(chart):
        predicted = tuple((translation[r] + sum(matrix[r][j]*point[j] for j in range(dimension))) % prime
                          for r in range(dimension))
        if predicted != chart[action[i]]:
            return None
    return matrix, list(translation)


def derive_chart(actions, generator_indices, witness_count):
    prime, dimension = prime_power(witness_count)
    points = list(itertools.product(range(prime), repeat=dimension))
    checked = 0
    # Translating a valid affine chart makes the first witness the zero point,
    # so this normalization does not remove any recognizable action.
    for tail in itertools.permutations(points[1:]):
        checked += 1
        chart = (points[0],) + tail
        if all(affine_action(actions[i], chart, prime, dimension) is not None for i in generator_indices):
            derived = [affine_action(action, chart, prime, dimension) for action in actions]
            if any(x is None for x in derived):
                raise AssertionError("Affine generators did not give affine composites")
            return prime, dimension, chart, derived, checked
    raise UnsupportedAffineAction("No affine chart over the witness-count prime field exists")


def compile_source(source):
    model = parse_source(source)
    order, relabel, canonical_native, canonical_tests = canonicalize(model)
    original_autos, permutation_tests = automorphisms(model)
    autos = sorted(tuple(relabel[permutation[order[i]]] for i in range(len(order)))
                   for permutation in original_autos)
    witnesses = sorted(tuple(relabel[i] for i in witness) for witness in model["legal"])
    witness_ids = {w: i for i, w in enumerate(witnesses)}
    actions = []
    for permutation in autos:
        mapped = [tuple(permutation[i] for i in witness) for witness in witnesses]
        if any(w not in witness_ids for w in mapped):
            raise SourceError("A required renaming does not preserve complete legal witness tuples")
        actions.append([witness_ids[w] for w in mapped])
    gens = generators_for(autos, len(order))
    generator_indices = [autos.index(g) for g in gens]
    prime, dimension, chart, affine_actions, chart_tests = derive_chart(actions, generator_indices, len(witnesses))
    row_coefficients = []
    rhs = []
    row_provenance = []
    blocks = []
    identity = tuple(range(len(order)))
    for ai, (permutation, (linear, translation)) in enumerate(zip(autos, affine_actions)):
        if permutation == identity:
            continue
        rows = []
        for i in range(dimension):
            coefficients = [linear[i][j]-int(i == j) for j in range(dimension)]
            target = -translation[i]
            if not any(coefficients) and target == 0:
                continue
            rows.append(len(rhs))
            row_coefficients.append(coefficients)
            rhs.append(target)
            row_provenance.append({"comparison": ai, "coordinate": i,
                                   "meaning": "L*y+t=y modulo p"})
        blocks.append({"id": f"renaming-{ai}", "comparison": ai, "rows": rows,
                       "canonical_token_images": list(permutation)})
    matrix = [row + [-prime if i == j else 0 for j in range(len(rhs))]
              for i, row in enumerate(row_coefficients)]
    comparisons = [{"token_images": list(permutation), "witness_images": action,
                    "linear": linear, "translation": translation}
                   for permutation, action, (linear, translation) in zip(autos, actions, affine_actions)]
    return {
        "format": "q149-native-renaming-1", "source_sha256": signature(source),
        "matrix": matrix, "rhs": rhs, "nvars": dimension+len(rhs),
        "primary_variables": dimension, "modulus": prime,
        "canonical_native": canonical_native,
        "canonical_to_native": list(order), "native_to_canonical": list(relabel),
        "witness_variables": model["variables"],
        "witnesses": [list(w) for w in witnesses],
        "coordinate_chart": [list(point) for point in chart],
        "comparisons": comparisons, "generator_comparisons": generator_indices,
        "row_blocks": blocks, "row_provenance": row_provenance,
        "costs": {"native_tokens": len(order), "legal_complete_tuples": len(witnesses),
                  "canonical_labelings_examined": canonical_tests,
                  "renaming_candidates_examined": permutation_tests,
                  "automorphisms": len(autos), "affine_charts_examined": chart_tests,
                  "integer_rows": len(rhs), "integer_columns": dimension+len(rhs)},
        "compatibility_mode": model["mode"],
    }


def native_tuple(source, compiled, canonical_tuple):
    order = compiled["canonical_to_native"]
    return [source["tokens"][order[i]] for i in canonical_tuple]


def decode_solution(source, compiled, solution):
    if len(solution) != compiled["nvars"] or any(type(x) is not int for x in solution):
        raise ValueError("An integer solution must have the compiled length")
    prime, dimension = compiled["modulus"], compiled["primary_variables"]
    coordinates = [solution[i] % prime for i in range(dimension)]
    try:
        index = compiled["coordinate_chart"].index(coordinates)
    except ValueError as exc:
        raise AssertionError("The derived affine chart is not a bijection") from exc
    return {"coordinate": coordinates, "canonical_witness_index": index,
            "tuple": native_tuple(source, compiled, compiled["witnesses"][index]),
            "assignment": dict(zip(compiled["witness_variables"],
                                   native_tuple(source, compiled, compiled["witnesses"][index])))}


def native_comparison(source, compiled, index):
    comparison = compiled["comparisons"][index]
    order = compiled["canonical_to_native"]
    tokens = source["tokens"]
    return {tokens[order[i]]: tokens[order[j]] for i, j in enumerate(comparison["token_images"])}


def decode_solution_family(source, compiled, certificate):
    """Project the shared solver's entire integer solution lattice modulo p.

    This also works for a successful row-deletion certificate, since deleting
    rows retains the original variable list.  It does not run a fixed-point
    search: all choices are derived from the shared integer kernel basis.
    """
    if certificate.get("verdict") != "YES":
        raise ValueError("Only a successful integer certificate has a solution family")
    start = certificate["solution"]
    generators = certificate["kernel_generators"]
    n, k, p = compiled["nvars"], compiled["primary_variables"], compiled["modulus"]
    if len(start) != n or any(type(x) is not int for x in start) \
            or any(len(g) != n or any(type(x) is not int for x in g) for g in generators):
        raise ValueError("Invalid solution-lattice dimensions")
    coordinate = lambda z: tuple(z[i] % p for i in range(k))
    useful = [g for g in generators if any(g[i] % p for i in range(k))]
    found = {coordinate(start): list(start)}
    queue = [list(start)]
    for current in queue:
        for generator in useful:
            candidate = [a+b for a, b in zip(current, generator)]
            key = coordinate(candidate)
            if key not in found:
                found[key] = candidate
                queue.append(candidate)
    keys = sorted(found)
    decoded = [decode_solution(source, compiled, found[key]) for key in keys]
    return {"coordinates": [list(key) for key in keys],
            "tuples": [answer["tuple"] for answer in decoded],
            "meaning": "All native complete witnesses allowed by this checked integer system; the collection is an unordered set"}


def minimum_invariant_plural_sets(source, compiled):
    """All smallest nonempty invariant subsets, derived as minimum-size orbits."""
    unseen = set(range(len(compiled["witnesses"])))
    orbits = []
    while unseen:
        initial = min(unseen)
        orbit = sorted({c["witness_images"][initial] for c in compiled["comparisons"]})
        if not set(orbit) <= unseen:
            raise AssertionError("Automorphism orbits failed to partition witnesses")
        unseen.difference_update(orbit)
        orbits.append(orbit)
    minimum = min(map(len, orbits))
    return {"minimum_cardinality": minimum,
            "all_orbits": [{"indices": orbit,
                            "tuples": [native_tuple(source, compiled, compiled["witnesses"][i]) for i in orbit]}
                           for orbit in orbits],
            "minimal_plural_rules": [[native_tuple(source, compiled, compiled["witnesses"][i]) for i in orbit]
                                     for orbit in orbits if len(orbit) == minimum],
            "collection_semantics": "Collections of witness tuples are unordered sets; positions within each tuple retain the declared stage order",
            "promise": "Return a nonempty invariant set of legal complete tuples; singleton output is relaxed"}


def check_compilation(source, compiled):
    rebuilt = compile_source(source)
    if rebuilt != compiled:
        raise ValueError("The compilation does not match the native source")
    return {"verified": True, "comparisons": len(compiled["comparisons"]),
            "rows": len(compiled["rhs"])}


def check_decision(source, compiled, certificate):
    from affine import check_integer
    check_compilation(source, compiled)
    check_integer(compiled["matrix"], compiled["rhs"], certificate, nvars=compiled["nvars"])
    result = {"verified": True, "verdict": certificate["verdict"]}
    if certificate["verdict"] == "YES":
        decoded = decode_solution(source, compiled, certificate["solution"])
        index = decoded["canonical_witness_index"]
        if any(c["witness_images"][index] != index for c in compiled["comparisons"]):
            raise ValueError("The decoded tuple fails a native renaming comparison")
        result["native_witness"] = decoded
        result["all_native_witnesses"] = decode_solution_family(source, compiled, certificate)
    else:
        result["plural_alternative"] = minimum_invariant_plural_sets(source, compiled)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("compile")
    p.add_argument("source")
    p.add_argument("output")
    p = sub.add_parser("solve")
    p.add_argument("source")
    p.add_argument("output")
    p = sub.add_parser("check")
    p.add_argument("source")
    p.add_argument("certificate")
    args = parser.parse_args()
    source = json.loads(Path(args.source).read_text())
    if args.command == "compile":
        result = compile_source(source)
        Path(args.output).write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps(result["costs"], sort_keys=True))
    elif args.command == "solve":
        from affine import solve_integer
        compiled = compile_source(source)
        linear = solve_integer(compiled["matrix"], compiled["rhs"], nvars=compiled["nvars"])
        checked = check_decision(source, compiled, linear)
        result = {"compiled": compiled, "linear_certificate": linear, "checked": checked}
        Path(args.output).write_text(json.dumps(result, indent=2)+"\n")
        print(json.dumps(checked, sort_keys=True))
    else:
        result = json.loads(Path(args.certificate).read_text())
        print(json.dumps(check_decision(source, result["compiled"], result["linear_certificate"]), sort_keys=True))


if __name__ == "__main__":
    main()
