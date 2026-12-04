"""Exact SVG figures.  Coefficients, identities, and coordinate labels are explicit."""
from __future__ import annotations

from html import escape
from pathlib import Path
import sympy as S


def svg_start(width,height,title):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
            f'<title>{escape(title)}</title>',
            '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#334155"/></marker></defs>',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
            '<style>text{font-family:DejaVu Sans,Arial,sans-serif;fill:#172033}.title{font-size:23px;font-weight:bold}.sub{font-size:14px}.label{font-size:17px}.small{font-size:13px}.node{fill:#eef2ff;stroke:#4338ca;stroke-width:2}.edge{stroke:#334155;stroke-width:2;fill:none;marker-end:url(#arrow)}</style>']


def text(x,y,value,cls="label",anchor=None):
    extra = f' text-anchor="{anchor}"' if anchor else ''
    return f'<text x="{x}" y="{y}" class="{cls}"{extra}>{escape(str(value))}</text>'


def line(x1,y1,x2,y2,label=None,lx=None,ly=None):
    out=f'<path class="edge" d="M{x1},{y1} L{x2},{y2}"/>'
    if label is not None:
        out+=text((x1+x2)/2 if lx is None else lx,(y1+y2)/2-8 if ly is None else ly,label,"small")
    return out


def node(x,y,label,w=150,h=44):
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="7" class="node"/>'+text(x,y+6,label,anchor="middle")


def write(path,parts):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("\n".join(parts+["</svg>"]),encoding="utf-8")


def matrix_svg(path,matrix,title="Operation on exact rational probes",probe=None):
    """Every matrix coefficient gets an explicit labelled cell; no hidden table."""
    m=S.Matrix(matrix)
    n=m.rows
    if m.cols != n:
        raise ValueError("Square action required")
    max_chars=max([len(str(c)) for c in m]+[1])
    cell=max(48,9*max_chars+12)
    width=max(640,180+n*cell)
    height=155+n*42
    p=svg_start(width,height,title)
    p += [text(24,35,title,"title"),text(24,61,f"{n} rational state coordinates; column j is the response to probe e_j.","sub"),
          text(24,82,"Read an entry exactly. Addition sums labels; composition sums products over matching coordinates.","sub")]
    for j in range(n):
        p.append(text(130+(j+.5)*cell,112,f"e{j}","small","middle"))
    for i in range(n):
        p.append(text(108,141+i*42,f"out {i}","small","end"))
        for j in range(n):
            color="#dbeafe" if j==probe else ("#f0fdf4" if m[i,j] else "#f8fafc")
            p.append(f'<rect x="{130+j*cell}" y="{120+i*42}" width="{cell}" height="42" fill="{color}" stroke="#cbd5e1"/>')
            p.append(text(130+(j+.5)*cell,146+i*42,m[i,j],"small","middle"))
    if n==0:
        p.append(text(24,125,"Zero algebra: the unique operation acts on the zero-dimensional vector space.","sub"))
    write(path,p)


def composition_svg(path, left, right, src, dst, left_name, right_name):
    """Draw the two signed steps contributing to one selected matrix entry."""
    if not (0 <= src < right.cols and 0 <= dst < left.rows):
        raise ValueError("The selected input or output is outside the action")
    paths = [(k, right[k, src], left[dst, k]) for k in range(right.rows)
             if right[k, src] and left[dst, k]]
    total = sum(a * b for _, a, b in paths)
    text_width = max([len(left_name), len(right_name), len(str(total))] +
                     [len(str(v)) for _, a, b in paths for v in (a, b, a*b)])
    width = max(690, 24 * text_width + 240)
    height = 220 + 66 * len(paths)
    parts = svg_start(width, height, "Composition on a selected probe")
    parts += [text(24, 35, f"From e{src} to output {dst}", "title"),
              text(24, 65, f"Apply {right_name}, then {left_name}.", "sub")]
    left_x, middle, right_x = 64, width / 2, width - 70
    y = 120 + 32 * max(0, len(paths) - 1)
    for row, (via, first, second) in enumerate(paths):
        mark_y = 120 + 66 * row
        parts += [line(left_x + 34, y, middle - 46, mark_y),
                  line(middle + 46, mark_y, right_x - 34, y),
                  node(middle, mark_y, f"e{via}", 90),
                  text((left_x + middle) / 2, (y + mark_y) / 2 - 7, first, anchor="middle"),
                  text((middle + right_x) / 2, (y + mark_y) / 2 - 7, second, anchor="middle")]
    parts += [node(left_x, y, f"e{src}", 65), node(right_x, y, f"out {dst}", 80)]
    terms = " + ".join(f"({a}) × ({b})" for _, a, b in paths)
    statement = f"{terms} = {total}" if paths else "No nonzero two-step contribution. Sum = 0."
    # Long exact sums wrap between terms for large inputs.
    from textwrap import wrap
    rows = wrap(statement, max(45, (width - 50) // 10), break_long_words=False)
    height += 24 * len(rows)
    parts[0:5] = svg_start(width, height, "Composition on a selected probe")
    for i, line_text in enumerate(rows):
        parts.append(text(24, height - 20 - 24 * (len(rows) - i - 1), line_text))
    write(path, parts)
    return {"input_index": src, "output_index": dst, "value": str(total),
            "paths": [{"via": k, "first": str(a), "second": str(b), "product": str(a*b)}
                      for k, a, b in paths]}
