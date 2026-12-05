"""Draw and inspect ratio reports that are integer powers of two on a complete graph."""
from __future__ import annotations

import argparse
import html
import json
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
    width, height = max(940, LEFT+n*CELL_W+34), TOP+n*CELL_H+102
    title = 'Ratio reports: translated arrows' if shifted else 'Ratio reports: registered arrows'
    c = Canvas(width, height, title)
    c.text(LEFT, 25, title, 30)
    c.text(LEFT, 72, 'Could every printed ratio equal one positive weight divided by another?', 19)
    c.text(LEFT, 112, f'Cell (u, v): report w[v] / w[u]. Reference name: {names[0]}. Purple dots are arrow ends.', 15)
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
            c.svg.append(f'<title>{html.escape(names[i])} to {html.escape(names[j])}: {html.escape(fstr(table[i][j]))}</title>')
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
    c.text(LEFT, foot, f'{len(edges)} supplied reports. Reverse-direction cells give reciprocals of the same measurements.', 14)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output_stem', type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.source.read_text())
        names = data['names']
        if not names or not all(isinstance(n, str) and n for n in names) or len(set(names)) != len(names):
            raise ValueError('Provide distinct, nonempty names.')
        index = {name: i for i, name in enumerate(names)}
        edges = []
        for start, end, ratio in data['reports']:
            if type(ratio) not in (str, int):
                raise ValueError('Use exact integers or rational strings for ratios.')
            edges.append(Edge(index[start], index[end], Fraction(ratio)))
        args.output_stem.parent.mkdir(exist_ok=True, parents=True)
        order = list(range(len(names)))
        atlas(names, edges, order, args.output_stem)
        reading = raster_read(args.output_stem.with_suffix('.png'), order)
        _, _, tree, _ = forest(len(names), edges)
        flagged = set(reading['flagged'])
        witnesses = []
        for idx, edge in enumerate(edges):
            if (edge.u, edge.v) not in flagged:
                continue
            route = [(idx, 1)] + tree_route(edge.v, edge.u, len(names), edges, tree)
            witnesses.append({
                'report': [names[edge.u], names[edge.v]],
                'closed_traversal': [[names[edges[i].u], names[edges[i].v], sign] for i, sign in route],
                'product': fstr(cycle_product(route, edges)),
            })
        print(json.dumps({'pixels_read': reading['pixels_read'], 'witnesses': witnesses}))
    except (ValueError, KeyError, OSError, ZeroDivisionError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
