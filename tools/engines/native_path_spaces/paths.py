#!/usr/bin/env python3
"""Exact source-to-route compiler for prerequisite systems. Python 3.10+, standard library only.

Bitstrings use events in the JSON order, left to right. An edge [a,b] in
requires means a must be present whenever b is present. All moves toggle one
event. Optional forbidden words are lists of complete native bitstrings.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction


class Source:
    def __init__(self, data):
        self.data = data
        self.events = tuple(data["events"])
        if len(set(self.events)) != len(self.events) or not all(
                isinstance(x, str) and x for x in self.events):
            raise ValueError("Events must be distinct nonempty strings")
        self.n = len(self.events)
        self.index = {name: i for i, name in enumerate(self.events)}
        self.edges = tuple(sorted(set((self.index[a], self.index[b])
                                      for a, b in data.get("requires", []))))
        direct = [[] for _ in self.events]
        indegree = [0] * self.n
        for a, b in self.edges:
            direct[a].append(b)
            indegree[b] += 1
        ready = deque(i for i, degree in enumerate(indegree) if degree == 0)
        self.order = []
        while ready:
            a = ready.popleft()
            self.order.append(a)
            for b in direct[a]:
                indegree[b] -= 1
                if indegree[b] == 0:
                    ready.append(b)
        if len(self.order) != self.n:
            raise ValueError("Prerequisites have a directed cycle")
        self.pre = [0] * self.n
        for a in self.order:
            for b in direct[a]:
                self.pre[b] |= self.pre[a] | (1 << a)
        self.post = [0] * self.n
        for b in range(self.n):
            for a in range(self.n):
                if self.pre[b] >> a & 1:
                    self.post[a] |= 1 << b
        self.forbidden = tuple(tuple(self.parse(x) for x in word)
                               for word in data.get("forbidden", []))
        if any(len(word) < 2 for word in self.forbidden):
            raise ValueError("Forbidden words must have at least two states")
        if any(not self.valid(state) for word in self.forbidden for state in word):
            raise ValueError("Forbidden words must name valid native states")
        self.prefixes = {()}
        for word in self.forbidden:
            self.prefixes.update(word[:i] for i in range(1, len(word)))
        self.prefixes = tuple(sorted(self.prefixes, key=lambda w: (len(w), w)))

    def parse(self, bits):
        if not isinstance(bits, str) or len(bits) != self.n or set(bits) - {"0", "1"}:
            raise ValueError(f"Expected a bitstring of length {self.n}")
        return sum((char == "1") << i for i, char in enumerate(bits))

    def bits(self, mask):
        return "".join(str(mask >> i & 1) for i in range(self.n))

    def valid(self, mask):
        return (type(mask) is int and 0 <= mask < 1 << self.n
                and all(not (mask >> b & 1) or mask >> a & 1
                        for a, b in self.edges))

    def invalid_reason(self, mask):
        if type(mask) is not int or not 0 <= mask < 1 << self.n:
            return {"invalid_state": repr(mask),
                    "expected": f"integer mask from 0 through {(1 << self.n) - 1}"}
        for a, b in self.edges:
            if mask >> b & 1 and not mask >> a & 1:
                return {"present": self.events[b], "missing_prerequisite": self.events[a]}
        return None

    def neighbors(self, mask):
        for i in self.order:
            if mask >> i & 1:
                if not (self.post[i] & mask):
                    yield mask ^ (1 << i)
            elif not (self.pre[i] & ~mask):
                yield mask | (1 << i)

    def chains(self):
        """Minimum chain partition from matching in the strict-order relation."""
        right_to_left = {}

        def augment(left, visited):
            for right in self.order:
                if not (self.post[left] >> right & 1) or right in visited:
                    continue
                visited.add(right)
                if right not in right_to_left or augment(right_to_left[right], visited):
                    right_to_left[right] = left
                    return True
            return False

        for left in self.order:
            augment(left, set())
        following = {left: right for right, left in right_to_left.items()}
        chains = []
        for root in self.order:
            if root in right_to_left:
                continue
            chain = [root]
            while chain[-1] in following:
                chain.append(following[chain[-1]])
            chains.append(tuple(chain))
        return tuple(chains)

    def corridor(self, chains=None):
        chains = self.chains() if chains is None else chains
        if len(chains) > 2:
            raise ValueError("This source requires more than two chain coordinates")
        a, b = (chains + ((), ()))[:2]
        lower = [0]
        for p in a:
            lower.append(max(lower[-1], max((j + 1 for j, q in enumerate(b)
                                             if self.pre[p] >> q & 1), default=0)))
        b_need = [0]
        for q in b:
            b_need.append(max(b_need[-1], max((i + 1 for i, p in enumerate(a)
                                              if self.pre[q] >> p & 1), default=0)))
        upper = [max(j for j, requirement in enumerate(b_need) if requirement <= i)
                 for i in range(len(a) + 1)]
        return a, b, lower, upper

    def chart(self, mask, chains=None):
        chains = self.chains() if chains is None else chains
        return tuple(sum(mask >> p & 1 for p in chain) for chain in chains)

    def native_route(self, start, goal):
        """Direct shortest witness for a source without a history filter."""
        if self.forbidden:
            raise ValueError("History-filtered routes require search, not Hamming serialization")
        if not self.valid(start) or not self.valid(goal):
            raise ValueError("Route endpoints must be native states")
        state = start
        route = [state]
        for p in reversed(self.order):
            if (start & ~goal) >> p & 1:
                state ^= 1 << p
                route.append(state)
        for p in self.order:
            if (goal & ~start) >> p & 1:
                state ^= 1 << p
                route.append(state)
        return route

    def waypoint(self, start, goal, via):
        """Direct shortest-waypoint criterion for a source without a history filter."""
        if self.forbidden:
            raise ValueError("History-filtered waypoint queries require search")
        if not all(self.valid(x) for x in (start, goal, via)):
            raise ValueError("All three selected states must be native")
        missing = (start & goal) & ~via
        extra = via & ~(start | goal)
        slack = 2 * (missing.bit_count() + extra.bit_count())
        return {"on_shortest_route": slack == 0, "excess_moves": slack,
                "missing_fixed_events": [self.events[p] for p in range(self.n) if missing >> p & 1],
                "extra_fixed_events": [self.events[p] for p in range(self.n) if extra >> p & 1]}

    def point_valid(self, point):
        return (len(point) == self.n and all(0 <= x <= 1 for x in point)
                and all(point[b] == 0 or point[a] == 1 for a, b in self.edges))

    def segment_valid(self, x, y):
        return (self.point_valid(x) and self.point_valid(y)
                and all((x[b] == y[b] == 0) or (x[a] == y[a] == 1)
                        for a, b in self.edges))

    def decode_point(self, point):
        point = tuple(map(Fraction, point))
        if not self.point_valid(point):
            raise ValueError("Point violates the concurrent-progress interpretation")
        return {"completed": [name for name, value in zip(self.events, point) if value == 1],
                "active": {name: str(value) for name, value in zip(self.events, point) if 0 < value < 1},
                "not_started": [name for name, value in zip(self.events, point) if value == 0]}

    def decode_path(self, points):
        """Serialize an exact finite rational PL path with native endpoints.

        Ties at 1/2 are serialized in the source's transported topological
        order. Only the history-free interpretation licenses these batches.
        Tangencies can produce a toggle and its inverse; no length claim is
        made for non-geodesic curves.
        """
        if self.forbidden:
            raise ValueError("History filters require checked directed edge routes")
        points = [tuple(map(Fraction, point)) for point in points]
        if not points or not all(self.point_valid(point) for point in points):
            raise ValueError("Invalid point in the path")
        if not all(value in (0, 1) for point in (points[0], points[-1]) for value in point):
            raise ValueError("A native path witness requires native endpoints")
        if not all(self.segment_valid(x, y) for x, y in zip(points, points[1:])):
            raise ValueError("A drawn segment crosses an inadmissible region")

        def rounded(point):
            return sum((value >= Fraction(1, 2)) << i for i, value in enumerate(point))

        route = [rounded(points[0])]
        for x, y in zip(points, points[1:]):
            times = {Fraction(0), Fraction(1)}
            for a, b in zip(x, y):
                if a != b:
                    t = (Fraction(1, 2) - a) / (b - a)
                    if 0 <= t <= 1:
                        times.add(t)
            times = sorted(times)
            samples = sorted(set(times) | {(a + b) / 2 for a, b in zip(times, times[1:])})
            for t in samples:
                target = rounded(tuple(a + t * (b - a) for a, b in zip(x, y)))
                if target != route[-1]:
                    route.extend(self.native_route(route[-1], target)[1:])
        if not self.replay(route)["legal"]:
            raise RuntimeError("Internal error: decoded path is not native")
        return route

    @staticmethod
    def is_suffix(word, suffix):
        return not suffix or word[-len(suffix):] == suffix

    def advance(self, memory, state):
        word = memory + (state,)
        if any(self.is_suffix(word, bad) for bad in self.forbidden):
            return None
        return max((prefix for prefix in self.prefixes if self.is_suffix(word, prefix)), key=len)

    def replay(self, word):
        if not word:
            raise ValueError("A history must start at a native state")
        memory = ()
        rows = []
        for i, state in enumerate(word):
            if not self.valid(state):
                return {"legal": False, "index": i, "reason": self.invalid_reason(state)}
            if i and (word[i - 1] ^ state).bit_count() != 1:
                return {"legal": False, "index": i, "reason": "Move must toggle one event"}
            memory = self.advance(memory, state)
            if memory is None:
                return {"legal": False, "index": i, "reason": "Forbidden history suffix"}
            rows.append({"state": self.bits(state), "memory": [self.bits(x) for x in memory]})
        return {"legal": True, "trace": rows}

    def successors(self, node, via):
        state, memory, visited = node
        for target in self.neighbors(state):
            updated = self.advance(memory, target)
            if updated is not None:
                yield (target, updated, visited or target == via)

    def search(self, start, goal, via=None, prefix=None):
        if not self.valid(start) or not self.valid(goal) or (via is not None and not self.valid(via)):
            raise ValueError("Selected endpoints and waypoint must be native states")
        prefix = [start] if prefix is None else list(prefix)
        if not prefix or prefix[-1] != start or not self.replay(prefix)["legal"]:
            raise ValueError("Supplied initial history is illegal or has a different endpoint")
        memory = ()
        for state in prefix:
            memory = self.advance(memory, state)
        # Waypoint refers to the continuation, including its initial endpoint.
        first = (start, memory, via is None or start == via)
        distance, parent = {first: 0}, {}
        queue = deque([first])
        while queue:
            node = queue.popleft()
            for child in self.successors(node, via):
                if child not in distance:
                    distance[child] = distance[node] + 1
                    parent[child] = node
                    queue.append(child)
        targets = [node for node in distance if node[0] == goal and node[2]]
        target = min(targets, key=distance.get) if targets else None
        route = []
        if target is not None:
            node = target
            while True:
                route.append(node)
                if node == first:
                    break
                node = parent[node]
            route.reverse()
        nodes = list(distance)
        ids = {node: i for i, node in enumerate(nodes)}
        certificate = {
            "schema": "path-search.v1", "source": self.data,
            "start": self.bits(start), "goal": self.bits(goal),
            "via": None if via is None else self.bits(via),
            "prefix": [self.bits(x) for x in prefix],
            "records": [{"state": self.bits(node[0]),
                         "memory": [self.bits(x) for x in node[1]],
                         "visited": node[2], "distance": distance[node],
                         "parent": None if node == first else ids[parent[node]]}
                        for node in nodes],
            "route": [ids[node] for node in route],
            "answer": None if target is None else distance[target],
        }
        verify_certificate(certificate)
        return certificate


def verify_certificate(certificate, expected_source=None, expected_query=None):
    """Check source-derived closure, shortest labels and parent witnesses; no BFS."""
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(certificate["schema"] == "path-search.v1", "Unknown schema")
    if expected_source is not None:
        require(certificate["source"] == expected_source, "Certificate source differs from the intended source")
    if expected_query is not None:
        for key, value in expected_query.items():
            require(certificate[key] == value, f"Certificate {key} differs from the intended query")
    source = Source(certificate["source"])
    start, goal = source.parse(certificate["start"]), source.parse(certificate["goal"])
    via = None if certificate["via"] is None else source.parse(certificate["via"])
    require(source.valid(start) and source.valid(goal) and (via is None or source.valid(via)), "Invalid query")
    prefix = tuple(source.parse(x) for x in certificate["prefix"])
    require(bool(prefix) and prefix[-1] == start and source.replay(prefix)["legal"], "Invalid initial history")
    memory = ()
    for state in prefix:
        memory = source.advance(memory, state)
    first = (start, memory, via is None or start == via)
    records = certificate["records"]
    nodes, distance, parents = [], {}, []
    for record in records:
        node = (source.parse(record["state"]), tuple(source.parse(x) for x in record["memory"]), record["visited"])
        require(source.valid(node[0]) and node[1] in source.prefixes and type(node[2]) is bool, "Invalid lifted node")
        require(node not in distance, "Duplicate lifted node")
        require(type(record["distance"]) is int and record["distance"] >= 0, "Invalid distance")
        nodes.append(node)
        distance[node] = record["distance"]
        parents.append(record["parent"])
    require(first in distance and distance[first] == 0, "Missing start")
    for i, node in enumerate(nodes):
        parent_id = parents[i]
        if node == first:
            require(parent_id is None, "Start has a parent")
        else:
            require(type(parent_id) is int and 0 <= parent_id < len(nodes), "Invalid parent")
            parent = nodes[parent_id]
            require(node in tuple(source.successors(parent, via)), "Illegal parent edge")
            require(distance[node] == distance[parent] + 1, "Parent distance mismatch")
        for child in source.successors(node, via):
            require(child in distance, "Reachable set is not closed")
            require(distance[child] <= distance[node] + 1, "Distance labels admit a shorter route")
    targets = [node for node in nodes if node[0] == goal and node[2]]
    optimum = min((distance[node] for node in targets), default=None)
    answer = certificate["answer"]
    require(answer is None or type(answer) is int, "Invalid answer type")
    require(answer == optimum, "Wrong answer")
    route_ids = certificate["route"]
    require(isinstance(route_ids, list) and all(type(i) is int and 0 <= i < len(nodes) for i in route_ids), "Invalid route indices")
    route = [nodes[i] for i in route_ids]
    if optimum is None:
        require(not route, "Unreachable answer has a route")
    else:
        require(bool(route) and route[0] == first and route[-1] in targets, "Wrong route endpoints")
        require(len(route) - 1 == optimum, "Route has wrong length")
        require(all(b in tuple(source.successors(a, via)) for a, b in zip(route, route[1:])), "Illegal route edge")
    return True
