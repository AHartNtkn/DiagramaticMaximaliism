#!/usr/bin/env python3
"""Render finite and uniform linked-witness artefacts as self-contained interactive diagrams.

The browser receives only the emitted source atlas/local legend, explicit task
metadata, visible authorized-lift pairs, and displayed certificates. It does not
consult a hidden copy of the original transition brief. No external libraries,
fonts, images, or network requests are needed.
"""

import argparse
import copy
import html
import json
from pathlib import Path


def _require(test, message):
    if not test:
        raise ValueError(message)


def _names(values, label):
    _require(isinstance(values, list) and values and
             all(isinstance(v, str) for v in values), label + ' must be nonempty string names')
    _require(len(values) == len(set(values)), label + ' names must be distinct')


def _ports(rows, identity):
    names = list(rows[0]['ports'])
    destinations = {r[identity] for r in rows}
    for row in rows:
        _require(isinstance(row.get('readings'), dict), 'Each semantic row needs visible readings')
        _require(isinstance(row.get('ports'), dict) and set(row['ports']) == set(names),
                 'Every row must show the same complete command-port list')
        for name, successor in row['ports'].items():
            _require(isinstance(name, str), 'Command names must be strings')
            _require(successor is None or successor in destinations, 'Unknown successor in visible edit port')
    return names


def _reading_literals(rows):
    for row in rows:
        row['readingText'] = {r: json.dumps(value, ensure_ascii=False, sort_keys=True,
                                            separators=(',', ':'), allow_nan=False)
                              for r, value in row['readings'].items()}


