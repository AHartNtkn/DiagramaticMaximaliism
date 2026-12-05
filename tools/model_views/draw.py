"""Display a compiled family of charts, translation group or sampled self-map."""
import argparse
from html import escape
import json
from pathlib import Path


def label(value):
    return escape(json.dumps(value, ensure_ascii=True))


def chart_page(model):
    names = model['variable_order']
    domains = dict(zip(names, model['domains']))
    chosen = model['display_choice']
    if chosen is None:
        raise ValueError('No adequate representation under the supplied device limits')
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>Linked charts</title>',
             '<style>body{font:16px system-ui;margin:2rem}td,th{border:1px solid #999;'
             'padding:.45em;text-align:center}table{border-collapse:collapse}article{'
             'display:inline-block;vertical-align:top;margin:0 1.5rem 1.5rem 0}</style>']
    if chosen == 'common-witness':
        board = model['witness_lift']
        parts.append('<h1>Common assignment witnesses</h1><p>Keep the same witness row across all tables.</p>')
        tables = [(b['variable'], ('witness', b['variable']), board['witness_ids'], domains[b['variable']],
                   b['tuples'], b['marks']) for b in board['incidences']]
    else:
        parts.append('<h1>Compatible projections</h1><p>Choose a marked tuple in each table. '
                     'Use the same value everywhere a field name repeats.</p>')
        family = next(f for f in model['families'] if f['id'] == chosen)
        charts = {c['id']: c for c in model['charts']}
        tables = []
        for chart_id in family['chart_ids']:
            chart = charts[chart_id]
            scope = chart['scope']
            if len(scope) == 2:
                tables.append((' × '.join(scope), scope, domains[scope[0]], domains[scope[1]],
                               chart['tuples'], chart['marks']))
            else:
                parts.append('<article><h2>' + label(scope) + '</h2><table><tr><th>Tuple</th><th>Extends</th></tr>')
                for t, m in zip(chart['tuples'], chart['marks']):
                    parts.append('<tr><td>' + label(t) + '</td><td>' + ('●' if m else '·') + '</td></tr>')
                parts.append('</table></article>')
        if not family['chart_ids']:
            parts.append('<p>There is one possible assignment in the field key.</p>')
    for title, scope, rows, cols, tuples, marks in tables:
        cells = {tuple(t): m for t, m in zip(tuples, marks)}
        parts.append(f'<article><h2>{escape(title)}</h2><table><tr><th>{label(list(scope))}</th>')
        parts.extend('<th>' + label(c) + '</th>' for c in cols)
        parts.append('</tr>')
        for row in rows:
            parts.append('<tr><th>' + label(row) + '</th>')
            parts.extend('<td>' + ('●' if cells[row,c] else '·') + '</td>' for c in cols)
            parts.append('</tr>')
        parts.append('</table></article>')
    parts.append('<h2>Field key</h2><ul>')
    parts.extend('<li>' + label(n) + ': ' + label(domains[n]) + '</li>' for n in names)
    return ''.join(parts) + '</ul></html>'


def model_page(model):
    schema = model['schema']
    if schema == 'linked-projections/1':
        return chart_page(model)
    payload = {'groups': [], 'refinements': []}
    if schema == 'native-group-v1':
        payload['groups'].append(model)
    elif schema == 'native-refinement-v1':
        payload['refinements'].append(model)
    elif schema == 'native-band-v1' and model['self_map']:
        payload['refinements'].append({'id': model['id'], 'levels': [model],
                                       'total_observations_acquired': len(model['samples'])})
    else:
        raise ValueError('Expected compiled charts, group, refinements or a band for a self-map')
    data = json.dumps(payload, ensure_ascii=True).replace('<', r'\u003c')
    return Path(__file__).with_name('model-reader.html').read_text().replace('__MODELS__', data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.model.resolve() == args.output.resolve():
        parser.error('Choose an HTML output path distinct from the model')
    try:
        page = model_page(json.loads(args.model.read_text()))
        args.output.write_text(page, encoding='utf-8')
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f'{exc}\n')
