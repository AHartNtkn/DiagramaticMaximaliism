"""Render the covers of a proof order. Positions only arrange its vertices."""
from collections import defaultdict
from xml.sax.saxutils import escape


def layout(compiler, diagram):
    order, reach = compiler._inspect(diagram)
    covers = []
    levels = {}
    for u in reversed(order):
        immediate = []
        covered = 0
        for v in order:
            if (reach[u] >> v) & 1 and not (covered >> v) & 1:
                immediate.append(v)
                covered |= (1 << v) | reach[v]
        covers.extend((u, v) for v in immediate)
        levels[u] = max((levels[v] + 1 for v in immediate), default=0)
    rows = defaultdict(list)
    depth = max(levels.values(), default=0)
    for u in order:
        rows[depth - levels[u]].append(u)
    return covers, rows


def render(compiler, panels):
    graphics = []
    total_width = 0
    height = 140
    for title, diagram in panels:
        covers, rows = layout(compiler, diagram)
        names = [f"{action} [{phase}]" for phase, action in diagram.labels]
        cell = max([108] + [len(name) * 10 + 28 for name in names])
        boundary = f"{diagram.source} → {diagram.target}"
        width = max(185, max(map(len, rows.values()), default=1) * cell + 24,
                    len(boundary) * 10 + 40)
        height = max(height, len(rows) * 72 + 105)
        positions = {}
        for row, vertices in rows.items():
            for col, v in enumerate(vertices):
                positions[v] = ((col + .5) * width / len(vertices), 95 + row * 72)
        graphics.extend([
            f'<g transform="translate({total_width},0)">',
            f'<text x="16" y="27" font-weight="bold">{escape(title)}</text>',
            f'<text x="16" y="52">{escape(boundary)}</text>'])
        if not diagram.labels:
            graphics.append('<text x="16" y="95">Identity (empty order)</text>')
        for u, v in covers:
            x, y = positions[u]
            X, Y = positions[v]
            factor = 15 / (Y - y)
            graphics.append(f'<line x1="{x+(X-x)*factor}" y1="{y+15}" x2="{X-(X-x)*factor}" y2="{Y-15}" stroke="#365869" marker-end="url(#arrow)"/>')
        for v, name in enumerate(names):
            x, y = positions[v]
            label_width = len(name) * 10 + 16
            graphics.append(f'<rect x="{x-label_width/2}" y="{y-14}" width="{label_width}" height="28" rx="5" fill="#ecf6f2" stroke="#35675d"/>')
            graphics.append(f'<text x="{x}" y="{y+5}" text-anchor="middle">{escape(name)}</text>')
        graphics.append('</g>')
        total_width += width
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="{height}" viewBox="0 0 {total_width} {height}">',
        '<title>Proof dependencies and typed boundaries</title>',
        '<desc>Each arrow gives a required precedence. Labels show the action and its phase in brackets.</desc>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#365869"/></marker></defs>',
        '<rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" font-size="15" fill="#173238">',
        *graphics, '</g></svg>\n'])
