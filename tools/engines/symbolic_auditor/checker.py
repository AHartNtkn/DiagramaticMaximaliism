#!/usr/bin/env python3
"""Q102 exact symbolic geometry and finite-policy proof synthesis.

Pure standard library. Source attribution and mathematical trust boundary are
in PROOFS.md and SCHEMA.md. All certificate claims are recomputed exactly.
"""

_ENTRY_ROLE = 'checker'

# Q102 exact algebra kernel; reusable source, no command-line entry point.
# Reused from tools/engines/semialgebraic_tropical/algebra_part.py
# in AHartNtkn/DiagramaticMaximaliism at commit 69e09cd.
# Original source SHA-256:
# 1fdc5881c3a151005e26ac8ba4f4ab9f63954dd1ef7f1b260eb1b04485173446
# Q102 changes: add the one/two-variable decide() convenience entry point.
# ra_cad retains full coefficient/reductum/subresultant recursion for auxiliary QE.
# No claim of an independent implementation of the Q89 algebra core is made.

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


def decide(polynomials, formula, n):
    """Decide a quantifier-free rational polynomial formula on all of R^n.

    ``polynomials`` uses sparse terms [canonical rational string, e1, ..., en].
    ``formula`` is the ra_formula_validate Boolean/sign syntax.  ``n`` is positive.
    The returned CAD retains all cells and certificates; final_cells lists the
    terminal cell IDs.  universal/existential quantify every one of these cells.
    Samples are exact rational strings or ordered real-algebraic descriptors.
    No sampling result alone establishes a universal claim: sign invariance of
    the coefficient/reductum/subresultant CAD is the reason finite evaluation
    suffices.
    """
    if type(n) is not int or n < 1:
        raise ValueError("CAD dimension must be a positive integer")
    if formula is None:
        raise ValueError("a decision requires a Boolean polynomial formula")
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


# Symbolic layer. This file is embedded after the exact algebra kernel.
import hashlib
import itertools
import json
import math
import sys

class Unsupported(Exception):
    pass

def require(condition, message):
    if not condition:
        raise ValueError(message)

def fields(value, required, optional=()):
    require(isinstance(value, dict), 'record required')
    require(set(required) <= set(value) and set(value) <= set(required) | set(optional),
            'missing or unknown record fields: ' + str(sorted(set(value) ^ set(required))))

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()

def rational(value):
    require(isinstance(value, str) and re.fullmatch(r'-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?', value) is not None,
            'rational string required')
    result = Fraction(value)
    require(str(result) == value, 'rational must be reduced and canonical')
    return result

def natural(value, maximum=None):
    require(type(value) is int and value >= 0 and (maximum is None or value <= maximum), 'invalid natural number')
    return value

def named(values):
    require(isinstance(values, list), 'list required')
    identifiers = [x.get('id') if isinstance(x, dict) else None for x in values]
    require(all(isinstance(x, str) and x for x in identifiers) and len(set(identifiers)) == len(identifiers),
            'nonempty unique identifiers required')
    return sorted(values, key=lambda x: x['id'])

def zero(n):
    return {}

def constant(q, n):
    q = Fraction(q)
    return {(0,) * n: q} if q else {}

def variable(i, n):
    return {tuple(int(j == i) for j in range(n)): Fraction(1)}

def poly(value, n):
    require(isinstance(value, list), 'sparse polynomial list required')
    result = {}
    previous = None
    for term in value:
        require(isinstance(term, list) and len(term) == n + 1, 'polynomial term arity')
        q = rational(term[0])
        require(q != 0, 'zero polynomial terms must be omitted')
        exponents = tuple(natural(e) for e in term[1:])
        require(previous is None or previous < exponents, 'polynomial terms must be sorted and distinct')
        result[exponents] = q
        previous = exponents
    return result

def packed(p):
    return [[str(p[e])] + list(e) for e in sorted(p) if p[e]]

def add(p, q):
    return ra_mp_add(p, q)

def scale(p, q):
    return ra_mp_scale(p, Fraction(q))

def neg(p):
    return scale(p, -1)

def sub(p, q):
    return add(p, neg(q))

def mul(p, q):
    return ra_mp_mul(p, q)

def power(p, k, n):
    value = constant(1, n)
    while k:
        if k & 1:
            value = mul(value, p)
        k //= 2
        if k:
            p = mul(p, p)
    return value

def derivative(p, i):
    out = {}
    for e, q in p.items():
        if e[i]:
            k = list(e)
            k[i] -= 1
            out[tuple(k)] = q * e[i]
    return out

def peval(p, point):
    return sum((q * math.prod(x ** k for x, k in zip(point, e)) for e, q in p.items()), Fraction(0))

def pkey(p):
    return canonical(packed(p))

def rf(p, q, n):
    require(bool(q), 'identically zero denominator')
    if not p:
        return ({}, constant(1, n))
    if len(q) == 1 and (0,) * n in q:
        return (scale(p, 1 / q[(0,) * n]), constant(1, n))
    if p == q:
        # Denominator guards are recorded before cancellation by map parsing.
        return (constant(1, n), constant(1, n))
    return (p, q)

def rfpoly(p, n):
    return (p, constant(1, n))

def rfadd(a, b, n):
    return rf(add(mul(a[0], b[1]), mul(b[0], a[1])), mul(a[1], b[1]), n)

def rfsub(a, b, n):
    return rfadd(a, (neg(b[0]), b[1]), n)

def rfmul(a, b, n):
    return rf(mul(a[0], b[0]), mul(a[1], b[1]), n)

def rfpow(a, k, n):
    return rf(power(a[0], k, n), power(a[1], k, n), n)

def compose(p, values, n):
    out = rfpoly({}, n)
    for e, c in p.items():
        term = rfpoly(constant(c, n), n)
        for value, k in zip(values, e):
            if k:
                term = rfmul(term, rfpow(value, k, n), n)
        out = rfadd(out, term, n)
    return out

RELATIONS = ('=', '!=', '<', '<=', '>', '>=')
REVERSE = {'=':'=', '!=':'!=', '<':'>', '<=':'>=', '>':'<', '>=':'<='}

def relation(sign, op):
    return {'=':sign == 0, '!=':sign != 0, '<':sign < 0,
            '<=':sign <= 0, '>':sign > 0, '>=':sign >= 0}[op]

def atom(p, op):
    require(op in RELATIONS, 'unknown comparison')
    if not p or all(all(k == 0 for k in e) for e in p):
        q = sum(p.values(), Fraction(0))
        return relation((q > 0) - (q < 0), op)
    lead = p[max(p)]
    if lead < 0:
        op = REVERSE[op]
    p = scale(p, 1 / lead)
    return {'op':op, 'poly':packed(p)}

def AND(*args):
    out = []
    for f in args:
        if f is False:
            return False
        if f is not True:
            out.extend(f['args'] if isinstance(f, dict) and f.get('op') == 'and' else [f])
    unique = {canonical(f):f for f in out}
    out = [unique[k] for k in sorted(unique)]
    return True if not out else out[0] if len(out) == 1 else {'op':'and', 'args':out}

def OR(*args):
    out = []
    for f in args:
        if f is True:
            return True
        if f is not False:
            out.extend(f['args'] if isinstance(f, dict) and f.get('op') == 'or' else [f])
    unique = {canonical(f):f for f in out}
    out = [unique[k] for k in sorted(unique)]
    return False if not out else out[0] if len(out) == 1 else {'op':'or', 'args':out}

def NOT(f):
    if type(f) is bool:
        return not f
    return {'op':'not', 'args':[f]}

def IMPLIES(a, b):
    return OR(NOT(a), b)

def formula(value, n):
    if type(value) is bool:
        return value
    require(isinstance(value, dict) and 'op' in value, 'formula required')
    op = value['op']
    if op in RELATIONS:
        fields(value, ('op','poly'))
        return atom(poly(value['poly'], n), op)
    fields(value, ('op','args'))
    require(isinstance(value['args'], list), 'formula arguments list')
    args = [formula(f, n) for f in value['args']]
    if op == 'and':
        return AND(*args)
    if op == 'or':
        return OR(*args)
    if op == 'not' and len(args) == 1:
        return NOT(args[0])
    if op == 'implies' and len(args) == 2:
        return IMPLIES(*args)
    if op == 'iff' and len(args) == 2:
        return AND(IMPLIES(*args), IMPLIES(args[1],args[0]))
    raise ValueError('unsupported formula connective or arity')

def closed_formula(f):
    if type(f) is bool:
        return True
    return f['op'] in ('=','<=','>=') or (f['op'] in ('and','or') and all(closed_formula(x) for x in f['args']))

def rfatom(value, op):
    if op in ('=','!='):
        return atom(value[0], op)
    return atom(mul(*value), op)

def fcompose(f, values, old_n, n):
    if type(f) is bool:
        return f
    if f['op'] in RELATIONS:
        return rfatom(compose(poly(f['poly'], old_n), values, n), f['op'])
    args = [fcompose(x, values, old_n, n) for x in f['args']]
    return AND(*args) if f['op'] == 'and' else OR(*args) if f['op'] == 'or' else NOT(args[0])

def feval(f, point):
    if type(f) is bool:
        return f
    if f['op'] in RELATIONS:
        q = peval(poly(f['poly'], len(point)), point)
        return relation((q > 0) - (q < 0), f['op'])
    args = [feval(x, point) for x in f['args']]
    return all(args) if f['op'] == 'and' else any(args) if f['op'] == 'or' else not args[0]

def compile_formulas(formulas, n):
    terms = {}
    def collect(f):
        if type(f) is bool:
            return
        if f['op'] in RELATIONS:
            terms[canonical(f['poly'])] = f['poly']
        else:
            for a in f['args']:
                collect(a)
    for f in formulas:
        collect(f)
    keys = sorted(terms)
    indices = {key:i for i,key in enumerate(keys)}
    def convert(f):
        if type(f) is bool:
            return {'op':'true' if f else 'false'}
        if f['op'] in RELATIONS:
            return {'op':f['op'], 'poly':indices[canonical(f['poly'])]}
        return {'op':f['op'], 'args':[convert(a) for a in f['args']]}
    return [terms[key] for key in keys], [convert(f) for f in formulas]

class Evidence:
    def __init__(self):
        self.queries = []
        self.cache = {}

    def cad(self, fs, n):
        require(type(n) is int and n >= 1, 'CAD query needs a positive finite dimension')
        key = canonical([n,fs])
        if key in self.cache:
            return self.cache[key]
        ps, compiled = compile_formulas(fs, n)
        cad = ra_cad({'kind':'cad', 'variables':['v'+str(i) for i in range(n)],
                      'polynomials':ps, 'formula':{'op':'true'}, 'quantifiers':[]})
        final = [c for c in cad['cells'] if c['level'] == n]
        for c in final:
            c['values'] = [ra_formula_eval(f, c['signs']) for f in compiled]
        query = {'dimension':n, 'formulas':fs, 'cad':cad}
        index = len(self.queries)
        self.queries.append(query)
        value = (index, final, cad)
        self.cache[key] = value
        return value

    def quantified(self, f, n, quantifiers):
        require(type(n) is int and n >= 1, 'CAD query needs a positive finite dimension')
        require(isinstance(quantifiers,list) and len(quantifiers) <= n
                and all(q in ('exists','forall') for q in quantifiers),
                'quantifiers must be an ordered variable suffix')
        key=canonical(['quantified',n,f,quantifiers])
        if key in self.cache:
            return self.cache[key]
        names=['v'+str(i) for i in range(n)]
        ps,compiled=compile_formulas([f],n)
        free=n-len(quantifiers)
        cad=ra_cad({'kind':'cad','variables':names,'polynomials':ps,
                    'formula':compiled[0],
                    'quantifiers':[{'var':names[free+i],'kind':q}
                                   for i,q in enumerate(quantifiers)]})
        cells=[c for c in cad['cells'] if c['level']==free]
        index=len(self.queries)
        self.queries.append({'kind':'quantified','dimension':n,'formulas':[f],
                             'quantifiers':quantifiers,'cad':cad})
        value=(index,cells,cad)
        self.cache[key]=value
        return value

    def universal(self, f, n):
        index, cells, _ = self.cad([f], n)
        bad = next((c for c in cells if not c['values'][0]), None)
        return {'holds':bad is None, 'query':index,
                'counterexample':None if bad is None else {'cell':bad['id'], 'sample':bad['sample']}}

    def exists(self, f, n):
        index, cells, _ = self.cad([f], n)
        good = next((c for c in cells if c['values'][0]), None)
        return {'exists':good is not None, 'query':index,
                'witness':None if good is None else {'cell':good['id'], 'sample':good['sample']}}

def rational_points(n, height):
    values = {Fraction(0)}
    for h in range(1,height+1):
        values.update(Fraction(a,b) for b in range(1,h+1) for a in range(-h,h+1)
                      if max(abs(a),b) == h)
    def key(x):
        return (max(abs(x.numerator),x.denominator), x.denominator, abs(x.numerator), x.numerator < 0)
    sequence = sorted(values,key=key)
    return itertools.product(sequence, repeat=n)

def rational_witness(f, n, height):
    for point in rational_points(n, height):
        if feval(f, point):
            return [str(x) for x in point]
    return None

def map_read(value, n, out_n):
    require(isinstance(value,list) and value, 'nonempty piecewise map required')
    pieces = []
    for part in value:
        fields(part, ('when','value'))
        guard = formula(part['when'], n)
        require(closed_formula(guard), 'piecewise guards must be syntactically closed')
        require(isinstance(part['value'],list) and len(part['value']) == out_n, 'map output dimension')
        vals = []
        denoms = []
        for expr in part['value']:
            if isinstance(expr,list):
                p, q = poly(expr,n), constant(1,n)
            else:
                fields(expr,('numerator','denominator'))
                p,q = poly(expr['numerator'],n),poly(expr['denominator'],n)
                require(q, 'zero denominator')
            denoms.append(q)
            vals.append(rf(p,q,n))
        pieces.append({'guard':guard, 'values':vals, 'denominators':denoms})
    return pieces

def map_domain(pieces):
    return OR(*(p['guard'] for p in pieces))

def map_evaluate(pieces, point):
    for piece in pieces:
        if feval(piece['guard'],point):
            if any(peval(q,point) == 0 for q in piece['denominators']):
                return None
            return [peval(p,point)/peval(q,point) for p,q in piece['values']]
    return None

def map_valid(pieces, domain, n, evidence):
    obligations = [IMPLIES(domain,map_domain(pieces))]
    for p in pieces:
        obligations.append(IMPLIES(AND(domain,p['guard']),AND(*(atom(q,'!=') for q in p['denominators']))))
    for i,p in enumerate(pieces):
        for q in pieces[i+1:]:
            obligations.append(IMPLIES(AND(domain,p['guard'],q['guard']),
                                       AND(*(rfatom(rfsub(a,b,n),'=') for a,b in zip(p['values'],q['values'])))))
    result = evidence.universal(AND(*obligations),n)
    result['continuous_if_valid'] = True
    return result

def map_post(pieces, domain, post, n, evidence):
    return evidence.universal(AND(*(IMPLIES(AND(domain,p['guard']),fcompose(post,p['values'],n,n)) for p in pieces)),n)

def map_fixed(pieces, legal, n, evidence):
    variables = [rfpoly(variable(i,n),n) for i in range(n)]
    return evidence.universal(AND(*(IMPLIES(AND(legal,p['guard']),
                             AND(*(rfatom(rfsub(a,b,n),'=') for a,b in zip(p['values'],variables))))
                             for p in pieces)),n)

