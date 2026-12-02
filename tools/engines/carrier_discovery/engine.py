#!/usr/bin/env python3
"""Exact residual-coordinate synthesis for the fixed Q97 Boolean profiles.

The source is a finite semantic model.  Its tables are used only to discover
quotients; delivered native programs are constants, literals, lattice terms,
or parity words.  Exhaustion is over all nonconstant Boolean observations.
No search budget is interpreted as an impossibility proof.
"""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys


# The schema has arbitrary exact integers, including unused variable counts.
# Python's optional decimal conversion guard is not a mathematical size bound.
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


PROFILES = ("affine", "euclidean", "order", "wiring")
COSTS = {
    "affine": (1, 0, 0),
    "euclidean": (0, 1, 0),
    "order": (1, 0, 0),
    "wiring": (0, 0, 4),
}


class InputError(ValueError):
    """A source or a serialization violates the declared schema."""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError("duplicate JSON key: " + repr(key))
        result[key] = value
    return result


def _reject_number(token):
    raise InputError("noninteger JSON numeric token: " + token)


def load_source(path):
    with Path(path).open("r", encoding="utf-8") as stream:
        return json.load(
            stream,
            object_pairs_hook=_unique_object,
            parse_float=_reject_number,
            parse_constant=_reject_number,
        )


def _fields(value, required, location):
    if type(value) is not dict:
        raise InputError(location + " must be an object")
    expected = set(required)
    found = set(value)
    if found != expected:
        missing = sorted(expected - found)
        unknown = sorted(found - expected)
        raise InputError(location + " has missing fields " + repr(missing) + " and unknown fields " + repr(unknown))


def _list(value, location):
    if type(value) is not list:
        raise InputError(location + " must be an array")


def _string(value, location):
    if type(value) is not str:
        raise InputError(location + " must be a string")
    try:
        value.encode("utf-8")
    except UnicodeError as error:
        raise InputError(location + " must be valid Unicode") from error


def _integer(value, location, minimum=0, maximum=None):
    if type(value) is not int or value < minimum:
        raise InputError(location + " must be an integer at least " + str(minimum))
    if maximum is not None and value > maximum:
        raise InputError(location + " is outside the source index range")


def _table_length_matches(size, arity, length):
    # Stop as soon as the required table is longer than the supplied table.
    # This avoids evaluating size**arity for a malformed enormous arity.
    expected = 1
    for unused in range(arity):
        expected *= size
        if expected > length:
            return False
    return expected == length


def _validate_term(term, variables, operations, size, location):
    if type(term) is not dict:
        raise InputError(location + " must be a term object")
    keys = set(term)
    if keys == {"var"}:
        _integer(term["var"], location + ".var", maximum=variables - 1)
        return {term["var"]}
    if keys == {"element"}:
        _integer(term["element"], location + ".element", maximum=size - 1)
        return set()
    if keys != {"op", "args"}:
        raise InputError(location + " must have exactly var, element, or op and args")
    _string(term["op"], location + ".op")
    if term["op"] not in operations:
        raise InputError(location + " refers to an undefined operation")
    _list(term["args"], location + ".args")
    if len(term["args"]) != operations[term["op"]]["arity"]:
        raise InputError(location + " has the wrong number of arguments")
    used = set()
    for index, argument in enumerate(term["args"]):
        used.update(_validate_term(argument, variables, operations, size, location + ".args[" + str(index) + "]"))
    return used


