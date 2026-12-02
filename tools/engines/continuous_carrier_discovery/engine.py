#!/usr/bin/env python3
"""Q110: certificate-producing continuous carrier discovery.

The grammar and mathematical limits are specified in SCHEMA.md and PROOFS.md.
All calculations are exact; unsupported inputs remain INCONCLUSIVE.
"""
from __future__ import annotations

import argparse
from fractions import Fraction as Q
from itertools import combinations, product
import json
from pathlib import Path

from exact import (
    Poly, Rat, affine_polys, affine_solve, determinant, diagonalize, dot,
    identity, inverse, left_inverse, matmul, matvec, no_floats, nullspace,
    quadratic_matrix, rank, rational, resultant, rref, serial, transpose,
    u_derivative, u_xgcd, variables,
)


FAMILIES = ("affine", "rational", "invariant", "polytope", "spectrahedral", "quadratic")


def _records(value, name):
    if not isinstance(value, list) or any(not isinstance(v, dict) for v in value):
        raise ValueError(name + " must be a list of records")
    ids = [v.get("id") for v in value]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError(name + " must have distinct nonempty ids")
    return value


class Specification:
    def __init__(self, data):
        no_floats(data)
        if not isinstance(data, dict) or data.get("schema") != "q110.spec.v1":
            raise ValueError("expected q110.spec.v1")
        names = data.get("variables")
        if (not isinstance(names, list) or not names or
            any(not isinstance(v, str) or not v for v in names) or len(set(names)) != len(names)):
            raise ValueError("variables must be distinct nonempty strings")
        self.n = len(names)
        self.data = data
        self.equations = {v["id"]: Poly.from_json(v["poly"], self.n)
                          for v in _records(data.get("equations", []), "equations")}
        self.inequalities = {v["id"]: Poly.from_json(v["poly"], self.n)
                             for v in _records(data.get("inequalities", []), "inequalities")}
        if set(self.equations) & set(self.inequalities):
            raise ValueError("constraint ids must be distinct")
        self.operations = {}
        for value in _records(data.get("operations", []), "operations"):
            item = dict(value)
            if not isinstance(item.get("kind"), str):
                raise ValueError("an operation requires a string kind")
            if item.get("kind") in ("vector_field", "polynomial_map"):
                source = item.get("components")
                if not isinstance(source, list) or len(source) != self.n:
                    raise ValueError("operation coordinate arity")
                item["components"] = [Poly.from_json(p, self.n) for p in source]
            self.operations[item["id"]] = item
        self.symmetries = {}
        for value in _records(data.get("symmetries", []), "symmetries"):
            item = dict(value)
            if not isinstance(item.get("kind"), str):
                raise ValueError("a symmetry requires a string kind")
            if item.get("kind") == "linear_flow":
                a = item.get("generator")
                if (not isinstance(a, list) or len(a) != self.n or
                    any(not isinstance(row, list) or len(row) != self.n for row in a)):
                    raise ValueError("symmetry generator dimensions")
                item["generator"] = [[rational(c) for c in row] for row in a]
            self.symmetries[item["id"]] = item
        self.laws = {}
        for value in _records(data.get("laws", []), "laws"):
            item = dict(value)
            if not isinstance(item.get("kind"), str):
                raise ValueError("a law requires a string kind")
            if "poly" in item:
                item["poly"] = Poly.from_json(item["poly"], self.n)
            kind = item.get("kind")
            if kind == "constraint" and item.get("constraint") not in self.equations | self.inequalities:
                raise ValueError("unknown constraint law reference")
            if kind in ("conservation", "mixture") and item.get("operation") not in self.operations:
                raise ValueError("unknown operation law reference")
            if kind == "conservation" and "poly" not in item:
                raise ValueError("conservation requires a polynomial observable")
            if kind == "orbit_invariance" and item.get("symmetry") not in self.symmetries:
                raise ValueError("unknown symmetry law reference")
            self.laws[item["id"]] = item
        policy = data.get("policy", {})
        if not isinstance(policy, dict):
            raise ValueError("policy must be a record")
        self.semantics = policy.get("semantics", "states")
        if self.semantics not in ("states", "orbits"):
            raise ValueError("unknown semantic quotient")
        self.families = policy.get("families", list(FAMILIES))
        if (not isinstance(self.families, list) or len(set(self.families)) != len(self.families)
            or any(f not in FAMILIES for f in self.families)):
            raise ValueError("invalid family policy")
        self.bound = policy.get("rational_point_bound", 6)
        if type(self.bound) is not int or self.bound < 0:
            raise ValueError("point-search bound must be a nonnegative integer")

    def remainder(self, polynomial):
        divisors = [p for p in self.equations.values() if p]
        # RREF linear generators are a reduced Groebner basis in the
        # current lexicographic order.  Raw multivariate division by a
        # redundant linear system can miss ideal membership after a
        # coordinate permutation, changing the mathematical law verdict.
        if divisors and all(p.degree <= 1 for p in divisors):
            rows, _ = rref([p.linear_coefficients()+[p.constant_term] for p in divisors])
            x = variables(self.n)
            divisors = [sum((c*v for c, v in zip(row[:-1], x)),
                            Poly.constant(self.n, row[-1])) for row in rows]
            divisors = [p for p in divisors if p]
        return polynomial.divide(divisors)[1]