def map_compose_path(pieces, curve, n, interval=True):
    out = []
    for p in pieces:
        guard = fcompose(p['guard'],curve,n,1)
        if not Evidence().exists(AND(interval,guard),1)['exists']:
            continue
        vals=[]
        den=[]
        for a,b in p['values']:
            aa,bb=compose(a,curve,1),compose(b,curve,1)
            vals.append(rf(mul(aa[0],bb[1]),mul(aa[1],bb[0]),1))
        for q in p['denominators']:
            qq=compose(q,curve,1)
            den.extend([qq[0],qq[1]])
        out.append({'guard':guard,'values':vals,'denominators':den})
    return out

def map_json(pieces):
    return [{'when':p['guard'],'value':[{'numerator':packed(a),'denominator':packed(b)} for a,b in p['values']],
             'original_denominators':[packed(q) for q in p['denominators']]} for p in pieces]

def duplicate_free(pairs):
    result={}
    for key,value in pairs:
        require(key not in result,'duplicate JSON key')
        result[key]=value
    return result

def reject_number(value):
    raise ValueError('JSON floating-point/exponent/nonfinite literal forbidden')

def read_json(text):
    return json.loads(text,object_pairs_hook=duplicate_free,parse_float=reject_number,parse_constant=reject_number)

def check_cone_certificate(spec):
    fields(spec,('schema','id','dimension','kind','target','equalities','nonnegative','nonzero','certificate'))
    require(spec['schema']=='rational_cone/1','cone schema')
    n=natural(spec['dimension'])
    require(n>0,'positive polynomial dimension')
    require(spec['kind'] in ('nonnegative','infeasible'),'cone proof kind')
    target=poly(spec['target'],n)
    require(all(isinstance(spec[k],list) for k in ('equalities','nonnegative','nonzero')),
            'cone generators must be polynomial lists')
    equalities=[poly(p,n) for p in spec['equalities']]
    nonnegative=[poly(p,n) for p in spec['nonnegative']]
    nonzero=[poly(p,n) for p in spec['nonzero']]
    proof=spec['certificate']
    fields(proof,('ideal','preorder','monoid_powers'))
    require(isinstance(proof['ideal'],list) and isinstance(proof['preorder'],list),
            'ideal and preorder terms must be lists')
    total={}
    for term in proof['ideal']:
        fields(term,('index','multiplier'))
        i=natural(term['index'])
        require(i<len(equalities),'ideal generator index')
        total=add(total,mul(poly(term['multiplier'],n),equalities[i]))
    for term in proof['preorder']:
        fields(term,('factors','squares'))
        require(isinstance(term['squares'],list),'SOS squares must be a list')
        require(isinstance(term['factors'],list) and len(set(term['factors']))==len(term['factors']),'distinct preorder factors')
        factor=constant(1,n)
        for i in term['factors']:
            natural(i)
            require(i<len(nonnegative),'nonnegative generator index')
            factor=mul(factor,nonnegative[i])
        sos={}
        for sq in term['squares']:
            fields(sq,('weight','poly'))
            weight=rational(sq['weight'])
            require(weight>=0,'negative square weight')
            p=poly(sq['poly'],n)
            sos=add(sos,scale(mul(p,p),weight))
        total=add(total,mul(factor,sos))
    if spec['kind']=='infeasible':
        require(not target,'infeasibility identity target must be zero')
        require(isinstance(proof['monoid_powers'],list) and len(proof['monoid_powers'])==len(nonzero),'one monoid exponent per nonzero generator')
        monoid=constant(1,n)
        for p,k in zip(nonzero,proof['monoid_powers']):
            monoid=mul(monoid,power(p,natural(k),n))
        total=add(total,mul(monoid,monoid))
    else:
        require(proof['monoid_powers'] is None,'nonnegative proof does not use a monoid')
    require(total==target,'cone/ideal/monoid polynomial identity fails')
    return {'id':spec['id'],'status':'VERIFIED_RATIONAL_CONE','kind':spec['kind'],
            'identity':packed(total),'ambient_dimension':n,
            'scope':'exact identity; certificate existence is not assumed'}


# Continuous fixed-candidate audits. Embedded after kernel and common code.

def unit_interval():
    t = variable(0,1)
    return AND(atom(t,'>='),atom(sub(constant(1,1),t),'>='))

def semantic_at(polynomials, point):
    return [peval(p,point) for p in polynomials]

def path_certificate(kind, a, b, repair, ambient, legal, semantics, cue, n, evidence):
    interval = unit_interval()
    t = variable(0,1)
    curve = [rfpoly(add(constant(x,1),scale(t,y-x)),1) for x,y in zip(a,b)]
    input_legal=evidence.universal(IMPLIES(interval,fcompose(ambient,curve,n,1)),1)
    if not input_legal['holds']:
        return None
    if kind == 'segment':
        pieces = [{'guard':True,'values':curve,'denominators':[constant(1,1)] * n}]
    else:
        pieces = map_compose_path(repair,curve,n,interval)
    valid = map_valid(pieces,interval,1,evidence)
    if not valid['holds']:
        return None
    legality = evidence.universal(AND(*(IMPLIES(AND(interval,p['guard']),fcompose(legal,p['values'],n,1))
                                       for p in pieces)),1)
    if not legality['holds']:
        return None
    start=map_evaluate(pieces,[Fraction(0)])
    end=map_evaluate(pieces,[Fraction(1)])
    if start != list(a) or end != list(b) or not feval(cue,start) or feval(cue,end):
        return None
    target = semantic_at(semantics,a)
    preservation = evidence.universal(AND(*(IMPLIES(AND(interval,p['guard']),
                   AND(*(rfatom(rfsub(compose(s,p['values'],1),rfpoly(constant(v,1),1),1),'=')
                         for s,v in zip(semantics,target)))) for p in pieces)),1)
    if not preservation['holds']:
        return None
    event_formula=OR(*(AND(p['guard'],fcompose(cue,p['values'],n,1)) for p in pieces))
    event_query,cells,_=evidence.cad([interval,event_formula],1)
    events=[]
    for i,c in enumerate(cells):
        if c['dimension'] != 0 or not c['values'][0]:
            continue
        neighbors=[cells[j] for j in (i-1,i+1) if 0 <= j < len(cells) and cells[j]['values'][0]]
        if any(d['values'][1] != c['values'][1] for d in neighbors):
            events.append({'cell':c['id'],'time':c['sample'][0], 'cue':c['values'][1],
                           'adjacent':[{'cell':d['id'],'cue':d['values'][1]} for d in neighbors]})
    return {'kind':kind,'start':[str(x) for x in a],'end':[str(x) for x in b],
            'interval':['0','1'],'pieces':map_json(pieces),'continuous':valid,
            'ambient_input':input_legal,'legality':legality,'task_preservation':preservation,
            'endpoint_cue':[True,False],'event_query':event_query,'events':events}

def find_drag(spec, ambient, legal, semantics, cue, repair, repair_valid, n, evidence):
    height=spec['search_height']
    points=[p for p in rational_points(n,height) if feval(legal,p)]
    yes=[p for p in points if feval(cue,p)]
    no=[p for p in points if not feval(cue,p)]
    for a in yes:
        task=semantic_at(semantics,a)
        for b in no:
            if semantic_at(semantics,b) != task:
                continue
            for kind in spec['gestures']:
                if kind == 'repair_segment' and not repair_valid:
                    continue
                try:
                    proof=path_certificate(kind,a,b,repair,ambient,legal,semantics,cue,n,Evidence())
                except (ValueError,ZeroDivisionError):
                    proof=None
                if proof is not None:
                    return path_certificate(kind,a,b,repair,ambient,legal,semantics,cue,n,evidence)
    return None

def swap_formula(f,n):
    if n != 2:
        return f
    return fcompose(f,[rfpoly(variable(1,2),2),rfpoly(variable(0,2),2)],2,2)

def wall_audit(legal,cue,n,evidence):
    result=[]
    # CAD stack adjacency is exact within each coordinate fiber. Both planar
    # chart orders are used; no unsupported global adjacency is inferred.
    for transpose in range(2 if n==2 else 1):
        domain=swap_formula(legal,n) if transpose else legal
        predicate=swap_formula(cue,n) if transpose else cue
        query,cells,cad=evidence.cad([domain,predicate],n)
        dimension=max((c['dimension'] for c in cells if c['values'][0]),default=-1)
        cert=[]
        by_id={c['id']:c for c in cells}
        for c in cells:
            if not c['values'][0] or c['dimension'] != dimension-1 or c['kind'] != 'section':
                continue
            siblings=cad['cells'][c['parent']]['children']
            j=siblings.index(c['id'])
            adjacent=[by_id[siblings[k]] for k in (j-1,j+1) if 0<=k<len(siblings)]
            changed=[d for d in adjacent if d['values'][0] and d['values'][1] != c['values'][1]]
            if changed:
                cert.append({'cell':c['id'],'dimension':c['dimension'],'sample':c['sample'],
                             'cue':c['values'][1], 'different_adjacent_cells':[d['id'] for d in changed]})
        result.append({'coordinate_order':list(reversed(range(n))) if transpose else list(range(n)),
                       'query':query,'legal_dimension':dimension,'walls':cert})
    return {'scope':'coordinate_fiber_walls','global_commanded_reachability':'INCONCLUSIVE', 'charts':result}

def univariate_boundary(domain,predicate,evidence):
    query,cells,unused=evidence.cad([domain,predicate],1)
    boundary=[]
    for i,c in enumerate(cells):
        if c['dimension']!=0 or not c['values'][0]:
            continue
        neighbors=[cells[j] for j in (i-1,i+1) if 0<=j<len(cells) and cells[j]['values'][0]]
        changed=[d['id'] for d in neighbors if d['values'][1]!=c['values'][1]]
        if changed:
            boundary.append({'cell':c['id'],'dimension':0,'sample':c['sample'],
                             'opposite_adjacent_cells':changed})
    return {'method':'univariate_relative_boundary','complete':True,'query':query,'strata':boundary}

def product_factors(domain,n):
    parts=domain['args'] if isinstance(domain,dict) and domain.get('op')=='and' else [domain]
    axes=[[] for unused in range(n)]
    for part in parts:
        if type(part) is bool:
            if not part:
                return None
            continue
        if part['op'] not in RELATIONS:
            return None
        p=poly(part['poly'],n)
        deps={i for e in p for i,k in enumerate(e) if k}
        if len(deps)!=1:
            return None
        i=next(iter(deps))
        pp={ (e[i],):q for e,q in p.items() }
        axes[i].append(atom(pp,part['op']))
    return [AND(*parts) for parts in axes]

def regular_product(domain,n,evidence):
    factors=product_factors(domain,n)
    if factors is None:
        return None
    refs=[]
    for factor in factors:
        q,cells,unused=evidence.cad([factor],1)
        active=[c for c in cells if c['values'][0]]
        if not any(c['dimension']==1 for c in active):
            return None
        for i,c in enumerate(cells):
            if c['values'][0] and c['dimension']==0 and not any(
                    0<=j<len(cells) and cells[j]['values'][0] and cells[j]['dimension']==1 for j in (i-1,i+1)):
                return None
        refs.append(q)
    return refs

def global_boundary(legal,cue,repair,repair_ok,n,evidence):
    constant_true=evidence.universal(IMPLIES(legal,cue),n)
    constant_false=evidence.universal(IMPLIES(legal,NOT(cue)),n)
    if constant_true['holds'] or constant_false['holds']:
        return {'method':'constant_cue','complete':True,'strata':[],
                'proof':constant_true if constant_true['holds'] else constant_false}
    if n==1:
        return univariate_boundary(legal,cue,evidence)
    def dependencies(f):
        if type(f) is bool:
            return set()
        if f['op'] in RELATIONS:
            return {i for e in poly(f['poly'],n) for i,k in enumerate(e) if k}
        return set().union(*(dependencies(g) for g in f['args']))
    factors=product_factors(legal,n)
    deps=dependencies(cue)
    if n==2 and factors is not None and len(deps)==1:
        axis=next(iter(deps))
        embedding=[rfpoly(variable(0,1) if i==axis else {},1) for i in range(n)]
        predicate=fcompose(cue,embedding,n,1)
        one=univariate_boundary(factors[axis],predicate,evidence)
        other=1-axis
        q,cells,unused=evidence.cad([factors[other]],1)
        strata=[]
        for wall in one['strata']:
            for c in cells:
                if c['values'][0]:
                    sample=[None,None]
                    sample[axis]=wall['sample'][0]
                    sample[other]=c['sample'][0]
                    strata.append({'axis_cell':wall['cell'],'other_cell':c['id'],
                                   'dimension':c['dimension'],'sample':sample})
        return {'method':'product_relative_boundary','complete':True,'axis':axis,
                'axis_boundary':one,'other_query':q,'strata':strata}
    # A verified retraction R(x,y)=(x,f(x)) or (f(y),y) gives an exact
    # homeomorphism from its one-dimensional coordinate domain onto C.
    if n==2 and repair_ok and len(repair)==1 and repair[0]['guard'] is True:
        part=repair[0]
        for axis in range(n):
            if rfsub(part['values'][axis],rfpoly(variable(axis,n),n),n)[0]:
                continue
            polynomials=[p for value in part['values'] for p in value]+part['denominators']
            if any(any(k and i!=axis for i,k in enumerate(e)) for p in polynomials for e in p):
                continue
            def reduce(p):
                return {(e[axis],):q for e,q in p.items()}
            parametrization=[(reduce(p),reduce(q)) for p,q in part['values']]
            denominators=[reduce(p) for p in part['denominators']]
            d=AND(*(atom(q,'!=') for q in denominators),fcompose(legal,parametrization,n,1))
            pc=fcompose(cue,parametrization,n,1)
            boundary=univariate_boundary(d,pc,evidence)
            boundary.update({'method':'graph_homeomorphism','axis':axis,
                             'parametrization':[{'numerator':packed(p),'denominator':packed(q)} for p,q in parametrization],
                             'image_strata':[{'parameter_cell':s['cell'],'parameter_sample':s['sample'],
                                             'dimension':s['dimension'],'codimension':1} for s in boundary['strata']]})
            return boundary
    # On a product of one-dimensional domains without isolated points, a
    # nonzero polynomial has zero set with empty relative interior. Equality
    # boundaries (and strict inequalities with known constant weak sign) follow.
    if isinstance(cue,dict) and cue.get('op') in RELATIONS:
        regularity=regular_product(legal,n,evidence)
        p=poly(cue['poly'],n)
        if legal is True:
            gradient={}
            for i in range(n):
                d=derivative(p,i)
                gradient=add(gradient,mul(d,d))
            regular_level=evidence.universal(IMPLIES(atom(p,'='),atom(gradient,'>')),n)
            if regular_level['holds']:
                query,cells,unused=evidence.cad([atom(p,'=')],n)
                return {'method':'regular_zero_level','complete':True,'regularity_proof':regular_level,
                        'query':query,'strata':[{'cell':c['id'],'dimension':c['dimension'],
                                               'codimension':n-c['dimension'],'sample':c['sample']}
                                              for c in cells if c['values'][0]]}
        use_zero=cue['op'] in ('=','!=')
        sign_proof=None
        if regularity is not None and cue['op'] in ('>','>=','<','<='):
            # A fixed weak sign makes the cue differ only on its zero set.
            direction='>=' if cue['op'] in ('>','<=') else '<='
            sign_proof=evidence.universal(IMPLIES(legal,atom(p,direction)),n)
            use_zero=sign_proof['holds']
        if regularity is not None and use_zero:
            query,cells,unused=evidence.cad([legal,atom(p,'=')],n)
            return {'method':'polynomial_zero_set_on_regular_product','complete':True,
                    'regularity_queries':regularity,'weak_sign_proof':sign_proof,'query':query,
                    'strata':[{'cell':c['id'],'dimension':c['dimension'],'codimension':n-c['dimension'],
                               'sample':c['sample']} for c in cells if all(c['values'])]}
    # General exact RCF closure formula in any finite state dimension. The
    # auxiliary variables are epsilon and a second point. Infinity or an
    # arbitrary number of gesture iterations is not encoded here.
    m=2*n+1
    xs=[rfpoly(variable(i,m),m) for i in range(n)]
    ys=[rfpoly(variable(n+1+i,m),m) for i in range(n)]
    eps=variable(n,m)
    cx=fcompose(legal,xs,n,m);cy=fcompose(legal,ys,n,m)
    px=fcompose(cue,xs,n,m);py=fcompose(cue,ys,n,m)
    opposite=OR(AND(px,NOT(py)),AND(NOT(px),py))
    near=[]
    for x,y in zip(xs,ys):
        difference=sub(y[0],x[0])
        near.extend([atom(sub(eps,difference),'>'),atom(add(eps,difference),'>')])
    quantified=AND(cx,IMPLIES(atom(eps,'>'),AND(cy,opposite,*near)))
    ps,compiled=compile_formulas([quantified],m)
    variables=['x'+str(i) for i in range(n)]+['epsilon']+['y'+str(i) for i in range(n)]
    quantifiers=[{'var':'epsilon','kind':'forall'}]+[{'var':'y'+str(i),'kind':'exists'} for i in range(n)]
    cad=ra_cad({'kind':'cad','variables':variables,'polynomials':ps,
                'formula':compiled[0],'quantifiers':quantifiers})
    q=len(evidence.queries)
    evidence.queries.append({'kind':'relative_boundary_qe','dimension':m,'formulas':[quantified],'cad':cad})
    strata=[{'cell':c['id'],'dimension':c['dimension'],'sample':c['sample']}
            for c in cad['cells'] if c['level']==n and c.get('truth')]
    return {'method':'real_closed_field_relative_boundary','complete':True,'query':q,'strata':strata}

