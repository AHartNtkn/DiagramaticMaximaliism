"""Discover a two-layer mixed-product reading from rational multiplication laws.

The supported structural fields are Q and quadratic number fields.  No split,
field generator, or source basis is supplied to ``discover_split``.  All of them
are recovered from the multiplication table.  ``discover`` additionally verifies
that the mixed multiplication is a tensor-product isomorphism and constructs
the compressed faithful tensor action.  A failed structural test returns None;
the caller can always use the algebra's regular action.
"""

from dataclasses import dataclass
from math import isqrt

import sympy as sp

from core import json_matrix, matrix, check_action, action_certificate


class RecognitionFailure(ValueError):
    """An input does not pass the stated, sufficient structural criterion."""


def _require(condition, message):
    if not condition:
        raise RecognitionFailure(message)


def _flat(a):
    return sp.Matrix(list(a))


def _columns(columns, rows):
    return sp.Matrix.hstack(*columns) if columns else sp.zeros(rows, 0)


def _basis(a):
    return _columns(a.columnspace(), a.rows)


def _coordinate(basis, vector):
    try:
        result, parameters = basis.gauss_jordan_solve(sp.Matrix(vector))
    except ValueError as exc:
        raise RecognitionFailure("A required vector is outside its proposed span") from exc
    _require(parameters.rows == 0, "The proposed basis is not independent")
    return result


def _rational_square_root(value):
    value = sp.Rational(value)
    if value < 0:
        return None
    a, b = int(value.p), int(value.q)
    u, v = isqrt(a), isqrt(b)
    return sp.Rational(u, v) if u * u == a and v * v == b else None


def _quadratic_square_root(a, b, delta):
    """Return u,v in Q with (u+v*h)^2=a+b*h and h^2=delta."""
    a, b, delta = map(sp.Rational, (a, b, delta))
    if b == 0:
        u = _rational_square_root(a)
        if u is not None:
            return u, sp.S.Zero
        v = _rational_square_root(a / delta)
        if v is not None:
            return sp.S.Zero, v
        return None
    norm_root = _rational_square_root(a * a - delta * b * b)
    if norm_root is None:
        return None
    for sign in (1, -1):
        u = _rational_square_root((a + sign * norm_root) / 2)
        if u is not None and u != 0:
            v = b / (2 * u)
            if u * u + delta * v * v == a and 2 * u * v == b:
                return u, v
    return None


def _centroid(forms):
    """Solve T^t H_z in span(H_w); derive its action on the output space.

    This eliminates the output endomorphism before solving.  There are r^2
    unknowns and s*(r^2-s) rational linear equations.
    """
    r, s = forms[0].rows, len(forms)
    product = sp.Matrix([list(h) for h in forms])
    _require(product.rank() == s, "The displayed products do not span m^2")
    relations = product.nullspace()
    rows = []
    for h in forms:
        for relation in relations:
            relation_matrix = sp.Matrix(r, r, list(relation))
            rows.append(list(h * relation_matrix.T))
    equations = sp.Matrix(rows) if rows else sp.zeros(0, r * r)
    answers = [sp.Matrix(r, r, list(v)) for v in equations.nullspace()]
    pivots = list(product.rref()[1])
    selected_inverse = product[:, pivots].inv()
    output_answers = []
    for t in answers:
        q = sp.Matrix([list(t.T * h) for h in forms])
        d = q[:, pivots] * selected_inverse
        _require(q == d * product, "Centroid verification failed")
        output_answers.append(d)
    return answers, output_answers, equations.rows


def _skew_space(forms):
    r = forms[0].rows
    rows = []
    for h in forms:
        for i in range(r):
            for j in range(i, r):
                row = [sp.S.Zero] * (r * r)
                for k in range(r):
                    row[k * r + i] += h[k, j]
                    row[k * r + j] += h[i, k]
                rows.append(row)
    equations = sp.Matrix(rows)
    answers = [sp.Matrix(r, r, list(v)) for v in equations.nullspace()]
    return answers, equations.rows


