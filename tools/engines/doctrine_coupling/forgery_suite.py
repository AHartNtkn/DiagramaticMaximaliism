#!/usr/bin/env python3
"""Self-contained adversarial replay for the Q91 receipt algebra.

Uses only the Python standard library and invokes the producer/checker as
subprocesses. The verifier is copied into a temporary directory without any
sibling implementation modules and always launched with -I from another cwd.
No imported function from engine.py or checker.py supplies an expectation.
"""
import argparse
import copy
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile


ROOT = pathlib.Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':'), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode('utf-8')).hexdigest()


def store(path, value):
    pathlib.Path(path).write_text(canonical(value) + '\n', encoding='utf-8')


def fixture():
    contexts = ['ctx0', 'ctx1']

    def atom(name, kernel, data, scope=None, bind=None, cost=None):
        return {'id': name, 'doctrine_tag': kernel, 'kernel': kernel,
                'scope': list(contexts if scope is None else scope),
                'base_cost_vector': ['0', '0', '0'] if cost is None else cost,
                'data': data, 'bind': bind}

    def binding(source):
        return {'source': source, 'source_key': 'point', 'target_key': 'point'}

    def reader(norm='L_inf', separation='2', bad=False, point=None):
        return {'states': ['left', 'right'],
                'observations': {'visual': ['left', 'right'], 'linear': [0, 1]},
                'tasks': [{'id': 'distinguish', 'values': [0, 1]}],
                'cues': [{'id': 'visible', 'fires': [True, True],
                          'truth': [True, not bad]}],
                'metric': {'points': [['0', '0'], [separation, '0']],
                           'labels': [0, 1], 'norm_tag': norm,
                           'scale_denominator': '1', 'space': 'plane'},
                'point': point, 'matrix': [['1', '0']], 'offset': ['0']}

    triangle = {'A': [['-1', '0'], ['0', '-1'], ['1', '1']],
                'b': ['0', '0', '2'], 'point': ['2', '2'],
                'weights': ['1', '1'], 'law_ids': ['nonnegative_u', 'nonnegative_v', 'sum_bound']}
    region = copy.deepcopy(triangle)
    region['point'] = None
    product = {'A': [['-1', '0'], ['1', '0'], ['0', '-1'], ['0', '1']],
               'b': ['0', '2', '0', '2'], 'point': ['3', '-1'], 'weights': ['1', '1']}
    native_profile = {'A': ['native_identity'], 'L': [], 'E': [], 'U': []}
    native_input = {'finite_subject': [0, 1]}
    native_output = {'schema': 'test.external/1', 'law_profile': copy.deepcopy(native_profile),
                     'proof': {'sound': False}}
    external = {
        'source_schema': 'test.external/1', 'source_input': native_input,
        'source_output': native_output, 'source_input_sha256': digest(native_input),
        'source_output_sha256': digest(native_output), 'law_profile': copy.deepcopy(native_profile),
        'sound': False, 'degraded_cues': ['["proof","sound"]'],
        'cost_vector': ['0', '0', '0'], 'exact_margin': None,
        'norm_tag': 'none', 'scale_denominator': '1',
        'native_checker': {'status': 'external', 'name': 'synthetic-attestation'},
        'source_pin': 'synthetic-finite-fixture/1',
        'scope_note': 'An opaque attestation used only to test provenance preservation.'}
    atoms = [
        atom('algebra', 'finite_algebra', {
            'sorts': {'S': 2}, 'operations': {'id': {'inputs': ['S'], 'output': 'S', 'table': [0, 1]}},
            'laws': [{'id': 'identity', 'variables': ['S'],
                      'left': ['op', 'id', ['var', 0]], 'right': ['var', 0]}]}),
        atom('geometry', 'geometry', {'points': [['2', '2'], ['2', '-2']],
            'edges': [{'ends': [0, 1], 'squared_length': '16'}],
            'symmetry': {'matrix': [['1', '0'], ['0', '-1']], 'permutation': [1, 0]}, 'vertex': 0}),
        atom('repair', 'polyhedral_repair', region, scope=['ctx0'], bind=binding('geometry')),
        atom('reader', 'reader', reader(bad=True), scope=['ctx0'], bind=binding('repair'), cost=['1', '0', '0']),
        atom('reader_l1', 'reader', reader(norm='L1', point=['1', '1'])),
        atom('reader_l2', 'reader', reader(norm='L2_squared', point=['1', '1'])),
        atom('reader_alt', 'reader', reader(separation='3', point=['1', '1']), cost=['2', '0', '0']),
        atom('finite', 'finite_repair', {'states': [[0], [1]], 'legal': [1], 'metric': 'L1',
            'edges': [], 'queries': [0], 'laws': [{'id': 'target', 'truth': [False, True]}], 'rules': []}),
        atom('external', 'external_attested', external),
        atom('product_repair', 'polyhedral_repair', copy.deepcopy(product)),
        atom('product_reader', 'reader', reader(), bind=binding('product_repair')),
        atom('swap_action', 'geometry', {
            'points': [['1', '0'], ['0', '1']],
            'edges': [{'ends': [0, 1], 'squared_length': '2'}],
            'symmetry': {'matrix': [['0', '1'], ['1', '0']], 'permutation': [1, 0]}, 'vertex': 0})
    ]
    couplings = [
        {'id': 'actual_seam', 'kind': 'finite',
         'domains': [{'id': 'gd', 'values': [['2', '2'], ['9', '9']]},
                     {'id': 'rd', 'values': [['1', '1'], ['5', '5']]}],
         'seams': [{'id': 'same_interface', 'left': 'gd', 'right': 'rd',
                    'left_map': ['shared', 'unused_left'], 'right_map': ['shared', 'unused_right']}],
         'bridges': []},
        {'id': 'empty_line', 'kind': 'polyhedron', 'A': [['1'], ['-1']], 'b': ['0', '-1'], 'n': 1},
        {'id': 'finite_obstruction', 'kind': 'finite',
         'domains': [{'id': s, 'values': [0, 1]} for s in ['a', 'b', 'c']],
         'seams': [{'id': 'ab', 'left': 'a', 'right': 'b', 'left_map': [0, 1], 'right_map': [0, 1]},
                   {'id': 'bc', 'left': 'b', 'right': 'c', 'left_map': [0, 1], 'right_map': [0, 1]},
                   {'id': 'ca', 'left': 'c', 'right': 'a', 'left_map': [0, 1], 'right_map': [1, 0]}],
         'bridges': []}
    ]

    def composition(name, operator, children, parameters):
        return {'id': name, 'operator': operator, 'children': children,
                'scope': ['ctx0'], 'parameters': parameters}

    compositions = [
        composition('series', 'SERIES', ['geometry', 'repair', 'reader'], {'connections': [
            {'source': 'geometry', 'source_key': 'point', 'target': 'repair', 'target_key': 'point'},
            {'source': 'repair', 'source_key': 'point', 'target': 'reader', 'target_key': 'point'}]}),
        composition('calibrated', 'PARALLEL_PRODUCT', ['reader', 'reader_l1', 'reader_l2'], {
            'margin_conversions': [{'child': name, 'target_norm': 'L_inf', 'target_scale': '1', 'value': '1/2'}
                                   for name in ['reader_l1', 'reader_l2']]}),
        composition('external_product', 'PARALLEL_PRODUCT', ['algebra', 'external'], {}),
        composition('pullback', 'PULLBACK', ['geometry', 'repair'], {
            'coupling': 'actual_seam', 'assignment': [0, 0],
            'bindings': [{'child': 'geometry', 'key': 'point', 'domain': 'gd'},
                         {'child': 'repair', 'key': 'point', 'domain': 'rd'}]}),
        composition('selection', 'PARETO_SELECT', ['reader', 'reader_alt'], {'selected': ['reader', 'reader_alt']}),
        composition('product_sync', 'SERIES', ['product_repair', 'product_reader'], {
            'connections': [{'source': 'product_repair', 'source_key': 'point',
                             'target': 'product_reader', 'target_key': 'point'}],
            'synchronization': [{'square': 'product_projection', 'repair': 'product_repair',
                                 'projection': 'product_reader'}]}),
        composition('symmetry_sync', 'PARALLEL_PRODUCT', ['product_repair', 'swap_action'], {
            'synchronization': [{'square': 'product_swap', 'repair': 'product_repair', 'action': 'swap_action'}]})
    ]

    def candidate(name, laws, cost, interface='same'):
        return {'id': name, 'laws': laws, 'costs': [cost], 'margin': '1', 'interface': interface}

    catalogs = [
        {'id': 'count_spoof', 'stage1': [candidate('two', ['L1', 'L2'], '1'), candidate('one', ['L3'], '2')],
         'stage2': [candidate('tail', [], '0')], 'norm_tag': 'L_inf', 'scale_denominator': '1'},
        {'id': 'continuations',
         'stage1': [candidate('a1', ['L1', 'L2'], '1', 'red'), candidate('a2', ['L1'], '2', 'blue')],
         'stage2': [candidate('b1', [], '100', 'red'), candidate('b2', [], '0', 'blue')],
         'norm_tag': 'L_inf', 'scale_denominator': '1'}
    ]
    return {'schema': 'q91.pipeline/1', 'name': 'receipt-algebra-adversarial-control',
            'contexts': contexts, 'atoms': atoms, 'compositions': compositions, 'couplings': couplings,
            'squares': [{'id': 'projection', 'kind': 'projection', 'region': triangle,
                         'points': [['2', '2'], ['1/2', '1/2']], 'keep': 1},
                        {'id': 'product_projection', 'kind': 'projection', 'region': copy.deepcopy(product),
                         'points': [['3', '-1']], 'keep': 1},
                        {'id': 'product_swap', 'kind': 'symmetry', 'region': copy.deepcopy(product),
                         'points': [['3', '-1']], 'matrix': [['0', '1'], ['1', '0']]}],
            'catalogs': catalogs}


