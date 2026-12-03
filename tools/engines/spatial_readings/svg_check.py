#!/usr/bin/env python3
"""Verify the actual serialized geometry of an affine-panel rank SVG.

The scene is first validated by check.py.  This module then independently derives
every expected rank and parses the SVG's geometric attributes.  It imports
neither the compiler nor the renderer.  Metadata supplies source references only;
no advertised position or rank is accepted as geometric evidence.

Scope: the flat, opaque SVG language emitted by render.py in --rank mode, at
native viewport size.  Transforms, clipping, masks, filters, external resources,
and geometry-changing CSS are rejected.  Rounded affine renderings are explicitly
illustrative and are not accepted by this checker.

API: check_svg(certificate, path) -> summary; raises ValueError on rejection.
CLI: python svg_check.py certificate.json figure-rank.svg
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

from check import check as check_certificate


NS = '{http://www.w3.org/2000/svg}'
BINDING = {'data-panel', 'data-record', 'data-role'}
BACKGROUND = '#FCFCFA'
TEXT_STYLE = ('text{font-family:DejaVu Sans,sans-serif;fill:#202B33} '
              '.title{font-size:22px;font-weight:bold}.sub{font-size:13px}'
              '.label{font-size:14px;font-weight:bold}'
              '.tick{font-size:11px;fill:#56636D}')


def require(condition, message):
    if not condition:
        raise ValueError('SVG: ' + message)


def integer(value, label):
    require(isinstance(value, str) and re.fullmatch(r'[+-]?\d+', value) is not None,
            label + ' must be an integer SVG coordinate')
    return int(value)


def attributes(element, allowed):
    require(set(element.attrib) <= set(allowed),
            'unsupported attributes on ' + element.tag.removeprefix(NS))
    require(len(element) == 0, 'nested markup is outside the checked SVG language')


def opaque_color(value):
    require(isinstance(value, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', value) is not None,
            'a mark must use an opaque hexadecimal paint color')
    require(value.lower() != BACKGROUND.lower(), 'a mark uses the background color')


def line_geometry(element):
    return tuple(integer(element.get(key), key) for key in ('x1', 'y1', 'x2', 'y2'))


def diamond_vertices(path):
    """Parse the four absolute straight sides, not a center metadata field."""
    number = r'([+-]?\d+)'
    # The emitted syntax uses commas without following spaces; permit either.
    pair = number + r'(?:\s*,\s*|\s+)' + number
    grammar = r'\s*M\s+' + pair + (r'\s+L\s+' + pair) * 3 + r'\s+Z\s*'
    match = re.fullmatch(grammar, path or '')
    require(match is not None, 'threshold path must be a four-sided integer diamond')
    numbers = tuple(map(int, match.groups()))
    return tuple(zip(numbers[0::2], numbers[1::2]))


def expected_geometry(scene):
    """Derive ranks directly from exact endpoint values in the checked scene."""
    records = scene['records']
    ids = [record['id'] for record in records]
    require(all(isinstance(rid, str) for rid in ids), 'record identifiers must be strings')
    panels = scene['per_panel']
    keys = [sorted({F(value) for marks in panel['marks'].values() for value in marks.values()})
            for panel in panels]
    maximum = max(map(len, keys), default=1)
    step = max(24, 780 // max(1, maximum - 1))
    per_height = 104 + len(ids) * 37
    minimum_width = max(960, 180 + step * max(0, maximum - 1))
    minimum_height = 104 + max(1, len(panels)) * per_height
    expected = {}
    grids = Counter()
    labels = Counter()
    headings = set()
    ticks = Counter()
    for pi, (panel, values) in enumerate(zip(panels, keys)):
        ranks = {value: rank for rank, value in enumerate(values)}
        ytop = 104 + pi * per_height
        if not values:
            continue
        headings.add((32, ytop + 22))
        for rank, value in enumerate(values):
            x = 130 + step * rank
            grids[(x, ytop + 38, x, ytop + 54 + len(ids) * 37)] += 1
            ticks[(x, ytop + 71 + len(ids) * 37, str(rank))] += 1
        for ri, rid in enumerate(ids):
            y = ytop + 56 + ri * 37
            labels[(42, y + 5, rid)] += 1
            marks = panel['marks'][rid]
            for role, value in marks.items():
                expected[(pi, rid, role)] = (130 + step * ranks[F(value)], y)
            if 'lo' in marks:
                expected[(pi, rid, 'interval')] = (
                    130 + step * ranks[F(marks['lo'])], y,
                    130 + step * ranks[F(marks['hi'])], y)
    return {'marks': expected, 'keys': keys, 'step': step, 'grids': grids,
            'labels': labels, 'headings': headings, 'ticks': ticks,
            'minimum_width': minimum_width, 'minimum_height': minimum_height}


def check_svg(certificate, path):
    """Check source bindings, rank geometry, glyphs, and the native viewport."""
    require(isinstance(certificate, dict) and 'source' in certificate, 'missing source-bound certificate')
    check_certificate(certificate['source'], certificate)
    require(certificate['status'] in ('full_dimensional', 'all_space'),
            'this certificate has no supported rank scene')
    scene = certificate['scene']
    expected = expected_geometry(scene)
    raw = Path(path).read_text(encoding='utf-8')
    require('<!DOCTYPE' not in raw.upper() and '<!ENTITY' not in raw.upper(),
            'document declarations are outside the checked SVG language')
    require('<?' not in raw, 'processing instructions and external stylesheets are not admitted')
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as error:
        raise ValueError('SVG: malformed XML') from error
    require(root.tag == NS + 'svg', 'root is not an SVG element')
    require(set(root.attrib) == {'width', 'height', 'viewBox', 'data-coordinate-mode'},
            'unsupported or missing root attributes')
    require(root.get('data-coordinate-mode') == 'rank',
            'only --rank geometry is checked; affine mode is illustrative because it rounds positions')
    width = integer(root.get('width'), 'width')
    height = integer(root.get('height'), 'height')
    viewbox = root.get('viewBox', '').split()
    require(len(viewbox) == 4, 'invalid viewBox')
    viewbox = tuple(integer(value, 'viewBox') for value in viewbox)
    require(viewbox == (0, 0, width, height), 'viewBox must match the native integer viewport')
    require(width >= expected['minimum_width'] and height >= expected['minimum_height'],
            'viewport is too small for the required mark margins')

    seen = set()
    actual_x = {}
    segments = {}
    grids = Counter()
    labels = Counter()
    ticks = Counter()
    headings = Counter()
    header_positions = Counter()
    background_count = style_count = 0
    for index, element in enumerate(root):
        tag = element.tag.removeprefix(NS)
        require(element.tag == NS + tag, 'foreign element namespace')
        binding_present = set(element.attrib) & BINDING
        if binding_present:
            require(binding_present == BINDING, 'incomplete source binding')
            pi_text = element.get('data-panel')
            pi = integer(pi_text, 'data-panel')
            require(str(pi) == pi_text, 'panel binding must use its canonical zero-based index')
            rid, role = element.get('data-record'), element.get('data-role')
            key = (pi, rid, role)
            require(key in expected['marks'], 'source binding names an unexpected mark')
            require(key not in seen, 'source mark is drawn more than once')
            seen.add(key)
            target = expected['marks'][key]
            if role in ('lo', 'hi', 'interval'):
                require(tag == 'line', 'interval segments and endpoints must be lines')
                attributes(element, BINDING | {'x1', 'y1', 'x2', 'y2', 'stroke', 'stroke-width', 'stroke-linecap'})
                opaque_color(element.get('stroke'))
                actual = line_geometry(element)
                require(element.get('stroke-linecap', 'butt') == 'butt', 'unsupported interval line cap')
                if role == 'interval':
                    require(actual == target, 'interval segment differs from its exact source ranks')
                    require(element.get('stroke-width') == '7', 'interval segment width changed')
                    segments[(pi, rid)] = actual
                    check_centers = [(actual[0], actual[1]), (actual[2], actual[3])]
                else:
                    x, y = target
                    require(actual == (x, y - 8, x, y + 8), 'endpoint geometry differs from its exact source rank')
                    require(element.get('stroke-width') == '2', 'endpoint stroke width changed')
                    actual_x[key] = actual[0]
                    check_centers = [(actual[0], (actual[1] + actual[3]) // 2)]
            elif role == 'point':
                require(tag == 'circle', 'point mark must be a circle')
                attributes(element, BINDING | {'cx', 'cy', 'r', 'fill', 'stroke', 'stroke-width'})
                center = (integer(element.get('cx'), 'cx'), integer(element.get('cy'), 'cy'))
                require(center == target, 'point center differs from its exact source rank')
                require(element.get('r') == '5' and element.get('stroke-width') == '1' and
                        element.get('stroke') == BACKGROUND, 'point radius or boundary paint changed')
                opaque_color(element.get('fill'))
                actual_x[key] = center[0]
                check_centers = [center]
            elif role == 'threshold':
                require(tag == 'path', 'threshold mark must be a diamond path')
                attributes(element, BINDING | {'d', 'fill', 'stroke', 'stroke-width'})
                vertices = diamond_vertices(element.get('d'))
                x, y = target
                require(vertices == ((x, y - 8), (x + 6, y), (x, y + 8), (x - 6, y)),
                        'threshold diamond differs from its exact source rank')
                require(element.get('fill') == 'none' and element.get('stroke-width') == '2',
                        'threshold fill or stroke width changed')
                opaque_color(element.get('stroke'))
                center = ((vertices[1][0] + vertices[3][0]) // 2,
                          (vertices[0][1] + vertices[2][1]) // 2)
                actual_x[key] = center[0]
                check_centers = [center]
            else:
                raise ValueError('SVG: unsupported source role')
            # Ten units cover the complete circle, cap, and diamond strokes.
            for x, y in check_centers:
                require(10 <= x <= width - 10 and 10 <= y <= height - 10,
                        'a visible mark can be clipped by the viewport')
            continue

        if tag == 'rect':
            attributes(element, {'width', 'height', 'fill'})
            require(index == 0 and element.attrib == {'width': '100%', 'height': '100%', 'fill': BACKGROUND},
                    'unsupported background or opaque overlay')
            background_count += 1
        elif tag == 'style':
            attributes(element, set())
            require(element.text == TEXT_STYLE, 'only the declared text CSS is admitted')
            style_count += 1
        elif tag == 'line':
            attributes(element, {'x1', 'y1', 'x2', 'y2', 'stroke', 'stroke-width'})
            require(element.get('stroke') == '#E2E6E8' and element.get('stroke-width') == '1',
                    'unbound geometry is not a scale grid line')
            geometry = line_geometry(element)
            require(geometry in expected['grids'], 'unexpected scale grid line')
            grids[geometry] += 1
        elif tag == 'text':
            attributes(element, {'x', 'y', 'class', 'text-anchor'})
            x, y = integer(element.get('x'), 'text x'), integer(element.get('y'), 'text y')
            text = element.text or ''
            style = element.get('class')
            anchor = element.get('text-anchor', 'start')
            require(0 <= x <= width and 0 <= y <= height, 'text anchor is outside the viewport')
            if style == 'tick':
                require(anchor == 'middle', 'scale labels must use their scale-line centers')
                ticks[(x, y, text)] += 1
            elif style == 'label' and x == 42:
                require(anchor == 'start', 'source label anchor changed')
                labels[(x, y, text)] += 1
            elif style == 'label' and (x, y) in expected['headings']:
                require(anchor == 'start', 'panel label anchor changed')
                headings[(x, y)] += 1
            else:
                require((x, y, style, anchor) in ((32, 36, 'title', 'start'),
                        (32, 61, 'sub', 'start'), (32, 83, 'sub', 'start')),
                        'unexpected text could obscure the checked geometry')
                header_positions[(x, y)] += 1
        else:
            raise ValueError('SVG: unsupported or unbound element ' + tag)

    require(background_count == style_count == 1, 'missing or duplicated background/text style')
    require(seen == set(expected['marks']), 'SVG omits a source mark or an interval segment')
    require(grids == expected['grids'], 'missing or duplicated scale line')
    require(labels == expected['labels'], 'source labels do not match record identities and rows')
    require(ticks == expected['ticks'], 'rank labels do not match the visible scale lines')
    require(headings == Counter(expected['headings']), 'missing or duplicated panel heading')
    require(header_positions == Counter({(32, 36): 1, (32, 61): 1, (32, 83): 1}),
            'missing or duplicated header text')

    equal_groups = 0
    adjacent_order_checks = 0
    for pi, panel in enumerate(scene['per_panel']):
        by_value = defaultdict(list)
        for rid, marks in panel['marks'].items():
            for role, value in marks.items():
                by_value[F(value)].append(actual_x[(pi, rid, role)])
            if 'lo' in marks:
                segment = segments[(pi, rid)]
                require(segment[0] == actual_x[(pi, rid, 'lo')] and segment[2] == actual_x[(pi, rid, 'hi')],
                        'an interval segment misses its visible endpoint caps')
        for coordinates in by_value.values():
            require(len(set(coordinates)) == 1, 'equal source values fail to align')
            equal_groups += len(coordinates) > 1
        values = sorted(by_value)
        for a, b in zip(values, values[1:]):
            require(by_value[b][0] - by_value[a][0] == expected['step'] >= 24,
                    'distinct source values lose their required separation')
            adjacent_order_checks += 1

    return {'status': 'rank_svg_verified', 'coordinate_mode': 'rank',
            'panels': len(scene['per_panel']), 'records': len(scene['records']),
            'scalar_marks_verified': len(actual_x), 'interval_segments_verified': len(segments),
            'source_bindings_verified': len(seen), 'same_rank_groups_verified': equal_groups,
            'adjacent_order_checks': adjacent_order_checks, 'rank_step': expected['step'],
            'distinct_keys_per_panel': list(map(len, expected['keys'])),
            'viewport': {'width': width, 'height': height},
            'native_scale_required': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('svg', type=Path)
    args = parser.parse_args()
    certificate = json.loads(args.certificate.read_text(encoding='utf-8'))
    print(json.dumps(check_svg(certificate, args.svg), indent=2))


if __name__ == '__main__':
    main()
