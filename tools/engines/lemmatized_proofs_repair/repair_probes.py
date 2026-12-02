"""Symbolic inputs for the multi-constraint and rational-curve probes."""


def term(i, j, coefficient):
    return {"powers": [i, j], "coefficient": coefficient}


LENS = {
    "kind": "convex_repair", "coordinates": ["x", "y"], "center": [0, 0],
    "constraints": [
        {"quadratic": [[1, 0], [0, 1]], "linear": [1, 0], "constant": -2},
        {"quadratic": [[1, 0], [0, 1]], "linear": [-1, 0], "constant": -2},
    ],
}

CLIPPED_OBLIQUE = {
    "kind": "convex_repair", "coordinates": ["u", "v"], "center": [0, 0],
    "constraints": [
        {"quadratic": [[2, 1], [1, 2]], "linear": [0, 0], "constant": -1},
        {"quadratic": [[0, 0], [0, 0]], "linear": [1, 1], "constant": "-1/2"},
        {"quadratic": [[1, 0], [0, 0]], "linear": [0, -1], "constant": -1},
    ],
}

ALGEBRAIC_INTERSECTION = {
    "kind": "convex_repair", "coordinates": ["a", "b"], "center": [0, 0],
    "field": {"polynomial": [-2, 0, 1], "interval": [1, 2]},
    "constraints": [
        {"quadratic": [[{"numerator": [0, 1]}, 0], [0, 1]],
         "linear": [1, 0], "constant": -4},
        {"quadratic": [[1, 0], [0, {"numerator": [0, 1]}]],
         "linear": [-1, 0], "constant": -4},
    ],
}

SMOOTH_CUBIC = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(0, 1, 1), term(3, 0, -1), term(1, 0, 3)],
    "parameterization": {"numerators": [[0, 1], [0, -3, 0, 1]],
                         "denominators": [[1], [1]]},
    "projection": {"linear": [0, 1], "constant": 0},
}

CUSP = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(0, 2, 1), term(3, 0, -1)],
    "parameterization": {"numerators": [[0, 0, 1], [0, 0, 0, 1]],
                         "denominators": [[1], [1]]},
    "projection": {"linear": [1, 0], "constant": 0},
}

NODE = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(0, 2, 1), term(3, 0, -1), term(2, 0, -1)],
    "parameterization": {"numerators": [[-1, 0, 1], [0, -1, 0, 1]],
                         "denominators": [[1], [1]]},
    "projection": {"linear": [1, 0], "constant": 0},
}

QUARTIC = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(0, 1, 1), term(4, 0, -1), term(2, 0, 2)],
    "parameterization": {"numerators": [[0, 1], [0, 0, -2, 0, 1]],
                         "denominators": [[1], [1]]},
    "projection": {"linear": [0, 1], "constant": 0},
}

RATIONAL_CUBIC = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(1, 2, 2), term(0, 3, -2), term(0, 0, -1)],
    "parameterization": {"numerators": [["1/2", 0, 0, 1], [0, 1]],
                         "denominators": [[0, 0, 1], [1]]},
    "projection": {"linear": [1, 0], "constant": 0},
}

UNSUPPORTED_DEGREE = {
    "kind": "curve", "coordinates": ["x", "y"],
    "implicit": [term(0, 1, 1), term(5, 0, -1)],
    "parameterization": {"numerators": [[0, 1], [0, 0, 0, 0, 0, 1]],
                         "denominators": [[1], [1]]},
    "projection": {"linear": [1, 0], "constant": 0},
}

PROBES = {
    "two_quadratic_intersection": LENS,
    "quadratic_linear_curved_intersection": CLIPPED_OBLIQUE,
    "ordered_algebraic_intersection": ALGEBRAIC_INTERSECTION,
    "smooth_cubic_projection": SMOOTH_CUBIC,
    "cuspidal_cubic": CUSP,
    "nodal_cubic": NODE,
    "quartic_projection": QUARTIC,
    "rational_cubic_with_pole": RATIONAL_CUBIC,
    "degree_five_control": UNSUPPORTED_DEGREE,
}