def _field_basis(vectors, generator, degree):
    """Choose a K-basis by greedily adjoining complete rational K-orbits."""
    r = vectors.rows
    rational_columns, generators = [], []
    rank = 0
    for candidate in vectors.columnspace():
        if _columns(rational_columns + [candidate], r).rank() == rank:
            continue
        orbit = [candidate] if degree == 1 else [candidate, generator * candidate]
        new_rank = _columns(rational_columns + orbit, r).rank()
        _require(new_rank == rank + degree, "A proposed field orbit is dependent")
        rational_columns.extend(orbit)
        generators.append(candidate)
        rank = new_rank
    _require(rank == vectors.cols, "The eigenspace is not a vector space over K")
    return generators, _columns(rational_columns, r)


def _square_zero_layer(d):
    u, w = min(((u, (d + u - 1) // u) for u in range(1, d + 1)),
               key=lambda pair: (sum(pair), pair[0]))
    matrices = []
    for index in range(d):
        a = sp.zeros(u + w)
        a[u + index // u, index % u] = 1
        matrices.append(a)
    return u, w, matrices


@dataclass
class SplitReading:
    source_basis: sp.Matrix
    inverse_basis: sp.Matrix
    names: list
    field_degree: int
    field_delta: object
    field_generator: object
    output_field_generator: object
    centroid: list
    output_centroid: list
    splitter: sp.Matrix
    x_generators: list
    y_generators: list
    x_source: list
    y_source: list
    z_basis: sp.Matrix
    beta_xy: list
    forms: list
    quotient_lift: sp.Matrix
    metadata: dict

    def coordinates(self, source_vector):
        return self.inverse_basis * sp.Matrix(source_vector)

    def to_dict(self):
        return {
            "kind": "discovered_split_mixed",
            "names": self.names,
            "source_basis": json_matrix(self.source_basis),
            "inverse_basis": json_matrix(self.inverse_basis),
            "field_degree": self.field_degree,
            "field_delta": None if self.field_delta is None else str(self.field_delta),
            "field_generator_on_V": None if self.field_generator is None else json_matrix(self.field_generator),
            "field_generator_on_Z": None if self.output_field_generator is None else json_matrix(self.output_field_generator),
            "centroid": [json_matrix(a) for a in self.centroid],
            "centroid_on_Z": [json_matrix(a) for a in self.output_centroid],
            "quotient_lift_source": json_matrix(self.quotient_lift),
            "centroid_output_basis_source": json_matrix(self.z_basis),
            "splitter_on_V": json_matrix(self.splitter),
            "beta_xy_source": [[str(c) for c in vector] for vector in self.beta_xy],
            "metadata": self.metadata,
        }


@dataclass
class StructuredReading:
    split: SplitReading
    source_basis: sp.Matrix
    inverse_basis: sp.Matrix
    names: list
    structured_action: list
    action: list
    metadata: dict

    @property
    def field_generator(self):
        return self.split.field_generator

    @property
    def splitter(self):
        return self.split.splitter

    @property
    def centroid(self):
        return self.split.centroid

    def coordinates(self, source_vector):
        return self.inverse_basis * sp.Matrix(source_vector)

    def to_dict(self):
        result = self.split.to_dict()
        result.update({
            "kind": "discovered_field_tensor",
            "names": self.names,
            "source_basis": json_matrix(self.source_basis),
            "inverse_basis": json_matrix(self.inverse_basis),
            "action": [json_matrix(a) for a in self.action],
            "structured_action": [json_matrix(a) for a in self.structured_action],
            "metadata": self.metadata,
        })
        return result


def _discover_split(algebra):
    n = algebra.n
    _require(n >= 4, "The algebra has no nonzero mixed-product layer")
    regular = algebra.regular_action()
    traces = sp.Matrix([sp.trace(a) for a in regular])
    trace_form = sp.Matrix(n, n, lambda i, j: sum(
        algebra.table[i][j][k] * traces[k] for k in range(n)))
    radical = _columns(trace_form.nullspace(), n)
    _require(radical.cols == n - 1, "The residue algebra is not Q")
    products = [sp.Matrix(algebra.multiply(radical[:, i], radical[:, j]))
                for i in range(radical.cols) for j in range(i, radical.cols)]
    z_source = _basis(_columns(products, n))
    s = z_source.cols
    _require(s > 0, "The square of the radical is zero")
    for z in z_source.columnspace():
        for v in radical.columnspace():
            _require(sp.Matrix(algebra.multiply(z, v)) == sp.zeros(n, 1),
                     "The cube of the radical is nonzero")
    candidates = z_source.row_join(radical)
    pivots = candidates.rref()[1]
    v_source = _columns([candidates[:, i] for i in pivots if i >= s], n)
    r = v_source.cols
    _require(r > 0, "The radical has no degree-one directions")
    initial_basis = sp.Matrix(algebra.unit).row_join(v_source).row_join(z_source)
    _require(initial_basis.det() != 0, "The radical does not complement the unit")
    initial_inverse = initial_basis.inv()
    forms = [sp.zeros(r) for _ in range(s)]
    for i in range(r):
        for j in range(i, r):
            coordinates = initial_inverse * sp.Matrix(algebra.multiply(v_source[:, i], v_source[:, j]))
            _require(all(c == 0 for c in coordinates[:1 + r]), "m*m is not in m^2")
            for z in range(s):
                forms[z][i, j] = coordinates[1 + r + z]
                forms[z][j, i] = coordinates[1 + r + z]
    _require(sp.Matrix.vstack(*forms).rank() == r, "The annihilator of m is larger than m^2")
    centroid, output_centroid, centroid_equations = _centroid(forms)
    degree = len(centroid)
    _require(degree in (1, 2), "This executable supports centroid degree one or two")
    eye = sp.eye(r)
    delta, generator, output_generator = None, None, None
    if degree == 1:
        _require(centroid[0] == (sp.trace(centroid[0]) / r) * eye,
                 "The one-dimensional centroid is not the rational scalars")
    else:
        selected = next((i for i, c in enumerate(centroid)
                         if c != (sp.trace(c) / r) * eye), None)
        _require(selected is not None, "The centroid has no quadratic generator")
        scalar = sp.trace(centroid[selected]) / r
        generator = centroid[selected] - scalar * eye
        output_generator = output_centroid[selected] - scalar * sp.eye(s)
        square = generator * generator
        delta = sp.Rational(square[0, 0])
        _require(square == delta * eye and delta != 0,
                 "The centroid is not a quadratic etale algebra")
        _require(_rational_square_root(delta) is None,
                 "The centroid is split, rather than a quadratic field")
        # Q(i) is normalized to the literal reusable quarter-turn J^2=-I.
        if delta < 0:
            scale = _rational_square_root(-delta)
            if scale is not None:
                generator /= scale
                output_generator /= scale
                delta = sp.S.NegativeOne
        field_span = sp.Matrix.hstack(_flat(eye), _flat(generator))
        for c in centroid:
            _coordinate(field_span, _flat(c))
        _require(output_generator * output_generator == delta * sp.eye(s),
                 "The output field action has a different quadratic law")
    skew, skew_equations = _skew_space(forms)
    _require(len(skew) == degree, "The skew space has extra or missing directions")
    t = skew[0]
    if degree == 1:
        kappa = (t * t)[0, 0]
        _require(t * t == kappa * eye, "The splitter square is not scalar")
        root = _rational_square_root(kappa)
        _require(root is not None and root != 0, "The splitter does not split over Q")
        splitter = t / root
    else:
        field_span = sp.Matrix.hstack(_flat(eye), _flat(generator))
        kappa = _coordinate(field_span, _flat(t * t))
        square_root = _quadratic_square_root(kappa[0], kappa[1], delta)
        _require(square_root is not None, "The splitter square has no root in K")
        a, b = square_root
        norm = a * a - delta * b * b
        _require(norm != 0, "The selected skew map is zero")
        splitter = ((a * eye - b * generator) / norm) * t
    _require(splitter * splitter == eye, "The recovered splitter is not an involution")
    if degree == 2:
        _require(splitter * generator == generator * splitter,
                 "The recovered splitter is not K-linear")
    for h in forms:
        _require(splitter.T * h + h * splitter == sp.zeros(r), "The splitter is not skew")
    x_space = _columns((splitter - eye).nullspace(), r)
    y_space = _columns((splitter + eye).nullspace(), r)
    _require(x_space.cols > 0 and y_space.cols > 0, "One side of the split is zero")
    _require(x_space.cols + y_space.cols == r, "The splitter eigenspaces do not span V")
    x_generators, x_basis = _field_basis(x_space, generator, degree)
    y_generators, y_basis = _field_basis(y_space, generator, degree)
    p, q = len(x_generators), len(y_generators)
    x_source = [v_source * x for x in x_generators]
    y_source = [v_source * y for y in y_generators]
    expanded_x, expanded_y = v_source * x_basis, v_source * y_basis
    source_basis = sp.Matrix(algebra.unit).row_join(expanded_x).row_join(expanded_y).row_join(z_source)
    _require(source_basis.det() != 0, "The discovered source basis is singular")
    beta_xy = [sp.Matrix(algebra.multiply(x, y)) for x in x_source for y in y_source]
    mixed_columns = []
    for product in beta_xy:
        mixed_columns.append(product)
        if degree == 2:
            z_coordinates = _coordinate(z_source, product)
            mixed_columns.append(z_source * output_generator * z_coordinates)
    mixed_rank = _columns(mixed_columns, n).rank()
    _require(mixed_rank == s, "The proposed cross products do not generate m^2")
    names = ["1"]
    for group, count in (("x", p), ("y", q)):
        for i in range(count):
            names.append(f"{group}{i + 1}")
            if degree == 2:
                names.append(f"h*{group}{i + 1}")
    names += [f"z{i + 1}" for i in range(s)]
    metadata = {
        "source_dimension": n,
        "rational_degree_one_dimension": r,
        "rational_mixed_dimension": s,
        "field_degree": degree,
        "p": p,
        "q": q,
        "centroid_unknowns": r * r,
        "centroid_equations": centroid_equations,
        "skew_unknowns": r * r,
        "skew_equations": skew_equations,
        "mixed_relation_dimension_over_Q": degree * p * q - s,
        "mixed_is_tensor": s == degree * p * q,
        "source_basis_coefficients": n * n,
        "inverse_basis_coefficients": n * n,
        "regular_action_dimension": n,
    }
    return SplitReading(source_basis, source_basis.inv(), names, degree, delta,
                        generator, output_generator, centroid, output_centroid,
                        splitter, x_generators, y_generators, x_source, y_source,
                        z_source, beta_xy, forms, v_source, metadata)


def discover_split(algebra):
    """Recognize the certified split class; return None on a failed criterion."""
    try:
        return _discover_split(algebra)
    except RecognitionFailure:
        return None


def discover(algebra):
    """Recover a faithful compressed tensor action for the supported class."""
    split = discover_split(algebra)
    if split is None or not split.metadata["mixed_is_tensor"]:
        return None
    degree = split.field_degree
    p, q = split.metadata["p"], split.metadata["q"]
    ux, wx, ex = _square_zero_layer(p)
    uy, wy, ey = _square_zero_layer(q)
    dx, dy = ux + wx, uy + wy
    dimension = degree * dx * dy
    field_matrices = [sp.eye(degree)]
    if degree == 2:
        field_matrices.append(sp.Matrix([[0, split.field_delta], [1, 0]]))
    structured_action = [sp.eye(dimension)]
    names = ["1"]
    columns = [sp.Matrix(algebra.unit)]
    for group, elements, matrices, side in (
            ("x", split.x_source, ex, 0), ("y", split.y_source, ey, 1)):
        for i, (element, a) in enumerate(zip(elements, matrices)):
            rational_tensor = sp.kronecker_product(a, sp.eye(dy)) if side == 0 else sp.kronecker_product(sp.eye(dx), a)
            for k, field_matrix in enumerate(field_matrices):
                structured_action.append(sp.kronecker_product(rational_tensor, field_matrix))
                if k == 0:
                    columns.append(element)
                    names.append(f"{group}{i + 1}")
                else:
                    offset = 1 + (degree * p if side else 0) + degree * i + 1
                    columns.append(split.source_basis[:, offset])
                    names.append(f"h*{group}{i + 1}")
    for i in range(p):
        for j in range(q):
            product = sp.Matrix(algebra.multiply(split.x_source[i], split.y_source[j]))
            for k, field_matrix in enumerate(field_matrices):
                structured_action.append(sp.kronecker_product(sp.kronecker_product(ex[i], ey[j]), field_matrix))
                if k == 0:
                    columns.append(product)
                    names.append(f"x{i + 1}*y{j + 1}")
                else:
                    coefficients = _coordinate(split.z_basis, product)
                    columns.append(split.z_basis * split.output_field_generator * coefficients)
                    names.append(f"h*x{i + 1}*y{j + 1}")
    source_basis = _columns(columns, algebra.n)
    _require(source_basis.det() != 0, "The mixed tensor basis is singular")
    inverse = source_basis.inv()
    action = []
    for j in range(algebra.n):
        a = sp.zeros(dimension)
        for i, matrix in enumerate(structured_action):
            if inverse[i, j] != 0:
                a += inverse[i, j] * matrix
        action.append(a)
    metadata = dict(split.metadata)
    metadata.update({
        "action_dimension": dimension,
        "layer_dimensions_over_K": {"U_x": ux, "W_x": wx, "U_y": uy, "W_y": wy},
        "tensor_positions_over_K": dx * dy,
        "rational_coordinates_per_position": degree,
        "stored_action_coefficients_if_expanded": algebra.n * dimension * dimension,
        "stored_structured_action_coefficients_if_expanded": algebra.n * dimension * dimension,
        "action_nonzero_coefficients": sum(sum(c != 0 for c in a) for a in action),
        "structured_action_nonzero_coefficients": sum(sum(c != 0 for c in a) for a in structured_action),
    })
    return StructuredReading(split, source_basis, inverse, names,
                             structured_action, action, metadata)


def check_reading(algebra, certificate):
    """Check source-to-reading laws independently of the discovery procedure.

    This reads the proposed source basis and checks every layer product in the
    supplied source algebra.  For a tensor reading it also checks that the
    structured matrices have exactly the advertised elementary-arrow form.
    Thus a faithful matrix action with misleading labels does not pass.
    """
    algebra.validate()
    if hasattr(certificate, "to_dict"):
        certificate = certificate.to_dict()
    metadata = certificate["metadata"]
    kind = certificate.get("kind")
    if kind not in ("discovered_split_mixed", "discovered_field_tensor"):
        raise ValueError("Unknown structural reading")
    degree, p, q = (metadata["field_degree"], metadata["p"], metadata["q"])
    if type(degree) is not int or degree not in (1, 2) or type(p) is not int or type(q) is not int or min(p, q) < 1:
        raise ValueError("Invalid field degree or group dimensions")
    delta = None if degree == 1 else sp.Rational(certificate["field_delta"])
    if degree == 2 and (delta == 0 or _rational_square_root(delta) is not None):
        raise ValueError("The advertised quadratic algebra is not a field")
    n = algebra.n
    basis, inverse = matrix(certificate["source_basis"]), matrix(certificate["inverse_basis"])
    if basis.shape != (n, n) or inverse.shape != (n, n) or basis * inverse != sp.eye(n):
        raise ValueError("Invalid source-to-reading conversion")
    if basis[:, 0] != algebra.unit:
        raise ValueError("The first reading coordinate is not the supplied unit")
    first_y, first_z = 1 + degree * p, 1 + degree * (p + q)
    s = n - first_z
    if s <= 0 or metadata["rational_mixed_dimension"] != s:
        raise ValueError("Invalid mixed layer dimension")
    z_basis = basis[:, first_z:n]
    tensor = kind == "discovered_field_tensor"
    if tensor and s != degree * p * q:
        raise ValueError("The proposed mixed tensor has the wrong dimension")
    expected_names = ["1"]
    for group, count in (("x", p), ("y", q)):
        for index in range(count):
            expected_names.append(f"{group}{index + 1}")
            if degree == 2:
                expected_names.append(f"h*{group}{index + 1}")
    if tensor:
        for i in range(p):
            for j in range(q):
                expected_names.append(f"x{i + 1}*y{j + 1}")
                if degree == 2:
                    expected_names.append(f"h*x{i + 1}*y{j + 1}")
    else:
        expected_names += [f"z{i + 1}" for i in range(s)]
    if certificate.get("names") != expected_names:
        raise ValueError("A displayed direction label does not match its primitive role")
    advertised_cross = certificate.get("beta_xy_source", [])
    if len(advertised_cross) != p * q:
        raise ValueError("The cross-product transcript has the wrong length")
    for i in range(p):
        for j in range(q):
            actual = sp.Matrix(algebra.multiply(basis[:, 1 + degree * i], basis[:, first_y + degree * j]))
            if actual != sp.Matrix([sp.Rational(c) for c in advertised_cross[i * q + j]]):
                raise ValueError("A displayed cross product has false source readback")
    field_matrix = None if degree == 1 else sp.Matrix([[0, delta], [1, 0]])

    # The discovery transcript names the exact rational bases on which its
    # centroid and splitter matrices act.  Verify those maps as well as the
    # independently checked final primitive grammar below.
    r = degree * (p + q)
    quotient_lift = matrix(certificate["quotient_lift_source"])
    old_z_basis = matrix(certificate["centroid_output_basis_source"])
    if quotient_lift.shape != (n, r) or old_z_basis.shape != (n, s):
        raise ValueError("The centroid coordinate domains have wrong dimensions")
    old_basis = algebra.unit.row_join(quotient_lift).row_join(old_z_basis)
    if old_basis.det() == 0:
        raise ValueError("The centroid coordinate domains are not independent")
    old_inverse = old_basis.inv()
    forms = [sp.zeros(r) for _ in range(s)]
    for i in range(r):
        for j in range(i, r):
            value = old_inverse * algebra.multiply(quotient_lift[:, i], quotient_lift[:, j])
            if any(c != 0 for c in value[:1 + r]):
                raise ValueError("A centroid product leaves its declared mixed subspace")
            for z in range(s):
                forms[z][i, j] = forms[z][j, i] = value[1 + r + z]

    def check_centroid_pair(c, d):
        if c.shape != (r, r) or d.shape != (s, s):
            raise ValueError("A centroid matrix has the wrong dimension")
        for z, h in enumerate(forms):
            image = sum((d[z, w] * forms[w] for w in range(s)), sp.zeros(r))
            if c.T * h != image or h * c != image:
                raise ValueError("A displayed centroid map violates a source product")

    centroid = [matrix(c) for c in certificate["centroid"]]
    output_centroid = [matrix(c) for c in certificate["centroid_on_Z"]]
    if len(centroid) != degree or len(output_centroid) != degree or sp.Matrix.hstack(*[_flat(c) for c in centroid]).rank() != degree:
        raise ValueError("The displayed centroid basis has the wrong rank")
    for c, d in zip(centroid, output_centroid):
        check_centroid_pair(c, d)
    raw_splitter = matrix(certificate["splitter_on_V"])
    if raw_splitter.shape != (r, r) or raw_splitter * raw_splitter != sp.eye(r):
        raise ValueError("The displayed splitter is not an involution")
    if any(raw_splitter.T * h + h * raw_splitter != sp.zeros(r) for h in forms):
        raise ValueError("The displayed splitter violates a source product")
    for i in range(1, first_z):
        coordinates = old_inverse * basis[:, i]
        v = coordinates[1:1 + r, 0]
        sign = 1 if i < first_y else -1
        if coordinates[0] != 0 or raw_splitter * v != sign * v:
            raise ValueError("A reading direction is assigned to the wrong splitter eigenspace")
    if degree == 2:
        raw_field = matrix(certificate["field_generator_on_V"])
        raw_z_field = matrix(certificate["field_generator_on_Z"])
        check_centroid_pair(raw_field, raw_z_field)
        if raw_field * raw_field != delta * sp.eye(r) or raw_z_field * raw_z_field != delta * sp.eye(s):
            raise ValueError("The displayed field generator has a false square law")
        for i in range(1, first_z, degree):
            v = (old_inverse * basis[:, i])[1:1 + r, 0]
            if quotient_lift * raw_field * v != basis[:, i + 1]:
                raise ValueError("An h-labelled direction has false source coordinates")
        if tensor:
            z_field = sp.kronecker_product(sp.eye(p * q), field_matrix)
        else:
            z_field = matrix(certificate["field_generator_on_Z"])
        if z_field.shape != (s, s) or z_field * z_field != delta * sp.eye(s):
            raise ValueError("Invalid field multiplication on the mixed layer")
    products_checked = 0
    for i in range(1, n):
        for j in range(i, n):
            product = sp.Matrix(algebra.multiply(basis[:, i], basis[:, j]))
            if i >= first_z or j >= first_z or (i < first_y and j < first_y) or (first_y <= i < first_z and first_y <= j < first_z):
                expected = sp.zeros(n, 1)
            else:
                ix, kx = divmod(i - 1, degree)
                jy, ky = divmod(j - first_y, degree)
                if tensor:
                    index = degree * (ix * q + jy)
                    if kx == 0 and ky == 0:
                        expected = z_basis[:, index]
                    elif kx != ky:
                        expected = z_basis[:, index + 1]
                    else:
                        expected = delta * z_basis[:, index]
                else:
                    base_product = sp.Matrix(algebra.multiply(basis[:, 1 + degree * ix], basis[:, first_y + degree * jy]))
                    z_coefficients = _coordinate(z_basis, base_product)
                    if kx != ky:
                        z_coefficients = z_field * z_coefficients
                    elif kx == 1:
                        z_coefficients = delta * z_coefficients
                    expected = z_basis * z_coefficients
            if product != expected:
                raise ValueError(f"False visible multiplication rule at reading coordinates ({i},{j})")
            products_checked += 1
    result = {"valid": True, "kind": kind, "source_dimension": n,
              "field_degree": degree, "p": p, "q": q,
              "reading_products_checked": products_checked}
    if tensor:
        ux, wx, ex = _square_zero_layer(p)
        uy, wy, ey = _square_zero_layer(q)
        dx, dy = ux + wx, uy + wy
        d = degree * dx * dy
        field_matrices = [sp.eye(degree)] + ([] if degree == 1 else [field_matrix])
        expected_actions = [sp.eye(d)]
        for a in ex:
            expected_actions += [sp.kronecker_product(sp.kronecker_product(a, sp.eye(dy)), f) for f in field_matrices]
        for a in ey:
            expected_actions += [sp.kronecker_product(sp.kronecker_product(sp.eye(dx), a), f) for f in field_matrices]
        for a in ex:
            for b in ey:
                expected_actions += [sp.kronecker_product(sp.kronecker_product(a, b), f) for f in field_matrices]
        advertised = [matrix(a) for a in certificate["structured_action"]]
        if advertised != expected_actions:
            raise ValueError("The structured arrows do not implement their stated primitive rules")
        source_actions = [sum((inverse[i, j] * expected_actions[i] for i in range(n)), sp.zeros(d)) for j in range(n)]
        if source_actions != [matrix(a) for a in certificate["action"]]:
            raise ValueError("The advertised source action disagrees with source-to-mark translation")
        result["action"] = check_action(algebra, action_certificate(algebra, source_actions, "checked structural reading"))
    return result
