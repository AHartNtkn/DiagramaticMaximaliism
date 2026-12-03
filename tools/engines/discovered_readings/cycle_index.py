#!/usr/bin/env python3
"""Linear preprocessing for one successor oracle; for permutation actions.

Names are integers 0 through n-1. Preprocessing makes exactly n oracle calls on
a valid permutation. Later queries use stored coordinates. Large-integer costs
are those of Python integers; constant-time bounds concern word-sized counts.
"""


class CycleIndex:
    def __init__(self, n, successor):
        if type(n) is not int or n < 1:
            raise ValueError('n must be a positive integer')
        self.n = n
        successors = []
        used = [False] * n
        for x in range(n):
            y = successor(x)
            if type(y) is not int or not 0 <= y < n or used[y]:
                raise ValueError('Successor oracle must give a permutation of the named domain')
            used[y] = True
            successors.append(y)
        self.cycle_id = [-1] * n
        self.position = [-1] * n
        self.cycles = []
        for x in range(n):
            if self.cycle_id[x] != -1:
                continue
            cycle = []
            y = x
            while self.cycle_id[y] == -1:
                self.cycle_id[y] = len(self.cycles)
                self.position[y] = len(cycle)
                cycle.append(y)
                y = successors[y]
            self.cycles.append(tuple(cycle))

    def _check(self, x):
        if type(x) is not int or not 0 <= x < self.n:
            raise ValueError('Invalid source name')

    def reaches(self, x, y):
        self._check(x)
        self._check(y)
        return self.cycle_id[x] == self.cycle_id[y]

    def period(self, x):
        self._check(x)
        return len(self.cycles[self.cycle_id[x]])

    def iterate(self, x, steps):
        self._check(x)
        if type(steps) is not int or steps < 0:
            raise ValueError('Iteration count must be a nonnegative integer')
        cycle = self.cycles[self.cycle_id[x]]
        return cycle[(self.position[x] + steps) % len(cycle)]

    def next(self, x):
        return self.iterate(x, 1)

    def previous(self, x):
        self._check(x)
        cycle = self.cycles[self.cycle_id[x]]
        return cycle[(self.position[x] - 1) % len(cycle)]

    def distance(self, x, y):
        if not self.reaches(x, y):
            return None
        return (self.position[y] - self.position[x]) % self.period(x)


if __name__ == '__main__':
    permutation = (1, 2, 0, 4, 3, 5)
    index = CycleIndex(len(permutation), permutation.__getitem__)
    print({'cycles': index.cycles,
           'reachable_0_to_2': index.reaches(0, 2),
           'reachable_0_to_4': index.reaches(0, 4),
           'distance_0_to_2': index.distance(0, 2),
           'iterate_0_1000000': index.iterate(0, 1000000)})
