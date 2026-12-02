#!/usr/bin/env python3
"""Exact rational and real-algebraic semialgebraic decisions for Q104.

The ordered arithmetic, Sturm/Hermite algorithms, and full CAD projection and
lifting code are reused from the Q102 engine in
AHartNtkn/DiagramaticMaximaliism, pinned repository state 7b30325.  That engine
attributes its reusable algebra kernel to tools/engines/semialgebraic_tropical/
algebra_part.py at commit 69e09cd.  Q104 adds general satisfiability helpers,
zero-variable decisions, and exact validation/decoding of algebraic witnesses.

All arithmetic uses int, Fraction, or an ordered algebraic extension.  Defining
polynomials need not be irreducible: equality and inversion are evaluated at
the selected isolated real root, rather than in a presumed field quotient.

Projection follows Arnon, Collins, and McCallum, "Cylindrical Algebraic
Decomposition I: The Basic Algorithm", Theorem 3.9 and Corollary 3.10.  All
coefficients and principal subresultants of the required reducta are retained.
Consequently a polynomial nullified over a lower-dimensional cell vanishes
throughout that cylinder and is safely omitted from that cell's root union.
The implementation has no numerical tolerance or generic-position assumption.

Public APIs: sat, decide, quantified, deserialize_sample, serialize_sample,
evaluate.
The full mathematical CAD tree is available through decide and ra_cad.
"""

from fractions import Fraction
from itertools import combinations
import re


def ra_q(value):
    if not isinstance(value, str) or re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?", value) is None:
        raise ValueError("rational coefficients must be decimal integer/fraction strings")
    result = Fraction(value)
    if str(result) != value:
        raise ValueError("rational strings must be canonical")
    return result


def ra_sgn(value):
    if isinstance(value, ra_Alg):
        return value.field.sign(value)
    return (value > 0) - (value < 0)


def ra_zero(value):
    return ra_sgn(value) == 0


def ra_key(value):
    if isinstance(value, ra_Alg):
        return (id(value.field), tuple(ra_key(c) for c in value.coefficients))
    value = Fraction(value)
    return (value.numerator, value.denominator)


def ra_common_field(first, second):
    a = first.field if isinstance(first, ra_Alg) else None
    b = second.field if isinstance(second, ra_Alg) else None
    if a is None:
        return b
    if b is None:
        return a
    current = a
    while current is not None:
        if current is b:
            return a
        current = current.parent
    current = b
    while current is not None:
        if current is a:
            return b
        current = current.parent
    raise ValueError("algebraic values belong to different real embeddings")


def ra_embed(value, field):
    if field is None:
        if isinstance(value, ra_Alg):
            raise ValueError("cannot remove an algebraic extension")
        return Fraction(value)
    if isinstance(value, ra_Alg) and value.field is field:
        return value
    return field.element([ra_embed(value, field.parent)])


def ra_inv(value):
    if isinstance(value, ra_Alg):
        return value.field.inverse(value)
    if value == 0:
        raise ZeroDivisionError("zero has no inverse")
    return Fraction(1) / value


def ra_p_trim(polynomial):
    result = list(polynomial)
    while result and ra_zero(result[-1]):
        result.pop()
    return result


def ra_p_add(first, second):
    result = [Fraction(0)] * max(len(first), len(second))
    for index, coefficient in enumerate(first):
        result[index] = result[index] + coefficient
    for index, coefficient in enumerate(second):
        result[index] = result[index] + coefficient
    return ra_p_trim(result)


def ra_p_neg(polynomial):
    return [-coefficient for coefficient in polynomial]


def ra_p_sub(first, second):
    return ra_p_add(first, ra_p_neg(second))


def ra_p_scale(polynomial, scalar):
    return ra_p_trim([coefficient * scalar for coefficient in polynomial])


def ra_p_mul(first, second):
    if not first or not second:
        return []
    result = [Fraction(0)] * (len(first) + len(second) - 1)
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            result[i + j] = result[i + j] + a * b
    return ra_p_trim(result)


def ra_p_divmod(first, second):
    dividend = ra_p_trim(first)
    divisor = ra_p_trim(second)
    if not divisor:
        raise ZeroDivisionError("polynomial division by zero")
    quotient = [Fraction(0)] * max(0, len(dividend) - len(divisor) + 1)
    inverse = ra_inv(divisor[-1])
    while dividend and len(dividend) >= len(divisor):
        index = len(dividend) - len(divisor)
        coefficient = dividend[-1] * inverse
        quotient[index] = coefficient
        for j, value in enumerate(divisor):
            dividend[index + j] = dividend[index + j] - coefficient * value
        dividend = ra_p_trim(dividend)
    return ra_p_trim(quotient), dividend


def ra_p_exact(first, second):
    quotient, remainder = ra_p_divmod(first, second)
    if remainder:
        raise ArithmeticError("nonexact polynomial quotient")
    return quotient


def ra_p_monic(polynomial):
    polynomial = ra_p_trim(polynomial)
    return ra_p_scale(polynomial, ra_inv(polynomial[-1])) if polynomial else []


def ra_p_gcd(first, second):
    a, b = ra_p_trim(first), ra_p_trim(second)
    while b:
        a, b = b, ra_p_divmod(a, b)[1]
    return ra_p_monic(a)


def ra_p_egcd(first, second):
    a, b = ra_p_trim(first), ra_p_trim(second)
    s, t, u, v = [Fraction(1)], [], [], [Fraction(1)]
    while b:
        quotient, remainder = ra_p_divmod(a, b)
        a, b = b, remainder
        s, t = t, ra_p_sub(s, ra_p_mul(quotient, t))
        u, v = v, ra_p_sub(u, ra_p_mul(quotient, v))
    if not a:
        return [], [], []
    inverse = ra_inv(a[-1])
    return ra_p_scale(a, inverse), ra_p_scale(s, inverse), ra_p_scale(u, inverse)


def ra_p_derivative(polynomial):
    return ra_p_trim([index * polynomial[index] for index in range(1, len(polynomial))])


def ra_p_evaluate(polynomial, value):
    result = Fraction(0)
    for coefficient in reversed(polynomial):
        result = result * value + coefficient
    return result


def ra_p_squarefree(polynomial):
    polynomial = ra_p_monic(polynomial)
    if len(polynomial) <= 1:
        return polynomial
    return ra_p_exact(polynomial, ra_p_gcd(polynomial, ra_p_derivative(polynomial)))