def lie_derivative(poly, field):
    return sum((poly.derivative(j)*f for j, f in enumerate(field)), Poly.zero(poly.n))


def _linear_action(matrix, n):
    return affine_polys([Q(0)]*n, matrix)


def symmetry_support(spec):
    """Certify that the declared globally defined linear actions preserve M."""
    result = {}
    constraints = list(spec.equations.values())+list(spec.inequalities.values())
    for key, symmetry in spec.symmetries.items():
        if symmetry.get("kind") == "linear_flow":
            field = _linear_action(symmetry["generator"], spec.n)
        elif symmetry.get("kind") == "positive_scaling":
            field = variables(spec.n)
        else:
            result[key] = "UNSUPPORTED"
            continue
        legal = all(not spec.remainder(lie_derivative(p, field)) for p in constraints)
        result[key] = "CERTIFIED" if legal else "INCONCLUSIVE"
    return result


def operation_support(spec, kind, symmetry_generator=None):
    """Sufficient exact closure tests; failure is not a false-law verdict."""
    result = {}
    convex = kind in ("affine_space", "polytope_hull", "quadratic_body", "ellipsoid_lmi")
    if kind == "polynomial_graph":
        convex = all(p.degree <= 1 for p in spec.equations.values())
    for key, operation in spec.operations.items():
        op_kind = operation.get("kind")
        if op_kind == "mixture":
            valid = convex and symmetry_generator is None
        elif op_kind == "vector_field":
            field = operation["components"]
            valid = all(not spec.remainder(lie_derivative(p, field))
                        for p in list(spec.equations.values())+list(spec.inequalities.values()))
        elif op_kind == "polynomial_map":
            coords = operation["components"]
            valid = (all(not spec.remainder(p.substitute(coords)) for p in spec.equations.values()) and
                     all(not spec.remainder(p.substitute(coords)-p) for p in spec.inequalities.values()))
        else:
            result[key] = "UNSUPPORTED"
            continue
        if valid and symmetry_generator is not None and op_kind in ("vector_field", "polynomial_map"):
            action = _linear_action(symmetry_generator, spec.n)
            fields = operation["components"]
            rhs = [sum((a*f for a, f in zip(row, fields)), Poly.zero(spec.n))
                   for row in symmetry_generator]
            valid = all(not spec.remainder(lie_derivative(f, action)-r) for f, r in zip(fields, rhs))
        result[key] = "CERTIFIED" if valid else "INCONCLUSIVE"
    return result


