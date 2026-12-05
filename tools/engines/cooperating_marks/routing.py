"""Compile local operations on a tree of binary registers from native affine laws."""
from __future__ import annotations

from dataclasses import dataclass
from functools import reduce
from heapq import heapify, heappop, heappush
from itertools import product
from typing import Iterable, Iterator, Sequence


def require(condition: bool, message: object) -> None:
    """An executable check that remains active under python -O."""
    if not condition:
        raise RuntimeError(str(message))


def parity(x: int) -> int:
    return x.bit_count() & 1


def from_bits(s: str) -> int:
    if not s or any(c not in "01" for c in s):
        raise ValueError("A bitstring must be nonempty and use only 0 and 1")
    return sum((c == "1") << i for i, c in enumerate(s))


def bits(x: int, n: int) -> str:
    if n < 1 or x < 0 or x >= 1 << n:
        raise ValueError("Value does not fit its declared number of bits")
    return "".join(str((x >> i) & 1) for i in range(n))


def check_matrix(a: Sequence[int], n: int | None = None) -> int:
    n = len(a) if n is None else n
    if n < 1 or len(a) != n or any(x < 0 or x >= 1 << n for x in a):
        raise ValueError("Expected a nonempty square GF(2) matrix")
    return n


def identity(n: int) -> tuple[int, ...]:
    if n < 1:
        raise ValueError("Dimension must be positive")
    return tuple(1 << i for i in range(n))


def mat_vec(a: Sequence[int], x: int) -> int:
    return sum(parity(row & x) << i for i, row in enumerate(a))


def mat_mul(a: Sequence[int], b: Sequence[int]) -> tuple[int, ...]:
    n = check_matrix(a)
    check_matrix(b, n)
    return tuple(reduce(int.__xor__, (b[j] for j in range(n) if row >> j & 1), 0)
                 for row in a)


def inverse(a: Sequence[int]) -> tuple[int, ...]:
    n = check_matrix(a)
    aug = [row | (1 << (n + i)) for i, row in enumerate(a)]
    for col in range(n):
        pivot = next((i for i in range(col, n) if aug[i] >> col & 1), None)
        if pivot is None:
            raise ValueError("The native system has no unique solution: singular matrix")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        for i in range(n):
            if i != col and aug[i] >> col & 1:
                aug[i] ^= aug[col]
    return tuple(row >> n for row in aug)


def row_basis(rows: Iterable[int], n: int) -> tuple[int, ...]:
    """Canonical reduced row-echelon basis, with pivot columns ascending."""
    work = list(rows)
    rank = 0
    for col in range(n):
        pivot = next((i for i in range(rank, len(work)) if work[i] >> col & 1), None)
        if pivot is None:
            continue
        work[rank], work[pivot] = work[pivot], work[rank]
        for i in range(len(work)):
            if i != rank and work[i] >> col & 1:
                work[i] ^= work[rank]
        rank += 1
    return tuple(work[:rank])


def span_coefficients_many(generators: Sequence[int], targets: Sequence[int]) -> tuple[int, ...]:
    """Express several targets after eliminating the generator matrix once."""
    pivots: dict[int, tuple[int, int]] = {}
    for j, generator in enumerate(generators):
        value, coefficients = generator, 1 << j
        while value:
            pivot = value.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (value, coefficients)
                break
            old_value, old_coefficients = pivots[pivot]
            value ^= old_value
            coefficients ^= old_coefficients
    results = []
    for target in targets:
        value, coefficients = target, 0
        while value:
            pivot = value.bit_length() - 1
            if pivot not in pivots:
                raise ValueError("Target does not belong to the supplied row space")
            old_value, old_coefficients = pivots[pivot]
            value ^= old_value
            coefficients ^= old_coefficients
        results.append(coefficients)
    return tuple(results)


def span_coefficients(generators: Sequence[int], target: int) -> int:
    """Return a bitmask selecting generators whose XOR equals target."""
    return span_coefficients_many(generators, (target,))[0]


def derive_implicit(a: Sequence[int], b: Sequence[int], c: int = 0
                    ) -> tuple[tuple[int, ...], int]:
    """Derive y=Mx+d from the native equation Ay=Bx+c."""
    n = check_matrix(a)
    check_matrix(b, n)
    if c < 0 or c >= 1 << n:
        raise ValueError("Constant does not fit the native dimension")
    ainv = inverse(a)
    return mat_mul(ainv, b), mat_vec(ainv, c)


