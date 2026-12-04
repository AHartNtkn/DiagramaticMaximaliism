"""Certified probe repair for a discovered split two-step rational algebra.

The input split P is already a source-coordinate certificate: its columns are
1, a basis of X, a basis of Y, and a basis of Z, with X^2=Y^2=0, XY=Z,
and (X+Y+Z)Z=0.  This module verifies that certificate; it does not assume
that labels or the supplied basis reveal the split.

Every mixed response matrix is read by a contraction probe

    B_r = Q 1 + Q^r e + Q^r f + Q z,   e_i f_j = delta_ij z.

Source directions map to vectors on the e and f layers.  A composition is their
dot product at z, including all rational signs and cancellations.  Rank one
recovers a scalar square.  The same rule is reused for every operation/query.
"""

from __future__ import annotations

from typing import Any, Sequence

import sympy as S

from core import (
    Algebra, action_certificate, check_action, column, compile_input,
    coordinates, flatten, json_matrix, json_vector, linear_combination, matrix,
)


def _split_data(algebra: Algebra, p: S.Matrix, nx: int, ny: int, nz: int) -> list[S.Matrix]:
    """Verify a split certificate and return the dual mixed-product matrices."""
    if any(not isinstance(d, int) or d < 0 for d in (nx, ny, nz)):
        raise ValueError("Split dimensions must be nonnegative integers")
    n = algebra.n
    if n != 1 + nx + ny + nz or p.shape != (n, n) or p.det() == 0:
        raise ValueError("Split basis must be invertible with the declared dimensions")
    if p.col(0) != algebra.unit:
        raise ValueError("The first split vector must be the source identity")
    inverse = p.inv()
    products = [[inverse * algebra.multiply(p.col(i), p.col(j)) for j in range(n)] for i in range(n)]
    x_indices = range(1, 1 + nx)
    y_indices = range(1 + nx, 1 + nx + ny)
    z_indices = range(1 + nx + ny, n)
    zero = S.zeros(n, 1)
    for i in x_indices:
        for j in x_indices:
            if products[i][j] != zero:
                raise ValueError("The proposed X subspace is not square-zero")
    for i in y_indices:
        for j in y_indices:
            if products[i][j] != zero:
                raise ValueError("The proposed Y subspace is not square-zero")
    for i in range(1, n):
        for j in z_indices:
            if products[i][j] != zero:
                raise ValueError("The proposed Z is not annihilated by the radical")
    dual = [S.zeros(nx, ny) for _ in range(nz)]
    cross_columns = []
    for i in range(nx):
        for j in range(ny):
            value = products[1+i][1+nx+j]
            if any(value[k] != 0 for k in range(1 + nx + ny)):
                raise ValueError("A mixed product is outside the proposed Z")
            tail = value[1+nx+ny:, :]
            cross_columns.append(tail)
            for ell in range(nz):
                dual[ell][i, j] = tail[ell]
    cross = S.Matrix.hstack(*cross_columns) if cross_columns else S.zeros(nz, 0)
    if cross.rank() != nz:
        raise ValueError("The proposed Z is larger than the mixed-product span")
    return dual


def contraction_algebra(rank: int) -> Algebra:
    """The exact universal dot-product probe B_rank, rank >= 1."""
    if not isinstance(rank, int) or rank < 1:
        raise ValueError("A contraction rank must be a positive integer")
    names = ["1", *[f"e{i+1}" for i in range(rank)], *[f"f{i+1}" for i in range(rank)], "z"]
    n = 2 * rank + 2
    table = [[[0] * n for _ in range(n)] for _ in range(n)]
    for i in range(n):
        table[0][i][i] = table[i][0][i] = 1
    for i in range(rank):
        table[1+i][1+rank+i][-1] = 1
        table[1+rank+i][1+i][-1] = 1
    result = Algebra(names, table, [1] + [0] * (n - 1))
    result.validate()
    return result