def audit_view(view,repair,repair_ok,ambient,legal,n,height,evidence):
    if 'projection' in view:
        return audit_rational_view(view,repair,repair_ok,ambient,legal,n,height,evidence)
    fields(view,('id','coordinates','domain','repair'))
    indices=view['coordinates']
    require(isinstance(indices,list) and indices and len(set(indices)) == len(indices), 'view indices')
    for i in indices:
        natural(i,n-1)
    k=len(indices)
    vdomain=formula(view['domain'],k)
    vrepa=map_read(view['repair'],k,k)
    projection=[rfpoly(variable(i,n),n) for i in indices]
    coverage=evidence.universal(IMPLIES(ambient,fcompose(vdomain,projection,k,n)),n)
    vvalid=map_valid(vrepa,vdomain,k,evidence)
    output={'id':view['id'],'projection_coverage':coverage,'view_map':vvalid}
    if not repair_ok or not coverage['holds'] or not vvalid['holds']:
        output.update({'commutes':None,'status':'INVALID_REPAIR_OR_VIEW','witness':None})
        return output
    equalities=[]
    for p in repair:
        left=[p['values'][i] for i in indices]
        for q in vrepa:
            guard=AND(ambient,p['guard'],fcompose(q['guard'],projection,k,n))
            right=[]
            for a,b in q['values']:
                aa,bb=compose(a,projection,n),compose(b,projection,n)
                right.append(rf(mul(aa[0],bb[1]),mul(aa[1],bb[0]),n))
            equalities.append(IMPLIES(guard,AND(*(rfatom(rfsub(a,b,n),'=') for a,b in zip(left,right)))))
    commutation=AND(*equalities)
    proof=evidence.universal(commutation,n)
    witness=None
    if not proof['holds']:
        point=rational_witness(AND(ambient,NOT(commutation)),n,height)
        if point is not None:
            state=[Fraction(x) for x in point]
            repaired=map_evaluate(repair,state)
            left=[repaired[i] for i in indices]
            right=map_evaluate(vrepa,[state[i] for i in indices])
            witness={'kind':'rational','state':point,'left':[str(x) for x in left],
                     'right':[str(x) for x in right], 'selection':'first_in_declared_coordinate_product_order'}
        else:
            witness={'kind':'real_algebraic_cell','certificate':proof['counterexample']}
    output.update({'commutes':proof['holds'],'status':'COMMUTES' if proof['holds'] else 'NONCOMMUTING',
                   'proof':proof,'witness':witness})
    projection_map=[{'guard':True,'values':projection,'denominators':[constant(1,n)]*k}]
    output['projected_legal_retraction']=audit_projected_view_retraction(
        projection_map,vrepa,ambient,legal,n,k,proof,evidence)
    return output

def rational_map_substitute(value,inputs,n):
    numerator,denominator=value
    a,b=compose(numerator,inputs,n),compose(denominator,inputs,n)
    return rf(mul(a[0],b[1]),mul(a[1],b[0]),n)

def audit_rational_view(view,repair,repair_ok,ambient,legal,n,height,evidence):
    fields(view,('id','dimension','projection','domain','repair'))
    k=natural(view['dimension'])
    require(k>0,'view dimension must be positive')
    projection=map_read(view['projection'],n,k)
    vdomain=formula(view['domain'],k)
    vrepa=map_read(view['repair'],k,k)
    projection_valid=map_valid(projection,ambient,n,evidence)
    coverage=evidence.universal(AND(*(IMPLIES(AND(ambient,p['guard']),
                         fcompose(vdomain,p['values'],k,n)) for p in projection)),n)
    vvalid=map_valid(vrepa,vdomain,k,evidence)
    output={'id':view['id'],'projection_kind':'piecewise_rational',
            'projection_map':projection_valid,'projection_coverage':coverage,'view_map':vvalid}
    if not repair_ok or not projection_valid['holds'] or not coverage['holds'] or not vvalid['holds']:
        output.update({'commutes':None,'status':'INVALID_REPAIR_OR_VIEW','witness':None})
        return output
    equalities=[]
    for p in repair:
        for left_projection in projection:
            left_guard=AND(ambient,p['guard'],
                           fcompose(left_projection['guard'],p['values'],n,n))
            if not evidence.exists(left_guard,n)['exists']:
                continue
            left=[rational_map_substitute(v,p['values'],n) for v in left_projection['values']]
            for right_projection in projection:
                for q in vrepa:
                    guard=AND(left_guard,right_projection['guard'],
                              fcompose(q['guard'],right_projection['values'],k,n))
                    if not evidence.exists(guard,n)['exists']:
                        continue
                    right=[rational_map_substitute(v,right_projection['values'],n) for v in q['values']]
                    equalities.append(IMPLIES(guard,AND(*(rfatom(rfsub(a,b,n),'=')
                                                     for a,b in zip(left,right)))))
    commutation=AND(*equalities)
    proof=evidence.universal(commutation,n)
    witness=None
    if not proof['holds']:
        point=rational_witness(AND(ambient,NOT(commutation)),n,height)
        if point is not None:
            state=[Fraction(x) for x in point]
            left=map_evaluate(projection,map_evaluate(repair,state))
            right=map_evaluate(vrepa,map_evaluate(projection,state))
            witness={'kind':'rational','state':point,'left':[str(x) for x in left],
                     'right':[str(x) for x in right],
                     'selection':'first_in_declared_coordinate_product_order'}
        else:
            witness={'kind':'real_algebraic_cell','certificate':proof['counterexample']}
    output.update({'commutes':proof['holds'],'status':'COMMUTES' if proof['holds'] else 'NONCOMMUTING',
                   'proof':proof,'witness':witness})
    output['projected_legal_retraction']=audit_projected_view_retraction(
        projection,vrepa,ambient,legal,n,k,proof,evidence)
    return output

def audit_projected_view_retraction(projection,vrepa,ambient,legal,n,k,commutation,evidence):
    if commutation['holds']:
        return {'holds':True,'scope':'projection(ambient) onto projection(legal)',
                'route':'commutation_with_certified_global_retraction',
                'commutation_query':commutation['query']}
    fixed=[]
    branches=[]
    for p in projection:
        for q in vrepa:
            guard=AND(ambient,p['guard'],fcompose(q['guard'],p['values'],k,n))
            if not evidence.exists(guard,n)['exists']:
                continue
            right=[rational_map_substitute(v,p['values'],n) for v in q['values']]
            fixed.append(IMPLIES(AND(legal,guard),
                         AND(*(rfatom(rfsub(a,b,n),'=') for a,b in zip(p['values'],right)))))
            branches.append((guard,right))
    fixed_proof=evidence.universal(AND(*fixed),n)
    m=2*n
    xs=[rfpoly(variable(i,m),m) for i in range(n)]
    cs=[rfpoly(variable(n+i,m),m) for i in range(n)]
    terms=[]
    for guard,right in branches:
        lifted_right=[rational_map_substitute(v,xs,m) for v in right]
        for p in projection:
            lifted_left=[rational_map_substitute(v,cs,m) for v in p['values']]
            terms.append(AND(fcompose(guard,xs,n,m),fcompose(legal,cs,n,m),
                             fcompose(p['guard'],cs,n,m),
                             AND(*(rfatom(rfsub(a,b,m),'=')
                                   for a,b in zip(lifted_left,lifted_right)))))
    statement=IMPLIES(fcompose(ambient,xs,n,m),OR(*terms))
    query,cells,unused=evidence.quantified(statement,m,['forall']*n+['exists']*n)
    range_holds=cells[0]['truth']
    return {'holds':fixed_proof['holds'] and range_holds,
            'scope':'projection(ambient) onto projection(legal)',
            'route':'exact_fixed_point_and_image_range_queries',
            'fixes_projected_legal':fixed_proof,
            'image_range':{'holds':range_holds,'query':query}}

def audit_margin(item,ambient,legal,n,evidence):
    fields(item,('id','poly','lower_bound','gradient_bound_squared','perturbation'))
    p=poly(item['poly'],n)
    m=rational(item['lower_bound'])
    bound=rational(item['gradient_bound_squared'])
    epsilon=rational(item['perturbation'])
    require(m>=0 and bound>=0 and epsilon>=0,'margin/bound/perturbation must be nonnegative')
    nonnegative=evidence.universal(IMPLIES(legal,atom(p,'>=')),n)
    positive=evidence.universal(IMPLIES(legal,atom(p,'>')),n)
    at_zero=evidence.exists(AND(legal,atom(p,'=')),n)
    lower=evidence.universal(IMPLIES(legal,atom(sub(p,constant(m,n)),'>=')),n)
    grad={}
    for i in range(n):
        dp=derivative(p,i)
        grad=add(grad,mul(dp,dp))
    derivative_bound=evidence.universal(IMPLIES(ambient,atom(sub(constant(bound,n),grad),'>=')),n)
    safe=lower['holds'] and derivative_bound['holds'] and m>0 and bound*epsilon*epsilon<m*m
    radius_squared=str(m*m/bound) if bound>0 and lower['holds'] and derivative_bound['holds'] else None
    return {'id':item['id'],'metric':'declared_polynomial_slack',
            'nonnegative':nonnegative,'pointwise_positive':positive,'zero_attainment':at_zero,
            'zero_infimum_certified':nonnegative['holds'] and at_zero['exists'],
            'lower_bound':str(m),'lower_bound_proof':lower,
            'gradient_bound_squared':str(bound),'gradient_bound_proof':derivative_bound,
            'safe_radius_squared_lower_bound':radius_squared,
            'perturbation':str(epsilon),'quantization_safe':safe,
            'safety_scope':'Euclidean perturbations whose straight segment stays in ambient',
            'uniform_positive_certified':lower['holds'] and m>0}

def audit_repair_conditioning(repair,valid,ambient,bound,n,evidence):
    if bound is None:
        return None
    b=rational(bound)
    require(b>=0,'repair Frobenius bound must be nonnegative')
    if not valid:
        return {'bound_squared':str(b),'status':'INVALID_REPAIR','proof':None}
    obligations=[]
    gradients=[]
    for part in repair:
        norm=rfpoly({},n)
        for numerator,denominator in part['values']:
            for i in range(n):
                dn=sub(mul(derivative(numerator,i),denominator),mul(numerator,derivative(denominator,i)))
                dd=mul(denominator,denominator)
                slope=rf(dn,dd,n)
                norm=rfadd(norm,rfmul(slope,slope,n),n)
        residual=rfsub(rfpoly(constant(b,n),n),norm,n)
        obligations.append(IMPLIES(AND(ambient,part['guard']),rfatom(residual,'>=')))
        gradients.append({'numerator':packed(norm[0]),'denominator':packed(norm[1])})
    proof=evidence.universal(AND(*obligations),n)
    return {'bound_squared':str(b),'status':'CERTIFIED' if proof['holds'] else 'FROBENIUS_BOUND_REFUTED',
            'proof':proof,'branch_frobenius_norm_squared':gradients,
            'scope':'Lipschitz bound on ambient straight segments; finite semialgebraic branch subdivision'}

def audit_history_path(item,legal,semantics,n,evidence):
    fields(item,('id','path','base','observation'))
    require(isinstance(item['base'],list) and isinstance(item['observation'],list),
            'base and observation must be polynomial lists')
    path=map_read(item['path'],1,n)
    base=[poly(p,n) for p in item['base']]
    observation=[poly(p,n) for p in item['observation']]
    interval=unit_interval()
    valid=map_valid(path,interval,1,evidence)
    output={'id':item['id'],'continuous':valid}
    if not valid['holds']:
        output['status']='INVALID_PATH'
        return output
    legality=evidence.universal(AND(*(IMPLIES(AND(interval,p['guard']),fcompose(legal,p['values'],n,1))
                                       for p in path)),1)
    output['legality']=legality
    if not legality['holds']:
        output['status']='ILLEGAL_PATH'
        return output
    start=map_evaluate(path,[Fraction(0)])
    end=map_evaluate(path,[Fraction(1)])
    initial_base=semantic_at(base,start);final_base=semantic_at(base,end)
    initial_observation=semantic_at(observation,start);final_observation=semantic_at(observation,end)
    task=semantic_at(semantics,start)
    preservation=evidence.universal(AND(*(IMPLIES(AND(interval,p['guard']),
                   AND(*(rfatom(rfsub(compose(s,p['values'],1),rfpoly(constant(v,1),1),1),'=')
                         for s,v in zip(semantics,task)))) for p in path)),1)
    base_return=initial_base==final_base
    observed_change=initial_observation!=final_observation
    output.update({'start':[str(x) for x in start],'end':[str(x) for x in end],
                   'base_start':[str(x) for x in initial_base],'base_end':[str(x) for x in final_base],
                   'observation_start':[str(x) for x in initial_observation],
                   'observation_end':[str(x) for x in final_observation],
                   'state_changed':start!=end,'base_return':base_return,'observable_change':observed_change,
                   'task_preservation':preservation,
                   'status':'OBSERVABLE_BASE_RETURN' if base_return and observed_change else 'VERIFIED_CONTINUOUS_PATH',
                   'scope':'exact path and base-return witness; covering property and epistemic equivalence are separate obligations'})
    return output

