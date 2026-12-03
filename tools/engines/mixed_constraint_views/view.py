"""Static source-derived SVG scene. Building/redrawing a scene is O(n) output."""
from html import escape


def render_svg(instance, model=None, metadata=None):
    from engine import discover
    if metadata is None:
        metadata = discover(instance)
    nodes = list(instance.nodes)
    node_index = {u: i for i, u in enumerate(nodes)}
    aliases = {v: (v if len(v) <= 16 else f"v{i + 1} · {v[:10]}…") for i, v in enumerate(instance.variables)}
    def label(v):
        return aliases[v]
    def text(x, y, value, css="", anchor="start"):
        return f'<text x="{x}" y="{y}" class="{css}" text-anchor="{anchor}">{escape(str(value))}</text>'
    def title(value):
        return '<title>' + escape(str(value)) + '</title>'
    parent, order, depth = {instance.root: None}, [instance.root], {instance.root: 0}
    for u in order:
        for v in instance.adjacency[u]:
            if v != parent[u]:
                parent[v], depth[v] = u, depth[u] + 1
                order.append(v)
    leaves, extent = 0, {}
    for u in reversed(order):
        children = [v for v in instance.adjacency[u] if parent.get(v) == u]
        extent[u] = sum(extent[v] for v in children) if children else 1
    starts = {instance.root: 0}
    for u in order:
        cursor = starts[u]
        for v in instance.adjacency[u]:
            if parent.get(v) == u:
                starts[v] = cursor
                cursor += extent[v]
    ruler_height = 188 if model is not None else 0
    positions = {u: (36 + depth[u] * 425, 74 + ruler_height + (starts[u] + (extent[u] - 1) / 2) * 244) for u in nodes}
    graph_width = 400 + 425 * max(depth.values())
    ruler_width = 140 + 62 * (model.cut_count - 1) if model is not None else 0
    width = max(900, graph_width, ruler_width)
    height = max(340, 74 + ruler_height + 244 * extent[instance.root])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Source constraint tree and discovered local relations">',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#a35b14"/></marker></defs>',
           '<style>text{font-family:system-ui,sans-serif;fill:#203344;font-size:12px}.heading{font-size:18px;font-weight:650}.small{font-size:10px;fill:#657686}.kind{font-size:10px;font-weight:750;letter-spacing:1px}.formula{font-family:ui-monospace,monospace;font-size:12px}.factor{cursor:pointer}.factor:focus rect{stroke:#111;stroke-width:3}.edge{stroke:#91a4b4;stroke-width:1.4;fill:none}.edge-label{font-size:10px;fill:#465d70}.variable{font-size:11px;font-weight:600}.source-title{font-size:13px;font-weight:700}</style>',
           '<rect width="100%" height="100%" fill="#f6f8fb"/>',
           text(36, 32, 'Discovered operations · exact source tree', 'heading'),
           text(36, 53, 'Select a factor to inspect every source row. Edge labels name the joint separator. Hover labels for full identifiers.', 'small')]
    if model is not None:
        x0, step, y = 70, 62, 135
        out += [f'<g id="cut-ruler" data-x0="{x0}" data-step="{step}" data-y="{y}">',
                text(36, 85, 'EXACT CUT COORDINATE   t = number of leading 1 states', 'kind'),
                f'<rect id="ruler-range" x="{x0 - 12}" y="{y - 16}" width="{step * (model.cut_count - 1) + 24}" height="32" rx="10" fill="#d2ebe6"/>',
                f'<path d="M{x0} {y}H{x0 + step * (model.cut_count - 1)}" stroke="#5d8d83" stroke-width="2"/>']
        for t in range(model.cut_count):
            x = x0 + step * t
            out += [f'<circle cx="{x}" cy="{y}" r="4" fill="#657686"/>', text(x, y + 27, t, 'small', 'middle')]
        for j, name in enumerate(model.states):
            out += [f'<g>{title(name)}', text(x0 + step * (j + .5), y - 23, label(name), 'variable', 'middle'), '</g>']
        out += ['<g id="ruler-exclusions"/>', text(36, 192, 'Green span marks first–last surviving cuts; red crosses mark excluded cuts. Gaps remain excluded.', 'small'), '</g>']
    for v in order[1:]:
        u = parent[v]
        x1, y1 = positions[u]
        x2, y2 = positions[v]
        x1, y1, y2 = x1 + 330, y1 + 88, y2 + 88
        middle = (x1 + x2) / 2
        separator = instance.separators[u, v]
        full = 'Joint separator: ' + (', '.join(separator) if separator else '∅ (one empty assignment)')
        out += [f'<g>{title(full)}', f'<path class="edge" d="M{x1} {y1}C{middle} {y1},{middle} {y2},{x2} {y2}"/>',
                text(middle, (y1 + y2) / 2 - 8, '[' + ', '.join(label(s) for s in separator) + ']' if separator else '∅', 'edge-label', 'middle'), '</g>']
    for u in nodes:
        bag, data = instance.nodes[u], metadata['nodes'][u]
        x, y = positions[u]
        affine = data['exact_affine']
        ordered = data['exact_implications_with_fixed'] and not affine
        color, fill = ('#6353a3', '#f4f0ff') if affine else (('#a35b14', '#fff5e5') if ordered else ('#4b647a', '#edf2f7'))
        out += [f'<g class="factor" role="button" tabindex="0" data-node-index="{node_index[u]}" transform="translate({x},{y})">',
                title(u), f'<rect width="330" height="188" rx="12" fill="white" stroke="{color}" stroke-width="1.5"/>',
                f'<path d="M12 1H318Q329 1 329 12V40H1V12Q1 1 12 1" fill="{fill}"/>',
                text(14, 25, u if len(u) < 37 else u[:34] + '…', 'source-title')]
        if data['empty']:
            out += [text(16, 65, 'EMPTY TABLE · NO COMPLETION', 'kind'), text(16, 105, '∅', 'heading'), text(16, 151, 'There is no allowed local row.', 'small')]
        elif affine:
            basis, pivots = [], {}
            local_index = {v: j for j, v in enumerate(bag.variables)}
            for candidate in data['affine']:
                mask = sum(1 << local_index[v] for v in candidate['variables'])
                while mask:
                    pivot = mask.bit_length() - 1
                    if pivot not in pivots:
                        pivots[pivot] = mask
                        basis.append(candidate)
                        break
                    mask ^= pivots[pivot]
            equation = basis[0] if len(basis) == 1 else None
            out.append(text(16, 61, 'XOR EQUATIONS · EXACT', 'kind'))
            if equation:
                names = equation['variables']
                center = (165, 99)
                out += [f'<circle cx="{center[0]}" cy="{center[1]}" r="16" fill="#eee7ff" stroke="{color}"/>', text(165, 104, '⊕', 'heading', 'middle')]
                for j, name in enumerate(names):
                    vx = 34 + (262 * (j + .5) / len(names))
                    vy = 139
                    out += [f'<path d="M165 115L{vx} {vy - 12}" stroke="{color}"/>', '<g>' + title(name), text(vx, vy + 4, label(name), 'variable', 'middle'), '</g>']
                out.append(text(191, 103, '= ' + str(equation['rhs']), 'formula'))
            elif basis:
                for j, equation in enumerate(basis):
                    formula = ' ⊕ '.join(label(v) for v in equation['variables']) + ' = ' + str(equation['rhs'])
                    out += ['<g>' + title(formula), text(16, 86 + j * 23, formula, 'formula'), '</g>']
            else:
                out.append(text(16, 106, 'All tuples allowed; no nonempty equation.', 'small'))
            out.append(text(16, 180, f'{len(basis)} independent equations · {len(data["affine"])} derived equations', 'small'))
        elif ordered:
            names = sorted(bag.variables, key=lambda v: -sum(q['antecedent'] == v for q in data['implications']))
            point = {name: (38 + j * 252 / max(1, len(names) - 1), 110) for j, name in enumerate(names)}
            out.append(text(16, 61, 'IMPLICATIONS + FIXED BITS · EXACT', 'kind'))
            implications = data['implications']
            drawing_edges = [(q['antecedent'], q['consequent']) for q in implications]
            for a, b in tuple(drawing_edges):
                remaining = [edge for edge in drawing_edges if edge != (a, b)]
                seen, stack = {a}, [a]
                while stack:
                    current = stack.pop()
                    for start, target in remaining:
                        if start == current and target not in seen:
                            seen.add(target)
                            stack.append(target)
                if b in seen:
                    drawing_edges.remove((a, b))
            for a, b in drawing_edges:
                ax, ay = point[a]
                bx, by = point[b]
                direction = 1 if bx >= ax else -1
                out += [title(a + '=1 implies ' + b + '=1'), f'<path d="M{ax + 12 * direction} {ay - 4}Q{(ax + bx) / 2} {ay - 12} {bx - 14 * direction} {by - 4}" fill="none" stroke="{color}" marker-end="url(#arrow)"/>']
            for name, (vx, vy) in point.items():
                out += ['<g>' + title(name), f'<circle cx="{vx}" cy="{vy - 4}" r="6" fill="#f5d39c"/>', text(vx, vy + 24, label(name), 'variable', 'middle'), '</g>']
            fixed = ', '.join(label(q['variable']) + '=' + str(q['value']) for q in data['fixed'])
            out += [text(16, 158, fixed or 'Arrow a → b means a ≤ b.', 'small'), text(16, 175, f'{len(implications)} implications checked against every source row', 'small')]
        else:
            out.append(text(16, 61, 'ALLOWED TABLE · EXACT FALLBACK', 'kind'))
            out.append(text(16, 82, 'Columns: ' + ', '.join(label(v) for v in bag.variables), 'small'))
            for j, row in enumerate(bag.rows):
                out.append(text(20 + (j % 4) * 76, 104 + (j // 4) * 18, ''.join(map(str, row)), 'formula'))
            out.append(text(16, 177, f'{len(data["affine"])} affine facts · {len(data["implications"])} implications available', 'small'))
        out.append('</g>')
    out.append('</svg>')
    return '\n'.join(out)