def first_order_algebra() -> Algebra:
    return Algebra(["1", "epsilon"], [[[1,0],[0,1]], [[0,1],[0,0]]], [1,0])


def rank_factor(value: S.MatrixBase) -> tuple[S.Matrix, S.Matrix]:
    """Produce C,F with value=C F, C full column rank and F full row rank."""
    value = matrix(value)
    pivots = value.rref()[1]
    r = len(pivots)
    if not r:
        return S.zeros(value.rows, 0), S.zeros(0, value.cols)
    c = value[:, list(pivots)]
    f = S.Matrix.hstack(*(coordinates(c, value.col(j)) for j in range(value.cols)))
    if c * f != value or c.rank() != r or f.rank() != r:
        raise ValueError("Internal exact rank factorization failed")
    return c, f


def rank_one_hyperplane(dual: Sequence[S.MatrixBase]) -> list[tuple[S.Matrix, S.Matrix, S.Matrix]]:
    """Construct a rank-one basis of a full matrix space or one hyperplane.

    Returns triples (M,a,b), with M=a*b.T.  For a nonzero annihilating relation R,
    test a=e_i, a=e_i+e_j, and a basis of ker(R.T).  For each a use a basis of
    ker(a.T R) for b.  These candidates span R-perp over Q.  The final rank check
    certifies success and makes this routine safe to call outside that promise.
    """
    dual = [matrix(m) for m in dual]
    if not dual:
        return []
    nx, ny = dual[0].shape
    columns = S.Matrix.hstack(*(flatten(m) for m in dual))
    if columns.rank() != len(dual):
        raise ValueError("Dual mixed matrices must be independent")
    relations = columns.T.nullspace()
    candidates: list[tuple[S.Matrix, S.Matrix, S.Matrix]] = []
    if not relations:
        for i in range(nx):
            for j in range(ny):
                a, b = S.eye(nx).col(i), S.eye(ny).col(j)
                candidates.append((a*b.T, a, b))
    elif len(relations) == 1:
        relation = S.Matrix(nx, ny, list(relations[0]))
        lefts = [S.eye(nx).col(i) for i in range(nx)]
        lefts += [S.eye(nx).col(i) + S.eye(nx).col(j) for i in range(nx) for j in range(i+1,nx)]
        lefts += relation.T.nullspace()
        for a in lefts:
            for b in (a.T * relation).nullspace():
                candidates.append((a*b.T, a, b))
    else:
        raise ValueError("Constructive rank-one routine supports codimension at most one")
    basis: list[tuple[S.Matrix, S.Matrix, S.Matrix]] = []
    span = S.zeros(nx * ny, 0)
    for m, a, b in candidates:
        # Also checks membership, not just a vanishing candidate relation.
        coordinates(columns, flatten(m))
        new = span.row_join(flatten(m))
        if new.rank() > span.cols:
            basis.append((m, a, b))
            span = new
        if span.cols == len(dual):
            return basis
    if span.cols != len(dual):
        raise ValueError("The candidate scalar squares do not span the mixed responses")
    return basis


def _split_probe_map(nx: int, ny: int, nz: int, c: S.MatrixBase,
                     f: S.MatrixBase, functional: S.MatrixBase) -> S.Matrix:
    r = c.cols
    if c.rows != nx or f.shape != (r, ny) or functional.shape != (nz, 1):
        raise ValueError("Rank-factor dimensions do not match the source split")
    result = S.zeros(2*r+2, 1+nx+ny+nz)
    result[0,0] = 1
    result[1:1+r, 1:1+nx] = c.T
    result[1+r:1+2*r, 1+nx:1+nx+ny] = f
    result[-1:, 1+nx+ny:] = functional.T
    return result


