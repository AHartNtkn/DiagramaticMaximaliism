#!/usr/bin/env python3
# Generated deterministically by build_checker.py; edit source sections.

# Source: algebra_part.py
"""Exact ordered real algebra and full coefficient/subresultant CAD.

All numeric operations use integers, Fraction, or ordered algebraic extensions.
This file is assembled verbatim into the isolated checker used by both modes.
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


# Source: tropical_part.py
"""Exact lower subdivisions, tropical duals, and primitive Viro graphs.

This file is also suitable for textual inclusion in an isolated checker.
It has no executable entry point and imports only the Python standard library.
"""

from fractions import Fraction as tv_Fraction
from itertools import combinations as tv_combinations
from math import gcd as tv_gcd


def tv_q(tv_value):
    if type(tv_value) is not str:
        raise ValueError("A rational must be a canonical rational string")
    try:
        tv_result = tv_Fraction(tv_value)
    except (ValueError, ZeroDivisionError) as tv_error:
        raise ValueError("Invalid rational") from tv_error
    if str(tv_result) != tv_value:
        raise ValueError("Noncanonical rational")
    return tv_result


def tv_cross(tv_a, tv_b, tv_c):
    return ((tv_b[0] - tv_a[0]) * (tv_c[1] - tv_a[1])
            - (tv_b[1] - tv_a[1]) * (tv_c[0] - tv_a[0]))


def tv_hull(tv_indices, tv_support):
    tv_order = sorted(set(tv_indices), key=lambda tv_i: tv_support[tv_i][:2])
    if len(tv_order) < 2:
        return tv_order
    tv_low = []
    for tv_i in tv_order:
        while len(tv_low) >= 2 and tv_cross(
                tv_support[tv_low[-2]], tv_support[tv_low[-1]], tv_support[tv_i]) <= 0:
            tv_low.pop()
        tv_low.append(tv_i)
    tv_high = []
    for tv_i in reversed(tv_order):
        while len(tv_high) >= 2 and tv_cross(
                tv_support[tv_high[-2]], tv_support[tv_high[-1]], tv_support[tv_i]) <= 0:
            tv_high.pop()
        tv_high.append(tv_i)
    return tv_low[:-1] + tv_high[:-1]


def tv_area2(tv_cycle, tv_support):
    return sum(tv_support[tv_cycle[tv_k]][0]
               * tv_support[tv_cycle[(tv_k + 1) % len(tv_cycle)]][1]
               - tv_support[tv_cycle[tv_k]][1]
               * tv_support[tv_cycle[(tv_k + 1) % len(tv_cycle)]][0]
               for tv_k in range(len(tv_cycle)))


def tv_plane(tv_a, tv_b, tv_c):
    tv_determinant = tv_cross(tv_a, tv_b, tv_c)
    if tv_determinant == 0:
        return None
    tv_dx1, tv_dy1 = tv_b[0] - tv_a[0], tv_b[1] - tv_a[1]
    tv_dx2, tv_dy2 = tv_c[0] - tv_a[0], tv_c[1] - tv_a[1]
    tv_dw1, tv_dw2 = tv_b[3] - tv_a[3], tv_c[3] - tv_a[3]
    tv_u = (tv_dw1 * tv_dy2 - tv_dw2 * tv_dy1) / tv_determinant
    tv_v = (tv_dx1 * tv_dw2 - tv_dx2 * tv_dw1) / tv_determinant
    return tv_u, tv_v, tv_a[3] - tv_u * tv_a[0] - tv_v * tv_a[1]


def tv_find(tv_parent, tv_i):
    while tv_parent[tv_i] != tv_i:
        tv_parent[tv_i] = tv_parent[tv_parent[tv_i]]
        tv_i = tv_parent[tv_i]
    return tv_i


def tv_union(tv_parent, tv_i, tv_j):
    tv_i, tv_j = tv_find(tv_parent, tv_i), tv_find(tv_parent, tv_j)
    if tv_i != tv_j:
        tv_parent[max(tv_i, tv_j)] = min(tv_i, tv_j)


def tv_graph(tv_endpoints, tv_segments, tv_pairs, tv_removed_boundary, tv_scope):
    tv_parent = list(range(len(tv_endpoints)))
    for tv_i, tv_j in tv_pairs:
        tv_union(tv_parent, tv_i, tv_j)
    tv_classes = {}
    for tv_i in range(len(tv_endpoints)):
        tv_classes.setdefault(tv_find(tv_parent, tv_i), []).append(tv_i)
    tv_preimages = sorted(tv_classes.values())
    tv_node_for = {}
    for tv_i, tv_group in enumerate(tv_preimages):
        for tv_j in tv_group:
            tv_node_for[tv_j] = tv_i
    tv_edges = []
    tv_adjacency = [[] for tv_group in tv_preimages]
    for tv_segment in tv_segments:
        tv_a, tv_b = [tv_node_for[tv_i] for tv_i in tv_segment["endpoints"]]
        tv_i = tv_segment["id"]
        tv_edges.append({"segment": tv_i, "nodes": [tv_a, tv_b]})
        tv_adjacency[tv_a].append(tv_i)
        tv_adjacency[tv_b].append(tv_i)
    tv_nodes = [{"id": tv_i, "preimages": tv_group,
                 "degree": len(tv_adjacency[tv_i]),
                 "point_in_scope": not any(tv_j in tv_removed_boundary
                                            for tv_j in tv_group)}
                for tv_i, tv_group in enumerate(tv_preimages)]
    tv_components = []
    tv_unseen = set(range(len(tv_nodes)))
    while tv_unseen:
        tv_stack = [min(tv_unseen)]
        tv_vertices, tv_used_edges = set(), set()
        while tv_stack:
            tv_i = tv_stack.pop()
            if tv_i in tv_vertices:
                continue
            tv_vertices.add(tv_i)
            tv_unseen.discard(tv_i)
            for tv_e in tv_adjacency[tv_i]:
                tv_used_edges.add(tv_e)
                tv_a, tv_b = tv_edges[tv_e]["nodes"]
                tv_stack.append(tv_b if tv_a == tv_i else tv_a)
        tv_ends = sorted(tv_i for tv_i in tv_vertices
                         if len(tv_adjacency[tv_i]) == 1)
        if any(len(tv_adjacency[tv_i]) not in (1, 2) for tv_i in tv_vertices):
            raise ValueError("Patchwork graph is not a one-dimensional manifold")
        if len(tv_ends) not in (0, 2):
            raise ValueError("Patchwork path has an invalid number of ends")
        tv_start = tv_ends[0] if tv_ends else min(tv_vertices)
        tv_ordered_nodes, tv_ordered_edges = [tv_start], []
        tv_traversed = set()
        tv_current = tv_start
        while True:
            tv_available = sorted(tv_e for tv_e in tv_adjacency[tv_current]
                                  if tv_e not in tv_traversed)
            if not tv_available:
                break
            tv_e = tv_available[0]
            tv_traversed.add(tv_e)
            tv_ordered_edges.append(tv_e)
            tv_a, tv_b = tv_edges[tv_e]["nodes"]
            tv_current = tv_b if tv_a == tv_current else tv_a
            tv_ordered_nodes.append(tv_current)
        if tv_traversed != tv_used_edges:
            raise ValueError("Patchwork cycle traversal is incomplete")
        tv_components.append({
            "id": len(tv_components), "nodes": sorted(tv_vertices),
            "segments": sorted(tv_used_edges), "ends": tv_ends,
            "topology": "open_interval" if tv_ends else "circle",
            "ordered_nodes": tv_ordered_nodes,
            "ordered_segments": tv_ordered_edges,
            "first_betti": len(tv_used_edges) - len(tv_vertices) + 1})
    return {"scope": tv_scope, "nodes": tv_nodes, "segments": tv_edges,
            "components": tv_components, "component_count": len(tv_components),
            "circle_count": sum(tv_c["topology"] == "circle" for tv_c in tv_components),
            "open_interval_count": sum(tv_c["topology"] == "open_interval"
                                       for tv_c in tv_components),
            "removed_boundary_nodes": [tv_n["id"] for tv_n in tv_nodes
                                       if not tv_n["point_in_scope"]]}


def tv_projective_nesting(tv_support, tv_cells, tv_edges, tv_sheets,
                          tv_segments, tv_toric, tv_projective):
    tv_piece_keys = []
    for tv_sheet in tv_sheets:
        for tv_cell in tv_cells:
            tv_sign_set = {tv_sheet["signs"][tv_i] for tv_i in tv_cell["vertices"]}
            for tv_sign in sorted(tv_sign_set):
                tv_piece_keys.append((tv_sheet["id"], tv_cell["id"], tv_sign))
    tv_piece_id = {tv_key: tv_i for tv_i, tv_key in enumerate(tv_piece_keys)}
    tv_adjacencies = set()
    for tv_e in tv_edges:
        if len(tv_e["cells"]) == 2:
            tv_c, tv_d = tv_e["cells"]
            for tv_sheet in tv_sheets:
                for tv_u in tv_e["vertices"]:
                    tv_sign = tv_sheet["signs"][tv_u]
                    tv_a = tv_piece_id[(tv_sheet["id"], tv_c, tv_sign)]
                    tv_b = tv_piece_id[(tv_sheet["id"], tv_d, tv_sign)]
                    tv_adjacencies.add((min(tv_a, tv_b), max(tv_a, tv_b), 0))
        else:
            tv_c = tv_e["cells"][0]
            tv_nx, tv_ny = tv_e["inward_primitive"]
            tv_mask = (tv_nx % 2) + 2 * (tv_ny % 2)
            tv_at_infinity = all(tv_support[tv_u][0] + tv_support[tv_u][1]
                                 == tv_projective["degree"] for tv_u in tv_e["vertices"])
            for tv_sheet in tv_sheets:
                tv_s = tv_sheet["id"]
                tv_partner = tv_s ^ tv_mask
                if tv_s > tv_partner:
                    continue
                for tv_u in tv_e["vertices"]:
                    tv_a = tv_piece_id[(tv_s, tv_c, tv_sheet["signs"][tv_u])]
                    tv_b = tv_piece_id[(tv_partner, tv_c,
                                        tv_sheets[tv_partner]["signs"][tv_u])]
                    tv_adjacencies.add((min(tv_a, tv_b), max(tv_a, tv_b),
                                        1 if tv_at_infinity else 0))
    tv_parent = list(range(len(tv_piece_keys)))
    tv_lift_parent = list(range(2 * len(tv_piece_keys)))
    for tv_a, tv_b, tv_deck in sorted(tv_adjacencies):
        tv_union(tv_parent, tv_a, tv_b)
        for tv_sheet in range(2):
            tv_union(tv_lift_parent, 2 * tv_a + tv_sheet,
                     2 * tv_b + (tv_sheet ^ tv_deck))
    tv_classes = {}
    for tv_i in range(len(tv_piece_keys)):
        tv_classes.setdefault(tv_find(tv_parent, tv_i), []).append(tv_i)
    tv_regions = []
    tv_region_for = {}
    for tv_group in sorted(tv_classes.values()):
        tv_i = len(tv_regions)
        for tv_p in tv_group:
            tv_region_for[tv_p] = tv_i
        tv_connected_lift = (tv_find(tv_lift_parent, 2 * tv_group[0])
                             == tv_find(tv_lift_parent, 2 * tv_group[0] + 1))
        tv_regions.append({"id": tv_i, "pieces": tv_group,
                           "sphere_lift_components": 1 if tv_connected_lift else 2})
    tv_component_sides = []
    for tv_component in tv_toric["components"]:
        tv_sides = set()
        for tv_e in tv_component["segments"]:
            tv_segment = tv_segments[tv_e]
            tv_s, tv_c = tv_segment["sheet"], tv_segment["cell"]
            tv_a = tv_region_for[tv_piece_id[(tv_s, tv_c, -1)]]
            tv_b = tv_region_for[tv_piece_id[(tv_s, tv_c, 1)]]
            tv_sides.add(tuple(sorted((tv_a, tv_b))))
        if len(tv_sides) != 1:
            raise ValueError("A projective curve component has inconsistent complementary regions")
        tv_component_sides.append({"component": tv_component["id"],
                                    "regions": list(next(iter(tv_sides)))})
    tv_pseudolines = [tv_c["toric_component"] for tv_c in tv_projective["components"]
                     if tv_c["topology"] == "pseudoline"]
    if tv_pseudolines:
        tv_root_sides = tv_component_sides[tv_pseudolines[0]]["regions"]
        if tv_root_sides[0] != tv_root_sides[1]:
            raise ValueError("A pseudoline must border the same complementary region on both sides")
        tv_root = tv_root_sides[0]
    else:
        tv_nonorientable = [tv_r["id"] for tv_r in tv_regions
                            if tv_r["sphere_lift_components"] == 1]
        if len(tv_nonorientable) != 1:
            raise ValueError("An even-degree patchwork needs one nonorientable exterior region")
        tv_root = tv_nonorientable[0]
    tv_tree = [[] for tv_r in tv_regions]
    for tv_sides, tv_component in zip(tv_component_sides, tv_projective["components"]):
        tv_a, tv_b = tv_sides["regions"]
        if tv_component["topology"] == "oval":
            if tv_a == tv_b:
                raise ValueError("An oval must separate two complementary regions")
            tv_id = tv_component["toric_component"]
            tv_tree[tv_a].append((tv_b, tv_id))
            tv_tree[tv_b].append((tv_a, tv_id))
    tv_visited = {tv_root}
    tv_stack = [(tv_root, None, 0)]
    tv_forest = []
    while tv_stack:
        tv_region, tv_parent_oval, tv_depth = tv_stack.pop()
        for tv_other, tv_oval in sorted(tv_tree[tv_region]):
            if tv_oval == tv_parent_oval:
                continue
            if tv_other in tv_visited:
                raise ValueError("Oval complementary-region adjacency is not a tree")
            tv_visited.add(tv_other)
            tv_forest.append({"component": tv_oval, "parent_oval": tv_parent_oval,
                              "depth": tv_depth, "exterior_region": tv_region,
                              "interior_region": tv_other})
            tv_stack.append((tv_other, tv_oval, tv_depth + 1))
    if len(tv_visited) != len(tv_regions):
        raise ValueError("Complementary-region nesting traversal is incomplete")
    return {"root_region": tv_root,
            "pieces": [{"id": tv_i, "sheet": tv_key[0], "cell": tv_key[1],
                        "sign": tv_key[2]} for tv_i, tv_key in enumerate(tv_piece_keys)],
            "piece_adjacencies": [list(tv_t) for tv_t in sorted(tv_adjacencies)],
            "regions": tv_regions, "component_sides": tv_component_sides,
            "oval_forest": sorted(tv_forest, key=lambda tv_r: tv_r["component"]),
            "pseudoline_components": tv_pseudolines}


def tv_viro(tv_support, tv_cells, tv_edges, tv_newton):
    tv_nonprimitive = [tv_c["id"] for tv_c in tv_cells if not tv_c["unimodular"]]
    if tv_nonprimitive:
        return {"status": "unsupported_nonprimitive_subdivision",
                "nonprimitive_cells": tv_nonprimitive,
                "topology_claim": None}
    tv_sheets = []
    tv_lookup_edge = {tuple(tv_e["vertices"]): tv_e["id"] for tv_e in tv_edges}
    tv_segment_specs = []
    tv_endpoint_keys = set()
    for tv_sheet in range(4):
        tv_a, tv_b = tv_sheet % 2, tv_sheet // 2
        tv_signs = [(1 if tv_t[2] > 0 else -1)
                    * (-1 if (tv_a * tv_t[0] + tv_b * tv_t[1]) % 2 else 1)
                    for tv_t in tv_support]
        tv_sheets.append({"id": tv_sheet, "bits": [tv_a, tv_b],
                          "orthant": [1 - 2 * tv_a, 1 - 2 * tv_b],
                          "signs": tv_signs})
        for tv_cell in tv_cells:
            tv_crossed = []
            for tv_i in range(3):
                tv_u, tv_v = tv_cell["vertices"][tv_i], tv_cell["vertices"][(tv_i + 1) % 3]
                if tv_signs[tv_u] != tv_signs[tv_v]:
                    tv_e = tv_lookup_edge[tuple(sorted((tv_u, tv_v)))]
                    tv_key = (tv_sheet, tv_e)
                    tv_endpoint_keys.add(tv_key)
                    tv_crossed.append(tv_key)
            if len(tv_crossed) == 2:
                tv_segment_specs.append((tv_sheet, tv_cell["id"], sorted(tv_crossed)))
            elif tv_crossed:
                raise ValueError("A signed triangle has an invalid cut")
    tv_endpoint_order = sorted(tv_endpoint_keys)
    tv_endpoint_ids = {tv_key: tv_i for tv_i, tv_key in enumerate(tv_endpoint_order)}
    tv_endpoints = []
    for tv_i, (tv_sheet, tv_e) in enumerate(tv_endpoint_order):
        tv_u, tv_v = [tv_support[tv_j] for tv_j in tv_edges[tv_e]["vertices"]]
        tv_x = tv_Fraction(tv_u[0] + tv_v[0], 2)
        tv_y = tv_Fraction(tv_u[1] + tv_v[1], 2)
        tv_sx, tv_sy = tv_sheets[tv_sheet]["orthant"]
        tv_endpoints.append({"id": tv_i, "sheet": tv_sheet, "edge": tv_e,
                             "point": [str(tv_x), str(tv_y)],
                             "reflected_point": [str(tv_sx * tv_x), str(tv_sy * tv_y)],
                             "boundary": len(tv_edges[tv_e]["cells"]) == 1})
    tv_segments = [{"id": tv_i, "sheet": tv_sheet, "cell": tv_cell,
                    "endpoints": [tv_endpoint_ids[tv_key] for tv_key in tv_keys]}
                   for tv_i, (tv_sheet, tv_cell, tv_keys) in enumerate(tv_segment_specs)]
    tv_gluings = []
    tv_toric_pairs, tv_affine_pairs = [], []
    tv_affine_joined, tv_infinity_endpoints = set(), set()
    for tv_e in tv_edges:
        if len(tv_e["cells"]) != 1:
            continue
        tv_nx, tv_ny = tv_e["inward_primitive"]
        tv_mask = (tv_nx % 2) + 2 * (tv_ny % 2)
        if tv_mask == 0:
            raise ValueError("A primitive boundary normal cannot have even coordinates")
        tv_u, tv_v = [tv_support[tv_j] for tv_j in tv_e["vertices"]]
        if tv_u[0] == 0 and tv_v[0] == 0:
            tv_kind = "x_zero"
        elif tv_u[1] == 0 and tv_v[1] == 0:
            tv_kind = "y_zero"
        else:
            tv_kind = "other_toric_boundary"
        for tv_sheet in range(4):
            tv_key = (tv_sheet, tv_e["id"])
            if tv_key not in tv_endpoint_ids:
                continue
            tv_partner = (tv_sheet ^ tv_mask, tv_e["id"])
            if tv_partner not in tv_endpoint_ids:
                raise ValueError("Boundary sign-change pairing is inconsistent")
            tv_i, tv_j = tv_endpoint_ids[tv_key], tv_endpoint_ids[tv_partner]
            if tv_i > tv_j:
                continue
            tv_pair = [tv_i, tv_j]
            tv_toric_pairs.append(tv_pair)
            if tv_kind in ("x_zero", "y_zero"):
                tv_affine_pairs.append(tv_pair)
                tv_affine_joined.update(tv_pair)
            else:
                tv_infinity_endpoints.update(tv_pair)
            tv_gluings.append({"edge": tv_e["id"], "endpoints": tv_pair,
                               "primitive_normal": [tv_nx, tv_ny],
                               "normal_parity": [tv_nx % 2, tv_ny % 2],
                               "boundary_kind": tv_kind})
    tv_boundary = {tv_e["id"] for tv_e in tv_endpoints if tv_e["boundary"]}
    tv_torus = tv_graph(tv_endpoints, tv_segments, [], tv_boundary, "real_torus")
    tv_toric = tv_graph(tv_endpoints, tv_segments, tv_toric_pairs, set(),
                       "real_toric_compactification")
    if tv_toric["open_interval_count"]:
        raise ValueError("A compact primitive patchwork has an unpaired end")
    tv_has_constant = any(tv_t[0] == 0 and tv_t[1] == 0 for tv_t in tv_support)
    if tv_has_constant:
        tv_affine = tv_graph(tv_endpoints, tv_segments, tv_affine_pairs,
                            tv_boundary - tv_affine_joined, "real_affine_plane")
    else:
        tv_affine = {"status": "unsupported_without_nonzero_constant",
                     "reason": "Additional coordinate-axis strata require separate algebraic certification"}
    tv_projective = {"status": "not_standard_degree_triangle"}
    tv_degree = tv_newton["standard_degree"]
    if tv_degree is not None:
        tv_components = []
        for tv_c in tv_toric["components"]:
            tv_infinity_nodes = [tv_i for tv_i in tv_c["nodes"]
                                 if any(tv_j in tv_infinity_endpoints
                                        for tv_j in tv_toric["nodes"][tv_i]["preimages"])]
            tv_parity = len(tv_infinity_nodes) % 2
            tv_components.append({"toric_component": tv_c["id"],
                                   "infinity_intersections": tv_infinity_nodes,
                                   "mod_two_homology": tv_parity,
                                   "topology": "pseudoline" if tv_parity else "oval"})
        tv_ovals = sum(tv_c["topology"] == "oval" for tv_c in tv_components)
        tv_pseudolines = sum(tv_c["topology"] == "pseudoline" for tv_c in tv_components)
        if tv_pseudolines > 1 or tv_pseudolines != tv_degree % 2:
            raise ValueError("Projective patchwork violates degree parity")
        tv_projective = {"status": "certified", "degree": tv_degree,
                         "components": tv_components, "component_count": len(tv_components),
                         "oval_count": tv_ovals, "pseudoline_count": tv_pseudolines,
                         "gluing": "coordinate axes joined; outer diamond boundary identified antipodally"}
        tv_projective["nesting"] = tv_projective_nesting(
            tv_support, tv_cells, tv_edges, tv_sheets, tv_segments, tv_toric, tv_projective)
    tv_denominator = 1
    for tv_t in tv_support:
        tv_denominator = (tv_denominator * tv_t[3].denominator
                          // tv_gcd(tv_denominator, tv_t[3].denominator))
    tv_minimum = min(tv_t[3] for tv_t in tv_support)
    tv_exponents = [tv_denominator * (tv_t[3] - tv_minimum) for tv_t in tv_support]
    if any(tv_e.denominator != 1 for tv_e in tv_exponents):
        raise ValueError("Family weights did not become integers")
    tv_bound = tv_newton["interior_lattice_points"] + 1
    if tv_toric["component_count"] > tv_bound:
        raise ValueError("Primitive regular patchwork violates Harnack's bound")
    return {"status": "certified_primitive_patchwork",
            "asymptotic_family": {"parameter": "s", "weight_denominator": tv_denominator,
                                   "removed_weight": str(tv_minimum),
                                   "integer_exponents": [tv_e.numerator for tv_e in tv_exponents],
                                   "quantifier": "exists epsilon>0, for every 0<s<epsilon",
                                   "finite_parameter_certified": False},
            "sheets": tv_sheets, "endpoints": tv_endpoints, "segments": tv_segments,
            "boundary_gluings": tv_gluings, "real_torus": tv_torus,
            "affine_plane": tv_affine, "real_toric": tv_toric,
            "projective": tv_projective,
            "harnack": {"genus": tv_newton["interior_lattice_points"],
                         "bound": tv_bound, "component_count": tv_toric["component_count"],
                         "satisfies_bound": True,
                         "maximal": tv_toric["component_count"] == tv_bound}}


def tv_dispatch(tv_job):
    if type(tv_job) is not dict or tv_job.get("kind") != "tropical":
        raise ValueError("Expected a tropical job")
    if set(tv_job) - {"kind", "terms", "viro"}:
        raise ValueError("Unknown tropical job field")
    tv_terms = tv_job.get("terms")
    if type(tv_terms) is not list or len(tv_terms) < 3:
        raise ValueError("A tropical job needs a two-dimensional finite support")
    if type(tv_job.get("viro", True)) is not bool:
        raise ValueError("viro must be a boolean")
    tv_support = []
    tv_seen = set()
    for tv_t in tv_terms:
        if type(tv_t) is not list or len(tv_t) != 4:
            raise ValueError("Each term is [i,j,coefficient,weight]")
        tv_i, tv_j = tv_t[:2]
        if type(tv_i) is not int or type(tv_j) is not int or tv_i < 0 or tv_j < 0:
            raise ValueError("Exponents must be nonnegative integers")
        if (tv_i, tv_j) in tv_seen:
            raise ValueError("Duplicate support exponent")
        tv_seen.add((tv_i, tv_j))
        tv_c, tv_w = tv_q(tv_t[2]), tv_q(tv_t[3])
        if tv_c == 0:
            raise ValueError("Zero coefficients must be removed from the support")
        tv_support.append((tv_i, tv_j, tv_c, tv_w))
    tv_support.sort(key=lambda tv_t: tv_t[:2])
    tv_hull_vertices = tv_hull(range(len(tv_support)), tv_support)
    if len(tv_hull_vertices) < 3:
        raise ValueError("The Newton polygon must have affine dimension two")
    tv_polygon_area = tv_area2(tv_hull_vertices, tv_support)
    tv_boundary_length = 0
    for tv_i in range(len(tv_hull_vertices)):
        tv_a = tv_support[tv_hull_vertices[tv_i]]
        tv_b = tv_support[tv_hull_vertices[(tv_i + 1) % len(tv_hull_vertices)]]
        tv_boundary_length += tv_gcd(abs(tv_b[0] - tv_a[0]), abs(tv_b[1] - tv_a[1]))
    tv_pick_numerator = tv_polygon_area - tv_boundary_length + 2
    if tv_pick_numerator < 0 or tv_pick_numerator % 2:
        raise ValueError("Invalid lattice polygon data")
    tv_degree = None
    if len(tv_hull_vertices) == 3:
        tv_coordinates = [tv_support[tv_i][:2] for tv_i in tv_hull_vertices]
        if (tv_coordinates[0] == (0, 0) and tv_coordinates[1][1] == 0
                and tv_coordinates[2][0] == 0
                and tv_coordinates[1][0] == tv_coordinates[2][1]):
            tv_degree = tv_coordinates[1][0]
    tv_newton = {"vertices": tv_hull_vertices, "normalized_area": tv_polygon_area,
                 "boundary_lattice_points": tv_boundary_length,
                 "interior_lattice_points": tv_pick_numerator // 2,
                 "standard_degree": tv_degree}
    tv_planes = {}
    for tv_indices in tv_combinations(range(len(tv_support)), 3):
        tv_p = tv_plane(*(tv_support[tv_i] for tv_i in tv_indices))
        if tv_p is None or tv_p in tv_planes:
            continue
        tv_a, tv_b, tv_c = tv_p
        tv_slacks = [tv_t[3] - tv_a * tv_t[0] - tv_b * tv_t[1] - tv_c
                     for tv_t in tv_support]
        if any(tv_s < 0 for tv_s in tv_slacks):
            continue
        tv_equal = [tv_i for tv_i, tv_s in enumerate(tv_slacks) if tv_s == 0]
        tv_vertices = tv_hull(tv_equal, tv_support)
        tv_planes[tv_p] = (tv_vertices, tv_equal, tv_slacks)
    tv_cells = []
    tv_vertex_coordinates = []
    for tv_p, (tv_vertices, tv_equal, tv_slacks) in sorted(
            tv_planes.items(), key=lambda tv_item: tuple(tv_item[1][0])):
        tv_a2 = tv_area2(tv_vertices, tv_support)
        tv_cells.append({"id": len(tv_cells), "vertices": tv_vertices,
                         "support_on_plane": tv_equal,
                         "plane": [str(tv_q_) for tv_q_ in tv_p],
                         "support_slacks": [str(tv_s) for tv_s in tv_slacks],
                         "normalized_area": tv_a2,
                         "unimodular": len(tv_vertices) == 3 and tv_a2 == 1})
        tv_vertex_coordinates.append((-tv_p[0], -tv_p[1]))
    if not tv_cells or sum(tv_c["normalized_area"] for tv_c in tv_cells) != tv_polygon_area:
        raise ValueError("Lower cells do not tile the Newton polygon")
    tv_incidence = {}
    for tv_cell in tv_cells:
        tv_vertices = tv_cell["vertices"]
        for tv_i in range(len(tv_vertices)):
            tv_u, tv_v = tv_vertices[tv_i], tv_vertices[(tv_i + 1) % len(tv_vertices)]
            tv_key = tuple(sorted((tv_u, tv_v)))
            tv_incidence.setdefault(tv_key, []).append((tv_cell["id"], tv_u, tv_v))
    tv_edges = []
    tv_tropical_edges = []
    tv_balancing = [[] for tv_cell in tv_cells]
    tv_dual_parent = list(range(len(tv_cells)))
    for tv_key, tv_incident in sorted(tv_incidence.items()):
        if len(tv_incident) not in (1, 2):
            raise ValueError("A subdivision edge has invalid cell incidence")
        tv_id = len(tv_edges)
        tv_cell, tv_u, tv_v = tv_incident[0]
        tv_a, tv_b = tv_support[tv_u], tv_support[tv_v]
        tv_dx, tv_dy = tv_b[0] - tv_a[0], tv_b[1] - tv_a[1]
        tv_multiplicity = tv_gcd(abs(tv_dx), abs(tv_dy))
        tv_normal = [-tv_dy // tv_multiplicity, tv_dx // tv_multiplicity]
        tv_record = {"id": tv_id, "vertices": list(tv_key),
                      "cells": [tv_t[0] for tv_t in tv_incident],
                      "lattice_length": tv_multiplicity}
        tv_tropical = {"id": tv_id, "dual_edge": tv_id,
                        "weight": tv_multiplicity,
                        "primitive_direction": tv_normal,
                        "from_vertex": tv_cell}
        if len(tv_incident) == 1:
            tv_record["inward_primitive"] = tv_normal
            tv_tropical.update({"kind": "ray", "to_vertex": None})
        else:
            tv_other = tv_incident[1][0]
            tv_step = [tv_vertex_coordinates[tv_other][tv_k]
                       - tv_vertex_coordinates[tv_cell][tv_k] for tv_k in range(2)]
            tv_k = 0 if tv_normal[0] else 1
            tv_scale = tv_step[tv_k] / tv_normal[tv_k]
            if tv_scale <= 0 or any(tv_step[tv_k] != tv_scale * tv_normal[tv_k]
                                    for tv_k in range(2)):
                raise ValueError("Dual edge direction does not agree with the lower hull")
            tv_tropical.update({"kind": "bounded", "to_vertex": tv_other,
                                 "parameter_length": str(tv_scale)})
            tv_union(tv_dual_parent, tv_cell, tv_other)
        for tv_cell_i, tv_u_i, tv_v_i in tv_incident:
            tv_a_i, tv_b_i = tv_support[tv_u_i], tv_support[tv_v_i]
            tv_dx_i, tv_dy_i = tv_b_i[0] - tv_a_i[0], tv_b_i[1] - tv_a_i[1]
            tv_balancing[tv_cell_i].append({
                "edge": tv_id, "weight": tv_multiplicity,
                "outgoing_primitive": [-tv_dy_i // tv_multiplicity,
                                        tv_dx_i // tv_multiplicity],
                "weighted_vector": [-tv_dy_i, tv_dx_i]})
        tv_edges.append(tv_record)
        tv_tropical_edges.append(tv_tropical)
    tv_tropical_vertices = []
    for tv_i, tv_xy in enumerate(tv_vertex_coordinates):
        tv_balance = [sum(tv_t["weighted_vector"][tv_k] for tv_t in tv_balancing[tv_i])
                      for tv_k in range(2)]
        if tv_balance != [0, 0]:
            raise ValueError("Tropical balancing failed")
        tv_tropical_vertices.append({"id": tv_i, "dual_cell": tv_i,
                                     "point": [str(tv_x) for tv_x in tv_xy],
                                     "incident": tv_balancing[tv_i],
                                     "balance": tv_balance})
    tv_components = len({tv_find(tv_dual_parent, tv_i) for tv_i in range(len(tv_cells))})
    tv_bounded = sum(tv_e["kind"] == "bounded" for tv_e in tv_tropical_edges)
    tv_output = {"kind": "tropical",
                 "convention": "min(weight + i*X + j*Y)",
                 "terms": [[tv_t[0], tv_t[1], str(tv_t[2]), str(tv_t[3])]
                           for tv_t in tv_support],
                 "newton": tv_newton,
                 "subdivision": {"cells": tv_cells, "edges": tv_edges,
                                  "unimodular": all(tv_c["unimodular"] for tv_c in tv_cells)},
                 "tropical": {"vertices": tv_tropical_vertices, "edges": tv_tropical_edges,
                               "component_count": tv_components,
                               "bounded_cycle_rank": tv_bounded - len(tv_cells) + tv_components}}
    tv_output["viro"] = (tv_viro(tv_support, tv_cells, tv_edges, tv_newton)
                         if tv_job.get("viro", True) else {"status": "not_requested"})
    return tv_output


# Source: extra_part.py
# Exact affine transport and y^2=h(x) topology certificates.
from fractions import Fraction
import re


def ex_q(value):
    if not isinstance(value, str) or not re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', value):
        raise ValueError('canonical rational string required')
    result = Fraction(value)
    if str(result) != value:
        raise ValueError('noncanonical rational')
    return result


def ex_sparse(terms):
    if not isinstance(terms, list) or not terms:
        raise ValueError('nonempty polynomial term list required')
    result = {}
    for term in terms:
        if not isinstance(term, list) or len(term) != 3:
            raise ValueError('bivariate term requires coefficient and two exponents')
        c, i, j = term
        if type(i) is not int or type(j) is not int or min(i,j) < 0:
            raise ValueError('nonnegative integer exponents required')
        if (i,j) in result:
            raise ValueError('duplicate exponent')
        result[i,j] = ex_q(c)
        if result[i,j] == 0:
            raise ValueError('zero sparse term forbidden')
    return result


def ex_add(p,q):
    result = p.copy()
    for e,c in q.items():
        result[e] = result.get(e,Fraction(0)) + c
        if result[e] == 0:
            del result[e]
    return result


def ex_mul(p,q):
    result = {}
    for e,c in p.items():
        for f,d in q.items():
            k = e[0]+f[0],e[1]+f[1]
            result[k] = result.get(k,Fraction(0)) + c*d
    return {e:c for e,c in result.items() if c}


def ex_power(p,n):
    result = {(0,0):Fraction(1)}
    for unused in range(n):
        result = ex_mul(result,p)
    return result


def ex_affine(job):
    if set(job) != {'kind','source','map','target'}:
        raise ValueError('invalid affine-pullback fields')
    source, target = ex_sparse(job['source']), ex_sparse(job['target'])
    transform = job['map']
    if not isinstance(transform,list) or len(transform)!=2 or any(not isinstance(r,list) or len(r)!=3 for r in transform):
        raise ValueError('affine map must have two rows of three rational strings')
    rows = [[ex_q(x) for x in r] for r in transform]
    determinant = rows[0][1]*rows[1][2]-rows[0][2]*rows[1][1]
    if not determinant:
        raise ValueError('affine transport must be invertible')
    xs = {(0,0):rows[0][0],(1,0):rows[0][1],(0,1):rows[0][2]}
    ys = {(0,0):rows[1][0],(1,0):rows[1][1],(0,1):rows[1][2]}
    result = {}
    for (i,j),c in source.items():
        term = {e:c*v for e,v in ex_mul(ex_power(xs,i),ex_power(ys,j)).items()}
        result = ex_add(result,term)
    if result != target:
        raise ValueError('claimed affine pullback polynomial is false')
    return {'kind':'affine_pullback','determinant':str(determinant),'expanded':[[str(c),*e] for e,c in sorted(result.items())],'affine_bijection':True,'projective_homeomorphism':True}


def ex_trim(p):
    p = list(p)
    while len(p)>1 and p[-1]==0:
        p.pop()
    return p or [Fraction(0)]


def ex_der(p):
    return ex_trim([i*p[i] for i in range(1,len(p))])


def ex_div(p,q):
    p,q=ex_trim(p),ex_trim(q)
    if q==[0]:
        raise ValueError('zero polynomial divisor')
    quot=[Fraction(0)]*max(1,len(p)-len(q)+1)
    while p!=[0] and len(p)>=len(q):
        k=len(p)-len(q)
        c=p[-1]/q[-1]
        quot[k]=c
        for i,a in enumerate(q):
            p[k+i]-=c*a
        p=ex_trim(p)
    return ex_trim(quot),p


def ex_monic(p):
    p=ex_trim(p)
    return [v/p[-1] for v in p] if p!=[0] else p


def ex_gcd(p,q):
    while q!=[0]:
        p,q=q,ex_div(p,q)[1]
    return ex_monic(p)


def ex_eval(p,x):
    value=Fraction(0)
    for c in reversed(p):
        value=value*x+c
    return value


def ex_sign(q):
    return (q>0)-(q<0)


def ex_sturm(p):
    p=ex_div(p,ex_gcd(p,ex_der(p)))[0]
    p=ex_monic(p)
    if len(p)==1:
        return [p]
    chain=[p,ex_der(p)]
    while True:
        rem=ex_div(chain[-2],chain[-1])[1]
        if rem==[0]:
            break
        chain.append([-c for c in rem])
    return chain


def ex_variation(chain,x):
    signs=[ex_sign(ex_eval(p,x)) for p in chain]
    signs=[s for s in signs if s]
    return sum(signs[i]!=signs[i-1] for i in range(1,len(signs)))


def ex_roots(p):
    sf=ex_monic(ex_div(p,ex_gcd(p,ex_der(p)))[0])
    chain=ex_sturm(sf)
    if len(sf)==1:
        return [],chain
    maximum=max(abs(c) for c in sf[:-1])
    bound=2+(maximum.numerator+maximum.denominator-1)//maximum.denominator
    todo=[(Fraction(-bound),Fraction(bound))]
    intervals=[]
    while todo:
        a,b=todo.pop()
        count=ex_variation(chain,a)-ex_variation(chain,b)
        if not count:
            continue
        if count==1:
            intervals.append((a,b))
            continue
        c=(a+b)/2
        while ex_eval(sf,c)==0:
            c=(a+c)/2
        todo.extend([(c,b),(a,c)])
    intervals.sort()
    layers=[]
    g=ex_gcd(p,ex_der(p))
    while len(g)>1:
        layers.append(ex_sturm(g))
        g=ex_gcd(g,ex_der(g))
    roots=[]
    for a,b in intervals:
        multiplicity=1+sum(ex_variation(s,a)-ex_variation(s,b) for s in layers)
        roots.append({'interval':[str(a),str(b)],'multiplicity':multiplicity,'sturm_variations':[ex_variation(chain,a),ex_variation(chain,b)]})
    return roots,chain


def ex_graph_components(nodes,edges):
    adjacency={n:set() for n in nodes}
    for edge in edges:
        a,b=edge['endpoints']
        adjacency[a].add(b)
        adjacency[b].add(a)
    groups=[]
    remaining=set(nodes)
    while remaining:
        root=min(remaining)
        reached=set()
        todo=[root]
        while todo:
            current=todo.pop()
            if current in reached:
                continue
            reached.add(current)
            todo.extend(adjacency[current]-reached)
        remaining-=reached
        groups.append(sorted(reached))
    return groups


def ex_double_cover(job):
    if set(job)!={'kind','h'} or not isinstance(job['h'],list):
        raise ValueError('plane_double_cover requires h')
    p=[ex_q(x) for x in job['h']]
    if len(p)<2 or p[-1]==0:
        raise ValueError('nonconstant polynomial with nonzero leading coefficient required')
    roots,chain=ex_roots(p)
    n=len(roots)
    signs=[0]*(n+1)
    signs[n]=ex_sign(p[-1])
    for i in range(n-1,-1,-1):
        signs[i]=signs[i+1]*(-1 if roots[i]['multiplicity']%2 else 1)
    nodes=['r'+str(i) for i in range(n)]
    edges=[]
    ends=[]
    for i,s in enumerate(signs):
        if s<=0:
            continue
        for sheet in ['+','-']:
            left='r'+str(i-1) if i else 'left'+sheet
            right='r'+str(i) if i<n else 'right'+sheet
            for endpoint in [left,right]:
                if endpoint not in nodes:
                    nodes.append(endpoint)
                    ends.append(endpoint)
            edges.append({'interval':i,'sheet':sheet,'endpoints':[left,right]})
    groups=ex_graph_components(nodes,edges)
    isolated=['r'+str(i) for i in range(n) if signs[i]<0 and signs[i+1]<0]
    real_smooth=all(r['multiplicity']==1 for r in roots)
    smooth=len(ex_gcd(p,ex_der(p)))==1
    bounded=[g for g in groups if not set(g)&set(ends)]
    output={'kind':'plane_double_cover','h':[str(c) for c in p],'roots':roots,'squarefree_sturm_chain':[[str(c) for c in q] for q in chain],'interval_signs':signs,'nodes':nodes,'edges':edges,'affine_components':groups,'affine_component_count':len(groups),'isolated_real_points':isolated,'bounded_components':bounded,'nonsingular_real_affine':real_smooth,'nonsingular_complex_affine':smooth,'scope':'Exact topological graph of y^2=h(x); infinity endpoints are not affine points.'}
    if len(p)==4:
        projective_nodes=[v for v in nodes if v not in ends]+['infinity']
        projective_edges=[dict(e,endpoints=['infinity' if v in ends else v for v in e['endpoints']]) for e in edges]
        projective_groups=ex_graph_components(projective_nodes,projective_edges)
        ovals=[g for g in projective_groups if 'infinity' not in g and g[0] not in isolated]
        output['projective_cubic']={'components':projective_groups,'component_count':len(projective_groups),'isolated_point_count':len(isolated),'smooth_oval_count':len(ovals) if smooth else None,'pseudoline_count':1 if smooth else None,'nonsingular':smooth,'genus':1 if smooth else None}
    return output


def ex_dispatch(job):
    if job['kind']=='affine_pullback':
        return ex_affine(job)
    if job['kind']=='plane_double_cover':
        return ex_double_cover(job)
    raise ValueError('unknown exact transport job')


def ex_identity(job):
    if set(job)!={'kind','variables','left','right'}:
        raise ValueError('polynomial identity requires variables, left and right')
    variables=job['variables']
    if not isinstance(variables,list) or not variables or any(not isinstance(v,str) or not v for v in variables) or len(set(variables))!=len(variables):
        raise ValueError('distinct variable names required')
    n=len(variables)
    def expand(expression):
        if not isinstance(expression,dict):
            raise ValueError('polynomial expression must be a record')
        op=expression.get('op')
        if op=='poly' and set(expression)=={'op','terms'}:
            return ra_mp_read(expression['terms'],n)
        if op in ('add','mul') and set(expression)=={'op','args'}:
            if not isinstance(expression['args'],list):
                raise ValueError('expression arguments must be a list')
            result={} if op=='add' else {(0,)*n:Fraction(1)}
            for arg in expression['args']:
                result=(ra_mp_add if op=='add' else ra_mp_mul)(result,expand(arg))
            return result
        if op=='sub' and set(expression)=={'op','args'} and isinstance(expression['args'],list) and len(expression['args'])==2:
            return ra_mp_add(expand(expression['args'][0]),ra_mp_scale(expand(expression['args'][1]),Fraction(-1)))
        if op=='pow' and set(expression)=={'op','base','exponent'} and type(expression['exponent']) is int and expression['exponent']>=0:
            result={(0,)*n:Fraction(1)}
            base=expand(expression['base'])
            for unused in range(expression['exponent']):
                result=ra_mp_mul(result,base)
            return result
        raise ValueError('invalid polynomial expression')
    left,right=expand(job['left']),expand(job['right'])
    if left!=right:
        raise ValueError('polynomial identity is false')
    return {'kind':'polynomial_identity','variables':variables,'expanded':ra_mp_json(left),'difference':[],'identity':True}


# Source: wrapper_part.py
# Strict certificate protocol; appended to the exact arithmetic implementation.
import argparse
import hashlib
import json
import sys
from pathlib import Path


def q89_canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)


def q89_no_decimal(value):
    raise ValueError('JSON decimals and nonfinite numbers are forbidden')


def q89_unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def q89_read(path):
    raw = Path(path).read_text(encoding='utf-8')
    if len(raw) > 64000000:
        raise ValueError('JSON file exceeds verifier resource limit')
    return json.loads(raw, object_pairs_hook=q89_unique, parse_float=q89_no_decimal, parse_constant=q89_no_decimal)


def q89_wall_labels(result, job):
    if job.get('root_polynomial') is None:
        return result
    level = len(result['variables']) - 1
    cells = result['cells']
    generic_degree = result['elimination']['polynomials'][job['root_polynomial']]['degree']
    walls = []
    lower_dimensional = []
    for cell in cells:
        if cell['level'] != level or cell['kind'] != 'section' or cell['parent'] is None:
            continue
        siblings = cells[cell['parent']]['children']
        index = siblings.index(cell['id'])
        if index == 0 or index + 1 == len(siblings):
            continue
        left, right = cells[siblings[index-1]], cells[siblings[index+1]]
        if 'root_count' not in cell:
            continue
        labels = []
        degree_loss = cell['specialized_degree'] < generic_degree
        if degree_loss:
            labels.append('degree_loss')
        real = cell['real_repeated_root_count']
        nonreal = cell.get('nonreal_repeated_root_count', 0)
        adjacent_squarefree = (left.get('complex_multiple_root_count') == 0 and
                               right.get('complex_multiple_root_count') == 0 and
                               left['specialized_degree'] == generic_degree and
                               right['specialized_degree'] == generic_degree)
        if real == 'infinite':
            labels.append('nullified')
        elif not adjacent_squarefree and (real > 0 or nonreal > 0):
            labels.append('persistent_or_adjacent_degeneracy')
            if left['root_count'] != right['root_count']:
                labels.append('count_change_with_degenerate_neighbors')
        elif real > 0:
            labels.append('real_count_change' if left['root_count'] != right['root_count'] else 'real_collision_equal_side_counts')
            if nonreal > 0:
                labels.append('mixed_real_and_nonreal_collision')
        elif nonreal > 0:
            if not degree_loss and left['root_count'] == right['root_count']:
                labels.append('complex_only_collision')
            else:
                labels.append('nonreal_collision_with_degree_or_count_change')
        if labels:
            record = {'cell':cell['id'],'left_cell':left['id'],'right_cell':right['id'],
                      'left_count':left['root_count'],'wall_count':cell['root_count'],
                      'right_count':right['root_count'],'labels':labels,
                      'cell_dimension':cell['dimension'],'adjacent_sector_dimension':left['dimension']}
            if cell['dimension'] == level-1 and left['dimension'] == level and right['dimension'] == level:
                walls.append(record)
            else:
                lower_dimensional.append(record)
    result['wall_classification'] = {'scope':'Adjacent sectors in a stack across a section of the last free coordinate; vertical cross-stack incidence is not inferred.','walls':walls,'lower_dimensional_fiber_comparisons':lower_dimensional}
    return result


def q89_cad(job):
    if ('formula' in job and job['formula'] is None) or ('root_polynomial' in job and job['root_polynomial'] is None):
        raise ValueError('optional CAD fields must be omitted rather than null')
    result = q89_wall_labels(ra_dispatch(job), job)
    if len(job['variables']) == 3 and job.get('root_polynomial') is not None and len(job.get('quantifiers', [])) <= 1:
        swapped = dict(job)
        swapped['variables'] = [job['variables'][1],job['variables'][0],job['variables'][2]]
        swapped['polynomials'] = [[[t[0],t[2],t[1],t[3]] for t in polynomial] for polynomial in job['polynomials']]
        other = q89_wall_labels(ra_dispatch(swapped), swapped)
        result['transposed_wall_atlas'] = {'coordinate_order':swapped['variables'],
            'scope':'Second cylindrical chart for walls vertical in the first parameter order. This is an atlas, not a general cross-stack adjacency graph.',
            'decomposition':other}
    return result


def q89_input(value):
    if not isinstance(value, dict) or set(value) != {'schema', 'jobs'}:
        raise ValueError('input requires exactly schema and jobs')
    if value['schema'] != 'q89.exact.v1':
        raise ValueError('unsupported schema')
    if not isinstance(value['jobs'], list) or not value['jobs']:
        raise ValueError('jobs must be a nonempty array')
    if len(value['jobs']) > 512:
        raise ValueError('job count exceeds verifier resource limit')
    result = []
    for job in value['jobs']:
        if not isinstance(job, dict) or not isinstance(job.get('kind'), str):
            raise ValueError('job must be a typed record')
        if job['kind'] == 'tropical':
            result.append(tv_dispatch(job))
        elif job['kind'] == 'polynomial_identity':
            result.append(ex_identity(job))
        elif job['kind'] in ('affine_pullback', 'plane_double_cover'):
            result.append(ex_dispatch(job))
        elif job['kind'] in ('univariate', 'cad'):
            result.append(q89_cad(job) if job['kind']=='cad' else ra_dispatch(job))
        else:
            raise ValueError('unknown job kind: ' + job['kind'])
    return result


def q89_synthesize(value):
    claims = q89_input(value)
    digest = hashlib.sha256(q89_canonical(value).encode('ascii')).hexdigest()
    return {'schema': 'q89.certificate.v1', 'input_sha256': digest, 'claims': claims}


def q89_verify(value, certificate):
    if not isinstance(certificate, dict) or set(certificate) != {'schema', 'input_sha256', 'claims'}:
        raise ValueError('certificate fields are invalid')
    if certificate['schema'] != 'q89.certificate.v1':
        raise ValueError('certificate schema is invalid')
    expected = q89_synthesize(value)
    if q89_canonical(expected) != q89_canonical(certificate):
        raise ValueError('certificate differs from exact recomputation')
    return {'accepted': True, 'input_sha256': expected['input_sha256'], 'jobs_checked': len(expected['claims'])}


def q89_main():
    parser = argparse.ArgumentParser(description='Exact rational and algebraic certificate checker')
    parser.add_argument('input')
    parser.add_argument('certificate', nargs='?')
    parser.add_argument('--synthesize', action='store_true')
    args = parser.parse_args()
    try:
        value = q89_read(args.input)
        if args.synthesize:
            if args.certificate is not None:
                raise ValueError('synthesis writes to standard output')
            answer = q89_synthesize(value)
        else:
            if args.certificate is None:
                raise ValueError('verification requires a certificate path')
            answer = q89_verify(value, q89_read(args.certificate))
        sys.stdout.write(q89_canonical(answer) + '\n')
        return 0
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, ArithmeticError, OSError, RecursionError) as error:
        sys.stderr.write(type(error).__name__ + ': ' + str(error) + '\n')
        return 2


if __name__ == '__main__':
    sys.exit(q89_main())