def ra_sturm(polynomial):
    polynomial = ra_p_squarefree(polynomial)
    if len(polynomial) <= 1:
        return [polynomial] if polynomial else []
    chain = [polynomial, ra_p_derivative(polynomial)]
    while chain[-1]:
        remainder = ra_p_neg(ra_p_divmod(chain[-2], chain[-1])[1])
        if not remainder:
            break
        leading = remainder[-1]
        positive = leading if ra_sgn(leading) > 0 else -leading
        chain.append(ra_p_scale(remainder, ra_inv(positive)))
    return chain


def ra_variations(signs):
    nonzero = [sign for sign in signs if sign]
    return sum(nonzero[index] != nonzero[index - 1] for index in range(1, len(nonzero)))


def ra_sturm_signs(chain, point):
    if point == "-infinity":
        return [ra_sgn(p[-1]) * (-1 if (len(p) - 1) % 2 else 1) for p in chain if p]
    if point == "+infinity":
        return [ra_sgn(p[-1]) for p in chain if p]
    return [ra_sgn(ra_p_evaluate(polynomial, point)) for polynomial in chain]


def ra_sturm_count(chain, lower, upper):
    return ra_variations(ra_sturm_signs(chain, lower)) - ra_variations(ra_sturm_signs(chain, upper))


def ra_isolate(polynomial):
    squarefree = ra_p_squarefree(polynomial)
    chain = ra_sturm(squarefree)
    total = ra_sturm_count(chain, "-infinity", "+infinity")
    if not total:
        return squarefree, chain, []
    bound = Fraction(1)
    while (ra_zero(ra_p_evaluate(squarefree, -bound)) or
           ra_zero(ra_p_evaluate(squarefree, bound)) or
           ra_sturm_count(chain, -bound, bound) != total):
        bound *= 2
    queue = [(-bound, bound, total)]
    intervals = []
    while queue:
        lower, upper, count = queue.pop()
        if count == 0:
            continue
        if count == 1:
            intervals.append((lower, upper))
            continue
        midpoint = (lower + upper) / 2
        while ra_zero(ra_p_evaluate(squarefree, midpoint)):
            midpoint = (lower + midpoint) / 2
        left = ra_sturm_count(chain, lower, midpoint)
        queue.append((midpoint, upper, count - left))
        queue.append((lower, midpoint, left))
    intervals.sort()
    return squarefree, chain, intervals


class ra_Alg:
    __slots__ = ("field", "coefficients")

    def __init__(self, field, coefficients):
        self.field = field
        self.coefficients = tuple(coefficients)

    def __add__(self, other):
        field = ra_common_field(self, other)
        a, b = ra_embed(self, field), ra_embed(other, field)
        ac = a.coefficients if isinstance(a, ra_Alg) and a.field is field else [a]
        bc = b.coefficients if isinstance(b, ra_Alg) and b.field is field else [b]
        return field.element(ra_p_add(ac, bc))

    __radd__ = __add__

    def __neg__(self):
        return self.field.element(ra_p_neg(self.coefficients))

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        field = ra_common_field(self, other)
        a, b = ra_embed(self, field), ra_embed(other, field)
        ac = a.coefficients if isinstance(a, ra_Alg) and a.field is field else [a]
        bc = b.coefficients if isinstance(b, ra_Alg) and b.field is field else [b]
        return field.element(ra_p_mul(ac, bc))

    __rmul__ = __mul__

    def __truediv__(self, other):
        return self * ra_inv(other)

    def __rtruediv__(self, other):
        return other * ra_inv(self)

    def __pow__(self, exponent):
        if not isinstance(exponent, int) or isinstance(exponent, bool):
            raise ValueError("algebraic powers require integer exponents")
        if exponent < 0:
            return ra_inv(self) ** (-exponent)
        result = Fraction(1)
        base = self
        while exponent:
            if exponent % 2:
                result *= base
            base *= base
            exponent //= 2
        return result

    def __eq__(self, other):
        if not isinstance(other, (int, Fraction, ra_Alg)):
            return False
        return ra_zero(self - other)

    def __bool__(self):
        return not ra_zero(self)


class ra_Field:
    __slots__ = ("parent", "polynomial", "chain", "lower", "upper", "cache")

    def __init__(self, parent, polynomial, lower, upper):
        self.parent = parent
        self.polynomial = ra_p_squarefree(polynomial)
        self.chain = ra_sturm(self.polynomial)
        self.lower, self.upper = lower, upper
        self.cache = {}
        if lower >= upper or ra_sturm_count(self.chain, lower, upper) != 1:
            raise ValueError("algebraic extension requires one isolated real root")
        if ra_zero(ra_p_evaluate(self.polynomial, lower)) or ra_zero(ra_p_evaluate(self.polynomial, upper)):
            raise ValueError("isolator endpoints must not be roots")

    def element(self, coefficients):
        coefficients = ra_p_trim(coefficients)
        if len(coefficients) >= len(self.polynomial):
            coefficients = ra_p_divmod(coefficients, self.polynomial)[1]
        if not coefficients:
            return Fraction(0)
        if len(coefficients) == 1:
            return coefficients[0]
        return ra_Alg(self, coefficients)

    def generator(self):
        return self.element([Fraction(0), Fraction(1)])

    def refine(self):
        if self.lower == self.upper:
            return
        middle = (self.lower + self.upper) / 2
        if ra_zero(ra_p_evaluate(self.polynomial, middle)):
            self.lower = self.upper = middle
        elif ra_sturm_count(self.chain, self.lower, middle) == 1:
            self.upper = middle
        else:
            self.lower = middle

    def sign(self, value):
        if not isinstance(value, ra_Alg) or value.field is not self:
            return ra_sgn(value)
        key = tuple(ra_key(c) for c in value.coefficients)
        if key in self.cache:
            return self.cache[key]
        polynomial = list(value.coefficients)
        if self.lower == self.upper:
            result = ra_sgn(ra_p_evaluate(polynomial, self.lower))
            self.cache[key] = result
            return result
        common = ra_p_gcd(self.polynomial, polynomial)
        if len(common) > 1 and ra_sturm_count(ra_sturm(common), self.lower, self.upper):
            self.cache[key] = 0
            return 0
        chain = ra_sturm(polynomial)
        while self.lower != self.upper:
            left = ra_p_evaluate(polynomial, self.lower)
            right = ra_p_evaluate(polynomial, self.upper)
            if not ra_zero(left) and not ra_zero(right) and ra_sturm_count(chain, self.lower, self.upper) == 0:
                break
            self.refine()
        result = ra_sgn(ra_p_evaluate(polynomial, (self.lower + self.upper) / 2))
        self.cache[key] = result
        return result

    def inverse(self, value):
        if ra_zero(value):
            raise ZeroDivisionError("zero algebraic value has no inverse")
        polynomial = list(value.coefficients)
        common, first, unused = ra_p_egcd(polynomial, self.polynomial)
        if len(common) > 1:
            reduced = ra_p_exact(self.polynomial, common)
            common, first, unused = ra_p_egcd(polynomial, reduced)
        if len(common) != 1:
            raise ArithmeticError("selected real embedding did not yield an inverse")
        return self.element(first)