def law_audit(spec, kind, support, symmetry_generator=None):
    result = {}
    for key, law in spec.laws.items():
        law_kind = law.get("kind")
        tier, reason, certificate = "U", "No rule for this law syntax in the declared grammar.", {}
        if law_kind == "constraint":
            tier, reason = "A", "The native domain and exact coverage certificate imply the constraint."
            certificate = {"method": "native_constraint", "constraint": law["constraint"]}
        elif law_kind == "conservation":
            op = spec.operations[law["operation"]]
            if op.get("kind") == "vector_field":
                residual = spec.remainder(lie_derivative(law["poly"], op["components"]))
                invariant = (symmetry_generator is None or not spec.remainder(
                    lie_derivative(law["poly"], _linear_action(symmetry_generator, spec.n))))
                automatic = not residual and support[law["operation"]] == "CERTIFIED" and invariant
                tier = "A" if automatic else "E"
                reason = ("Exact tangent vector field and zero Lie derivative certify conservation on intervals of existence."
                          if automatic else "The native automatic-conservation obligations were not all proved; external enforcement is required.")
                certificate = {"method": "lie_derivative", "residual": residual.to_json()}
        elif law_kind == "mixture":
            op = spec.operations[law["operation"]]
            if op.get("kind") == "mixture" and support[law["operation"]] == "CERTIFIED":
                tier, reason = "A", "Native convexity and an affine decoder preserve every finite convex mixture."
                certificate = {"method": "native_convexity"}
            else:
                tier, reason = "U", "No total native mixture operation is certified for this carrier."
        elif law_kind == "orbit_invariance":
            if symmetry_generator is not None:
                tier, reason = "A", "The invariant coordinates separate exactly the declared orbits."
                certificate = {"method": "separating_invariants", "symmetry": law["symmetry"]}
            else:
                tier, reason = "E", "This state carrier does not identify symmetry orbits."
        result[key] = {"tier": tier, "reason": reason, "certificate": certificate}
    return result


def candidate(spec, kind, family, native, maps, witness, intrinsic, ambient,
              degree, decoder_degree, charts=1, generator=None, identifier=None):
    support = operation_support(spec, kind, generator)
    symmetries = symmetry_support(spec)
    laws = law_audit(spec, kind, support, generator)
    absorbed = sorted(key for key, item in laws.items() if item["tier"] == "A")
    return serial({
        "id": kind if identifier is None else identifier,
        "kind": kind, "family": family, "semantics": spec.semantics,
        "native": native, "maps": maps, "witness": witness,
        "metrics": {"intrinsic_dimension": intrinsic, "ambient_dimension": ambient,
                    "algebraic_degree": degree, "decoder_degree": decoder_degree,
                    "chart_count": charts, "singularity_count": 0},
        "laws": laws, "absorbed_laws_A": absorbed,
        "operation_support": support,
        "symmetry_support": symmetries,
        "fully_verified": (len(absorbed) == len(laws)
                           and all(v == "CERTIFIED" for v in support.values())
                           and all(v == "CERTIFIED" for v in symmetries.values())),
    })


def affine_data(spec):
    polys = list(spec.equations.values())
    if any(p.degree > 1 for p in polys):
        return None
    answer = affine_solve([p.linear_coefficients() for p in polys], [-p.constant_term for p in polys], spec.n)
    if answer is None:
        return None
    offset, basis = answer
    return {"offset": offset, "basis": basis, "left_inverse": left_inverse(basis)}


def affine_maps(witness):
    offset, basis, left = (witness[name] for name in ("offset", "basis", "left_inverse"))
    decode = affine_polys(offset, basis)
    encode = affine_polys([-v for v in matvec(left, offset)], left)
    return {"decode": [Rat(p) for p in decode], "encode": [Rat(p) for p in encode]}


def discover_affine(spec):
    if spec.semantics != "states" or spec.inequalities:
        return None
    witness = affine_data(spec)
    if witness is None:
        return None
    k = len(witness["basis"][0])
    return candidate(spec, "affine_space", "affine", {"kind": "real", "dimension": k},
                     affine_maps(witness), witness, k, k, 1, int(k > 0))


def discover_graph(spec):
    if spec.semantics != "states" or spec.inequalities or len(spec.equations) != 1:
        return None
    p = next(iter(spec.equations.values()))
    if p.degree < 1:
        return None
    derivatives = [p.derivative(i) for i in range(spec.n)]
    exponents = sorted({e for d in derivatives for e in d.terms if sum(e) > 0})
    rows = [[d.coefficient(e) for d in derivatives] for e in exponents]
    linear = p.linear_coefficients()
    solution = affine_solve(rows+[linear], [Q(0)]*len(rows)+[Q(1)], spec.n)
    if solution is None:
        return None
    direction = solution[0]
    frame = nullspace([linear], spec.n)
    transform = [row+[d] for row, d in zip(frame, direction)]
    inv = inverse(transform)
    z_frame = affine_polys([Q(0)]*spec.n, frame)
    graph = p.substitute(z_frame)
    decode = [f-d*graph for f, d in zip(z_frame, direction)]
    encode = affine_polys([Q(0)]*(spec.n-1), inv[:-1])
    witness = {"direction": direction, "frame": frame, "inverse_frame": inv, "graph": graph}
    return candidate(spec, "polynomial_graph", "rational", {"kind": "real", "dimension": spec.n-1},
                     {"decode": [Rat(f) for f in decode], "encode": [Rat(f) for f in encode]},
                     witness, spec.n-1, spec.n-1, 1, max(0, max(f.degree for f in decode)))


