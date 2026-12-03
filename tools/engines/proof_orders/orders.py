"""Compiler for finite phase-indexed path presentations admitting a trace profile.

Pass a dictionary with states, deterministic transitions (source,label,target),
and equations with fields start, left, right. Word sides are lists of labels.
Diagram IDs are arbitrary consecutive integers starting at zero.
"""
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import chain, combinations, product
import json


@dataclass(frozen=True)
class Diagram:
    policy: str
    source: str
    target: str
    labels: tuple[tuple[int, str], ...]
    edges: frozenset[tuple[int, int]]


def _index_by_label_rank(policy, source, target, labels, order, edges):
    """Forget the supplied traversal except for ranks in each tag's own chain."""
    by_tag = defaultdict(list)
    for vertex in order:
        by_tag[labels[vertex]].append(vertex)
    ordered = [vertex for tag in sorted(by_tag) for vertex in by_tag[tag]]
    indices = {old: new for new, old in enumerate(ordered)}
    return Diagram(policy, source, target, tuple(labels[u] for u in ordered),
                   frozenset((indices[u], indices[v]) for u, v in edges))


def _topology(d, *, deterministic=False):
    """Topological traversal using only incidences and the number of vertices."""
    n = len(d.labels)
    succ, indegree = [[] for _ in range(n)], [0] * n
    for u, v in d.edges:
        succ[u].append(v)
        indegree[v] += 1
    if deterministic:
        for outgoing in succ:
            outgoing.sort()
    pending = deque(i for i in range(n) if indegree[i] == 0)
    order = []
    while pending:
        u = pending.popleft()
        order.append(u)
        for v in succ[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                pending.append(v)
    if len(order) != n:
        raise ValueError("Order has a directed cycle")
    return order, succ


def _phases(states, transitions):
    successors = defaultdict(set)
    for (source, _), target in transitions.items():
        successors[source].add(target)
    reachable = {}
    for start in states:
        seen, pending = {start}, [start]
        while pending:
            for target in successors[pending.pop()] - seen:
                seen.add(target)
                pending.append(target)
        reachable[start] = seen
    remaining, result = set(states), []
    for start in sorted(states):
        if start in remaining:
            phase = {q for q in reachable[start] if start in reachable[q]}
            remaining -= phase
            result.append(tuple(sorted(phase)))
    return tuple(result)


def _expand_definitions(alphabet, choices):
    """Expand acyclic definitions; return None when a cycle prevents expansion."""
    expansions = {a: (a,) for a, definition in zip(alphabet, choices) if definition is None}
    pending = {a: rhs for a, rhs in zip(alphabet, choices) if rhs is not None}
    while pending:
        ready = [a for a, rhs in pending.items() if all(b in expansions for b in rhs)]
        if not ready:
            return None
        for a in ready:
            expansions[a] = tuple(p for b in pending.pop(a) for p in expansions[b])
    return expansions


def _infer(alphabet, relations):
    alphabet = tuple(sorted(alphabet))
    options = {a: set() for a in alphabet}
    for left, right in relations:
        for lhs, rhs in [(left, right), (right, left)]:
            if len(lhs) == 1 and rhs:
                options[lhs[0]].add(rhs)
    for choices in product(*[(None, *sorted(options[a])) for a in alphabet]):
        expansion = _expand_definitions(alphabet, choices)
        if expansion is None:
            continue
        def expand(word):
            return tuple(p for a in word for p in expansion[a])
        residual = [(expand(l), expand(r)) for l, r in relations]
        independent = frozenset(tuple(sorted(l)) for l, r in residual
                                if len(l) == 2 and l[0] != l[1] and l[::-1] == r)
        primitives = [a for a, rhs in zip(alphabet, choices) if rhs is None]
        dependent_pairs = [pair for pair in combinations(primitives, 2) if pair not in independent]
        def equal(l, r):
            if Counter(l) != Counter(r):
                return False
            return all(tuple(a for a in l if a in pair) == tuple(a for a in r if a in pair)
                       for pair in dependent_pairs)
        if all(equal(l, r) for l, r in residual):
            return expansion, independent
    raise ValueError("No admissible acyclic macro and commutation profile")


def _word(side):
    if not isinstance(side, (list, tuple)) or not all(isinstance(s, str) for s in side):
        raise ValueError("An equation side must be a sequence of label strings")
    return tuple(side)


class Compiler:
    def __init__(self, spec):
        raw_states = spec["states"]
        if (not isinstance(raw_states, list) or not all(isinstance(q, str) for q in raw_states)
                or len(set(raw_states)) != len(raw_states)):
            raise ValueError("States must be distinct strings")
        self.states = frozenset(raw_states)
        self.transitions = {}
        for source, label, target in spec["transitions"]:
            if source not in self.states or target not in self.states or not isinstance(label, str):
                raise ValueError("Unknown state or invalid label in transition")
            if self.transitions.setdefault((source, label), target) != target:
                raise ValueError("Transitions must be deterministic by source and label")
        self.sccs = _phases(self.states, self.transitions)
        self.phase = {state: i for i, phase in enumerate(self.sccs) for state in phase}
        uses = [defaultdict(dict) for _ in self.sccs]
        for (q, a), r in self.transitions.items():
            uses[self.phase[q]][a][q] = r
        local, exits = [], []
        for i, uses_here in enumerate(uses):
            internal, external = set(), set()
            for a, arrows in uses_here.items():
                staying = sum(self.phase[r] == i for r in arrows.values())
                if staying:
                    if staying != len(arrows) or staying != len(self.sccs[i]):
                        raise ValueError(f"Partial or mixed internal label {a!r} in phase {i}")
                    internal.add(a)
                else:
                    external.add(a)
            local.append(internal)
            exits.append(external)
        at = {q: set() for q in self.states}
        for equation in spec["equations"]:
            q = equation["start"]
            if q not in self.states:
                raise ValueError("Unknown equation start")
            l, r = _word(equation["left"]), _word(equation["right"])
            if not (set(l) | set(r)) <= local[self.phase[q]]:
                raise ValueError("Equation uses a nonlocal step")
            if self._end(q, l) != self._end(q, r):
                raise ValueError("Equation is not parallel")
            at[q].add(tuple(sorted((l, r))))
        self.expansions, self.independence = [], []
        for i, phase in enumerate(self.sccs):
            relations = at[phase[0]]
            if any(at[q] != relations for q in phase):
                raise ValueError("Phase equations must be uniform at every state")
            expansion, independent = _infer(local[i], sorted(relations))
            self.expansions.append(expansion)
            self.independence.append(independent)
        self.tags = frozenset((i, a) for i in range(len(self.sccs))
                              for a in exits[i] | {p for v in self.expansions[i].values() for p in v})
        arrows = sorted((q, a, r) for (q, a), r in self.transitions.items())
        equations = sorted((q, l, r) for q, pairs in at.items() for l, r in pairs)
        self.policy = json.dumps([sorted(self.states), arrows, equations], separators=(",", ":"))

    def _end(self, q, word):
        for a in word:
            q = self._step(q, a)
        return q

    def _step(self, q, a):
        try:
            return self.transitions[q, a]
        except KeyError:
            raise ValueError(f"Unavailable step {a!r} at {q!r}") from None

    def _dependent(self, t, u):
        i, a = t
        j, b = u
        return i != j or tuple(sorted((a, b))) not in self.independence[i]

    def depict(self, start, word):
        if start not in self.states:
            raise ValueError("Unknown path source")
        q, labels = start, []
        for a in word:
            i = self.phase[q]
            q = self._step(q, a)
            labels.extend((i, p) for p in self.expansions[i].get(a, (a,)))
        edges = ((u, v) for v in range(len(labels)) for u in range(v)
                 if self._dependent(labels[u], labels[v]))
        return _index_by_label_rank(self.policy, start, q, labels, range(len(labels)), edges)

    def _inspect(self, d):
        if d.policy != self.policy or d.source not in self.states or d.target not in self.states:
            raise ValueError("Invalid diagram policy or boundary")
        for tag in d.labels:
            if (not isinstance(tag, tuple) or len(tag) != 2 or type(tag[0]) is not int
                    or not isinstance(tag[1], str) or tag not in self.tags):
                raise ValueError("Invalid primitive or exit tag")
        n = len(d.labels)
        for edge in d.edges:
            if (not isinstance(edge, tuple) or len(edge) != 2
                    or any(type(i) is not int or not 0 <= i < n for i in edge)):
                raise ValueError("Invalid edge endpoint")
        order, succ = _topology(d, deterministic=True)
        reach = [0] * n
        position = {u: k for k, u in enumerate(order)}
        for u in reversed(order):
            for v in sorted(succ[u], key=position.__getitem__):
                if not (reach[u] >> v) & 1:
                    if not self._dependent(d.labels[u], d.labels[v]):
                        raise ValueError("Cover between independent labels")
                    reach[u] |= (1 << v) | reach[v]
        for u, v in combinations(order, 2):
            if self._dependent(d.labels[u], d.labels[v]) and not (reach[u] >> v) & 1:
                raise ValueError("Incomparable dependent labels")
        q = d.source
        for u in order:
            i, a = d.labels[u]
            if self.phase[q] != i:
                raise ValueError("Tag is in the wrong phase")
            q = self._step(q, a)
        if q != d.target:
            raise ValueError("Incorrect target")
        return order, reach

    def verify(self, diagram):
        """Raise ValueError unless this is a legal diagram of this presentation."""
        self._inspect(diagram)

    def key(self, diagram):
        """Invariant of the labelled order and its typed boundary."""
        order, reach = self._inspect(diagram)
        counts = Counter()
        names = {}
        for u in order:
            tag = diagram.labels[u]
            names[u] = (tag, counts[tag])
            counts[tag] += 1
        ordered_pairs = [(names[u], names[v]) for u, v in combinations(order, 2)
                         if (reach[u] >> v) & 1]
        return (self.policy, diagram.source, diagram.target,
                tuple(sorted(names.values())), tuple(sorted(ordered_pairs)))

    def decode(self, diagram):
        """Read primitive/exit source labels in one valid topological order."""
        order, _ = self._inspect(diagram)
        return tuple(diagram.labels[u][1] for u in order)

    def compose(self, left, right):
        """Glue two previously accepted diagrams directly at their common state."""
        if self.policy != left.policy or self.policy != right.policy:
            raise ValueError("Incompatible presentation")
        if left.target != right.source:
            raise ValueError(f"Cannot glue endpoint {left.target} to start {right.source}")
        k = len(left.labels)
        edges = set(left.edges)
        edges.update((k + u, k + v) for u, v in right.edges)
        left_order, _ = _topology(left)
        right_order, _ = _topology(right)
        last_left = {left.labels[u]: u for u in left_order}
        first_right = {right.labels[v]: v for v in reversed(right_order)}
        edges.update((u, k + v) for a, u in last_left.items()
                     for b, v in first_right.items() if self._dependent(a, b))
        order = chain(left_order, (k + v for v in right_order))
        return _index_by_label_rank(self.policy, left.source, right.target,
                                    left.labels + right.labels, order, edges)
