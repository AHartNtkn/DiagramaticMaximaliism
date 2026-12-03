#!/usr/bin/env python3
"""
Generate the guide’s vector diagrams for
"Diagrammatic Maximalism: From Mathematical Specifications to Geometry, Proofs, and Interactive Views".
"""

from __future__ import annotations
import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

SLATE = "#172536"
INK = "#1B2430"
MUTED = "#526071"
GRID = "#CBD5E1"
LIGHT_BG = "#FAF8F3"
STONE = "#F5F4F0"
COBALT = "#1B5698"
COBALT_SOFT = "#E8F1FA"
SIENNA = "#A84824"
SIENNA_SOFT = "#FBECE6"
SAGE = "#3A6658"
SAGE_SOFT = "#EAF4F0"
AMBER = "#9A6700"
AMBER_SOFT = "#FEF6E4"

FONT_SANS = "Inter, DejaVu Sans, sans-serif"
FONT_SERIF = "Libertinus Serif, DejaVu Serif, serif"
FONT_MONO = "DejaVu Sans Mono, monospace"


def svg_wrap(width: float, height: float, body: str, defs: str = "") -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
  <defs>
    <marker id="arrow-slate" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{SLATE}"/>
    </marker>
    <marker id="arrow-cobalt" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{COBALT}"/>
    </marker>
    <marker id="arrow-sienna" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{SIENNA}"/>
    </marker>
    <marker id="arrow-sage" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{SAGE}"/>
    </marker>
    <marker id="arrow-muted" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{MUTED}"/>
    </marker>
    {defs}
  </defs>
  <rect width="{width}" height="{height}" fill="white"/>
  {body}