def audit_candidate(spec,evidence):
    fields(spec,('schema','id','contract','variables','ambient','legal','semantics','repair',
                 'gestures','search_height','cues','views','margins'),
                 ('repair_frobenius_bound_squared','history_paths','gesture_families',
                  'slack_infima','observation_audits','quantizers','task_separations'))
    require(spec['schema']=='symbolic_candidate/1','candidate schema')
    variables=spec['variables']
    require(isinstance(variables,list) and variables and len(set(variables))==len(variables)
            and all(isinstance(x,str) and x for x in variables),'distinct variable names required')
    require(isinstance(spec['id'],str) and spec['id'] and isinstance(spec['contract'],str) and spec['contract'], 'candidate identifiers')
    n=len(variables)
    height=natural(spec['search_height'],8)
    require(height>0,'positive rational search height')
    require(isinstance(spec['gestures'],list) and len(set(spec['gestures']))==len(spec['gestures'])
            and all(x in ('segment','repair_segment') for x in spec['gestures']),'unsupported gesture grammar')
    ambient=formula(spec['ambient'],n)
    legal=AND(ambient,formula(spec['legal'],n))
    require(isinstance(spec['semantics'],list),'semantic polynomial list')
    semantics=[poly(p,n) for p in spec['semantics']]
    nonempty=evidence.exists(legal,n)
    ambient_nonempty=evidence.exists(ambient,n)
    repair=[] if spec['repair'] is None else map_read(spec['repair'],n,n)
    repair_report={'available':bool(repair),'valid':False}
    if repair:
        defined=map_valid(repair,ambient,n,evidence)
        repair_report['continuous_map']=defined
        if defined['holds']:
            target=map_post(repair,ambient,legal,n,evidence)
            fixed=map_fixed(repair,legal,n,evidence)
            repair_report.update({'maps_to_legal':target,'fixes_legal':fixed,
                                  'valid':target['holds'] and fixed['holds'] and nonempty['exists']})
    cues=[]
    for c in named(spec['cues']):
        fields(c,('id','predicate','meaning'))
        predicate=formula(c['predicate'],n)
        meaning=formula(c['meaning'],n)
        invariant=evidence.universal(IMPLIES(legal,predicate),n)
        warrant=evidence.universal(IMPLIES(AND(legal,predicate),meaning),n)
        drag=None if invariant['holds'] else find_drag(spec,ambient,legal,semantics,predicate,repair,repair_report['valid'],n,evidence)
        cues.append({'id':c['id'],'universal_on_legal':invariant,'warrant':warrant,
                     'drag':drag,'reachability_status':'REFUTED_BY_LEGAL_DRAG' if drag else
                        'UNIVERSAL_CUE' if invariant['holds'] else 'NO_WITNESS_IN_BOUNDED_GESTURE_SEARCH',
                     'walls':wall_audit(legal,predicate,n,evidence),
                     'relative_boundary':global_boundary(legal,predicate,repair,repair_report['valid'],n,evidence)})
    views=[audit_view(v,repair,repair_report['valid'],ambient,legal,n,height,evidence) for v in named(spec['views'])]
    margins=[audit_margin(m,ambient,legal,n,evidence) for m in named(spec['margins'])]
    conditioning=audit_repair_conditioning(repair,repair_report['valid'],ambient,
                   spec.get('repair_frobenius_bound_squared'),n,evidence)
    histories=[audit_history_path(h,legal,semantics,n,evidence) for h in named(spec.get('history_paths',[]))]
    families=named(spec.get('gesture_families',[]))
    family_reports=audit_gesture_families(families,ambient,legal,semantics,spec['cues'],n,height,evidence) if families else []
    if families:
        for cue in cues:
            references=[{'family':family['id'],'refutation_index':i}
                        for family in family_reports for i,refutation in enumerate(family['refutations'])
                        if refutation['cue']==cue['id'] and refutation['exists']]
            cue['family_refutations']=references
            cue['family_refutation_search_complete']=all(family['status'] in
                    ('VALID_GESTURE_FAMILY','EMPTY_CONTROL_DOMAIN') for family in family_reports)
            if references and cue['drag'] is None:
                cue['reachability_status']='REFUTED_BY_DECLARED_GESTURE_FAMILY'
    slack_infima=[audit_slack_infimum(h,legal,n,evidence) for h in named(spec.get('slack_infima',[]))]
    observation_audits=[audit_observation_adequacy(h,legal,semantics,n,evidence)
                        for h in named(spec.get('observation_audits',[]))]
    quantizers=[audit_quantizer(h,legal,semantics,n,evidence) for h in named(spec.get('quantizers',[]))]
    task_separations=[audit_task_separation(h,legal,semantics,n,evidence)
                      for h in named(spec.get('task_separations',[]))]
    quality={'table_free':True,'ambient_dimension':n,'repair_valid':repair_report['valid'],
             'commuting_views':sorted(v['id'] for v in views if v['commutes'] is True),
             'universal_cues':sorted(c['id'] for c in cues if c['universal_on_legal']['holds']),
             'refuted_cues':sorted(c['id'] for c in cues if c['drag'] is not None or c.get('family_refutations')),
             'uniform_margin_bounds':{m['id']:m['lower_bound'] if m['lower_bound_proof']['holds'] else None for m in margins},
             'gradient_bounds_squared':{m['id']:m['gradient_bound_squared'] if m['gradient_bound_proof']['holds'] else None for m in margins}}
    return {'id':spec['id'],'contract':spec['contract'],'schema':'symbolic_candidate_audit/1',
            'table_free':True,'policy_scope':'strict declarative polynomial and closed-piece rational syntax',
            'ambient_nonempty':ambient_nonempty,'legal_nonempty':nonempty,'repair':repair_report,
            'cues':cues,'views':views,'margins':margins,'conditioning':conditioning,
            'history_paths':histories,'gesture_families':family_reports,
            'slack_infima':slack_infima,'observation_audits':observation_audits,
            'quantizers':quantizers,'task_separations':task_separations,'quality':quality}

def compare_candidates(left,right):
    result={'left':left['id'],'right':right['id'],'scope':'verified_guarantee_vectors', 'coordinates':[]}
    if left['contract'] != right['contract'] or not left['legal_nonempty']['exists'] or not right['legal_nonempty']['exists']:
        result.update({'verdict':'unavailable','reason':'different contracts or empty legal locus'})
        return result
    a,b=left['quality'],right['quality']
    types={'table_free':'up','ambient_dimension':'down','repair_valid':'up','commuting_views':'superset',
           'universal_cues':'superset','uniform_margin_bounds':'map_up',
           'gradient_bounds_squared':'map_down'}
    orders=[]
    for name,kind in types.items():
        x,y=a[name],b[name]
        if kind in ('superset','subset'):
            xset,yset=set(x),set(y)
            better=(xset>=yset) if kind=='superset' else (xset<=yset)
            worse=(xset<=yset) if kind=='superset' else (xset>=yset)
        elif kind.startswith('map_'):
            if set(x)!=set(y) or any(v is None for v in list(x.values())+list(y.values())):
                better=worse=None
            else:
                signs=[(Fraction(x[k])>Fraction(y[k]))-(Fraction(x[k])<Fraction(y[k])) for k in x]
                if kind=='map_down':
                    signs=[-s for s in signs]
                better=all(s>=0 for s in signs)
                worse=all(s<=0 for s in signs)
        else:
            better=(x>=y) if kind=='up' else (x<=y)
            worse=(x<=y) if kind=='up' else (x>=y)
        order='unknown' if better is None else 'equal' if better and worse else 'better' if better else 'worse' if worse else 'incomparable'
        orders.append(order)
        result['coordinates'].append({'name':name,'left':x,'right':y,'order':order})
    if 'unknown' in orders:
        verdict='unavailable'
    elif all(o=='equal' for o in orders):
        verdict='equivalent'
    elif all(o in ('equal','better') for o in orders):
        verdict='left_dominates'
    elif all(o in ('equal','worse') for o in orders):
        verdict='right_dominates'
    else:
        verdict='incomparable'
    result.update({'verdict':verdict,'left_advantages':[r['name'] for r in result['coordinates'] if r['order']=='better'],
                   'right_advantages':[r['name'] for r in result['coordinates'] if r['order']=='worse']})
    return result


# Automatic finite-grammar free-proof synthesis.
# Embedded after kernel.py and common.py; no imports or command-line interface.


def sy_rational_alphabet(value, name):
    require(isinstance(value, list) and value, name + ' must be a nonempty list')
    values = [rational(x) for x in value]
    require(len(set(values)) == len(values), name + ' has duplicate entries')
    require(Fraction(0) in values and Fraction(1) in values,
            name + ' must explicitly include 0 and 1')
    return sorted(values)


def sy_polynomial_dependencies(p):
    return sorted({i for exponent in p for i, k in enumerate(exponent) if k})


def sy_formula_dependencies(f, n):
    if type(f) is bool:
        return []
    if f['op'] in RELATIONS:
        return sy_polynomial_dependencies(poly(f['poly'], n))
    return sorted({i for arg in f['args'] for i in sy_formula_dependencies(arg, n)})


def sy_read_policy(value, parameter_count, n):
    fields(value, ('coordinate_grammar', 'observations', 'wrappers', 'gram', 'axioms', 'active_axioms'))
    grammar = value['coordinate_grammar']
    fields(grammar, ('constants', 'coefficients', 'max_terms'))
    constants = sy_rational_alphabet(grammar['constants'], 'constant alphabet')
    coefficients = sy_rational_alphabet(grammar['coefficients'], 'coefficient alphabet')
    max_terms = natural(grammar['max_terms'], parameter_count)
    observations = value['observations']
    require(isinstance(observations, list) and all(isinstance(x, str) for x in observations),
            'observation names must be strings')
    require(len(set(observations)) == len(observations), 'duplicate observation primitive')
    wrappers = value['wrappers']
    fields(wrappers, ('operations', 'max_depth'))
    operations = wrappers['operations']
    require(isinstance(operations, list) and all(isinstance(x, str) for x in operations),
            'wrapper names must be strings')
    require(len(set(operations)) == len(operations), 'duplicate wrapper operation')
    depth = natural(wrappers['max_depth'])
    forbidden_names = {'answer', 'oracle', 'target', 'claim_value', 'evaluate_target',
                       'plot_answer', 'post_hoc_plot'}
    forbidden = sorted((set(observations) | set(operations)) & forbidden_names)
    require(set(observations) <= {'coord', 'quadrance', 'orient'} | forbidden_names,
            'unknown native observation')
    require(set(operations) <= {'square', 'neg'} | forbidden_names,
            'unknown observation wrapper')
    gram = value['gram']
    require(isinstance(gram, list) and len(gram) == 2 and
            all(isinstance(row, list) and len(row) == 2 for row in gram),
            'Gram matrix must have two rows and two columns')
    gram = [[poly(entry, n) for entry in row] for row in gram]
    require(gram[0][1] == gram[1][0], 'Gram matrix must be exactly symmetric')
    require(all(i >= parameter_count for row in gram for entry in row
                for i in sy_polynomial_dependencies(entry)),
            'Gram entries may depend only on layout variables')
    axioms = []
    for item in named(value['axioms']):
        fields(item, ('id', 'formula'))
        f = formula(item['formula'], n)
        require(all(i >= parameter_count for i in sy_formula_dependencies(f, n)),
                'ambient axioms may depend only on layout variables')
        axioms.append({'id': item['id'], 'formula': f})
    active = value['active_axioms']
    require(isinstance(active, list) and all(isinstance(x, str) for x in active),
            'active axioms must be a list of identifiers')
    require(len(set(active)) == len(active), 'duplicate active axiom')
    require(set(active) <= {a['id'] for a in axioms}, 'unknown active axiom')
    return {'constants': constants, 'coefficients': coefficients, 'max_terms': max_terms,
            'observations': sorted(observations), 'operations': sorted(operations),
            'max_depth': depth, 'gram': gram, 'axioms': axioms,
            'active_axioms': sorted(active), 'forbidden': forbidden}


def sy_affine_node(c, coefficients):
    return {'op': 'affine', 'constant': str(c), 'coefficients': [str(x) for x in coefficients]}


def sy_point(x, y):
    return {'op': 'point', 'coordinates': [x, y]}


def sy_expand_coordinate(node, parameter_count, n):
    fields(node, ('op', 'constant', 'coefficients'))
    require(node['op'] == 'affine' and isinstance(node['coefficients'], list) and
            len(node['coefficients']) == parameter_count, 'invalid affine constructor')
    result = constant(rational(node['constant']), n)
    for i, value in enumerate(node['coefficients']):
        result = add(result, scale(variable(i, n), rational(value)))
    return result


def sy_expand_point(node, parameter_count, n):
    fields(node, ('op', 'coordinates'))
    require(node['op'] == 'point' and isinstance(node['coordinates'], list) and
            len(node['coordinates']) == 2, 'invalid point constructor')
    return [sy_expand_coordinate(x, parameter_count, n) for x in node['coordinates']]


def sy_expand_observation(node, parameter_count, n, gram):
    require(isinstance(node, dict) and isinstance(node.get('op'), str), 'invalid observation program')
    operation = node['op']
    if operation == 'coord':
        fields(node, ('op', 'axis', 'point'))
        require(type(node['axis']) is int and node['axis'] in (0, 1), 'coordinate axis is invalid')
        return sy_expand_point(node['point'], parameter_count, n)[node['axis']]
    if operation == 'orient':
        fields(node, ('op', 'origin', 'points'))
        require(node['origin'] == 'native_origin' and isinstance(node['points'], list) and
                len(node['points']) == 2, 'orientation requires two vectors from the native origin')
        p, q = [sy_expand_point(x, parameter_count, n) for x in node['points']]
        return sub(mul(p[0], q[1]), mul(p[1], q[0]))
    if operation == 'quadrance':
        fields(node, ('op', 'origin', 'point'))
        require(node['origin'] == 'native_origin', 'quadrance origin is invalid')
        x, y = sy_expand_point(node['point'], parameter_count, n)
        return add(add(mul(gram[0][0], mul(x, x)), scale(mul(gram[0][1], mul(x, y)), 2)),
                   mul(gram[1][1], mul(y, y)))
    if operation in ('square', 'neg'):
        fields(node, ('op', 'arg'))
        p = sy_expand_observation(node['arg'], parameter_count, n, gram)
        return mul(p, p) if operation == 'square' else scale(p, -1)
    raise ValueError('forbidden or unknown observation operation')