def quadratic_data(spec):
    if spec.semantics != "states":
        return None
    if len(spec.equations) == 1 and not spec.inequalities and spec.n >= 2:
        p = next(iter(spec.equations.values()))
        signs, mode = (1, -1), "shell"
    elif len(spec.inequalities) == 1 and not spec.equations:
        p = next(iter(spec.inequalities.values()))
        signs, mode = (-1,), "body"
    else:
        return None
    if p.degree != 2:
        return None
    for sign in signs:
        q = sign*p
        h, linear, constant = quadratic_matrix(q)
        frame, diagonal = diagonalize(h)
        if not all(d > 0 for d in diagonal):
            continue
        center = matvec(inverse(h), [-v/2 for v in linear])
        radius = -q.evaluate(center)
        if radius <= 0:
            continue
        witness = {"sign": sign, "center": center, "frame": frame,
                   "diagonal": diagonal, "radius": radius}
        return mode, witness, h
    return None


def quadratic_maps(witness):
    center, frame = witness["center"], witness["frame"]
    inv = inverse(frame)
    return {"decode": [Rat(p) for p in affine_polys(center, frame)],
            "encode": [Rat(p) for p in affine_polys([-x for x in matvec(inv, center)], inv)]}


def discover_quadratic(spec, data):
    if data is None:
        return None
    mode, witness, _ = data
    native = {"kind": "diagonal_shell" if mode == "shell" else "diagonal_ball",
              "diagonal": witness["diagonal"], "radius": witness["radius"]}
    return candidate(spec, "quadratic_"+mode, "quadratic", native, quadratic_maps(witness), witness,
                     spec.n-int(mode == "shell"), spec.n, 2 if mode == "shell" else 1, 1)


def rational_values(bound):
    return sorted({Q(p, q) for p in range(-bound, bound+1) for q in range(1, bound+1)} | {Q(0)},
                  key=lambda v: (abs(v), v))


def find_point(poly, bound, sparse=False):
    values = rational_values(bound)
    if sparse:
        choices = combinations(range(poly.n), 2) if poly.n >= 2 else [(0,)]
        for axes in choices:
            for pair in product(values, repeat=len(axes)):
                point = [Q(0)]*poly.n
                for i, value in zip(axes, pair):
                    point[i] = value
                if not poly.evaluate(point):
                    return point
    else:
        for point in product(values, repeat=poly.n):
            if not poly.evaluate(point):
                return list(point)
    return None


def discover_conic(spec, data):
    if data is None or data[0] != "shell" or spec.n != 2:
        return None
    _, qdata, h = data
    p = next(iter(spec.equations.values()))
    point = find_point(p, spec.bound)
    if point is None:
        return None
    center, radius = qdata["center"], qdata["radius"]
    v = [x-y for x, y in zip(point, center)]
    hv = matvec(h, v)
    w = [-hv[1], hv[0]]
    hw = matvec(h, w)
    a = dot(w, hw)/radius
    (t,) = variables(1)
    denominator = 1+a*t*t
    x = variables(2)
    vlinear = sum((c*(z-o) for c, z, o in zip(hv, x, center)), Poly.zero(2))
    wlinear = sum((c*(z-o) for c, z, o in zip(hw, x, center)), Poly.zero(2))
    charts = []
    for sign in (1, -1):
        decode = [Rat(c*denominator+sign*((1-a*t*t)*vi+2*t*wi), denominator)
                  for c, vi, wi in zip(center, v, w)]
        encode = [Rat(sign*wlinear, a*(radius+sign*vlinear))]
        charts.append({"decode": decode, "encode": encode})
    witness = {"center": center, "v": v, "w": w, "a": a,
               "radius": radius, "quadratic_matrix": h}
    native = {"kind": "real_atlas", "dimensions": [1, 1], "gluing": "equal_decoded_state"}
    return candidate(spec, "conic_atlas", "rational", native, {"charts": charts}, witness,
                     1, 1, 1, 2, 2)


