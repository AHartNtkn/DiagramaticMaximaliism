"""Independent verification of convex and rational-curve certificates.

The verifier imports checker arithmetic only.  It verifies elimination by
evaluating Sylvester determinants at a proven sufficient number of rational
points, independently of the synthesis engine's polynomial Bareiss algorithm.
"""
from fractions import Fraction
from math import comb

try:
    from .checker_math import (need, q, up, ua, us, um, ud, ug, ue, diff,
                               matrix_rank, number_parser, RootField,
                               mterms, ma, ms, mm, mp, mderivative, meval)
except ImportError:
    from checker_math import (need, q, up, ua, us, um, ud, ug, ue, diff,
                              matrix_rank, number_parser, RootField,
                              mterms, ma, ms, mm, mp, mderivative, meval)


def _certificate(spec, result, kind):
    need(spec["kind"] == kind and result["kind"] == kind and result["status"] == "CERTIFIED", "incorrect repair result kind or status")
    c = result["certificate"]
    need(c["coordinates"] == spec["coordinates"], "coordinate names differ from the request")
    names = c["coordinates"]
    need(isinstance(names, list) and names and len(set(names)) == len(names)
         and all(isinstance(x, str) and x for x in names), "invalid coordinates")
    return c


def check_convex(spec, result):
    c = _certificate(spec, result, "convex_repair")
    number = number_parser(spec)
    n = len(c["coordinates"])
    need(("field" in spec) == ("field" in c), "coefficient field was changed")
    if "field" in spec:
        original, declared = RootField(spec["field"]), RootField(c["field"])
        need(original.p == declared.p and original.lo == declared.lo and original.hi == declared.hi, "different selected algebraic root")
    center = list(map(number, c["center"]))
    need(center == list(map(number, spec["center"])) and len(center) == n, "center differs")
    need(len(c["constraints"]) == len(spec["constraints"]) > 0, "constraint list differs")
    radius = q(c["inradius"]["radius"])
    need(radius > 0 and c["inradius"]["norm"] == "euclidean", "invalid rational interior radius")
    need(len(c["inradius"]["residuals"]) == len(c["constraints"]), "missing interior residual")
    for index, (input_row, row) in enumerate(zip(spec["constraints"], c["constraints"])):
        matrix = [[number(x) for x in r] for r in row["quadratic"]]
        linear, constant = list(map(number, row["linear"])), number(row["constant"])
        need(matrix == [[number(x) for x in r] for r in input_row["quadratic"]]
             and linear == list(map(number, input_row["linear"])) and constant == number(input_row["constant"]), "inequality differs from input")
        need(len(matrix) == n and all(len(r) == n for r in matrix) and len(linear) == n, "invalid inequality dimensions")
        need(all(matrix[i][j] == matrix[j][i] for i in range(n) for j in range(n)), "nonsymmetric quadratic")
        lower = [[number(x) for x in r] for r in row["ldl"]["lower"]]
        diagonal = list(map(number, row["ldl"]["diagonal"]))
        need(len(lower) == n and all(len(r) == n for r in lower) and len(diagonal) == n, "invalid factor dimensions")
        need(all(diagonal[i] >= 0 and lower[i][i] == 1 for i in range(n)), "negative quadratic factor")
        need(all(not lower[i][j] for i in range(n) for j in range(i + 1, n)), "factor is not lower triangular")
        need(all(matrix[i][j] == sum(lower[i][k] * diagonal[k] * lower[j][k] for k in range(n))
                 for i in range(n) for j in range(n)), "quadratic factorization identity fails")
        slack = -(constant + sum(linear[i] * center[i] for i in range(n))
                  + sum(center[i] * matrix[i][j] * center[j] for i in range(n) for j in range(n)))
        gradient = [linear[i] + 2 * sum(matrix[i][j] * center[j] for j in range(n)) for i in range(n)]
        need(slack > 0 and slack == number(row["slack"]) and gradient == list(map(number, row["gradient"])), "center strictness or expansion fails")
        gl1, hl1 = sum(abs(x) for x in gradient), sum(abs(x) for r in matrix for x in r)
        need(gl1 == number(row["gradient_l1"]) and hl1 == number(row["quadratic_l1"]), "incorrect norm bounds")
        residual = slack - radius * gl1 - radius * radius * hl1
        need(residual == number(c["inradius"]["residuals"][index]) and residual >= slack / 2, "interior margin inequality fails")
    need(c["inradius"]["bound"] == "q_i(center+h)<=-slack_i+gradient_l1_i*r+quadratic_l1_i*r^2", "unrecognized margin theorem")
    need(c["retraction"] == {
        "rule": "radial_max_gauge", "direction": "v=x-center", "A": "v^T*Q_i*v", "B": "gradient_i^T*v", "s": "slack_i",
        "gauge_equation": "s*g^2-B*g-A=0", "root_choice": "largest_nonnegative",
        "gauge_formula": "(B+sqrt(B^2+4*s*A))/(2*s)", "scale": "max(1,g_1(v),...,g_m(v))",
        "map": "center+v/scale", "unbounded_ray_gauge": "0_when_A=0_and_B<=0"}, "unrecognized radial theorem")
    need(c["seams"] == {"rule": "max_agreement", "identities": "g_i=g_j>=1_implies_v/g_i=v/g_j"}, "unrecognized seam rule")
    need(c["reach"] == {"closed_convex_set": "infinite", "boundary": "not_claimed", "metric_projection_identity": "not_claimed"}, "unsupported reach or projection claim")


