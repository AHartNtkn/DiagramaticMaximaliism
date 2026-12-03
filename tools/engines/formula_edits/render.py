#!/usr/bin/env python3
"""Render discovered algebraic witnesses and one certified scalar gesture per view."""
import argparse
import html
import json
import math
from pathlib import Path
import textwrap


def esc(x):
    return html.escape(str(x), quote=True)


def formula(tree):
    if tree == 'X': return 'X'
    if type(tree) is int: return 't' + str(tree)
    op, a, b = tree
    return '(' + formula(a) + (' + ' if op == '+' else ' * ') + formula(b) + ')'


def source_roots(tree, products_only=True):
    """Derive root marks only from linear factors dividing the complete formula."""
    if tree == 'X' or type(tree) is int: return set()
    op, a, b = tree
    if products_only and op == '+':
        if a == 'X' and type(b) is int: return {b}
        if b == 'X' and type(a) is int: return {a}
    if op == '*':
        return source_roots(a, products_only) | source_roots(b, products_only)
    return set()


def number(x):
    if abs(x) < 1e-11: return '0'
    return f'{x:.5g}'


def complex_text(z):
    a,b = z
    if abs(b) < 1e-11: return number(a)
    return number(a) + (' + ' if b>=0 else ' - ') + number(abs(b))+'i'


def render(chart, check, n, index):
    row_count=(n+2)//3
    width=960
    cellw=300
    formula_lines=textwrap.wrap('p(X) = ' + formula(chart['tree']), width=103)
    plot_top=70+22*len(formula_lines)
    plot_h=226
    bottom=plot_top+row_count*plot_h+20
    selected=check['branches'][0]['paths'][0]
    detail=[f"Captured slot: t{selected['slot']}; scalar displacement {selected['dyadic_step']}",
            'Source direction D(X) = '+selected['source_direction'],
            'Greatest fixed factor G(X) = '+selected['fixed_factor'],
            'All intermediate states certified: discriminant != 0 and chart Jacobian != 0.']
    lines=[line for v in detail for line in textwrap.wrap(v, width=106)]
    height=bottom+26*len(lines)+32
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           f'<title>Discovered formula {index+1} and its scalar gestures</title>',
           '<desc>Each pane locates one semantic scalar. A mark is a source root only when the formula proves its linear factor divides the source. The outlined target shows a certified motion of the first slot.</desc>',
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="#ac5728"/></marker></defs>',
           f'<rect width="{width}" height="{height}" fill="#fcfcfa"/>',
           f'<text x="26" y="31" font-family="sans-serif" font-size="20" fill="#152b32">Discovered expression {index+1} · {chart["minimal_nodes"]} tree nodes · {len(chart["branches"])} regular {"lift" if len(chart["branches"]) == 1 else "lifts"}</text>']
    for k,line in enumerate(formula_lines):
        parts.append(f'<text x="26" y="{60+22*k}" font-family="monospace" font-size="16" fill="#152b32">{esc(line)}</text>')
    roots=source_roots(chart['tree'])
    values=chart['approx_witness']
    for i,(real,imag) in enumerate(values):
        if not isinstance(real,(int,float)) or not isinstance(imag,(int,float)):
            raise ValueError('Preview coordinates exceed floating plotting range; exact certificate is available')
        multiplier=-1 if i in roots else 1
        value=(multiplier*real,multiplier*imag)
        left=26+(i%3)*(cellw+8)
        top=plot_top+(i//3)*plot_h
        cx,cy=left+cellw/2,top+105
        span=max(1.0,abs(value[0]),abs(value[1]))*1.2
        scale=68/span
        parts.append(f'<rect x="{left}" y="{top+22}" width="{cellw-8}" height="160" fill="#f0f3f2"/>')
        parts.append(f'<path d="M{left+12} {cy} H{left+cellw-20} M{cx} {top+32} V{top+171}" stroke="#8a989d" stroke-width="1" fill="none"/>')
        parts.append(f'<path d="M{cx+68} {cy-3} V{cy+3} M{cx-3} {cy-68} H{cx+3}" stroke="#8a989d" stroke-width="1" fill="none"/>')
        parts.append(f'<text x="{cx+61}" y="{cy+16}" font-family="sans-serif" font-size="11" fill="#52656b">{number(span)}</text>')
        parts.append(f'<text x="{cx-6}" y="{cy-65}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#52656b">{number(span)}</text>')
        label=('source root r'+str(i)+' = -t'+str(i)) if i in roots else 'scalar t'+str(i)
        parts.append(f'<text x="{left}" y="{top+11}" font-family="sans-serif" font-size="14" fill="#152b32">{esc(label)}</text>')
        px,py=cx+scale*value[0],cy-scale*value[1]
        parts.append(f'<circle cx="{px}" cy="{py}" r="6" fill="#126e79" data-slot="{i}" data-multiplier="{multiplier}"><title>{esc(chart["witness"][i])}</title></circle>')
        if i==selected['slot']:
            from fractions import Fraction
            delta=multiplier*float(Fraction(selected['dyadic_step']))
            tx=px+scale*delta
            parts.append(f'<path d="M{px} {py-10} H{tx}" stroke="#ac5728" stroke-width="1.6" marker-end="url(#arrow)"/>')
            parts.append(f'<circle cx="{tx}" cy="{py}" r="6" fill="none" stroke="#ac5728" stroke-width="2"/>')
            parts.append(f'<text x="{left+8}" y="{top+166}" font-family="sans-serif" font-size="12" fill="#8b4521">target displacement {"-" if multiplier<0 else "+"}{esc(selected["dyadic_step"])}</text>')
        parts.append(f'<text x="{left}" y="{top+202}" font-family="monospace" font-size="14" fill="#152b32">value ≈ {esc(complex_text(value))}</text>')
        parts.append(f'<text x="{cx+5}" y="{cy+15}" font-family="sans-serif" font-size="11" fill="#52656b">0</text>')
        parts.append(f'<text x="{left+cellw-40}" y="{cy-8}" font-family="sans-serif" font-size="11" fill="#52656b">Re</text>')
        parts.append(f'<text x="{cx+6}" y="{top+39}" font-family="sans-serif" font-size="11" fill="#52656b">Im</text>')
    for i,line in enumerate(lines):
        parts.append(f'<text x="26" y="{bottom+24*i}" font-family="monospace" font-size="14" fill="#152b32">{esc(line)}</text>')
    parts.append('</svg>')
    return '\n'.join(parts)+'\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('charts',type=Path)
    parser.add_argument('checks',type=Path)
    parser.add_argument('--out',type=Path,default=Path('drawings'))
    args=parser.parse_args()
    catalog=json.loads(args.charts.read_text())
    checks=json.loads(args.checks.read_text())
    args.out.mkdir(parents=True,exist_ok=True)
    figures=[]
    for i,(chart,check) in enumerate(zip(catalog['charts'],checks['charts'],strict=True)):
        if chart['tree']!=check['tree']: raise ValueError('Checks and drawings use different formulas')
        target=args.out/f'chart-{i+1}.svg'
        target.write_text(render(chart,check,catalog['degree'],i))
        figures.append(target.name)
    body=''.join('<section><img src="'+name+'" alt="Discovered expression '+str(i+1)+'"></section>' for i,name in enumerate(figures))
    (args.out/'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Discovered changes</title><style>body{max-width:1000px;margin:24px auto;background:#fcfcfa}img{width:100%;height:auto}section{margin-bottom:24px}</style>'+body+'</html>')
    print(json.dumps({'rendered':figures,'directory':str(args.out)}))


if __name__=='__main__':
    main()