def conic_bound(normals, target):
    """Conic Caratheodory: enumerate independent supports of size <= k."""
    k, m = len(target), len(normals)
    for count in range(1, min(k, m)+1):
        for ids in combinations(range(m), count):
            matrix = transpose([normals[i] for i in ids])
            if rank(matrix) != count:
                continue
            solution = affine_solve(matrix, target, count)
            if solution is not None and all(v >= 0 for v in solution[0]):
                weights = [Q(0)]*m
                for i, value in zip(ids, solution[0]):
                    weights[i] = value
                return weights
    return None


def discover_polytope(spec):
    if spec.semantics != "states" or any(p.degree > 1 for p in spec.inequalities.values()):
        return None
    witness = affine_data(spec)
    if witness is None:
        return None
    k = len(witness["basis"][0])
    decode = affine_polys(witness["offset"], witness["basis"])
    inequalities = [p.substitute(decode) for p in spec.inequalities.values()]
    normals = [p.linear_coefficients() for p in inequalities]
    constants = [p.constant_term for p in inequalities]
    vertices = set()
    if k == 0:
        if any(c < 0 for c in constants):
            return None
        vertices.add(())
    else:
        for indices in combinations(range(len(inequalities)), k):
            matrix = [normals[i] for i in indices]
            if not determinant(matrix):
                continue
            vertex = matvec(inverse(matrix), [-constants[i] for i in indices])
            if all(c+dot(a, vertex) >= 0 for a, c in zip(normals, constants)):
                vertices.add(tuple(vertex))
    vertices = [list(v) for v in sorted(vertices)]
    if not vertices:
        return None
    if rank([[x-y for x, y in zip(v, vertices[0])] for v in vertices[1:]]) != k:
        return None
    bounds = []
    for j in range(k):
        for sign in (-1, 1):
            weights = conic_bound(normals, [Q(sign*int(i == j)) for i in range(k)])
            if weights is None:
                return None
            bounds.append({"coordinate": j, "sign": sign, "weights": weights})
    witness.update({"reduced_inequalities": [{"constant": c, "linear": a} for a, c in zip(normals, constants)],
                    "vertices": vertices, "bounds": bounds})
    return candidate(spec, "polytope_hull", "polytope", {"kind": "convex_hull", "vertices": vertices},
                     affine_maps(witness), witness, k, k, 1, int(k > 0))


def discover_lmi(spec, data):
    if data is None or data[0] != "body":
        return None
    witness = dict(data[1])
    n = spec.n
    matrices = [[[Q(0)]*(n+1) for _ in range(n+1)] for _ in range(n+1)]
    matrices[0][0][0] = witness["radius"]
    for i, d in enumerate(witness["diagonal"]):
        matrices[0][i+1][i+1] = d
        matrices[i+1][0][i+1] = d
        matrices[i+1][i+1][0] = d
    witness["lmi"] = matrices
    return candidate(spec, "ellipsoid_lmi", "spectrahedral", {"kind": "spectrahedron", "lmi": matrices},
                     quadratic_maps(witness), witness, n, n, 1, 1)


