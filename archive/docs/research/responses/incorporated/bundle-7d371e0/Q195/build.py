#!/usr/bin/env python3
"""Rebuild and verify all Q195-02 deliverables from exact source data.

Usage: python3 build.py [--png]
PNG export additionally requires Inkscape. SVG, HTML, and verification require
Python 3.10+, SymPy 1.14.0, and Node.js with BigInt support.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import sympy

ROOT = Path(__file__).resolve().parent


def run(arguments, label, output=None):
    result = subprocess.run([str(a) for a in arguments], cwd=ROOT,
                            text=True, capture_output=True)
    if result.returncode:
        sys.stderr.write(result.stdout)
        sys.stderr.write(result.stderr)
        raise SystemExit(f'{label} failed with exit status {result.returncode}.')
    if output is not None:
        Path(output).write_text(result.stdout)
    print(label + ': passed')
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--png', action='store_true')
    args = parser.parse_args()
    if sympy.__version__ != '1.14.0':
        raise SystemExit('The frozen transfer certificate requires SymPy 1.14.0; install requirements.txt.')
    node = shutil.which('node')
    if node is None:
        raise SystemExit('Node.js is required to verify the offline viewer.')
    inkscape = shutil.which('inkscape') if args.png else None
    if args.png and inkscape is None:
        raise SystemExit('Inkscape is required for --png; omit that flag to rebuild SVG and HTML only.')
    figures = ROOT / 'figures'
    figures.mkdir(exist_ok=True)
    for source, compiled in [
        ('main-source.json', 'main-compiled.json'),
        ('fresh-source.json', 'fresh-compiled.json'),
        ('independent-third-source.json', 'independent-third-compiled.json'),
        ('compatible-smoke-source.json', 'compatible-smoke-compiled.json'),
        ('overlay-smoke-source.json', 'overlay-smoke-compiled.json'),
        ('omitted-defaults-source.json', 'omitted-defaults-compiled.json'),
    ]:
        run([sys.executable, 'compile.py', source, '--output', compiled], 'Compile ' + source)
    run([sys.executable, 'independent_select.py'], 'Reproduce independent post-construction selection')
    queries = [
        ('main-compiled.json', 'joint-main', ['--thresholds', '9', '30', '--select', 'P']),
        ('main-compiled.json', 'joint-blend', ['--thresholds', '3/2', '11', '--blend', 'J', 'K', '--blend-parameter', '1/2']),
        ('main-compiled.json', 'joint-blend-detail', ['--thresholds', '3/2', '11', '--blend', 'J', 'K', '--blend-parameter', '1/2', '--zoom', '10']),
        ('fresh-compiled.json', 'joint-fresh', ['--values', '21/2', '19/2']),
        ('fresh-compiled.json', 'joint-fresh-refined', ['--values', '21/2', '19/2', '--halfplane', '-2', '-3', '1/2']),
        ('fresh-compiled.json', 'joint-fresh-empty', ['--values', '1', '1']),
        ('independent-third-compiled.json', 'independent-third', ['--thresholds', '1', '11', '--blend', 'V', 'W', '--blend-parameter', '1/3']),
        ('compatible-smoke-compiled.json', 'smoke-compatible-thresholds', ['--thresholds', '1', '100', '--select', 'a']),
        ('overlay-smoke-compiled.json', 'smoke-overlay-thresholds', ['--thresholds', '2', '10', '--select', 'a']),
        ('omitted-defaults-compiled.json', 'smoke-omitted-defaults', ['--thresholds', '0.5', '2', '--select', 'a']),
        ('compatible-smoke-compiled.json', 'smoke-compatible-blend', ['--thresholds', '1', '100', '--blend', 'a', 'b', '--blend-parameter', '1/2']),
    ]
    for compiled, name, query in queries:
        run([sys.executable, 'render.py', compiled, '--output', figures, '--name', name, *query], 'Render ' + name)
    run([sys.executable, 'verify.py', '--output', 'verification.json'], 'Independent exact and SVG verification')
    run([sys.executable, 'independent-third-verify.py'], 'Independent third-source verification', ROOT/'independent-third-verification.json')
    viewer_output = run([node, 'verify_viewer.js'], 'Offline viewer verification', ROOT/'viewer-verification.json')
    viewer_result = json.loads(viewer_output)
    if viewer_result.get('passed') is not True:
        raise SystemExit('Viewer verification did not report success.')
    if args.png:
        for name in ['joint-main', 'joint-blend', 'joint-blend-detail',
                     'joint-fresh', 'joint-fresh-refined', 'joint-fresh-empty',
                     'independent-third',
                     'joint-main-first-metric', 'joint-blend-first-metric',
                     'joint-blend-native', 'joint-blend-linked']:
            run([inkscape, figures/(name+'.svg'), '--export-type=png',
                 '--export-filename='+str(figures/(name+'.png'))], 'Export ' + name)
    print('Build and verification complete.')


if __name__ == '__main__':
    main()