def by_id(rows, name, key='id'):
    for row in rows:
        if row[key] == name:
            return row
    raise ValueError('missing test fixture record: ' + name)


def rehash(report, spec, recompute_inputs=True):
    """An attacker's rehash of outputs, child references, and the entire DAG.

    This intentionally does not recompute semantic claims, which are the forged
    material being tested. Thus a rejection cannot be credited only to an old
    output digest, a stale parent digest, or an unchanged root digest.
    """
    atoms = {a['id']: a for a in spec['atoms']}
    nodes = {n['id']: n for n in spec['compositions']}
    changed, preceding = {}, {}
    for receipt in report['receipts']:
        old = receipt.get('receipt_sha256')
        receipt['children'] = [changed.get(h, h) for h in receipt['children']]
        receipt['output_sha256'] = digest(receipt['output'])
        name = receipt['receipt_id']
        if recompute_inputs and name in atoms:
            atom = atoms[name]
            data = copy.deepcopy(atom['data'])
            if atom['bind'] is not None:
                bind = atom['bind']
                if bind['source'] in preceding:
                    data['point'] = preceding[bind['source']]['output'].get('point')
            receipt['input_sha256'] = digest({'kernel': atom['kernel'], 'data': data,
                'bind': atom['bind'], 'base_cost_vector': atom['base_cost_vector']})
            if atom['bind'] is not None:
                receipt['input_sha256'] = digest({'resolved_input_sha256': receipt['input_sha256'],
                                                 'upstream': receipt['children']})
        elif recompute_inputs and name in nodes:
            node = nodes[name]
            receipt['input_sha256'] = digest({'operator': node['operator'],
                'children': receipt['children'], 'parameters': node['parameters']})
        receipt.pop('receipt_sha256', None)
        receipt['receipt_sha256'] = digest(receipt)
        if old is not None:
            changed[old] = receipt['receipt_sha256']
        preceding[name] = receipt
    report.pop('root_sha256', None)
    report['root_sha256'] = digest(report)
    return report