def validate_source(source):
    _fields(source, ("schema", "elements", "operations", "relations", "equations"), "source")
    if source["schema"] != "q97.spec/1" or type(source["schema"]) is not str:
        raise InputError("source.schema must equal q97.spec/1")
    for key in ("elements", "operations", "relations", "equations"):
        _list(source[key], "source." + key)
    if len(source["elements"]) < 2:
        raise InputError("source.elements must list at least two distinct labels")
    for index, label in enumerate(source["elements"]):
        _string(label, "source.elements[" + str(index) + "]")
    if len(set(source["elements"])) != len(source["elements"]):
        raise InputError("source.elements labels must be distinct")
    size = len(source["elements"])
    operations = {}
    for index, operation in enumerate(source["operations"]):
        location = "source.operations[" + str(index) + "]"
        _fields(operation, ("symbol", "arity", "table"), location)
        _string(operation["symbol"], location + ".symbol")
        if operation["symbol"] in operations:
            raise InputError("operation symbols must be distinct")
        _integer(operation["arity"], location + ".arity")
        _list(operation["table"], location + ".table")
        if not _table_length_matches(size, operation["arity"], len(operation["table"])):
            raise InputError(location + ".table has the wrong length")
        for entry in operation["table"]:
            _integer(entry, location + ".table entry", maximum=size - 1)
        operations[operation["symbol"]] = operation
    relation_symbols = set()
    for index, relation in enumerate(source["relations"]):
        location = "source.relations[" + str(index) + "]"
        _fields(relation, ("symbol", "arity", "tuples"), location)
        _string(relation["symbol"], location + ".symbol")
        if relation["symbol"] in relation_symbols:
            raise InputError("relation symbols must be distinct")
        relation_symbols.add(relation["symbol"])
        _integer(relation["arity"], location + ".arity", minimum=1)
        _list(relation["tuples"], location + ".tuples")
        previous = None
        for entry in relation["tuples"]:
            _list(entry, location + ".tuples entry")
            if len(entry) != relation["arity"]:
                raise InputError(location + " has a tuple of the wrong arity")
            for value in entry:
                _integer(value, location + ".tuples entry index", maximum=size - 1)
            if previous is not None and previous >= entry:
                raise InputError(location + ".tuples must be distinct and lexicographically sorted")
            previous = entry
    equation_ids = set()
    used_variables = []
    for index, equation in enumerate(source["equations"]):
        location = "source.equations[" + str(index) + "]"
        _fields(equation, ("id", "variables", "left", "right"), location)
        _string(equation["id"], location + ".id")
        if equation["id"] in equation_ids:
            raise InputError("equation IDs must be distinct")
        equation_ids.add(equation["id"])
        _integer(equation["variables"], location + ".variables")
        left_used = _validate_term(equation["left"], equation["variables"], operations, size, location + ".left")
        right_used = _validate_term(equation["right"], equation["variables"], operations, size, location + ".right")
        used_variables.append(sorted(left_used | right_used))
    return operations, used_variables


def source_apply(operation, arguments, size):
    index = 0
    for value in arguments:
        index = index * size + value
    return operation["table"][index]


def _source_term(term, assignment, operations, size):
    if "var" in term:
        return assignment[term["var"]]
    if "element" in term:
        return term["element"]
    arguments = (_source_term(child, assignment, operations, size) for child in term["args"])
    return source_apply(operations[term["op"]], arguments, size)


def validate_equations(source, operations, used_variables):
    size = len(source["elements"])
    for equation, used in zip(source["equations"], used_variables):
        # Assignments to variables absent from both terms cannot affect equality.
        for values in itertools.product(range(size), repeat=len(used)):
            assignment = dict(zip(used, values))
            left = _source_term(equation["left"], assignment, operations, size)
            right = _source_term(equation["right"], assignment, operations, size)
            if left != right:
                raise InputError("equation " + repr(equation["id"]) + " is false on source assignment " + repr(assignment))


def _law_result(witness):
    return {"holds": witness is None, "witness": witness}


def _first_failure(size, arity, predicate):
    for values in itertools.product(range(size), repeat=arity):
        if not predicate(values):
            return list(values)
    return None