def interaction_model(artifact):
    """Extract and validate only data used by visible semantic readers."""
    _require(isinstance(artifact, dict), 'An artefact must be a JSON dictionary')
    kind = artifact.get('kind')
    _require(kind in ('finite', 'uniform'), 'Expected a finite or uniform artefact')
    view = artifact.get('view', {})
    if kind == 'finite':
        rows = copy.deepcopy(view.get('source_rows', []))
        targets = copy.deepcopy(view.get('target_rows', []))
        _names([r.get('w') for r in rows], 'Source')
        _names([r.get('v') for r in targets], 'Target')
        edits = _ports(rows, 'w')
        _reading_literals(rows)
        target_names = {r['v'] for r in targets}
        for row in rows:
            _require(row.get('target') in target_names, 'Unknown projected target in source row')
        by_source = {r['w']: r for r in rows}
        for target in targets:
            expected = [r['w'] for r in rows if r['target'] == target['v']]
            _require(target.get('fibre') == expected, 'Target fibre disagrees with visible projection rows')
            _require(isinstance(target.get('readings'), dict), 'Target readings must be visible')
            _require(isinstance(target.get('possible'), dict), 'Possible source readings must be visible')
            _require(isinstance(target.get('inference'), dict), 'Target inference certificates must be visible')
            for reading, inference in target['inference'].items():
                _require(reading in target['possible'], 'Missing possible reading values')
                pair = inference.get('counterexample')
                if pair is not None:
                    _require(isinstance(pair, list) and len(pair) == 2 and
                             all(w in expected for w in pair), 'Invalid refusal counterexample names')
                    _require(all(reading in by_source[w]['readings'] for w in pair),
                             'Refusal reading is absent from source rows')
            target['possibleText'] = {r: [json.dumps(v, ensure_ascii=False, sort_keys=True,
                                                    separators=(',', ':'), allow_nan=False) for v in values]
                                      for r, values in target['possible'].items()}
        _reading_literals(targets)
        brief = artifact.get('brief', {})
        tasks = copy.deepcopy(brief.get('tasks', {}))
        for name in ('source', 'target', 'retain'):
            tasks.setdefault(name, [])
        tasks.setdefault('exact', False)
        lifts = copy.deepcopy(brief.get('lifts', {}))
        _require(isinstance(lifts, dict), 'Lift relations must be named')
        for name, pairs in lifts.items():
            _require(isinstance(name, str) and isinstance(pairs, list), 'Invalid lift relation')
            for pair in pairs:
                _require(isinstance(pair, list) and len(pair) == 2 and
                         all(w in by_source for w in pair), 'Unknown source in authorized lift pair')
        for r in tasks['retain']:
            _require(all(r in row['readings'] for row in rows), 'Retention reading must be visible in every source row')
        return {'kind': kind, 'sourceRows': rows, 'targetRows': targets, 'editNames': edits,
                'tasks': tasks, 'lifts': lifts,
                'keepSelection': bool(tasks['exact'] or tasks['source'] or tasks['target'] or
                                      tasks['retain'] or edits),
                'previews': copy.deepcopy(artifact.get('previews', [])),
                'requests': copy.deepcopy(artifact.get('requests', [])),
                'liftPreviews': copy.deepcopy(artifact.get('lift_previews', []))}
    n = artifact.get('n')
    _require(isinstance(n, int) and not isinstance(n, bool) and n >= 1, 'n must be a positive integer')
    legend = copy.deepcopy(view.get('local_legend', []))
    _names([r.get('state') for r in legend], 'Local state')
    bins = [r.get('label') for r in view.get('bins', [])]
    _names(bins, 'Projected label')
    edits = _ports(legend, 'state')
    _reading_literals(legend)
    _require(all(r.get('projected') in bins for r in legend), 'Unknown local projected label')
    start = copy.deepcopy(artifact.get('start_hist'))
    _require(isinstance(start, list) and len(start) == len(bins) and
             all(isinstance(c, int) and c >= 0 for c in start) and sum(start) == n,
             'The start histogram must assign n positions to the displayed bins')
    selected = copy.deepcopy(artifact.get('selected'))
    names = {r['state'] for r in legend}
    _require(selected is None or isinstance(selected, list) and len(selected) == n and
             all(a in names for a in selected), 'Selected word is not an assignment of the n positions')
    result = copy.deepcopy(artifact.get('result', {}))
    _require('success' in result and isinstance(result.get('failures'), list), 'Missing uniform outcome families')
    families = [result['success']] + result['failures']
    for family in families:
        _require(isinstance(family.get('allowed'), list) and len(family['allowed']) == n,
                 'Every family needs one allowed-state list per named position')
        _require(all(isinstance(a, list) and all(x in names for x in a) for a in family['allowed']),
                 'Unknown allowed local choice')
        _require(isinstance(family.get('layers'), list) and len(family['layers']) == n + 1,
                 'Every quota diagram needs n+1 layers')
        _require(isinstance(family.get('count'), int) and family['count'] >= 0,
                 'Family cardinality must be a nonnegative integer')
        # Counts can exceed JavaScript's exact Number range. They are display
        # strings; graph coordinates remain the explicit small integer quotas.
        family['count'] = str(family['count'])
        for layer in family['layers']:
            for pair in layer:
                _require(isinstance(pair, list) and len(pair) == 2 and
                         isinstance(pair[0], list) and len(pair[0]) == len(bins) and
                         all(isinstance(c, int) and c >= 0 for c in pair[0]) and
                         isinstance(pair[1], int) and pair[1] >= 0,
                         'Invalid quota/count record')
                pair[1] = str(pair[1])
    return {'kind': kind, 'n': n, 'legend': legend, 'bins': bins, 'editNames': edits,
            'startHist': start, 'script': copy.deepcopy(artifact.get('script', [])),
            'requested': copy.deepcopy(artifact.get('requested')), 'selected': selected,
            'result': result, 'tasks': copy.deepcopy(artifact.get('tasks', artifact.get('seed', {}).get('tasks', {})))}