def _assemble_action(algebra: Algebra, probes: Sequence[dict[str, Any]]) -> list[S.Matrix]:
    maps = [matrix(probe["source_map"]) for probe in probes]
    targets = [compile_input(probe["target_algebra"]) for probe in probes]
    target_actions = [target.regular_action() for target in targets]
    return [S.diag(*(linear_combination(source_map.col(i), action, target.n)
                     for source_map, action, target in zip(maps, target_actions, targets)))
            for i in range(algebra.n)]


def build_split_probes(algebra: Algebra, source_basis: Any, nx: int, ny: int, nz: int,
                       strategy: str = "auto") -> dict[str, Any]:
    """Build a universally separating family of mixed and first-order probes.

    auto: scalar squares when the mixed response space has codimension <= 1,
          otherwise independent higher-rank contractions.
    rank_one: require the constructive scalar-square criterion.
    contraction: factor each dual mixed response matrix independently.

    This is a guaranteed repair for every *verified split* two-step algebra.
    It makes no claim that this direct sum has minimum faithful dimension.
    """
    algebra.validate()
    p = matrix(source_basis)
    dual = _split_data(algebra, p, nx, ny, nz)
    inverse = p.inv()
    dual_columns = S.Matrix.hstack(*(flatten(m) for m in dual)) if dual else S.zeros(nx*ny, 0)
    if strategy not in ("auto", "rank_one", "contraction"):
        raise ValueError("Unknown probe strategy")
    use_rank_one = (strategy == "rank_one" or (strategy == "auto" and nz > 0 and nx*ny-nz <= 1))
    factors: list[tuple[S.Matrix, S.Matrix, S.Matrix, str]] = []
    if use_rank_one:
        for m, a, b in rank_one_hyperplane(dual):
            functional = coordinates(dual_columns, flatten(m))
            factors.append((a, b.T, functional, "scalar_square"))
    else:
        for ell, m in enumerate(dual):
            c, f = rank_factor(m)
            factors.append((c, f, S.eye(nz).col(ell), "contraction"))
    probes: list[dict[str, Any]] = []
    joint = S.zeros(0, algebra.n)
    for c, f, functional, kind in factors:
        target = contraction_algebra(c.cols)
        split_map = _split_probe_map(nx, ny, nz, c, f, functional)
        source_map = split_map * inverse
        probes.append({"kind": kind, "rank": c.cols,
                       "C": json_matrix(c), "F": json_matrix(f),
                       "mixed_functional": json_vector(functional),
                       "mixed_response_matrix": json_matrix(c*f),
                       "target_algebra": target.to_dict(False),
                       "split_map": json_matrix(split_map), "source_map": json_matrix(source_map)})
        joint = joint.col_join(source_map)
    # A constant-only source still needs its scalar evaluation.
    if not probes:
        target = Algebra(["1"], [[[1]]], [1])
        split_map = S.zeros(1, algebra.n)
        split_map[0,0] = 1
        source_map = split_map * inverse
        probes.append({"kind": "scalar", "target_algebra": target.to_dict(False),
                       "split_map": json_matrix(split_map), "source_map": json_matrix(source_map)})
        joint = source_map
    joint_rank = joint.rank()
    for index in range(1, 1+nx+ny):
        if joint_rank == algebra.n:
            break
        split_map = S.zeros(2, algebra.n)
        split_map[0,0] = 1
        split_map[1,index] = 1
        source_map = split_map * inverse
        new = joint.col_join(source_map)
        new_rank = new.rank()
        if new_rank > joint_rank:
            target = first_order_algebra()
            probes.append({"kind": "first_order", "linear_index": index,
                           "target_algebra": target.to_dict(False),
                           "split_map": json_matrix(split_map), "source_map": json_matrix(source_map)})
            joint, joint_rank = new, new_rank
    if joint_rank != algebra.n:
        raise ValueError("Probe family did not separate every source operation")
    selected_rows = list(joint.T.rref()[1])
    selector = S.zeros(algebra.n, joint.rows)
    for i, j in enumerate(selected_rows):
        selector[i,j] = 1
    readback = (selector * joint).inv() * selector
    action = _assemble_action(algebra, probes)
    certificate = {"format": "operation-probes-split-probes-v1",
                   "source_basis": json_matrix(p), "nx": nx, "ny": ny, "nz": nz,
                   "dual_matrices": [json_matrix(m) for m in dual], "probes": probes,
                   "readback_matrix": json_matrix(readback),
                   "action": action_certificate(algebra, action, "split contraction probes")}
    check_split_probes(algebra, certificate)
    return certificate