def structural_invariants(source):
    size = len(source["elements"])
    operation_results = {}
    for operation in source["operations"]:
        arity = operation["arity"]

        def apply(arguments, current=operation):
            return source_apply(current, arguments, size)

        idempotent = None
        for value in range(size):
            if apply((value,) * arity) != value:
                idempotent = [value]
                break
        result = {"idempotent": _law_result(idempotent)}
        if arity == 2:
            result["commutative"] = _law_result(_first_failure(
                size, 2, lambda t: apply(t) == apply((t[1], t[0]))))
            result["associative"] = _law_result(_first_failure(
                size, 3, lambda t: apply((apply((t[0], t[1])), t[2])) == apply((t[0], apply((t[1], t[2]))))))
            result["medial"] = _law_result(_first_failure(
                size, 4, lambda t: apply((apply((t[0], t[1])), apply((t[2], t[3])))) == apply((apply((t[0], t[2])), apply((t[1], t[3]))))))
            result["left_involutive"] = _law_result(_first_failure(
                size, 2, lambda t: apply((t[0], apply(t))) == t[1]))
            latin = None
            for side in range(2):
                for row in range(size):
                    for first in range(size):
                        for second in range(first + 1, size):
                            if side == 0:
                                equal = apply((row, first)) == apply((row, second))
                            else:
                                equal = apply((first, row)) == apply((second, row))
                            if equal:
                                latin = [side, row, first, second]
                                break
                        if latin is not None:
                            break
                    if latin is not None:
                        break
                if latin is not None:
                    break
            result["latin"] = _law_result(latin)
        operation_results[operation["symbol"]] = result
    entropic_pairs = []
    for first_index, first in enumerate(source["operations"]):
        for second in source["operations"][first_index:]:
            rows = first["arity"]
            columns = second["arity"]

            def interchange(matrix):
                row_values = (
                    source_apply(second, matrix[row * columns:(row + 1) * columns], size)
                    for row in range(rows)
                )
                column_values = (
                    source_apply(first, (matrix[row * columns + column] for row in range(rows)), size)
                    for column in range(columns)
                )
                return source_apply(first, row_values, size) == source_apply(second, column_values, size)

            witness = _first_failure(size, rows * columns, interchange)
            entry = {"first": first["symbol"], "second": second["symbol"]}
            entry.update(_law_result(witness))
            entropic_pairs.append(entry)
    return {"operations": operation_results, "entropic_pairs": entropic_pairs}


def obligations_for(source):
    size = len(source["elements"])
    obligations = [
        {"kind": "pair", "a": first, "b": second}
        for first in range(size) for second in range(first + 1, size)
    ]
    for relation in source["relations"]:
        positives = {tuple(entry) for entry in relation["tuples"]}
        for entry in itertools.product(range(size), repeat=relation["arity"]):
            if entry not in positives:
                obligations.append({"kind": "nonrelation", "symbol": relation["symbol"], "tuple": list(entry)})
    obligations.sort(key=canonical)
    return obligations


def induced_operation(operation, observation, size):
    arity = operation["arity"]
    truth = [None] * (1 << arity)
    for arguments, result in zip(itertools.product(range(size), repeat=arity), operation["table"]):
        index = 0
        for value in arguments:
            index = index * 2 + observation[value]
        bit = observation[result]
        if truth[index] is not None and truth[index] != bit:
            return None
        truth[index] = bit
    # Surjectivity of the observation supplies a lift of every Boolean tuple.
    if any(value is None for value in truth):
        raise RuntimeError("a surjective observation did not lift every Boolean tuple")
    return truth


def _literal_program(arity, truth):
    if all(value == truth[0] for value in truth):
        return {"kind": "constant", "value": truth[0]}
    for variable in range(arity):
        shift = arity - variable - 1
        for flip in (0, 1):
            if all(value == (((index >> shift) & 1) ^ flip) for index, value in enumerate(truth)):
                return {"kind": "literal", "index": variable, "flip": flip}
    return None


def _lattice_program(arity, truth):
    for index, value in enumerate(truth):
        for shift in range(arity):
            bit = 1 << shift
            if not index & bit and value > truth[index | bit]:
                return None
    antichain = []
    for index, value in enumerate(truth):
        if value != 1:
            continue
        if any(truth[index ^ (1 << shift)] == 1 for shift in range(arity) if index & (1 << shift)):
            continue
        antichain.append([variable for variable in range(arity) if index & (1 << (arity - variable - 1))])
    antichain.sort()
    return {"kind": "lattice", "antichain": antichain}


