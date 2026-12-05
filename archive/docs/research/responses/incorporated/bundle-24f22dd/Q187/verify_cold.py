from fractions import Fraction
from heapq import heappop, heappush

increments = (12, 20, 34)
targets = (62, 86, 63)
m = min(increments)
distance = [None] * m
predecessor = [None] * m
distance[0] = 0
queue = [(0, 0)]
counts = dict(pushes=1, pops=0, relaxations=0, improvements=0, stale=0)
settled = []

while queue:
    value, residue = heappop(queue)
    counts["pops"] += 1
    if value != distance[residue]:
        counts["stale"] += 1
        continue
    settled.append(residue)
    for increment in increments:
        destination = (residue + increment) % m
        candidate = value + increment
        counts["relaxations"] += 1
        old = distance[destination]
        if old is None or candidate < old:
            distance[destination] = candidate
            predecessor[destination] = (residue, increment)
            heappush(queue, (candidate, destination))
            counts["pushes"] += 1
            counts["improvements"] += 1

expected = [0, None, 74, None, 40, None, 54, None, 20, None, 34, None]
assert distance == expected
assert settled == [0, 8, 10, 4, 6, 2]
assert counts == dict(pushes=6, pops=6, relaxations=18, improvements=5, stale=0)

def predecessor_word(residue):
    reverse_word = []
    while residue != 0:
        prior, increment = predecessor[residue]
        reverse_word.append(increment)
        residue = prior
    return tuple(reversed(reverse_word))

for residue, value in enumerate(distance):
    if value is None:
        continue
    word = predecessor_word(residue)
    assert sum(word) == value
    assert value % m == residue
    assert all(increment in increments for increment in word)
    for increment in increments:
        destination = (residue + increment) % m
        assert distance[destination] is not None
        assert distance[destination] <= value + increment

rows = sorted(
    {value for value in distance if value is not None}
    | set(targets)
    | {
        value + increment
        for value in distance if value is not None
        for increment in increments
    }
)
assert rows == [0, 12, 20, 32, 34, 40, 46, 52, 54, 60,
                62, 63, 66, 68, 74, 86, 88, 94, 108]

def derived_reachable(target):
    threshold = distance[target % m]
    return threshold is not None and target >= threshold

brute = [False] * (max(rows) + 1)
brute[0] = True
for value in range(1, len(brute)):
    brute[value] = any(
        value >= increment and brute[value - increment]
        for increment in increments
    )
assert all(brute[value] == derived_reachable(value)
           for value in range(len(brute)))
assert [derived_reachable(target) for target in targets] == [False, True, False]
assert all(not derived_reachable(value) for value in range(-24, 0))

word = predecessor_word(86 % m) + (m,) * ((86 - distance[86 % m]) // m)
assert word == (20, 20, 34, 12)
assert sum(word) == 86

V = ((3, -5, -4), (0, 3, -1), (-1, 0, 2))
product = tuple(sum(increments[i] * V[i][j] for i in range(3))
                for j in range(3))
determinant = (
    V[0][0] * (V[1][1] * V[2][2] - V[1][2] * V[2][1])
    - V[0][1] * (V[1][0] * V[2][2] - V[1][2] * V[2][0])
    + V[0][2] * (V[1][0] * V[2][1] - V[1][1] * V[2][0])
)
assert product == (2, 0, 0)
assert determinant == 1
assert all(increment % 2 == 0 for increment in increments)
assert 3 * 12 - 34 == 2
for target, coefficients in {62: (-1, 2, 1), 86: (1, 2, 1)}.items():
    assert sum(a * c for a, c in zip(increments, coefficients)) == target
    z = target // 2
    assert 12 * (3 * z) + 34 * (-z) == target
assert 63 % 2 == 1

rational_witnesses = {62: Fraction(31, 6),
                      86: Fraction(43, 6),
                      63: Fraction(21, 4)}
assert all(q >= 0 and 12 * q == target
           for target, q in rational_witnesses.items())
assert (max(rows) - min(rows)) * Fraction(11, 2) > 297
assert (len(rows) - 1) * Fraction(15, 2) == 135

print("Verified thresholds:", distance)
print("Forward decisions:", dict(zip(targets, map(derived_reachable, targets))))
print("Recovered word:", word)
print("Dijkstra counts:", counts)
print("All local inequalities, control certificates, and finite cross-checks passed.")