def columns_to_rows(columns: Sequence[int]) -> tuple[int, ...]:
    n = len(columns)
    check_matrix(columns, n)
    return tuple(sum(((columns[j] >> i) & 1) << j for j in range(n))
                 for i in range(n))


def derive_projection(u: Sequence[int], v: Sequence[int], n: int
                      ) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
    """From complementary bases derive P, decode H, and encode H^-1.

    The native specification is: P(x) is the unique y in span(U) for which
    x+y is in span(V).  The arguments provide no computation stages.
    """
    if len(u) + len(v) != n:
        raise ValueError("Complementary bases must have n vectors in total")
    h = columns_to_rows(tuple(u) + tuple(v))
    hinv = inverse(h)
    diagonal = tuple((1 << i) if i < len(u) else 0 for i in range(n))
    return mat_mul(h, mat_mul(diagonal, hinv)), h, hinv


def derive_independent_encoding(matrix: Sequence[int], constant: int = 0) -> dict:
    """Recognize every independent n-bit encoding that retains local XOR.

    Such an encoding exists exactly when M^2=M.  This is not a restriction
    to linearly encoded candidates: a nonconstant binary quotient of the
    XOR group is a linear functional, up to exchanging its two labels.
    """
    n = check_matrix(matrix)
    if constant < 0 or constant >= 1 << n:
        raise ValueError("Constant does not fit the native dimension")
    square = mat_mul(matrix, matrix)
    defect = tuple(a ^ b for a, b in zip(square, matrix))
    if any(defect):
        witness = next(1 << i for i in range(n) if mat_vec(defect, 1 << i))
        return {"exists": False, "reason": "M squared differs from M",
                "witness": bits(witness, n),
                "M_x": bits(mat_vec(matrix, witness), n),
                "M_squared_x": bits(mat_vec(square, witness), n)}
    # A basis of im(M), followed by a basis of ker(M), gives native
    # vectors as columns of the decoder.  No eigenbasis is supplied.
    image_basis = row_basis(columns_to_rows(matrix), n)
    reduced = row_basis(matrix, n)
    pivots = tuple((row & -row).bit_length() - 1 for row in reduced)
    kernel_basis = tuple((1 << free) | sum(((row >> free) & 1) << pivot
                                         for row, pivot in zip(reduced, pivots))
                         for free in range(n) if free not in pivots)
    require(len(image_basis) + len(kernel_basis) == n, "Rank-nullity check failed")
    decode = columns_to_rows(image_basis + kernel_basis)
    encode = inverse(decode)
    keep_mask = (1 << len(image_basis)) - 1
    encoded_constant = mat_vec(encode, constant)
    diagonal = tuple((1 << i) if i < len(image_basis) else 0 for i in range(n))
    require(mat_mul(encode, mat_mul(matrix, decode)) == diagonal, "Derived recoding does not diagonalize M")
    return {"exists": True, "encode_rows": [bits(row, n) for row in encode],
            "decode_rows": [bits(row, n) for row in decode],
            "native_image_basis": [bits(row, n) for row in image_basis],
            "native_kernel_basis": [bits(row, n) for row in kernel_basis],
            "keep_mask": bits(keep_mask, n),
            "encoded_constant": bits(encoded_constant, n),
            "native_rule": "z' = (z AND keep_mask) XOR encoded_constant",
            "retained_XOR_rule": "encode(x XOR y) = encode(x) XOR encode(y)"}


def support_components(matrix: Sequence[int]) -> list[list[int]]:
    """Finest native vertex groups needing no communication between groups."""
    n = check_matrix(matrix)
    graph = [set() for _ in range(n)]
    for output, row in enumerate(matrix):
        for input_vertex in range(n):
            if input_vertex != output and row >> input_vertex & 1:
                graph[output].add(input_vertex)
                graph[input_vertex].add(output)
    groups, remaining = [], set(range(n))
    while remaining:
        root = min(remaining)
        reached, queue = {root}, [root]
        for u in queue:
            for v in sorted(graph[u]):
                if v not in reached:
                    reached.add(v)
                    queue.append(v)
        groups.append(sorted(reached))
        remaining -= reached
    return groups


