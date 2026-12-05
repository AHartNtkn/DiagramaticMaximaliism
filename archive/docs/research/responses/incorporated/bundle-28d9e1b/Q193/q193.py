#!/usr/bin/env python3
"""Q193: exact native data, uniform figures, pixel reading, and checks.

Run: python q193.py --output generated
Requires Python >=3.10 and Pillow for the PNG renderer.  The mathematical
algorithms use only the standard library.  No network requests are made.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import itertools
import json
import math
from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


INK = '#243247'
MUTED = '#566478'
GRID = '#e4e9ef'
ARROW = '#8996a7'
END = '#7c3aed'
REFERENCE = '#087e8b'
BG = '#ffffff'
FONT_FILE = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SCALE = 8
CELL_W = 112
CELL_H = 67
LEFT = 82
TOP = 238


def round_seventh(a: int) -> int:
    """Nearest integer to a/7; denominator 7 rules out ties."""
    return (a + 3) // 7


def pow2(k: int) -> Fraction:
    return Fraction(1 << k, 1) if k >= 0 else Fraction(1, 1 << -k)


def log2_exact(r: Fraction) -> int:
    a, b = r.numerator, r.denominator
    if a <= 0 or a & (a - 1) or b & (b - 1):
        raise ValueError('Report is not an integral power of two')
    return a.bit_length() - b.bit_length()


def fstr(r: Fraction) -> str:
    return str(r.numerator) if r.denominator == 1 else f'{r.numerator}/{r.denominator}'


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    r: Fraction


def native_source(n: int = 12) -> tuple[list[str], list[int], list[Edge]]:
    """Source-only rule. No layout, forest, witness, or rejection sampling."""
    if not 1 <= n <= 26:
        raise ValueError('The named example permits 1 through 26 quantities')
    names = [chr(65 + i) for i in range(n)]
    scores = [(17 * i) % 41 for i in range(n)]
    edges = [Edge(i, j, pow2(round_seventh(scores[j] - scores[i])))
             for i in range(n) for j in range(i + 1, n)]
    return names, scores, edges


def adjacency(n: int, edges: list[Edge]):
    adj = [[] for _ in range(n)]
    for eid, e in enumerate(edges):
        if not 0 <= e.u < n or not 0 <= e.v < n or e.r <= 0:
            raise ValueError('Invalid positive-rational report')
        adj[e.u].append((e.v, eid, 1, e.r))
        adj[e.v].append((e.u, eid, -1, 1 / e.r))
    return [sorted(xs, key=lambda z: (z[0], z[1], z[2])) for xs in adj]


def forest(n: int, edges: list[Edge], root_order=None):
    """Topology/ID-only BFS; values never decide which edges enter the tree."""
    adj = adjacency(n, edges)
    roots = list(range(n)) if root_order is None else list(root_order)
    if sorted(roots) != list(range(n)):
        raise ValueError('root_order must be a permutation')
    weights: list[Fraction | None] = [None] * n
    parent = [None] * n
    tree = set()
    components = 0
    for root in roots:
        if weights[root] is not None:
            continue
        components += 1
        weights[root] = Fraction(1)
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, eid, direction, ratio in adj[u]:
                if weights[v] is None:
                    weights[v] = weights[u] * ratio
                    parent[v] = (u, eid, direction)
                    tree.add(eid)
                    queue.append(v)
    return weights, parent, tree, components


def tree_route(start: int, finish: int, n: int, edges: list[Edge], tree: set[int]):
    adj = [[] for _ in range(n)]
    for eid in tree:
        e = edges[eid]
        adj[e.u].append((e.v, eid, 1))
        adj[e.v].append((e.u, eid, -1))
    predecessor = {start: None}
    queue = deque([start])
    while queue and finish not in predecessor:
        u = queue.popleft()
        for v, eid, direction in adj[u]:
            if v not in predecessor:
                predecessor[v] = (u, eid, direction)
                queue.append(v)
    if finish not in predecessor:
        raise ValueError('No tree path')
    result = []
    v = finish
    while v != start:
        u, eid, direction = predecessor[v]
        result.append((eid, direction))
        v = u
    return list(reversed(result))


def cycle_product(path, edges):
    value = Fraction(1)
    for eid, direction in path:
        value *= edges[eid].r ** direction
    return value


def solve(n: int, edges: list[Edge], root_order=None):
    weights, parent, tree, components = forest(n, edges, root_order)
    failures = []
    for eid, e in enumerate(edges):
        if weights[e.u] * e.r != weights[e.v]:
            route = [(eid, 1)] + tree_route(e.v, e.u, n, edges, tree)
            product = cycle_product(route, edges)
            assert product != 1
            failures.append({'edge_id': eid, 'cycle': route,
                             'product': fstr(product)})
    return {'weights': weights, 'parent': parent, 'tree': tree,
            'components': components, 'failures': failures}


def full_reports(n, edges):
    table = [[Fraction(1) for _ in range(n)] for _ in range(n)]
    seen = set()
    for e in edges:
        if not 0 <= e.u < n or not 0 <= e.v < n or e.u == e.v or e.r <= 0:
            raise ValueError('This atlas requires valid positive reports on distinct names')
        pair = (min(e.u, e.v), max(e.u, e.v))
        if pair in seen:
            raise ValueError('This atlas requires one report per unordered pair')
        seen.add(pair)
        table[e.u][e.v] = e.r
        table[e.v][e.u] = 1 / e.r
    if len(seen) != n * (n - 1) // 2:
        raise ValueError('This atlas requires the complete simple graph')
    return table


def rgb(color):
    return tuple(int(color[i:i+2], 16) for i in (1, 3, 5))


class Canvas:
    """Parallel SVG and integer-raster drawing, with no ratio semantics."""
    def __init__(self, width, height, title):
        self.width, self.height = width, height
        self.im = Image.new('RGB', (width, height), BG)
        self.d = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
                    f'<title>{html.escape(title)}</title>',
                    f'<rect width="{width}" height="{height}" fill="white"/>']
        self.fonts = {}

    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = ImageFont.truetype(FONT_FILE, size)
        return self.fonts[size]

    def rect(self, x0, y0, x1, y1, fill, outline=None):
        self.d.rectangle((round(x0), round(y0), round(x1), round(y1)),
                         fill=fill, outline=outline)
        stroke = f' stroke="{outline}"' if outline else ''
        self.svg.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{fill}"{stroke}/>')

    def line(self, points, fill=INK, width=1):
        points = [(round(x), round(y)) for x, y in points]
        self.d.line(points, fill=fill, width=width)
        pts = ' '.join(f'{x},{y}' for x, y in points)
        self.svg.append(f'<polyline points="{pts}" fill="none" stroke="{fill}" stroke-width="{width}"/>')

    def circle(self, x, y, radius, fill, outline=None):
        self.d.ellipse((round(x-radius), round(y-radius), round(x+radius), round(y+radius)), fill=fill, outline=outline)
        stroke = f' stroke="{outline}"' if outline else ''
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{fill}"{stroke}/>')

    def poly(self, points, fill):
        points = [(round(x), round(y)) for x, y in points]
        self.d.polygon(points, fill=fill)
        pts = ' '.join(f'{x},{y}' for x, y in points)
        self.svg.append(f'<polygon points="{pts}" fill="{fill}"/>')

    def text(self, x, y, value, size=14, fill=INK, anchor='start'):
        value = str(value)
        f = self.font(size)
        xdraw = x
        if anchor == 'middle':
            xdraw -= self.d.textlength(value, font=f) / 2
        elif anchor == 'end':
            xdraw -= self.d.textlength(value, font=f)
        self.d.text((round(xdraw), round(y)), value, font=f, fill=fill)
        self.svg.append(f'<text x="{x}" y="{y+size}" text-anchor="{anchor}" font-family="DejaVu Sans,Arial,sans-serif" font-size="{size}" fill="{fill}">{html.escape(value)}</text>')

    def group(self, attrs=''):
        self.svg.append(f'<g {attrs}>')

    def endgroup(self):
        self.svg.append('</g>')

    def save(self, stem):
        self.im.save(stem.with_suffix('.png'))
        text = '\n'.join(self.svg + ['</svg>'])
        stem.with_suffix('.svg').write_text(text)
        return text


def draw_arrow(canvas, tail, head, y):
    """Every report has the same glyph; only signed length varies."""
    canvas.line([(tail, y), (head, y)], ARROW, 2)
    if head != tail:
        d = 1 if head > tail else -1
        canvas.poly([(head, y), (head-5*d, y-3), (head-5*d, y+3)], ARROW)
    canvas.circle(tail, y, 2, BG, ARROW)
    canvas.circle(head, y, 3, END)


def id_translation(i, j):
    """Source-independent offsets; no report values enter this function."""
    return SCALE if (13*i+7*j) % 3 else -SCALE


def atlas(names, edges, order, output, shifted=False, order_name='Native ID order'):
    n = len(names)
    table = full_reports(n, edges)
    weights, _, _, _ = forest(n, edges)
    q = [log2_exact(w) for w in weights]
    k = [[log2_exact(r) for r in row] for row in table]
    width, height = LEFT+n*CELL_W+34, TOP+n*CELL_H+102
    title = 'Ratio reports: translated arrows' if shifted else 'Ratio reports: registered arrows'
    c = Canvas(width, height, title)
    c.text(LEFT, 25, title, 30)
    c.text(LEFT, 72, 'Could every printed ratio equal one positive weight divided by another?', 19)
    c.text(LEFT, 112, 'Cell (u, v): report w[v] / w[u]. A is the reference name. Purple dots are arrow ends.', 15)
    c.text(LEFT, 138, 'Signed arrow length: 8 pixels = one factor of 2. Teal ticks mark each target reference.', 15)
    if shifted:
        c.text(LEFT, 164, 'Arrows and labels have independent translations. Their lengths remain meaningful; their starts are unregistered.', 14)
    else:
        c.text(LEFT, 164, 'Each start is placed at its source reference. Column origins are translated to each target reference.', 14)
    c.text(LEFT, 191, order_name+'; rows and columns use the same name order.', 14, MUTED)
    for col, j in enumerate(order):
        cx = LEFT+(col+.5)*CELL_W
        c.text(cx, TOP-30, names[j], 19, anchor='middle')
    tokens = []
    for row, i in enumerate(order):
        y0 = TOP+row*CELL_H
        c.text(LEFT-24, y0+19, names[i], 19, anchor='end')
        for col, j in enumerate(order):
            x0 = LEFT+col*CELL_W
            center = x0+CELL_W//2
            c.rect(x0, y0, x0+CELL_W, y0+CELL_H, '#f7f9fb' if i == j else BG, GRID)
            if i == j:
                continue
            c.group(f'data-edge="{i},{j}" tabindex="0" style="cursor:pointer"')
            c.svg.append(f'<title>{names[i]} to {names[j]}: {html.escape(fstr(table[i][j]))}</title>')
            shift = id_translation(i, j) if shifted else 0
            tail = center + SCALE*(q[i]-q[j]) + shift
            head = center + SCALE*(q[i]+k[i][j]-q[j]) + shift
            if not x0+5 <= min(tail, head) or max(tail, head) > x0+CELL_W-5:
                raise ValueError('Native arrow exceeds the reserved physical cell')
            c.text(center+shift, y0+7, fstr(table[i][j]), 14, anchor='middle')
            # The reference extends below the arrow, so equality cannot erase it.
            c.line([(center, y0+24), (center, y0+53)], REFERENCE, 1)
            draw_arrow(c, tail, head, y0+33)
            c.endgroup()
            tokens.append((i, j, k[i][j], fstr(table[i][j])))
    foot = TOP+n*CELL_H+19
    c.text(LEFT, foot, '66 supplied reports. Reverse-direction cells are labelled reciprocal copies, not additional measurements.', 14)
    c.text(LEFT, foot+25, 'No report is filtered, recolored, or selected by an equality test. Diagonal cells do not denote reports.', 14)
    svg = c.save(output)
    return {'svg': svg, 'width': width, 'height': height, 'order': order, 'tokens': tokens}


def raster_read(path: Path, order: list[int]):
    """Read only PNG bytes and the public grid/name conventions, not source values.

    The complete image is acquired once. Every pixel is inspected for the two
    calibrated marker pigments. Arithmetic then recovers marker centers.
    """
    image = Image.open(path).convert('RGB')
    width, height = image.size
    n = len(order)
    marks = {}
    for y in range(height):
        for x in range(width):
            pixel = image.getpixel((x, y))
            if pixel != rgb(END) and pixel != rgb(REFERENCE):
                continue
            row, col = (y-TOP)//CELL_H, (x-LEFT)//CELL_W
            if not 0 <= row < n or not 0 <= col < n or order[row] == order[col]:
                continue
            key = (order[row], order[col])
            channel = 0 if pixel == rgb(END) else 1
            if key not in marks:
                marks[key] = [[], []]
            marks[key][channel].append(x)
    displacements = {}
    for row in range(n):
        for col in range(n):
            i, j = order[row], order[col]
            if i == j:
                continue
            samples = marks.get((i, j))
            if not samples or not samples[0] or not samples[1]:
                raise ValueError(f'Marker missing from cell {(i,j)}')
            centers = [Fraction(min(xs)+max(xs), 2) for xs in samples]
            displacements[(i, j)] = centers[0]-centers[1]
    flagged = sorted(key for key, dx in displacements.items() if abs(dx) > SCALE/2)
    return {'pixels_read': width*height, 'width': width, 'height': height,
            'displacements': displacements, 'flagged': flagged}


def support_structure(n, pairs):
    """Ordinary graph processing AFTER pixel acquisition; not a visual primitive."""
    adj = [set() for _ in range(n)]
    for i, j in pairs:
        adj[i].add(j)
        adj[j].add(i)
    color = {}
    groups = []
    for start in range(n):
        if start in color or not adj[start]:
            continue
        color[start] = 0
        queue = deque([start])
        sides = [set(), set()]
        while queue:
            u = queue.popleft()
            sides[color[u]].add(u)
            for v in adj[u]:
                if v not in color:
                    color[v] = 1-color[u]
                    queue.append(v)
                elif color[v] == color[u]:
                    raise ValueError('Measured support is not bipartite')
        # BFS established that every edge joins opposite sides. In this simple
        # graph, full opposite-side degrees therefore prove completeness.
        complete = (all(len(adj[u]) == len(sides[1]) for u in sides[0]) and
                    all(len(adj[v]) == len(sides[0]) for v in sides[1]))
        groups.append({'sides': [sorted(s) for s in sides], 'complete': complete})
    return {'groups': groups, 'isolated': [i for i in range(n) if not adj[i]]}


def exact_cross_products(wu, ratio, wv):
    a = wu.numerator * ratio.numerator * wv.denominator
    b = wu.denominator * ratio.denominator * wv.numerator
    return a, b


def prime_factors(value):
    if value < 1:
        raise ValueError('positive integer required')
    result = {}
    p = 2
    while p*p <= value:
        while value % p == 0:
            result[p] = result.get(p, 0)+1
            value //= p
        p = 3 if p == 2 else p+2
    if value > 1:
        result[value] = result.get(value, 0)+1
    return result


def valuations(r):
    a, b = prime_factors(r.numerator), prime_factors(r.denominator)
    return {p: a.get(p, 0)-b.get(p, 0) for p in a.keys() | b.keys()}


def prime_atlas_data(n, edges):
    _, parent, tree, _ = forest(n, edges)
    native = [valuations(e.r) for e in edges]
    primes = sorted(set().union(*(z.keys() for z in native))) if native else []
    # Factor native integers only, then ADD their valuations along forest paths.
    # Refactoring the much longer path products would have a different cost.
    qs = [None] * n
    for vertex in range(n):
        path = []
        u = vertex
        while qs[u] is None and parent[u] is not None:
            path.append(u)
            u = parent[u][0]
        if qs[u] is None:
            qs[u] = {}
        for v in reversed(path):
            ancestor, eid, direction = parent[v]
            qs[v] = dict(qs[ancestor])
            for p, exponent in native[eid].items():
                qs[v][p] = qs[v].get(p, 0) + direction*exponent
    cells = []
    for eid, e in enumerate(edges):
        if eid in tree:
            continue
        for p in primes:
            # Two positions are supplied, never a precolored Boolean flag.
            cells.append({'edge_id': eid, 'prime': p,
                          'path_endpoint': qs[e.u].get(p, 0)+native[eid].get(p, 0),
                          'reference_endpoint': qs[e.v].get(p, 0)})
    return primes, cells


def draw_tolerance(names, scores, edges, output):
    c = Canvas(1440, 540, 'Changed question: rounded measurements')
    c.text(60, 24, 'Changed question: could the ratios be rounded measurements?', 27)
    c.text(60, 67, 'Candidate log-weights x[i] = s[i]/7. Each report permits an error of at most 1/2 log2 unit.', 16)
    x0, x1, ymid, sy = 70, 1380, 275, 225
    c.rect(x0, ymid-sy/2, x1, ymid+sy/2, '#e6f2f4')
    for z in [-.5, 0, .5]:
        y = ymid-sy*z
        c.line([(x0, y), (x1, y)], REFERENCE if z == 0 else ARROW)
        c.text(x0-12, y-10, str(z), 13, anchor='end')
    errors = []
    for t, e in enumerate(edges):
        err = Fraction(log2_exact(e.r)) - Fraction(scores[e.v]-scores[e.u], 7)
        errors.append(err)
        x = x0+(t+.5)*(x1-x0)/len(edges)
        c.circle(x, ymid-sy*float(err), 3, END)
        if t % 3 == 0:
            c.text(x, ymid+sy/2+17, names[e.u]+names[e.v], 10, anchor='middle')
    c.text(60, 446, 'Every comparison is plotted in native ID order. The band expresses the changed model, not a cosmetic tolerance.', 15)
    c.text(60, 477, 'Exact equality and rounded-measurement feasibility are different questions. The source weights are used here.', 15)
    return c.save(output), errors


def draw_precision(output):
    # Exact triangle: r_AB=1, r_BC=1, r_AC=1+1/N.
    N = 1024
    edges = [Edge(0, 1, Fraction(1)), Edge(0, 2, Fraction(N+1, N)), Edge(1, 2, Fraction(1))]
    sol = solve(3, edges)
    e = edges[2]
    a, b = exact_cross_products(sol['weights'][e.u], e.r, sol['weights'][e.v])
    bits = max(a.bit_length(), b.bit_length())
    aa, bb = f'{a:0{bits}b}', f'{b:0{bits}b}'
    c = Canvas(1100, 360, 'Precision failure and exact numeral fallback')
    c.text(45, 22, 'A tiny metric discrepancy; an exact numeral comparison', 26)
    c.text(45, 67, f'Reports AB = 1, BC = 1, AC = {N+1}/{N}. Fixed scale: 32 pixels per natural-log unit.', 15)
    c.text(45, 111, 'Both log endpoints round to the same pixel. Cross-products retain the distinction:', 15)
    for row, (label, word) in enumerate([(str(a), aa), (str(b), bb)]):
        y = 168+row*59
        c.text(45, y+4, label, 19)
        for col, digit in enumerate(word):
            x = 190+col*61
            c.rect(x, y, x+47, y+40, '#d8e5ec' if digit == '1' else BG, ARROW)
            c.text(x+23, y+7, digit, 19, anchor='middle')
    c.text(45, 303, 'Equal bit significance is aligned. This is exact ordinary numeral reading; its arithmetic is charged.', 15)
    return c.save(output), {'N': N, 'a': a, 'b': b, 'bits': bits,
                               'rounded_log_pixels': [round(32*math.log(1)), round(32*math.log((N+1)/N))]}


def verification(names, scores, edges, output, atlases):
    n = len(names)
    sol = solve(n, edges)
    weights = sol['weights']
    q = [log2_exact(w) for w in weights]
    residual = {eid: log2_exact(weights[e.u]*e.r/weights[e.v]) for eid, e in enumerate(edges)}
    expected = {(e.u, e.v) for eid, e in enumerate(edges) if residual[eid] != 0}
    scan_results = {}
    measured_registered = None
    for stem, atlas_info in atlases.items():
        scan = raster_read(output / (stem+'.png'), atlas_info['order'])
        scanned = {(min(i,j), max(i,j)) for i,j in scan['flagged']}
        if stem == 'Q193-registered':
            measured_registered = scanned
        if 'translated' not in stem:
            assert scanned == expected
            for (i,j), dx in scan['displacements'].items():
                assert dx.denominator == 1
                truth = log2_exact(weights[i]*full_reports(n, edges)[i][j]/weights[j])
                assert dx == SCALE*truth
        scan_results[stem] = {'pixels_read': scan['pixels_read'],
                              'oriented_flags': len(scan['flagged']),
                              'distinct_pairs': len(scanned)}
    assert atlases['Q193-registered']['tokens'] != []
    assert sorted(atlases['Q193-registered']['tokens']) == sorted(atlases['Q193-translated']['tokens'])
    assert len(expected) == 15
    assert expected == {(min(i,j), max(i,j)) for i in [1,3,5] for j in [2,4,6,8,10]}
    # The support-graph analysis consumes measured coordinates, not the oracle.
    structure = support_structure(n, measured_registered)
    assert len(structure['groups']) == 1 and structure['groups'][0]['complete']
    selected_pair = min(measured_registered)
    selected_eid = next(eid for eid,e in enumerate(edges) if (e.u,e.v) == selected_pair)
    selected_edge = edges[selected_eid]
    measured_cycle = [(selected_eid,1)] + tree_route(selected_edge.v, selected_edge.u, n, edges, sol['tree'])
    measured_product = cycle_product(measured_cycle, edges)
    assert measured_product != 1
    # Independent small-domain model check: enumerate possible vertex potentials.
    exact_cases = 0
    names4 = list('ABCD')
    pairs4 = list(itertools.combinations(range(4), 2))
    all_weights = [(0,)+xs for xs in itertools.product(range(-1, 2), repeat=3)]
    for ks in itertools.product(range(-1, 2), repeat=6):
        es = [Edge(i,j,pow2(k)) for (i,j),k in zip(pairs4, ks)]
        can_fit = any(all(p[j]-p[i] == k for (i,j),k in zip(pairs4, ks)) for p in all_weights)
        found = solve(4, es)
        assert (len(found['failures']) == 0) == can_fit
        for failure in found['failures']:
            assert cycle_product(failure['cycle'], es) != 1
        exact_cases += 1
    # Graph types excluded by the complete example still satisfy the forest theorem.
    special = [
        (4, [Edge(0,1,Fraction(2)), Edge(2,3,Fraction(3))], True),
        (2, [Edge(0,1,Fraction(2)), Edge(0,1,Fraction(3))], False),
        (1, [Edge(0,0,Fraction(1))], True),
        (1, [Edge(0,0,Fraction(2))], False),
        (3, [Edge(0,1,Fraction(2,3)), Edge(1,2,Fraction(9,10)), Edge(0,2,Fraction(3,5))], True),
        (3, [Edge(0,1,Fraction(2,3)), Edge(1,2,Fraction(9,10)), Edge(0,2,Fraction(4,5))], False),
    ]
    for size, es, answer in special:
        assert (not solve(size, es)['failures']) == answer
        primes, cells = prime_atlas_data(size, es)
        assert (all(z['path_endpoint'] == z['reference_endpoint'] for z in cells)) == answer
    # Robust geometric error endpoints: every combination in [-1,+1] px is correct.
    robust_cases = 0
    for displacement, error_a, error_b in itertools.product(range(-3,4), range(-1,2), range(-1,2)):
        observed = SCALE*displacement+error_a-error_b
        assert (abs(observed) > SCALE/2) == (displacement != 0)
        robust_cases += 1
    # Independent translation makes the direct registered rule unsound even for coherent reports.
    coherent = [Edge(e.u, e.v, weights[e.v]/weights[e.u]) for e in edges]
    coherent_file = output / '_coherent_translation_check'
    coherent_atlas = atlas(names, coherent, list(range(n)), coherent_file, shifted=True)
    coherent_read = raster_read(coherent_file.with_suffix('.png'), list(range(n)))
    assert not solve(n, coherent)['failures'] and len(coherent_read['flagged']) == n*(n-1)
    coherent_file.with_suffix('.png').unlink()
    coherent_file.with_suffix('.svg').unlink()
    tree_counts = {}
    for root in [0,1,2,7]:
        roots = [root]+[v for v in range(n) if v != root]
        tree_counts[names[root]] = len(solve(n, edges, roots)['failures'])
    return {'native_reports': len(edges), 'forest_edges': len(sol['tree']),
            'nonforest_reports': len(edges)-len(sol['tree']), 'source_scores': scores,
            'reference_exponents': q, 'rounding_remainders': [s-7*z for s,z in zip(scores,q)],
            'nonforest_residual_counts': {str(d): sum(residual[eid] == d for eid in range(len(edges)) if eid not in sol['tree']) for d in [-1,0,1]},
            'incompatible_pairs': [[names[i],names[j]] for i,j in sorted(expected)],
            'pixel_reads': scan_results, 'support_graph': structure,
            'measured_witness': {'pair': [names[i] for i in selected_pair],
                                 'cycle': measured_cycle, 'product': fstr(measured_product)},
            'first_witness': sol['failures'][0], 'root_star_failure_counts': tree_counts,
            'exhaustive_four_vertex_cases': exact_cases, 'special_graph_cases': len(special),
            'robust_error_cases': robust_cases, 'coherent_translated_false_flags': len(coherent_read['flagged'])}


def make_gallery(names, scores, edges, figures, result, output):
    n = len(names)
    table = full_reports(n, edges)
    data = {'names': names, 'table': [[[r.numerator,r.denominator] for r in row] for row in table]}
    rows = ''.join('<tr><th>'+names[e.u]+'</th><th>'+names[e.v]+'</th><td>'+fstr(e.r)+'</td></tr>' for e in edges)
    parts = []
    for key, title, text in [
        ('Q193-registered', 'Derived source order', 'Order is derived from the native source remainders. All report arrows use the same drawing rule.'),
        ('Q193-id-order', 'Native ID order', 'The same arrows and local registration, with ordinary alphabetical row and column order.'),
        ('Q193-translated', 'Independent translations', 'The same ratio vectors and labels are translated independently. Only signed length, direction, and report identity are interpreted here; starts are not registered.')]:
        parts.append(f'<section id="{key}" class="view"><h2>{title}</h2><p>{text}</p>{figures[key]["svg"]}</section>')
    payload = json.dumps(data)
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Q193 — discover a relationship in ratio reports</title>
<style>body{font-family:system-ui,sans-serif;color:#243247;max-width:1480px;margin:32px auto;padding:0 22px;line-height:1.55}h1{font-size:30px}button{padding:10px 16px;margin:3px;border:1px solid #bcc8d4;border-radius:5px;background:white;color:#243247;cursor:pointer}button.active{background:#e8f4f5;border-color:#087e8b}.view{display:none}.view.active{display:block}svg{width:100%;height:auto}#evidence{padding:18px;border:1px solid #bfcbd5;background:#f8fafc;margin:20px 0}details{border-top:1px solid #cbd4dd;padding:18px 0}summary{cursor:pointer;font-weight:650}table{border-collapse:collapse}td,th{padding:5px 16px;border-bottom:1px solid #e1e7ee;text-align:left}code{background:#f0f3f6;padding:2px 4px}.note{max-width:1000px;color:#566478}</style>
<h1>Can one positive weight per name explain all these ratios?</h1>
<p class="note">The initial task is exact equality. No comparison has been selected. Use the ordinary arrow and reference conventions, then select any cell to inspect its native reports. There is no automatic highlight or location hint.</p>
<nav><button class="active" data-view="Q193-registered">Derived source order</button><button data-view="Q193-id-order">Native ID order</button><button data-view="Q193-translated">Translated arrows</button><button data-view="native">Native report list</button></nav>
''' + ''.join(parts) + f'<section id="native" class="view"><h2>All 66 native reports</h2><table><tr><th>From</th><th>To</th><th>Ratio</th></tr>{rows}</table></section>' + '''
<div id="evidence"><strong>Native evidence</strong><p>Select an arrow cell. Selecting a cell supplies its report IDs, not a prior cue about which one to inspect.</p></div>
<details><summary>Native-only specification and display conventions</summary>
<p>The source names are A through L, indexed 0 through 11. Set s[i] = 17i mod 41. For every i &lt; j, emit the exact rational ratio 2^round((s[j] − s[i])/7); ties cannot occur. The source generator does not receive a forest, a layout, or a witness. The source scores are available in this model-based brief. Their values are '''+html.escape(str(scores))+'''.</p>
<p>The renderer uses A as an ID-chosen reference, q[i] = log2(r[A,i]). It draws each native signed vector at a source height relative to its target. The source-derived order sorts t[i] = s[i] − 7q[i], breaking ties by name. The ratio-only version instead uses ID order. The two directions of one report are reciprocal copies. A purple dot is always a terminal marker, never a truth flag.</p></details>
<details><summary>Resolution, exact checks, and scope</summary>
<p>The initial exact model fails. Relative to the A-star, 15 stored comparisons have nonzero displacement. They are precisely the pairs between {B,D,F} and {C,E,G,I,K}. Each selected pair supplies a contradictory triangle with A. For example, AB = 4, BC = 4, AC = 32, and 4 × 4 / 32 = 1/2.</p>
<p>This localizes incompatible sets of reports, not erroneous individual measurements. A different reference tree changes the displayed support. No human discovery experiment was run. The Python replay acquires the PNG pixels, measures uniformly colored endpoints and reference ticks, and then checks exact native products.</p>
<p>A solver with the same preprocessing may print the first witness directly. It is the preferable route when only a decision and one witness are needed. The figures expose the complete field of reference-relative comparisons, at the cost of drawing and scanning it.</p></details>
<details><summary>Changed intended use: rounded measurements</summary>'''+figures['Q193-tolerance']['svg']+'''<p>Requiring exact ratios and allowing half-unit rounding error are different model classes. For the latter, the source weights 2^(s[i]/7) satisfy every interval. The old exact forest potentials cannot be reused as a feasibility test.</p></details>
<details><summary>Finite-resolution defeat and exact repair</summary>'''+figures['Q193-precision']['svg']+'''<p>The logarithmic metric can hide a nonzero discrepancy. Aligned cross-product digits remain exact; their arithmetic and reading costs belong to the symbolic baseline too.</p></details>
<script>
const DATA='''+payload+''';
document.getElementById('Q193-registered').classList.add('active');
document.querySelectorAll('button[data-view]').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.view').forEach(s=>s.classList.remove('active'));document.querySelectorAll('button[data-view]').forEach(s=>s.classList.remove('active'));document.getElementById(b.dataset.view).classList.add('active');b.classList.add('active');}));
function gcd(a,b){while(b!==0n){let t=a%b;a=b;b=t;}return a;}
function fmt(r){return r[1]===1?r[0].toString():r[0]+'/'+r[1];}
function show(i,j){const d=document.getElementById('evidence'), ns=DATA.names, r=DATA.table;if(i===0||j===0){d.innerHTML='<strong>Reference report '+ns[i]+' → '+ns[j]+'</strong><p>Ratio '+fmt(r[i][j])+'. Choose a pair of names other than A to inspect a triangle.</p>';return;}d.innerHTML='<strong>Selected native reports</strong><p>A → '+ns[i]+': '+fmt(r[0][i])+'; '+ns[i]+' → '+ns[j]+': '+fmt(r[i][j])+'; '+ns[j]+' → A: '+fmt(r[j][0])+'.</p><button id="exact">Multiply these exact rationals</button><p id="product"></p>';document.getElementById('exact').onclick=()=>{let a=1n,b=1n;[r[0][i],r[i][j],r[j][0]].forEach(z=>{a*=BigInt(z[0]);b*=BigInt(z[1]);});let g=gcd(a,b);a/=g;b/=g;document.getElementById('product').textContent='Cycle product = '+a+(b===1n?'':'/'+b)+(a===b?'. This triangle agrees.':'. These three reports cannot all be exact ratios of one set of weights.');};}
document.querySelectorAll('[data-edge]').forEach(g=>{g.addEventListener('click',()=>show(...g.dataset.edge.split(',').map(Number)));g.addEventListener('keydown',e=>{if(e.key==='Enter')show(...g.dataset.edge.split(',').map(Number));});});
</script></html>'''
    (output / 'Q193-gallery.html').write_text(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='generated')
    args = parser.parse_args()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    names, scores, edges = native_source()
    native = {'description': 'Exact reports generated before, and independently of, display calculations.',
              'rule': 's_i=(17*i)%41; k_ij=floor((s_j-s_i+3)/7); r_ij=2^k_ij for i<j',
              'names': names, 'scores': scores,
              'reports': [{'from': names[e.u], 'to': names[e.v], 'numerator': e.r.numerator, 'denominator': e.r.denominator} for e in edges]}
    native_bytes = (json.dumps(native, indent=2)+'\n').encode()
    (output / 'Q193-native.json').write_bytes(native_bytes)
    with (output / 'Q193-native.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['from','to','numerator','denominator'])
        writer.writerows((names[e.u],names[e.v],e.r.numerator,e.r.denominator) for e in edges)
    q = [log2_exact(w) for w in forest(len(names), edges)[0]]
    order = sorted(range(len(names)), key=lambda i: (scores[i]-7*q[i], i))
    figures = {}
    figures['Q193-registered'] = atlas(names, edges, order, output/'Q193-registered', order_name='Order derived from the source rounding remainders')
    figures['Q193-id-order'] = atlas(names, edges, list(range(len(names))), output/'Q193-id-order')
    figures['Q193-translated'] = atlas(names, edges, order, output/'Q193-translated', shifted=True, order_name='The same source-derived name order')
    result = verification(names, scores, edges, output, figures)
    svg, errors = draw_tolerance(names, scores, edges, output/'Q193-tolerance')
    figures['Q193-tolerance'] = {'svg': svg}
    assert max(abs(z) for z in errors) == Fraction(3,7)
    svg, precision = draw_precision(output/'Q193-precision')
    figures['Q193-precision'] = {'svg': svg}
    assert precision['rounded_log_pixels'][0] == precision['rounded_log_pixels'][1]
    result['max_rounding_error'] = fstr(max(abs(z) for z in errors))
    result['precision_example'] = precision
    result['native_sha256'] = hashlib.sha256(native_bytes).hexdigest()
    result['derived_order'] = [names[i] for i in order]
    result['all_checks_passed'] = True
    (output/'Q193-verification.json').write_text(json.dumps(result, indent=2)+'\n')
    make_gallery(names, scores, edges, figures, result, output)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
