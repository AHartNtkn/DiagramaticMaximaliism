"""Independent exact verifier for signed polygon-area invariant certificates.

The producer uses SymPy polynomials. This checker derives every shoelace and
linear-combination polynomial independently using ascending tuples of Python
Fraction coefficients, addition, and coefficient convolution. It imports neither
quantities.py nor a reader/continuous analyzer. geometry.compile_scene is used
only to validate the declared scene grammar and primitive references.

Constancy on an interval of positive length is equivalent to vanishing of all
positive-degree coefficients. A singleton interval is checked by exact evaluation.
Every nonconstancy witness is verified at its two supplied rational parameters;
the parameters must lie in the relevant interval and have unequal exact values.
Endpoint equality alone is never used to conclude constancy.
"""

from fractions import Fraction
import re

import sympy as sp

from geometry import compile_scene


_RATIONAL = re.compile(r"^[+-]?[0-9]+(?:/[+-]?[0-9]+)?$")


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fraction(value):
    _require(type(value) is int or isinstance(value, str) and _RATIONAL.fullmatch(value),
             "expected an exact integer or rational string")
    if type(value) is int:
        return Fraction(value)
    parts = value.split("/")
    numerator, denominator = int(parts[0]), int(parts[1]) if len(parts) == 2 else 1
    _require(denominator != 0, "zero rational denominator")
    return Fraction(numerator, denominator)


def _trim(coefficients):
    coefficients = list(coefficients)
    while len(coefficients) > 1 and coefficients[-1] == 0:
        coefficients.pop()
    return tuple(coefficients)


def _coordinate(value):
    if isinstance(value, (list, tuple)):
        _require(bool(value), "coordinate coefficient list is empty")
        return _trim(_fraction(c) for c in value)
    return (_fraction(value),)


def _add(a, b):
    return _trim((a[i] if i < len(a) else Fraction(0)) + (b[i] if i < len(b) else Fraction(0))
                 for i in range(max(len(a), len(b))))


def _scale(poly, coefficient):
    return _trim(coefficient * value for value in poly)


def _multiply(a, b):
    product = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, left in enumerate(a):
        for j, right in enumerate(b):
            product[i+j] += left * right
    return _trim(product)


def _value(poly, parameter):
    result = Fraction(0)
    for coefficient in reversed(poly):
        result = result * parameter + coefficient
    return result


def _strings(poly):
    return [str(coefficient) for coefficient in poly]


def _interval(raw, description):
    _require(isinstance(raw, (list, tuple)) and len(raw) == 2, description + " requires two endpoints")
    left, right = map(_fraction, raw)
    _require(left <= right, description + " is reversed")
    return left, right


def _check_state(invariant, constant_value, witness, polynomial, left, right):
    expected = left == right or len(polynomial) == 1
    _require(type(invariant) is bool and invariant == expected, "false quantity constancy or invariance claim")
    if expected:
        _require(constant_value == str(_value(polynomial, left)), "incorrect constant quantity value")
        _require(witness is None, "constant quantity has a spurious variation witness")
        return
    _require(constant_value is None, "nonconstant quantity has a constant value")
    _require(isinstance(witness, dict) and set(witness) == {"parameters", "values"}, "missing or malformed quantity variation witness")
    _require(isinstance(witness["parameters"], list) and len(witness["parameters"]) == 2
             and isinstance(witness["values"], list) and len(witness["values"]) == 2,
             "quantity variation witness requires two parameters and values")
    parameters = [_fraction(q) for q in witness["parameters"]]
    values = [_fraction(q) for q in witness["values"]]
    _require(all(left <= parameter <= right for parameter in parameters), "quantity variation witness leaves its legal interval")
    _require(values == [_value(polynomial, parameter) for parameter in parameters], "quantity variation witness values are false")
    _require(values[0] != values[1], "quantity variation witness has equal values")


