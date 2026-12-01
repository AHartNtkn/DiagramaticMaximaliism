"""Exact metric, transport and phase calculations for Q84.

Only integer and Fraction arithmetic is used in this module.  Display coordinates
belong to explorer.js and never enter this admission/synthesis calculation.
"""
from collections import defaultdict, deque
from fractions import Fraction
from functools import lru_cache
import hashlib
import json
import math
import re


F = Fraction
IDENTIFIER = re.compile(r'[A-Za-z0-9_.-]+\Z')
RATIONAL = re.compile(r'-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def keys(record, names):
    require(type(record) is dict and set(record) == set(names.split()),
            'record fields must be exactly: ' + names)


def sequence(value, name):
    require(type(value) is list, name + ' must be a list')
    return value


def identifier(value):
    require(type(value) is str and IDENTIFIER.fullmatch(value) is not None, 'invalid identifier')
    return value


def rational(value):
    require(type(value) is str and RATIONAL.fullmatch(value) is not None, 'expected canonical rational string')
    answer = F(value)
    require(str(answer) == value, 'noncanonical rational')
    return answer


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canon(value).encode('utf-8')).hexdigest()


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def loads(text):
    return json.loads(text, object_pairs_hook=_unique_pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('invalid JSON constant ' + x)))


def _trim(poly):
    p = list(poly)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p or [F(0)]


def _padd(a, b):
    return _trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
                  for i in range(max(len(a), len(b)))])


def _pmul(a, b):
    p = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    p[i+j] += x*y
    return _trim(p)


def _pdiv(a, b):
    a, b = _trim(a), _trim(b)
    require(b != [0], 'polynomial division by zero')
    q = [F(0)] * max(1, len(a)-len(b)+1)
    while a != [0] and len(a) >= len(b):
        k, coefficient = len(a)-len(b), F(a[-1], b[-1])
        q[k] += coefficient
        for i, value in enumerate(b):
            a[i+k] -= coefficient*value
        a = _trim(a)
    return _trim(q), a


@lru_cache(maxsize=None)
def cyclotomic_polynomial(n):
    require(type(n) is int and n > 0, 'invalid cyclotomic order')
    p = [F(-1)] + [F(0)] * (n-1) + [F(1)]
    for d in range(1, n):
        if n % d == 0:
            p, remainder = _pdiv(p, cyclotomic_polynomial(d))
            require(remainder == [0], 'cyclotomic division failed')
    return tuple(p)