</svg>
"""


def write_svg(name: str, width: float, height: float, body: str, defs: str = "") -> None:
    (OUT_DIR / name).write_text(svg_wrap(width, height, body, defs), encoding="utf-8")


# ---------------------------------------------------------------------------
# Figure 1: Cover Motif
# ---------------------------------------------------------------------------
def fig01_cover_motif() -> None:
    w, h = 720, 215
    parts = [f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="6" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>']

    cx, cy, r = 108, 104, 58
    pts = [(cx + r * math.cos(-math.pi / 2 + k * math.pi / 3), cy + r * math.sin(-math.pi / 2 + k * math.pi / 3)) for k in range(6)]
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="0.9" stroke-dasharray="3,3"/>')
    parts.append(f'<path d="M {pts[0][0]:.1f},{pts[0][1]:.1f} L {pts[5][0]:.1f},{pts[5][1]:.1f} L {pts[4][0]:.1f},{pts[4][1]:.1f} L {pts[3][0]:.1f},{pts[3][1]:.1f}" fill="none" stroke="{COBALT}" stroke-width="2.6" stroke-linejoin="round"/>')
    parts.append(f'<path d="M {pts[0][0]:.1f},{pts[0][1]:.1f} L {pts[1][0]:.1f},{pts[1][1]:.1f} L {pts[2][0]:.1f},{pts[2][1]:.1f} L {pts[3][0]:.1f},{pts[3][1]:.1f}" fill="none" stroke="{SIENNA}" stroke-width="2.6" stroke-dasharray="7,4" stroke-linejoin="round"/>')
    for x, y in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="{SLATE}"/>')
    parts.append(f'<text x="{cx}" y="191" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.6" font-weight="600" fill="{MUTED}">Convex swap geometry</text>')

    x0, x1, x2, x3 = 216, 261, 311, 356
    y0, y1, y2 = 62, 104, 146
    parts.append(f'<path d="M {x0},{y0} C {x0+20},{y0} {x1-20},{y1} {x1},{y1} C {x1+22},{y1} {x2-22},{y2} {x2},{y2} L {x3},{y2}" fill="none" stroke="{COBALT}" stroke-width="2.6" stroke-linecap="round"/>')
    parts.append(f'<path d="M {x0},{y1} C {x0+20},{y1} {x1-20},{y0} {x1},{y0} L {x2},{y0} C {x2+20},{y0} {x3-20},{y1} {x3},{y1}" fill="none" stroke="{SAGE}" stroke-width="2.6" stroke-linecap="round"/>')
    parts.append(f'<path d="M {x0},{y2} L {x1},{y2} C {x1+22},{y2} {x2-22},{y1} {x2},{y1} C {x2+20},{y1} {x3-20},{y0} {x3},{y0}" fill="none" stroke="{SIENNA}" stroke-width="2.6" stroke-linecap="round"/>')
    for y in (y0, y1, y2):
        parts.append(f'<circle cx="{x0}" cy="{y}" r="3.5" fill="{SLATE}"/>')
        parts.append(f'<circle cx="{x3}" cy="{y}" r="3.5" fill="{SLATE}"/>')
    parts.append(f'<text x="{(x0+x3)/2}" y="191" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.6" font-weight="600" fill="{MUTED}">Wiring &amp; process calculi</text>')

    scx, scy, sr = 474, 142, 62
    parts.append(f'<line x1="{scx-sr-10}" y1="{scy}" x2="{scx+sr+10}" y2="{scy}" stroke="{SLATE}" stroke-width="1.3"/>')
    parts.append(f'<path d="M {scx-sr},{scy} A {sr},{sr} 0 0 1 {scx+sr},{scy}" fill="{COBALT_SOFT}" fill-opacity="0.55" stroke="{COBALT}" stroke-width="2.4"/>')
    dx = -24
    alt_h = math.sqrt(sr * sr - dx * dx)
    px, py = scx + dx, scy - alt_h
    parts.append(f'<line x1="{scx}" y1="{scy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{px:.1f}" y1="{scy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{SIENNA}" stroke-width="2.6"/>')
    parts.append(f'<line x1="{scx}" y1="{scy}" x2="{scx}" y2="{scy-sr}" stroke="{SAGE}" stroke-width="1.5" stroke-dasharray="4,3"/>')
    parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{SIENNA}"/>')
    parts.append(f'<circle cx="{scx}" cy="{scy-sr}" r="3.5" fill="{SAGE}"/>')
    parts.append(f'<text x="{scx}" y="191" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.6" font-weight="600" fill="{MUTED}">Visual proof loci</text>')

    lx, ly = 632, 104
    nodes = [(lx, ly - 50), (lx - 40, ly), (lx + 40, ly), (lx, ly + 50)]
    for u, v in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        parts.append(f'<line x1="{nodes[u][0]}" y1="{nodes[u][1]}" x2="{nodes[v][0]}" y2="{nodes[v][1]}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{nodes[1][0]}" y1="{nodes[1][1]}" x2="{nodes[2][0]}" y2="{nodes[2][1]}" stroke="{COBALT}" stroke-width="1.1" stroke-dasharray="3,3"/>')
    for (nx, ny), fl in zip(nodes, [SLATE, COBALT, SAGE, SIENNA]):
        parts.append(f'<circle cx="{nx}" cy="{ny}" r="7.2" fill="white" stroke="{fl}" stroke-width="2.3"/>')
        parts.append(f'<circle cx="{nx}" cy="{ny}" r="2.5" fill="{fl}"/>')
    parts.append(f'<text x="{lx}" y="191" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.6" font-weight="600" fill="{MUTED}">Derived views &amp; lattices</text>')

    write_svg("fig01_cover_motif.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 2: Architecture Map (pure mathematical topics, no internal IDs)
# ---------------------------------------------------------------------------
def fig02_architecture_map() -> None:
    w, h = 720, 272
    parts = [
        f'<rect x="145" y="8" width="430" height="44" rx="5" fill="{SLATE}"/>',
        f'<text x="360" y="27" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="white">WHAT DOES THE LEARNER NEED TO SEE, PROVE OR DO?</text>',
        f'<text x="360" y="43" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" fill="#CBD5E1">Specify the objects, the task and the distinctions a successful drawing must preserve.</text>',
    ]
    xs = [92, 270, 448, 626]
    for x in xs:
        parts.append(f'<path d="M 360,52 L 360,67 L {x},67 L {x},83" fill="none" stroke="{MUTED}" stroke-width="1.3" marker-end="url(#arrow-muted)"/>')

    pillars = [
        ("PARTS I–II", "Views, Proofs &amp; Metrics", COBALT, COBALT_SOFT,
         ["Instance &amp; swap polytopes", "Galois concepts &amp; marks", "Visual proofs from claims", "Salience &amp; metric axes"],
         "Chapters 1 – 4"),
        ("PART III", "Wiring &amp; Bridges", SAGE, SAGE_SOFT,
         ["Acyclic, bend &amp; copy media", "Junctions &amp; scalar laws", "View menus &amp; translations", "Cross-language bridges"],
         "Chapters 5 – 6"),
        ("PART IV", "Proofs, Edits &amp; Motion", SIENNA, SIENNA_SOFT,
         ["Higher pasting &amp; surfaces", "Dependent Π-normalization", "Repaint locality &amp; undo", "Dragging &amp; mode budgets"],
         "Chapters 7 – 8"),
        ("PART V", "Puzzles &amp; Open Frontier", AMBER, AMBER_SOFT,
         ["Planar crossovers &amp; pins", "Spring networks &amp; limits", "Model incidence &amp; overlap", "Assembly &amp; local solvers"],
         "Chapters 9 – 10"),
    ]
    pw, ph = 166, 148
    for idx, (ptag, title, col, bg, bullets, ch_lbl) in enumerate(pillars):
        x, y = xs[idx] - pw / 2, 87
        parts.append(f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="5" fill="{bg}" stroke="{col}" stroke-width="1.2"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{pw}" height="23" rx="5" fill="{col}"/>')
        parts.append(f'<rect x="{x}" y="{y+17}" width="{pw}" height="6" fill="{col}"/>')
        parts.append(f'<text x="{x+pw/2}" y="{y+15.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="white" letter-spacing="0.5">{ptag}</text>')
        parts.append(f'<text x="{x+pw/2}" y="{y+40}" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">{title}</text>')
        for bi, b in enumerate(bullets):
            by = y + 58 + bi * 16
            parts.append(f'<circle cx="{x+13}" cy="{by-3}" r="2.1" fill="{col}"/>')
            parts.append(f'<text x="{x+21}" y="{by}" font-family="{FONT_SANS}" font-size="8.5" fill="{INK}">{b}</text>')
        parts.append(f'<line x1="{x+8}" y1="{y+ph-23}" x2="{x+pw-8}" y2="{y+ph-23}" stroke="{col}" stroke-opacity="0.3" stroke-width="0.8"/>')
        parts.append(f'<text x="{x+pw/2}" y="{y+ph-8.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" font-weight="600" fill="{col}">{ch_lbl}</text>')

    parts.append(f'<rect x="16" y="246" width="688" height="20" rx="3" fill="{STONE}" stroke="{GRID}" stroke-width="0.8"/>')
    parts.append(f'<text x="360" y="259.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{SLATE}">Read the guarantee for its stated class of inputs, construction rules, observations and tasks.</text>')
    write_svg("fig02_architecture_map.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 3: The Five Views of Permutation 321
# ---------------------------------------------------------------------------
def fig03_permutation_five_views() -> None:
    w, h = 720, 315
    parts = [
        f'<rect x="6" y="6" width="708" height="134" rx="5" fill="{COBALT_SOFT}" fill-opacity="0.35" stroke="{COBALT}" stroke-opacity="0.35" stroke-width="1"/>',
        f'<text x="18" y="22" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{COBALT}" letter-spacing="0.6">ENDPOINT VIEWS  ·  DEPEND ONLY ON THE BIJECTION π = 321</text>',
        f'<rect x="6" y="150" width="708" height="159" rx="5" fill="{SIENNA_SOFT}" fill-opacity="0.35" stroke="{SIENNA}" stroke-opacity="0.35" stroke-width="1"/>',
        f'<text x="18" y="166" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SIENNA}" letter-spacing="0.6">HISTORY VIEWS  ·  RETAIN THE SWAP SEQUENCE (s₁s₂s₁  vs.  s₂s₁s₂)</text>',
    ]
    parts.append(f'<text x="24" y="40" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">1. Two-line notation</text>')
    parts.append(f'<text x="30" y="79" font-family="{FONT_SANS}" font-size="9.2" fill="{COBALT}">input</text>')
    parts.append(f'<text x="24" y="114" font-family="{FONT_SANS}" font-size="9.2" fill="{COBALT}">image</text>')
    for idx, (inp, out) in enumerate([(1, 3), (2, 2), (3, 1)]):
        xx = 86 + idx * 42
        parts.append(f'<rect x="{xx-14}" y="61" width="28" height="24" rx="3" fill="white" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<text x="{xx}" y="78" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="600" fill="{SLATE}">{inp}</text>')
        parts.append(f'<rect x="{xx-14}" y="96" width="28" height="24" rx="3" fill="white" stroke="{COBALT}" stroke-width="1.2"/>')
        parts.append(f'<text x="{xx}" y="113" text-anchor="middle" font-family="{FONT_SANS}" font-size="12.5" font-weight="700" fill="{SLATE}">{out}</text>')

    mx, my, cs = 292, 60, 23
    parts.append(f'<text x="{mx-20}" y="40" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">2. Permutation matrix</text>')
    for i in range(4):
        parts.append(f'<line x1="{mx}" y1="{my+i*cs}" x2="{mx+3*cs}" y2="{my+i*cs}" stroke="{GRID}" stroke-width="1"/>')
        parts.append(f'<line x1="{mx+i*cs}" y1="{my}" x2="{mx+i*cs}" y2="{my+3*cs}" stroke="{GRID}" stroke-width="1"/>')
    for i in range(3):
        parts.append(f'<text x="{mx+i*cs+cs/2}" y="{my-5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.6" fill="{MUTED}">{i+1}</text>')
        parts.append(f'<text x="{mx-9}" y="{my+i*cs+cs/2+3}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.6" fill="{MUTED}">{i+1}</text>')
    for r_i, c_i in [(0, 2), (1, 1), (2, 0)]:
        parts.append(f'<circle cx="{mx+c_i*cs+cs/2}" cy="{my+r_i*cs+cs/2}" r="5.8" fill="{COBALT}"/>')

    parts.append(f'<text x="485" y="40" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">3. Cycle diagram</text>')
    c1x, c3x, c2x, ccy = 515, 595, 668, 92
    parts.append(f'<path d="M {c1x+13},{ccy-8} Q {(c1x+c3x)/2},{ccy-28} {c3x-14},{ccy-8}" fill="none" stroke="{COBALT}" stroke-width="1.6" marker-end="url(#arrow-cobalt)"/>')
    parts.append(f'<path d="M {c3x-13},{ccy+8} Q {(c1x+c3x)/2},{ccy+28} {c1x+14},{ccy+8}" fill="none" stroke="{COBALT}" stroke-width="1.6" marker-end="url(#arrow-cobalt)"/>')
    parts.append(f'<path d="M {c2x-7},{ccy-13} C {c2x-16},{ccy-38} {c2x+16},{ccy-38} {c2x+7},{ccy-14}" fill="none" stroke="{COBALT}" stroke-width="1.6" marker-end="url(#arrow-cobalt)"/>')
    for x, lbl in [(c1x, "1"), (c3x, "3"), (c2x, "2")]:
        parts.append(f'<circle cx="{x}" cy="{ccy}" r="13" fill="white" stroke="{COBALT}" stroke-width="2"/>')
        parts.append(f'<text x="{x}" y="{ccy+4.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11.5" font-weight="700" fill="{SLATE}">{lbl}</text>')

    parts.append(f'<text x="24" y="182" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">4. Wiring diagram (swap history s₁ s₂ s₁)</text>')
    wx = [54, 155, 256, 357]
    wy = [204, 240, 276]
    parts.append(f'<polyline points="{wx[0]},{wy[0]} {wx[1]},{wy[1]} {wx[2]},{wy[2]} {wx[3]},{wy[2]}" fill="none" stroke="{COBALT}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    parts.append(f'<polyline points="{wx[0]},{wy[1]} {wx[1]},{wy[0]} {wx[2]},{wy[0]} {wx[3]},{wy[1]}" fill="none" stroke="{SAGE}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    parts.append(f'<polyline points="{wx[0]},{wy[2]} {wx[1]},{wy[2]} {wx[2]},{wy[1]} {wx[3]},{wy[0]}" fill="none" stroke="{SIENNA}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
    for idx, (lbl_l, col_l, lbl_r, col_r) in enumerate([("1", COBALT, "3", SIENNA), ("2", SAGE, "2", SAGE), ("3", SIENNA, "1", COBALT)]):
        parts.append(f'<text x="{wx[0]-15}" y="{wy[idx]+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{col_l}">{lbl_l}</text>')
        parts.append(f'<text x="{wx[3]+15}" y="{wy[idx]+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{col_r}">{lbl_r}</text>')
    for idx, s in enumerate(["s₁", "s₂", "s₁"]):
        parts.append(f'<text x="{(wx[idx]+wx[idx+1])/2}" y="298" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" fill="{SLATE}">{s}</text>')

    parts.append(f'<text x="448" y="182" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">5. Permutohedron (two histories, one endpoint)</text>')
    hx, hy, hr = 575, 250, 38
    hpts = [(hx + hr * math.cos(-math.pi / 2 + k * math.pi / 3), hy + hr * math.sin(-math.pi / 2 + k * math.pi / 3)) for k in range(6)]
    parts.append(f'<path d="M {hpts[0][0]:.1f},{hpts[0][1]:.1f} L {hpts[5][0]:.1f},{hpts[5][1]:.1f} L {hpts[4][0]:.1f},{hpts[4][1]:.1f} L {hpts[3][0]:.1f},{hpts[3][1]:.1f}" fill="none" stroke="{COBALT}" stroke-width="2.7" stroke-linejoin="round"/>')
    parts.append(f'<path d="M {hpts[0][0]:.1f},{hpts[0][1]:.1f} L {hpts[1][0]:.1f},{hpts[1][1]:.1f} L {hpts[2][0]:.1f},{hpts[2][1]:.1f} L {hpts[3][0]:.1f},{hpts[3][1]:.1f}" fill="none" stroke="{SIENNA}" stroke-width="2.7" stroke-dasharray="6,4" stroke-linejoin="round"/>')
    labels = [("123", 0, -9, "middle"), ("132", 12, 3, "start"), ("312", 12, 5, "start"), ("321", 0, 14, "middle"), ("231", -12, 5, "end"), ("213", -12, 3, "end")]
    for (px, py), (txt, dx, dy, anc) in zip(hpts, labels):
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="{SLATE}"/>')
        parts.append(f'<text x="{px+dx:.1f}" y="{py+dy:.1f}" text-anchor="{anc}" font-family="{FONT_SANS}" font-size="8.8" font-weight="600" fill="{SLATE}">{txt}</text>')
    parts.append(f'<text x="492" y="253" text-anchor="end" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{COBALT}">s₁s₂s₁</text>')
    parts.append(f'<text x="658" y="253" text-anchor="start" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SIENNA}">s₂s₁s₂</text>')
    write_svg("fig03_permutation_five_views.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 4: Path P4 vs Star K_{1,3}
# ---------------------------------------------------------------------------
def fig04_star_vs_permutohedron() -> None:
    w, h = 720, 265
    parts = [
        f'<rect x="6" y="6" width="346" height="253" rx="5" fill="{SAGE_SOFT}" fill-opacity="0.4" stroke="{SAGE}" stroke-width="1.2"/>',
        f'<text x="20" y="26" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">Path P₄: Single Convex Display Works</text>',
        f'<text x="20" y="41" font-family="{FONT_SANS}" font-size="8.4" fill="{SAGE}">Swap graph is a path ⇒ 3D permutohedron &amp; planar skeleton</text>',
    ]
    for i in range(4):
        px = 50 + i * 38
        if i < 3:
            parts.append(f'<line x1="{px}" y1="64" x2="{px+38}" y2="64" stroke="{SLATE}" stroke-width="2"/>')
        parts.append(f'<circle cx="{px}" cy="64" r="8" fill="white" stroke="{SAGE}" stroke-width="2"/>')
        parts.append(f'<text x="{px}" y="67.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="700" fill="{SLATE}">{i+1}</text>')
    parts.append(f'<text x="204" y="67" font-family="{FONT_SANS}" font-size="8.4" fill="{MUTED}">3 adjacent swaps</text>')

    cx, cy = 178, 166
    r_out, r_mid, r_in = 72, 45, 22
    outer = [(cx + r_out * math.cos(k * math.pi / 3 - math.pi / 6), cy + r_out * math.sin(k * math.pi / 3 - math.pi / 6)) for k in range(6)]
    inner = [(cx + r_in * math.cos(k * math.pi / 3 - math.pi / 6), cy + r_in * math.sin(k * math.pi / 3 - math.pi / 6)) for k in range(6)]
    mid = []
    for k in range(6):
        a0 = k * math.pi / 3 - math.pi / 6
        mid.append((cx + r_mid * math.cos(a0 - 0.22), cy + r_mid * math.sin(a0 - 0.22)))
        mid.append((cx + r_mid * math.cos(a0 + 0.22), cy + r_mid * math.sin(a0 + 0.22)))
    for k in range(6):
        parts.append(f'<line x1="{outer[k][0]:.1f}" y1="{outer[k][1]:.1f}" x2="{outer[(k+1)%6][0]:.1f}" y2="{outer[(k+1)%6][1]:.1f}" stroke="{SAGE}" stroke-width="1.5"/>')
        parts.append(f'<line x1="{inner[k][0]:.1f}" y1="{inner[k][1]:.1f}" x2="{inner[(k+1)%6][0]:.1f}" y2="{inner[(k+1)%6][1]:.1f}" stroke="{SAGE}" stroke-width="1.5"/>')
    for k in range(12):
        parts.append(f'<line x1="{mid[k][0]:.1f}" y1="{mid[k][1]:.1f}" x2="{mid[(k+1)%12][0]:.1f}" y2="{mid[(k+1)%12][1]:.1f}" stroke="{COBALT}" stroke-width="1.3"/>')
    for k in range(6):
        parts.append(f'<line x1="{outer[k][0]:.1f}" y1="{outer[k][1]:.1f}" x2="{mid[2*k][0]:.1f}" y2="{mid[2*k][1]:.1f}" stroke="{SLATE}" stroke-width="1.3"/>')
        parts.append(f'<line x1="{inner[k][0]:.1f}" y1="{inner[k][1]:.1f}" x2="{mid[2*k+1][0]:.1f}" y2="{mid[2*k+1][1]:.1f}" stroke="{SLATE}" stroke-width="1.3"/>')
    for pt in outer + mid + inner:
        parts.append(f'<circle cx="{pt[0]:.1f}" cy="{pt[1]:.1f}" r="2.6" fill="{SLATE}"/>')
    parts.append(f'<text x="178" y="250" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">24 vertices · 36 edges · planar (4-cycles from disjoint swaps)</text>')

    parts.append(f'<rect x="368" y="6" width="346" height="253" rx="5" fill="{SIENNA_SOFT}" fill-opacity="0.38" stroke="{SIENNA}" stroke-width="1.2"/>')
    parts.append(f'<text x="382" y="26" font-family="{FONT_SANS}" font-size="10.2" font-weight="700" fill="{SLATE}">Star K₁,₃: No Single Display — 3 Partial Panes</text>')
    parts.append(f'<text x="382" y="41" font-family="{FONT_SANS}" font-size="8.4" fill="{SIENNA}">No 4-cycles (girth 6) ⇒ 36 &gt; 33 planar bound; no single polytope</text>')

    sx, sy = 435, 110
    leaves = [(sx - 32, sy - 22), (sx + 32, sy - 22), (sx, sy + 36)]
    for lx, ly in leaves:
        parts.append(f'<line x1="{sx}" y1="{sy}" x2="{lx}" y2="{ly}" stroke="{SLATE}" stroke-width="2"/>')
    parts.append(f'<circle cx="{sx}" cy="{sy}" r="9" fill="{SIENNA}" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{sx}" y="{sy+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="700" fill="white">0</text>')
    for idx, (lx, ly) in enumerate(leaves, 1):
        parts.append(f'<circle cx="{lx}" cy="{ly}" r="8.5" fill="white" stroke="{SIENNA}" stroke-width="1.8"/>')
        parts.append(f'<text x="{lx}" y="{ly+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="700" fill="{SLATE}">{idx}</text>')

    pane_data = [
        ("Pane 1 (leaf 1)", "−1 : {1}", "0 : {0}", "+1 : {2, 3}"),
        ("Pane 2 (leaf 2)", "−1 : {2}", "0 : {0}", "+1 : {1, 3}"),
        ("Pane 3 (leaf 3)", "−1 : {3}", "0 : {0}", "+1 : {1, 2}"),
    ]
    for idx, (ptitle, r1, r2, r3) in enumerate(pane_data):
        py, px = 60 + idx * 58, 508
        parts.append(f'<rect x="{px}" y="{py}" width="192" height="46" rx="4" fill="white" stroke="{COBALT}" stroke-width="1.1"/>')
        parts.append(f'<text x="{px+10}" y="{py+15}" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{COBALT}">{ptitle}</text>')
        parts.append(f'<text x="{px+10}" y="{py+34}" font-family="{FONT_SANS}" font-size="8.4" fill="{INK}">{r1}   |   {r2}   |   {r3}</text>')
    parts.append(f'<text x="541" y="250" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Each pane exposes its center–leaf swap as a polytope edge; jointly faithful</text>')
    write_svg("fig04_star_vs_permutohedron.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 5: AM-GM Semicircle vs RMS Hyperbola
# ---------------------------------------------------------------------------
def fig05_amgm_vs_rms() -> None:
    w, h = 720, 245
    parts = [
        f'<rect x="10" y="6" width="700" height="28" rx="4" fill="{STONE}" stroke="{GRID}" stroke-width="0.9"/>',
        f'<text x="360" y="24" text-anchor="middle" font-family="{FONT_SANS}" font-size="9" font-weight="600" fill="{SLATE}">Symmetry coordinates:  m = (a + b)/2,   d = (a − b)/2   ⇒   a = m + d,  b = m − d   (hold m fixed, plot (d, h))</text>',
    ]
    lx, ly, r = 181, 192, 90
    parts.append(f'<rect x="10" y="42" width="342" height="196" rx="5" fill="white" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="24" y="62" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="{COBALT}">Geometric Mean:  h² = ab = m² − d²</text>')
    parts.append(f'<line x1="{lx-r-24}" y1="{ly}" x2="{lx+r+24}" y2="{ly}" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arrow-slate)"/>')
    parts.append(f'<line x1="{lx}" y1="{ly+12}" x2="{lx}" y2="{ly-r-22}" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arrow-slate)"/>')
    parts.append(f'<text x="{lx+r+28}" y="{ly+4}" font-family="{FONT_SERIF}" font-size="11" font-style="italic" fill="{SLATE}">d</text>')
    parts.append(f'<text x="{lx+7}" y="{ly-r-18}" font-family="{FONT_SERIF}" font-size="11" font-style="italic" fill="{SLATE}">h</text>')
    parts.append(f'<path d="M {lx-r},{ly} A {r},{r} 0 0 1 {lx+r},{ly}" fill="{COBALT_SOFT}" fill-opacity="0.5" stroke="{COBALT}" stroke-width="2.4"/>')
    parts.append(f'<circle cx="{lx-r}" cy="{ly}" r="3.5" fill="white" stroke="{COBALT}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="{lx+r}" cy="{ly}" r="3.5" fill="white" stroke="{COBALT}" stroke-width="1.8"/>')
    parts.append(f'<text x="{lx-r}" y="{ly+15}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">−m</text>')
    parts.append(f'<text x="{lx+r}" y="{ly+15}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">+m</text>')
    dx = -36
    hh = math.sqrt(r * r - dx * dx)
    px, py = lx + dx, ly - hh
    parts.append(f'<line x1="{lx}" y1="{ly}" x2="{px:.1f}" y2="{py:.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{px:.1f}" y1="{ly}" x2="{px:.1f}" y2="{py:.1f}" stroke="{SIENNA}" stroke-width="2.6"/>')
    parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.8" fill="{SIENNA}"/>')
    parts.append(f'<circle cx="{lx}" cy="{ly-r}" r="3.8" fill="{SAGE}"/>')
    parts.append(f'<text x="{px-9:.1f}" y="{ly-hh/2:.1f}" text-anchor="end" font-family="{FONT_SERIF}" font-size="11" font-style="italic" fill="{SIENNA}">h</text>')
    parts.append(f'<text x="{lx+10}" y="{ly-r-4}" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SAGE}">max h = m at d = 0 (a = b)</text>')
    parts.append(f'<text x="181" y="228" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{SLATE}">Upper semicircle ⇒ √(ab) ≤ (a + b)/2</text>')

    rx, ry, m_px = 539, 198, 58
    parts.append(f'<rect x="368" y="42" width="342" height="196" rx="5" fill="white" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="382" y="62" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="{SIENNA}">Quadratic Mean (RMS):  h² = m² + d²</text>')
    parts.append(f'<line x1="{rx-96}" y1="{ry}" x2="{rx+96}" y2="{ry}" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arrow-slate)"/>')
    parts.append(f'<line x1="{rx}" y1="{ry+10}" x2="{rx}" y2="{ry-116}" stroke="{SLATE}" stroke-width="1.2" marker-end="url(#arrow-slate)"/>')
    parts.append(f'<text x="{rx+100}" y="{ry+4}" font-family="{FONT_SERIF}" font-size="11" font-style="italic" fill="{SLATE}">d</text>')
    parts.append(f'<text x="{rx+7}" y="{ry-112}" font-family="{FONT_SERIF}" font-size="11" font-style="italic" fill="{SLATE}">h</text>')
    parts.append(f'<line x1="{rx-86}" y1="{ry-86}" x2="{rx}" y2="{ry}" stroke="{GRID}" stroke-width="1" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{rx}" y1="{ry}" x2="{rx+86}" y2="{ry-86}" stroke="{GRID}" stroke-width="1" stroke-dasharray="3,3"/>')
    parts.append(f'<line x1="{rx-m_px-18}" y1="{ry-m_px}" x2="{rx+m_px+18}" y2="{ry-m_px}" stroke="{SAGE}" stroke-width="1.2" stroke-dasharray="4,3"/>')
    pts_hyp = [f"{rx+(-m_px+2*m_px*k/40.0):.1f},{ry-math.sqrt(m_px*m_px+(-m_px+2*m_px*k/40.0)**2):.1f}" for k in range(41)]
    parts.append(f'<line x1="{rx-m_px}" y1="{ry}" x2="{rx-m_px}" y2="{ry-m_px*math.sqrt(2):.1f}" stroke="{GRID}" stroke-width="0.9" stroke-dasharray="2,2"/>')
    parts.append(f'<line x1="{rx+m_px}" y1="{ry}" x2="{rx+m_px}" y2="{ry-m_px*math.sqrt(2):.1f}" stroke="{GRID}" stroke-width="0.9" stroke-dasharray="2,2"/>')
    parts.append(f'<polyline points="{" ".join(pts_hyp)}" fill="none" stroke="{SIENNA}" stroke-width="2.5"/>')
    parts.append(f'<circle cx="{rx-m_px}" cy="{ry-m_px*math.sqrt(2):.1f}" r="3.5" fill="white" stroke="{SIENNA}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="{rx+m_px}" cy="{ry-m_px*math.sqrt(2):.1f}" r="3.5" fill="white" stroke="{SIENNA}" stroke-width="1.8"/>')
    parts.append(f'<circle cx="{rx}" cy="{ry-m_px}" r="4" fill="{SAGE}"/>')
    parts.append(f'<text x="{rx-m_px}" y="{ry+14}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">−m</text>')
    parts.append(f'<text x="{rx+m_px}" y="{ry+14}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">+m</text>')
    parts.append(f'<text x="{rx+10}" y="{ry-m_px+14}" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SAGE}">min h = m at d = 0</text>')
    parts.append(f'<text x="539" y="228" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{SLATE}">Hyperbola segment ⇒ √((a²+b²)/2) ≥ (a + b)/2</text>')
    write_svg("fig05_amgm_vs_rms.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 6: Diagram Quality Dissection
# ---------------------------------------------------------------------------
def fig06_quality_dissection() -> None:
    w, h = 720, 224
    parts = []
    S = 116
    x1, y0 = 36, 46
    a1 = S / 2
    parts.append(f'<text x="{x1+S/2}" y="22" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SIENNA}">(a) Misleading specialization</text>')
    parts.append(f'<text x="{x1+S/2}" y="36" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Drawn at a = b: spurious 4-way congruence</text>')
    parts.append(f'<rect x="{x1}" y="{y0}" width="{S}" height="{S}" fill="{SIENNA_SOFT}" fill-opacity="0.45" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{x1+a1}" y1="{y0}" x2="{x1+a1}" y2="{y0+S}" stroke="{SLATE}" stroke-width="1.4"/>')
    parts.append(f'<line x1="{x1}" y1="{y0+a1}" x2="{x1+S}" y2="{y0+a1}" stroke="{SLATE}" stroke-width="1.4"/>')
    for rx, ry, lbl in [(x1+a1/2, y0+a1/2, "a²"), (x1+1.5*a1, y0+a1/2, "ab"), (x1+a1/2, y0+1.5*a1, "ab"), (x1+1.5*a1, y0+1.5*a1, "b²")]:
        parts.append(f'<text x="{rx}" y="{ry+4}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" fill="{SLATE}">{lbl}</text>')
    parts.append(f'<text x="{x1+S/2}" y="{y0+S+20}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{SIENNA}">Suggests a = b is needed for proof</text>')
    parts.append(f'<text x="{x1+S/2}" y="{y0+S+34}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" fill="{MUTED}">(fails counterfactual perturbation)</text>')

    x2 = 296
    a2, b2 = S * 0.4, S * 0.6
    parts.append(f'<text x="{x2+S/2}" y="22" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{AMBER}">(b) Unassigned visual burden</text>')
    parts.append(f'<text x="{x2+S/2}" y="36" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">a = 2, b = 3, plus 4 salient dots &amp; 4 fills</text>')
    parts.append(f'<rect x="{x2}" y="{y0}" width="{a2}" height="{a2}" fill="#E2E8F0" stroke="{SLATE}" stroke-width="1.4"/>')
    parts.append(f'<rect x="{x2+a2}" y="{y0}" width="{b2}" height="{a2}" fill="#FDE68A" stroke="{SLATE}" stroke-width="1.4"/>')
    parts.append(f'<rect x="{x2}" y="{y0+a2}" width="{a2}" height="{b2}" fill="#FECACA" stroke="{SLATE}" stroke-width="1.4"/>')
    parts.append(f'<rect x="{x2+a2}" y="{y0+a2}" width="{b2}" height="{b2}" fill="#DDD6FE" stroke="{SLATE}" stroke-width="1.4"/>')
    for cx, cy in [(x2+a2/2, y0+a2/2), (x2+a2+b2/2, y0+a2/2), (x2+a2/2, y0+a2+b2/2), (x2+a2+b2/2, y0+a2+b2/2)]:
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="5.2" fill="{SLATE}"/>')
    parts.append(f'<text x="{x2+S/2}" y="{y0+S+20}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{AMBER}">True, yet 4 dots + 4 fills play no role</text>')
    parts.append(f'<text x="{x2+S/2}" y="{y0+S+34}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" fill="{MUTED}">(erasing them preserves every step)</text>')

    x3 = 556
    parts.append(f'<text x="{x3+S/2}" y="22" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SAGE}">(c) Warranted cue alignment</text>')
    parts.append(f'<text x="{x3+S/2}" y="36" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Generic a ≠ b; common fill pairs the two ab</text>')
    parts.append(f'<rect x="{x3}" y="{y0}" width="{a2}" height="{a2}" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{x3+a2}" y="{y0}" width="{b2}" height="{a2}" fill="{COBALT_SOFT}" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{x3}" y="{y0+a2}" width="{a2}" height="{b2}" fill="{COBALT_SOFT}" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{x3+a2}" y="{y0+a2}" width="{b2}" height="{b2}" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    for rx, ry, lbl, col in [(x3+a2/2, y0+a2/2, "a²", SLATE), (x3+a2+b2/2, y0+a2/2, "ab", COBALT), (x3+a2/2, y0+a2+b2/2, "ab", COBALT), (x3+a2+b2/2, y0+a2+b2/2, "b²", SLATE)]:
        parts.append(f'<text x="{rx}" y="{ry+4}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11.5" font-style="italic" font-weight="600" fill="{col}">{lbl}</text>')
    parts.append(f'<text x="{x3+a2/2}" y="{y0+S+12}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">a</text>')
    parts.append(f'<text x="{x3+a2+b2/2}" y="{y0+S+12}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">b</text>')
    parts.append(f'<text x="{x3-9}" y="{y0+a2/2+3}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">a</text>')
    parts.append(f'<text x="{x3-9}" y="{y0+a2+b2/2+3}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{MUTED}">b</text>')
    parts.append(f'<text x="{x3+S/2}" y="{y0+S+26}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" fill="{SAGE}">Every salient feature matches the claim</text>')
    parts.append(f'<text x="{x3+S/2}" y="{y0+S+39}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" fill="{MUTED}">(extra ink justified by 1-step location)</text>')
    write_svg("fig06_quality_dissection.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 7: The Four Structural Wiring Media
# ---------------------------------------------------------------------------
def fig07_wiring_media_spectrum() -> None:
    w, h = 720, 260
    parts = [
        f'<text x="12" y="19" font-family="{FONT_SANS}" font-size="9" font-weight="700" fill="{SAGE}" letter-spacing="0.5">SINGLE EXACT MEDIUM DISCOVERY FROM PRESENTATION + EQUALITY DECIDER:  ALL FOUR DECIDABLE</text>',
    ]
    cards = [
        ("Acyclic Wiring", "Decidable", "Free symmetric monoidal\n(graph isomorphism)", SAGE),
        ("Compact Bends", "Decidable", "Cups, caps &amp; closed circles\n(one-counter reachability)", COBALT),
        ("Cartesian Sharing", "Decidable", "Copy Δ, delete ! &amp; trees\n(Petri nets + Gröbner)", SLATE),
        ("Frobenius Junctions", "Decidable", "Strict or scalar laws\n(6-cond test + cones)", SIENNA),
    ]
    cw, ch = 166, 152
    for idx, (title, badge, desc, col) in enumerate(cards):
        x = 12 + idx * 176
        y = 30
        parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="5" fill="{LIGHT_BG}" stroke="{col}" stroke-width="1.2"/>')
        parts.append(f'<text x="{x+10}" y="{y+18}" font-family="{FONT_SANS}" font-size="9.3" font-weight="700" fill="{SLATE}">{title}</text>')
        parts.append(f'<rect x="{x+cw-52}" y="{y+7}" width="44" height="15" rx="3" fill="{SAGE_SOFT}"/>')
        parts.append(f'<text x="{x+cw-30}" y="{y+17.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.1" font-weight="700" fill="{SAGE}">{badge}</text>')

        iy = y + 66
        if idx == 0:
            parts.append(f'<path d="M {x+20},{iy-18} C {x+45},{iy-18} {x+45},{iy+14} {x+68},{iy+14}" fill="none" stroke="{COBALT}" stroke-width="2.2"/>')
            parts.append(f'<path d="M {x+20},{iy+14} C {x+45},{iy+14} {x+45},{iy-18} {x+68},{iy-18}" fill="none" stroke="{SAGE}" stroke-width="2.2"/>')
            parts.append(f'<rect x="{x+68}" y="{iy-26}" width="38" height="48" rx="4" fill="white" stroke="{SLATE}" stroke-width="1.8"/>')
            parts.append(f'<text x="{x+87}" y="{iy+3}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="13" font-style="italic" fill="{SLATE}">f</text>')
            parts.append(f'<line x1="{x+106}" y1="{iy-2}" x2="{x+146}" y2="{iy-2}" stroke="{SLATE}" stroke-width="2.2"/>')
        elif idx == 1:
            parts.append(f'<path d="M {x+20},{iy-16} L {x+52},{iy-16} C {x+70},{iy-16} {x+70},{iy+6} {x+52},{iy+6} C {x+36},{iy+6} {x+36},{iy+24} {x+56},{iy+24} L {x+104},{iy+24}" fill="none" stroke="{COBALT}" stroke-width="2.3"/>')
            parts.append(f'<circle cx="{x+132}" cy="{iy-6}" r="14" fill="none" stroke="{SIENNA}" stroke-width="2" stroke-dasharray="3,2"/>')
            parts.append(f'<text x="{x+132}" y="{iy+20}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.4" fill="{MUTED}">circle</text>')
        elif idx == 2:
            parts.append(f'<line x1="{x+22}" y1="{iy}" x2="{x+56}" y2="{iy}" stroke="{SLATE}" stroke-width="2.2"/>')
            parts.append(f'<circle cx="{x+56}" cy="{iy}" r="4.5" fill="{SLATE}"/>')
            parts.append(f'<path d="M {x+56},{iy} C {x+76},{iy} {x+76},{iy-20} {x+104},{iy-20}" fill="none" stroke="{SLATE}" stroke-width="2.2"/>')
            parts.append(f'<path d="M {x+56},{iy} C {x+76},{iy} {x+76},{iy+20} {x+104},{iy+20}" fill="none" stroke="{SLATE}" stroke-width="2.2"/>')
            parts.append(f'<line x1="{x+118}" y1="{iy+20}" x2="{x+142}" y2="{iy+20}" stroke="{SLATE}" stroke-width="2"/>')
            parts.append(f'<circle cx="{x+142}" cy="{iy+20}" r="4" fill="white" stroke="{SIENNA}" stroke-width="2"/>')
            parts.append(f'<text x="{x+56}" y="{iy-14}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="11" fill="{COBALT}">Δ</text>')
            parts.append(f'<text x="{x+142}" y="{iy+8}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="{SIENNA}">!</text>')
        else:
            parts.append(f'<path d="M {x+20},{iy-18} Q {x+44},{iy-18} {x+58},{iy}" fill="none" stroke="{SIENNA}" stroke-width="2.2"/>')
            parts.append(f'<path d="M {x+20},{iy+18} Q {x+44},{iy+18} {x+58},{iy}" fill="none" stroke="{SIENNA}" stroke-width="2.2"/>')
            parts.append(f'<path d="M {x+58},{iy} Q {x+72},{iy-18} {x+98},{iy-18}" fill="none" stroke="{SIENNA}" stroke-width="2.2"/>')
            parts.append(f'<path d="M {x+58},{iy} Q {x+72},{iy+18} {x+98},{iy+18}" fill="none" stroke="{SIENNA}" stroke-width="2.2"/>')
            parts.append(f'<circle cx="{x+58}" cy="{iy}" r="6.5" fill="{SIENNA}"/>')
            parts.append(f'<circle cx="{x+132}" cy="{iy}" r="5.5" fill="white" stroke="{SIENNA}" stroke-width="2"/>')
            parts.append(f'<text x="{x+132}" y="{iy+20}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.4" fill="{MUTED}">scalar</text>')

        lines = desc.split("\n")
        parts.append(f'<text x="{x+cw/2}" y="{y+124}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="600" fill="{INK}">{lines[0]}</text>')
        parts.append(f'<text x="{x+cw/2}" y="{y+139}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.7" fill="{MUTED}">{lines[1]}</text>')

    parts.append(f'<rect x="12" y="196" width="696" height="56" rx="5" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.2"/>')
    parts.append(f'<text x="24" y="213" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="{SIENNA}">THE SHARP CLIFF — BEYOND ONE EXACT FREE MEDIUM, RECOGNITION BECOMES UNDECIDABLE:</text>')
    parts.append(f'<text x="24" y="230" font-family="{FONT_SANS}" font-size="8.2" fill="{INK}">• Replacing primitives  ·  Faithful gluing of finite monoids  ·  Opaque macro bases  ·  Single relational wire alphabet</text>')
    parts.append(f'<text x="24" y="244" font-family="{FONT_SANS}" font-size="8.2" fill="{INK}">• Global multi-pane faithfulness (co-r.e.-hard)  ·  Finite observation briefs (r.e.-complete)  —  yet finite operation tables decide BOTH!</text>')
    write_svg("fig07_wiring_media_spectrum.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 8: MLL Switching Trap + Common-Sheet Genus vs Marked Strips
# ---------------------------------------------------------------------------
def fig08_proof_surfaces_and_mll() -> None:
    w, h = 720, 245
    parts = [
        f'<rect x="6" y="6" width="352" height="233" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">A. MLL Switching Trap:  (p ⊗ p⊥),  (p ⅋ p⊥)</text>',
        f'<text x="18" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Every switching of ⅋ keeps one incoming edge; result must be a tree</text>',
    ]
    lx1, lx2, lx3, lx4 = 38, 92, 134, 188
    yt, yl = 158, 112
    parts.append(f'<path d="M {lx1},{yl-10} C {lx1},{yl-42} {lx2},{yl-42} {lx2},{yl-10}" fill="none" stroke="{SIENNA}" stroke-width="2.4" stroke-dasharray="5,3"/>')
    parts.append(f'<path d="M {lx3},{yl-10} C {lx3},{yl-42} {lx4},{yl-42} {lx4},{yl-10}" fill="none" stroke="{SIENNA}" stroke-width="2.4" stroke-dasharray="5,3"/>')
    parts.append(f'<line x1="{lx1}" y1="{yl+10}" x2="{(lx1+lx2)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{lx2}" y1="{yl+10}" x2="{(lx1+lx2)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{lx3}" y1="{yl+10}" x2="{(lx3+lx4)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{lx4}" y1="{yl+10}" x2="{(lx3+lx4)/2}" y2="{yt-11}" stroke="{GRID}" stroke-width="1.6" stroke-dasharray="3,2"/>')
    for x, lbl in [(lx1, "p"), (lx2, "p⊥"), (lx3, "p"), (lx4, "p⊥")]:
        parts.append(f'<circle cx="{x}" cy="{yl}" r="10" fill="white" stroke="{SLATE}" stroke-width="1.4"/>')
        parts.append(f'<text x="{x}" y="{yl+3.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SLATE}">{lbl}</text>')
    parts.append(f'<circle cx="{(lx1+lx2)/2}" cy="{yt}" r="11" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.5"/>')
    parts.append(f'<text x="{(lx1+lx2)/2}" y="{yt+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{SIENNA}">⊗</text>')
    parts.append(f'<circle cx="{(lx3+lx4)/2}" cy="{yt}" r="11" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{(lx3+lx4)/2}" y="{yt+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{SLATE}">⅋</text>')
    parts.append(f'<text x="113" y="196" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SIENNA}">Local link: CYCLE at ⊗!</text>')
    parts.append(f'<text x="113" y="210" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">Hint editor must withhold it</text>')

    rx1, rx2, rx3, rx4 = 220, 260, 296, 336
    parts.append(f'<path d="M {rx1},{yl-10} C {rx1},{yl-56} {rx4},{yl-56} {rx4},{yl-10}" fill="none" stroke="{SAGE}" stroke-width="2.4"/>')
    parts.append(f'<path d="M {rx2},{yl-10} C {rx2},{yl-34} {rx3},{yl-34} {rx3},{yl-10}" fill="none" stroke="{SAGE}" stroke-width="2.4"/>')
    parts.append(f'<line x1="{rx1}" y1="{yl+10}" x2="{(rx1+rx2)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{rx2}" y1="{yl+10}" x2="{(rx1+rx2)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{rx3}" y1="{yl+10}" x2="{(rx3+rx4)/2}" y2="{yt-11}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{rx4}" y1="{yl+10}" x2="{(rx3+rx4)/2}" y2="{yt-11}" stroke="{GRID}" stroke-width="1.5" stroke-dasharray="3,2"/>')
    for x, lbl in [(rx1, "p"), (rx2, "p⊥"), (rx3, "p"), (rx4, "p⊥")]:
        parts.append(f'<circle cx="{x}" cy="{yl}" r="9.5" fill="white" stroke="{SLATE}" stroke-width="1.4"/>')
        parts.append(f'<text x="{x}" y="{yl+3.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10" font-style="italic" fill="{SLATE}">{lbl}</text>')
    parts.append(f'<circle cx="{(rx1+rx2)/2}" cy="{yt}" r="10.5" fill="{SAGE_SOFT}" stroke="{SAGE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{(rx1+rx2)/2}" y="{yt+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{SAGE}">⊗</text>')
    parts.append(f'<circle cx="{(rx3+rx4)/2}" cy="{yt}" r="10.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{(rx3+rx4)/2}" y="{yt+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10.5" font-weight="700" fill="{SLATE}">⅋</text>')
    parts.append(f'<text x="278" y="196" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SAGE}">Cross link: TREE in</text>')
    parts.append(f'<text x="278" y="210" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">both ⅋ switchings</text>')

    parts.append(f'<rect x="370" y="6" width="344" height="233" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="382" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">B. Common Sheet Genus vs. Marked Strips</text>')
    parts.append(f'<text x="382" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Alternating endpoints on one circle force handle genus g = ½ rank₂(K_L)</text>')

    cx, cy, cr = 456, 126, 50
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="white" stroke="{SLATE}" stroke-width="1.6"/>')
    angs = [-3*math.pi/4, -math.pi/4, math.pi/4, 3*math.pi/4]
    p_circ = [(cx + cr * math.cos(a), cy + cr * math.sin(a)) for a in angs]
    parts.append(f'<line x1="{p_circ[0][0]:.1f}" y1="{p_circ[0][1]:.1f}" x2="{p_circ[2][0]:.1f}" y2="{p_circ[2][1]:.1f}" stroke="{SIENNA}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{p_circ[1][0]:.1f}" y1="{p_circ[1][1]:.1f}" x2="{p_circ[3][0]:.1f}" y2="{p_circ[3][1]:.1f}" stroke="{COBALT}" stroke-width="2.5"/>')
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.2" stroke-dasharray="2,2"/>')
    parts.append(f'<text x="{cx}" y="{cy+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8" font-weight="700" fill="{SIENNA}">g≥1</text>')
    for (px, py) in p_circ:
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{SLATE}"/>')
    parts.append(f'<text x="{p_circ[0][0]-10:.1f}" y="{p_circ[0][1]-6:.1f}" text-anchor="end" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{SIENNA}">1</text>')
    parts.append(f'<text x="{p_circ[1][0]+10:.1f}" y="{p_circ[1][1]-6:.1f}" text-anchor="start" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{COBALT}">2</text>')
    parts.append(f'<text x="{p_circ[2][0]+10:.1f}" y="{p_circ[2][1]+11:.1f}" text-anchor="start" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{SIENNA}">1⊥</text>')
    parts.append(f'<text x="{p_circ[3][0]-10:.1f}" y="{p_circ[3][1]+11:.1f}" text-anchor="end" font-family="{FONT_SANS}" font-size="8.5" font-weight="600" fill="{COBALT}">2⊥</text>')
    parts.append(f'<text x="{cx}" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SIENNA}">One sheet: g(L) ≤ ⌊n/2⌋</text>')
    parts.append(f'<text x="{cx}" y="214" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">Genus adds; swap² ≠ id</text>')

    sx0, sx1, sx2 = 556, 616, 676
    sy1, sy2 = 96, 152
    parts.append(f'<rect x="{sx0}" y="{sy1-11}" width="{sx1-sx0}" height="22" rx="2" fill="{COBALT_SOFT}" stroke="{COBALT}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{sx1+6}" y="{sy1-11}" width="{sx2-sx1-6}" height="22" rx="2" fill="{SAGE_SOFT}" stroke="{SAGE}" stroke-width="1.5"/>')
    parts.append(f'<rect x="{sx0}" y="{sy2-11}" width="{sx2-sx0}" height="22" rx="2" fill="{COBALT_SOFT}" stroke="{COBALT}" stroke-width="1.5"/>')
    parts.append(f'<line x1="{sx1+3}" y1="{sy1-18}" x2="{sx1+3}" y2="{sy1+18}" stroke="{SIENNA}" stroke-width="1.4" stroke-dasharray="3,2"/>')
    parts.append(f'<text x="{sx1+3}" y="{sy1-22}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" font-weight="700" fill="{SIENNA}">glue B</text>')
    parts.append(f'<text x="{(sx0+sx2)/2}" y="{sy2+3}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="600" fill="{COBALT}">fused strip = cut-free</text>')
    parts.append(f'<text x="{(sx0+sx2)/2}" y="200" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SAGE}">Marked strips (5D isotopy)</text>')
    parts.append(f'<text x="{(sx0+sx2)/2}" y="214" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">Cut = literal port gluing</text>')
    write_svg("fig08_proof_surfaces_and_mll.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 9: Formal Concept Lattice + 3-Bit Even-Parity Shared Witnesses
# ---------------------------------------------------------------------------
def fig09_concepts_and_parity() -> None:
    w, h = 720, 245
    parts = [
        f'<rect x="6" y="6" width="356" height="233" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">A. Derived Concept Lattice from Incidence</text>',
    ]
    tx, ty = 22, 62
    parts.append(f'<text x="{tx+45}" y="{ty-12}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="600" fill="{MUTED}">Input table</text>')
    cols = ["", "p", "q"]
    rows_tbl = [("a", "×", ""), ("b", "×", "×"), ("c", "", "×")]
    cw, rh = 30, 24
    for j, c in enumerate(cols):
        parts.append(f'<rect x="{tx+j*cw}" y="{ty}" width="{cw}" height="{rh}" fill="{STONE}" stroke="{GRID}" stroke-width="0.9"/>')
        parts.append(f'<text x="{tx+j*cw+cw/2}" y="{ty+15}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" font-weight="700" fill="{SLATE}">{c}</text>')
    for i, rdata in enumerate(rows_tbl):
        ry = ty + (i + 1) * rh
        for j, val in enumerate(rdata):
            parts.append(f'<rect x="{tx+j*cw}" y="{ry}" width="{cw}" height="{rh}" fill="white" stroke="{GRID}" stroke-width="0.9"/>')
            col_txt = SLATE if j == 0 else COBALT
            parts.append(f'<text x="{tx+j*cw+cw/2}" y="{ry+16}" text-anchor="middle" font-family="{FONT_SANS}" font-size="10" font-weight="700" fill="{col_txt}">{val}</text>')
    parts.append(f'<line x1="120" y1="118" x2="148" y2="118" stroke="{COBALT}" stroke-width="1.8" marker-end="url(#arrow-cobalt)"/>')
    parts.append(f'<text x="134" y="109" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.4" font-weight="600" fill="{COBALT}">Galois</text>')

    lx, ly = 252, 128
    lnodes = [
        (lx, ly - 58, "{a,b,c} | ∅", SLATE),
        (lx - 66, ly, "{a,b} | {p}", COBALT),
        (lx + 66, ly, "{b,c} | {q}", SAGE),
        (lx, ly + 58, "{b} | {p,q}", SIENNA),
    ]
    for u, v in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        parts.append(f'<line x1="{lnodes[u][0]}" y1="{lnodes[u][1]}" x2="{lnodes[v][0]}" y2="{lnodes[v][1]}" stroke="{SLATE}" stroke-width="1.5"/>')
    for nx, ny, lbl, col in lnodes:
        parts.append(f'<rect x="{nx-42}" y="{ny-12}" width="84" height="24" rx="12" fill="white" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<text x="{nx}" y="{ny+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{col}">{lbl}</text>')
    parts.append(f'<text x="184" y="226" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" fill="{MUTED}">Object inclusion reverses attribute inclusion (dual membership views)</text>')

    parts.append(f'<rect x="374" y="6" width="340" height="233" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="386" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">B. Even Parity: Why Pairwise Links Fail</text>')
    parts.append(f'<text x="386" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Allowed triples: 000, 011, 101, 110 — every pair allows all 4 bits</text>')

    p1, p2, p3 = (446, 76), (398, 152), (494, 152)
    parts.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{SAGE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{p2[0]}" y1="{p2[1]}" x2="{p3[0]}" y2="{p3[1]}" stroke="{SAGE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{p3[0]}" y1="{p3[1]}" x2="{p1[0]}" y2="{p1[1]}" stroke="{SAGE}" stroke-width="1.8"/>')
    for (px, py), lbl in [(p1, "b₁=0"), (p2, "b₂=0"), (p3, "b₃=1")]:
        parts.append(f'<rect x="{px-21}" y="{py-11}" width="42" height="22" rx="4" fill="white" stroke="{SIENNA}" stroke-width="1.5"/>')
        parts.append(f'<text x="{px}" y="{py+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{SIENNA}">{lbl}</text>')
    parts.append(f'<text x="446" y="185" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" font-weight="700" fill="{SIENNA}">False triple 001 passes</text>')
    parts.append(f'<text x="446" y="198" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">all 3 pairwise panels!</text>')

    wx = 614
    w_nodes = [(wx - 45, 76, "000"), (wx - 15, 76, "011"), (wx + 15, 76, "101"), (wx + 45, 76, "110")]
    b_nodes = [(wx - 44, 152, "b₁"), (wx, 152, "b₂"), (wx + 44, 152, "b₃")]
    for wxn, wyn, _ in w_nodes:
        for bxn, byn, _ in b_nodes:
            parts.append(f'<line x1="{wxn}" y1="{wyn+9}" x2="{bxn}" y2="{byn-11}" stroke="{GRID}" stroke-width="1.1"/>')
    for bxn, byn, _ in b_nodes:
        parts.append(f'<line x1="{w_nodes[1][0]}" y1="{w_nodes[1][1]+9}" x2="{bxn}" y2="{byn-11}" stroke="{COBALT}" stroke-width="1.6"/>')
    for idx, (wxn, wyn, lbl) in enumerate(w_nodes):
        col = COBALT if idx == 1 else SLATE
        parts.append(f'<rect x="{wxn-13}" y="{wyn-9}" width="26" height="18" rx="3" fill="white" stroke="{col}" stroke-width="1.4"/>')
        parts.append(f'<text x="{wxn}" y="{wyn+3}" text-anchor="middle" font-family="{FONT_MONO}" font-size="7.4" font-weight="700" fill="{col}">{lbl}</text>')
    for bxn, byn, lbl in b_nodes:
        parts.append(f'<circle cx="{bxn}" cy="{byn}" r="11" fill="white" stroke="{COBALT}" stroke-width="1.6"/>')
        parts.append(f'<text x="{bxn}" y="{byn+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="700" fill="{SLATE}">{lbl}</text>')
    parts.append(f'<text x="614" y="185" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" font-weight="700" fill="{SAGE}">Exact with 4 witnesses</text>')
    parts.append(f'<text x="614" y="198" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">(necessary &amp; sufficient)</text>')
    parts.append(f'<text x="544" y="226" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" fill="{MUTED}">Join-of-projections test · also forbids independent cuts</text>')
    write_svg("fig09_concepts_and_parity.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 10: Vertex Merge Ghost Route + Binary-Plane XOR Pins
# ---------------------------------------------------------------------------
def fig10_vertex_merge_and_xor() -> None:
    w, h = 720, 232
    parts = [
        f'<rect x="6" y="6" width="356" height="220" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">A. Vertex Merge Invents a Ghost Trace</text>',
        f'<text x="22" y="50" font-family="{FONT_SANS}" font-size="8.2" font-weight="600" fill="{MUTED}">Before merge (no route x → y):</text>',
    ]
    ox1, ox2, ox3, ox4, oy = 38, 124, 212, 298, 76
    parts.append(f'<line x1="{ox1+11}" y1="{oy}" x2="{ox2-12}" y2="{oy}" stroke="{COBALT}" stroke-width="2" marker-end="url(#arrow-cobalt)"/>')
    parts.append(f'<line x1="{ox3+11}" y1="{oy}" x2="{ox4-12}" y2="{oy}" stroke="{SAGE}" stroke-width="2" marker-end="url(#arrow-sage)"/>')
    parts.append(f'<text x="{(ox1+ox2)/2}" y="{oy-8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{COBALT}">a</text>')
    parts.append(f'<text x="{(ox3+ox4)/2}" y="{oy-8}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SAGE}">b</text>')
    for x, lbl in [(ox1, "x"), (ox2, "u"), (ox3, "v"), (ox4, "y")]:
        parts.append(f'<circle cx="{x}" cy="{oy}" r="10.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
        parts.append(f'<text x="{x}" y="{oy+3.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SLATE}">{lbl}</text>')

    parts.append(f'<text x="22" y="122" font-family="{FONT_SANS}" font-size="8.2" font-weight="600" fill="{SIENNA}">After merging u and v (false trace ab appears):</text>')
    my = 158
    mx1, mx2, mx3 = 52, 168, 284
    parts.append(f'<line x1="{mx1+11}" y1="{my}" x2="{mx2-16}" y2="{my}" stroke="{SIENNA}" stroke-width="2.2" marker-end="url(#arrow-sienna)"/>')
    parts.append(f'<line x1="{mx2+16}" y1="{my}" x2="{mx3-12}" y2="{my}" stroke="{SIENNA}" stroke-width="2.2" marker-end="url(#arrow-sienna)"/>')
    parts.append(f'<text x="{(mx1+mx2)/2}" y="{my-9}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SIENNA}">a</text>')
    parts.append(f'<text x="{(mx2+mx3)/2}" y="{my-9}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SIENNA}">b</text>')
    parts.append(f'<circle cx="{mx1}" cy="{my}" r="10.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{mx1}" y="{my+3.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SLATE}">x</text>')
    parts.append(f'<rect x="{mx2-16}" y="{my-12}" width="32" height="24" rx="12" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.8"/>')
    parts.append(f'<text x="{mx2}" y="{my+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="{SIENNA}">u=v</text>')
    parts.append(f'<circle cx="{mx3}" cy="{my}" r="10.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
    parts.append(f'<text x="{mx3}" y="{my+3.5}" text-anchor="middle" font-family="{FONT_SERIF}" font-size="10.5" font-style="italic" fill="{SLATE}">y</text>')
    parts.append(f'<text x="184" y="206" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" fill="{MUTED}">Subset-pair BFS returns shortest false word (here "ab")</text>')

    parts.append(f'<rect x="374" y="6" width="340" height="220" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="386" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">B. Binary-Plane XOR Pins Under Compression</text>')
    parts.append(f'<text x="386" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">State (a, b) ∈ 𝔽₂² with derived reading c = a XOR b</text>')

    dials = [(426, 98, "a = 1", COBALT, 76), (522, 98, "b = 1", COBALT, 76), (636, 98, "c = a⊕b = 1", SIENNA, 96)]
    for dx, dy, lbl, col, bw in dials:
        parts.append(f'<rect x="{dx-bw/2}" y="{dy-20}" width="{bw}" height="40" rx="5" fill="white" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'<text x="{dx}" y="{dy+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.2" font-weight="700" fill="{col}">{lbl}</text>')
    parts.append(f'<path d="M 426,75 Q 474,54 522,75" fill="none" stroke="{SAGE}" stroke-width="1.4"/>')
    parts.append(f'<text x="474" y="61" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.5" font-weight="600" fill="{SAGE}">pair OK</text>')
    parts.append(f'<path d="M 522,75 Q 579,54 636,75" fill="none" stroke="{SAGE}" stroke-width="1.4"/>')
    parts.append(f'<text x="579" y="61" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.5" font-weight="600" fill="{SAGE}">pair OK</text>')

    parts.append(f'<rect x="392" y="138" width="304" height="68" rx="4" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.1"/>')
    parts.append(f'<text x="404" y="156" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{SIENNA}">Minimal 3-pin odd-dependency certificate:</text>')
    parts.append(f'<text x="404" y="173" font-family="{FONT_MONO}" font-size="8.3" fill="{SLATE}">(a) + (b) + (a ⊕ b) = 0,   but   1 + 1 + 1 = 1 (mod 2)</text>')
    parts.append(f'<text x="404" y="191" font-family="{FONT_SANS}" font-size="7.9" fill="{INK}">Compressing to basis (a, b) keeps this conflict iff c-pins stay equations.</text>')
    write_svg("fig10_vertex_merge_and_xor.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 11: Repaint Locality vs Hamming Sensitivity
# ---------------------------------------------------------------------------
def fig11_repaint_locality() -> None:
    w, h = 720, 260
    parts = [
        f'<rect x="6" y="6" width="708" height="106" rx="5" fill="{SIENNA_SOFT}" fill-opacity="0.38" stroke="{SIENNA}" stroke-width="1.2"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.6" font-weight="700" fill="{SIENNA}">1. Prefix-XOR Cascade:  Flipping bit 1 repaints ALL n stored cells</text>',
    ]
    bits_in = ["0→1", "1", "0", "1", "1", "0", "1", "0"]
    bits_out = ["0→1", "1→0", "1→0", "0→1", "1→0", "1→0", "0→1", "0→1"]
    for i in range(8):
        bx = 104 + i * 72
        col_in = SIENNA if i == 0 else SLATE
        fill_in = SIENNA_SOFT if i == 0 else "white"
        parts.append(f'<rect x="{bx}" y="34" width="54" height="22" rx="3" fill="{fill_in}" stroke="{col_in}" stroke-width="1.3"/>')
        parts.append(f'<text x="{bx+27}" y="49" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{col_in}">{bits_in[i]}</text>')
        parts.append(f'<rect x="{bx}" y="72" width="54" height="22" rx="3" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.3"/>')
        parts.append(f'<text x="{bx+27}" y="87" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{SIENNA}">{bits_out[i]}</text>')
        if i < 7:
            parts.append(f'<line x1="{bx+54}" y1="83" x2="{bx+72}" y2="83" stroke="{SIENNA}" stroke-width="1.2" marker-end="url(#arrow-sienna)"/>')
    parts.append(f'<text x="18" y="49" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SLATE}">Visible edit:</text>')
    parts.append(f'<text x="18" y="87" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SIENNA}">Stored track:</text>')

    parts.append(f'<rect x="6" y="124" width="708" height="128" rx="5" fill="{COBALT_SOFT}" fill-opacity="0.38" stroke="{COBALT}" stroke-width="1.2"/>')
    parts.append(f'<text x="18" y="143" font-family="{FONT_SANS}" font-size="9.6" font-weight="700" fill="{COBALT}">2. First-Bit-to-Last-Site:  Hamming count = 1, yet spatial radius = n − 1</text>')
    for i in range(8):
        bx = 104 + i * 72
        col_in = COBALT if i == 0 else SLATE
        fill_in = COBALT_SOFT if i == 0 else "white"
        lbl_in = "0→1" if i == 0 else bits_in[i]
        parts.append(f'<rect x="{bx}" y="154" width="54" height="22" rx="3" fill="{fill_in}" stroke="{col_in}" stroke-width="1.3"/>')
        parts.append(f'<text x="{bx+27}" y="169" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{col_in}">{lbl_in}</text>')
        col_out = SIENNA if i == 7 else MUTED
        fill_out = SIENNA_SOFT if i == 7 else "white"
        lbl_out = "0→1" if i == 7 else "0"
        parts.append(f'<rect x="{bx}" y="216" width="54" height="22" rx="3" fill="{fill_out}" stroke="{col_out}" stroke-width="1.3"/>')
        parts.append(f'<text x="{bx+27}" y="231" text-anchor="middle" font-family="{FONT_MONO}" font-size="8.8" font-weight="700" fill="{col_out}">{lbl_out}</text>')
    parts.append(f'<path d="M 131,176 L 131,196 L 635,196 L 635,214" fill="none" stroke="{SIENNA}" stroke-width="1.8" stroke-dasharray="5,3" marker-end="url(#arrow-sienna)"/>')
    parts.append(f'<rect x="202" y="186" width="362" height="19" rx="9" fill="white" stroke="{SIENNA}" stroke-opacity="0.4" stroke-width="0.9"/>')
    parts.append(f'<text x="383" y="198.5" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" font-weight="700" fill="{SIENNA}">Only 1 cell changes (bounded Hamming), yet arbitrarily far away (unbounded radius)</text>')
    parts.append(f'<text x="18" y="169" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{SLATE}">Input edit:</text>')
    parts.append(f'<text x="18" y="231" font-family="{FONT_SANS}" font-size="8.3" font-weight="600" fill="{COBALT}">Display:</text>')
    write_svg("fig11_repaint_locality.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 12: Continuous Dragging — Two Rods & Double Cover
# ---------------------------------------------------------------------------
def fig12_dragging_singularities() -> None:
    w, h = 720, 246
    parts = [
        f'<rect x="6" y="6" width="356" height="234" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">A. Two Unit Rods Meeting at Full Extension</text>',
        f'<text x="18" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Elbow (r/2, ±√(1−r²/4)) merges at r = 2; 1 saved sign bit restores either</text>',
    ]
    ox, oy, scale = 52, 134, 96.0
    parts.append(f'<line x1="{ox+scale}" y1="{oy}" x2="{ox+2*scale}" y2="{oy}" stroke="{GRID}" stroke-width="6" stroke-linecap="round"/>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox+2*scale+24}" y2="{oy}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3,3"/>')
    r_val = 1.44
    ex = ox + (r_val / 2) * scale
    ey_off = math.sqrt(1 - (r_val / 2) ** 2) * scale
    px = ox + r_val * scale
    parts.append(f'<polyline points="{ox},{oy} {ex:.1f},{oy-ey_off:.1f} {px:.1f},{oy}" fill="none" stroke="{COBALT}" stroke-width="2.5" stroke-linejoin="round"/>')
    parts.append(f'<polyline points="{ox},{oy} {ex:.1f},{oy+ey_off:.1f} {px:.1f},{oy}" fill="none" stroke="{SIENNA}" stroke-width="2.3" stroke-dasharray="6,4" stroke-linejoin="round"/>')
    parts.append(f'<circle cx="{ox+2*scale}" cy="{oy}" r="5.2" fill="{AMBER_SOFT}" stroke="{AMBER}" stroke-width="2"/>')
    parts.append(f'<text x="{ox+2*scale}" y="{oy-13}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" font-weight="700" fill="{AMBER}">r = 2 (merger)</text>')
    parts.append(f'<circle cx="{ox}" cy="{oy}" r="4.8" fill="{SLATE}"/>')
    parts.append(f'<circle cx="{ex:.1f}" cy="{oy-ey_off:.1f}" r="4.6" fill="{COBALT}"/>')
    parts.append(f'<circle cx="{ex:.1f}" cy="{oy+ey_off:.1f}" r="4.6" fill="{SIENNA}"/>')
    parts.append(f'<circle cx="{px:.1f}" cy="{oy}" r="5" fill="white" stroke="{SLATE}" stroke-width="2"/>')
    parts.append(f'<text x="{ex+10:.1f}" y="{oy-ey_off+2:.1f}" font-family="{FONT_SANS}" font-size="8.3" font-weight="700" fill="{COBALT}">elbow +</text>')
    parts.append(f'<text x="{ex+10:.1f}" y="{oy+ey_off+5:.1f}" font-family="{FONT_SANS}" font-size="8.3" font-weight="700" fill="{SIENNA}">elbow −</text>')
    parts.append(f'<text x="{ox}" y="{oy+18}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" fill="{MUTED}">pivot (0,0)</text>')
    parts.append(f'<text x="{px+4:.1f}" y="{oy+18}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.9" font-weight="600" fill="{SLATE}">handle (r,0)</text>')
    parts.append(f'<text x="184" y="229" text-anchor="middle" font-family="{FONT_SANS}" font-size="8" font-weight="600" fill="{SAGE}">2-sheet cover suffices (optimal by surface-cover ILP)</text>')

    parts.append(f'<rect x="374" y="6" width="340" height="234" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="386" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">B. Half-Turn Swaps Two Unnamed Points</text>')
    parts.append(f'<text x="386" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Closed loop in unordered space exchanges handles ⇒ 2 stateless modes</text>')
    cx, cy, cr = 468, 130, 48
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{cr}" fill="none" stroke="{GRID}" stroke-width="1.3" stroke-dasharray="4,3"/>')
    parts.append(f'<path d="M {cx-cr+4},{cy-14} A {cr},{cr} 0 0 1 {cx+cr-4},{cy-14}" fill="none" stroke="{COBALT}" stroke-width="2" marker-end="url(#arrow-cobalt)"/>')
    parts.append(f'<path d="M {cx+cr-4},{cy+14} A {cr},{cr} 0 0 1 {cx-cr+4},{cy+14}" fill="none" stroke="{SIENNA}" stroke-width="2" marker-end="url(#arrow-sienna)"/>')
    parts.append(f'<circle cx="{cx-cr}" cy="{cy}" r="11" fill="{COBALT_SOFT}" stroke="{COBALT}" stroke-width="2"/>')
    parts.append(f'<text x="{cx-cr}" y="{cy+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{COBALT}">A</text>')
    parts.append(f'<circle cx="{cx+cr}" cy="{cy}" r="11" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="2"/>')
    parts.append(f'<text x="{cx+cr}" y="{cy+4}" text-anchor="middle" font-family="{FONT_SANS}" font-size="9.5" font-weight="700" fill="{SIENNA}">B</text>')
    parts.append(f'<text x="{cx}" y="{cy+3}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.4" font-weight="600" fill="{MUTED}">180° loop</text>')
    parts.append(f'<text x="{cx}" y="202" text-anchor="middle" font-family="{FONT_SANS}" font-size="8" font-weight="600" fill="{SIENNA}">2d = 1 impossible</text>')
    parts.append(f'<text x="{cx}" y="216" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">No global section</text>')

    mx = 556
    parts.append(f'<rect x="{mx}" y="68" width="144" height="58" rx="4" fill="white" stroke="{COBALT}" stroke-width="1.2"/>')
    parts.append(f'<text x="{mx+10}" y="85" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="{COBALT}">Mode 1:  x₁ ≠ x₂</text>')
    parts.append(f'<text x="{mx+10}" y="101" font-family="{FONT_SANS}" font-size="8.1" fill="{INK}">Name left point A,</text>')
    parts.append(f'<text x="{mx+10}" y="114" font-family="{FONT_SANS}" font-size="8.1" fill="{INK}">right point B</text>')
    parts.append(f'<rect x="{mx}" y="138" width="144" height="58" rx="4" fill="white" stroke="{SAGE}" stroke-width="1.2"/>')
    parts.append(f'<text x="{mx+10}" y="155" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="{SAGE}">Mode 2:  y₁ ≠ y₂</text>')
    parts.append(f'<text x="{mx+10}" y="171" font-family="{FONT_SANS}" font-size="8.1" fill="{INK}">Name lower point A,</text>')
    parts.append(f'<text x="{mx+10}" y="184" font-family="{FONT_SANS}" font-size="8.1" fill="{INK}">upper point B</text>')
    parts.append(f'<text x="{mx+72}" y="216" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.8" fill="{MUTED}">Every distinct pair covered</text>')
    write_svg("fig12_dragging_singularities.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 13: Planar Springs Minor Obstruction + OR-Tree Pins
# ---------------------------------------------------------------------------
def fig13_planar_springs_and_pins() -> None:
    w, h = 720, 240
    parts = [
        f'<rect x="6" y="6" width="356" height="228" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>',
        f'<text x="18" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">A. Planar Spring Realizability (Circular Minor Test)</text>',
    ]
    cx1, cy1, cr = 96, 122, 46
    parts.append(f'<circle cx="{cx1}" cy="{cy1}" r="{cr}" fill="white" stroke="{GRID}" stroke-width="1.2"/>')
    sq1 = [(cx1-32, cy1-32), (cx1+32, cy1-32), (cx1+32, cy1+32), (cx1-32, cy1+32)]
    for i in range(4):
        parts.append(f'<line x1="{sq1[i][0]}" y1="{sq1[i][1]}" x2="{sq1[(i+1)%4][0]}" y2="{sq1[(i+1)%4][1]}" stroke="{MUTED}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{sq1[0][0]}" y1="{sq1[0][1]}" x2="{sq1[2][0]}" y2="{sq1[2][1]}" stroke="{SIENNA}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{sq1[1][0]}" y1="{sq1[1][1]}" x2="{sq1[3][0]}" y2="{sq1[3][1]}" stroke="{SIENNA}" stroke-width="2.5"/>')
    for idx, (px, py) in enumerate(sq1, 1):
        parts.append(f'<circle cx="{px}" cy="{py}" r="8.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
        parts.append(f'<text x="{px}" y="{py+3}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{SLATE}">{idx}</text>')
    parts.append(f'<text x="{cx1}" y="192" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SIENNA}">det A[{1,2},{4,3}] = −3/4</text>')
    parts.append(f'<text x="{cx1}" y="206" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">Impossible in ANY disk</text>')

    cx2, cy2 = 266, 122
    parts.append(f'<circle cx="{cx2}" cy="{cy2}" r="{cr}" fill="white" stroke="{GRID}" stroke-width="1.2"/>')
    sq2 = [(cx2-32, cy2-32), (cx2+32, cy2-32), (cx2+32, cy2+32), (cx2-32, cy2+32)]
    for px, py in sq2:
        parts.append(f'<line x1="{cx2}" y1="{cy2}" x2="{px}" y2="{py}" stroke="{SAGE}" stroke-width="2.3"/>')
    parts.append(f'<circle cx="{cx2}" cy="{cy2}" r="7" fill="{SAGE_SOFT}" stroke="{SAGE}" stroke-width="2"/>')
    for idx, (px, py) in enumerate(sq2, 1):
        parts.append(f'<circle cx="{px}" cy="{py}" r="8.5" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
        parts.append(f'<text x="{px}" y="{py+3}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{SLATE}">{idx}</text>')
    parts.append(f'<text x="{cx2}" y="192" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.2" font-weight="700" fill="{SAGE}">1 hidden slider ⇒ k = ¼</text>')
    parts.append(f'<text x="{cx2}" y="206" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" fill="{MUTED}">All pairs coupled, planar!</text>')

    parts.append(f'<rect x="374" y="6" width="340" height="228" rx="5" fill="{LIGHT_BG}" stroke="{GRID}" stroke-width="1"/>')
    parts.append(f'<text x="386" y="25" font-family="{FONT_SANS}" font-size="9.8" font-weight="700" fill="{SLATE}">B. OR-Tree Minimal Conflict of Size n + 1</text>')
    parts.append(f'<text x="386" y="39" font-family="{FONT_SANS}" font-size="8.1" fill="{MUTED}">Dropping ANY single pin restores a valid assignment (no NU polymorphism)</text>')

    root = (544, 72)
    mids = [(472, 120), (616, 120)]
    lvs = [(432, 174), (512, 174), (576, 174), (656, 174)]
    for m in mids:
        parts.append(f'<line x1="{root[0]}" y1="{root[1]+12}" x2="{m[0]}" y2="{m[1]-12}" stroke="{SLATE}" stroke-width="1.8"/>')
    parts.append(f'<line x1="{mids[0][0]}" y1="{mids[0][1]+12}" x2="{lvs[0][0]}" y2="{lvs[0][1]-11}" stroke="{SLATE}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{mids[0][0]}" y1="{mids[0][1]+12}" x2="{lvs[1][0]}" y2="{lvs[1][1]-11}" stroke="{SLATE}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{mids[1][0]}" y1="{mids[1][1]+12}" x2="{lvs[2][0]}" y2="{lvs[2][1]-11}" stroke="{SLATE}" stroke-width="1.6"/>')
    parts.append(f'<line x1="{mids[1][0]}" y1="{mids[1][1]+12}" x2="{lvs[3][0]}" y2="{lvs[3][1]-11}" stroke="{SLATE}" stroke-width="1.6"/>')
    parts.append(f'<rect x="{root[0]-22}" y="{root[1]-12}" width="44" height="24" rx="12" fill="{SIENNA_SOFT}" stroke="{SIENNA}" stroke-width="1.8"/>')
    parts.append(f'<text x="{root[0]}" y="{root[1]+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.8" font-weight="700" fill="{SIENNA}">OR = 1</text>')
    for m in mids:
        parts.append(f'<rect x="{m[0]-18}" y="{m[1]-11}" width="36" height="22" rx="11" fill="white" stroke="{SLATE}" stroke-width="1.5"/>')
        parts.append(f'<text x="{m[0]}" y="{m[1]+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.5" font-weight="700" fill="{SLATE}">OR</text>')
    for lx, ly in lvs:
        parts.append(f'<rect x="{lx-18}" y="{ly-11}" width="36" height="22" rx="4" fill="{COBALT_SOFT}" stroke="{COBALT}" stroke-width="1.5"/>')
        parts.append(f'<text x="{lx}" y="{ly+3.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.6" font-weight="700" fill="{COBALT}">pin 0</text>')
    parts.append(f'<text x="544" y="212" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.1" font-weight="600" fill="{SLATE}">Sharp budget k ⇔ (k+1)-ary near-unanimity polymorphism (decidable!)</text>')
    write_svg("fig13_planar_springs_and_pins.svg", w, h, "\n  ".join(parts))


# ---------------------------------------------------------------------------
# Figure 14: Grand Map of the Decidability & Open Frontier (pure topic names)
# ---------------------------------------------------------------------------
def fig14_decidability_landscape() -> None:
    w, h = 720, 324
    parts = [
        f'<text x="360" y="20" text-anchor="middle" font-family="{FONT_SANS}" font-size="11" font-weight="700" fill="{SLATE}">THE COMPUTATIONAL LANDSCAPE OF DIAGRAMMATIC MAXIMALISM</text>',
        f'<text x="360" y="35" text-anchor="middle" font-family="{FONT_SANS}" font-size="8.4" fill="{MUTED}">Constructions, positive searches, obstructions and checks when composing design stages</text>',
    ]
    cols = [
        ("DECIDABLE &amp; CONSTRUCTIVE", SAGE, SAGE_SOFT, [
            "Pasting (dim ≤ 3 / intersection)",
            "Π-type native graph normalizer",
            "Equivariant wire normal forms",
            "Vertex-merge traces &amp; PP wiring",
            "Minimal MSO word view menus",
            "Local PL rewrite animations",
            "Finite coherent edits (NP-c)",
            "Bounded-sensitivity word views",
            "Convex swap panes &amp; token cuts",
            "Sharp planar pin-conflict budget",
            "Optimal tree repaint radius",
            "All 4 exact wiring media",
            "Per-quotient intrinsic codes",
            "Minimum Euclidean metric axes",
            "Finite-model menus &amp; concepts",
            "Residual-refinement proof gen.",
        ]),
        ("POSITIVE SEARCH", COBALT, COBALT_SOFT, [
            "4D cell reuse badness (r.e.-c)",
            "Primitive-change linear-reg.",
            "Unbounded planar mass–springs",
            "Planar crossover gadgets",
            "Path-indep. local word edits",
            "Unary tree markings (Σ⁰₁-c)",
            "Partial compatible-pair labels",
            "Uniform token-order rules",
            "Simultaneous simplicial meshes",
            "Finite observation briefs (Σ⁰₁-c)",
            "Bounded graph assembly grammar",
            "All-polynomial state coordinates",
            "On feasible inputs the search",
            "terminates. Failure recognition",
            "is a separate decision.",
        ]),
        ("NO POS. SEARCH / OBSTRUCTED", SIENNA, SIENNA_SOFT, [
            "Classical Hughes cut collapse",
            "Faithful finite-monoid gluing",
            "No finite FO power-cycle basis",
            "Directed history finite bases",
            "MLL edit reachability (PSPACE-c)",
            "Exact MLL LPs (superpolynomial)",
            "Two-way regular word translators",
            "Single linear wire alphabet",
            "Async commuting bridge kits",
            "Global multi-pane faithfulness",
            "All-quotients homogeneous codes",
            "Optimal uniform boxicity",
            "Opaque macro &amp; algebra bases",
            "General online continuous drag",
            "Relative visual-cue dominance",
        ]),
        ("CHECK THE DESIGN CONTRACT", AMBER, AMBER_SOFT, [
            "Which inputs are supplied?",
            "• Subject and learner task",
            "• Available constructions",
            "• Reader and display costs",
            "",
            "What does the answer cover?",
            "• Legal states or their quotient",
            "• Native operations and laws",
            "• Evidence for the proof",
            "• Gestures and linked views",
            "",
            "Where can it fail?",
            "• Merged task distinctions",
            "• Unreachable counterexamples",
            "• Inconclusive search",
        ]),
    ]
    cw = 170
    for idx, (hdr, col, bg, items) in enumerate(cols):
        x = 8 + idx * 178
        y = 48
        ch = 266
        parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="5" fill="{bg}" stroke="{col}" stroke-width="1.2"/>')
        parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="24" rx="5" fill="{col}"/>')
        parts.append(f'<rect x="{x}" y="{y+18}" width="{cw}" height="6" fill="{col}"/>')
        parts.append(f'<text x="{x+cw/2}" y="{y+15.5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="7.6" font-weight="700" fill="white" letter-spacing="0.3">{hdr}</text>')
        for i, line in enumerate(items):
            if not line:
                continue
            ly = y + 39 + i * 14.3
            is_bold = line.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7."))
            is_italic = line.startswith(
                ("On feasible", "terminates. Failure", "is a separate", "computability lines", "with constructive")
            )
            fw = "700" if is_bold else "500"
            fs = "italic" if is_italic else "normal"
            fill_c = col if is_bold else (MUTED if is_italic else INK)
            parts.append(f'<text x="{x+8}" y="{ly:.1f}" font-family="{FONT_SANS}" font-size="7.6" font-weight="{fw}" font-style="{fs}" fill="{fill_c}">{line}</text>')
    write_svg("fig14_decidability_landscape.svg", w, h, "\n  ".join(parts))


def history_and_endpoint() -> None:
    """Two paths have one count pair but different predecessors."""
    parts = [
        "<title>Two histories and their shared endpoint</title>",
        "<desc>AB goes right then up. BA goes up then right. Both end at (1,1), "
        "but deleting the final event leaves (1,0) and (0,1) respectively.</desc>",
    ]
    for offset, history, predecessor in [(0, "AB", "(1,0)"), (270, "BA", "(0,1)")]:
        parts.append(f'<g transform="translate({offset},0)" font-family="{FONT_SANS}">')
        parts.append(f'<text x="135" y="23" text-anchor="middle" font-size="16" font-weight="700" fill="{SLATE}">{history}</text>')
        parts.append(f'<rect x="95" y="45" width="80" height="80" fill="none" stroke="{GRID}" stroke-dasharray="3 4"/>')
        if history == "AB":
            first, second, middle = "M95 125 H170", "M175 125 V50", (175, 125)
        else:
            first, second, middle = "M95 125 V50", "M95 45 H170", (95, 45)
        for move in (first, second):
            parts.append(f'<path class="event" d="{move}" marker-end="url(#arrow-cobalt)"/>')
        parts.append(f'<circle cx="95" cy="125" r="3" fill="{SLATE}"/>')
        parts.append(f'<circle cx="{middle[0]}" cy="{middle[1]}" r="4" fill="white" stroke="{SIENNA}" stroke-width="2"/>')
        parts.append(f'<circle cx="175" cy="45" r="3.5" fill="{SLATE}"/>')
        parts.append(f'<text x="184" y="48" font-size="12" fill="{SLATE}">(1,1)</text>')
        parts.append(f'<text x="86" y="131" text-anchor="end" font-size="12" fill="{SLATE}">(0,0)</text>')
        parts.append(f'<text x="135" y="157" text-anchor="middle" font-size="13" fill="{SIENNA}">After undo: {predecessor}</text></g>')
    path_style = f"<style>.event {{fill: none; stroke: {COBALT}; stroke-width: 2.1}}</style>"
    write_svg("history_and_endpoint.svg", 540, 170, "\n  ".join(parts), path_style)


def interval_parity_tree() -> None:
    positions = [(32, 94), (104, 55), (104, 127), (190, 90), (190, 164)]
    selected = {
        "Read prefix 4": {(0, 2), (2, 4)},
        "Flip bit 3": {(2, 3), (2, 4)},
    }
    parts = ["<title>One interval tree, two operations</title>",
             "<desc>Reading prefix four follows edges zero–two and two–four. "
             "Flipping bit three changes edges two–three and two–four.</desc>"]
    for column, (title, active) in enumerate(selected.items()):
        parts.append(f'<g transform="translate({20 + 255 * column},0)" font-family="{FONT_SANS}">')
        parts.append(f'<text x="110" y="24" font-weight="700" font-size="16" fill="{SLATE}">{title}</text>')
        for i, j in [(0, 1), (0, 2), (2, 3), (2, 4)]:
            x, y = positions[i]
            u, v = positions[j]
            chosen = (i, j) in active
            color = (COBALT if column == 0 else SIENNA) if chosen else MUTED
            weight = 4 if chosen else 1
            parts.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{weight}"/>')
        for i, (x, y) in enumerate(positions):
            parts.append(f'<circle cx="{x}" cy="{y}" r="11" fill="white" stroke="{SLATE}"/>')
            parts.append(f'<text x="{x}" y="{y+4}" font-size="12" fill="{SLATE}">{i}</text>')
        parts.append('</g>')
    write_svg("interval-parity-tree.svg", 520, 184, "\n  ".join(parts),
              defs="<style>text { text-anchor: middle; }</style>")


def shared_part_choices() -> None:
    """Two minimum common-mark covers on one fixed six-object relation."""
    objects = ["AB", "AC", "AD", "BC", "BD", "CD"]
    panels = [("Star marks", ["A", "B", "C", "D"], COBALT, COBALT_SOFT),
              ("Triangle marks", ["ABC", "ABD", "ACD", "BCD"], SIENNA, SIENNA_SOFT)]
    parts = ["<title>Two ways to explain the adjacency of AB and AC</title>",
             "<desc>Each row carries its marked columns. AB and AC share star A "
             "in the first panel and triangle ABC in the second. AD also has star A, "
             "whereas BC belongs to triangle ABC.</desc>"]
    for index, (title, columns, color, shade) in enumerate(panels):
        parts.append(f'<g transform="translate({index*290},0)" font-family="{FONT_SANS}">')
        parts.append(f'<text x="143" y="20" font-size="16" font-weight="700" fill="{SLATE}">{title}</text>')
        for j, column in enumerate(columns):
            parts.append(f'<text x="{85+48*j}" y="48" font-size="13" font-weight="700" fill="{SLATE}">{column}</text>')
        for i, item in enumerate(objects):
            y = 69 + 24*i
            if i < 2:
                parts.append(f'<rect x="28" y="{y-11}" width="222" height="22" fill="{shade}"/>')
            parts.append(f'<text x="50" y="{y+4}" font-size="13" fill="{SLATE}">{item}</text>')
            for j, column in enumerate(columns):
                carries = set(column) <= set(item) if index == 0 else set(item) <= set(column)
                if carries:
                    fill = color if i < 2 and j == 0 else SLATE
                    parts.append(f'<circle cx="{85+48*j}" cy="{y}" r="4.5" fill="{fill}"/>')
        parts.append('</g>')
    write_svg("shared-part-choices.svg", 580, 207, "\n  ".join(parts),
              defs="<style>text { text-anchor: middle; }</style>")


def main() -> None:
    shared_part_choices()
    interval_parity_tree()
    history_and_endpoint()
    fig01_cover_motif()
    fig02_architecture_map()
    fig03_permutation_five_views()
    fig04_star_vs_permutohedron()
    fig05_amgm_vs_rms()
    fig06_quality_dissection()
    fig07_wiring_media_spectrum()
    fig08_proof_surfaces_and_mll()
    fig09_concepts_and_parity()
    fig10_vertex_merge_and_xor()
    fig11_repaint_locality()
    fig12_dragging_singularities()
    fig13_planar_springs_and_pins()
    fig14_decidability_landscape()
    print(f"Generated guide figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
