#!/usr/bin/env python3
"""Embed exact certificate bundles and the independent browser engine in one offline HTML file."""
import argparse
import json
import re
from pathlib import Path


def reject_float(value):
    raise ValueError('floating-point JSON scalar is forbidden: ' + value)


def build(bundle_paths, output):
    root = Path(__file__).resolve().parent
    cases = []
    seen = set()
    for path in bundle_paths:
        bundle = json.loads(Path(path).read_text(encoding='utf-8'), parse_float=reject_float)
        if bundle.get('schema') != 'q86-v1' or not isinstance(bundle.get('cases'), list):
            raise ValueError('invalid certificate bundle: ' + str(path))
        for case in bundle['cases']:
            if not isinstance(case.get('id'), str) or case['id'] in seen:
                raise ValueError('case identifiers must be unique strings')
            seen.add(case['id'])
            cases.append(case)
    if not cases:
        raise ValueError('at least one certificate case is required')
    template = (root / 'explorer-template.html').read_text(encoding='utf-8')
    script = (root / 'explorer.js').read_text(encoding='utf-8')
    if template.count('@@Q86_DATA@@') != 1 or template.count('@@Q86_SCRIPT@@') != 1:
        raise ValueError('invalid explorer template markers')
    if '</script' in script.lower():
        raise ValueError('engine contains an unsafe inline script terminator')
    payload = json.dumps({'schema': 'q86-v1', 'cases': cases}, ensure_ascii=True, separators=(',', ':'))
    payload = payload.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    html = template.replace('@@Q86_DATA@@', payload).replace('@@Q86_SCRIPT@@', script)
    external = re.search(r'https?://', html.replace('http://www.w3.org/2000/svg', ''))
    if external:
        raise ValueError('offline explorer contains a non-SVG external URL')
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding='utf-8')
    return {'output': str(output), 'cases': len(cases), 'bytes': output.stat().st_size}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundles', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.bundles, args.output)))


if __name__ == '__main__':
    main()