def ra_make_root(parent, polynomial, lower, upper):
    if len(polynomial) == 2:
        return -polynomial[0] * ra_inv(polynomial[1])
    tests = [Fraction(0), (lower + upper) / 2]
    first_integer = lower.numerator // lower.denominator + 1
    if first_integer < upper and upper - lower <= 16:
        tests.extend(Fraction(k) for k in range(first_integer, -((-upper.numerator) // upper.denominator)))
    for candidate in tests:
        if lower < candidate < upper and ra_zero(ra_p_evaluate(polynomial, candidate)):
            return candidate
    return ra_Field(parent, polynomial, lower, upper).generator()


def ra_serialize(value):
    if isinstance(value, ra_Alg):
        field = value.field
        if field.lower == field.upper:
            return ra_serialize(ra_p_evaluate(value.coefficients, field.lower))
        return {"type": "real_algebraic", "defining_polynomial": [ra_serialize(c) for c in field.polynomial],
                "isolating_interval": [str(field.lower), str(field.upper)],
                "expression": [ra_serialize(c) for c in value.coefficients],
                "squarefree": True}
    if not (type(value) is int or isinstance(value, Fraction)):
        raise ValueError("exact scalars must be integers, Fractions, or real algebraic values")
    return str(Fraction(value))


def ra_matrix_json(matrix):
    return [[ra_serialize(value) for value in row] for row in matrix]


def ra_block_ldlt(matrix):
    size = len(matrix)
    work = [list(row) for row in matrix]
    lower = [[Fraction(int(i == j)) for j in range(size)] for i in range(size)]
    diagonal = [[Fraction(0) for unused in range(size)] for unused in range(size)]
    permutation = list(range(size))
    blocks = []
    inertia = [0, 0, 0]
    position = 0

    def swap(first, second):
        if first == second:
            return
        work[first], work[second] = work[second], work[first]
        for row in work:
            row[first], row[second] = row[second], row[first]
        permutation[first], permutation[second] = permutation[second], permutation[first]
        for column in range(position):
            lower[first][column], lower[second][column] = lower[second][column], lower[first][column]

    while position < size:
        pivot = next((i for i in range(position, size) if not ra_zero(work[i][i])), None)
        if pivot is not None:
            swap(position, pivot)
            value = work[position][position]
            diagonal[position][position] = value
            inverse = ra_inv(value)
            for row in range(position + 1, size):
                lower[row][position] = work[row][position] * inverse
            for row in range(position + 1, size):
                for column in range(row, size):
                    updated = work[row][column] - work[row][position] * lower[column][position]
                    work[row][column] = work[column][row] = updated
            sign = ra_sgn(value)
            inertia[0 if sign > 0 else 1] += 1
            blocks.append({"start": position, "size": 1, "matrix": [[ra_serialize(value)]]})
            position += 1
            continue
        pair = next(((i, j) for i in range(position, size) for j in range(i + 1, size)
                     if not ra_zero(work[i][j])), None)
        if pair is None:
            for start in range(position, size):
                blocks.append({"start": start, "size": 1, "matrix": [["0"]]})
            inertia[2] += size - position
            break
        first, second = pair
        swap(position, first)
        swap(position + 1, second)
        value = work[position][position + 1]
        inverse = ra_inv(value)
        diagonal[position][position + 1] = diagonal[position + 1][position] = value
        for row in range(position + 2, size):
            lower[row][position] = work[row][position + 1] * inverse
            lower[row][position + 1] = work[row][position] * inverse
        for row in range(position + 2, size):
            for column in range(row, size):
                updated = (work[row][column] - work[row][position] * lower[column][position]
                           - work[row][position + 1] * lower[column][position + 1])
                work[row][column] = work[column][row] = updated
        blocks.append({"start": position, "size": 2,
                       "matrix": [["0", ra_serialize(value)], [ra_serialize(value), "0"]]})
        inertia[0] += 1
        inertia[1] += 1
        position += 2
    for row in range(size):
        for column in range(size):
            value = sum((lower[row][i] * diagonal[i][j] * lower[column][j]
                         for i in range(size) for j in range(size)), Fraction(0))
            if not ra_zero(value - matrix[permutation[row]][permutation[column]]):
                raise ArithmeticError("pivoted block LDL identity failed")
    p_matrix = [[Fraction(int(i == permutation[j])) for j in range(size)] for i in range(size)]
    return {"permutation": permutation, "P": ra_matrix_json(p_matrix), "L": ra_matrix_json(lower),
            "D": ra_matrix_json(diagonal), "blocks": blocks, "inertia": inertia}


def ra_congruence_inertia(matrix):
    size = len(matrix)
    work = [list(row) for row in matrix]
    if any(len(row) != size for row in work):
        raise ValueError("symmetric matrix must be square")
    if any(not ra_zero(work[i][j] - work[j][i]) for i in range(size) for j in range(i)):
        raise ValueError("matrix must be symmetric")
    transform = [[Fraction(int(i == j)) for j in range(size)] for i in range(size)]
    operations = []
    for position in range(size):
        pivot = next((i for i in range(position, size) if not ra_zero(work[i][i])), None)
        if pivot is None:
            pair = next(((i, j) for i in range(position, size) for j in range(i + 1, size)
                         if not ra_zero(work[i][j])), None)
            if pair is None:
                break
            target, source = pair
            for j in range(size):
                work[target][j] = work[target][j] + work[source][j]
            for i in range(size):
                work[i][target] = work[i][target] + work[i][source]
                transform[i][target] = transform[i][target] + transform[i][source]
            operations.append({"type": "add_basis", "target": target, "source": source, "scale": "1"})
            pivot = target
        if pivot != position:
            work[pivot], work[position] = work[position], work[pivot]
            for row in work:
                row[pivot], row[position] = row[position], row[pivot]
            for row in transform:
                row[pivot], row[position] = row[position], row[pivot]
            operations.append({"type": "swap_basis", "first": position, "second": pivot})
        diagonal = work[position][position]
        factors = [Fraction(0)] * size
        for j in range(position + 1, size):
            factors[j] = work[position][j] * ra_inv(diagonal)
        for i in range(position + 1, size):
            for j in range(i, size):
                value = work[i][j] - work[i][position] * factors[j]
                work[i][j] = work[j][i] = value
        for j in range(position + 1, size):
            factor = factors[j]
            if not ra_zero(factor):
                for i in range(size):
                    transform[i][j] = transform[i][j] - factor * transform[i][position]
                operations.append({"type": "add_basis", "target": j, "source": position,
                                   "scale": ra_serialize(-factor)})
            work[position][j] = work[j][position] = Fraction(0)
    diagonal = [work[i][i] for i in range(size)]
    signs = [ra_sgn(value) for value in diagonal]
    inertia = [signs.count(1), signs.count(-1), signs.count(0)]
    for i in range(size):
        for j in range(size):
            value = sum((transform[r][i] * matrix[r][s] * transform[s][j]
                         for r in range(size) for s in range(size)), Fraction(0))
            if not ra_zero(value - (diagonal[i] if i == j else Fraction(0))):
                raise ArithmeticError("congruence identity failed")
    block_ldlt = ra_block_ldlt(matrix)
    if block_ldlt["inertia"] != inertia:
        raise ArithmeticError("block LDL and scalar congruence inertia disagree")
    return {"inertia": inertia, "rank": inertia[0] + inertia[1], "block_ldlt": block_ldlt,
            "signature": inertia[0] - inertia[1], "pivots": [ra_serialize(d) for d in diagonal],
            "congruence": ra_matrix_json(transform), "operations": operations}


def ra_hermite(polynomial, weight):
    polynomial = ra_p_trim(polynomial)
    weight = ra_p_trim(weight)
    if not polynomial:
        raise ValueError("Hermite form requires a nonzero polynomial")
    degree = len(polynomial) - 1
    if degree == 0:
        return {"matrix": [], "newton_sums": [], "inertia": [0, 0, 0], "rank": 0,
                "signature": 0, "pivots": [], "congruence": [], "operations": [],
                "block_ldlt": ra_block_ldlt([])}
    monic = ra_p_monic(polynomial)
    maximum = 2 * degree - 2 + max(0, len(weight) - 1)
    sums = [Fraction(degree)]
    for power in range(1, maximum + 1):
        result = Fraction(0)
        for offset in range(1, min(power - 1, degree) + 1):
            result += monic[degree - offset] * sums[power - offset]
        if power <= degree:
            result += power * monic[degree - power]
        sums.append(-result)
    matrix = [[sum((coefficient * sums[i + j + k] for k, coefficient in enumerate(weight)), Fraction(0))
               for j in range(degree)] for i in range(degree)]
    result = {"matrix": ra_matrix_json(matrix), "newton_sums": [ra_serialize(s) for s in sums]}
    result.update(ra_congruence_inertia(matrix))
    return result


def ra_univariate(job):
    if set(job) - {"kind", "f", "g"}:
        raise ValueError("unknown univariate job field")
    if not isinstance(job.get("f"), list) or not isinstance(job.get("g", ["1"]), list):
        raise ValueError("univariate f and g must be coefficient lists")
    polynomial = ra_p_trim([ra_q(c) for c in job["f"]])
    weight = ra_p_trim([ra_q(c) for c in job.get("g", ["1"])])
    if len(polynomial) < 2:
        raise ValueError("univariate f must have positive degree")
    squarefree, chain, intervals = ra_isolate(polynomial)
    roots = []
    for index, (lower, upper) in enumerate(intervals):
        value = ra_make_root(None, squarefree, lower, upper)
        original_derivative = polynomial
        multiplicity = 0
        derivative_sign = 0
        while derivative_sign == 0:
            original_derivative = ra_p_derivative(original_derivative)
            multiplicity += 1
            derivative_sign = ra_sgn(ra_p_evaluate(original_derivative, value))
        derivative = squarefree
        thom = []
        while len(derivative) > 1:
            derivative = ra_p_derivative(derivative)
            thom.append(ra_sgn(ra_p_evaluate(derivative, value)))
        roots.append({"index": index, "interval": [str(lower), str(upper)],
                      "sample": ra_serialize(value), "g_sign": ra_sgn(ra_p_evaluate(weight, value)),
                      "multiplicity": multiplicity, "first_nonzero_derivative_sign": derivative_sign,
                      "thom": thom, "endpoint_signs": [ra_sturm_signs(chain, lower), ra_sturm_signs(chain, upper)]})
    hermite = ra_hermite(polynomial, weight)
    real_form = ra_hermite(polynomial, [Fraction(1)])
    tarski = sum(root["g_sign"] for root in roots)
    if hermite["signature"] != tarski or real_form["signature"] != len(roots):
        raise ArithmeticError("independent Sturm and Hermite certificates disagree")
    return {"kind": "univariate", "f": [str(c) for c in polynomial], "g": [str(c) for c in weight],
            "squarefree": [str(c) for c in squarefree], "sturm_chain": [[str(c) for c in p] for p in chain],
            "infinity_signs": [ra_sturm_signs(chain, "-infinity"), ra_sturm_signs(chain, "+infinity")],
            "roots": roots, "real_root_count": len(roots), "tarski_query": tarski,
            "hermite": hermite, "real_root_hermite": real_form}


def ra_mp_read(terms, count):
    if not isinstance(terms, list):
        raise ValueError("sparse polynomial must be a list")
    result = {}
    for term in terms:
        if not isinstance(term, list) or len(term) != count + 1:
            raise ValueError("sparse term has the wrong arity")
        coefficient = ra_q(term[0])
        exponent = tuple(term[1:])
        if any(type(power) is not int or power < 0 for power in exponent):
            raise ValueError("polynomial exponents must be nonnegative integers")
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
    return {e: c for e, c in result.items() if c}


def ra_mp_json(polynomial):
    return [[str(coefficient), *exponent] for exponent, coefficient in sorted(polynomial.items())]


def ra_mp_add(first, second):
    result = dict(first)
    for exponent, coefficient in second.items():
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
        if result[exponent] == 0:
            del result[exponent]
    return result


def ra_mp_scale(polynomial, scalar):
    return {exponent: coefficient * scalar for exponent, coefficient in polynomial.items() if coefficient * scalar}


def ra_mp_mul(first, second):
    result = {}
    for a, first_coefficient in first.items():
        for b, second_coefficient in second.items():
            exponent = tuple(x + y for x, y in zip(a, b))
            result[exponent] = result.get(exponent, Fraction(0)) + first_coefficient * second_coefficient
    return {e: c for e, c in result.items() if c}


def ra_mp_normalize(polynomial):
    if not polynomial:
        return {}
    return ra_mp_scale(polynomial, Fraction(1) / polynomial[max(polynomial)])


def ra_mp_exact(first, second):
    if not second:
        raise ZeroDivisionError("multivariate polynomial division by zero")
    remainder = dict(first)
    quotient = {}
    divisor_exponent = max(second)
    divisor_coefficient = second[divisor_exponent]
    while remainder:
        exponent = max(remainder)
        difference = tuple(a - b for a, b in zip(exponent, divisor_exponent))
        if any(power < 0 for power in difference):
            raise ArithmeticError("multivariate quotient is not exact")
        coefficient = remainder[exponent] / divisor_coefficient
        quotient[difference] = quotient.get(difference, Fraction(0)) + coefficient
        product = ra_mp_mul({difference: coefficient}, second)
        remainder = ra_mp_add(remainder, ra_mp_scale(product, Fraction(-1)))
    return {e: c for e, c in quotient.items() if c}


def ra_mp_coefficients(polynomial):
    if not polynomial:
        return []
    result = [{} for unused in range(max(exponent[-1] for exponent in polynomial) + 1)]
    for exponent, coefficient in polynomial.items():
        result[exponent[-1]][exponent[:-1]] = coefficient
    return result


def ra_mp_det(matrix, dimension):
    size = len(matrix)
    states = {0: {(0,) * dimension: Fraction(1)}}
    for row in range(size):
        following = {}
        for mask, coefficient in states.items():
            for column in range(size):
                if mask & (1 << column) or not matrix[row][column]:
                    continue
                sign = -1 if (mask >> (column + 1)).bit_count() % 2 else 1
                product = ra_mp_scale(ra_mp_mul(coefficient, matrix[row][column]), Fraction(sign))
                key = mask | (1 << column)
                following[key] = ra_mp_add(following.get(key, {}), product)
        states = following
    return states.get((1 << size) - 1, {})


def ra_psc(first, second, index, dimension):
    m, n = len(first) - 1, len(second) - 1
    sign = 1
    if m < n:
        sign = -1 if ((m - index) * (n - index)) % 2 else 1
        first, second, m, n = second, first, n, m
    if n < 0 or index < 0 or index > n:
        raise ValueError("principal subresultant index out of range")
    highest = m + n - index - 1
    columns = list(range(highest, index - 1, -1))
    rows = []
    for polynomial, shifts in ((first, n - index), (second, m - index)):
        for shift in range(shifts - 1, -1, -1):
            rows.append([polynomial[degree - shift] if 0 <= degree - shift < len(polynomial) else {}
                         for degree in columns])
    return ra_mp_scale(ra_mp_det(rows, dimension), Fraction(sign))


def ra_resultant(first, second, dimension):
    if not first or not second:
        return {}
    return ra_psc(first, second, 0, dimension)


def ra_discriminant(coefficients, dimension):
    degree = len(coefficients) - 1
    if degree < 0:
        return {}
    if degree <= 1:
        return {(0,) * dimension: Fraction(1)}
    derivative = [ra_mp_scale(coefficients[i], Fraction(i)) for i in range(1, len(coefficients))]
    resultant = ra_resultant(coefficients, derivative, dimension)
    sign = -1 if (degree * (degree - 1) // 2) % 2 else 1
    return ra_mp_exact(ra_mp_scale(resultant, Fraction(sign)), coefficients[-1])


def ra_elimination_records(polynomials, dimension):
    coefficients = [ra_mp_coefficients(p) for p in polynomials]
    records = []
    for index, polynomial in enumerate(coefficients):
        derivative = [ra_mp_scale(polynomial[i], Fraction(i)) for i in range(1, len(polynomial))]
        records.append({"index": index, "degree": len(polynomial) - 1,
                        "leading_coefficient": ra_mp_json(polynomial[-1]) if polynomial else [],
                        "discriminant": ra_mp_json(ra_discriminant(polynomial, dimension - 1)),
                        "derivative_resultant": ra_mp_json(ra_resultant(polynomial, derivative, dimension - 1))})
    pairs = [{"first": i, "second": j,
              "resultant": ra_mp_json(ra_resultant(coefficients[i], coefficients[j], dimension - 1))}
             for i in range(len(coefficients)) for j in range(i + 1, len(coefficients))]
    return {"polynomials": records, "pair_resultants": pairs}


def ra_projection(polynomials, dimension):
    collected = {}

    def insert(polynomial):
        polynomial = ra_mp_normalize(polynomial)
        if not polynomial or all(all(power == 0 for power in e) for e in polynomial):
            return
        key = tuple(sorted(polynomial.items()))
        collected[key] = polynomial

    reducta = {}
    for polynomial in polynomials:
        coefficients = ra_mp_coefficients(polynomial)
        for coefficient in coefficients:
            insert(coefficient)
        for degree in range(1, len(coefficients)):
            if not coefficients[degree]:
                continue
            reductum = coefficients[:degree + 1]
            key = tuple(tuple(sorted(p.items())) for p in reductum)
            reducta[key] = reductum
            derivative = [ra_mp_scale(reductum[i], Fraction(i)) for i in range(1, len(reductum))]
            for index in range(min(len(reductum), len(derivative)) - 1):
                insert(ra_psc(reductum, derivative, index, dimension - 1))
    values = list(reducta.values())
    for first, second in combinations(values, 2):
        for index in range(min(len(first), len(second)) - 1):
            insert(ra_psc(first, second, index, dimension - 1))
    return [collected[key] for key in sorted(collected)]


def ra_mp_specialize(polynomial, prefix):
    if not polynomial:
        return []
    result = [Fraction(0)] * (max(e[-1] for e in polynomial) + 1)
    for exponent, coefficient in polynomial.items():
        value = coefficient
        for point, power in zip(prefix, exponent[:-1]):
            value *= point ** power
        result[exponent[-1]] += value
    return ra_p_trim(result)


def ra_mp_evaluate(polynomial, sample):
    result = Fraction(0)
    for exponent, coefficient in polynomial.items():
        value = coefficient
        for point, power in zip(sample, exponent):
            value *= point ** power
        result += value
    return result


def ra_formula_validate(formula, polynomial_count):
    if not isinstance(formula, dict) or not isinstance(formula.get("op"), str):
        raise ValueError("formula nodes must be objects with an op")
    operation = formula["op"]
    if operation in ("true", "false"):
        if set(formula) != {"op"}:
            raise ValueError("constant formula has extra fields")
        return
    if operation in ("=", "!=", "<", "<=", ">", ">="):
        index = formula.get("poly")
        if set(formula) != {"op", "poly"} or type(index) is not int or not 0 <= index < polynomial_count:
            raise ValueError("formula polynomial index is invalid")
        return
    arguments = formula.get("args")
    arity = {"not": 1, "implies": 2, "iff": 2}
    if operation not in ("and", "or", "not", "implies", "iff") or set(formula) != {"op", "args"} or not isinstance(arguments, list):
        raise ValueError("unknown Boolean formula operation")
    if operation in arity and len(arguments) != arity[operation]:
        raise ValueError("Boolean formula has incorrect arity")
    for argument in arguments:
        ra_formula_validate(argument, polynomial_count)


def ra_formula_eval(formula, signs):
    operation = formula["op"]
    if operation in ("true", "false"):
        return operation == "true"
    if "poly" in formula:
        sign = signs[formula["poly"]]
        return {"=": sign == 0, "!=": sign != 0, "<": sign < 0,
                "<=": sign <= 0, ">": sign > 0, ">=": sign >= 0}[operation]
    arguments = [ra_formula_eval(argument, signs) for argument in formula["args"]]
    if operation == "and":
        return all(arguments)
    if operation == "or":
        return any(arguments)
    if operation == "not":
        return not arguments[0]
    if operation == "implies":
        return not arguments[0] or arguments[1]
    return arguments[0] == arguments[1]


def ra_root_summary(polynomial):
    if not polynomial:
        return {"specialized_degree": -1, "root_count": "infinite", "real_repeated_root_count": "infinite",
                "complex_multiple_root_count": "infinite", "nonreal_repeated_root_count": "infinite",
                "nullified": True}
    degree = len(polynomial) - 1
    repeated = ra_p_gcd(polynomial, ra_p_derivative(polynomial))
    squarefree_repeated = ra_p_squarefree(repeated)
    repeated_chain = ra_sturm(repeated)
    real_repeated = ra_sturm_count(repeated_chain, "-infinity", "+infinity")
    complex_repeated = max(0, len(squarefree_repeated) - 1)
    hermite = ra_hermite(polynomial, [Fraction(1)])
    return {"specialized_degree": degree, "root_count": hermite["signature"],
            "real_repeated_root_count": real_repeated,
            "complex_multiple_root_count": complex_repeated,
            "nonreal_repeated_root_count": complex_repeated - real_repeated, "nullified": False,
            "root_hermite": hermite, "repeated_gcd": [ra_serialize(c) for c in repeated],
            "repeated_sturm_chain": [[ra_serialize(c) for c in p] for p in repeated_chain]}


def ra_cad(job):
    if set(job) - {"kind", "variables", "polynomials", "formula", "quantifiers", "root_polynomial"}:
        raise ValueError("unknown CAD job field")
    variables = job.get("variables")
    if not isinstance(variables, list) or not variables or any(not isinstance(v, str) or not v for v in variables) or len(set(variables)) != len(variables):
        raise ValueError("variables must be a nonempty list of distinct names")
    dimension = len(variables)
    supplied = job.get("polynomials")
    if not isinstance(supplied, list):
        raise ValueError("CAD polynomials must be a list")
    original = [ra_mp_read(terms, dimension) for terms in supplied]
    formula = job.get("formula")
    if formula is not None:
        ra_formula_validate(formula, len(original))
    quantifiers = job.get("quantifiers", [])
    if not isinstance(quantifiers, list) or len(quantifiers) > dimension:
        raise ValueError("quantifiers must be an ordered suffix list")
    for index, quantifier in enumerate(quantifiers):
        if (not isinstance(quantifier, dict) or set(quantifier) != {"var", "kind"} or
                quantifier["var"] != variables[dimension - len(quantifiers) + index] or
                quantifier["kind"] not in ("exists", "forall")):
            raise ValueError("quantifiers must name the variable suffix in outer-to-inner order")
    if quantifiers and formula is None:
        raise ValueError("quantifiers require a formula")
    root_index = job.get("root_polynomial")
    if root_index is not None and (type(root_index) is not int or not 0 <= root_index < len(original)):
        raise ValueError("root_polynomial index is invalid")
    levels = {dimension: original}
    for level in range(dimension, 1, -1):
        levels[level - 1] = ra_projection(levels[level], level)
    cells = [{"id": 0, "parent": None, "level": 0, "dimension": 0, "kind": "base", "sample": [],
              "signs": [], "children": [], "_sample": [], "_field": None}]
    current = [0]
    for level in range(1, dimension + 1):
        following = []
        for parent_id in current:
            parent = cells[parent_id]
            prefix = parent["_sample"]
            specialized = [ra_mp_specialize(polynomial, prefix) for polynomial in levels[level]]
            union = [Fraction(1)]
            nullified = []
            for index, polynomial in enumerate(specialized):
                if not polynomial:
                    nullified.append(index)
                elif len(polynomial) > 1:
                    factor = ra_p_squarefree(polynomial)
                    union = ra_p_monic(ra_p_mul(union, ra_p_exact(factor, ra_p_gcd(union, factor))))
            union, chain, intervals = ra_isolate(union)
            parent["stack_certificate"] = {
                "level": level, "specialized_polynomials": [[ra_serialize(c) for c in p] for p in specialized],
                "nullified_indices": nullified, "union_squarefree": [ra_serialize(c) for c in union],
                "sturm_chain": [[ra_serialize(c) for c in p] for p in chain],
                "isolators": [[str(a), str(b)] for a, b in intervals],
                "infinity_signs": [ra_sturm_signs(chain, "-infinity"), ra_sturm_signs(chain, "+infinity")]}
            if level == dimension and root_index is not None:
                parent.update(ra_root_summary(specialized[root_index]))
            entries = []
            for index in range(len(intervals) + 1):
                if not intervals:
                    point = Fraction(0)
                elif index == 0:
                    point = intervals[0][0] - 1
                elif index == len(intervals):
                    point = intervals[-1][1] + 1
                else:
                    point = (intervals[index - 1][1] + intervals[index][0]) / 2
                entries.append(("sector", point, None))
                if index < len(intervals):
                    lower, upper = intervals[index]
                    root = ra_make_root(parent["_field"], union, lower, upper)
                    entries.append(("section", root, index))
            for stack_index, (kind, point, root_number) in enumerate(entries):
                sample = prefix + [point]
                signs = [ra_sgn(ra_mp_evaluate(polynomial, sample)) for polynomial in levels[level]]
                field = ra_common_field(point, parent["_field"].generator()) if parent["_field"] is not None else (point.field if isinstance(point, ra_Alg) else None)
                cell = {"id": len(cells), "parent": parent_id, "level": level,
                        "dimension": parent["dimension"] + int(kind == "sector"), "kind": kind,
                        "stack_index": stack_index, "sample": [ra_serialize(v) for v in sample],
                        "signs": signs, "children": [], "_sample": sample, "_field": field}
                if root_number is not None:
                    cell["root_index"] = root_number
                if level == dimension and formula is not None:
                    cell["truth"] = ra_formula_eval(formula, signs)
                parent["children"].append(cell["id"])
                following.append(cell["id"])
                cells.append(cell)
        current = following
    free_dimension = dimension - len(quantifiers)
    for quantifier_index in range(len(quantifiers) - 1, -1, -1):
        level = free_dimension + quantifier_index
        quantifier = quantifiers[quantifier_index]
        for cell in cells:
            if cell["level"] == level:
                values = [cells[child]["truth"] for child in cell["children"]]
                cell["truth"] = any(values) if quantifier["kind"] == "exists" else all(values)
                witnesses = [child for child in cell["children"] if cells[child]["truth"] == cell["truth"]]
                if (quantifier["kind"] == "exists" and cell["truth"]) or (quantifier["kind"] == "forall" and not cell["truth"]):
                    cell["witness_child"] = witnesses[0]
    for cell in cells:
        cell["sample"] = [ra_serialize(value) for value in cell.pop("_sample")]
        cell.pop("_field")
    return {"kind": "cad", "variables": variables, "projection_operator": "all_coefficients_reducta_principal_subresultants",
            "levels": [{"level": level, "variables": variables[:level],
                        "polynomials": [ra_mp_json(p) for p in levels[level]]} for level in range(1, dimension + 1)],
            "cells": cells, "elimination": ra_elimination_records(original, dimension),
            "quantifiers": quantifiers, "free_dimension": free_dimension,
            "truth_cells": [c["id"] for c in cells if c["level"] == free_dimension and c.get("truth") is True],
            "false_cells": [c["id"] for c in cells if c["level"] == free_dimension and c.get("truth") is False]}


def ra_dispatch(job):
    if not isinstance(job, dict):
        raise ValueError("algebra job must be an object")
    if job.get("kind") == "univariate":
        return ra_univariate(job)
    if job.get("kind") == "cad":
        return ra_cad(job)
    raise ValueError("unknown real-algebra job kind")


def decide(polynomials, formula, n):
    """Decide a quantifier-free rational polynomial formula on all of R^n.

    ``polynomials`` uses sparse terms [canonical rational string, e1, ..., en].
    ``formula`` is the ra_formula_validate Boolean/sign syntax. ``n`` is a
    nonnegative integer; R^0 has the single sample [].
    The returned CAD retains all cells and certificates; final_cells lists the
    terminal cell IDs.  universal/existential quantify every one of these cells.
    Samples are exact rational strings or ordered real-algebraic descriptors.
    No sampling result alone establishes a universal claim: sign invariance of
    the coefficient/reductum/subresultant CAD is the reason finite evaluation
    suffices.
    """
    if type(n) is not int or n < 0:
        raise ValueError("CAD dimension must be a nonnegative integer")
    if formula is None:
        raise ValueError("a decision requires a Boolean polynomial formula")
    if not isinstance(polynomials, list):
        raise ValueError("CAD polynomials must be a list")
    if n == 0:
        original = [ra_mp_read(terms, 0) for terms in polynomials]
        ra_formula_validate(formula, len(original))
        signs = [ra_sgn(ra_mp_evaluate(polynomial, [])) for polynomial in original]
        truth = ra_formula_eval(formula, signs)
        return {
            "kind": "cad", "variables": [],
            "projection_operator": "all_coefficients_reducta_principal_subresultants",
            "levels": [{"level": 0, "variables": [], "polynomials": [ra_mp_json(p) for p in original]}],
            "cells": [{"id": 0, "parent": None, "level": 0, "dimension": 0,
                       "kind": "base", "sample": [], "signs": signs, "children": [], "truth": truth}],
            "quantifiers": [], "free_dimension": 0,
            "truth_cells": [0] if truth else [], "false_cells": [] if truth else [0],
            "final_cells": [0], "universal": truth, "existential": truth,
            "satisfying_sample": [] if truth else None,
            "counterexample_sample": None if truth else [],
        }
    result = ra_cad({"kind": "cad", "variables": ["v" + str(i) for i in range(n)],
                     "polynomials": polynomials, "formula": formula})
    final = [cell for cell in result["cells"] if cell["level"] == n]
    true = [cell for cell in final if cell["truth"]]
    false = [cell for cell in final if not cell["truth"]]
    result["final_cells"] = [cell["id"] for cell in final]
    result["universal"] = not false
    result["existential"] = bool(true)
    result["satisfying_sample"] = true[0]["sample"] if true else None
    result["counterexample_sample"] = false[0]["sample"] if false else None
    return result


def sat(polynomials, formula, n):
    """Decide whether a rational polynomial formula has a real solution.

    A polynomial is ``[[coefficient, e0, ..., e(n-1)], ...]``, with canonical
    rational strings and natural-number exponents. Atoms are
    ``{"op": relation, "poly": index}``, comparing that polynomial with zero.
    Relations are =, !=, <, <=, >, >=. Boolean nodes use
    ``{"op": "and"|"or"|"not"|"implies"|"iff", "args": [...]}``;
    constants are ``{"op": "true"}`` and ``{"op": "false"}``.

    Return ``{"satisfiable": bool, "sample": list|None, "signs": list|None}``.
    A satisfying sample has exact rational strings or real-algebraic records.
    ``None`` means the full sign-invariant CAD has no satisfying cell.
    This function has no dimension, degree, or search-budget cutoff.
    """
    result = decide(polynomials, formula, n)
    if not result["existential"]:
        return {"satisfiable": False, "sample": None, "signs": None}
    witness = next(cell for cell in result["cells"]
                   if cell["level"] == n and cell["truth"])
    return {"satisfiable": True, "sample": witness["sample"], "signs": witness["signs"]}


def quantified(polynomials, formula, n, kinds):
    """Decide a formula with a quantified variable suffix.

    ``kinds`` is an outer-to-inner list of "exists" or "forall", assigned to
    the last len(kinds) variables in coordinate order. For example, n=3 and
    kinds=["forall", "exists"] denotes forall v1 exists v2 with v0 free.

    The returned CAD records ``truth`` on every cell of ``free_dimension``.
    Top-level ``universal`` and ``existential`` quantify these free cells;
    ``satisfying_sample`` and ``counterexample_sample`` give free-coordinate
    prefixes. Top-level ``truth`` is a Boolean for a closed formula and None
    when free variables remain. An empty suffix agrees with decide().
    """
    if type(n) is not int or n < 0:
        raise ValueError("CAD dimension must be a nonnegative integer")
    if (not isinstance(kinds, list) or len(kinds) > n or
            any(kind not in ("exists", "forall") for kind in kinds)):
        raise ValueError("quantifiers must be an ordered suffix list of exists/forall")
    if formula is None:
        raise ValueError("a decision requires a Boolean polynomial formula")
    if not kinds:
        result = decide(polynomials, formula, n)
        result["truth"] = result["existential"] if n == 0 else None
        return result
    variables = ["v" + str(index) for index in range(n)]
    free = n - len(kinds)
    result = ra_cad({
        "kind": "cad", "variables": variables, "polynomials": polynomials,
        "formula": formula,
        "quantifiers": [{"var": variables[free + index], "kind": kind}
                        for index, kind in enumerate(kinds)],
    })
    final = [cell for cell in result["cells"] if cell["level"] == free]
    true = [cell for cell in final if cell["truth"]]
    false = [cell for cell in final if not cell["truth"]]
    result["final_cells"] = [cell["id"] for cell in final]
    result["universal"] = not false
    result["existential"] = bool(true)
    result["satisfying_sample"] = true[0]["sample"] if true else None
    result["counterexample_sample"] = false[0]["sample"] if false else None
    result["truth"] = final[0]["truth"] if free == 0 else None
    return result


class _WitnessReader:
    """Decode all coordinates in one ordered tower, with exact root checks."""

    def __init__(self):
        self.field = None
        self.roots = []

    def scalar(self, descriptor):
        if isinstance(descriptor, str):
            return ra_q(descriptor)
        required = {"type", "defining_polynomial", "isolating_interval", "expression", "squarefree"}
        if not isinstance(descriptor, dict) or set(descriptor) != required:
            raise ValueError("an exact scalar must be a rational string or real-algebraic record")
        if descriptor["type"] != "real_algebraic" or descriptor["squarefree"] is not True:
            raise ValueError("invalid real-algebraic record type or squarefree assertion")
        coefficients = descriptor["defining_polynomial"]
        expression = descriptor["expression"]
        interval = descriptor["isolating_interval"]
        if not isinstance(coefficients, list) or len(coefficients) < 2:
            raise ValueError("a defining polynomial must have positive degree")
        if not isinstance(expression, list):
            raise ValueError("an algebraic expression must be a coefficient list")
        if not isinstance(interval, list) or len(interval) != 2:
            raise ValueError("an isolating interval must have two rational endpoints")
        lower, upper = (ra_q(endpoint) for endpoint in interval)
        if lower >= upper:
            raise ValueError("an isolating interval must be strictly increasing")
        polynomial = [self.scalar(coefficient) for coefficient in coefficients]
        values = [self.scalar(coefficient) for coefficient in expression]
        if ra_zero(polynomial[-1]):
            raise ValueError("a defining polynomial must not have a zero leading coefficient")
        if len(ra_p_gcd(polynomial, ra_p_derivative(polynomial))) != 1:
            raise ValueError("the defining polynomial is not squarefree")
        chain = ra_sturm(polynomial)
        if (ra_zero(ra_p_evaluate(polynomial, lower)) or
                ra_zero(ra_p_evaluate(polynomial, upper)) or
                ra_sturm_count(chain, lower, upper) != 1):
            raise ValueError("an isolating interval must have one root and no endpoint root")

        # Serialized coordinates may repeat an earlier root with a refined
        # isolator. Match its denotation, not the text of its descriptor.
        root = None
        for candidate in self.roots:
            if (ra_sgn(candidate - lower) > 0 and ra_sgn(upper - candidate) > 0 and
                    ra_zero(ra_p_evaluate(polynomial, candidate))):
                root = candidate
                break
        if root is None:
            root = ra_make_root(self.field, polynomial, lower, upper)
            self.roots.append(root)
            if isinstance(root, ra_Alg):
                self.field = (ra_common_field(root, self.field.generator())
                              if self.field is not None else root.field)
        return ra_p_evaluate(values, root)


def deserialize_sample(sample):
    """Validate and decode a serialized real tuple in one ordered tower.

    Each rational is a canonical string. A real-algebraic record has exactly
    type="real_algebraic", defining_polynomial, isolating_interval, expression,
    and squarefree=true. Polynomial and expression coefficients use ascending
    powers and recursively encoded exact scalars. The rational open interval
    must isolate exactly one real root of the squarefree defining polynomial;
    the scalar denotes the expression evaluated at that root. Irreducibility
    is not required. All assertions in the record are checked arithmetically.
    """
    if not isinstance(sample, (list, tuple)):
        raise ValueError("an exact sample must be a coordinate list")
    reader = _WitnessReader()
    return [reader.scalar(value) for value in sample]


def serialize_sample(sample):
    """Encode an exact tuple; floating-point values are rejected."""
    if not isinstance(sample, (list, tuple)):
        raise ValueError("an exact sample must be a coordinate list")
    return [ra_serialize(value) for value in sample]


def evaluate(polynomial, sample):
    """Evaluate one sparse polynomial at a serialized or decoded exact tuple."""
    if not isinstance(sample, (list, tuple)):
        raise ValueError("an exact sample must be a coordinate list")
    if all(isinstance(value, (str, dict)) for value in sample):
        sample = deserialize_sample(sample)
    elif not all(type(value) is int or isinstance(value, (Fraction, ra_Alg)) for value in sample):
        raise ValueError("sample coordinates must all be serialized or all exact numeric values")
    return ra_mp_evaluate(ra_mp_read(polynomial, len(sample)), sample)