def sy_catalogue(policy, parameter_count, n):
    """Enumerate the complete policy grammar. This function has no target input."""
    coordinate_map = {}
    for coefficients in itertools.product(policy['coefficients'], repeat=parameter_count):
        if sum(x != 0 for x in coefficients) > policy['max_terms']:
            continue
        for c in policy['constants']:
            node = sy_affine_node(c, coefficients)
            p = sy_expand_coordinate(node, parameter_count, n)
            coordinate_map.setdefault(pkey(p), {'poly': p, 'node': node})
    coordinates = [coordinate_map[k] for k in sorted(coordinate_map)]
    origin_coordinate = coordinate_map[pkey({})]['node']
    catalogue = {}
    attempts = 0

    def insert(p, program, depth):
        nonlocal attempts
        attempts += 1
        key = pkey(p)
        if key in catalogue:
            return None
        record = {'poly': p, 'program': program, 'depth': depth}
        catalogue[key] = record
        return record

    if 'coord' in policy['observations']:
        for coordinate in coordinates:
            insert(coordinate['poly'], {'op': 'coord', 'axis': 0,
                   'point': sy_point(coordinate['node'], origin_coordinate)}, 0)
    if 'quadrance' in policy['observations']:
        for x in coordinates:
            for y in coordinates:
                node = {'op': 'quadrance', 'origin': 'native_origin',
                        'point': sy_point(x['node'], y['node'])}
                insert(sy_expand_observation(node, parameter_count, n, policy['gram']), node, 0)
    product_count = 0
    if 'orient' in policy['observations']:
        # Every determinant is ad-bc. Deduplicating the two products preserves
        # every polynomial value and retains an affine-coordinate witness for it.
        products = {}
        for i, a in enumerate(coordinates):
            for b in coordinates[i:]:
                p = mul(a['poly'], b['poly'])
                products.setdefault(pkey(p), {'poly': p, 'first': a['node'], 'second': b['node']})
        products = [products[k] for k in sorted(products)]
        product_count = len(products)
        for positive in products:
            for negative in products:
                node = {'op': 'orient', 'origin': 'native_origin', 'points': [
                    sy_point(positive['first'], negative['first']),
                    sy_point(negative['second'], positive['second'])]}
                insert(sub(positive['poly'], negative['poly']), node, 0)
    base_count = len(catalogue)
    frontier = [catalogue[k] for k in sorted(catalogue)]
    for depth in range(1, policy['max_depth'] + 1):
        following = []
        for entry in frontier:
            for operation in policy['operations']:
                p = mul(entry['poly'], entry['poly']) if operation == 'square' else scale(entry['poly'], -1)
                node = {'op': operation, 'arg': entry['program']}
                inserted = insert(p, node, depth)
                if inserted is not None:
                    following.append(inserted)
        frontier = following
        if not frontier:
            break
    summary = {'exhaustive': True, 'coordinate_count': len(coordinates),
               'point_count': len(coordinates) ** 2, 'distinct_coordinate_products': product_count,
               'base_observation_count': base_count, 'observation_count': len(catalogue),
               'expansion_attempts': attempts, 'wrapper_depth_bound': policy['max_depth'],
               'catalogue_sha256': digest(sorted(catalogue)),
               'target_used_in_constructors': False}
    return catalogue, summary


def sy_constructor_dependencies(node):
    if node['op'] == 'affine':
        return {i for i, c in enumerate(node['coefficients']) if rational(c) != 0}
    dependencies = set()
    for value in node.values():
        if isinstance(value, dict) and 'op' in value:
            dependencies.update(sy_constructor_dependencies(value))
        elif isinstance(value, list):
            for child in value:
                if isinstance(child, dict) and 'op' in child:
                    dependencies.update(sy_constructor_dependencies(child))
    return dependencies


def sy_square_identity(program, target, parameter_count, n, gram):
    node = program
    multiplier = Fraction(1)
    while node['op'] == 'neg':
        multiplier = -multiplier
        node = node['arg']
    if node['op'] != 'square':
        return None
    base = sy_expand_observation(node['arg'], parameter_count, n, gram)
    nonnegative = mul(base, base)
    require(not sub(scale(target, multiplier), nonnegative), 'synthesized SOS identity failed')
    cone = {'schema': 'rational_cone/1', 'id': 'native-square-identity', 'dimension': n,
            'kind': 'nonnegative', 'target': packed(nonnegative),
            'equalities': [], 'nonnegative': [], 'nonzero': [],
            'certificate': {'ideal': [],
                            'preorder': [{'factors': [], 'squares': [{'weight': '1', 'poly': packed(base)}]}],
                            'monoid_powers': None}}
    cone_verification = check_cone_certificate(cone)
    return {'kind': 'sos_identity', 'target_multiplier': str(multiplier),
            'polynomial': packed(nonnegative), 'terms': [{'weight': '1', 'square': packed(base)}],
            'cone_certificate': cone, 'cone_verification': cone_verification,
            'difference': [], 'conclusion': 'nonnegative',
            'strict_positivity_requires_separate_CAD_check': True}


def sy_model(cell, axiom_names, retained, query):
    return {'query': query, 'cell': cell['id'], 'sample': cell['sample'], 'dimension': cell['dimension'],
            'domain_holds': cell['values'][0], 'target_holds': cell['values'][1],
            'retained_axioms': list(retained),
            'axiom_truth': {name: cell['values'][i + 2] for i, name in enumerate(axiom_names)}}


def synthesize_claim(spec, evidence):
    """Synthesize from a claim and finite substrate policy, without a supplied proof."""
    fields(spec, ('schema', 'id', 'parameters', 'layout', 'claim', 'policy'))
    require(spec['schema'] == 'free_proof_synthesis/1', 'unknown synthesis schema')
    require(isinstance(spec['id'], str) and spec['id'], 'claim identifier required')
    parameters, layout = spec['parameters'], spec['layout']
    require(isinstance(parameters, list) and parameters and isinstance(layout, list),
            'parameters must be nonempty; layout must be a list')
    names = parameters + layout
    require(all(isinstance(x, str) and x for x in names) and len(set(names)) == len(names),
            'parameter and layout names must be nonempty and distinct')
    n, parameter_count = len(names), len(parameters)
    require(n >= 1, 'free-proof CAD needs a positive total parameter/layout dimension')
    fields(spec['claim'], ('domain', 'target'))
    domain = formula(spec['claim']['domain'], n)
    require(all(i < parameter_count for i in sy_formula_dependencies(domain, n)),
            'claim domain may depend only on parameter variables')
    fields(spec['claim']['target'], ('op', 'poly'))
    comparison = spec['claim']['target']['op']
    require(comparison in RELATIONS, 'target comparison is invalid')
    target = poly(spec['claim']['target']['poly'], n)
    target_formula = atom(target, comparison)
    policy = sy_read_policy(spec['policy'], parameter_count, n)
    report = {'id': spec['id'], 'schema': 'free_proof_synthesis_result/1',
              'variables': names, 'parameter_count': parameter_count,
              'policy_sha256': digest(spec['policy'])}
    if policy['forbidden']:
        report.update({'status': 'REJECTED_POST_HOC_PLOT', 'forbidden_operations': policy['forbidden'],
                       'reason': 'claim-value and oracle operations are not native constructors or observations'})
        return report
    catalogue, search = sy_catalogue(policy, parameter_count, n)
    report['search'] = search
    matching = catalogue.get(pkey(target))
    construction = None
    if matching is not None:
        program = matching['program']
        expanded = sy_expand_observation(program, parameter_count, n, policy['gram'])
        require(not sub(expanded, target), 'native observation expansion does not match the target')
        dependencies = sorted(sy_constructor_dependencies(program))
        require(all(i < parameter_count for i in dependencies), 'construction reads a layout variable')
        construction = {'program': program, 'expanded': packed(expanded),
                        'wrapper_depth': matching['depth'],
                        'constructor_parameter_dependencies': dependencies,
                        'constructor_layout_dependencies': [],
                        'observation_layout_dependencies': [i for i in sy_polynomial_dependencies(expanded)
                                                            if i >= parameter_count],
                        'identity': {'left': packed(target), 'right': packed(expanded), 'difference': []},
                        'square_identity': sy_square_identity(program, target, parameter_count, n, policy['gram'])}
    report['construction'] = construction
    axioms = policy['axioms']
    axiom_names = [a['id'] for a in axioms]
    fs = [domain, target_formula] + [a['formula'] for a in axioms]
    query, cells, unused = evidence.cad(fs, n)
    records = []
    for mask in range(1 << len(axioms)):
        selected = [i for i in range(len(axioms)) if mask & (1 << i)]
        retained = [axiom_names[i] for i in selected]
        legal = [c for c in cells if c['values'][0] and all(c['values'][i + 2] for i in selected)]
        bad = [c for c in legal if not c['values'][1]]
        consistent = bool(legal)
        status = 'VACUOUS' if not consistent else 'COUNTERMODEL' if bad else 'PROVES'
        records.append({'mask': mask, 'axioms': retained, 'consistent': consistent, 'status': status,
                        'query': query, 'legal_cell_ids': [c['id'] for c in legal],
                        'counterexample_cell_ids': [c['id'] for c in bad],
                        'model': sy_model(legal[0], axiom_names, retained, query) if legal else None,
                        'countermodel': sy_model(bad[0], axiom_names, retained, query) if bad else None})
    proving = [r['mask'] for r in records if r['status'] == 'PROVES']
    minimal_masks = [m for m in proving if not any(k != m and (k & m) == k for k in proving)]
    minimal = [records[m]['axioms'] for m in minimal_masks]
    minimal.sort(key=lambda ids: (len(ids), ids))
    active_mask = sum(1 << i for i, name in enumerate(axiom_names) if name in policy['active_axioms'])
    active_indices = [i for i, name in enumerate(axiom_names) if name in policy['active_axioms']]
    active, full = records[active_mask], records[-1]
    active_ids = set(active['legal_cell_ids'])
    active_cells = [c for c in cells if c['id'] in active_ids]
    maximum_dimension = max((c['dimension'] for c in active_cells), default=None)
    bad_ids = set(active['counterexample_cell_ids'])
    bad_cells = [c for c in active_cells if c['id'] in bad_ids]
    boundary_only = bool(bad_cells) and all(c['dimension'] < maximum_dimension for c in bad_cells)
    coverage = {'query': query, 'all_cell_ids': [c['id'] for c in cells],
                'domain_cell_ids': records[0]['legal_cell_ids'], 'active_cell_ids': active['legal_cell_ids'],
                'counterexample_cell_ids': active['counterexample_cell_ids'],
                'active_domain_dimension': maximum_dimension,
                'strata': [{'cell': c['id'], 'dimension': c['dimension'], 'sample': c['sample'],
                            'domain_holds': c['values'][0], 'target_holds': c['values'][1],
                            'active_assumptions_hold': all(c['values'][i + 2] for i in active_indices),
                            'active_admissible': c['id'] in active_ids, 'signs': c['signs'],
                            'axiom_truth': {name: c['values'][i + 2] for i, name in enumerate(axiom_names)}}
                           for c in cells]}
    report.update({'ambient_axioms': axioms, 'active_axioms': policy['active_axioms'],
                   'support_table': records, 'minimal_supports': minimal,
                   'coverage': coverage, 'counterexample': active['countermodel'],
                   'boundary_only': boundary_only,
                   'boundary_only_definition': 'all counterexample CAD strata have dimension below the active domain dimension',
                   'proof_route': 'native observation identity plus complete all-codimension CAD under ambient axioms'
                                  if construction is not None else None})
    if not records[0]['consistent']:
        report['status'] = 'VACUOUS'
    elif not full['consistent']:
        report['status'] = 'REJECTED_INCONSISTENT_SUBSTRATE'
    elif active['status'] == 'COUNTERMODEL':
        report['status'] = ('REJECTED_INSUFFICIENT_SUBSTRATE'
                            if construction is not None and full['status'] == 'PROVES' else 'COUNTEREXAMPLE')
    elif construction is None:
        report['status'] = 'REJECTED_NO_CONSTRUCTION'
    else:
        report['status'] = 'CERTIFIED_FREE_THEOREM'
    return report


# Declared finite continuous gesture families. Embedded after common/candidate.
# All polynomial substitutions retain original denominator guards.


def gesture_substitute(p, inputs, m):
    out = {}
    for exponent, coefficient in p.items():
        term = constant(coefficient, m)
        for x, power_value in zip(inputs, exponent):
            if power_value:
                term = mul(term, power(x, power_value, m))
        out = add(out, term)
    return out


def gesture_formula_substitute(f, inputs, old_n, m):
    if type(f) is bool:
        return f
    if f['op'] in RELATIONS:
        return atom(gesture_substitute(poly(f['poly'], old_n), inputs, m), f['op'])
    args = [gesture_formula_substitute(a, inputs, old_n, m) for a in f['args']]
    return AND(*args) if f['op'] == 'and' else OR(*args) if f['op'] == 'or' else NOT(args[0])


def gesture_raw_add(a, b):
    return add(mul(a[0], b[1]), mul(b[0], a[1])), mul(a[1], b[1])


def gesture_pull_polynomial(p, values, m):
    # Raw pairs permit substitution at an inactive branch with Q=0. Its explicit
    # original-denominator guard excludes it; no illegal field division occurs.
    out = ({}, constant(1, m))
    for exponent, coefficient in p.items():
        numerator, denominator = constant(coefficient, m), constant(1, m)
        for (a, b), e in zip(values, exponent):
            if e:
                numerator = mul(numerator, power(a, e, m))
                denominator = mul(denominator, power(b, e, m))
        out = gesture_raw_add(out, (numerator, denominator))
    return out


def gesture_raw_atom(value, op):
    return atom(value[0] if op in ('=', '!=') else mul(value[0], value[1]), op)


def gesture_pull_formula(f, values, old_n, m):
    if type(f) is bool:
        return f
    if f['op'] in RELATIONS:
        return gesture_raw_atom(gesture_pull_polynomial(poly(f['poly'], old_n), values, m), f['op'])
    args = [gesture_pull_formula(a, values, old_n, m) for a in f['args']]
    return AND(*args) if f['op'] == 'and' else OR(*args) if f['op'] == 'or' else NOT(args[0])


def gesture_branch(part, inputs, old_n, m):
    guard = gesture_formula_substitute(part['guard'], inputs, old_n, m)
    denominators = [gesture_substitute(q, inputs, m) for q in part['denominators']]
    values = [(gesture_substitute(p, inputs, m), gesture_substitute(q, inputs, m))
              for p, q in part['values']]
    safe = AND(guard, *(atom(q, '!=') for q in denominators),
               *(atom(q, '!=') for p, q in values))
    return {'guard': guard, 'safe': safe, 'values': values, 'denominators': denominators}


def gesture_predicate(path, inputs, old_n, predicate, state_n, m):
    result = []
    for part in path:
        branch = gesture_branch(part, inputs, old_n, m)
        result.append(AND(branch['safe'], gesture_pull_formula(predicate, branch['values'], state_n, m)))
    return OR(*result)


def gesture_interval(t, m):
    return AND(atom(t, '>='), atom(sub(constant(1, m), t), '>='))


def gesture_xor(a, b):
    if canonical(a) == canonical(b):
        return False
    return OR(AND(a, NOT(b)), AND(NOT(a), b))


def gesture_dependencies(f, n):
    if type(f) is bool:
        return set()
    if f['op'] in RELATIONS:
        return {i for e in poly(f['poly'], n) for i, k in enumerate(e) if k}
    return {i for a in f['args'] for i in gesture_dependencies(a, n)}


def gesture_one_sided_formula(f, time_index, n, side, jets):
    """Exact truth for sufficiently small nonzero time displacement of one sign."""
    if type(f) is bool:
        return f
    if f['op'] not in RELATIONS:
        args = [gesture_one_sided_formula(a, time_index, n, side, jets) for a in f['args']]
        return AND(*args) if f['op'] == 'and' else OR(*args) if f['op'] == 'or' else NOT(args[0])
    p = poly(f['poly'], n)
    if not derivative(p, time_index):
        return f
    chain = []
    current = p
    while current:
        chain.append(current)
        current = derivative(current, time_index)
    jets[pkey(p)] = {'polynomial': packed(p), 'time_derivatives': [packed(q) for q in chain]}
    previous_zero = True
    cases = []
    for order, q in enumerate(chain):
        orientation = -1 if side < 0 and order % 2 else 1
        if relation(orientation, f['op']):
            cases.append(AND(previous_zero, atom(q, '>')))
        if relation(-orientation, f['op']):
            cases.append(AND(previous_zero, atom(q, '<')))
        previous_zero = AND(previous_zero, atom(q, '='))
    if relation(0, f['op']):
        cases.append(previous_zero)
    return OR(*cases)