def strongly_connected_support(matrix: Sequence[int]) -> bool:
    n = check_matrix(matrix)
    graph = [set() for _ in range(n)]
    reverse = [set() for _ in range(n)]
    for output, row in enumerate(matrix):
        for input_vertex in range(n):
            if input_vertex != output and row >> input_vertex & 1:
                graph[input_vertex].add(output)
                reverse[output].add(input_vertex)
    def reached(adjacencies: Sequence[set[int]]) -> int:
        seen, queue = {0}, [0]
        for u in queue:
            for v in adjacencies[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        return len(seen)
    return reached(graph) == n and reached(reverse) == n


def recoding_info(matrix: Sequence[int], constant: int = 0) -> dict:
    n = check_matrix(matrix)
    dependencies = [{"input": j, "output": i}
                    for i, row in enumerate(matrix) for j in range(n)
                    if i != j and row >> j & 1]
    with_and: dict = {"exists": not dependencies,
                      "reason": "XOR and AND force every nonconstant binary quotient to be a native coordinate, up to its two labels"}
    if dependencies:
        first = dependencies[0]
        x, xprime = 0, 1 << first["input"]
        with_and["native_conflict"] = {
            "output_vertex": first["output"], "input_1": bits(x, n),
            "input_2": bits(xprime, n),
            "equal_local_input_bit": 0,
            "required_output_1": (constant >> first["output"]) & 1,
            "required_output_2": ((mat_vec(matrix, xprime) ^ constant) >> first["output"]) & 1}
    return {"retain_local_XOR": derive_independent_encoding(matrix, constant),
            "retain_local_XOR_and_AND": with_and,
            "off_diagonal_dependencies": dependencies,
            "finest_independent_native_groups": support_components(matrix),
            "strongly_connected_native_dependency_graph": strongly_connected_support(matrix)}


def graph_components(adj: Sequence[Sequence[int]]) -> tuple[tuple[int, ...], ...]:
    remaining, groups = set(range(len(adj))), []
    while remaining:
        root = min(remaining)
        seen, queue = {root}, [root]
        for u in queue:
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        groups.append(tuple(sorted(seen)))
        remaining -= seen
    return tuple(groups)


def forest_adjacency(n: int, edges: Sequence[tuple[int, int]]) -> tuple[tuple[int, ...], ...]:
    if n < 1:
        raise ValueError("A forest needs at least one vertex")
    normalized = tuple(sorted(tuple(sorted(e)) for e in edges))
    if len(set(normalized)) != len(normalized):
        raise ValueError("Duplicate forest edge")
    neighbours = [[] for _ in range(n)]
    parents = list(range(n))
    def representative(v: int) -> int:
        while parents[v] != v:
            parents[v] = parents[parents[v]]
            v = parents[v]
        return v
    for u, v in normalized:
        if u == v or u < 0 or v >= n:
            raise ValueError("Bad forest edge")
        left, right = representative(u), representative(v)
        if left == right:
            raise ValueError("The supplied edges have a cycle")
        parents[left] = right
        neighbours[u].append(v)
        neighbours[v].append(u)
    return tuple(tuple(sorted(ns)) for ns in neighbours)


def adjacency(n: int, edges: Sequence[tuple[int, int]]) -> tuple[tuple[int, ...], ...]:
    adj = forest_adjacency(n, edges)
    if len(graph_components(adj)) != 1:
        raise ValueError("The access graph is not a connected tree")
    return adj


def source_side(adj: Sequence[Sequence[int]], u: int, v: int) -> tuple[int, ...]:
    seen, todo = {u}, [u]
    while todo:
        a = todo.pop()
        for b in adj[a]:
            if (a == u and b == v) or (a == v and b == u):
                continue
            if b not in seen:
                seen.add(b)
                todo.append(b)
    return tuple(sorted(seen))


def centre(adj: Sequence[Sequence[int]], vertices: Sequence[int] | None = None) -> int:
    def eccentricity(root: int) -> int:
        distances, todo = {root: 0}, [root]
        for u in todo:
            for v in adj[u]:
                if v not in distances:
                    distances[v] = distances[u] + 1
                    todo.append(v)
        return max(distances.values())
    return min(range(len(adj)) if vertices is None else vertices,
               key=lambda r: (eccentricity(r), r))


@dataclass(frozen=True)
class Signal:
    # An input is (vertex,-1,0).  A message bit is (source,target,index).
    source: int
    target: int = -1
    index: int = 0

    def name(self) -> str:
        return f"x_{self.source}" if self.target < 0 else f"m_{self.source}_{self.target}[{self.index}]"


@dataclass(frozen=True)
class Message:
    source: int
    target: int
    side: tuple[int, ...]
    basis: tuple[int, ...]
    references: tuple[Signal, ...]
    coefficients: tuple[int, ...]


@dataclass(frozen=True)
class Output:
    vertex: int
    references: tuple[Signal, ...]
    coefficients: int
    constant: int


@dataclass(frozen=True)
class Protocol:
    matrix: tuple[int, ...]
    constant: int
    edges: tuple[tuple[int, int], ...]
    root: int
    messages: tuple[Message, ...]
    outputs: tuple[Output, ...]
    schedule: tuple[tuple[int, int], ...]
    roots: tuple[int, ...] = ()

    @property
    def n(self) -> int:
        return len(self.matrix)

    @property
    def transmitted_bits(self) -> int:
        return sum(len(m.basis) for m in self.messages)

    @property
    def naive_xors(self) -> int:
        message_xors = sum(max(0, row.bit_count() - 1)
                           for m in self.messages for row in m.coefficients)
        output_xors = sum(max(0, o.coefficients.bit_count() + o.constant - 1)
                         for o in self.outputs)
        return message_xors + output_xors

    def run(self, x: int, trace: bool = False) -> tuple[int, list[dict]]:
        if x < 0 or x >= 1 << self.n:
            raise ValueError("Input does not fit the protocol")
        specs = {(m.source, m.target): m for m in self.messages}
        received: dict[tuple[int, int], int] = {}
        transcript: list[dict] = []

        def read(reference: Signal) -> int:
            if reference.target < 0:
                return (x >> reference.source) & 1
            return (received[reference.source, reference.target] >> reference.index) & 1

        for u, v in self.schedule:
            message = specs[u, v]
            available = sum(read(ref) << j for j, ref in enumerate(message.references))
            value = mat_vec(message.coefficients, available)
            received[u, v] = value
            if trace:
                transcript.append({
                    "step": len(transcript) + 1, "from": u, "to": v,
                    "source_side": list(message.side), "bits_sent": len(message.basis),
                    "native_linear_forms": [bits(row, self.n) for row in message.basis],
                    "values": [(value >> i) & 1 for i in range(len(message.basis))],
                    "local_formulas": [
                        " XOR ".join(ref.name() for j, ref in enumerate(message.references)
                                     if row >> j & 1) or "0"
                        for row in message.coefficients],
                })
        y = 0
        for output in self.outputs:
            available = sum(read(ref) << j for j, ref in enumerate(output.references))
            y |= (parity(output.coefficients & available) ^ output.constant) << output.vertex
        return y, transcript

    def describe(self) -> dict:
        return {
            "n": self.n, "matrix_rows": [bits(r, self.n) for r in self.matrix],
            "constant": bits(self.constant, self.n), "edges": [list(e) for e in self.edges],
            "root": self.root, "schedule": [list(e) for e in self.schedule],
            "roots": list(self.roots or (self.root,)), "is_forest": len(self.roots) > 1,
            "transmitted_bits": self.transmitted_bits, "naive_local_xors": self.naive_xors,
            "directed_cut_ranks": [
                {"from": m.source, "to": m.target, "source_side": list(m.side),
                 "rank": len(m.basis), "basis_rows": [bits(r, self.n) for r in m.basis]}
                for m in self.messages],
            "outputs": [
                {"vertex": o.vertex,
                 "formula": " XOR ".join(
                     [ref.name() for j, ref in enumerate(o.references)
                      if o.coefficients >> j & 1] + (["1"] if o.constant else [])) or "0"}
                for o in self.outputs],
        }


def derive_protocol(matrix: Sequence[int], constant: int,
                    edges: Sequence[tuple[int, int]], root: int | None = None,
                    allow_forest: bool = False) -> Protocol:
    n = check_matrix(matrix)
    if constant < 0 or constant >= 1 << n:
        raise ValueError("Constant does not fit the protocol")
    edges = tuple(sorted(tuple(sorted(e)) for e in edges))
    adj = forest_adjacency(n, edges) if allow_forest else adjacency(n, edges)
    if root is not None and (type(root) is not int or root not in range(n)):
        raise ValueError("Root must be a tree vertex")
    blocks = graph_components(adj)
    block_of = {v: block_number for block_number, block in enumerate(blocks) for v in block}
    if any(block_of[i] != block_of[j] and matrix[i] >> j & 1
           for i in range(n) for j in range(n)):
        raise ValueError("A native dependency crosses disconnected access blocks")
    roots = tuple(root if root in block else centre(adj, block) for block in blocks)
    directed = tuple(sorted((u, v) for a, b in edges for u, v in ((a, b), (b, a))))
    sides = {(u, v): source_side(adj, u, v) for u, v in directed}
    bases: dict[tuple[int, int], tuple[int, ...]] = {}
    for edge, side in sides.items():
        mask = sum(1 << i for i in side)
        bases[edge] = row_basis((matrix[i] & mask for i in range(n) if i not in side), n)

    def local_available(vertex: int, excluded_neighbour: int | None
                        ) -> tuple[tuple[Signal, ...], tuple[int, ...]]:
        references, vectors = [Signal(vertex)], [1 << vertex]
        for u in adj[vertex]:
            if u != excluded_neighbour:
                for j, row in enumerate(bases[u, vertex]):
                    references.append(Signal(u, vertex, j))
                    vectors.append(row)
        return tuple(references), tuple(vectors)

    messages = []
    for u, v in directed:
        references, available = local_available(u, v)
        coefficients = span_coefficients_many(available, bases[u, v])
        messages.append(Message(u, v, sides[u, v], bases[u, v], references, coefficients))
    outputs = []
    for v in range(n):
        references, available = local_available(v, None)
        outputs.append(Output(v, references, span_coefficients(available, matrix[v]),
                              (constant >> v) & 1))
    schedule = []
    for component_root in roots:
        parent, order = {component_root: -1}, [component_root]
        for u in order:
            for v in adj[u]:
                if v != parent[u]:
                    parent[v] = u
                    order.append(v)
        schedule.extend((u, parent[u]) for u in reversed(order[1:]))
        schedule.extend((u, v) for u in order for v in adj[u] if parent.get(v) == u)
    return Protocol(tuple(matrix), constant, edges, roots[0], tuple(messages), tuple(outputs),
                    tuple(schedule), roots)


def labelled_trees(n: int) -> Iterator[tuple[tuple[int, int], ...]]:
    if n < 1:
        raise ValueError("Dimension must be positive")
    if n == 1:
        yield ()
        return
    for sequence in product(range(n), repeat=n - 2):
        degree = [1] * n
        for v in sequence:
            degree[v] += 1
        leaves = [v for v in range(n) if degree[v] == 1]
        heapify(leaves)
        edges = []
        for v in sequence:
            leaf = heappop(leaves)
            edges.append(tuple(sorted((leaf, v))))
            degree[leaf] -= 1
            degree[v] -= 1
            if degree[v] == 1:
                heappush(leaves, v)
        edges.append(tuple(sorted((heappop(leaves), heappop(leaves)))))
        yield tuple(sorted(edges))


def optimize_tree(matrix: Sequence[int], constant: int = 0,
                  allowed_edges: Iterable[tuple[int, int]] | None = None,
                  edge_costs: dict[tuple[int, int], int] | None = None
                  ) -> tuple[Protocol, dict]:
    """Exact minimum of summed cut ranks among allowed labelled trees, n<=6.

    Edge costs price each transmitted bit.  This does not optimize local
    XOR work, preparation, scratch, or the price of changing the code.
    """
    n = check_matrix(matrix)
    if n > 6:
        raise ValueError("Exhaustive topology search is deliberately limited to n<=6")
    allowed = None if allowed_edges is None else {tuple(sorted(e)) for e in allowed_edges}
    costs = {} if edge_costs is None else {tuple(sorted(e)): cost for e, cost in edge_costs.items()}
    if any(type(cost) is not int or cost <= 0 for cost in costs.values()):
        raise ValueError("Edge costs must be positive integers")
    best: Protocol | None = None
    best_cost: int | None = None
    candidates = admitted = ties = 0
    for edges in labelled_trees(n):
        candidates += 1
        if allowed is not None and not set(edges) <= allowed:
            continue
        admitted += 1
        candidate = derive_protocol(matrix, constant, edges)
        cost = sum(len(m.basis) * costs.get(tuple(sorted((m.source, m.target))), 1)
                   for m in candidate.messages)
        if best is None or cost < best_cost:
            best, best_cost, ties = candidate, cost, 1
        elif cost == best_cost:
            ties += 1
            if candidate.edges < best.edges:
                best = candidate
    if best is None:
        raise ValueError("The allowed contacts have no spanning tree")
    return best, {"enumerated_trees": candidates, "allowed_trees": admitted,
                  "minimum_transmitted_bits": best.transmitted_bits if not costs else None,
                  "selected_transmitted_bits": best.transmitted_bits,
                  "minimum_weighted_cost": best_cost,
                  "minimizing_trees": ties, "tie_break": "lexicographically smallest sorted edge list"}


def choose_access_tree(matrix: Sequence[int], constant: int,
                       contacts: Iterable[tuple[int, int]] | None = None,
                       edge_costs: dict[tuple[int, int], int] | None = None
                       ) -> tuple[Protocol | None, dict]:
    """Choose a proved optimum when certified or searchable, otherwise a tree."""
    n = check_matrix(matrix)
    complete = {(i, j) for i in range(n) for j in range(i + 1, n)}
    allowed = complete if contacts is None else {tuple(sorted(e)) for e in contacts}
    if any(u < 0 or u >= v or v >= n for u, v in allowed):
        raise ValueError("Contacts must join two distinct existing vertices")
    costs = {} if edge_costs is None else {tuple(sorted(e)): cost for e, cost in edge_costs.items()}
    if any(type(cost) is not int or cost <= 0 for cost in costs.values()):
        raise ValueError("Edge costs must be positive integers")
    if not set(costs) <= allowed:
        raise ValueError("An edge cost was specified for an unavailable contact")
    hardware = [[] for _ in range(n)]
    for u, v in sorted(allowed):
        hardware[u].append(v)
        hardware[v].append(u)
    blocks = graph_components(hardware)
    if len(blocks) > 1:
        block_of = {v: k for k, block in enumerate(blocks) for v in block}
        crossing = [(j, i) for i, row in enumerate(matrix) for j in range(n)
                    if block_of[i] != block_of[j] and row >> j & 1]
        if crossing:
            j, i = crossing[0]
            parents = list(range(len(blocks)))
            def representative(v: int) -> int:
                while parents[v] != v:
                    parents[v] = parents[parents[v]]
                    v = parents[v]
                return v
            extra_contacts = []
            for source, target in crossing:
                left, right = representative(block_of[source]), representative(block_of[target])
                if left != right:
                    parents[left] = right
                    extra_contacts.append(list(sorted((source, target))))
            return None, {
                "method": "disconnected-access obstruction", "possible_with_existing_code": False,
                "hardware_blocks": [list(block) for block in blocks],
                "indistinguishable_at_vertices": list(blocks[block_of[i]]),
                "affected_output_vertex": i, "inaccessible_input_vertex": j,
                "input_1": bits(0, n), "input_2": bits(1 << j, n),
                "required_output_1": bits(constant, n),
                "required_output_2": bits(mat_vec(matrix, 1 << j) ^ constant, n),
                "sufficient_additional_contacts": extra_contacts,
                "reason": "The two inputs agree at every vertex able to communicate with the affected output, but require different output bits"}
        selected_edges, block_choices = [], []
        for block in blocks:
            local_index = {global_vertex: local_vertex for local_vertex, global_vertex in enumerate(block)}
            local_matrix = tuple(sum(((matrix[i] >> j) & 1) << local_index[j] for j in block)
                                 for i in block)
            local_constant = sum(((constant >> i) & 1) << local_index[i] for i in block)
            local_contacts = {(local_index[u], local_index[v]) for u, v in allowed if u in local_index and v in local_index}
            local_costs = {(local_index[u], local_index[v]): cost for (u, v), cost in costs.items()
                           if u in local_index and v in local_index}
            local_plan, choice = choose_access_tree(local_matrix, local_constant, local_contacts, local_costs)
            require(local_plan is not None, "An isolated aligned hardware block was unexpectedly obstructed")
            selected_edges.extend((block[u], block[v]) for u, v in local_plan.edges)
            block_choices.append({"vertices": list(block), "selection": choice})
        plan = derive_protocol(matrix, constant, selected_edges, allow_forest=True)
        cost = sum(len(m.basis) * costs.get(tuple(sorted((m.source, m.target))), 1)
                   for m in plan.messages)
        return plan, {"method": "independent hardware forest", "possible_with_existing_code": True,
                      "hardware_blocks": [list(block) for block in blocks],
                      "optimal_among_allowed_forests": all(choice["selection"].get("optimal_among_allowed_trees", False)
                                                           for choice in block_choices),
                      "selected_weighted_cost": cost, "selected_transmitted_bits": plan.transmitted_bits,
                      "block_choices": block_choices,
                      "fixed_forest_optimality": "Every directed forest edge attains its exact cut-rank minimum"}
    all_unit = all(costs.get(e, 1) == 1 for e in allowed)
    if allowed == complete and all_unit and strongly_connected_support(matrix):
        plan = derive_protocol(matrix, constant, tuple((0, i) for i in range(1, n)))
        bound = 2 * (n - 1)
        require(plan.transmitted_bits == bound, "Strong-connectivity optimality certificate failed")
        return plan, {"method": "strongly-connected support certificate",
                      "optimal_among_allowed_trees": True, "minimum_weighted_cost": bound,
                      "lower_bound": bound, "selected_transmitted_bits": plan.transmitted_bits,
                      "proof": "Every nontrivial cut has a dependency in both directions, hence each of n-1 tree cuts costs at least two bits; a star attains two bits on every leaf cut"}
    if n <= 6:
        plan, search = optimize_tree(matrix, constant, allowed, costs or None)
        return plan, {"method": "exhaustive labelled-tree search",
                      "optimal_among_allowed_trees": True, **search}
    seen, queue, tree = {0}, [0], []
    for u in queue:
        for v in sorted(hardware[u]):
            if v not in seen:
                seen.add(v)
                queue.append(v)
                tree.append((u, v))
    if len(seen) != n:
        raise ValueError("Available contacts are disconnected")
    plan = derive_protocol(matrix, constant, tree)
    cost = sum(len(m.basis) * costs.get(tuple(sorted((m.source, m.target))), 1)
               for m in plan.messages)
    return plan, {"method": "deterministic breadth-first spanning tree",
                  "optimal_among_allowed_trees": False, "selected_weighted_cost": cost,
                  "selected_transmitted_bits": plan.transmitted_bits,
                  "fixed_tree_optimality": "Every directed edge attains its exact cut-rank minimum"}


def derive_source(specification: dict) -> dict:
    """Compile a complete native JSON specification, with optional contacts.

    Exactly one of these source conventions is accepted:
      {"U": [bitstrings], "V": [bitstrings]}
      {"A": [row bitstrings], "B": [row bitstrings], "c": bitstring}
      {"M": [row bitstrings], "b": bitstring}

    B defaults to the identity; c and b default to zero.  Optional fields:
      contacts: [[u,v], ...] (defaults to all pairs),
      edge_costs: [[u,v,positive_integer_cost], ...],
      tree: [[u,v], ...] (use this fixed tree or independent forest),
      root: vertex (otherwise choose a centre),
      input: bitstring (execute the resulting plan and emit a transcript).
    """
    if not isinstance(specification, dict):
        raise ValueError("A source specification must be a JSON object")
    modes = [key for key in ("U", "A", "M") if key in specification]
    if len(modes) != 1:
        raise ValueError("Specify exactly one native source: U,V; A,B,c; or M,b")
    mode = modes[0]

    def parse_rows(value: object, label: str, dimension: int | None = None) -> tuple[int, ...]:
        if not isinstance(value, list) or not value or any(not isinstance(s, str) for s in value):
            raise ValueError(f"{label} must be a nonempty list of row bitstrings")
        dimension = len(value) if dimension is None else dimension
        if len(value) != dimension or any(len(s) != dimension for s in value):
            raise ValueError(f"{label} must be square with {dimension} columns")
        return tuple(map(from_bits, value))

    def parse_vector(value: object, dimension: int, label: str) -> int:
        if not isinstance(value, str) or len(value) != dimension:
            raise ValueError(f"{label} must have {dimension} bits")
        return from_bits(value)

    if mode == "U":
        u_strings, v_strings = specification["U"], specification.get("V")
        if not isinstance(u_strings, list) or not isinstance(v_strings, list):
            raise ValueError("U and V must be lists of basis bitstrings")
        native_basis = u_strings + v_strings
        n = len(native_basis)
        if n < 1 or any(not isinstance(s, str) or len(s) != n for s in native_basis):
            raise ValueError("Complementary bases must have n total vectors, each of n bits")
        matrix, source_h, source_hinv = derive_projection(tuple(map(from_bits, u_strings)),
                                                         tuple(map(from_bits, v_strings)), n)
        constant = 0
        source = {"kind": "complementary-subspace projection", "U": u_strings, "V": v_strings,
                  "decode_H_rows": [bits(row, n) for row in source_h],
                  "encode_H_inverse_rows": [bits(row, n) for row in source_hinv]}
    elif mode == "A":
        a = parse_rows(specification["A"], "A")
        n = len(a)
        b = parse_rows(specification["B"], "B", n) if "B" in specification else identity(n)
        c = parse_vector(specification.get("c", "0" * n), n, "c")
        matrix, constant = derive_implicit(a, b, c)
        source = {"kind": "unique solution of Ay=Bx+c", "A": [bits(row, n) for row in a],
                  "B": [bits(row, n) for row in b], "c": bits(c, n)}
    else:
        matrix = parse_rows(specification["M"], "M")
        n = len(matrix)
        constant = parse_vector(specification.get("b", "0" * n), n, "b")
        source = {"kind": "explicit affine native law"}

    def parse_edges(value: object, label: str) -> tuple[tuple[int, int], ...]:
        if not isinstance(value, list):
            raise ValueError(f"{label} must be a list of vertex pairs")
        result = []
        for edge in value:
            if not isinstance(edge, list) or len(edge) != 2 or any(type(v) is not int for v in edge):
                raise ValueError(f"{label} requires integer vertex pairs")
            u, v = sorted(edge)
            if u < 0 or u >= v or v >= n:
                raise ValueError(f"Invalid {label} edge")
            result.append((u, v))
        if len(set(result)) != len(result):
            raise ValueError(f"Duplicate {label} edge")
        return tuple(sorted(result))

    contacts = parse_edges(specification["contacts"], "contacts") if "contacts" in specification else None
    costs: dict[tuple[int, int], int] = {}
    for record in specification.get("edge_costs", []):
        if (not isinstance(record, list) or len(record) != 3 or
                any(type(value) is not int for value in record) or record[2] <= 0):
            raise ValueError("edge_costs requires [u,v,positive_integer_cost] triples")
        edge = parse_edges([record[:2]], "edge_costs")[0]
        if edge in costs:
            raise ValueError("Duplicate edge cost")
        costs[edge] = record[2]
    if "tree" in specification:
        tree = parse_edges(specification["tree"], "tree")
        forest_adjacency(n, tree)
        if contacts is not None and not set(tree) <= set(contacts):
            raise ValueError("The supplied tree uses an unavailable contact")
        if contacts is not None and not set(costs) <= set(contacts):
            raise ValueError("An edge cost refers to an unavailable contact")
        plan, selection = choose_access_tree(matrix, constant, tree,
                                              {edge: cost for edge, cost in costs.items() if edge in tree})
        if plan is not None:
            plan = derive_protocol(matrix, constant, tree, specification.get("root"), allow_forest=True)
            selection = {"method": "supplied access tree or forest", "optimal_among_allowed_trees": None,
                         "fixed_forest_optimality": "Every directed edge attains its exact cut-rank minimum",
                         "selected_transmitted_bits": plan.transmitted_bits,
                         "selected_weighted_cost": sum(len(m.basis) * costs.get(tuple(sorted((m.source, m.target))), 1)
                                                       for m in plan.messages)}
    else:
        plan, selection = choose_access_tree(matrix, constant, contacts, costs)
        if plan is not None and "root" in specification:
            plan = derive_protocol(matrix, constant, plan.edges, specification["root"], allow_forest=True)
    if plan is None:
        return {"status": "impossible_with_existing_code_and_contacts",
                "convention": "bitstring position i is native coordinate x_i; vertex indices start at zero",
                "source": source, "selection": selection, "recoding": recoding_info(matrix, constant)}
    report = {"convention": "bitstring position i is native coordinate x_i; vertex indices start at zero",
              "source": source, "selection": selection, "plan": plan.describe(),
              "recoding": recoding_info(matrix, constant)}
    if "input" in specification:
        x = parse_vector(specification["input"], n, "input")
        y, transcript = plan.run(x, trace=True)
        if mode == "A":
            require(mat_vec(a, y) == mat_vec(b, x) ^ c, "Output violates the supplied native equation")
        elif mode == "U":
            rank = len(specification["U"])
            require(mat_vec(source_hinv, y) >> rank == 0, "Output is not in the native U subspace")
            require(mat_vec(source_hinv, x ^ y) & ((1 << rank) - 1) == 0, "Native residual is not in V")
        report.update({"input": bits(x, n), "output": bits(y, n), "message_trace": transcript})
    return report
