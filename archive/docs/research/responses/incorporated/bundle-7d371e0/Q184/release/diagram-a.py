#!/usr/bin/env python3
"""Operate a literal comparison diagram; post-encounter caption layout correction."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess
import sys
import textwrap

PROJECT = Path(__file__).resolve().parents[1]


def stamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def key(operation: str, args: list[str]) -> str:
    return json.dumps([operation, args], separators=(',', ':'))


def read_records(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def validate_request(state: dict, operation: str, args: list[str]) -> dict:
    operations = state['schema']['operations']
    if operation not in operations or len(args) != operations[operation]['arity']:
        raise ValueError('Unknown operation or wrong arity.')
    if any(x not in state['schema']['elements'] for x in args):
        raise ValueError('An argument is not a native identifier.')
    return {'operation': operation, 'args': list(args)}


def panel(state: dict, text: str) -> dict:
    parts = text.split(':')
    operation = parts[0]
    definition = state['schema']['operations'].get(operation)
    if definition is None:
        raise ValueError('Unknown operation in view: ' + operation)
    if definition['arity'] == 1 and len(parts) == 1:
        return {'operation': operation, 'vary': 0, 'anchor': None}
    if definition['arity'] == 2 and len(parts) == 3 and parts[1] in ['0', '1']:
        if parts[2] not in state['schema']['elements']:
            raise ValueError('Unknown anchor: ' + parts[2])
        return {'operation': operation, 'vary': int(parts[1]), 'anchor': parts[2]}
    raise ValueError('Unary view: OP. Binary view: OP:VARY:ANCHOR, where VARY is 0 or 1.')


def panel_requests(state: dict, view: dict) -> list[dict]:
    requests = []
    for x in state['order']:
        args = [x] if view['anchor'] is None else ([x, view['anchor']] if view['vary'] == 0 else [view['anchor'], x])
        requests.append(validate_request(state, view['operation'], args))
    return requests


def expression(view: dict) -> str:
    if view['anchor'] is None:
        return view['operation'] + '(x)'
    args = ['x', view['anchor']] if view['vary'] == 0 else [view['anchor'], 'x']
    return view['operation'] + '(' + ', '.join(args) + ')'


def cache(state: dict) -> dict:
    return {key(r['operation'], r['args']): r for r in state['records']}


def add_records(state: dict, records: list[dict]) -> None:
    values = cache(state)
    for record in records:
        if 'error' in record:
            continue
        validate_request(state, record['operation'], record['args'])
        if record['source'] != state['source'] or record['value'] not in state['schema']['elements']:
            raise ValueError('Invalid native response.')
        ident = key(record['operation'], record['args'])
        if ident in values and values[ident]['value'] != record['value']:
            raise ValueError('Native response conflicts with an earlier observation.')
        if ident not in values:
            state['records'].append(record)
            values[ident] = record


def text(x, y, value, size=15, anchor='start', fill='#193241', weight='normal', family='DejaVu Sans,sans-serif') -> str:
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{escape(family, quote=True)}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(str(value))}</text>'


def render(state: dict) -> str:
    names = state['order']
    n = len(names)
    step = 43
    panel_width = 115 + n * step
    panel_height = 130 + n * 35
    columns = min(2, max(1, len(state['panels'])))
    rows = (len(state['panels']) + columns - 1) // columns
    width = max(1050, 45 + columns * (panel_width + 20))
    figure_height = 125 + rows * (panel_height + 25)
    card_width = width // 2 - 48
    caption_columns = max(1, (card_width - 24) // 8)
    caption_lines = []
    for card in state['cards']:
        caption = card.get('caption', '')
        lines = []
        if caption:
            for paragraph in caption.split('\n'):
                lines.extend(textwrap.wrap(paragraph, width=caption_columns, break_long_words=True, break_on_hyphens=False) or [''])
        caption_lines.append(lines)
    card_heights = [110 + 18 * max(0, len(lines) - 1) for lines in caption_lines]
    card_row_heights = [max(card_heights[i:i + 2]) + 16 for i in range(0, len(card_heights), 2)]
    cards_height = sum(card_row_heights)
    trace_height = 90 * len(state['traces'])
    note_lines = [textwrap.wrap(note, width=110) or [''] for note in state['notes']]
    notes_height = 28 * sum(len(lines) for lines in note_lines)
    height = figure_height + 80 + cards_height + trace_height + notes_height + 65
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#faf9f5"/>',
             text(24, 34, 'Literal comparison board · source ' + state['source'], 25, weight='bold'),
             text(24, 61, 'Each row fixes x. A ring marks the literal result on the printed native-name columns. ? means uninspected.', 14),
             text(24, 86, 'Choose operation, anchor and varying input; compare views; reorder all names; copy records; trace equal names; request cells.', 13),
             text(24, 109, f"{state['charged_requests']} / 256 native requests charged; {len(state['records'])} distinct cells retained. Coordinates imply no extra native law.", 13)]
    values = cache(state)
    for number, view in enumerate(state['panels']):
        col, row = number % columns, number // columns
        left = 20 + col * (panel_width + 20)
        top = 125 + row * (panel_height + 25)
        parts.append(f'<rect x="{left}" y="{top}" width="{panel_width}" height="{panel_height}" rx="7" fill="#ffffff" stroke="#a9bbc6"/>')
        parts.append(text(left + 15, top + 29, f'View {number + 1}: ' + expression(view), 19, weight='bold'))
        role = 'only argument varies' if view['anchor'] is None else f"argument {view['vary'] + 1} varies; argument {2 - view['vary']} is fixed"
        parts.append(text(left + 15, top + 52, role, 12))
        parts.append(text(left + 15, top + 78, 'input x', 12, weight='bold'))
        for j, name in enumerate(names):
            parts.append(text(left + 111 + j * step, top + 78, name, 12, anchor='middle'))
        for i, (name, request) in enumerate(zip(names, panel_requests(state, view))):
            y = top + 109 + 35 * i
            row_key = escape(key(request['operation'], request['args']), quote=True)
            parts.append(f'<g data-native-cell="{row_key}">')
            parts.append(text(left + 15, y + 5, name, 13))
            parts.append(f'<line x1="{left + 91}" x2="{left + panel_width - 12}" y1="{y}" y2="{y}" stroke="#e3e9ed"/>')
            record = values.get(key(request['operation'], request['args']))
            if record is None:
                parts.append(text(left + 94, y + 5, '?', 17, fill='#98611d'))
            else:
                x = left + 111 + names.index(record['value']) * step
                parts.append(f'<circle cx="{x}" cy="{y}" r="16" fill="#e7f0f4" stroke="#356e86" stroke-width="1.5"/>')
                parts.append(text(x, y + 4, record['value'], 10, anchor='middle'))
            parts.append('</g>')
        parts.append(text(left + 15, top + panel_height - 13, 'Result labels are literal. Nominal column order is not an algebraic order.', 11))
    card_top = figure_height + 10
    parts.append(text(24, card_top + 22, 'Copied records and proposed contexts', 20, weight='bold'))
    for i, card in enumerate(state['cards']):
        left = 24 + (i % 2) * (width // 2)
        top = card_top + 42 + sum(card_row_heights[:i // 2])
        record = values.get(key(card['operation'], card['args']))
        result = '?' if record is None else record['value']
        parts.append(f'<rect x="{left}" y="{top}" width="{card_width}" height="{card_heights[i]}" rx="6" fill="#edf3f5" stroke="#a9bbc6"/>')
        parts.append(text(left + 12, top + 25, f"Card {i + 1}: {card['operation']}({', '.join(card['args'])})", 16, weight='bold'))
        parts.append(text(left + 12, top + 49, 'Ordered arguments: ' + '; '.join(f'{j + 1} = {a}' for j, a in enumerate(card['args'])), 13))
        parts.append(text(left + 12, top + 74, 'Literal result: ' + result + (' (uninspected)' if record is None else ' (queried)'), 15))
        for line_number, line in enumerate(caption_lines[i]):
            parts.append(text(left + 12, top + 98 + 18 * line_number, line, 12, family='DejaVu Sans Mono,monospace'))
    y = card_top + 44 + cards_height
    for trace in state['traces']:
        parts.append(text(24, y + 25, 'Trace ' + ' → '.join(str(i) for i in trace['cards']), 16, weight='bold'))
        for j, description in enumerate(trace['joins']):
            parts.append(text(24, y + 49 + j * 18, description, 12))
        y += 90
    if state['notes']:
        parts.append(text(24, y + 23, 'Reader annotations — claims are not native observations', 16, weight='bold'))
        y += 47
        for lines in note_lines:
            for line in lines:
                parts.append(text(24, y, line, 13)); y += 28
    parts.append('</svg>')
    return ''.join(parts)


def snapshot(work: Path, state: dict, action: dict) -> dict:
    sequence = len(state['events'])
    event = {'sequence': sequence, 'utc': stamp(), **action}
    state['events'].append(event)
    folder = work / 'states' / f'{sequence:03d}'
    folder.mkdir(parents=True, exist_ok=False)
    write_json(folder / 'state.json', state)
    svg = folder / 'figure.svg'
    svg.write_text(render(state))
    png = folder / 'figure.png'
    subprocess.run(['inkscape', str(svg), '--export-type=png', '--export-filename=' + str(png)],
                   check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    hashes = {p.name: digest(p.read_bytes()) for p in [folder / 'state.json', svg, png]}
    write_json(folder / 'manifest.json', {'action': event, 'sha256': hashes})
    write_json(work / 'state.json', state)
    return {'state': str(folder / 'state.json'), 'svg': str(svg), 'png': str(png),
            'sequence': sequence, 'charged_requests': state['charged_requests'],
            'distinct_observations': len(state['records'])}


def obtain(work: Path, state: dict, requests: list[dict], prediction: str | None, reason: str, repeat: bool) -> dict:
    values = cache(state)
    submitted, seen = [], set()
    cached = 0
    for request in requests:
        validate_request(state, request['operation'], request['args'])
        ident = key(request['operation'], request['args'])
        if not repeat and (ident in values or ident in seen):
            cached += 1
        else:
            submitted.append(request)
        seen.add(ident)
    if state['charged_requests'] + len(submitted) > 256:
        raise ValueError('The proposed observation would exceed the 256-request allowance.')
    sequence = len(state['events'])
    folder = work / 'acquisitions' / f'{sequence:03d}'
    folder.mkdir(parents=True, exist_ok=False)
    before = {'utc': stamp(), 'source': state['source'], 'role': state['role'],
              'evidence_sha256': digest(json.dumps(state['records'], sort_keys=True).encode()),
              'charged_requests_before': state['charged_requests'], 'prediction': prediction,
              'reason': reason, 'requested': submitted, 'cached_cells_used_without_query': cached,
              'explicit_repeat': repeat}
    write_json(folder / 'before-query.json', before)
    write_json(folder / 'requests.json', submitted)
    if submitted:
        output = folder / 'native.jsonl'
        command = [sys.executable, str(PROJECT / 'sources/query.py'), state['role'], state['source'],
                   '@' + str((folder / 'requests.json').resolve()), '--out', str(output.resolve())]
        process = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        (folder / 'query-stdout.txt').write_text(process.stdout)
        (folder / 'query-stderr.txt').write_text(process.stderr)
        if process.returncode:
            raise RuntimeError('Native interface failed; inspect the preserved acquisition files. Do not retry blindly.')
        records = read_records(output)
        if len(records) != len(submitted):
            raise RuntimeError('Native output count differs from submitted requests; stop and inspect the ledger.')
        state['charged_requests'] += len(submitted)
        add_records(state, records)
    else:
        (folder / 'native.jsonl').write_text('')
    return snapshot(work, state, {'kind': 'observation', 'before_query': str(folder.relative_to(work) / 'before-query.json'),
                                 'submitted_cells': len(submitted), 'cached_cells': cached})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('--schema', type=Path, required=True)
    init.add_argument('--source', required=True)
    init.add_argument('--role', required=True)
    init.add_argument('--records', type=Path, required=True)
    init.add_argument('--views', nargs='+', required=True)
    view = commands.add_parser('view')
    view.add_argument('--views', nargs='+', required=True)
    order = commands.add_parser('order')
    order.add_argument('--labels', nargs='+', required=True)
    collect = commands.add_parser('collect')
    collect.add_argument('--views', nargs='+', required=True)
    collect.add_argument('--reason', required=True)
    collect.add_argument('--prediction')
    collect.add_argument('--repeat', action='store_true')
    ask = commands.add_parser('ask')
    ask.add_argument('--operation', required=True)
    ask.add_argument('--args', nargs='+', required=True)
    ask.add_argument('--reason', required=True)
    ask.add_argument('--prediction')
    ask.add_argument('--repeat', action='store_true')
    pin = commands.add_parser('pin')
    pin.add_argument('--operation', required=True)
    pin.add_argument('--args', nargs='+', required=True)
    pin.add_argument('--caption', default='')
    trace = commands.add_parser('trace')
    trace.add_argument('--cards', nargs='+', type=int, required=True)
    note = commands.add_parser('note')
    note.add_argument('--text', required=True)
    replay = commands.add_parser('replay')
    replay.add_argument('--output-dir', type=Path, required=True)
    redraw = commands.add_parser('redraw', help='Export corrected layouts without changing historical states.')
    redraw.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    work = args.work.resolve()
    if args.command == 'init':
        if (work / 'state.json').exists():
            parser.error('Workspace already initialized; use its existing state.')
        schema = json.loads(args.schema.read_text())['sources'][args.source]
        state = {'version': 1, 'source': args.source, 'role': args.role, 'schema': schema,
                 'order': list(schema['elements']), 'records': [], 'panels': [],
                 'cards': [], 'traces': [], 'notes': [], 'events': [], 'charged_requests': 0}
        records = read_records(args.records)
        if len(records) > 96:
            parser.error('Initial acquisition exceeds the predeclared 96-cell maximum.')
        add_records(state, records)
        state['charged_requests'] = len(records)
        state['panels'] = [panel(state, p) for p in args.views]
        result = snapshot(work, state, {'kind': 'initial_delivery', 'initial_cells': len(records)})
    elif args.command in ['replay', 'redraw']:
        output = args.output_dir.resolve()
        if output == work or work in output.parents:
            parser.error('Choose a replay directory outside the historical working directory.')
        if output.exists() and any(output.iterdir()):
            parser.error('Replay output must be empty.')
        output.mkdir(parents=True, exist_ok=True)
        matches = {}
        for folder in sorted((work / 'states').iterdir()):
            state = json.loads((folder / 'state.json').read_text())
            out = output / folder.name
            out.mkdir()
            (out / 'figure.svg').write_text(render(state))
            subprocess.run(['inkscape', str(out / 'figure.svg'), '--export-type=png',
                            '--export-filename=' + str(out / 'figure.png')],
                           check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            for name in ['figure.svg', 'figure.png']:
                matches[folder.name + '/' + name] = digest((out / name).read_bytes()) == digest((folder / name).read_bytes())
        if args.command == 'replay':
            assert all(matches.values()), matches
        result = {'native_requests': 0, 'byte_matches': matches,
                  'status': 'passed' if all(matches.values()) else 'corrected_layout_exported',
                  'historical_files_changed': False}
        write_json(output / (args.command + '.json'), result)
    else:
        state = json.loads((work / 'state.json').read_text())
        if args.command == 'view':
            state['panels'] = [panel(state, p) for p in args.views]
            result = snapshot(work, state, {'kind': 'view_choice', 'views': args.views})
        elif args.command == 'order':
            if len(args.labels) != len(state['order']) or set(args.labels) != set(state['order']):
                parser.error('Supply each native identifier exactly once.')
            state['order'] = args.labels
            result = snapshot(work, state, {'kind': 'global_order', 'labels': args.labels})
        elif args.command == 'collect':
            views = [panel(state, p) for p in args.views]
            state['panels'] = views
            requests = [r for v in views for r in panel_requests(state, v)]
            result = obtain(work, state, requests, args.prediction, args.reason, args.repeat)
        elif args.command == 'ask':
            request = validate_request(state, args.operation, args.args)
            result = obtain(work, state, [request], args.prediction, args.reason, args.repeat)
        elif args.command == 'pin':
            request = validate_request(state, args.operation, args.args)
            state['cards'].append({**request, 'caption': args.caption})
            result = snapshot(work, state, {'kind': 'copy_record', 'card': len(state['cards'])})
        elif args.command == 'trace':
            if not 2 <= len(args.cards) <= 4:
                parser.error('A trace uses two to four numbered copied cards.')
            if any(i < 1 or i > len(state['cards']) for i in args.cards):
                parser.error('Unknown copied-card number.')
            values, joins = cache(state), []
            for first, second in zip(args.cards, args.cards[1:]):
                a, b = state['cards'][first - 1], state['cards'][second - 1]
                record = values.get(key(a['operation'], a['args']))
                if record is None:
                    parser.error('A trace cannot silently replace an uninspected result.')
                positions = [i + 1 for i, label in enumerate(b['args']) if label == record['value']]
                if not positions:
                    parser.error('The earlier result does not equal an argument in the next card.')
                joins.append(f"Card {first} result {record['value']} equals card {second} argument position(s) {positions}.")
            state['traces'].append({'cards': args.cards, 'joins': joins})
            result = snapshot(work, state, {'kind': 'trace_equal_native_names', 'cards': args.cards})
        elif args.command == 'note':
            state['notes'].append(args.text)
            result = snapshot(work, state, {'kind': 'reader_annotation', 'text': args.text})
        else:
            raise AssertionError(args.command)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