class Cyclotomic:
    """Q[z]/Phi_n, with the embedding z=exp(2*pi*i/n)."""
    def __init__(self, n):
        self.n = n
        self.modulus = cyclotomic_polynomial(n)
        self.degree = len(self.modulus)-1
        self.one = self.reduce([F(1)])
        self._powers = {}
        self._inverse = {}

    def reduce(self, a):
        _, r = _pdiv(a, self.modulus)
        return tuple(r + [F(0)] * (self.degree-len(r)))

    def mul(self, a, b):
        return self.reduce(_pmul(a, b))

    def inverse(self, a):
        a = tuple(a)
        require(any(a), 'zero algebraic divisor')
        if a not in self._inverse:
            r0, r1 = list(self.modulus), _trim(a)
            s0, s1 = [F(0)], [F(1)]
            while r1 != [0]:
                q, r2 = _pdiv(r0, r1)
                r0, r1 = r1, r2
                s0, s1 = s1, _padd(s0, [-x for x in _pmul(q, s1)])
            require(len(r0) == 1 and r0[0] != 0, 'invalid field inverse')
            self._inverse[a] = self.reduce([x/r0[0] for x in s0])
        return self._inverse[a]

    def power_of_root(self, k):
        k %= self.n
        if k not in self._powers:
            self._powers[k] = self.reduce([F(0)]*k + [F(1)])
        return self._powers[k]

    def sine_factor(self, r):
        exponent = self.n*r/2
        require(exponent.denominator == 1 and self.n % 4 == 0, 'angle field order mismatch')
        a, b = self.power_of_root(int(exponent)), self.power_of_root(-int(exponent))
        return self.mul(tuple(x-y for x, y in zip(a, b)), self.power_of_root(-self.n//4))


def _connected(adjacency, nodes):
    nodes = set(nodes)
    if not nodes:
        return False
    reached = {next(iter(nodes))}
    todo = list(reached)
    while todo:
        for neighbor in adjacency.get(todo.pop(), ()):
            if neighbor not in reached:
                reached.add(neighbor)
                todo.append(neighbor)
    return reached == nodes


def _edge(a, b):
    return tuple(sorted((a, b)))


def _surface(cycles, vertices=None):
    """Check a finite oriented regular polygon surface, including vertex links."""
    require(len(cycles) > 0, 'empty surface')
    edge_data = defaultdict(list)
    link_data = defaultdict(lambda: defaultdict(list))
    used = set()
    seen_faces = set()
    for f, cycle in enumerate(cycles):
        require(len(cycle) >= 3 and len(set(cycle)) == len(cycle), 'face repeats a vertex')
        require(frozenset(cycle) not in seen_faces, 'duplicate undirected face')
        seen_faces.add(frozenset(cycle))
        used.update(cycle)
        for i, a in enumerate(cycle):
            b, previous = cycle[(i+1) % len(cycle)], cycle[(i-1) % len(cycle)]
            edge_data[_edge(a, b)].append((f, i, a, b))
            link_data[a][previous].append(b)
            link_data[a][b].append(previous)
    if vertices is not None:
        require(used == set(vertices), 'unused or undeclared vertex')
    boundary_edges, boundary_vertices = [], set()
    face_adjacency = {f: set() for f in range(len(cycles))}
    for edge, incidences in edge_data.items():
        require(len(incidences) in (1, 2), 'edge is not manifold')
        if len(incidences) == 1:
            boundary_edges.append(edge)
            boundary_vertices.update(edge)
        else:
            f, i, a, b = incidences[0]
            g, j, c, d = incidences[1]
            require(a == d and b == c, 'paired edge orientation mismatch')
            face_adjacency[f].add(g)
            face_adjacency[g].add(f)
    require(_connected(face_adjacency, face_adjacency), 'surface face adjacency is disconnected')
    for v, link in link_data.items():
        require(_connected(link, link), 'vertex link is disconnected')
        degrees = [len(neighbors) for neighbors in link.values()]
        if v in boundary_vertices:
            require(degrees.count(1) == 2 and all(d in (1, 2) for d in degrees), 'boundary vertex link is not a path')
            require(sum(v in e for e in boundary_edges) == 2, 'invalid surface boundary')
        else:
            require(all(d == 2 for d in degrees), 'interior vertex link is not a cycle')
    boundary_graph = defaultdict(set)
    for a, b in boundary_edges:
        boundary_graph[a].add(b)
        boundary_graph[b].add(a)
    count = 0
    unseen = set(boundary_graph)
    while unseen:
        count += 1
        todo = [unseen.pop()]
        while todo:
            for v in boundary_graph[todo.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    todo.append(v)
    return {'edges': dict(edge_data), 'vertices': used, 'boundary_edges': boundary_edges,
            'boundary_vertices': boundary_vertices, 'boundary_cycles': count,
            'chi': len(used)-len(edge_data)+len(cycles)}


def _rank(rows):
    basis = {}
    for row in rows:
        row = [F(x) for x in row]
        for pivot in sorted(basis):
            a = row[pivot]
            if a:
                row = [x-a*y for x, y in zip(row, basis[pivot])]
        pivot = next((i for i, x in enumerate(row) if x), None)
        if pivot is not None:
            divisor = row[pivot]
            basis[pivot] = [x/divisor for x in row]
    return len(basis)


class Mesh:
    def __init__(self, source):
        keys(source, 'id title vertices faces loops')
        self.source = source
        identifier(source['id'])
        require(type(source['title']) is str, 'mesh title must be text')
        self.vertices = sequence(source['vertices'], 'vertices')
        for v in self.vertices:
            identifier(v)
        require(len(set(self.vertices)) == len(self.vertices) and self.vertices, 'duplicate or empty vertices')
        self.faces = sequence(source['faces'], 'faces')
        self.names, self.angles, self.cycles = [], [], []
        self.sums = {v: F(0) for v in self.vertices}
        self.order = 4
        self.directions = []
        for f in self.faces:
            keys(f, 'id vertices angles')
            self.names.append(identifier(f['id']))
            vertices = sequence(f['vertices'], 'face vertices')
            require(len(vertices) in (3, 4), 'only triangles and squares are supported')
            for v in vertices:
                identifier(v)
                require(v in self.sums, 'undeclared vertex')
            angles = [rational(x) for x in sequence(f['angles'], 'angles')]
            require(len(angles) == len(vertices), 'wrong corner angle count')
            require(all(0 < x < 1 for x in angles), 'face angles must be strictly between zero and pi')
            require(sum(angles) == len(vertices)-2, 'wrong Euclidean face angle sum')
            if len(vertices) == 4:
                require(angles == [F(1, 2)]*4, 'quadrilateral must be a square')
            directions = [F(0)]
            for r in angles[1:]:
                directions.append(directions[-1]+1-r)
            self.directions.append(directions)
            for v, r in zip(vertices, angles):
                self.sums[v] += r
                self.order = math.lcm(self.order, 2*r.denominator)
            self.angles.append(angles)
            self.cycles.append(vertices)
        require(len(set(self.names)) == len(self.names), 'duplicate face IDs')
        self.by_name = {name: i for i, name in enumerate(self.names)}
        self.top = _surface(self.cycles, self.vertices)
        self.edges = self.top['edges']
        self.boundary = self.top['boundary_vertices']
        self.defects = {v: (1 if v in self.boundary else 2)-s for v, s in self.sums.items()}
        self.paired = sorted(e for e, inc in self.edges.items() if len(inc) == 2)
        self.paired_index = {e: i for i, e in enumerate(self.paired)}
        self.boundary_rows = []
        for v in self.vertices:
            if v not in self.boundary:
                row = []
                for e in self.paired:
                    _, _, a, b = self.edges[e][0]
                    row.append(int(v == b)-int(v == a))
                self.boundary_rows.append(row)
        self.boundary_rank = _rank(self.boundary_rows)
        self._metric()

    def _metric(self):
        field = Cyclotomic(self.order)
        sides = []
        for angles in self.angles:
            sides.append([field.sine_factor(angles[(i+2) % 3]) for i in range(3)]
                         if len(angles) == 3 else [field.one]*4)
        neighbors = defaultdict(list)
        for inc in self.edges.values():
            if len(inc) == 2:
                (f, i, _, _), (g, j, _, _) = inc
                neighbors[f].append((i, g, j))
                neighbors[g].append((j, f, i))
        scales = {0: field.one}
        todo = deque([0])
        while todo:
            f = todo.popleft()
            for i, g, j in neighbors[f]:
                desired = field.mul(field.mul(scales[f], sides[f][i]), field.inverse(sides[g][j]))
                if g in scales:
                    require(scales[g] == desired, 'inconsistent Euclidean edge metric')
                else:
                    scales[g] = desired
                    todo.append(g)
        require(len(scales) == len(self.faces), 'metric has disconnected face scales')

    def disk_faces(self, selected):
        sequence(selected, 'dual disk vertices')
        for v in selected:
            identifier(v)
        require(len(set(selected)) == len(selected) and selected,
                'dual disk vertex selection is empty or repeated')
        S = set(selected)
        require(S < set(self.vertices) and not S.intersection(self.boundary), 'dual disk must use proper interior vertex selection')
        cells = []
        for f, cycle in enumerate(self.cycles):
            center = ('f', self.names[f])
            for i, v in enumerate(cycle):
                if v in S:
                    here = ('v', v)
                    e1 = ('e',) + _edge(v, cycle[(i+1) % len(cycle)])
                    e0 = ('e',) + _edge(cycle[(i-1) % len(cycle)], v)
                    cells.extend([(here, e1, center), (here, center, e0)])
        region = _surface(cells)
        require(region['chi'] == 1 and region['boundary_cycles'] == 1, 'dual cells do not form a disk')
        outgoing, outgoing_edges = {}, {}
        for f, cycle in enumerate(self.cycles):
            cuts = [(i, a, cycle[(i+1) % len(cycle)]) for i, a in enumerate(cycle)
                    if (a in S) != (cycle[(i+1) % len(cycle)] in S)]
            if cuts:
                require(len(cuts) == 2, 'dual boundary repeats a face center')
                choices = [(i, a, b) for i, a, b in cuts if b in S]
                require(len(choices) == 1, 'ambiguous oriented dual boundary')
                i, a, b = choices[0]
                inc = self.edges[_edge(a, b)]
                require(len(inc) == 2, 'dual disk touches original boundary')
                g = next(x[0] for x in inc if x[0] != f)
                outgoing[f] = g
                outgoing_edges[f] = (a, b)
        require(outgoing, 'dual disk has no boundary strip')
        start = min(outgoing, key=lambda f: self.names[f])
        path = [start]
        current = start
        while True:
            require(current in outgoing, 'broken dual boundary')
            current = outgoing[current]
            path.append(current)
            if current == start:
                break
            require(current not in path[:-1], 'dual boundary has multiple cycles')
        require(set(path[:-1]) == set(outgoing), 'dual boundary not one simple face strip')
        return [self.names[f] for f in path], [outgoing_edges[f] for f in path[:-1]]

    def loop(self, source):
        require(type(source) is dict, 'loop must be a record')
        kind = source.get('kind')
        if kind == 'dual_boundary':
            keys(source, 'id kind vertices')
            selected = source['vertices']
            faces, disk_edges = self.disk_faces(selected)
            curvature = sum(self.defects[v] for v in selected)
        elif kind == 'strip':
            keys(source, 'id kind faces')
            selected, curvature = [], None
            faces = sequence(source['faces'], 'strip faces')
            disk_edges = None
        else:
            raise ValueError('unknown loop kind')
        identifier(source['id'])
        require(len(faces) >= 3 and faces[0] == faces[-1], 'strip must close')
        require(all(type(name) is str and name in self.by_name for name in faces), 'unknown loop face')
        crossings, prefix = [], [F(0)]
        chain = [0]*len(self.paired)
        for step_index, (left, right) in enumerate(zip(faces, faces[1:])):
            f, g = self.by_name[left], self.by_name[right]
            matches = [(e, inc) for e, inc in self.edges.items()
                       if len(inc) == 2 and {x[0] for x in inc} == {f, g} and f != g]
            if disk_edges is not None:
                matches = [(e, inc) for e, inc in matches if e == _edge(*disk_edges[step_index])]
            require(len(matches) == 1, 'consecutive faces must share exactly one edge')
            e, inc = matches[0]
            _, i, a, b = next(x for x in inc if x[0] == f)
            _, j, _, _ = next(x for x in inc if x[0] == g)
            turn = (self.directions[g][j]+1-self.directions[f][i]+1) % 2-1
            prefix.append((prefix[-1]+turn) % 2)
            crossings.append({'from': left, 'to': right, 'edge': [a, b], 'turn': str(turn)})
            chain[self.paired_index[e]] += 1 if inc[0][0] == f else -1
        homology = _rank(self.boundary_rows + [chain]) != self.boundary_rank
        if curvature is not None:
            require(prefix[-1] == curvature % 2, 'disk transport/curvature disagreement')
            require(not homology, 'disk boundary cannot have nonzero homology')
        return {'id': source['id'], 'kind': kind, 'faces': faces, 'crossings': crossings,
                'prefix_turns': [str(x) for x in prefix], 'holonomy': str(prefix[-1]),
                'enclosed_vertices': selected, 'curvature_sum': None if curvature is None else str(curvature),
                'disk': kind == 'dual_boundary', 'nonzero_homology': homology}

    def result(self):
        loops = sequence(self.source['loops'], 'loops')
        for loop in loops:
            require(type(loop) is dict and 'id' in loop, 'loop record must have an identifier')
            identifier(loop['id'])
        require(len({loop['id'] for loop in loops}) == len(loops), 'duplicate loop IDs')
        vertices = []
        for v in self.vertices:
            b, d = v in self.boundary, self.defects[v]
            vertices.append({'id': v, 'angle_sum': str(self.sums[v]), 'defect': str(d),
                             'boundary': b, 'flat': d == 0,
                             'slit': None if b else str(max(d, 0)),
                             'overlap': None if b else str(max(-d, 0))})
        total, target = sum(self.defects.values()), 2*self.top['chi']
        require(total == target, 'Gauss-Bonnet identity failed')
        return {'id': self.source['id'], 'counts': {'V': len(self.vertices), 'E': len(self.edges),
                'F': len(self.faces), 'boundary_edges': len(self.top['boundary_edges']), 'boundary_vertices': len(self.boundary)},
                'chi': self.top['chi'], 'closed': not self.boundary,
                'metric': {'compatible': True, 'cyclotomic_order': self.order}, 'vertices': vertices,
                'gauss_bonnet': {'sum': str(total), 'target': str(target)},
                'loops': [self.loop(loop) for loop in loops]}


def analyze_mesh(source):
    return Mesh(source).result()


def identity(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def matmul(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def matvec(a, x):
    return [sum(v*w for v, w in zip(row, x)) for row in a]


def transpose(a):
    return [list(row) for row in zip(*a)]


def determinant(a):
    work, result = [list(row) for row in a], F(1)
    for col in range(len(work)):
        pivot = next((r for r in range(col, len(work)) if work[r][col]), None)
        if pivot is None:
            return F(0)
        if pivot != col:
            work[col], work[pivot] = work[pivot], work[col]
            result = -result
        value = work[col][col]
        result *= value
        for r in range(col+1, len(work)):
            scale = work[r][col]/value
            for j in range(col+1, len(work)):
                work[r][j] -= scale*work[col][j]
    return result


def symplectic_form(n):
    j = [[F(0) for _ in range(n)] for _ in range(n)]
    for i in range(0, n, 2):
        j[i][i+1], j[i+1][i] = F(1), F(-1)
    return j


def pullback(a):
    return matmul(matmul(transpose(a), symplectic_form(len(a))), a)


def _serialize_matrix(a):
    return [[str(x) for x in row] for row in a]


def polygon_area(poly):
    return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(poly, poly[1:]+poly[:1]))/2


def _orientation(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def _on_segment(a, b, c):
    return _orientation(a, b, c) == 0 and all(min(a[i], b[i]) <= c[i] <= max(a[i], b[i]) for i in range(2))


def _intersect(a, b, c, d):
    o1, o2, o3, o4 = _orientation(a, b, c), _orientation(a, b, d), _orientation(c, d, a), _orientation(c, d, b)
    if o1*o2 < 0 and o3*o4 < 0:
        return True
    return (o1 == 0 and _on_segment(a, b, c) or o2 == 0 and _on_segment(a, b, d)
            or o3 == 0 and _on_segment(c, d, a) or o4 == 0 and _on_segment(c, d, b))


def parse_polygon(raw):
    points = []
    for point in sequence(raw, 'polygon'):
        require(type(point) is list and len(point) == 2, 'polygon point must have two coordinates')
        points.append([rational(x) for x in point])
    require(len(points) >= 3 and len({tuple(x) for x in points}) == len(points), 'polygon repeats a vertex')
    require(polygon_area(points) > 0, 'polygon must have positive signed area')
    n = len(points)
    for i in range(n):
        a, b, c = points[(i-1) % n], points[i], points[(i+1) % n]
        if _orientation(a, b, c) == 0:
            require(sum((b[k]-a[k])*(c[k]-b[k]) for k in range(2)) > 0, 'adjacent polygon edges overlap')
        for j in range(i+1, n):
            if j == i+1 or (i == 0 and j == n-1):
                continue
            require(not _intersect(points[i], points[(i+1) % n], points[j], points[(j+1) % n]),
                    'polygon is not simple')
    return points


def _vector(raw, n):
    require(type(raw) is list and len(raw) == n, 'wrong vector dimension')
    return [rational(x) for x in raw]


def _matrix(raw, n):
    require(type(raw) is list and len(raw) == n, 'wrong matrix dimension')
    return [_vector(row, n) for row in raw]


def _shear_value(step, x):
    knots = step['knots']
    if x <= knots[0][0]:
        return knots[0][1] + step['left']*(x-knots[0][0])
    for (a, b), (c, d) in zip(knots, knots[1:]):
        if x <= c:
            return b + (d-b)*(x-a)/(c-a)
    return knots[-1][1] + step['right']*(x-knots[-1][0])


def _apply_polygon(poly, step):
    if step['kind'] == 'affine':
        return [[a+b for a, b in zip(matvec(step['matrix'], p), step['translation'])] for p in poly]
    fixed = 1 if step['kind'] == 'shear_q' else 0
    result = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        parameters = {F(0)}
        if a[fixed] != b[fixed]:
            for x, _ in step['knots']:
                t = (x-a[fixed])/(b[fixed]-a[fixed])
                if 0 < t < 1:
                    parameters.add(t)
        for t in sorted(parameters):
            p = [x+t*(y-x) for x, y in zip(a, b)]
            p[1-fixed] += _shear_value(step, p[fixed])
            result.append(p)
    return result


def analyze_map(source):
    keys(source, 'id title dimension steps iterations polygon target pairs')
    identifier(source['id'])
    require(type(source['title']) is str, 'map title must be text')
    n, iterations = source['dimension'], source['iterations']
    require(type(n) is int and n in (2, 4), 'dimension must be 2 or 4')
    require(type(iterations) is int and 0 <= iterations <= 40, 'invalid iteration count')
    steps_raw = sequence(source['steps'], 'steps')
    require(steps_raw, 'map word must be nonempty')
    J, total, translation = symplectic_form(n), identity(n), [F(0)]*n
    step_results, steps, det, all_affine = [], [], F(1), True
    for step in steps_raw:
        require(type(step) is dict, 'step must be a record')
        kind = step.get('kind')
        if kind == 'affine':
            keys(step, 'kind matrix translation')
            a, b = _matrix(step['matrix'], n), _vector(step['translation'], n)
            d, p = determinant(a), pullback(a)
            require(d != 0, 'affine step must be invertible')
            det *= d
            steps.append({'kind': kind, 'matrix': a, 'translation': b})
            step_results.append({'kind': kind, 'determinant': str(d), 'symplectic': p == J,
                                 'pullback': _serialize_matrix(p)})
            total = matmul(a, total)
            translation = [x+y for x, y in zip(matvec(a, translation), b)]
        elif kind in ('shear_q', 'shear_p'):
            require(n == 2, 'nonlinear PL shear requires dimension 2')
            keys(step, 'kind knots left_slope right_slope')
            raw = sequence(step['knots'], 'knots')
            knots = [_vector(p, 2) for p in raw]
            require(knots and all(a[0] < b[0] for a, b in zip(knots, knots[1:])), 'shear knots must be strictly ordered')
            left, right = rational(step['left_slope']), rational(step['right_slope'])
            slopes = [left] + [(b[1]-a[1])/(b[0]-a[0]) for a, b in zip(knots, knots[1:])] + [right]
            steps.append({'kind': kind, 'knots': knots, 'left': left, 'right': right})
            step_results.append({'kind': kind, 'determinant': '1', 'symplectic': True,
                                 'slopes': [str(x) for x in slopes]})
            all_affine = False
        else:
            raise ValueError('unknown map step kind')
    if all_affine:
        pb = pullback(total)
        symplectic = pb == J
    else:
        pb = None
        symplectic = det == 1
    polygons, areas, pairings, packing = [], [], [], None
    if n == 2:
        require(source['pairs'] == [] and type(source['pairs']) is list, '2D map cannot specify vector pairs')
        poly = parse_polygon(source['polygon'])
        initial = polygon_area(poly)
        for k in range(iterations+1):
            polygons.append([[str(x) for x in p] for p in poly])
            area = polygon_area(poly)
            require(area == initial*det**k, 'polygon image area/derivative mismatch')
            areas.append(str(area))
            if k < iterations:
                for step in steps:
                    poly = _apply_polygon(poly, step)
        if source['target'] is not None:
            target_area = polygon_area(parse_polygon(source['target']))
            packing = {'source_area': str(initial), 'target_area': str(target_area),
                       'symplectic_embedding_obstructed': initial > target_area}
    else:
        require(source['polygon'] is None and source['target'] is None, '4D map has no polygon fields')
        pairs = sequence(source['pairs'], 'pairs')
        require(pairs, '4D map must specify vector pair witnesses')
        for pair in pairs:
            keys(pair, 'u v')
            u, v = _vector(pair['u'], n), _vector(pair['v'], n)
            mu, mv = matvec(total, u), matvec(total, v)
            before = sum(x*y for x, y in zip(u, matvec(J, v)))
            after = sum(x*y for x, y in zip(mu, matvec(J, mv)))
            pairings.append({'u': pair['u'], 'v': pair['v'], 'before': str(before), 'after': str(after)})
    return {'id': source['id'], 'dimension': n, 'steps': step_results,
            'matrix': _serialize_matrix(total) if all_affine else None,
            'translation': [str(x) for x in translation] if all_affine else None,
            'determinant': str(det), 'pullback': _serialize_matrix(pb) if pb is not None else None,
            'symplectic': symplectic, 'volume_preserving': det == 1,
            'polygons': polygons, 'areas': areas, 'packing': packing, 'pairings': pairings}


def evaluate(source):
    keys(source, 'schema meshes maps')
    require(source['schema'] == 'q84-input-v1', 'unknown input schema')
    meshes, maps = sequence(source['meshes'], 'meshes'), sequence(source['maps'], 'maps')
    require(meshes or maps, 'input must specify at least one mesh or map')
    for items in (meshes, maps):
        require(all(type(x) is dict and 'id' in x for x in items), 'named record missing ID')
        require(len({identifier(x['id']) for x in items}) == len(items), 'duplicate system IDs')
    return {'schema': 'q84-certificate-v1', 'source': source, 'input_sha256': digest(source),
            'meshes': [analyze_mesh(m) for m in meshes], 'maps': [analyze_map(m) for m in maps]}