def _power(p, exponent):
    value = [Fraction(1)]
    for unused in range(exponent):
        value = um(value, p)
    return value


def _fraction(n, d):
    n, d = up(n), up(d)
    need(any(d), "zero rational-function denominator")
    common = ug(n, d)
    n, d = ud(n, common)[0], ud(d, common)[0]
    scale = d[-1]
    return [v / scale for v in n], [v / scale for v in d]


def _derivative(function):
    n, d = function
    return _fraction(us(um(diff(n), d), um(n, diff(d))), um(d, d))


def _value(function, t):
    return ue(function[0], t) / ue(function[1], t)


def _substitute(polynomial, functions):
    # Accumulate rational functions term by term; no solver common-denominator
    # construction is imported or assumed.
    total_n, total_d = [Fraction(0)], [Fraction(1)]
    for powers, scalar in polynomial.items():
        n, d = [scalar], [Fraction(1)]
        for exponent, function in zip(powers, functions):
            n, d = um(n, _power(function[0], exponent)), um(d, _power(function[1], exponent))
        total_n, total_d = _fraction(ua(um(total_n, d), um(n, total_d)), um(total_d, d))
    return total_n, total_d


def _sturm(p):
    p = up(p)
    need(any(p), "zero polynomial has infinitely many roots")
    p = ud(p, ug(p, diff(p)))[0]
    chain = [p]
    if len(p) > 1:
        chain.append(diff(p))
    while len(chain) > 1:
        rem = ud(chain[-2], chain[-1])[1]
        if not any(rem):
            break
        chain.append([-v for v in rem])
    return chain


def _variation(chain, direction):
    signs = [(1 if p[-1] > 0 else -1) * direction ** (len(p) - 1) for p in chain]
    return sum(left != right for left, right in zip(signs, signs[1:]))


def _root_list(p, roots):
    p = up(p)
    need(any(p), "zero event polynomial")
    remainder = ud(p, ug(p, diff(p)))[0]
    need(roots == sorted(set(roots)), "event roots are not distinct and sorted")
    for root in roots:
        remainder, residual = ud(remainder, [-root, Fraction(1)])
        need(not any(residual), "claimed rational event is not a root")
    chain = _sturm(remainder)
    need(_variation(chain, -1) == _variation(chain, 1), "unlisted real event root")
    return remainder, chain


def _roots(p, cert):
    p = up(p)
    need(up(cert["polynomial"]) == p, "event polynomial differs")
    squarefree = ud(p, ug(p, diff(p)))[0]
    need(up(cert["squarefree"]) == squarefree, "incorrect squarefree polynomial")
    roots = list(map(q, cert["rational_roots"]))
    remainder, chain = _root_list(p, roots)
    need(up(cert["remaining"]) == remainder, "incorrect remaining root factor")
    need([up(v) for v in cert["sturm_chain"]] == chain, "Sturm remainder sequence differs")
    variations = [_variation(chain, -1), _variation(chain, 1)]
    need(cert["variations_at_infinity"] == variations and cert["unresolved_real_root_count"] == 0, "real-root count differs")
    return roots