def gesture_event_formula(path, domain, cue, k, n):
    r = k + 1
    inputs = [variable(i, r) for i in range(r)]
    predicate = gesture_predicate(path, inputs, r, cue, n, r)
    jets = {}
    left = gesture_one_sided_formula(predicate, k, r, -1, jets)
    right = gesture_one_sided_formula(predicate, k, r, 1, jets)
    t = variable(k, r)
    event = AND(gesture_formula_substitute(domain, inputs[:k], k, r), gesture_interval(t, r),
                OR(AND(atom(t, '>'), gesture_xor(left, predicate)),
                   AND(atom(sub(constant(1, r), t), '>'), gesture_xor(right, predicate))))
    return {'formula': event, 'pulled_cue': predicate, 'left_cue': left, 'right_cue': right,
            'jets': [jets[key] for key in sorted(jets)], 'time_variable_index': k}


def gesture_equal_rationals(a, b):
    return atom(sub(mul(a[0], b[1]), mul(b[0], a[1])), '=')


def gesture_preservation_condition(path, semantics, k, m, control_inputs, time):
    if not semantics:
        return True
    zero_inputs = control_inputs + [constant(0, m)]
    time_inputs = control_inputs + [time]
    initial = [gesture_branch(p, zero_inputs, k + 1, m) for p in path]
    current = [gesture_branch(p, time_inputs, k + 1, m) for p in path]
    obligations = []
    for a in initial:
        for b in current:
            equalities = [gesture_equal_rationals(gesture_pull_polynomial(s, a['values'], m),
                                                 gesture_pull_polynomial(s, b['values'], m))
                          for s in semantics]
            obligations.append(IMPLIES(AND(a['safe'], b['safe']), AND(*equalities)))
    return AND(*obligations)


def gesture_endpoint_relation(path, k, polynomials_equal, polynomials_changed):
    m = k
    controls = [variable(i, m) for i in range(k)]
    initial = [gesture_branch(p, controls + [constant(0, m)], k + 1, m) for p in path]
    final = [gesture_branch(p, controls + [constant(1, m)], k + 1, m) for p in path]
    alternatives = []
    for a in initial:
        for b in final:
            equalities = [gesture_equal_rationals(gesture_pull_polynomial(p, a['values'], m),
                                                 gesture_pull_polynomial(p, b['values'], m))
                          for p in polynomials_equal]
            changes = [NOT(gesture_equal_rationals(gesture_pull_polynomial(p, a['values'], m),
                                                  gesture_pull_polynomial(p, b['values'], m)))
                       for p in polynomials_changed]
            alternatives.append(AND(a['safe'], b['safe'], AND(*equalities), OR(*changes)))
    return OR(*alternatives)


def gesture_control_query(f, k, evidence, preservation=None):
    if preservation is not None:
        m = k + 1
        lifted = gesture_formula_substitute(f, [variable(i, m) for i in range(k)], k, m)
        t = variable(k, m)
        quantified = AND(lifted, IMPLIES(gesture_interval(t, m), preservation))
        query, cells, unused = evidence.quantified(quantified, m, ['forall'])
        true = [c for c in cells if c['truth']]
        return {'exists': bool(true), 'query': query, 'method': 'control_CAD_with_all_time_preservation',
                'control_cell_ids': [c['id'] for c in true],
                'control_witness': None if not true else {'cell': true[0]['id'], 'sample': true[0]['sample']}}
    if k == 0:
        truth = feval(f, [])
        return {'exists': truth, 'query': None, 'method': 'exact_constant_formula',
                'control_cell_ids': [0] if truth else [],
                'control_witness': {'cell': None, 'sample': []} if truth else None}
    query, cells, unused = evidence.cad([f], k)
    true = [c for c in cells if c['values'][0]]
    return {'exists': bool(true), 'query': query, 'method': 'exact_control_CAD',
            'control_cell_ids': [c['id'] for c in true],
            'control_witness': None if not true else {'cell': true[0]['id'], 'sample': true[0]['sample']}}


def gesture_exact_formula(f, point):
    if type(f) is bool:
        return f
    if f['op'] in RELATIONS:
        return relation(ra_sgn(ra_mp_evaluate(poly(f['poly'], len(point)), point)), f['op'])
    args = [gesture_exact_formula(a, point) for a in f['args']]
    return all(args) if f['op'] == 'and' else any(args) if f['op'] == 'or' else not args[0]


def gesture_exact_map(path, point):
    for part in path:
        if gesture_exact_formula(part['guard'], point):
            require(all(ra_sgn(ra_mp_evaluate(q, point)) != 0 for q in part['denominators']),
                    'active gesture branch has an original pole')
            return [ra_mp_evaluate(p, point) * ra_inv(ra_mp_evaluate(q, point)) for p, q in part['values']]
    raise ValueError('gesture has no active branch at the requested exact point')


def gesture_read_sample(sample):
    # CAD descriptors are generated by the trusted exact core. Intern repeated
    # root descriptors and process coordinates in tower order.
    cache = {}
    context = {'field': None}

    def read(value):
        if isinstance(value, str):
            return rational(value)
        fields(value, ('type', 'defining_polynomial', 'isolating_interval', 'expression', 'squarefree'))
        require(value['type'] == 'real_algebraic' and value['squarefree'] is True,
                'invalid exact algebraic descriptor')
        key = canonical([value['defining_polynomial'], value['isolating_interval']])
        if key not in cache:
            coefficients = [read(c) for c in value['defining_polynomial']]
            parent = context['field']
            for coefficient in coefficients:
                if isinstance(coefficient, ra_Alg):
                    parent = ra_common_field(coefficient, parent.generator() if parent is not None else Fraction(0))
            bounds = value['isolating_interval']
            require(isinstance(bounds, list) and len(bounds) == 2, 'invalid root interval')
            field = ra_Field(parent, coefficients, rational(bounds[0]), rational(bounds[1]))
            cache[key] = field
            context['field'] = field
        field = cache[key]
        coefficients = [read(c) for c in value['expression']]
        return ra_p_evaluate(coefficients, field.generator())

    return [read(value) for value in sample]


def gesture_rational_instance(path, controls, semantics, k, n, evidence, base=None, observation=None):
    inputs = [constant(x, 1) for x in controls] + [variable(0, 1)]
    pieces = []
    for part in path:
        branch = gesture_branch(part, inputs, k + 1, 1)
        if branch['safe'] is False:
            continue
        pieces.append({'guard': branch['guard'], 'values': branch['values'],
                       'denominators': branch['denominators']})
    start = gesture_exact_map(path, list(controls) + [Fraction(0)])
    end = gesture_exact_map(path, list(controls) + [Fraction(1)])
    condition = gesture_preservation_condition(path, semantics, k, 1,
                                               [constant(x, 1) for x in controls], variable(0, 1))
    proof = evidence.universal(IMPLIES(gesture_interval(variable(0, 1), 1), condition), 1)
    result = {'controls': [str(x) for x in controls], 'time_interval': ['0', '1'],
              'pieces': map_json(pieces), 'start': [ra_serialize(x) for x in start],
              'end': [ra_serialize(x) for x in end], 'task_preservation': proof,
              'selection': 'first_in_declared_bounded_rational_control_order'}
    if base is not None:
        result.update({'base_start': [ra_serialize(ra_mp_evaluate(p, start)) for p in base],
                       'base_end': [ra_serialize(ra_mp_evaluate(p, end)) for p in base],
                       'observation_start': [ra_serialize(ra_mp_evaluate(p, start)) for p in observation],
                       'observation_end': [ra_serialize(ra_mp_evaluate(p, end)) for p in observation]})
    return result


def gesture_rational_search(f, path, semantics, k, n, height, evidence, require_preservation,
                            base=None, observation=None):
    for controls in rational_points(k, height):
        if not feval(f, controls):
            continue
        if require_preservation:
            condition = gesture_preservation_condition(path, semantics, k, 1,
                                                       [constant(x, 1) for x in controls], variable(0, 1))
            check = Evidence().universal(IMPLIES(gesture_interval(variable(0, 1), 1), condition), 1)
            if not check['holds']:
                continue
        return gesture_rational_instance(path, controls, semantics, k, n, evidence, base, observation)
    return None


def gesture_inverse_matrix(matrix):
    size = len(matrix)
    work = [list(row) + [Fraction(int(i == j)) for j in range(size)] for i, row in enumerate(matrix)]
    for column in range(size):
        pivot = next((i for i in range(column, size) if work[i][column] != 0), None)
        if pivot is None:
            return None
        work[column], work[pivot] = work[pivot], work[column]
        value = work[column][column]
        work[column] = [x / value for x in work[column]]
        for row in range(size):
            if row != column:
                scale_value = work[row][column]
                work[row] = [a - scale_value * b for a, b in zip(work[row], work[column])]
    return [row[size:] for row in work]


def gesture_affine_left_inverse(path, k, n):
    r = k + 1
    if len(path) != 1 or r > n:
        return None
    polynomials = []
    for numerator, denominator in path[0]['values']:
        if denominator != constant(1, r) or any(sum(e) > 1 for e in numerator):
            return None
        polynomials.append(numerator)
    offsets = [p.get((0,) * r, Fraction(0)) for p in polynomials]
    matrix = [[p.get(tuple(int(j == i) for j in range(r)), Fraction(0)) for i in range(r)]
              for p in polynomials]
    for rows in combinations(range(n), r):
        inverse = gesture_inverse_matrix([matrix[i] for i in rows])
        if inverse is None:
            continue
        inputs = []
        for row in inverse:
            value = {}
            for coefficient, state_index in zip(row, rows):
                value = add(value, scale(sub(variable(state_index, n), constant(offsets[state_index], n)), coefficient))
            inputs.append(value)
        for i, p in enumerate(inputs):
            require(gesture_substitute(p, polynomials, r) == variable(i, r),
                    'affine left-inverse identity failed')
        return {'selected_rows': list(rows), 'inverse_matrix': [[str(x) for x in row] for row in inverse],
                'coordinates': [packed(p) for p in inputs], 'identity_verified': True}
    return None


def gesture_path_control_independent(path, k):
    for part in path:
        if any(i < k for i in gesture_dependencies(part['guard'], k + 1)):
            return False
        for p in part['denominators'] + [p for value in part['values'] for p in value]:
            if any(any(e[i] for i in range(k)) for e in p):
                return False
    return True


def gesture_fixed_event_times(cue_time, evidence):
    interval = gesture_interval(variable(0, 1), 1)
    query, cells, unused = evidence.cad([interval, cue_time], 1)
    events = []
    for position, cell in enumerate(cells):
        if cell['dimension'] != 0 or not cell['values'][0]:
            continue
        adjacent = [cells[i] for i in (position - 1, position + 1)
                    if 0 <= i < len(cells) and cells[i]['values'][0]
                    and cells[i]['values'][1] != cell['values'][1]]
        if adjacent:
            events.append({'time_cell': cell['id'], 'time': cell['sample'][0],
                           'cue': cell['values'][1], 'opposite_adjacent_cells': [x['id'] for x in adjacent]})
    return query, events


def gesture_event_time_locus(path, domain, cue, k, n, evidence):
    r = k + 1
    certificate = gesture_event_formula(path, domain, cue, k, n)
    predicate = certificate['pulled_cue']
    dependencies = gesture_dependencies(predicate, r)
    if k not in dependencies:
        return {'method': 'time_independent_cue', 'complete': True, 'dimension': -1,
                'strata': [], 'event_formula': certificate['formula'], 'jet_certificate': certificate}
    if all(i == k for i in dependencies):
        reduced = gesture_formula_substitute(predicate, [constant(0, 1) for i in range(k)] + [variable(0, 1)], r, 1)
        time_query, times = gesture_fixed_event_times(reduced, evidence)
        if k:
            control_query, controls, unused = evidence.cad([domain], k)
            controls = [c for c in controls if c['values'][0]]
        else:
            control_query, controls = None, [{'id': None, 'sample': [], 'dimension': 0}]
        strata = [{'control_cell': c['id'], 'time_cell': event['time_cell'],
                   'sample': c['sample'] + [event['time']], 'dimension': c['dimension'],
                   'cue': event['cue'], 'opposite_time_cells': event['opposite_adjacent_cells']}
                  for c in controls for event in times]
        return {'method': 'control_product_time_CAD', 'complete': True,
                'control_query': control_query, 'time_query': time_query,
                'event_formula': certificate['formula'], 'jet_certificate': certificate,
                'dimension': max((s['dimension'] for s in strata), default=-1), 'strata': strata}
    query, cells, unused = evidence.cad([certificate['pulled_cue'], certificate['left_cue'],
                                        certificate['right_cue'], certificate['formula']], r)
    strata = [{'cell': c['id'], 'sample': c['sample'], 'dimension': c['dimension'],
               'cue': c['values'][0], 'left_cue': c['values'][1], 'right_cue': c['values'][2]}
              for c in cells if c['values'][3]]
    return {'method': 'exact_one_sided_polynomial_signs', 'complete': True, 'query': query,
            'event_formula': certificate['formula'], 'jet_certificate': certificate,
            'dimension': max((s['dimension'] for s in strata), default=-1), 'strata': strata}


def gesture_event_time_locus_rcf(path, domain, cue, k, n, evidence):
    """Direct neighborhood-quantifier reference; the finite-jet route is equivalent."""
    r = k + 1
    m = k + 3
    controls = [variable(i, m) for i in range(k)]
    t, eps, s = variable(k, m), variable(k + 1, m), variable(k + 2, m)
    qt = gesture_predicate(path, controls + [t], r, cue, n, m)
    qs = gesture_predicate(path, controls + [s], r, cue, n, m)
    close = AND(atom(sub(eps, sub(s, t)), '>'), atom(add(eps, sub(s, t)), '>'))
    f = AND(gesture_formula_substitute(domain, controls, k, m), gesture_interval(t, m),
            IMPLIES(atom(eps, '>'), AND(gesture_interval(s, m), close, gesture_xor(qt, qs))))
    query, cells, unused = evidence.quantified(f, m, ['forall', 'exists'])
    strata = [{'cell': c['id'], 'sample': c['sample'], 'dimension': c['dimension']}
              for c in cells if c['truth']]
    return {'method': 'fixed_control_local_time_QE_reference', 'complete': True, 'query': query,
            'dimension': max((s['dimension'] for s in strata), default=-1), 'strata': strata}


def gesture_graph(path, inputs, state, r, m):
    alternatives = []
    for part in path:
        branch = gesture_branch(part, inputs, r, m)
        equations = [atom(sub(mul(x, q), p), '=') for x, (p, q) in zip(state, branch['values'])]
        alternatives.append(AND(branch['safe'], *equations))
    return OR(*alternatives)


