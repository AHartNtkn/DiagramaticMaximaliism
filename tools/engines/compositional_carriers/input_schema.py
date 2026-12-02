"""Strict, exact input validation for q106.spec/1.

Operation and relation tables use lexicographic mixed-radix addresses.  All
mathematical input scalars are integers; rational coefficients are produced
by discovery as numerator/denominator pairs.  JSON decimal tokens are not
rounded or interpreted as exact integers.
"""

from copy import deepcopy
import json
from math import isqrt, prod


FAMILIES = ("boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal", "projective")
COUPLING = ("affine", "lattice", "permute", "simplex", "matrix_action", "projective")
DEFAULT_POLICY = {"families": list(FAMILIES), "fields": ["Q", 2, 3, 5, 7],
                  "max_factors": 2, "scalar_limit": 4, "max_perm_degree": 6,
                  "max_group_orbits": 2, "coupling": list(COUPLING)}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _exact_json(value):
    """Reject floats and non-JSON Python values before schema inspection."""
    if type(value) is dict:
        _require(all(type(key) is str for key in value), "JSON dictionary keys must be strings")
        for child in value.values():
            _exact_json(child)
    elif type(value) is list:
        for child in value:
            _exact_json(child)
    elif type(value) is float:
        raise ValueError("floating-point numbers are not permitted")
    else:
        _require(value is None or type(value) in (str, int, bool), "source must use JSON value types")


def _prime(value):
    if type(value) is not int or value < 2:
        return False
    if value in (2, 3):
        return True
    if value % 2 == 0 or value % 3 == 0:
        return False
    return all(value % d and value % (d+2) for d in range(5, isqrt(value)+1, 6))


def _policy(overrides):
    _require(type(overrides) is dict, "policy must be a dictionary")
    _require(set(overrides) <= set(DEFAULT_POLICY), "unknown policy field")
    policy = deepcopy(DEFAULT_POLICY)
    policy.update(deepcopy(overrides))
    for name, allowed in (("families", FAMILIES), ("coupling", COUPLING)):
        values = policy[name]
        _require(type(values) is list and all(type(value) is str and value in allowed for value in values),
                 name+" must list declared grammar names")
        _require(len(values) == len(set(values)), name+" must have distinct entries")
    fields = policy["fields"]
    _require(type(fields) is list and all(value == "Q" or _prime(value) for value in fields),
             "fields must list Q or integer primes")
    _require(len(fields) == len(set(fields)), "fields must have distinct entries")
    for name in ("max_factors", "scalar_limit", "max_perm_degree", "max_group_orbits"):
        value = policy[name]
        _require(type(value) is int and value >= (1 if name == "max_factors" else 0),
                 name+" has an invalid integer bound")
    return policy


def normalize(spec):
    """Return a validated deep copy with every enumeration bound explicit."""
    _exact_json(spec)
    required = {"schema", "sorts", "operations", "relations"}
    _require(type(spec) is dict and required <= set(spec) <= required | {"policy"},
             "source fields must be schema, sorts, operations, relations and optional policy")
    _require(spec["schema"] == "q106.spec/1", "unsupported source schema")
    _require(type(spec["sorts"]) is list and bool(spec["sorts"]), "sorts must be a nonempty list")
    sizes = {}
    for declaration in spec["sorts"]:
        _require(type(declaration) is dict and set(declaration) == {"id", "elements"}, "invalid sort declaration fields")
        name, elements = declaration["id"], declaration["elements"]
        _require(type(name) is str and bool(name) and name not in sizes, "sort identifiers must be distinct nonempty strings")
        _require(type(elements) is list and bool(elements) and all(type(a) is str and bool(a) for a in elements),
                 "sort element labels must be nonempty strings in a nonempty list")
        _require(len(set(elements)) == len(elements), "sort element labels must be distinct")
        sizes[name] = len(elements)
    signature_ids = set()
    for category in ("operations", "relations"):
        declarations = spec[category]
        _require(type(declarations) is list, category+" must be a list")
        allowed = {"id", "inputs", "table"} | ({"output"} if category == "operations" else set())
        for declaration in declarations:
            _require(type(declaration) is dict and set(declaration) == allowed, "invalid "+category+" declaration fields")
            name, inputs, table = declaration["id"], declaration["inputs"], declaration["table"]
            _require(type(name) is str and bool(name) and name not in signature_ids,
                     "operation and relation identifiers must be distinct nonempty strings")
            signature_ids.add(name)
            _require(type(inputs) is list and all(type(s) is str and s in sizes for s in inputs),
                     "input sorts must be declared sort identifiers")
            _require(len(inputs) in ((0, 1, 2) if category == "operations" else (1, 2, 3)),
                     "unsupported operation or relation arity")
            bound = 2
            if category == "operations":
                output = declaration["output"]
                _require(type(output) is str and output in sizes, "output sort must be a declared identifier")
                bound = sizes[output]
            _require(type(table) is list and len(table) == prod(sizes[s] for s in inputs),
                     "table length does not equal the product of its argument cardinalities")
            _require(all(type(value) is int and 0 <= value < bound for value in table),
                     "table entries must be integer result indices or relation bits")
    result = deepcopy(spec)
    result["policy"] = _policy(spec.get("policy", {}))
    return result


def _reject_number(token):
    raise ValueError("only integer JSON number tokens are permitted: "+token)


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON dictionary key: "+key)
        result[key] = value
    return result


def read_json(path):
    """Read and normalize one UTF-8 JSON source file without lossy numbers."""
    with open(path, "r", encoding="utf-8") as stream:
        value = json.load(stream, parse_float=_reject_number, parse_constant=_reject_number,
                          object_pairs_hook=_unique_keys)
    return normalize(value)
