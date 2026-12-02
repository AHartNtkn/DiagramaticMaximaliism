#!/usr/bin/env python3
"""Independent exact verifier for the finite residual-coordinate certificate.

Only Python's standard library is used.  No synthesis module is imported or
executed.  Finite truth functions, native normal forms, and residual-obligation
dynamic programming reconstruct every certificate claim from its source.
"""

import hashlib
import itertools
import json
from pathlib import Path, PurePosixPath
import sys


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


PROFILES = ("affine", "euclidean", "order", "wiring")
COSTS = {
    "affine": (1, 0, 0),
    "euclidean": (0, 1, 0),
    "order": (1, 0, 0),
    "wiring": (0, 0, 4),
}


class VerificationError(Exception):
    """A malformed input or a false certificate claim."""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def reject_number(token):
    raise VerificationError("non-integer JSON number: " + token)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise VerificationError("duplicate JSON key: " + repr(key))
        result[key] = value
    return result


def read_json(path):
    text = Path(path).read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=unique_keys,
                      parse_float=reject_number, parse_constant=reject_number)


def keys(value, expected, where):
    if type(value) is not dict:
        raise VerificationError(where + " must be a JSON object")
    required = set(expected)
    actual = set(value)
    if actual != required:
        missing = sorted(required - actual)
        extra = sorted(actual - required)
        raise VerificationError(where + " has incorrect fields; missing=" + repr(missing)
                                + ", unknown=" + repr(extra))


def sequence(value, where):
    if type(value) is not list:
        raise VerificationError(where + " must be an array")