def _parity_program(arity, truth):
    constant = truth[0]
    variables = [variable for variable in range(arity) if truth[1 << (arity - variable - 1)] != constant]
    for index, value in enumerate(truth):
        expected = constant
        for variable in variables:
            expected ^= (index >> (arity - variable - 1)) & 1
        if expected != value:
            return None
    return {"kind": "parity", "constant": constant, "variables": variables}


def native_programs(arity, truth):
    literal = _literal_program(arity, truth)
    return {
        "affine": literal,
        "euclidean": literal,
        "order": _lattice_program(arity, truth),
        "wiring": _parity_program(arity, truth),
    }


def admitted_atoms(profile, arity):
    atoms = [{"kind": "false"}]
    if profile in ("affine", "order", "euclidean"):
        for variable in range(arity):
            for value in (0, 1):
                atoms.append({"kind": "pin", "i": variable, "value": value})
    if profile in ("affine", "order"):
        for first in range(arity):
            for second in range(arity):
                if first != second:
                    atoms.append({"kind": "le", "i": first, "j": second})
    elif profile == "euclidean":
        for first in range(arity):
            for second in range(first + 1, arity):
                for kind in ("eq", "ne"):
                    atoms.append({"kind": kind, "i": first, "j": second})
    elif profile == "wiring":
        for mask in range(1, 1 << arity):
            variables = [variable for variable in range(arity) if mask & (1 << variable)]
            for value in (0, 1):
                atoms.append({"kind": "parity_eq", "variables": variables, "value": value})
    else:
        raise RuntimeError("unknown native profile")
    atoms.sort(key=canonical)
    return atoms


def atom_holds(atom, values):
    kind = atom["kind"]
    if kind == "false":
        return False
    if kind == "pin":
        return values[atom["i"]] == atom["value"]
    if kind == "le":
        return values[atom["i"]] <= values[atom["j"]]
    if kind == "eq":
        return values[atom["i"]] == values[atom["j"]]
    if kind == "ne":
        return values[atom["i"]] != values[atom["j"]]
    if kind == "parity_eq":
        parity = 0
        for variable in atom["variables"]:
            parity ^= values[variable]
        return parity == atom["value"]
    raise RuntimeError("unknown native atom")


def enumerate_observations(source, obligations):
    size = len(source["elements"])
    law_ids = [equation["id"] for equation in source["equations"]]
    observations = []
    program_cache = {}
    atom_cache = {}
    for observation in itertools.product((0, 1), repeat=size):
        if 0 not in observation or 1 not in observation:
            continue
        programs = {profile: {} for profile in PROFILES}
        for operation in source["operations"]:
            truth = induced_operation(operation, observation, size)
            if truth is None:
                programs.clear()
                break
            cache_key = (operation["arity"], tuple(truth))
            if cache_key not in program_cache:
                program_cache[cache_key] = native_programs(operation["arity"], truth)
            options = program_cache[cache_key]
            for profile in list(programs):
                if options[profile] is None:
                    del programs[profile]
                else:
                    programs[profile][operation["symbol"]] = options[profile]
            if not programs:
                break
        for profile in PROFILES:
            if profile not in programs:
                continue
            relations = {}
            for relation in source["relations"]:
                key = (profile, relation["arity"])
                if key not in atom_cache:
                    atom_cache[key] = admitted_atoms(profile, relation["arity"])
                positives = {tuple(observation[value] for value in entry) for entry in relation["tuples"]}
                relations[relation["symbol"]] = [
                    atom for atom in atom_cache[key]
                    if all(atom_holds(atom, entry) for entry in positives)
                ]
            covers = []
            for index, obligation in enumerate(obligations):
                if obligation["kind"] == "pair":
                    covered = observation[obligation["a"]] != observation[obligation["b"]]
                else:
                    values = tuple(observation[value] for value in obligation["tuple"])
                    covered = not all(atom_holds(atom, values) for atom in relations[obligation["symbol"]])
                if covered:
                    covers.append(index)
            observations.append({
                "id": profile + ":" + "".join(str(bit) for bit in observation),
                "profile": profile,
                "map": list(observation),
                "operations": programs[profile],
                "relations": relations,
                "covers": covers,
                "cost": list(COSTS[profile]),
                # Surjective quotient maps transfer every validated equation to
                # Boolean valuations.  Endpoint completeness then transfers it
                # to the full literal/lattice raw domain (PROOFS.md).
                "absorption": list(law_ids),
            })
    observations.sort(key=lambda entry: entry["id"])
    return observations