class Harness:
    def __init__(self, temp):
        self.temp = pathlib.Path(temp)
        self.verifier_dir = self.temp / 'isolated-verifier'
        self.verifier_dir.mkdir()
        self.cwd = self.temp / 'unrelated-cwd'
        self.cwd.mkdir()
        self.checker = self.verifier_dir / 'checker.py'
        shutil.copyfile(ROOT / 'checker.py', self.checker)
        self.attacks = []
        self.controls = []
        self.errors = []
        self.counter = 0

    def invoke(self, spec, report, materialize=False, expected_root=None, raw_input=None, raw_report=None):
        self.counter += 1
        inp = self.temp / ('case-%03d-input.json' % self.counter)
        out = self.temp / ('case-%03d-report.json' % self.counter)
        if raw_input is None:
            store(inp, spec)
        else:
            inp.write_text(raw_input, encoding='utf-8')
        if raw_report is None:
            store(out, report)
        else:
            out.write_text(raw_report, encoding='utf-8')
        cmd = [sys.executable, '-I', str(self.checker), str(inp), str(out)]
        if materialize:
            cmd.append('--materialize')
        if expected_root is not None:
            cmd.extend(['--expect-root', expected_root])
        result = subprocess.run(cmd, cwd=self.cwd, capture_output=True, text=True,
                                check=False, timeout=30)
        try:
            response = json.loads(result.stdout)
        except (ValueError, TypeError):
            return {'kind': 'error', 'reason': 'checker did not return JSON',
                    'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
        if result.returncode == 0 and not result.stderr:
            return {'kind': 'accepted', 'response': response}
        if result.returncode == 1 and response.get('accepted') is False and not result.stderr:
            return {'kind': 'rejected', 'reason': response.get('error', '')}
        return {'kind': 'error', 'reason': 'unexpected checker exit contract',
                'returncode': result.returncode, 'response': response, 'stderr': result.stderr}

    def reject(self, name, spec, report, **options):
        outcome = self.invoke(spec, report, **options)
        row = {'name': name, **outcome}
        self.attacks.append(row)
        if outcome['kind'] != 'rejected':
            self.errors.append(row)

    def accept(self, name, spec, report, **options):
        outcome = self.invoke(spec, report, **options)
        row = {'name': name, **outcome}
        self.controls.append(row)
        if outcome['kind'] != 'accepted':
            self.errors.append(row)

    def compile(self, spec):
        self.counter += 1
        inp = self.temp / ('compile-%03d-input.json' % self.counter)
        out = self.temp / ('compile-%03d-report.json' % self.counter)
        store(inp, spec)
        result = subprocess.run([sys.executable, '-I', str(ROOT / 'engine.py'), str(inp), str(out)],
                                cwd=self.cwd, capture_output=True, text=True, check=False, timeout=30)
        if result.returncode != 0:
            raise RuntimeError('Valid control failed compilation: ' + result.stdout + result.stderr)
        return json.loads(out.read_text(encoding='utf-8'))


def exercise(h):
    spec = fixture()
    good = h.compile(spec)
    proof = good['proofs']
    h.accept('valid-rich-receipt-DAG', spec, good)
    h.accept('valid-authenticated-root', spec, good, expected_root=good['root_sha256'])
    unchanged = rehash(copy.deepcopy(good), spec)
    if canonical(unchanged) != canonical(good):
        raise RuntimeError('The attacker rehash helper changed an unchanged valid bundle')
    h.accept('valid-unchanged-DAG-rehashed', spec, unchanged)

    def report_attack(name, change, recompute_inputs=True):
        altered = copy.deepcopy(good)
        change(altered)
        rehash(altered, spec, recompute_inputs=recompute_inputs)
        h.reject(name, spec, altered)

    def input_attack(name, change):
        altered = copy.deepcopy(spec)
        change(altered)
        h.reject(name, altered, proof, materialize=True)

    def proof_attack(name, change):
        altered = copy.deepcopy(proof)
        change(altered)
        h.reject(name, spec, altered, materialize=True)

    def receipt(report, name):
        return by_id(report['receipts'], name, 'receipt_id')

    def atom(value, name):
        return by_id(value['atoms'], name)

    def node(value, name):
        return by_id(value['compositions'], name)

    calibrated = receipt(good, 'calibrated')
    if (calibrated['exact_margin'], calibrated['norm_tag'], calibrated['scale_denominator']) != ('1/2', 'L_inf', '1'):
        raise RuntimeError('Valid conversion control disagrees with the independent bound 1/2')
    external_product = receipt(good, 'external_product')
    if external_product['warrant_status'] != {
            'provenance': 'external_attested', 'sound': False,
            'degraded_cues': ['external::["proof","sound"]']}:
        raise RuntimeError('External provenance or native degraded flag was not propagated exactly')
    if external_product['scope']['members'] != ['ctx0']:
        raise RuntimeError('Proper scope narrowing did not preserve the declared singleton scope')
    for name, square_name in [('product_sync', 'product_projection'), ('symmetry_sync', 'product_swap')]:
        sync = receipt(good, name)['output']['synchronization']
        if len(sync) != 1 or sync[0]['requirement']['square'] != square_name:
            raise RuntimeError('Valid synchronization did not retain its exact square binding')
        if good['analysis']['squares'][square_name]['status'] != 'commutes':
            raise RuntimeError('Valid product/isometric synchronization requires universal commutation')
    h.accept('valid-product-and-isometric-synchronization', spec, good)

    converted = copy.deepcopy(spec)
    node(converted, 'calibrated')['parameters']['margin_conversions'] = [
        {'child': 'reader', 'target_norm': 'L_inf', 'target_scale': '2', 'value': '1/2'},
        {'child': 'reader_l1', 'target_norm': 'L_inf', 'target_scale': '2', 'value': '1/4'},
        {'child': 'reader_l2', 'target_norm': 'L_inf', 'target_scale': '2', 'value': '1/4'}]
    converted_report = h.compile(converted)
    converted_receipt = receipt(converted_report, 'calibrated')
    if (converted_receipt['exact_margin'], converted_receipt['norm_tag'], converted_receipt['scale_denominator']) != ('1/4', 'L_inf', '2'):
        raise RuntimeError('Valid conversion/rescaling control disagrees with independent bound 1/4')
    h.accept('valid-exact-norm-conversion-and-rescaling', converted, converted_report)

    narrowed = copy.deepcopy(spec)
    node(narrowed, 'external_product')['scope'] = []
    narrowed_report = h.compile(narrowed)
    if receipt(narrowed_report, 'external_product')['scope']['members'] != []:
        raise RuntimeError('A valid further scope restriction was not preserved')
    h.accept('valid-further-scope-narrowing', narrowed, narrowed_report)

    true_external = copy.deepcopy(spec)
    native = atom(true_external, 'external')['data']
    native['source_output']['proof']['sound'] = True
    native['source_output_sha256'] = digest(native['source_output'])
    native['sound'] = True
    native['degraded_cues'] = []
    true_external_report = h.compile(true_external)
    if receipt(true_external_report, 'external_product')['warrant_status'] != {
            'provenance': 'external_attested', 'sound': True, 'degraded_cues': []}:
        raise RuntimeError('A sound external attestation must remain externally attested')
    h.accept('valid-sound-external-attestation-remains-external', true_external, true_external_report)

    def inflate_tiers(report):
        for r in report['receipts']:
            r['absorbed_laws'] = sorted(set(r['absorbed_laws'] + r['enforced_laws']['E']))
            r['enforced_laws']['E'] = []
    report_attack('E-to-A-tier-inflation-rehashed-through-all-parents', inflate_tiers)
    report_attack('forged-extra-absorbed-law-rehashed',
                  lambda r: receipt(r, 'algebra')['absorbed_laws'].append('algebra::unproved'))
    report_attack('scope-widening-rehashed',
                  lambda r: receipt(r, 'series')['scope']['members'].append('ctx1'))
    report_attack('scope-universe-substitution-rehashed',
                  lambda r: receipt(r, 'series')['scope'].__setitem__('universe_sha256', '1' * 64))
    report_attack('upstream-output-tamper-rehashed-through-chain',
                  lambda r: receipt(r, 'geometry')['output'].__setitem__('point', ['3', '2']))
    report_attack('upstream-input-hash-spoof-with-valid-new-root',
                  lambda r: receipt(r, 'repair').__setitem__('input_sha256', '2' * 64), recompute_inputs=False)
    report_attack('upstream-child-hash-spoof-with-valid-new-root',
                  lambda r: receipt(r, 'repair').__setitem__('children', ['3' * 64]))
    report_attack('parent-receipt-deletion-rehashed',
                  lambda r: r['receipts'].__setitem__(slice(None), [x for x in r['receipts'] if x['receipt_id'] != 'geometry']))
    report_attack('declared-cost-erasure-rehashed', lambda r: receipt(r, 'repair').__setitem__('cost_vector', ['0', '0', '0']))
    report_attack('margin-inflation-rehashed', lambda r: receipt(r, 'calibrated').__setitem__('exact_margin', '5'))
    report_attack('norm-tag-laundering-rehashed', lambda r: receipt(r, 'reader_l1').__setitem__('norm_tag', 'L_inf'))
    report_attack('scale-denominator-laundering-rehashed', lambda r: receipt(r, 'reader').__setitem__('scale_denominator', '2'))
    report_attack('receipt-schema-substitution-rehashed', lambda r: receipt(r, 'repair').__setitem__('schema_version', 'q91.receipt/99'))
    report_attack('raw-law-count-frontier-deletion-rehashed',
                  lambda r: r['analysis']['catalogs']['count_spoof'].__setitem__('frontier',
                    [x for x in r['analysis']['catalogs']['count_spoof']['frontier'] if x['laws'] == ['L1', 'L2']]))
    report_attack('greedy-frontier-promoted-to-exact-rehashed',
                  lambda r: r['analysis']['catalogs']['continuations'].__setitem__('frontier',
                    r['analysis']['catalogs']['continuations']['greedy_frontier']))
    report_attack('joint-empty-pullback-marked-feasible-rehashed',
                  lambda r: r['analysis']['couplings']['finite_obstruction'].__setitem__('status', 'feasible'))
    report_attack('noncommuting-square-marked-commuting-rehashed',
                  lambda r: r['analysis']['squares']['projection'].__setitem__('status', 'commutes'))

    def erase_cues(report):
        for r in report['receipts']:
            r['warrant_status']['sound'] = True
            r['warrant_status']['degraded_cues'] = []
    report_attack('false-cue-erasure-rehashed-through-all-parents', erase_cues)

    def launder_provenance(report):
        for r in report['receipts']:
            r['warrant_status']['provenance'] = 'checked_by_kernel'
    report_attack('external-to-checked-provenance-laundering-rehashed', launder_provenance)
    report_attack('embedded-warrant-removal-rehashed',
                  lambda r: receipt(r, 'repair')['warrant_kernel'].__setitem__('certificate', None))

    proof_attack('omitted-atomic-proof', lambda p: p['atoms'].pop('repair'))
    proof_attack('changed-KKT-stationarity-multiplier',
                 lambda p: p['atoms']['repair']['multipliers'].__setitem__(2, '1'))
    proof_attack('negative-KKT-multiplier',
                 lambda p: p['atoms']['repair']['multipliers'].__setitem__(2, '-2'))
    proof_attack('KKT-complementarity-failure',
                 lambda p: p['atoms']['repair']['multipliers'].__setitem__(0, '1'))
    proof_attack('nonoptimal-feasible-primal-point',
                 lambda p: p['atoms']['repair'].__setitem__('point', ['0', '2']))
    proof_attack('infeasible-primal-point',
                 lambda p: p['atoms']['repair'].__setitem__('point', ['2', '2']))
    proof_attack('omitted-Farkas-proof', lambda p: p['couplings'].pop('empty_line'))
    proof_attack('false-Farkas-zero-separation',
                 lambda p: p['couplings']['empty_line'].__setitem__('multipliers', ['0', '0']))
    proof_attack('false-Farkas-annihilator',
                 lambda p: p['couplings']['empty_line'].__setitem__('multipliers', ['1', '0']))
    proof_attack('omitted-square-proof', lambda p: p['squares'].pop('projection'))
    proof_attack('square-other-route-nonoptimal-point',
                 lambda p: p['squares']['projection'][0]['other'].__setitem__('point', ['1']))
    proof_attack('unrequested-extra-proof', lambda p: p['atoms'].__setitem__('not-a-stage', {}))
    proof_attack('boolean-KKT-coordinate', lambda p: p['atoms']['repair']['point'].__setitem__(0, True))

    input_attack('scope-widening-across-actual-binding', lambda s: atom(s, 'reader').__setitem__('scope', ['ctx0', 'ctx1']))
    input_attack('scope-widening-in-composition', lambda s: node(s, 'series').__setitem__('scope', ['ctx0', 'ctx1']))
    input_attack('norm-mismatch-without-conversion', lambda s: node(s, 'calibrated').__setitem__('parameters', {}))
    input_attack('false-L1-conversion-bound',
                 lambda s: node(s, 'calibrated')['parameters']['margin_conversions'][0].__setitem__('value', '1'))
    input_attack('false-squared-L2-conversion-bound',
                 lambda s: node(s, 'calibrated')['parameters']['margin_conversions'][1].__setitem__('value', '1'))
    input_attack('zero-conversion-scale',
                 lambda s: node(s, 'calibrated')['parameters']['margin_conversions'][0].__setitem__('target_scale', '0'))
    input_attack('conversion-changes-underlying-space',
                 lambda s: atom(s, 'reader_l1')['data']['metric'].__setitem__('space', 'different-plane'))
    input_attack('type-confused-bound-output-port', lambda s: atom(s, 'repair')['bind'].__setitem__('source_key', 'rigidity_rank'))
    input_attack('type-confused-bound-target-port', lambda s: atom(s, 'repair')['bind'].__setitem__('target_key', 'weights'))
    input_attack('bound-target-overwrites-nonnull-input', lambda s: atom(s, 'repair')['data'].__setitem__('point', ['2', '2']))
    input_attack('deleted-upstream-parent-stage',
                 lambda s: s['atoms'].__setitem__(slice(None), [x for x in s['atoms'] if x['id'] != 'geometry']))
    def unbind_series(s):
        atom(s, 'reader')['bind'] = None
        atom(s, 'reader')['data']['point'] = ['1', '1']
    input_attack('unbound-series-edge-with-equal-rational-values', unbind_series)
    input_attack('omitted-series-connection', lambda s: node(s, 'series')['parameters']['connections'].pop())
    input_attack('type-confused-series-port',
                 lambda s: node(s, 'series')['parameters']['connections'][0].__setitem__('source_key', 'rigidity_rank'))
    input_attack('pullback-false-assignment', lambda s: node(s, 'pullback')['parameters'].__setitem__('assignment', [1, 1]))
    input_attack('pullback-boolean-index-confusion', lambda s: node(s, 'pullback')['parameters'].__setitem__('assignment', [False, 0]))
    input_attack('pullback-omitted-domain-binding', lambda s: node(s, 'pullback')['parameters']['bindings'].pop())
    input_attack('pullback-type-confused-realization-field',
                 lambda s: node(s, 'pullback')['parameters']['bindings'][0].__setitem__('key', 'rigidity_rank'))
    input_attack('false-PARETO-SELECT', lambda s: node(s, 'selection')['parameters'].__setitem__('selected', ['reader']))
    input_attack('boolean-rational-coordinate', lambda s: atom(s, 'geometry')['data']['points'][0].__setitem__(0, True))
    input_attack('boolean-integer-sort-size', lambda s: atom(s, 'algebra')['data']['sorts'].__setitem__('S', True))
    input_attack('boolean-integer-vertex', lambda s: atom(s, 'geometry')['data'].__setitem__('vertex', False))
    input_attack('nonpositive-SPD-weight', lambda s: atom(s, 'repair')['data']['weights'].__setitem__(0, '0'))
    input_attack('negative-base-cost', lambda s: atom(s, 'reader')['base_cost_vector'].__setitem__(0, '-1'))
    input_attack('negative-catalogue-objective', lambda s: s['catalogs'][0]['stage1'][0]['costs'].__setitem__(0, '-1'))
    input_attack('duplicate-law-identifiers', lambda s: atom(s, 'repair')['data']['law_ids'].__setitem__(1, 'nonnegative_u'))
    input_attack('nonrational-decimal-string', lambda s: atom(s, 'repair')['data']['b'].__setitem__(2, '2.0'))
    input_attack('unknown-input-field', lambda s: s.__setitem__('unchecked_promises', ['everything']))
    input_attack('external-native-input-hash-mismatch',
                 lambda s: atom(s, 'external')['data'].__setitem__('source_input_sha256', 'f' * 64))
    input_attack('external-native-schema-mismatch',
                 lambda s: atom(s, 'external')['data'].__setitem__('source_schema', 'different.external/1'))
    input_attack('external-invented-law-profile',
                 lambda s: atom(s, 'external')['data']['law_profile']['A'].append('not_in_source'))

    def erase_native_flag(s):
        data = atom(s, 'external')['data']
        data['sound'] = True
        data['degraded_cues'] = []
    input_attack('external-native-false-flag-erasure', erase_native_flag)

    input_attack('synchronization-requires-defective-square',
                 lambda s: node(s, 'product_sync')['parameters']['synchronization'][0].__setitem__('square', 'projection'))
    input_attack('synchronization-about-different-legal-region',
                 lambda s: by_id(s['squares'], 'product_projection')['region']['b'].__setitem__(3, '3'))
    input_attack('synchronization-wrong-projection-matrix',
                 lambda s: atom(s, 'product_reader')['data'].__setitem__('matrix', [['0', '1']]))
    input_attack('synchronization-nonzero-projection-offset',
                 lambda s: atom(s, 'product_reader')['data'].__setitem__('offset', ['1']))

    def unbind_projection(s):
        atom(s, 'product_reader')['bind'] = None
        atom(s, 'product_reader')['data']['point'] = ['2', '0']
    input_attack('synchronization-unbound-equal-valued-projection-source', unbind_projection)

    def different_action(s):
        atom(s, 'swap_action')['data']['symmetry'] = {
            'matrix': [['1', '0'], ['0', '1']], 'permutation': [0, 1]}
    input_attack('synchronization-wrong-symmetry-action', different_action)
    input_attack('linear-square-used-for-affine-translated-action',
                 lambda s: atom(s, 'swap_action')['data'].__setitem__('point', ['2', '0']))
    report_attack('erased-required-synchronization-rehashed',
                  lambda r: receipt(r, 'product_sync')['output'].__setitem__('synchronization', []))

    text = canonical(good)
    source = canonical(spec)
    h.reject('duplicate-top-level-input-key', spec, good,
             raw_input=source[:-1] + ',"schema":"q91.pipeline/1"}')
    h.reject('duplicate-nested-input-key', spec, good,
             raw_input=source.replace('"sorts":{"S":2}', '"sorts":{"S":2,"S":2}', 1))
    h.reject('duplicate-top-level-report-key', spec, good,
             raw_report=text[:-1] + ',"schema":"q91.bundle/1"}')
    h.reject('floating-JSON-number', spec, good,
             raw_input=source.replace('"sorts":{"S":2}', '"sorts":{"S":2.0}', 1))
    h.reject('exponent-JSON-number', spec, good,
             raw_input=source.replace('"sorts":{"S":2}', '"sorts":{"S":2e0}', 1))
    h.reject('NaN-JSON-number', spec, good,
             raw_input=source.replace('"sorts":{"S":2}', '"sorts":{"S":NaN}', 1))
    h.reject('Infinity-JSON-number', spec, good,
             raw_input=source.replace('"sorts":{"S":2}', '"sorts":{"S":Infinity}', 1))
    h.reject('floating-report-coordinate', spec, good,
             raw_report=text.replace('"point":["1","1"]', '"point":[1.0,"1"]', 1))
    h.reject('wrong-trusted-root', spec, good, expected_root='0' * 64)

    replacement = copy.deepcopy(spec)
    atom(replacement, 'reader')['base_cost_vector'][1] = '1'
    replacement_report = h.compile(replacement)
    h.accept('valid-distinct-instance-with-distinct-root', replacement, replacement_report)
    h.reject('complete-instance-replacement-against-trusted-root', replacement, replacement_report,
             expected_root=good['root_sha256'])
    h.reject('valid-other-instance-report-against-original-input', spec, replacement_report)
    return good['root_sha256']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', help='Optional complete JSON audit output path')
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory(prefix='q91-forgery-') as temp:
            h = Harness(temp)
            control_root = exercise(h)
            report = {'schema': 'q91.forgery-audit/1', 'control_root_sha256': control_root,
                      'attempted_attacks': len(h.attacks),
                      'rejected_attacks': sum(row['kind'] == 'rejected' for row in h.attacks),
                      'accepted_attacks': [row for row in h.attacks if row['kind'] == 'accepted'],
                      'positive_controls': len(h.controls),
                      'accepted_controls': sum(row['kind'] == 'accepted' for row in h.controls),
                      'failures': h.errors, 'attacks': h.attacks, 'controls': h.controls,
                      'isolation': 'checker.py copied alone; Python -I; unrelated working directory; no sibling imports'}
            if args.output:
                store(args.output, report)
            summary = {k: report[k] for k in ['schema', 'attempted_attacks', 'rejected_attacks',
                                             'accepted_attacks', 'positive_controls', 'accepted_controls', 'failures']}
            print(canonical(summary))
            return 1 if h.errors else 0
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(canonical({'schema': 'q91.forgery-audit/1', 'error': str(error)}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