def gesture_state_events(path, domain, cue, time_locus, k, n, legal, evidence):
    legal_query, legal_cells, unused = evidence.cad([legal], n)
    legal_dimension = max((c['dimension'] for c in legal_cells if c['values'][0]), default=-1)
    result = {'complete': True, 'legal_query': legal_query, 'legal_dimension': legal_dimension,
              'relative_codimension_definition': 'global semialgebraic dim(legal) minus stratum dimension'}
    if not time_locus['strata']:
        result.update({'method': 'empty_event_image', 'dimension': -1, 'strata': [],
                       'codimension_one_strata': []})
        return result
    independent = gesture_path_control_independent(path, k)
    inverse = gesture_affine_left_inverse(path, k, n)
    if independent or inverse is not None:
        strata = []
        seen = set()
        for source in time_locus['strata']:
            point = gesture_read_sample(source['sample'])
            state = gesture_exact_map(path, point)
            sample = [ra_serialize(x) for x in state]
            if independent:
                key = canonical(sample)
                if key in seen:
                    continue
                seen.add(key)
            dimension = 0 if independent else source['dimension']
            strata.append({'source_stratum': source, 'dimension': dimension,
                           'relative_codimension': legal_dimension - dimension, 'sample': sample})
        result.update({'method': 'fixed_path_finite_image' if independent else 'injective_affine_image',
                       'decomposition': 'finite_singleton_cover' if independent else 'disjoint_affine_images',
                       'dimension': max(s['dimension'] for s in strata), 'strata': strata})
        if inverse is not None:
            result['left_inverse'] = inverse
    else:
        m = n + k + 1
        state = [variable(i, m) for i in range(n)]
        controls = [variable(n + i, m) for i in range(k)]
        t = variable(n + k, m)
        f = AND(gesture_formula_substitute(time_locus['event_formula'], controls + [t], k + 1, m),
                gesture_graph(path, controls + [t], state, k + 1, m))
        quantifiers = ['exists'] * (k + 1)
        query, cells, unused = evidence.quantified(f, m, quantifiers)
        strata = [{'cell': c['id'], 'sample': c['sample'], 'dimension': c['dimension'],
                   'relative_codimension': legal_dimension - c['dimension']}
                  for c in cells if c['truth']]
        result.update({'method': 'commanded_state_locus_QE', 'decomposition': 'CAD', 'query': query,
                       'dimension': max((s['dimension'] for s in strata), default=-1), 'strata': strata})
    result['codimension_one_strata'] = [i for i, s in enumerate(result['strata']) if s['relative_codimension'] == 1]
    return result


def audit_gesture_families(items, ambient, legal, semantics, cues, n, height, evidence):
    require(type(n) is int and n > 0, 'positive ambient dimension required')
    natural(height)
    parsed_cues = []
    for item in named(cues):
        fields(item, ('id', 'predicate'), ('meaning',))
        parsed_cues.append({'id': item['id'], 'predicate': formula(item['predicate'], n)})
    reports = []
    for item in named(items):
        fields(item, ('id', 'parameters', 'domain', 'path'), ('base', 'observation'))
        parameters = item['parameters']
        require(isinstance(parameters, list) and all(isinstance(x, str) and x for x in parameters)
                and len(set(parameters)) == len(parameters), 'distinct control parameter names required')
        require(('base' in item) == ('observation' in item), 'base and observation must be declared together')
        k, r = len(parameters), len(parameters) + 1
        domain = formula(item['domain'], k)
        path = map_read(item['path'], r, n)
        base = observation = None
        if 'base' in item:
            require(isinstance(item['base'], list) and item['base'] and
                    isinstance(item['observation'], list) and item['observation'],
                    'base and observation are nonempty polynomial lists')
            base = [poly(p, n) for p in item['base']]
            observation = [poly(p, n) for p in item['observation']]
        nonempty = gesture_control_query(domain, k, evidence)
        report = {'id': item['id'], 'parameter_count': k, 'parameters': parameters,
                  'time_variable_index': k, 'control_domain': domain, 'control_nonempty': nonempty,
                  'refutations': [], 'commanded_events': [], 'memory': None,
                  'scope': 'one complete declared command gamma(u,t), 0<=t<=1; no unbounded iteration'}
        if not nonempty['exists']:
            report.update({'status': 'EMPTY_CONTROL_DOMAIN', 'validation': None})
            reports.append(report)
            continue
        controls = [variable(i, r) for i in range(k)]
        t = variable(k, r)
        enabled = AND(gesture_formula_substitute(domain, controls, k, r), gesture_interval(t, r))
        continuous = map_valid(path, enabled, r, evidence)
        values = [variable(i, r) for i in range(r)]
        ambient_proof = evidence.universal(IMPLIES(enabled, gesture_predicate(path, values, r, ambient, n, r)), r)
        legality = evidence.universal(IMPLIES(enabled, gesture_predicate(path, values, r, legal, n, r)), r)
        condition = gesture_preservation_condition(path, semantics, k, r, controls, t)
        preservation = evidence.universal(IMPLIES(enabled, condition), r)
        report['validation'] = {'continuous_map': continuous, 'ambient': ambient_proof,
                                'legality': legality, 'task_preservation': preservation}
        if not (continuous['holds'] and ambient_proof['holds'] and legality['holds']):
            report['status'] = 'INVALID_GESTURE_FAMILY'
            reports.append(report)
            continue
        report['status'] = 'VALID_GESTURE_FAMILY'
        task_condition = None if preservation['holds'] else condition
        for cue in parsed_cues:
            inputs0 = [variable(i, k) for i in range(k)] + [constant(0, k)]
            inputs1 = [variable(i, k) for i in range(k)] + [constant(1, k)]
            initial = gesture_predicate(path, inputs0, r, cue['predicate'], n, k)
            final = gesture_predicate(path, inputs1, r, cue['predicate'], n, k)
            endpoints = AND(domain, initial, NOT(final))
            refutation = gesture_control_query(endpoints, k, evidence, task_condition)
            refutation.update({'cue': cue['id'], 'requires_all_time_task_preservation': True,
                               'rational_search_height': height, 'rational_instance': None})
            if refutation['exists']:
                refutation['rational_instance'] = gesture_rational_search(
                    endpoints, path, semantics, k, n, height, evidence, True)
            report['refutations'].append(refutation)
            time_locus = gesture_event_time_locus(path, domain, cue['predicate'], k, n, evidence)
            state_locus = gesture_state_events(path, domain, cue['predicate'], time_locus, k, n, legal, evidence)
            report['commanded_events'].append({'cue': cue['id'], 'parameter_time_locus': time_locus,
                                                'state_locus': state_locus,
                                                'task_preservation_required': False})
        if base is not None:
            endpoint_memory = AND(domain, gesture_endpoint_relation(path, k, base, observation))
            memory = gesture_control_query(endpoint_memory, k, evidence)
            preserving = gesture_control_query(endpoint_memory, k, evidence, task_condition)
            memory.update({'status': 'OBSERVABLE_BASE_RETURN' if memory['exists'] else 'NO_OBSERVABLE_BASE_RETURN_IN_FAMILY',
                           'task_preserving_return': preserving, 'rational_instance': None,
                           'scope': 'same declared base endpoints with different observations; no covering recognition claim'})
            if memory['exists']:
                memory['rational_instance'] = gesture_rational_search(
                    endpoint_memory, path, semantics, k, n, height, evidence, False, base, observation)
            report['memory'] = memory
        reports.append(report)
    return reports


# Exact finite semialgebraic metric and observation audits.
# Embedded after the algebra kernel and common symbolic/evidence layer.


def me_identifier(value):
    require(isinstance(value, str) and value, 'nonempty metric-audit identifier required')
    return value


def me_exact_option(item):
    value = item.get('exact_infimum', False)
    require(type(value) is bool, 'exact_infimum must be Boolean')
    return value


def me_lift_polynomial(p, offset, old_n, n):
    require(0 <= offset and offset + old_n <= n, 'polynomial embedding dimension')
    return {(0,) * offset + e + (0,) * (n - offset - old_n): q for e, q in p.items()}


def me_lift_formula(f, offset, old_n, n):
    values = [rfpoly(variable(offset + i, n), n) for i in range(old_n)]
    return fcompose(f, values, old_n, n)


def me_cell_witness(query, cell):
    return None if cell is None else {'query': query, 'cell': cell['id'], 'sample': cell['sample']}


def me_property(query, active_cells, index):
    bad = next((c for c in active_cells if not c['values'][index]), None)
    return {'holds': bad is None, 'query': query, 'counterexample': me_cell_witness(query, bad)}


def me_pair_domain(legal, n):
    return AND(me_lift_formula(legal, 0, n, 2 * n),
               me_lift_formula(legal, n, n, 2 * n))


def me_pair_equal(polynomials, n):
    return AND(*(atom(sub(me_lift_polynomial(p, 0, n, 2 * n),
                         me_lift_polynomial(p, n, n, 2 * n)), '=') for p in polynomials))


def me_pair_witness(query, cell, n):
    if cell is None:
        return None
    return {'query': query, 'cell': cell['id'], 'sample': cell['sample'],
            'left': cell['sample'][:n], 'right': cell['sample'][n:]}


def me_exact_infimum(domain, quantity, n, evidence):
    """Compute the greatest lower bound on a known nonempty domain.

    A fresh CAD leaves the proposed lower bound free. Its true set is exactly
    the set of lower bounds. For a finite infimum, its final true section is
    the infimum even when no state attains it. Attainment is decided on that
    very section's full lifting stack, not on another decomposition's samples.
    """
    dimension = n + 1
    bound = variable(0, dimension)
    lifted_domain = me_lift_formula(domain, 1, n, dimension)
    lifted_quantity = me_lift_polynomial(quantity, 1, n, dimension)
    difference = sub(lifted_quantity, bound)
    lower_formula = IMPLIES(lifted_domain, atom(difference, '>='))
    query, bound_cells, cad = evidence.quantified(lower_formula, dimension, ['forall'] * n)
    true_cells = [c for c in bound_cells if c['truth']]
    if not true_cells:
        return {'kind': 'unbounded_below', 'value': None, 'query': query,
                'lower_bound_cells': [], 'attainment': None}
    endpoint = true_cells[-1]
    if endpoint['dimension'] != 0:
        raise Unsupported('computed lower-bound set has no isolated finite endpoint')
    attainment_formula = AND(lifted_domain, atom(difference, '='))
    polynomials, compiled = compile_formulas([lower_formula, attainment_formula], dimension)
    require(polynomials == cad['levels'][-1]['polynomials'],
            'infimum attainment must use the same complete lifting decomposition')
    descendants = []
    pending = list(endpoint['children'])
    while pending:
        cell = cad['cells'][pending.pop()]
        if cell['level'] == dimension:
            descendants.append(cell)
        else:
            pending.extend(cell['children'])
    descendants.sort(key=lambda c: c['id'])
    attaining = next((c for c in descendants if ra_formula_eval(compiled[1], c['signs'])), None)
    witness = me_cell_witness(query, attaining)
    if witness is not None:
        witness['point'] = attaining['sample'][1:]
    return {'kind': 'finite', 'value': endpoint['sample'][0], 'query': query,
            'cell': endpoint['id'], 'lower_bound_cells': [c['id'] for c in true_cells],
            'attainment': {'exists': attaining is not None, 'query': query,
                          'formula': attainment_formula, 'fiber_cell': endpoint['id'],
                          'fiber_terminal_cells': [c['id'] for c in descendants],
                          'witness': witness}}


def me_infimum_analysis(domain, quantity, n, evidence, exact_infimum=False,
                       positive_lower_bound=None, zero_limit_certificate=None):
    require(type(n) is int and n >= 1, 'positive infimum-audit dimension required')
    require(type(exact_infimum) is bool, 'exact_infimum must be Boolean')
    query, cells, unused = evidence.cad(
        [domain, atom(quantity, '>='), atom(quantity, '>'), atom(quantity, '=')], n)
    active = [c for c in cells if c['values'][0]]
    zero_cell = next((c for c in active if c['values'][3]), None)
    nonnegative = me_property(query, active, 1)
    positive = me_property(query, active, 2)
    zero_attainment = {'exists': zero_cell is not None, 'query': query,
                      'witness': me_cell_witness(query, zero_cell)}
    report = {
        'domain_nonempty': {'exists': bool(active), 'query': query,
                           'witness': me_cell_witness(query, active[0] if active else None)},
        'nonnegative': nonnegative, 'pointwise_positive': positive,
        'zero_attainment': zero_attainment, 'zero_infimum_certified': False,
        'zero_approachability': None, 'uniform_positive_bound': None,
        'infimum': None,
    }
    if not active:
        report.update({'status': 'EMPTY_DOMAIN',
                       'uniform_positive_bound': {'exists': None, 'reason': 'empty domain'},
                       'infimum': {'kind': 'empty_domain', 'value': None, 'attainment': None}})
        return report
    if not nonnegative['holds']:
        report.update({'status': 'NOT_NONNEGATIVE',
                       'uniform_positive_bound': {'exists': False,
                                                  'counterexample': nonnegative['counterexample']}})
        if exact_infimum:
            report['infimum'] = me_exact_infimum(domain, quantity, n, evidence)
        return report
    minimum = None
    if zero_cell is not None:
        report.update({'status': 'ZERO_INFIMUM_ATTAINED', 'zero_infimum_certified': True,
                       'zero_approachability': {'holds': True, 'method': 'one_zero_witness_for_every_positive_epsilon',
                                               'query': query, 'witness': me_cell_witness(query, zero_cell)},
                       'uniform_positive_bound': {'exists': False, 'method': 'attained_zero',
                                                  'counterexample': me_cell_witness(query, zero_cell)}})
    elif zero_limit_certificate is not None:
        require(positive_lower_bound is None, 'incompatible exact positive-bound and zero-limit certificates')
        report.update({'status': 'ZERO_INFIMUM_UNATTAINED', 'zero_infimum_certified': True,
                       'zero_approachability': {'holds': True, 'method': 'verified_zero_limit',
                                               'certificate': zero_limit_certificate},
                       'uniform_positive_bound': {'exists': False, 'method': 'verified_zero_limit',
                                                  'certificate': zero_limit_certificate}})
    else:
        if positive_lower_bound is not None:
            candidate_value = rational(positive_lower_bound['value'])
            require(candidate_value > 0 and positive_lower_bound['proof']['holds'],
                    'positive lower-bound dependency must be certified')
            if exact_infimum:
                attainment = evidence.exists(AND(domain, atom(sub(quantity, constant(candidate_value, n)), '=')), n)
                if attainment['exists']:
                    minimum = {'kind': 'finite', 'value': str(candidate_value),
                               'method': 'attained_certified_lower_bound',
                               'lower_bound_proof': positive_lower_bound['proof'], 'attainment': attainment}
        else:
            rational_cell = next((c for c in active if all(isinstance(x, str) for x in c['sample'])), None)
            if rational_cell is not None:
                candidate_value = peval(quantity, [rational(x) for x in rational_cell['sample']])
                if candidate_value > 0:
                    candidate_proof = evidence.universal(
                        IMPLIES(domain, atom(sub(quantity, constant(candidate_value, n)), '>=')), n)
                    if candidate_proof['holds']:
                        positive_lower_bound = {'value': str(candidate_value), 'proof': candidate_proof}
                        minimum = {'kind': 'finite', 'value': str(candidate_value),
                                   'method': 'attained_certified_lower_bound', 'lower_bound_proof': candidate_proof,
                                   'attainment': {'exists': True, 'query': query,
                                                 'witness': me_cell_witness(query, rational_cell)}}
        if positive_lower_bound is not None:
            report.update({'status': 'POSITIVE_INFIMUM', 'zero_infimum_certified': False,
                           'zero_approachability': {'holds': False, 'method': 'certified_positive_lower_bound',
                                                   'proof': positive_lower_bound['proof']},
                           'uniform_positive_bound': {'exists': True, 'method': 'certified_positive_lower_bound',
                                                      'proof': positive_lower_bound['proof'],
                                                      'bound_witness': {'value': positive_lower_bound['value'],
                                                                        'proof': positive_lower_bound['proof']}}})
        else:
            report.update(me_quantified_zero_approachability(domain, quantity, n, evidence))
    if exact_infimum:
        if report['zero_infimum_certified']:
            report['infimum'] = {'kind': 'finite', 'value': '0',
                                  'method': 'nonnegative_and_arbitrarily_small',
                                  'attainment': zero_attainment}
        elif minimum is not None:
            report['infimum'] = minimum
        else:
            report['infimum'] = me_exact_infimum(domain, quantity, n, evidence)
    return report