def check_split_probes(algebra: Algebra, certificate: dict[str, Any]) -> dict[str, Any]:
    """Check all maps, split laws, factors, injectivity, and assembled matrices.

    This routine never runs rank-one discovery or searches for a faithful action.
    It verifies the producer's finite algebraic certificate directly.
    """
    algebra.validate()
    if certificate.get("format") != "operation-probes-split-probes-v1":
        raise ValueError("Unknown split-probe certificate format")
    nx, ny, nz = (certificate[key] for key in ("nx", "ny", "nz"))
    p = matrix(certificate["source_basis"])
    dual = _split_data(algebra, p, nx, ny, nz)
    if certificate["dual_matrices"] != [json_matrix(m) for m in dual]:
        raise ValueError("Incorrect source-coordinate mixed response matrices")
    inverse = p.inv()
    probes = certificate["probes"]
    joint = S.zeros(0, algebra.n)
    mixed_columns = S.zeros(nx*ny, 0)
    dimensions = []
    for probe in probes:
        target = compile_input(probe["target_algebra"])
        split_map, source_map = matrix(probe["split_map"]), matrix(probe["source_map"])
        if split_map.shape != (target.n, algebra.n) or source_map.shape != split_map.shape:
            raise ValueError("Probe map has the wrong source or target dimension")
        kind = probe["kind"]
        if kind in ("scalar_square", "contraction"):
            r = probe["rank"]
            if kind == "scalar_square" and r != 1:
                raise ValueError("A scalar square must have rank one")
            expected_target = contraction_algebra(r)
            c, f = matrix(probe["C"]), matrix(probe["F"])
            functional = column(probe["mixed_functional"], nz)
            if c.cols != r or c.rank() != r or f.rank() != r:
                raise ValueError("The stated factorization rank is incorrect")
            expected_mixed = S.zeros(nx, ny)
            for coefficient, m in zip(functional, dual):
                expected_mixed += coefficient*m
            if c*f != expected_mixed or probe["mixed_response_matrix"] != json_matrix(expected_mixed):
                raise ValueError("Rank factor does not respect the coupled mixed relations")
            expected_map = _split_probe_map(nx, ny, nz, c, f, functional)
            mixed_columns = mixed_columns.row_join(flatten(expected_mixed))
        elif kind == "first_order":
            index = probe["linear_index"]
            if not isinstance(index, int) or not 1 <= index < 1+nx+ny:
                raise ValueError("First-order probe must select a degree-one direction")
            expected_target = first_order_algebra()
            expected_map = S.zeros(2, algebra.n)
            expected_map[0,0] = expected_map[1,index] = 1
        elif kind == "scalar":
            expected_target = Algebra(["1"], [[[1]]], [1])
            expected_map = S.zeros(1, algebra.n)
            expected_map[0,0] = 1
        else:
            raise ValueError("Unknown primitive probe reading")
        if target.to_dict(False) != expected_target.to_dict(False) or split_map != expected_map:
            raise ValueError("Displayed primitive does not match the certified probe")
        if source_map != split_map * inverse:
            raise ValueError("Incorrect translation from source coordinates to probe marks")
        if source_map * algebra.unit != target.unit:
            raise ValueError("Probe does not preserve identity")
        for i in range(algebra.n):
            for j in range(algebra.n):
                if source_map * column(algebra.table[i][j]) != target.multiply(source_map.col(i), source_map.col(j)):
                    raise ValueError(f"Probe does not preserve source product ({i},{j})")
        joint = joint.col_join(source_map)
        dimensions.append(target.n)
    if joint.rank() != algebra.n or mixed_columns.rank() != nz:
        raise ValueError("Certified probes do not jointly separate the source")
    readback = matrix(certificate["readback_matrix"])
    if readback.shape != (algebra.n, joint.rows) or readback * joint != S.eye(algebra.n):
        raise ValueError("The source readback matrix is not a left inverse of the probe maps")
    expected_action = _assemble_action(algebra, probes)
    if certificate["action"]["basis_matrices"] != [json_matrix(m) for m in expected_action]:
        raise ValueError("Displayed action differs from the direct sum of certified probes")
    result = check_action(algebra, certificate["action"])
    return {**result, "probe_count": len(probes), "mixed_probe_count": mixed_columns.cols,
            "probe_dimensions": dimensions, "mixed_span_rank": mixed_columns.rank(),
            "joint_source_rank": joint.rank(),
            "source_map_coefficients": sum(len(row) for probe in probes for row in probe["source_map"]),
            "nonzero_source_map_coefficients": sum(c != "0" for probe in probes for row in probe["source_map"] for c in row),
            "readback_coefficients": readback.rows * readback.cols,
            "nonzero_readback_coefficients": sum(c != 0 for c in readback)}