def _coverage_mask(indices):
    result = 0
    for index in indices:
        result |= 1 << index
    return result


def coverage_result(observations, obligation_count):
    covered = 0
    for observation in observations:
        covered |= _coverage_mask(observation["covers"])
    uncovered = [index for index in range(obligation_count) if not (covered & (1 << index))]
    return {
        "status": "impossible" if uncovered else "realizable",
        "observation_ids": [observation["id"] for observation in observations],
        "uncovered": uncovered,
    }


def _strictly_dominates(first, second):
    return first != second and all(a <= b for a, b in zip(first, second))


def _insert_state(frontier, cost, identifiers):
    existing = frontier.get(cost)
    if existing is not None:
        if identifiers < existing:
            frontier[cost] = identifiers
        return
    if any(_strictly_dominates(previous, cost) for previous in frontier):
        return
    for previous in list(frontier):
        if _strictly_dominates(cost, previous):
            del frontier[previous]
    frontier[cost] = identifiers


def pareto_frontier(observations, obligation_count, law_ids):
    full = (1 << obligation_count) - 1
    union = 0
    for observation in observations:
        union |= _coverage_mask(observation["covers"])
    if union != full:
        return []
    # Equal coverage and cost need only the first ID: an optimum never uses
    # both duplicates, since deleting either would strictly lower its cost.
    # The smaller ID gives the canonical witness when exactly one is used.
    seen = set()
    candidates = []
    for observation in observations:
        mask = _coverage_mask(observation["covers"])
        cost = tuple(observation["cost"])
        if not mask or (mask, cost) in seen:
            continue
        seen.add((mask, cost))
        candidates.append((mask, cost, observation["id"]))
    states = {0: {(0, 0, 0): ()}}
    for mask, increment, identifier in candidates:
        next_states = {coverage: frontier.copy() for coverage, frontier in states.items()}
        for coverage, frontier in states.items():
            new_coverage = coverage | mask
            if new_coverage == coverage:
                continue
            destination = next_states.setdefault(new_coverage, {})
            for cost, identifiers in frontier.items():
                new_cost = tuple(a + b for a, b in zip(cost, increment))
                _insert_state(destination, new_cost, identifiers + (identifier,))
        states = next_states
    # Only costs with identical coverage were compared above.  Thus pruning
    # cannot remove an incomparable resource vector or a lexicographic tie.
    return [
        {"cost": list(cost), "observation_ids": list(identifiers), "absorption": list(law_ids)}
        for cost, identifiers in sorted(states.get(full, {}).items())
    ]


def compile_spec(source):
    operations, used_variables = validate_source(source)
    validate_equations(source, operations, used_variables)
    invariants = structural_invariants(source)
    obligations = obligations_for(source)
    observations = enumerate_observations(source, obligations)
    profiles = {
        profile: coverage_result([entry for entry in observations if entry["profile"] == profile], len(obligations))
        for profile in PROFILES
    }
    law_ids = [equation["id"] for equation in source["equations"]]
    return {
        "schema": "q97.certificate/1",
        "spec": source,
        "spec_sha256": hashlib.sha256(canonical(source).encode("utf-8")).hexdigest(),
        "invariants": invariants,
        "obligations": obligations,
        "observations": observations,
        "profiles": profiles,
        "combined": coverage_result(observations, len(obligations)),
        "pareto": pareto_frontier(observations, len(obligations), law_ids),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", help="path to a q97.spec/1 JSON source")
    arguments = parser.parse_args(argv)
    try:
        certificate = compile_spec(load_source(arguments.spec))
        output = canonical(certificate) + "\n"
        sys.stdout.write(output)
    except (InputError, OSError, UnicodeError, ValueError, OverflowError, RecursionError, MemoryError) as error:
        message = str(error) or type(error).__name__
        sys.stderr.write("engine: " + message + "\n")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