def integer(value, where, minimum=0, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        raise VerificationError(where + " is not an integer in the required range")


def string(value, where):
    if type(value) is not str:
        raise VerificationError(where + " must be a string")
    value.encode("utf-8")


def identical(expected, actual, where):
    """Compare JSON trees without treating booleans as equal to integers."""
    pending = [(expected, actual, where)]
    while pending:
        want, got, location = pending.pop()
        if type(want) is not type(got):
            raise VerificationError(location + " has an incorrect JSON type")
        if type(want) is dict:
            if set(want) != set(got):
                raise VerificationError(location + " has missing or unknown fields")
            for name in sorted(want, reverse=True):
                pending.append((want[name], got[name], location + "." + name))
        elif type(want) is list:
            if len(want) != len(got):
                raise VerificationError(location + " has incorrect array length")
            for index in range(len(want) - 1, -1, -1):
                pending.append((want[index], got[index], location + "[" + str(index) + "]"))
        elif want != got:
            raise VerificationError(location + " disagrees with independent reconstruction")


def compile_term(term, variable_count, cardinality, operations, where):
    """Validate a term and compile it to postfix instructions without recursion."""
    instructions = []
    pending = [(term, where, False)]
    while pending:
        node, location, expanded = pending.pop()
        if expanded:
            instructions.append(("op", node["op"], len(node["args"])))
            continue
        if type(node) is not dict:
            raise VerificationError(location + " must be a term")
        if set(node) == {"var"}:
            integer(node["var"], location + ".var", maximum=variable_count - 1)
            instructions.append(("var", node["var"]))
        elif set(node) == {"element"}:
            integer(node["element"], location + ".element", maximum=cardinality - 1)
            instructions.append(("element", node["element"]))
        elif set(node) == {"op", "args"}:
            string(node["op"], location + ".op")
            if node["op"] not in operations:
                raise VerificationError(location + " refers to an undeclared operation")
            sequence(node["args"], location + ".args")
            if len(node["args"]) != operations[node["op"]]["arity"]:
                raise VerificationError(location + " has incorrect operation arity")
            pending.append((node, location, True))
            for index in range(len(node["args"]) - 1, -1, -1):
                pending.append((node["args"][index], location + ".args[" + str(index) + "]", False))
        else:
            raise VerificationError(location + " has invalid term fields")
    return instructions


def source_apply(operation, arguments, cardinality):
    address = 0
    for argument in arguments:
        address = address * cardinality + argument
    return operation["table"][address]


def source_term(instructions, assignment, operations, cardinality):
    stack = []
    for instruction in instructions:
        if instruction[0] == "var":
            stack.append(assignment[instruction[1]])
        elif instruction[0] == "element":
            stack.append(instruction[1])
        else:
            arity = instruction[2]
            arguments = stack[-arity:] if arity else []
            if arity:
                del stack[-arity:]
            stack.append(source_apply(operations[instruction[1]], arguments, cardinality))
    return stack[0]


def validate_source(spec):
    keys(spec, ("schema", "elements", "operations", "relations", "equations"), "spec")
    identical("q97.spec/1", spec["schema"], "spec.schema")
    sequence(spec["elements"], "spec.elements")
    if len(spec["elements"]) < 2:
        raise VerificationError("spec requires at least two distinct elements")
    for index, label in enumerate(spec["elements"]):
        string(label, "spec.elements[" + str(index) + "]")
    if len(set(spec["elements"])) != len(spec["elements"]):
        raise VerificationError("element labels must be distinct")
    cardinality = len(spec["elements"])

    sequence(spec["operations"], "spec.operations")
    operations = {}
    for index, operation in enumerate(spec["operations"]):
        location = "spec.operations[" + str(index) + "]"
        keys(operation, ("symbol", "arity", "table"), location)
        string(operation["symbol"], location + ".symbol")
        integer(operation["arity"], location + ".arity")
        sequence(operation["table"], location + ".table")
        if operation["symbol"] in operations:
            raise VerificationError("duplicate operation symbol")
        table_size = len(operation["table"])
        table_arity = 0
        while table_size > 1 and table_size % cardinality == 0:
            table_size //= cardinality
            table_arity += 1
        if table_size != 1 or table_arity != operation["arity"]:
            raise VerificationError(location + " has incorrect table length")
        for output in operation["table"]:
            integer(output, location + ".table entry", maximum=cardinality - 1)
        operations[operation["symbol"]] = operation

    sequence(spec["relations"], "spec.relations")
    relations = {}
    for index, relation in enumerate(spec["relations"]):
        location = "spec.relations[" + str(index) + "]"
        keys(relation, ("symbol", "arity", "tuples"), location)
        string(relation["symbol"], location + ".symbol")
        integer(relation["arity"], location + ".arity", minimum=1)
        sequence(relation["tuples"], location + ".tuples")
        if relation["symbol"] in relations:
            raise VerificationError("duplicate relation symbol")
        previous = None
        for row in relation["tuples"]:
            sequence(row, location + ".tuple")
            if len(row) != relation["arity"]:
                raise VerificationError(location + " has incorrect tuple length")
            for entry in row:
                integer(entry, location + ".tuple entry", maximum=cardinality - 1)
            row_tuple = tuple(row)
            if previous is not None and previous >= row_tuple:
                raise VerificationError(location + " tuples must be distinct and lexicographically sorted")
            previous = row_tuple
        relations[relation["symbol"]] = relation

    sequence(spec["equations"], "spec.equations")
    equation_ids = set()
    equations = []
    for index, equation in enumerate(spec["equations"]):
        location = "spec.equations[" + str(index) + "]"
        keys(equation, ("id", "variables", "left", "right"), location)
        string(equation["id"], location + ".id")
        integer(equation["variables"], location + ".variables")
        if equation["id"] in equation_ids:
            raise VerificationError("duplicate equation ID")
        equation_ids.add(equation["id"])
        left = compile_term(equation["left"], equation["variables"], cardinality,
                            operations, location + ".left")
        right = compile_term(equation["right"], equation["variables"], cardinality,
                             operations, location + ".right")
        used = sorted({entry[1] for entry in left + right if entry[0] == "var"})
        for values in itertools.product(range(cardinality), repeat=len(used)):
            assignment = dict(zip(used, values))
            if source_term(left, assignment, operations, cardinality) != source_term(
                    right, assignment, operations, cardinality):
                raise VerificationError("source equation is false: " + repr(equation["id"]))
        equations.append((equation["id"], left, right))
    return cardinality, operations, relations, equations


def property_result(assignments, predicate):
    for assignment in assignments:
        if not predicate(assignment):
            return {"holds": False, "witness": list(assignment)}
    return {"holds": True, "witness": None}


def structural_invariants(spec, cardinality):
    domain = range(cardinality)
    results = {}
    for operation in spec["operations"]:
        arity = operation["arity"]

        def evaluate(arguments):
            return source_apply(operation, arguments, cardinality)

        properties = {
            "idempotent": property_result(((a,) for a in domain),
                                          lambda row: evaluate([row[0]] * arity) == row[0])
        }
        if arity == 2:
            properties["commutative"] = property_result(
                itertools.product(domain, repeat=2),
                lambda row: evaluate(row) == evaluate((row[1], row[0])))
            properties["associative"] = property_result(
                itertools.product(domain, repeat=3),
                lambda row: evaluate((evaluate(row[:2]), row[2]))
                == evaluate((row[0], evaluate(row[1:]))))
            properties["medial"] = property_result(
                itertools.product(domain, repeat=4),
                lambda row: evaluate((evaluate(row[:2]), evaluate(row[2:])))
                == evaluate((evaluate((row[0], row[2])), evaluate((row[1], row[3])))))
            properties["left_involutive"] = property_result(
                itertools.product(domain, repeat=2),
                lambda row: evaluate((row[0], evaluate(row))) == row[1])
            latin_rows = ((side, row, first, second)
                          for side in range(2) for row in domain
                          for first in domain for second in range(first + 1, cardinality))

            def distinct_outputs(witness):
                side, row, first, second = witness
                if side == 0:
                    return evaluate((row, first)) != evaluate((row, second))
                return evaluate((first, row)) != evaluate((second, row))

            properties["latin"] = property_result(latin_rows, distinct_outputs)
        results[operation["symbol"]] = properties

    interchange = []
    for first_index, first in enumerate(spec["operations"]):
        for second in spec["operations"][first_index:]:
            height, width = first["arity"], second["arity"]

            def commutes(matrix):
                rows = [source_apply(second, matrix[row * width:(row + 1) * width], cardinality)
                        for row in range(height)]
                columns = [source_apply(first, [matrix[row * width + column]
                                                for row in range(height)], cardinality)
                           for column in range(width)]
                return source_apply(first, rows, cardinality) == source_apply(second, columns, cardinality)

            result = property_result(itertools.product(domain, repeat=height * width), commutes)
            interchange.append({"first": first["symbol"], "second": second["symbol"],
                                "holds": result["holds"], "witness": result["witness"]})
    return {"operations": results, "entropic_pairs": interchange}


def all_obligations(spec, cardinality):
    obligations = [{"kind": "pair", "a": first, "b": second}
                   for first in range(cardinality) for second in range(first + 1, cardinality)]
    for relation in spec["relations"]:
        positive = {tuple(row) for row in relation["tuples"]}
        for row in itertools.product(range(cardinality), repeat=relation["arity"]):
            if row not in positive:
                obligations.append({"kind": "nonrelation", "symbol": relation["symbol"],
                                    "tuple": list(row)})
    return sorted(obligations, key=canonical)


def induced_functions(spec, cardinality, bits):
    functions = {}
    for operation in spec["operations"]:
        arity = operation["arity"]
        truth = [None] * (1 << arity)
        for address, arguments in enumerate(itertools.product(range(cardinality), repeat=arity)):
            bit_address = 0
            for argument in arguments:
                bit_address = (bit_address << 1) | bits[argument]
            output = bits[operation["table"][address]]
            if truth[bit_address] is not None and truth[bit_address] != output:
                return None
            truth[bit_address] = output
        if any(value is None for value in truth):
            raise VerificationError("internal error: a surjective map failed to lift Boolean arguments")
        functions[operation["symbol"]] = truth
    return functions


def native_program(profile, arity, truth):
    if profile in ("affine", "euclidean"):
        for bit in range(2):
            if all(value == bit for value in truth):
                return {"kind": "constant", "value": bit}
        for index in range(arity):
            shift = arity - index - 1
            for flip in range(2):
                if all(value == (((address >> shift) & 1) ^ flip)
                       for address, value in enumerate(truth)):
                    return {"kind": "literal", "index": index, "flip": flip}
        return None
    if profile == "order":
        for address, value in enumerate(truth):
            if value and any(not truth[address | (1 << bit)] for bit in range(arity)
                             if not address & (1 << bit)):
                return None
        antichain = []
        for address, value in enumerate(truth):
            if value and all(not truth[address ^ (1 << bit)] for bit in range(arity)
                             if address & (1 << bit)):
                antichain.append([index for index in range(arity)
                                  if address & (1 << (arity - index - 1))])
        return {"kind": "lattice", "antichain": sorted(antichain)}
    constant = truth[0]
    variables = [index for index in range(arity)
                 if truth[1 << (arity - index - 1)] != constant]
    for address, value in enumerate(truth):
        predicted = constant
        for index in variables:
            predicted ^= (address >> (arity - index - 1)) & 1
        if predicted != value:
            return None
    return {"kind": "parity", "constant": constant, "variables": variables}


def native_evaluate(program, arguments):
    kind = program["kind"]
    if kind == "constant":
        return program["value"]
    if kind == "literal":
        return arguments[program["index"]] ^ program["flip"]
    if kind == "lattice":
        return int(any(all(arguments[index] for index in clause) for clause in program["antichain"]))
    output = program["constant"]
    for index in program["variables"]:
        output ^= arguments[index]
    return output


def minimal_sets(sets):
    minimal = []
    for candidate in sorted(set(sets), key=lambda item: (len(item), tuple(sorted(item)))):
        if not any(previous <= candidate for previous in minimal):
            minimal.append(candidate)
    return frozenset(minimal)


def symbolic_term(instructions, profile, bits, programs):
    """Exact full-domain normal forms, including interval lattice polynomials."""
    stack = []
    for instruction in instructions:
        if instruction[0] in ("var", "element"):
            variable = instruction[0] == "var"
            value = instruction[1] if variable else bits[instruction[1]]
            if profile in ("affine", "euclidean"):
                form = ("literal", value, 0) if variable else ("constant", value)
            elif profile == "order":
                form = (frozenset((frozenset((value,)),)) if variable else
                        frozenset((frozenset(),)) if value else frozenset())
            else:
                form = (0, frozenset((value,))) if variable else (value, frozenset())
            stack.append(form)
            continue
        arity = instruction[2]
        arguments = stack[-arity:] if arity else []
        if arity:
            del stack[-arity:]
        program = programs[instruction[1]]
        if profile in ("affine", "euclidean"):
            if program["kind"] == "constant":
                form = ("constant", program["value"])
            else:
                selected = arguments[program["index"]]
                if selected[0] == "constant":
                    form = ("constant", selected[1] ^ program["flip"])
                else:
                    form = ("literal", selected[1], selected[2] ^ program["flip"])
        elif profile == "order":
            disjunction = set()
            for clause in program["antichain"]:
                conjunction = frozenset((frozenset(),))
                for index in clause:
                    conjunction = minimal_sets(first | second for first in conjunction
                                               for second in arguments[index])
                disjunction.update(conjunction)
            form = minimal_sets(disjunction)
        else:
            constant, variables = program["constant"], frozenset()
            for index in program["variables"]:
                constant ^= arguments[index][0]
                variables = variables ^ arguments[index][1]
            form = (constant, variables)
        stack.append(form)
    return stack[0]


def relation_atoms(profile, arity):
    atoms = [{"kind": "false"}]
    if profile in ("affine", "order"):
        atoms.extend({"kind": "le", "i": first, "j": second}
                     for first in range(arity) for second in range(arity) if first != second)
    elif profile == "euclidean":
        atoms.extend({"kind": kind, "i": first, "j": second}
                     for first in range(arity) for second in range(first + 1, arity)
                     for kind in ("eq", "ne"))
    else:
        for size in range(1, arity + 1):
            for subset in itertools.combinations(range(arity), size):
                atoms.extend({"kind": "parity_eq", "variables": list(subset), "value": bit}
                             for bit in range(2))
    if profile != "wiring":
        atoms.extend({"kind": "pin", "i": index, "value": bit}
                     for index in range(arity) for bit in range(2))
    return sorted(atoms, key=canonical)


def atom_holds(atom, arguments):
    kind = atom["kind"]
    if kind == "false":
        return False
    if kind == "pin":
        return arguments[atom["i"]] == atom["value"]
    if kind == "le":
        return arguments[atom["i"]] <= arguments[atom["j"]]
    if kind == "eq":
        return arguments[atom["i"]] == arguments[atom["j"]]
    if kind == "ne":
        return arguments[atom["i"]] != arguments[atom["j"]]
    parity = 0
    for index in atom["variables"]:
        parity ^= arguments[index]
    return parity == atom["value"]


def all_observations(spec, cardinality, equations, obligations):
    observations = []
    atoms = {(profile, relation["arity"]): relation_atoms(profile, relation["arity"])
             for profile in PROFILES for relation in spec["relations"]}
    absorption = [equation[0] for equation in equations]
    for encoded in range(1, (1 << cardinality) - 1):
        bits = [(encoded >> (cardinality - index - 1)) & 1 for index in range(cardinality)]
        functions = induced_functions(spec, cardinality, bits)
        if functions is None:
            continue
        for profile in PROFILES:
            programs = {}
            for operation in spec["operations"]:
                program = native_program(profile, operation["arity"], functions[operation["symbol"]])
                if program is None:
                    break
                actual_truth = [native_evaluate(program, row)
                                for row in itertools.product(range(2), repeat=operation["arity"])]
                if actual_truth != functions[operation["symbol"]]:
                    raise VerificationError("internal error: native program has incorrect semantics")
                programs[operation["symbol"]] = program
            else:
                for identifier, left, right in equations:
                    if symbolic_term(left, profile, bits, programs) != symbolic_term(
                            right, profile, bits, programs):
                        raise VerificationError("native full-domain law absorption failed: " + repr(identifier))
                relations = {}
                for relation in spec["relations"]:
                    positives = {tuple(bits[entry] for entry in row) for row in relation["tuples"]}
                    relations[relation["symbol"]] = [atom for atom in atoms[(profile, relation["arity"])]
                                                       if all(atom_holds(atom, row) for row in positives)]
                covers = []
                for index, obligation in enumerate(obligations):
                    if obligation["kind"] == "pair":
                        covered = bits[obligation["a"]] != bits[obligation["b"]]
                    else:
                        row = tuple(bits[entry] for entry in obligation["tuple"])
                        covered = any(not atom_holds(atom, row) for atom in relations[obligation["symbol"]])
                    if covered:
                        covers.append(index)
                observations.append({"id": profile + ":" + "".join(str(bit) for bit in bits),
                                     "profile": profile, "map": bits, "operations": programs,
                                     "relations": relations, "covers": covers,
                                     "cost": list(COSTS[profile]), "absorption": absorption})
    return sorted(observations, key=lambda row: row["id"])


def coverage_mask(observation):
    mask = 0
    for index in observation["covers"]:
        mask |= 1 << index
    return mask


def product_result(observations, obligation_count):
    covered = 0
    for observation in observations:
        covered |= coverage_mask(observation)
    uncovered = [index for index in range(obligation_count) if not covered & (1 << index)]
    return {"status": "impossible" if uncovered else "realizable",
            "observation_ids": [row["id"] for row in observations], "uncovered": uncovered}


def nondominated(entries):
    """Return vector-to-witness entries undominated under componentwise order."""
    retained = {}
    for vector in sorted(entries):
        if not any(all(first <= second for first, second in zip(other, vector))
                   for other in retained):
            retained[vector] = entries[vector]
    return retained


def exact_frontier(observations, obligation_count, absorption):
    """Solve a residual-obligation DAG, independently of subset-prefix synthesis.

    At every nonempty residual set, choose one obligation and branch over all
    coordinates that cover it.  A chosen coordinate covers no later residual
    obligation twice, so the recursion never repeats a coordinate.  All costs
    are strictly positive in one axis.  Equal residual transitions and costs
    may therefore retain their least ID without losing a Pareto witness.
    """
    full = (1 << obligation_count) - 1
    candidates_by_signature = {}
    union = 0
    for observation in observations:
        mask = coverage_mask(observation)
        union |= mask
        if mask:
            signature = (mask, tuple(observation["cost"]))
            identifier = observation["id"]
            previous = candidates_by_signature.get(signature)
            if previous is None or identifier < previous:
                candidates_by_signature[signature] = identifier
    if union != full:
        return []
    candidates = [(mask, vector, identifier)
                  for (mask, vector), identifier in candidates_by_signature.items()]
    covering = [[] for _ in range(obligation_count)]
    for candidate in candidates:
        remaining = candidate[0]
        while remaining:
            bit = remaining & -remaining
            covering[bit.bit_length() - 1].append(candidate)
            remaining ^= bit

    edges = {0: []}
    pending = [full]
    while pending:
        remaining = pending.pop()
        if remaining in edges:
            continue
        positions = []
        bits = remaining
        while bits:
            bit = bits & -bits
            positions.append(bit.bit_length() - 1)
            bits ^= bit
        pivot = min(positions, key=lambda index: (len(covering[index]), index))
        transitions = {}
        for mask, vector, identifier in covering[pivot]:
            child = remaining & ~mask
            signature = (child, vector)
            previous = transitions.get(signature)
            if previous is None or identifier < previous:
                transitions[signature] = identifier
        edges[remaining] = [(child, vector, identifier)
                            for (child, vector), identifier in transitions.items()]
        pending.extend(child for child, _, _ in edges[remaining] if child not in edges)

    frontiers = {0: {(0, 0, 0): ()}}
    for remaining in sorted(edges, key=lambda mask: (mask.bit_count(), mask)):
        if not remaining:
            continue
        entries = {}
        for child, vector, identifier in edges[remaining]:
            for child_vector, child_witness in frontiers[child].items():
                total = tuple(first + second for first, second in zip(vector, child_vector))
                witness = tuple(sorted(child_witness + (identifier,)))
                previous = entries.get(total)
                if previous is None or witness < previous:
                    entries[total] = witness
        frontiers[remaining] = nondominated(entries)
    return [{"cost": list(vector), "observation_ids": list(witness), "absorption": absorption}
            for vector, witness in sorted(frontiers[full].items())]


def verify_certificate(certificate_path, source_path=None):
    certificate = read_json(certificate_path)
    keys(certificate, ("schema", "spec", "spec_sha256", "invariants", "obligations",
                       "observations", "profiles", "combined", "pareto"), "certificate")
    identical("q97.certificate/1", certificate["schema"], "certificate.schema")
    spec = certificate["spec"]
    cardinality, _, _, equations = validate_source(spec)
    expected_digest = digest(spec)
    identical(expected_digest, certificate["spec_sha256"], "certificate.spec_sha256")
    if source_path is not None:
        requested = read_json(source_path)
        identical(requested, spec, "certificate.spec bound to external source")
    invariants = structural_invariants(spec, cardinality)
    identical(invariants, certificate["invariants"], "certificate.invariants")
    obligations = all_obligations(spec, cardinality)
    identical(obligations, certificate["obligations"], "certificate.obligations")
    observations = all_observations(spec, cardinality, equations, obligations)
    identical(observations, certificate["observations"], "certificate.observations")
    profiles = {profile: product_result([row for row in observations if row["profile"] == profile],
                                       len(obligations)) for profile in PROFILES}
    identical(profiles, certificate["profiles"], "certificate.profiles")
    combined = product_result(observations, len(obligations))
    identical(combined, certificate["combined"], "certificate.combined")
    absorption = [equation[0] for equation in equations]
    frontier = exact_frontier(observations, len(obligations), absorption)
    identical(frontier, certificate["pareto"], "certificate.pareto")
    return {"ok": True, "spec_sha256": expected_digest, "observations": len(observations),
            "pareto_points": len(frontier)}


def verify_freeze(base):
    path = base.joinpath("FREEZE.json")
    if not path.exists():
        return 0
    manifest = read_json(path)
    if type(manifest) is not dict:
        raise VerificationError("FREEZE.json must be an object")
    if not {"schema", "files"} <= set(manifest) or set(manifest) - {
            "schema", "files", "protocol", "created_utc"}:
        raise VerificationError("FREEZE.json has missing or unknown fields")
    identical("q97.freeze/1", manifest["schema"], "FREEZE.schema")
    if "created_utc" in manifest:
        string(manifest["created_utc"], "FREEZE.created_utc")
    files = manifest["files"]
    if type(files) is not dict or not files:
        raise VerificationError("FREEZE.files must be a nonempty path-to-digest map")
    for filename, expected in files.items():
        relative = PurePosixPath(filename)
        if (not filename or relative.is_absolute() or "\\" in filename
                or any(part in ("", ".", "..") for part in filename.split("/"))):
            raise VerificationError("FREEZE contains an invalid relative path")
        if (type(expected) is not str or len(expected) != 64
                or any(character not in "0123456789abcdef" for character in expected)):
            raise VerificationError("FREEZE contains an invalid SHA-256 digest")
        target = base.joinpath(relative).resolve()
        if not target.is_relative_to(base):
            raise VerificationError("FREEZE path resolves outside the bundle")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected:
            raise VerificationError("FREEZE digest mismatch: " + filename)
    return len(files)


def replay_bundle():
    base = Path(__file__).resolve().parent
    certificates = sorted(path for directory in (base.joinpath("probes"), base.joinpath("holdout"))
                          if directory.exists() for path in directory.rglob("*.certificate.json")
                          if path.is_file())
    if not certificates:
        raise VerificationError("no bundled certificates were found")
    freeze_count = verify_freeze(base)
    for certificate in certificates:
        source = certificate.with_name(certificate.name[:-len(".certificate.json")] + ".spec.json")
        if not source.is_file():
            raise VerificationError("bundled certificate lacks its paired source: " + str(certificate))
        verify_certificate(certificate, source)
    return {"ok": True, "certificates": len(certificates), "freeze_files": freeze_count}


def main(arguments=None):
    arguments = sys.argv[1:] if arguments is None else arguments
    try:
        if not arguments:
            result = replay_bundle()
        elif len(arguments) == 1 and arguments[0] not in ("--spec", "--help", "-h"):
            result = verify_certificate(arguments[0])
        elif len(arguments) == 3 and arguments[1] == "--spec":
            result = verify_certificate(arguments[0], arguments[2])
        elif len(arguments) == 3 and arguments[0] == "--spec":
            result = verify_certificate(arguments[2], arguments[1])
        else:
            raise VerificationError("usage: checker.py [CERT.json [--spec SPEC.json]]")
        print(canonical(result))
        return 0
    except (MemoryError, OverflowError, RecursionError) as error:
        print(canonical({"ok": False, "error": "verification did not complete: "
                         + type(error).__name__ + ": " + str(error)}))
        return 2
    except (VerificationError, OSError, ValueError, UnicodeError) as error:
        print(canonical({"ok": False, "error": str(error)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