def discover_anchored(spec):
    if (spec.semantics != "orbits" or spec.n != 4 or len(spec.equations) != 1 or
        spec.inequalities or len(spec.symmetries) != 1):
        return []
    symmetry = next(iter(spec.symmetries.values()))
    if symmetry.get("kind") != "linear_flow":
        return []
    p = next(iter(spec.equations.values()))
    if p.degree != 2 or not p.constant_term or any(p.linear_coefficients()):
        return []
    normalized = p/(-p.constant_term)
    h, _, _ = quadratic_matrix(normalized)
    _, diag = diagonalize(h)
    if sum(d > 0 for d in diag) != 2 or any(d < 0 for d in diag):
        return []
    j = symmetry["generator"]
    if matmul(j, j) != [[-v for v in row] for row in identity(4)]:
        return []
    hj = matmul(h, j)
    if any(hj[r][c]+hj[c][r] for r in range(4) for c in range(4)):
        return []
    support = operation_support(spec, "anchored_rotation_free", j)
    if any(v != "CERTIFIED" for v in support.values()):
        return []
    anchor = find_point(normalized, spec.bound, sparse=True)
    if anchor is None:
        return []
    kernel = nullspace(h, 4)
    w = transpose(kernel)[0]
    frame = transpose([anchor, matvec(j, anchor), w, matvec(j, w)])
    if not determinant(frame):
        return []
    inv = inverse(frame)
    z = _linear_action(inv, 4)
    c, d, b = z[0]*z[2]+z[1]*z[3], z[0]*z[3]-z[1]*z[2], z[2]**2+z[3]**2
    u = variables(3)
    syzygy = u[2]-u[0]**2-u[1]**2
    witness = {"frame": frame, "inverse_frame": inv, "generator": j, "H": h,
               "invariants": [c, d, b], "syzygy": syzygy}
    answer = []
    for k, kind in ((2, "anchored_rotation_free"), (3, "anchored_rotation_syzygy")):
        params = variables(k)
        section = [Poly.constant(k, 1), Poly.zero(k), params[0], params[1]]
        decode = [sum((a*f for a, f in zip(row, section)), Poly.zero(k)) for row in frame]
        native = ({"kind": "real", "dimension": 2} if k == 2 else
                  {"kind": "paraboloid", "equation": syzygy})
        answer.append(candidate(spec, kind, "invariant", native,
                                {"encode": [Rat(f) for f in (c, d, b)[:k]],
                                 "decode": [Rat(f) for f in decode]},
                                witness, 2, k, 1 if k == 2 else 2, 1, generator=j))
    return answer


def discover_foliations(spec):
    if spec.semantics != "states" or spec.equations or spec.inequalities:
        return []
    answer = []
    for law_id, law in spec.laws.items():
        if law.get("kind") != "conservation" or law["poly"].degree != 2:
            continue
        op = spec.operations[law["operation"]]
        if op.get("kind") != "vector_field" or lie_derivative(law["poly"], op["components"]):
            continue
        h, linear, _ = quadratic_matrix(law["poly"])
        if not determinant(h):
            continue
        center = matvec(inverse(h), [-c/2 for c in linear])
        frame, diagonal = diagonalize(h)
        constant = law["poly"].evaluate(center)
        inv = inverse(frame)
        encode = affine_polys([-v for v in matvec(inv, center)], inv)+[law["poly"]]
        decode = affine_polys(center, [row+[Q(0)] for row in frame])
        witness = {"law": law_id, "center": center, "frame": frame,
                   "diagonal": diagonal, "constant": constant}
        answer.append(candidate(spec, "quadratic_foliation", "quadratic",
                                {"kind": "quadratic_graph", "diagonal": diagonal, "constant": constant},
                                {"encode": [Rat(f) for f in encode], "decode": [Rat(f) for f in decode]},
                                witness, spec.n, spec.n+1, 2, 1,
                                identifier="quadratic_foliation:"+law_id))
    return answer


def cubic_obstruction(spec):
    if spec.semantics != "states" or spec.n != 2 or spec.inequalities or len(spec.equations) != 1:
        return None
    p = next(iter(spec.equations.values()))
    if p.degree != 3:
        return None
    for xi, yi in ((0, 1), (1, 0)):
        def exponent(x, y):
            v = [0, 0]
            v[xi], v[yi] = x, y
            return tuple(v)
        allowed = {exponent(i, 0) for i in range(4)} | {exponent(0, 2)}
        if not set(p.terms) <= allowed:
            continue
        coefficient = p.coefficient(exponent(0, 2))
        if not coefficient or not p.coefficient(exponent(3, 0)):
            continue
        f = [-p.coefficient(exponent(i, 0))/coefficient for i in range(4)]
        gcd, u, v = u_xgcd(f, u_derivative(f))
        if gcd != [Q(1)]:
            continue
        return serial({"id": "squarefree_cubic", "family": "rational", "kind": "squarefree_cubic",
                       "witness": {"x_index": xi, "y_index": yi, "f": f, "gcd_bezout": [u, v],
                                   "resultant": resultant(f, u_derivative(f))},
                       "statement": "No nonconstant rational parameterization over R(t), and therefore none over Q(t), exists."})
    return None