def _determinant(rows):
    matrix = [list(row) for row in rows]
    value = Fraction(1)
    for col in range(len(matrix)):
        pivot = next((r for r in range(col, len(matrix)) if matrix[r][col]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != col:
            matrix[pivot], matrix[col] = matrix[col], matrix[pivot]
            value = -value
        diagonal = matrix[col][col]
        value *= diagonal
        for r in range(col + 1, len(matrix)):
            ratio = matrix[r][col] / diagonal
            for j in range(col + 1, len(matrix)):
                matrix[r][j] -= ratio * matrix[col][j]
    return value


def _resultant_identity(left, right, eliminated, claimed):
    need(left and right and eliminated in (0, 1), "invalid resultant pair")
    m, n = max(k[eliminated] for k in left), max(k[eliminated] for k in right)
    need(m + n > 0, "two parameter-dependent constants do not provide an elimination certificate")
    dx, dy = max(k[1 - eliminated] for k in left), max(k[1 - eliminated] for k in right)
    degree_bound = n * dx + m * dy
    claimed = up(claimed)
    need(any(claimed) and len(claimed) - 1 <= degree_bound, "invalid resultant degree or zero eliminant")
    for sample in range(degree_bound + 1):
        a, b = [Fraction(0)] * (m + 1), [Fraction(0)] * (n + 1)
        for powers, scalar in left.items():
            a[powers[eliminated]] += scalar * sample ** powers[1 - eliminated]
        for powers, scalar in right.items():
            b[powers[eliminated]] += scalar * sample ** powers[1 - eliminated]
        if m == 0:
            expected = a[0] ** n
        elif n == 0:
            expected = b[0] ** m
        else:
            rows = [[Fraction(0)] * i + list(reversed(a)) + [Fraction(0)] * (n - i - 1) for i in range(n)]
            rows += [[Fraction(0)] * i + list(reversed(b)) + [Fraction(0)] * (m - i - 1) for i in range(m)]
            expected = _determinant(rows)
        need(ue(claimed, sample) == expected, "Sylvester determinant identity fails")


def _specialize(polynomial, variable, value):
    degree = max((k[1 - variable] for k in polynomial), default=0)
    out = [Fraction(0)] * (degree + 1)
    for powers, scalar in polynomial.items():
        out[powers[1 - variable]] += scalar * value ** powers[variable]
    return up(out)


def _points(polynomials, cert):
    if cert["method"] == "nonzero_constant":
        index = cert["polynomial_index"]
        need(type(index) is int and 0 <= index < len(polynomials), "invalid constant index")
        need(set(polynomials[index]) == {(0, 0)} and polynomials[index][(0, 0)], "not a nonzero constant")
        return []
    need(cert["method"] == "resultant_fibers", "unknown elimination certificate")
    left, right = cert["pair"]
    need(type(left) is int and type(right) is int and 0 <= left < right < len(polynomials), "invalid elimination pair")
    eliminated = cert["eliminated_variable"]
    _resultant_identity(polynomials[left], polynomials[right], eliminated, cert["resultant"])
    fixed_values = _roots(cert["resultant"], cert["roots"])
    need(len(cert["fibers"]) == len(fixed_values), "missing eliminant fiber")
    points = []
    for value, fiber in zip(fixed_values, cert["fibers"]):
        need(q(fiber["fixed"]) == value, "incorrect fiber coordinate")
        polys = [_specialize(p, 1 - eliminated, value) for p in polynomials]
        need([up(p) for p in fiber["polynomials"]] == polys, "incorrect specialized equations")
        common = [Fraction(0)]
        for p in polys:
            common = ug(common, p)
        need(up(fiber["gcd"]) == common, "incorrect fiber gcd")
        roots = _roots(common, fiber["roots"])
        for root in roots:
            point = (value, root) if eliminated == 1 else (root, value)
            need(all(not meval(p, point) for p in polynomials), "fiber root is not a common zero")
            points.append(point)
    return sorted(set(points))


def _compose_homogeneous(coefficients, numerator, denominator, degree):
    out = {}
    for exponent, scalar in enumerate(coefficients):
        term = mm(mp(numerator, exponent, 2), mp(denominator, degree - exponent, 2))
        out = ma(out, {powers: scalar * value for powers, value in term.items() if scalar * value})
    return out


def _jets(functions, t):
    branches = []
    for numerator, denominator in functions:
        n = [sum(value * comb(i, k) * t ** (i - k) for i, value in enumerate(numerator) if i >= k) for k in range(4)]
        d = [sum(value * comb(i, k) * t ** (i - k) for i, value in enumerate(denominator) if i >= k) for k in range(4)]
        need(d[0], "jet requested at a parameter pole")
        series = [n[0] / d[0]]
        for k in range(1, 4):
            series.append((n[k] - sum(d[j] * series[k - j] for j in range(1, k + 1))) / d[0])
        branches.append(series)
    return [tuple(branch[k] for branch in branches) for k in range(1, 4)]


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _limit(function, endpoint, side):
    numerator, denominator = function
    if isinstance(endpoint, str):
        power = len(numerator) - len(denominator)
        if power < 0:
            return "0"
        ratio = numerator[-1] / denominator[-1]
        if not power:
            return str(ratio)
        sign = (1 if ratio > 0 else -1) * ((-1) ** power if endpoint == "-infinity" else 1)
    else:
        if ue(denominator, endpoint):
            return str(_value(function, endpoint))
        # Taylor coefficient at the first nonzero denominator term determines
        # the one-sided pole sign.
        multiplicity = next(k for k in range(len(denominator))
                            if sum(v * comb(i, k) * endpoint ** (i - k)
                                   for i, v in enumerate(denominator) if i >= k))
        leading = sum(v * comb(i, multiplicity) * endpoint ** (i - multiplicity)
                      for i, v in enumerate(denominator) if i >= multiplicity)
        ratio = ue(numerator, endpoint) / leading
        sign = (1 if ratio > 0 else -1) * (side ** multiplicity)
    return "+infinity" if sign > 0 else "-infinity"


def check_curve(spec, result):
    c = _certificate(spec, result, "curve")
    need(len(c["coordinates"]) == 2 and "field" not in spec, "unsupported curve coefficient field or dimension")
    implicit = mterms(c["implicit"], 2)
    need(implicit == mterms(spec["implicit"], 2), "implicit polynomial differs from input")
    degree = max((sum(m) for m in implicit), default=-1)
    need(degree in (2, 3, 4) and c["implicit_degree"] == degree, "incorrect implicit degree")
    input_param, param = spec["parameterization"], c["parameterization"]
    need(len(input_param["numerators"]) == len(input_param["denominators"]) == 2, "invalid parameter count")
    functions = [_fraction(n, d) for n, d in zip(input_param["numerators"], input_param["denominators"])]
    need([up(p) for p in param["numerators"]] == [f[0] for f in functions]
         and [up(p) for p in param["denominators"]] == [f[1] for f in functions], "parameterization differs from input")
    need(all(max(len(n), len(d)) <= 5 for n, d in functions), "parameter degree outside declared slice")
    substitution = _substitute(implicit, functions)[0]
    need(not any(substitution) and up(c["identity"]["substituted_numerator"]) == substitution, "implicit substitution identity fails")
    rank_cert = c["minimal_degree"]
    monomials = [(i, d - i) for d in range(degree) for i in range(d, -1, -1)]
    need(rank_cert["lower_degree"] == degree - 1 and rank_cert["monomials"] == [list(m) for m in monomials], "incomplete lower-degree monomial basis")
    columns = []
    for i, j in monomials:
        n = um(um(_power(functions[0][0], i), _power(functions[1][0], j)),
               um(_power(functions[0][1], degree - 1 - i), _power(functions[1][1], degree - 1 - j)))
        columns.append(n)
    need([up(p) for p in rank_cert["pullback_columns"]] == columns, "lower-degree pullbacks differ")
    height = max(map(len, columns))
    matrix = [[column[i] if i < len(column) else Fraction(0) for column in columns] for i in range(height)]
    need(matrix_rank(matrix) == len(columns) == rank_cert["rank"] and rank_cert["pivot_columns"] == list(range(len(columns))), "minimal implicit degree was not established")
    inverse = c["normalization_inverse"]
    inverse_n, inverse_d = mterms(inverse["numerator"], 2), mterms(inverse["denominator"], 2)
    need(inverse["source"] == ("supplied" if "normalization_inverse" in spec else "synthesized"), "inverse source differs")
    if "normalization_inverse" in spec:
        sn, sd = mterms(spec["normalization_inverse"]["numerator"], 2), mterms(spec["normalization_inverse"]["denominator"], 2)
        need(not ms(mm(inverse_n, sd), mm(sn, inverse_d)), "supplied inverse differs")
    pn, pd = _substitute(inverse_n, functions), _substitute(inverse_d, functions)
    identity = us(um(pn[0], pd[1]), um([Fraction(0), Fraction(1)], um(pd[0], pn[1])))
    need(any(pd[0]) and not any(identity) and up(inverse["identity"]) == identity, "birational inverse identity fails")
    need(len(inverse["recovery_identities"]) == 2, "missing affine recovery identity")
    for coordinate, ((n, d), record) in enumerate(zip(functions, inverse["recovery_identities"])):
        power = max(len(n), len(d)) - 1
        lhs = _compose_homogeneous(n, inverse_n, inverse_d, power)
        denominator = _compose_homogeneous(d, inverse_n, inverse_d, power)
        variable = {(1, 0) if coordinate == 0 else (0, 1): Fraction(1)}
        residual = ms(lhs, mm(variable, denominator))
        need(record["coordinate"] == coordinate and record["cleared_degree"] == power and record["remainder"] == []
             and residual == mm(implicit, mterms(record["quotient"], 2)), "coordinate recovery modulo the implicit curve fails")
    poles = _roots(um(functions[0][1], functions[1][1]), param["poles"])
    need(any(len(n) > len(d) for n, d in functions) and param["infinity_maps_to_infinity"] is True, "finite parameter-infinity point is missing")
    exceptional_parameters = _roots(pd[0], inverse["exceptional_parameter_roots"])
    exceptional_parameters = [t for t in exceptional_parameters if all(ue(d, t) for n, d in functions)]
    exceptional_points = _points([implicit, inverse_d], inverse["exceptional_elimination"])
    need(len(exceptional_points) == len(inverse["exceptional_points"]), "incomplete exceptional real fiber list")
    for point, fiber in zip(exceptional_points, inverse["exceptional_points"]):
        parameters = [t for t in exceptional_parameters if tuple(_value(f, t) for f in functions) == point]
        need(parameters and list(map(q, fiber["point"])) == list(point) and list(map(q, fiber["parameters"])) == parameters,
             "real-affine coverage or exceptional fiber completeness fails")
    need(c["coverage"] == "entire_real_affine_curve", "unknown coverage claim")
    fx, fy = mderivative(implicit, 0), mderivative(implicit, 1)
    singular_points = _points([implicit, fx, fy], c["singularity_elimination"])
    need(len(c["singularities"]) == len(singular_points), "incomplete real singular locus")
    cusps, nodes = [], []
    for point, record in zip(singular_points, c["singularities"]):
        need(tuple(map(q, record["point"])) == point, "singular point differs")
        parameters = ([meval(inverse_n, point) / meval(inverse_d, point)] if meval(inverse_d, point) else
                      [t for t in exceptional_parameters if tuple(_value(f, t) for f in functions) == point])
        need(list(map(q, record["parameters"])) == parameters, "singular normalization fiber differs")
        jets = [_jets(functions, t) for t in parameters]
        declared_jets = [[tuple(map(q, vector)) for vector in branch] for branch in record["jets"]]
        need(declared_jets == jets, "singular Taylor jets differ")
        if len(parameters) == 1 and jets[0][0] == (0, 0) and _cross(jets[0][1], jets[0][2]):
            need(record["classification"] == "ordinary_cusp" and q(record["jet_determinant"]) == _cross(jets[0][1], jets[0][2])
                 and record["inverse_continuity"] == "continuous" and record["regular_immersion"] is False, "incorrect cusp claim")
            cusps.extend(parameters)
        else:
            need(len(parameters) == 2 and _cross(jets[0][0], jets[1][0]), "singularity exceeds the certified cusp/node class")
            need(record["classification"] == "transverse_node" and q(record["tangent_determinant"]) == _cross(jets[0][0], jets[1][0])
                 and record["inverse_continuity"] == "no_continuous_inverse_at_node" and record["regular_immersion"] is True, "incorrect node claim")
            nodes.append(point)
    for fiber in inverse["exceptional_points"]:
        if len(fiber["parameters"]) != 1:
            need(any(s["classification"] == "transverse_node" and s["point"] == fiber["point"]
                     and s["parameters"] == fiber["parameters"] for s in c["singularities"]),
                 "a multiple real normalization fiber was not classified")
    # Independently ensure the immersion assertion did not omit a ramified
    # parameter, even away from the displayed singular-point records.
    ramification = ug(_derivative(functions[0])[0], _derivative(functions[1])[0])
    _root_list(ramification, sorted(cusps))
    need(c["normalization"] == {
        "domain": "real_parameter_line_minus_poles",
        "inverse_continuity": "no_continuous_inverse_at_node" if nodes else "continuous",
        "regular_immersion": not bool(cusps),
        "topology": "parameter_line_topology;distinct_node_parameters_remain_distinct"}, "unsupported normalization claim")
    need(c["enriched_repair"] == {
        "rule": "retained_parameter_graph_retraction",
        "domain": "D_times_R^2;D=real_parameter_line_minus_poles",
        "target": "{(t,phi(t)):t_in_D}",
        "map": "(t,w)->(t,phi(t))",
        "view": "(t,w)->(t,linear*w+constant)",
        "repaired_view": "(t,u)->(t,linear*phi(t)+constant)",
        "commutation": "v(R(t,w))=r(v(t,w))=(t,h(t))",
        "fixes_target": True,
        "parameter_recovery_from_original_curve": "not_claimed",
    }, "unsupported enriched retraction or view-commutation claim")
    projection = c["projection"]
    linear = list(map(q, spec["projection"]["linear"]))
    constant = q(spec["projection"].get("constant", 0))
    need(len(linear) == 2 and list(map(q, projection["linear"])) == linear and q(projection["constant"]) == constant, "projection differs from input")
    view = ([constant], [Fraction(1)])
    for coefficient, (n, d) in zip(linear, functions):
        view = _fraction(ua(um(view[0], d), um([coefficient * v for v in n], view[1])), um(view[1], d))
    need(up(projection["numerator"]) == view[0] and up(projection["denominator"]) == view[1], "projected rational function differs")
    derivative = _derivative(view)
    need(up(projection["derivative_numerator"]) == derivative[0] and up(projection["derivative_denominator"]) == derivative[1], "projection derivative differs")
    critical = _roots(derivative[0], projection["critical_root_certificate"])
    critical = [t for t in critical if all(ue(d, t) for n, d in functions)]
    need(len(projection["critical_points"]) == len(critical), "missing projection critical point")
    smooth_fold = False
    for t, record in zip(critical, projection["critical_points"]):
        point = tuple(_value(f, t) for f in functions)
        jets = _jets(functions, t)
        second = 2 * sum(linear[i] * jets[1][i] for i in range(2))
        singular = not meval(fx, point) and not meval(fy, point)
        need(q(record["parameter"]) == t and tuple(map(q, record["point"])) == point
             and tuple(map(q, record["tangent"])) == jets[0]
             and q(record["projection_second_derivative"]) == second and record["ambient_singular"] == singular,
             "critical-point jet or singular incidence differs")
        if jets[0] == (0, 0):
            expected = "singular_nonimmersion"
        else:
            need(second, "higher projection ramification is not a fold")
            expected = "branch_fold_at_singularity" if singular else "smooth_fold"
        need(record["classification"] == expected, "fold/cusp distinction fails")
        smooth_fold = smooth_fold or expected == "smooth_fold"
    endpoints = ["-infinity"] + sorted(set(poles + critical)) + ["+infinity"]
    need(len(projection["sheets"]) == len(endpoints) - 1, "incomplete monotone sheet partition")
    for index, (lower, upper, sheet) in enumerate(zip(endpoints, endpoints[1:], projection["sheets"])):
        need(sheet["id"] == index and sheet["parameter_interval"] == [str(lower), str(upper)] and sheet["open"] is True, "sheet interval differs")
        sample = q(sheet["sample"])
        need((isinstance(lower, str) or lower < sample) and (isinstance(upper, str) or sample < upper), "sheet sample is outside its interval")
        slope = _value(derivative, sample)
        need(slope and sheet["derivative_sign"] == (1 if slope > 0 else -1), "incorrect monotonicity sign")
        need(sheet["view_endpoint_limits"] == [_limit(view, lower, 1), _limit(view, upper, -1)], "incorrect sheet range limits")
    equation = projection["reconstruction_polynomial"]
    need(len(equation) == max(map(len, view)), "incorrect reconstruction polynomial length")
    for i, item in enumerate(equation):
        need(q(item["constant"]) == (view[0][i] if i < len(view[0]) else 0)
             and q(item["view_coefficient"]) == (-view[1][i] if i < len(view[1]) else 0), "incorrect algebraic reconstruction equation")
    need(projection["reconstruction_rule"] == "unique_root_in_named_open_parameter_interval"
         and projection["endpoint_rule"] == "include_finite_critical_parameters;glue_adjacent_sheet_endpoints_by_parameter_identity"
         and projection["faithful_unenriched_recovery"] == ("impossible_at_smooth_folds" if smooth_fold else "not_claimed"),
         "unsupported sheet topology or view recovery claim")