def check_quantities(family, quantities, report):
    """Verify every area polynomial, identity, and interval-variation witness."""
    _require(isinstance(family, dict) and isinstance(quantities, list), "malformed quantity specification")
    _require(isinstance(report, dict) and set(report) == {
        "schema", "parameter", "semantics", "interval", "polygon_areas", "quantities"},
        "malformed quantity certificate")
    _require(report["schema"] == "q58-quantities/1" and report["parameter"] == "t"
             and report["semantics"] == "signed_shoelace_area", "unsupported quantity semantics")
    lo, hi = _interval(family.get("interval"), "family interval")
    _require(report["interval"] == [str(lo), str(hi)], "altered quantity family interval")
    scene = family.get("scene", {})
    compile_scene(scene, family.get("primitives", []), sp.Symbol("t"))
    points = {name: tuple(_coordinate(value) for value in coordinates)
              for name, coordinates in scene.get("points", {}).items()}
    areas = {}
    for name, vertex_ids in scene.get("polygons", {}).items():
        vertices = [points[point] for point in vertex_ids]
        twice_area = (Fraction(0),)
        for first, second in zip(vertices, vertices[1:] + vertices[:1]):
            determinant = _add(_multiply(first[0], second[1]), _scale(_multiply(first[1], second[0]), -1))
            twice_area = _add(twice_area, determinant)
        areas[name] = _scale(twice_area, Fraction(1, 2))
    _require(report["polygon_areas"] == {name: _strings(poly) for name, poly in areas.items()},
             "polygon-area coefficients disagree with independent shoelace calculation")

    raw_gestures = family.get("gestures", [{"id": "full", "interval": [str(lo), str(hi)]}])
    _require(isinstance(raw_gestures, list), "gestures must be a list")
    gestures, gesture_names = [], set()
    for gesture in raw_gestures:
        _require(isinstance(gesture, dict) and set(gesture) == {"id", "interval"}, "malformed quantity gesture")
        name = gesture["id"]
        _require(isinstance(name, str) and name and name not in gesture_names, "invalid quantity gesture id")
        gesture_names.add(name)
        left, right = _interval(gesture["interval"], "gesture interval")
        _require(lo <= left <= right <= hi, "quantity gesture leaves the family interval")
        gestures.append((name, left, right))

    _require(isinstance(report["quantities"], list) and len(report["quantities"]) == len(quantities),
             "missing or extraneous quantity certificates")
    names = set()
    for declaration, certified in zip(quantities, report["quantities"]):
        _require(isinstance(declaration, dict) and set(declaration) == {"id", "terms"}, "malformed quantity declaration")
        name = declaration["id"]
        _require(isinstance(name, str) and name and name not in names, "invalid or repeated quantity id")
        names.add(name)
        _require(isinstance(declaration["terms"], list), "quantity terms must be a list")
        terms, polynomial = [], (Fraction(0),)
        for term in declaration["terms"]:
            _require(isinstance(term, (list, tuple)) and len(term) == 2, "malformed quantity term")
            coefficient, polygon = _fraction(term[0]), term[1]
            _require(isinstance(polygon, str) and polygon in areas, "quantity term refers to unknown polygon")
            terms.append([str(coefficient), polygon])
            polynomial = _add(polynomial, _scale(areas[polygon], coefficient))
        _require(isinstance(certified, dict) and set(certified) == {
            "id", "terms", "coefficients", "polynomial_constant", "globally_constant", "constant_value",
            "counterexample", "gestures", "gesture_invariant"}, "malformed quantity record")
        _require(certified["id"] == name and certified["terms"] == terms, "altered quantity declaration")
        _require(certified["coefficients"] == _strings(polynomial), "incorrect combined quantity polynomial")
        _require(type(certified["polynomial_constant"]) is bool
                 and certified["polynomial_constant"] == (len(polynomial) == 1), "false polynomial constancy flag")
        _check_state(certified["globally_constant"], certified["constant_value"], certified["counterexample"], polynomial, lo, hi)
        _require(isinstance(certified["gestures"], list) and len(certified["gestures"]) == len(gestures),
                 "missing quantity gesture certificate")
        for state, (gesture_id, left, right) in zip(certified["gestures"], gestures):
            _require(isinstance(state, dict) and set(state) == {"id", "interval", "invariant", "constant_value", "counterexample"},
                     "malformed quantity gesture record")
            _require(state["id"] == gesture_id and state["interval"] == [str(left), str(right)], "altered quantity gesture interval")
            _check_state(state["invariant"], state["constant_value"], state["counterexample"], polynomial, left, right)
        _require(type(certified["gesture_invariant"]) is bool
                 and certified["gesture_invariant"] == all(state["invariant"] for state in certified["gestures"]),
                 "false aggregate quantity invariance claim")
    return {"area_polynomials": len(areas), "quantities": len(quantities),
            "quantity_gesture_reports": len(quantities) * len(gestures)}