def curved_obstruction(spec, data):
    if data is None or spec.n < 2:
        return None
    mode, witness, _ = data
    claim = ("No finite-vertex convex hull equals this nonconvex positive-radius quadratic shell."
             if mode == "shell" else
             "No finite-vertex polytope or affine projection of any finite polyhedron equals this curved quadratic body.")
    return serial({"id": "curved_not_polyhedral", "family": "polytope", "kind": "curved_not_polyhedral",
                   "witness": witness, "statement": claim})


def scaling_obstruction(spec):
    if (spec.semantics != "orbits" or spec.equations or spec.inequalities or len(spec.symmetries) != 1
        or next(iter(spec.symmetries.values())).get("kind") != "positive_scaling"):
        return None
    return {"id": "scaling_nonseparation", "family": "invariant", "kind": "scaling_nonseparation",
            "witness": {"first": ["1"]+["0"]*(spec.n-1), "second": ["0"]*spec.n},
            "statement": "Every polynomial invariant is constant, but zero and a nonzero vector are different orbits; no polynomial invariant map separates all orbits."}


def dominates(first, second):
    keys = ("intrinsic_dimension", "algebraic_degree", "chart_count", "singularity_count")
    a, b = first["metrics"], second["metrics"]
    aa, bb = set(first["absorbed_laws_A"]), set(second["absorbed_laws_A"])
    weak = all(a[k] <= b[k] for k in keys) and aa >= bb
    strict = any(a[k] < b[k] for k in keys) or aa > bb
    return weak and strict


def pareto(carriers):
    return [c["id"] for c in carriers if not any(dominates(d, c) for d in carriers if d is not c)]


def discover(data):
    spec = Specification(data)
    carriers, obstructions = [], []
    qdata = quadratic_data(spec)
    if "affine" in spec.families:
        value = discover_affine(spec)
        if value is not None:
            carriers.append(value)
    if "rational" in spec.families:
        for value in (discover_graph(spec), discover_conic(spec, qdata)):
            if value is not None:
                carriers.append(value)
        value = cubic_obstruction(spec)
        if value is not None:
            obstructions.append(value)
    if "invariant" in spec.families:
        carriers.extend(discover_anchored(spec))
        value = scaling_obstruction(spec)
        if value is not None:
            obstructions.append(value)
    if "polytope" in spec.families:
        value = discover_polytope(spec)
        if value is not None:
            carriers.append(value)
        value = curved_obstruction(spec, qdata)
        if value is not None:
            obstructions.append(value)
    if "spectrahedral" in spec.families:
        value = discover_lmi(spec, qdata)
        if value is not None:
            carriers.append(value)
    if "quadratic" in spec.families:
        value = discover_quadratic(spec, qdata)
        if value is not None:
            carriers.append(value)
        carriers.extend(discover_foliations(spec))
    reports = {}
    for family in spec.families:
        if any(c["family"] == family for c in carriers):
            reports[family] = {"status": "WITNESS", "scope": "Exact full-domain witness in the declared production grammar; no claim of global family minimization."}
        elif any(c["family"] == family for c in obstructions):
            reports[family] = {"status": "OBSTRUCTED", "scope": "Only the precisely stated mathematical class in the obstruction certificate is ruled out."}
        else:
            reports[family] = {"status": "INCONCLUSIVE", "scope": "No production or obstruction was certified. This includes unsupported algebraic classes and exhausted bounded rational-point searches."}
    return {
        "schema": "q110.result.v1",
        "status": "CERTIFIED" if carriers else ("OBSTRUCTED" if obstructions else "INCONCLUSIVE"),
        "semantics": spec.semantics,
        "carriers": carriers, "obstructions": obstructions,
        "family_reports": reports, "pareto_frontier": pareto(carriers),
        "frontier_scope": "Exact non-dominance among all returned certified state carriers of the same declared semantic quotient; not a universal frontier over unrestricted maps.",
        "grammar": "q110.finite-productions.v1",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specification", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.specification.read_text(encoding="utf-8"))
        result = discover(data)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, "Invalid specification: " + str(exc) + "\n")
    text = json.dumps(result, indent=2, sort_keys=True)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