def me_quantified_zero_approachability(domain, quantity, n, evidence):
        dimension = n + 1
        epsilon = variable(0, dimension)
        lifted_domain = me_lift_formula(domain, 1, n, dimension)
        lifted_quantity = me_lift_polynomial(quantity, 1, n, dimension)
        approximation = IMPLIES(atom(epsilon, '>'),
                                AND(lifted_domain, atom(sub(lifted_quantity, epsilon), '<')))
        quantifiers = ['forall'] + ['exists'] * n
        aq, roots, cad = evidence.quantified(approximation, dimension, quantifiers)
        require(len(roots) == 1 and roots[0]['level'] == 0, 'closed infimum query must have one truth value')
        approaches_zero = roots[0]['truth']
        uniform_formula = AND(atom(epsilon, '>'),
                              IMPLIES(lifted_domain, atom(sub(lifted_quantity, epsilon), '>=')))
        uniform = {'exists': not approaches_zero, 'query': aq,
                   'derivation': 'exact_quantifier_negation', 'formula': uniform_formula,
                   'quantifiers': ['exists'] + ['forall'] * n, 'bound_witness': None}
        if not approaches_zero:
            epsilon_cell = cad['cells'][roots[0]['witness_child']]
            uniform['bound_witness'] = {'query': aq, 'cell': epsilon_cell['id'],
                                        'value': epsilon_cell['sample'][0]}
        return {'status': 'ZERO_INFIMUM_UNATTAINED' if approaches_zero else 'POSITIVE_INFIMUM',
                'zero_infimum_certified': approaches_zero,
                'zero_approachability': {'holds': approaches_zero, 'query': aq,
                                        'formula': approximation, 'quantifiers': quantifiers},
                'uniform_positive_bound': uniform}


def audit_slack_infimum(item, legal, n, evidence):
    fields(item, ('id', 'poly'), ('exact_infimum',))
    identifier = me_identifier(item['id'])
    quantity = poly(item['poly'], n)
    report = me_infimum_analysis(legal, quantity, n, evidence, me_exact_option(item))
    report.update({'id': identifier, 'quantity': packed(quantity),
                   'scope': 'infimum of the declared polynomial on the entire legal locus'})
    return report


def audit_observation_adequacy(item, legal, semantics, n, evidence):
    fields(item, ('id', 'observations'))
    identifier = me_identifier(item['id'])
    require(isinstance(item['observations'], list), 'observation polynomial list required')
    observations = [poly(p, n) for p in item['observations']]
    domain = me_pair_domain(legal, n)
    observation_equal = me_pair_equal(observations, n)
    task_equal = me_pair_equal(semantics, n)
    query, cells, unused = evidence.cad([domain, observation_equal, task_equal], 2 * n)
    active = [c for c in cells if c['values'][0]]
    loses_task = next((c for c in active if c['values'][1] and not c['values'][2]), None)
    adds_information = next((c for c in active if c['values'][2] and not c['values'][1]), None)

    def implication_result(counterexample):
        witness = me_pair_witness(query, counterexample, n)
        if witness is not None:
            witness.update({'observations_equal': counterexample['values'][1],
                            'task_equal': counterexample['values'][2]})
        return {'holds': counterexample is None, 'query': query, 'counterexample': witness}

    sufficient = implication_result(loses_task)
    reverse = implication_result(adds_information)
    return {'id': identifier, 'status': 'EMPTY_DOMAIN' if not active else
            'TASK_SUFFICIENT_OBSERVATIONS' if sufficient['holds'] else 'TASK_INSUFFICIENT_OBSERVATIONS',
            'legal_nonempty': bool(active), 'pair_query': query,
            'task_factors_through_observation': sufficient,
            'observation_factors_through_task': reverse,
            'same_equivalence_relation': sufficient['holds'] and reverse['holds'],
            'factorization_scope': 'semialgebraic functions on attained images',
            'polynomial_or_continuous_factor_not_asserted': True}


def audit_quantizer(item, legal, semantics, n, evidence):
    fields(item, ('id', 'pieces'))
    identifier = me_identifier(item['id'])
    require(isinstance(item['pieces'], list) and item['pieces'], 'nonempty quantizer piece list required')
    grouped = {}
    for part in item['pieces']:
        fields(part, ('when', 'label'))
        label = str(rational(part['label']))
        grouped.setdefault(label, []).append(formula(part['when'], n))
    labels = sorted(grouped, key=Fraction)
    guards = [OR(*grouped[label]) for label in labels]
    coverage_formula = OR(*guards)
    deterministic_formula = AND(*(NOT(AND(guards[i], guards[j]))
                                  for i in range(len(guards)) for j in range(i + 1, len(guards))))
    query, cells, unused = evidence.cad([legal, coverage_formula, deterministic_formula], n)
    active = [c for c in cells if c['values'][0]]
    coverage = me_property(query, active, 1)
    determinism = me_property(query, active, 2)
    report = {'id': identifier, 'labels': labels, 'legal_nonempty': bool(active),
              'coverage': coverage, 'determinism': determinism, 'task_adequacy': None,
              'guard_scope': 'arbitrary quantifier-free polynomial guards; strict ties permitted'}
    if not coverage['holds'] or not determinism['holds']:
        report['status'] = 'INVALID_QUANTIZER'
        return report
    if not active:
        report.update({'status': 'EMPTY_DOMAIN',
                       'task_adequacy': {'holds': True, 'query': query, 'vacuous': True,
                                         'counterexample': None}})
        return report
    pair_domain = me_pair_domain(legal, n)
    left_guards = [me_lift_formula(g, 0, n, 2 * n) for g in guards]
    right_guards = [me_lift_formula(g, n, n, 2 * n) for g in guards]
    same_label = OR(*(AND(a, b) for a, b in zip(left_guards, right_guards)))
    task_equal = me_pair_equal(semantics, n)
    pair_query, pair_cells, unused = evidence.cad(
        [pair_domain, same_label, task_equal] + left_guards + right_guards, 2 * n)
    collision = next((c for c in pair_cells if c['values'][0] and c['values'][1] and not c['values'][2]), None)
    witness = me_pair_witness(pair_query, collision, n)
    if witness is not None:
        left_labels = [label for i, label in enumerate(labels) if collision['values'][3 + i]]
        right_labels = [label for i, label in enumerate(labels)
                        if collision['values'][3 + len(labels) + i]]
        require(len(left_labels) == 1 and len(right_labels) == 1,
                'valid quantizer collision must have unique labels')
        witness.update({'left_label': left_labels[0], 'right_label': right_labels[0],
                        'task_equal': collision['values'][2]})
    report.update({'status': 'TASK_ADEQUATE_QUANTIZER' if collision is None else 'TASK_COLLISION',
                   'task_adequacy': {'holds': collision is None, 'query': pair_query,
                                     'counterexample': witness},
                   'factorization_scope': 'task value is determined by the attained quantizer label'})
    return report


def audit_task_separation(item, legal, semantics, n, evidence):
    fields(item, ('id', 'squared_distance', 'lower_bound_squared'), ('exact_infimum',))
    identifier = me_identifier(item['id'])
    quantity = poly(item['squared_distance'], 2 * n)
    lower = rational(item['lower_bound_squared'])
    require(lower >= 0, 'squared separation lower bound must be nonnegative')
    pair_domain = me_pair_domain(legal, n)
    distinct_domain = AND(pair_domain, NOT(me_pair_equal(semantics, n)))
    euclidean = {}
    differences = []
    for i in range(n):
        difference = sub(variable(i, 2 * n), variable(n + i, 2 * n))
        differences.append(difference)
        euclidean = add(euclidean, mul(difference, difference))
    if quantity == euclidean:
        cone = {'schema': 'rational_cone/1', 'id': identifier + '-euclidean-nonnegative',
                'dimension': 2 * n, 'kind': 'nonnegative', 'target': packed(quantity),
                'equalities': [], 'nonnegative': [], 'nonzero': [],
                'certificate': {'ideal': [], 'preorder': [{'factors': [], 'squares':
                                [{'weight': '1', 'poly': packed(p)} for p in differences]}],
                                'monoid_powers': None}}
        nonnegative_pairs = {'holds': True, 'method': 'squared_euclidean_identity',
                             'cone_certificate': cone, 'verification': check_cone_certificate(cone)}
    else:
        nonnegative_pairs = evidence.universal(IMPLIES(pair_domain, atom(quantity, '>=')), 2 * n)
    lower_proof = evidence.universal(
        IMPLIES(distinct_domain, atom(sub(quantity, constant(lower, 2 * n)), '>=')), 2 * n)
    positive_bound = {'value': str(lower), 'proof': lower_proof} if lower > 0 and lower_proof['holds'] else None
    zero_limit = None
    if n == 1 and quantity == euclidean:
        nonconstant = next((i for i, p in enumerate(semantics) if any(e[0] > 0 for e in p)), None)
        if nonconstant is not None:
            interval_query, interval_cells, unused = evidence.cad([legal], 1)
            interval_cell = next((c for c in interval_cells if c['values'][0] and c['dimension'] == 1), None)
            if interval_cell is not None:
                zero_limit = {
                    'method': 'nonconstant_univariate_task_on_open_legal_cell',
                    'query': interval_query, 'cell': interval_cell['id'],
                    'sample': interval_cell['sample'], 'task_index': nonconstant,
                    'task_polynomial': packed(semantics[nonconstant]),
                    'justification': 'a nonconstant polynomial is not constant on any open interval; distinct task values occur arbitrarily near an interior point',
                    'squared_distance_identity': packed(euclidean),
                }
    analysis = me_infimum_analysis(distinct_domain, quantity, 2 * n, evidence,
                                   me_exact_option(item), positive_bound, zero_limit)
    status = ('NO_TASK_DISTINCT_PAIRS' if not analysis['domain_nonempty']['exists'] else
              'INVALID_SQUARED_DISTANCE' if not nonnegative_pairs['holds'] else analysis['status'])
    return {'id': identifier, 'status': status,
            'coordinate_order': 'left state followed by right state',
            'distance_kind': 'squared_euclidean' if quantity == euclidean else 'declared_polynomial_quantity',
            'metric_axioms_for_arbitrary_polynomial_not_asserted': quantity != euclidean,
            'nonnegative_on_legal_pairs': nonnegative_pairs,
            'lower_bound_squared': str(lower), 'lower_bound_proof': lower_proof,
            'infimum_analysis': analysis,
            'scope': 'infimum over legal pairs with unequal declared task-polynomial values'}


# Standalone input/output layer. _ENTRY_ROLE is assigned by the package builder.
import argparse
import pathlib

def process_spec(spec):
    require(isinstance(spec,dict),'specification record required')
    tag=spec.get('schema')
    if tag=='symbolic_candidate/1':
        candidates,claims,comparisons,algebra=[spec],[],[],[]
    elif tag=='free_proof_synthesis/1':
        candidates,claims,comparisons,algebra=[],[spec],[],[]
    elif tag=='rational_cone/1':
        candidates,claims,comparisons,algebra=[],[],[],[spec]
    elif tag=='q102.bundle/1':
        fields(spec,('schema','candidates','claims','comparisons','algebra'))
        candidates,claims,comparisons,algebra=(spec[k] for k in ('candidates','claims','comparisons','algebra'))
    else:
        raise Unsupported('unsupported specification schema')
    evidence=Evidence()
    audits=[audit_candidate(s,evidence) for s in named(candidates)]
    proofs=[synthesize_claim(s,evidence) for s in named(claims)]
    cone=[check_cone_certificate(s) for s in named(algebra)]
    byid={x['id']:x for x in audits}
    paired=[]
    require(isinstance(comparisons,list),'comparison list required')
    for pair in comparisons:
        require(isinstance(pair,list) and len(pair)==2 and all(x in byid for x in pair),'unknown comparison candidate')
        paired.append(compare_candidates(byid[pair[0]],byid[pair[1]]))
    return {'audits':audits,'proofs':proofs,'comparisons':paired,'algebra':cone},evidence.queries

def make_certificate(spec):
    result,evidence=process_spec(spec)
    return {'schema':'q102.certificate/1','input':spec,'input_sha256':digest(spec),
            'result':result,'evidence':evidence}

def verify_certificate(envelope):
    fields(envelope,('schema','input','input_sha256','result','evidence'))
    require(envelope['schema']=='q102.certificate/1','certificate schema')
    require(envelope['input_sha256']==digest(envelope['input']),'input digest mismatch')
    rebuilt=make_certificate(envelope['input'])
    require(canonical(rebuilt)==canonical(envelope),'certificate differs from exact independent recomputation')
    return {'status':'ACCEPTED_CERTIFICATE','input_sha256':envelope['input_sha256'],
            'audits':len(rebuilt['result']['audits']),'proofs':len(rebuilt['result']['proofs']),
            'comparisons':len(rebuilt['result']['comparisons']),'algebra':len(rebuilt['result']['algebra']),
            'queries':len(rebuilt['evidence'])}

def read_source(path):
    return sys.stdin.read() if path=='-' else pathlib.Path(path).read_text(encoding='utf-8')

def main():
    parser=argparse.ArgumentParser(description='Exact continuous candidate and bounded native-construction certification')
    parser.add_argument('input',nargs='?',default='-')
    if _ENTRY_ROLE=='engine':
        parser.add_argument('-o','--output')
    args=parser.parse_args()
    try:
        data=read_json(read_source(args.input))
        if _ENTRY_ROLE=='engine':
            envelope=make_certificate(data)
            output=json.dumps(envelope,sort_keys=True,indent=2,ensure_ascii=False)+'\n'
            if args.output:
                pathlib.Path(args.output).write_text(output,encoding='utf-8')
                print(canonical({'status':'SYNTHESIZED','input_sha256':envelope['input_sha256']}))
            else:
                sys.stdout.write(output)
        else:
            print(canonical(verify_certificate(data)))
        return 0
    except Unsupported as error:
        print(canonical({'status':'INCONCLUSIVE','reason':str(error)}))
        return 2
    except (RecursionError,MemoryError) as error:
        print(canonical({'status':'INCONCLUSIVE','reason':'resource exhaustion: '+type(error).__name__}))
        return 2
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OSError) as error:
        print(canonical({'status':'INVALID_CERTIFICATE' if _ENTRY_ROLE=='checker' else 'INVALID_INPUT',
                         'reason':str(error)}))
        return 1

if __name__=='__main__':
    sys.exit(main())