def read_probe_product(probe: dict[str, Any], left: Sequence[Any], right: Sequence[Any]) -> dict[str, Any]:
    """Give the signed path contributions for two newly queried source elements."""
    source_map = matrix(probe["source_map"])
    a, b = source_map * column(left, source_map.cols), source_map * column(right, source_map.cols)
    result = {"left_marks": json_vector(a), "right_marks": json_vector(b)}
    if probe["kind"] in ("scalar_square", "contraction"):
        r = probe["rank"]
        forward = [a[1+i]*b[1+r+i] for i in range(r)]
        reverse = [a[1+r+i]*b[1+i] for i in range(r)]
        scalar_terms = [a[0]*b[-1], b[0]*a[-1]]
        product = [a[0]*b[0]] + [a[0]*b[i]+b[0]*a[i] for i in range(1,1+2*r)] + [sum(forward+reverse+scalar_terms)]
        result.update(forward_path_contributions=json_vector(forward),
                      reverse_path_contributions=json_vector(reverse),
                      scalar_terminal_contributions=json_vector(scalar_terms),
                      terminal_sum=str(sum(forward+reverse+scalar_terms)),
                      product_marks=json_vector(product))
    elif probe["kind"] == "first_order":
        result["product_marks"] = json_vector([a[0]*b[0],a[0]*b[1]+b[0]*a[1]])
    elif probe["kind"] == "scalar":
        result["product_marks"] = json_vector([a[0]*b[0]])
    else:
        raise ValueError("Unknown primitive probe reading")
    return result


def read_split_composition(algebra: Algebra, certificate: dict[str, Any],
                           left: Any, right: Any) -> dict[str, Any]:
    """Compose newly supplied operations by the certified visible primitive.

    Once the certificate is checked, this calculation uses source-to-mark maps,
    scalar/radical layer arithmetic, signed dot products, and the recorded left
    inverse.  It does not look up any source structure constant or multiply the
    full action matrices.
    """
    a, b = algebra.vector(left), algebra.vector(right)
    readings = [read_probe_product(probe,a,b) for probe in certificate["probes"]]
    marks = column([coefficient for reading in readings for coefficient in reading["product_marks"]])
    source_product = matrix(certificate["readback_matrix"]) * marks
    return {"source_left": json_vector(a), "source_right": json_vector(b),
            "probe_readings": readings, "source_product": json_vector(source_product),
            "source_readback": algebra.readback(source_product)}