def _text(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def _e(value):
    return html.escape(_text(value), quote=True)


def _table(headers, rows):
    return '<div class="table-scroll"><table><thead><tr>' + ''.join('<th>' + _e(h) + '</th>' for h in headers) + \
        '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + str(cell) + '</td>' for cell in row) + '</tr>' for row in rows) + \
        '</tbody></table></div>'


def _readings(values):
    return '<dl class="readings">' + ''.join('<dt>' + _e(k) + '</dt><dd>' +
                                             _e(json.dumps(v, ensure_ascii=False, sort_keys=True)) + '</dd>'
                                             for k, v in values.items()) + '</dl>'


def _failure(value):
    if value is None:
        return 'None'
    result = 'Step ' + str(value['step']) + ': ' + str(value['edit']) + ' disabled at ' + _text(value['state'])
    if 'position' in value:
        result += ', position ' + str(value['position'])
    return result


def _mismatch(value):
    return 'None' if value is None else 'Step ' + str(value['step']) + ': requested ' + _text(value['expected']) + \
        ', actual ' + _text(value['actual'])


def _execution(execution, script):
    rows = [[_e(i), _e('start' if i == 0 else script[i - 1]), _e(w), _e(execution['targets'][i])]
            for i, w in enumerate(execution['states'])]
    return '<article class="execution"><h4>Source execution from ' + _e(execution['origin']) + '</h4>' + \
        _table(['Step', 'Command', 'Actual source', 'Projected target'], rows) + \
        '<p><strong>First disabled step:</strong> ' + _e(_failure(execution.get('failure'))) + '</p>' + \
        '<p><strong>Projection mismatch:</strong> ' + _e(_mismatch(execution.get('mismatch'))) + '</p></article>'


def _finite_body(artifact, model):
    rows, targets = model['sourceRows'], model['targetRows']
    tasks = model['tasks']
    bits = ['<section><h2>Task contract</h2>', _readings(tasks),
            '<p>All declared reading values and command ports are exposed below. Required readings select the task contract; '
            'the reference atlas also shows the other supplied readings.</p></section>',
            '<section><h2>Linked source and target panes</h2><div class="split">',
            '<article class="panel"><h3>Actual selected source</h3><div id="selected-pane"></div></article>',
            '<article class="panel target"><label>Target to inspect or preview <select id="target-choice"></select></label>',
            '<div id="target-pane"></div></article></div><div id="retention-controls" class="retention"></div>',
            '<h3>Projection links and fibre groupings</h3><p>Each source row has one labelled target. '
            'A highlighted source is an actual selection; a target card denotes its entire fibre.</p>',
            '<div id="projection-diagram" class="diagram"></div></section>',
            '<section><h2>Source semantic atlas</h2><p>The rows are explicit semantic records. '
            'Each disabled port is marked ⊥; every enabled port names its actual successor.</p>']
    headers = ['Source', 'Visible reading values', 'Projected target'] + model['editNames'] + ['Select']
    table_rows = []
    for i, row in enumerate(rows):
        cells = [_e(row['w']), _readings(row['readings']), _e(row['target'])]
        cells += [('<span class="disabled">⊥ disabled</span>' if row['ports'][e] is None else
                   '<span class="enabled">→ ' + _e(row['ports'][e]) + '</span>') for e in model['editNames']]
        cells += ['<button type="button" data-select-source="' + str(i) + '">Select ' + _e(row['w']) + '</button>']
        table_rows.append('<tr data-source-index="' + str(i) + '">' + ''.join('<td>' + c + '</td>' for c in cells) + '</tr>')
    bits += ['<div class="table-scroll"><table><thead><tr>' + ''.join('<th>' + _e(h) + '</th>' for h in headers) +
             '</tr></thead><tbody>' + ''.join(table_rows) + '</tbody></table></div></section>',
             '<section><h2>Target fibre cards and inference certificates</h2><div class="card-grid">']
    by_source = {r['w']: r for r in rows}
    for target in targets:
        bits += ['<article class="fibre-card"><h3>' + _e(target['v']) + '</h3>',
                 _readings(target['readings']), '<p><strong>Fibre:</strong> ' + _e(target['fibre']) + '</p>']
        for r, values in target['possible'].items():
            inference = target['inference'].get(r, {})
            bits += ['<p><strong>' + _e(r) + ':</strong> ' + ('Exact' if inference.get('descends') else 'Possible') +
                     ' ' + _e(values) + '</p>']
            pair = inference.get('counterexample')
            if pair:
                bits += ['<p class="certificate">Refused exact inference: ' + _e(pair[0]) + ' gives ' +
                         _e(by_source[pair[0]]['readingText'][r]) + '; ' + _e(pair[1]) + ' gives ' +
                         _e(by_source[pair[1]]['readingText'][r]) + '. Both project to ' + _e(target['v']) + '.</p>']
        for command, inference in target.get('edit_inference', {}).items():
            bits += ['<p><strong>Projected command ' + _e(command) + ':</strong> ' +
                     ('Exact from this target.' if inference['descends'] else 'Depends on the source choice.') + '</p>',
                     _table(['Source', 'One-step outcome'], [[_e(w), _e(value)]
                            for w, value in inference['outcomes'].items()])]
            if inference.get('counterexample'):
                bits += ['<p class="certificate">Refused exact edit inference: source pair ' +
                         _e(inference['counterexample']) + ' has different one-step outcomes.</p>']
        bits += ['</article>']
    bits += ['</div></section><section><h2>Whole-sequence target-only preview</h2>',
             '<p>Start from every source in the inspected target fibre and transport each through the complete sequence. '
             'The preview never replaces the selected or retained source.</p>',
             '<div class="form-grid"><label>Command sequence, as a JSON array<textarea id="script-input" rows="2">',
             _e(model['previews'][0]['script'] if model['previews'] else []),
             '</textarea></label><label>Requested projected trace, as a JSON array or null<textarea id="requested-input" rows="2">',
             _e(model['previews'][0].get('requested') if model['previews'] else None),
             '</textarea></label></div><button id="preview-run" type="button">Preview from inspected target</button>',
             '<div id="trace-output" aria-live="polite"></div></section>']
    if model['lifts']:
        bits += ['<section><h2>Authorized target updates</h2><p>All allowed source-successor pairs are shown here. '
                 'Multiple lifts remain a family until an explicit choice is made. A unique lift is marked as forced.</p>',
                 _table(['Relation', 'Starting source', 'Authorized successor', 'Requested target'],
                        [[_e(name), _e(pair[0]), _e(pair[1]), _e(by_source[pair[1]]['target'])]
                         for name, pairs in model['lifts'].items() for pair in pairs]),
                 '<div class="inline-form"><label>Relation <select id="lift-name"></select></label>',
                 '<label>Requested target <select id="lift-target"></select></label>',
                 '<button type="button" id="lift-run">Inspect lifts of selected source</button>',
                 '<button type="button" id="target-lift-run">Preview lifts from inspected target</button></div>',
                 '<div id="lift-output" aria-live="polite"></div></section>']
    else:
        bits += ['<div id="lift-output"></div>']
    for index, preview in enumerate(model['previews']):
        bits += ['<section><h2>Supplied trace control ' + str(index + 1) + '</h2><p>Starting information: ' +
                 _e(preview['start']) + '; commands: ' + _e(preview['script']) + '; requested trace: ' +
                 _e(preview.get('requested')) + '.</p>',
                 '<button type="button" data-preview-index="' + str(index) + '">Replay this control from visible rows</button>']
        result = preview['result']
        bits += ['<p>Compatible original sources: ' + _e(result['compatible']) + '.</p>']
        bits += [_execution(ex, preview['script']) for ex in result['executions']]
        certificate = result.get('certificate')
        if certificate:
            bits += ['<h3>Incompatible-trace certificate</h3>',
                     _table(['Original source', 'Earliest rejecting fact'],
                            [[_e(r['origin']), _e(_failure(r['reason']) if r['reason']['kind'] == 'disabled'
                                                  else _mismatch(r['reason']))] for r in certificate['reasons']])]
        bits += ['</section>']
    for request in model['requests']:
        result = request['result']
        bits += ['<section><h2>Supplied authorized-lift control</h2><p>Source ' + _e(request['source']) +
                 ', relation ' + _e(request['lift']) + ', requested target ' + _e(request['target']) + '.</p>',
                 '<p>Explicit choice: ' + _e(request.get('choice')) + '; input policy: ' + _e(request.get('policy')) + '.</p>',
                 _readings({k: result.get(k) for k in ('status', 'eligible', 'selected', 'forced_loss', 'joint_preservable')}),
                 _table(['Authorized successor', 'Preserved named readings', 'Lost named readings'],
                        [[_e(r['w']), _e(r['preserved']), _e(r['lost'])] for r in result['retention']])]
        if result.get('symmetry_obstruction'):
            bits += ['<h3>Equivariance obstruction</h3><p>The source, relation and requested target alone leave no symmetry-invariant choice. A chosen successor or a supplied tie-breaking policy adds information to that request.</p><pre>' +
                     _e(json.dumps(result['symmetry_obstruction'], ensure_ascii=False, indent=2)) + '</pre>']
        bits += ['</section>']
    for index, preview in enumerate(model['liftPreviews']):
        result = preview['result']
        bits += ['<section><h2>Supplied target-only authorized-lift preview</h2><p>Initial target ' +
                 _e(preview['start_target']) + ', relation ' + _e(preview['lift']) + ', requested target ' +
                 _e(preview['target']) + '. Original sources are retained as distinct first coordinates.</p>',
                 '<button type="button" data-target-lift-index="' + str(index) +
                 '">Replay target-only lift preview from visible rows</button>',
                 _table(['Original source', 'Authorized successor'], [[_e(w), _e(z)] for w, z in result['pairs']]),
                 _table(['Original source', 'Eligible successors', 'Unavoidable named loss', 'Joint preservation'],
                        [[_e(item['source']), _e(item['result']['eligible']),
                          _e(item['result']['forced_loss']) if item['result']['eligible'] else 'No authorized change',
                          _e(item['result']['joint_preservable']) if item['result']['eligible'] else 'No authorized change']
                         for item in result['source_results']]),
                 '<p>No selected or paused source is consulted or changed by this preview. Choose an explicit source '
                 'before applying an authorized successor.</p></section>']
    quotient = artifact.get('view', {}).get('quotient')
    if quotient is not None:
        bits += ['<section><h2>Stable task quotient</h2><p>Rows in one displayed class agree under the compiled task signature. '
                 'This reference UI retains a source identity when future selected behavior is required.</p>',
                 _table(['Class', 'Source identities'], [[_e(i), _e(block)] for i, block in enumerate(quotient)]), '</section>']
    return ''.join(bits)


def _uniform_body(artifact, model):
    bits = ['<section><h2>Named position diagram</h2><p>Positions are named by the integers 0 through ' +
            str(model['n'] - 1) + '. Each tile displays its local readings and every named edit port. '
            'Projection links meet the labelled histogram lanes.</p>',
            '<div class="inline-form"><label>Explicit word as a JSON array <input id="word-input" size="50"></label>',
            '<button id="word-choose" type="button">Select this explicit word</button></div>',
            '<div class="split uniform-split"><article class="panel"><h3>Actual selected source positions</h3>',
            '<div id="selected-pane"></div></article><article class="panel target"><div id="target-pane"></div></article></div>',
            '<div id="retention-controls" class="retention"></div><div id="projection-diagram" class="diagram"></div>',
            '<button id="selected-preview" type="button">Replay supplied commands from actual selection</button>',
            '<div id="trace-output" aria-live="polite"></div><div id="lift-output"></div></section>',
            '<section><h2>Local reading and edit legend</h2><p>This is the complete visible local transition rule. '
            'The browser reads this table to edit a named position; it does not consult the original seed.</p>']
    bits += [_table(['Local state', 'Projected label', 'Reading values'] + model['editNames'],
                    [[_e(r['state']), _e(r['projected']), _readings(r['readings'])] +
                     [('<span class="disabled">⊥ disabled</span>' if r['ports'][e] is None else
                       '<span class="enabled">→ ' + _e(r['ports'][e]) + '</span>') for e in model['editNames']]
                     for r in model['legend']]), '</section>',
             '<section class="preview-anchor"><h2>Supplied target-only preview</h2>',
             '<p><strong>Fixed starting histogram:</strong> ' + _e(dict(zip(model['bins'], model['startHist']))) +
             '. This preview always uses that histogram, even after a selected source is edited above.</p>',
             '<p><strong>Prescribed command sequence:</strong> ' + _e(model['script']) + '</p>',
             '<p><strong>Requested histogram trace:</strong> ' + _e(model['requested']) + '</p>',
             '<p>A displayed example is one compatible source execution. Choosing it is a new explicit selection, '
             'not recovery of a paused original. Counts and quota layers remain exact decimal strings at sizes above '
             'JavaScript’s exact integer range.</p>']
    outcome = artifact.get('result', {})
    counters = {name: outcome[name] for name in ('fibre_count', 'defined_count', 'projection_rejected') if name in outcome}
    if counters:
        bits += [_readings(counters), '<p>The successful compatible count applies the requested target trace. '
                 'The projection-rejected count covers fully defined executions excluded by that trace. '
                 'First-disabled families record the other original sources independently of that filter.</p>']
    bits += ['<div id="family-panels"></div></section>']
    if 'local_histories' in outcome:
        bits += ['<section><h2>Whole local histories used by the quota construction</h2>',
                 '<p>Each row fixes one initial local state at one named position and carries it through every edit '
                 'of that position. The changes list gives global step numbers. A rejected local choice is never '
                 'replaced by a fresh state at a later step.</p>',
                 _table(['Position', 'Initial local state', 'Changes at global steps', 'First disabled step',
                         'Allowed in the successful requested family'],
                        [[_e(i), _e(history['initial']), _e(history['changes']), _e(history['failure']),
                          _e(history['initial'] in outcome['success']['allowed'][i])]
                         for i, histories in enumerate(outcome['local_histories']) for history in histories]),
                 '</section>']
    selected_trace = artifact.get('result', {}).get('selected_trace')
    if selected_trace:
        bits += ['<section><h2>Supplied selected-source trace</h2><p>This is the execution of the source supplied in the artefact. '
                 'It is separate from later interactive selections.</p>', _execution(selected_trace, model['script']), '</section>']
    return ''.join(bits)


CSS = r"""
:root{color-scheme:light;--ink:#19302d;--muted:#526663;--border:#c8d8d2;--green:#13634e;--paper:#f7faf8;--orange:#8e401e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{background:#183b32;color:#fff;padding:34px max(22px,calc((100vw - 1440px)/2));border-bottom:6px solid #bd9970}
header .eyebrow{text-transform:uppercase;letter-spacing:.14em;font-size:12px;color:#ccdfd6}h1{font-size:clamp(25px,3vw,40px);line-height:1.15;margin:8px 0 14px}header p{max-width:1000px;color:#e0ece7;margin:0}
main{max-width:1484px;margin:auto;padding:22px}section{margin:0 0 26px;background:white;border:1px solid var(--border);border-radius:10px;padding:23px}
h2{font-size:23px;line-height:1.25;margin:0 0 13px}h3{font-size:18px;line-height:1.35;margin:16px 0 9px}h4{font-size:15px;margin:12px 0 8px}p{margin:8px 0 13px}.note,small{font-size:13px;color:var(--muted)}
.split{display:grid;grid-template-columns:1fr 1fr;gap:18px}.uniform-split{grid-template-columns:minmax(0,3fr) minmax(250px,1fr)}.panel{padding:16px;border:1px solid var(--border);border-radius:7px;background:#fcfdfc;min-width:0}.target{background:#edf5f0}
.readings{display:grid;grid-template-columns:minmax(80px,auto) 1fr;gap:3px 14px;margin:7px 0;font-size:13px}.readings dt{font-weight:650;overflow-wrap:anywhere}.readings dd{margin:0;overflow-wrap:anywhere}
.table-scroll{overflow-x:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:13px}th{text-align:left;background:#edf3ef;font-weight:650}td,th{padding:9px 11px;border:1px solid #d4dfd9;vertical-align:top;overflow-wrap:anywhere}tr.selected-row td{background:#fff1df}
button,select,input,textarea{font:inherit}button{cursor:pointer;border:1px solid #1f7158;background:#20684f;color:#fff;border-radius:5px;padding:8px 11px;line-height:1.3;margin:4px 6px 4px 0;font-size:13px}button:hover{background:#134d3a}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #db9a3e;outline-offset:2px}button:disabled{background:#f0f1ef;border-color:#c7ccc7;color:#66736c;cursor:not-allowed}.quiet{background:white;color:#275c4a}
input,textarea,select{border:1px solid #91a99d;border-radius:4px;padding:7px;background:#fff;color:#19302d;max-width:100%}textarea{width:100%;font:13px/1.5 ui-monospace,monospace}label{font-size:13px;font-weight:650;display:block}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}.inline-form{display:flex;gap:12px;flex-wrap:wrap;align-items:end;margin:13px 0}
.retention{margin:15px 0;padding:13px;background:#f7f4eb;border:1px solid #dbcfb8;border-radius:6px}.status{position:sticky;top:0;z-index:3;max-width:1440px;margin:0 auto 18px;padding:11px 16px;background:#e4f0e7;border:1px solid #aac7b3;border-radius:6px;min-height:45px}.bad{background:#fff1e9;border-color:#d99d7b}.bad-text{color:#8c3315}
.card-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:15px}.fibre-card{padding:16px;border:1px solid #94b6a8;border-radius:7px;background:#f1f7f3}.certificate{border-left:4px solid #bc6b39;padding:7px 11px;background:#fff4eb;font-size:13px}.disabled{color:#805f51}.enabled{color:#155b43}.empty{padding:20px;border:1px dashed #b8c6be;color:#53685e}
.diagram svg,.quota-graph svg{display:block;width:100%;height:auto;max-height:900px;overflow:visible}.diagram{margin:14px 0;overflow:auto}.execution{padding:13px;border:1px solid #ccd8cf;border-radius:5px;margin:14px 0;background:#fff}.family{background:#fbfcfa;margin:18px 0;padding:18px;border:1px solid #c1d3c5}.preview-anchor{border-top:5px solid #4b7963}
.position-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}.position-tile{padding:10px;border:1px solid #ccad87;border-radius:6px;background:#fff7eb}.position-tile h4{margin:0 0 5px}.position-tile strong{font-size:19px}.position-tile .readings{grid-template-columns:auto 1fr;font-size:12px}.position-tile button{font-size:11px;padding:5px 7px}.projection-label{font-size:12px;color:#745129}
.bin-lane{margin:12px 0 20px}.bar{height:14px;background:#dfe9e1;border:1px solid #bbcdc0;margin:5px 0}.bar-fill{height:100%;background:#477c62}.histogram small{display:block}.ports{display:flex;flex-wrap:wrap;align-items:start}details{margin:12px 0}summary{cursor:pointer;font-weight:650}pre{font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f4f0;padding:12px;border:1px solid #d0dbd2}.conventions{background:#f2f4ed}
footer{max-width:1440px;margin:0 auto;padding:0 22px 35px;color:#63756b;font-size:12px}@media(max-width:850px){.split,.uniform-split,.form-grid{grid-template-columns:1fr}main{padding:12px}section{padding:16px}.status{position:static}.diagram svg,.quota-graph svg{min-width:620px;max-height:none}}
@media print{button,input,textarea,select,.status{display:none}body{background:white}header{color:#19302d;background:white;border-color:#789785}header p,header .eyebrow{color:#19302d}section{break-inside:avoid}main{max-width:none;padding:0}.split{grid-template-columns:1fr 1fr}}
"""


def render(artifact):
    """Return one complete HTML document for a generated JSON artefact."""
    model = interaction_model(artifact)
    default_title = 'Finite linked views' if model['kind'] == 'finite' else 'Uniform linked views · n=' + str(model['n'])
    title = artifact.get('brief', {}).get('name', default_title)
    if not title:
        title = 'Finite linked views'
    body = _finite_body(artifact, model) if model['kind'] == 'finite' else _uniform_body(artifact, model)
    conventions = artifact.get('conventions', artifact.get('view', {}).get('conventions', {}))
    body += ('<section class="conventions"><h2>Chosen conventions and information accounting</h2>'
        '<p>The projection determines target membership; readings determine displayed values; partial edits determine enabled ports; '
        'authorized relations determine eligible lift families. Fixed rows, input-order columns, colours, rectangles, arrows and '
        'buttons are drawing and interaction conventions chosen by this renderer. Screen order does not prefer a lift.</p>' \
        '<p>This is a reference interface, not a compact-storage implementation. Its source-dependent records are the active '
        'source selection or word, at most one paused source selection or word, and displayed selected-source transcripts. '
        'Highlights and position layouts are derived from those records; target bars depend on the target counts. The complete '
        'atlas or local legend and supplied query certificates are fixed input data. If a new example is chosen while an original '
        'is paused, both source records are retained and disclosed. No sharp memory, reading-cost or edit-cost claim is made '
        'for the DOM, browser caches or serialized name strings.</p>')
    if conventions:
        body += '<details><summary>Generator convention record</summary><pre>' + \
            _e(json.dumps(conventions, ensure_ascii=False, indent=2)) + '</pre></details>'
    body += '</section>'
    serialized = json.dumps(model, ensure_ascii=False, separators=(',', ':'))
    for char, escaped in [('<', '\\u003c'), ('>', '\\u003e'), ('&', '\\u0026'),
                          ('\u2028', '\\u2028'), ('\u2029', '\\u2029')]:
        serialized = serialized.replace(char, escaped)
    script = Path(__file__).with_name('renderer_helpers.js').read_text(encoding='utf-8')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>' + _e(title) + \
        '</title><style>' + CSS + '</style></head><body><header>' \
        '<h1>' + _e(title) + '</h1><p>Read an actual selected source, inspect the possibilities of a target, '
        'and preserve the distinction between a compatible example and a retained original.</p></header><main>' \
        '<div id="status" class="status" role="status" aria-live="polite">Select a source or inspect a target family.</div>' + body + \
        '<noscript><section><h2>Interaction requires JavaScript</h2><p>The finite semantic atlas and supplied finite certificates '
        'remain readable. Enable JavaScript to operate selections, local edits, and quota graphs.</p></section></noscript>' \
        '</main><footer>All data and interaction code are embedded in this file. No network access is used.</footer>' \
        '<script type="application/json" id="linked-witness-data">' + serialized + '</script><script>' + script + '</script></body></html>\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Generated finite or uniform JSON artefact')
    parser.add_argument('-o', '--output', type=Path, required=True, help='Self-contained HTML output')
    args = parser.parse_args(argv)
    try:
        artifact = json.loads(args.input.read_text(encoding='utf-8'))
        page = render(artifact)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(page, encoding='utf-8')
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, 'render: ' + str(exc) + '\n')
    print(args.output)


if __name__ == '__main__':
    main()
