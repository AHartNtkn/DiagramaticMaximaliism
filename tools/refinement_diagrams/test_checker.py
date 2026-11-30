"""Independent small certificates and adversarial mutations for checker.py."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()


def finite_fixture(refuted=False):
    data = {'kind': 'finite', 'objects': ['a'], 'predicates': {'P': [1], 'Q': [0 if refuted else 1]}, 'queries': [{'premises': ['P'], 'conclusion': 'Q'}]}
    h, r = ('1', '-1') if refuted else ('0', '0')
    bundle = {
        'version': 'q54-refine-1', 'kind': 'finite', 'input_digest': digest(data), 'title': 'One object',
        'algebra': {'queries': [{'premises': ['P'], 'conclusion': 'Q', 'g': ['0'], 'h': [h], 'plans': [{'name': 'unit', 'scale': '1', 'r': [r], 'plot_id': 'p', 'refine_id': 'r', 'zero_face_id': 'z'}], 'witness': 0 if refuted else None}]},
        'plots': [{'id': 'p', 'title': 'Residual', 'axes': ['r', 'h'], 'quotient_id': 'q', 'marks': [{'id': 'p-m0', 'coords': [r, h], 'members': ['s0']}], 'ticks': [['-1', '0'], ['0', '1']] if refuted else [['0'], ['0']], 'explanation': 'Residual and conclusion defect'}],
        'trace': [
            {'rule': 'REFINE', 'id': 'r', 'sort': 'vector', 'total': ['0'], 'part': [h], 'remainder': [r], 'reason': 'subtract'},
            {'rule': 'ZERO_FACE', 'id': 'z', 'coefficients': ['0'], 'zero': [0], 'positive': []},
            {'rule': 'QUOTIENT', 'id': 'q', 'columns': [[r, h]], 'groups': [{'coords': [r, h], 'members': [0]}]},
        ],
        'equations': [],
        'views': [{'id': 'source', 'title': 'Source', 'groups': [{'id': 'sig0', 'label': 'P' if refuted else 'P, Q'}], 'nodes': [{'id': 's0', 'label': 'a', 'group': 'sig0', 'meta': 'P=1; Q=' + ('0' if refuted else '1')}]}],
    }
    obs = [{'plot': 'p', 'mark': 'p-m0', 'axis': 0, 'relation': 'lt' if refuted else 'eq'}, {'plot': 'p', 'mark': 'p-m0', 'axis': 1, 'relation': 'gt' if refuted else 'eq'}]
    return data, bundle, obs


def quadratic_fixture(negative=False):
    d = '-2' if negative else '2'
    data = {'kind': 'quadratic', 'A': [[d, 0], [0, 0]]}
    bundle = {
        'version': 'q54-refine-1', 'kind': 'quadratic', 'input_digest': digest(data), 'title': 'A diagonal form',
        'algebra': {'B': [['1', '0'], ['0', '1']], 'L': [['1', '0'], ['0', '1']], 'D': [d, '0'], 'plot_id': 'p', 'zero_face_id': None if negative else 'z', 'negative_index': 0 if negative else None, 'witness': ['1', '0'] if negative else None, 'kernel_basis': None if negative else [['0', '1']], 'initial_change': [['1', '0'], ['0', '1']], 'refinement_ids': ['r']},
        'plots': [{'id': 'p', 'title': 'Coefficients', 'axes': ['D'], 'quotient_id': 'q', 'marks': [{'id': 'p-m0', 'coords': [d], 'members': ['y0']}, {'id': 'p-m1', 'coords': ['0'], 'members': ['y1']}], 'ticks': [[d, '0'] if negative else ['0', d]], 'explanation': 'Signs of square coefficients'}],
        'trace': [
            {'rule': 'CHART', 'id': 'chart', 'basis': [['1', '0'], ['0', '1']], 'residual': [[d, '0'], ['0', '0']]},
            {'rule': 'REFINE', 'id': 'r', 'sort': 'matrix', 'total': [[d, '0'], ['0', '0']], 'part': [[d, '0'], ['0', '0']], 'remainder': [['0', '0'], ['0', '0']], 'reason': 'one square', 'pivot': 0, 'd': d, 'ell': ['1', '0'], 'output_index': 0, 'chart': [['1', '0'], ['0', '1']], 'original_ell': ['1', '0']},
            {'rule': 'NULL_COORDINATE', 'id': 'null', 'chart': [['1', '0'], ['0', '1']], 'coordinate': 1, 'original_ell': ['0', '1'], 'output_index': 1},
            {'rule': 'QUOTIENT', 'id': 'q', 'columns': [[d], ['0']], 'groups': [{'coords': [d], 'members': [0]}, {'coords': ['0'], 'members': [1]}]},
        ] + ([] if negative else [{'rule': 'ZERO_FACE', 'id': 'z', 'coefficients': [d, '0'], 'zero': [1], 'positive': [0]}]),
        'equations': [], 'views': [{'id': 'coordinates', 'title': 'Coordinates', 'groups': [{'id': 'square-terms', 'label': 'Square amplitudes'}], 'nodes': [{'id': 'y0', 'label': 'y1', 'group': 'square-terms', 'meta': ''}, {'id': 'y1', 'label': 'y2', 'group': 'square-terms', 'meta': ''}]}],
    }
    obs = [{'plot': 'p', 'mark': 'p-m0', 'axis': 0, 'relation': 'lt' if negative else 'gt'}, {'plot': 'p', 'mark': 'p-m1', 'axis': 0, 'relation': 'eq'}]
    return data, bundle, obs


def system_fixture():
    data = {'kind': 'system', 'S': ['a', 'b'], 'T': ['disabled'], 'pi': ['disabled', 'disabled'], 'edits': {'step': {'a': 'b'}}}
    trace = [{'rule': 'ZERO_FACE', 'id': 'z', 'coefficients': ['0', '0'], 'zero': [0, 1], 'positive': []}]
    plots, observations, splits = [], [], []
    for k, (total, part, remainder, columns) in enumerate([
        (['1', '1'], ['1', '0'], ['0', '1'], [['0', '1'], ['1', '0']]),
        (['0', '1'], ['0', '1'], ['0', '0'], [['0', '0'], ['0', '1']]),
    ]):
        rid, qid, pid = 'r'+str(k), 'q'+str(k), 'p'+str(k)
        trace.append({'rule': 'REFINE', 'id': rid, 'sort': 'vector', 'total': total, 'part': part, 'remainder': remainder, 'reason': 'indicator split'})
        trace.append({'rule': 'QUOTIENT', 'id': qid, 'columns': columns, 'groups': [{'coords': col, 'members': [i]} for i, col in enumerate(columns)]})
        plots.append({'id': pid, 'title': 'Indicator split', 'axes': ['remainder', 'part'], 'quotient_id': qid, 'marks': [{'id': pid+'-m'+str(i), 'coords': col, 'members': ['s'+str(i)]} for i, col in enumerate(columns)], 'ticks': [['0', '1'] if k == 0 else ['0'], ['0', '1']], 'explanation': 'Exact fiber partition'})
        observations.extend({'plot': pid, 'mark': pid+'-m'+str(i), 'axis': j, 'relation': 'eq' if x == '0' else 'gt'} for i, col in enumerate(columns) for j, x in enumerate(col))
        splits.append({'refine_id': rid, 'plot_id': pid})
    bundle = {'version': 'q54-refine-1', 'kind': 'system', 'input_digest': digest(data), 'title': 'Disabled tag control',
        'algebra': {'projection': [0, 0], 'operations': [{'name': 'step', 'steps': [1, None], 'outcome_codes': [0, 1], 'fibers': [{'target': 0, 'selection': ['0', '0'], 'zero_face_id': 'z', 'groups': [{'code': 0, 'members': [0], 'witness': 0}, {'code': 1, 'members': [1], 'witness': 1}], 'splits': splits}]}]},
        'trace': trace, 'plots': plots, 'equations': [],
        'views': [
            {'id': 'source', 'title': 'Sources', 'groups': [{'id': 't0', 'label': 'π = disabled'}], 'nodes': [{'id': 's0', 'label': 'a', 'group': 't0', 'meta': ''}, {'id': 's1', 'label': 'b', 'group': 't0', 'meta': ''}]},
            {'id': 'target', 'title': 'Targets', 'groups': [{'id': 'targets', 'label': 'Targets'}], 'nodes': [{'id': 't0', 'label': 'disabled', 'group': 'targets', 'meta': ''}, {'id': 'bottom', 'label': 'disabled (no edit)', 'group': 'targets', 'meta': ''}]}
        ],
        'interaction': {'source_view': 'source', 'target_view': 'target', 'projection': {'s0': 't0', 's1': 't0'}, 'operations': [{'name': 'step', 'steps': {'s0': 's1', 's1': None}, 'outcomes': {'t0': [{'node': 't0', 'witness': 's0'}, {'node': 'bottom', 'witness': 's1'}]}}], 'initial_source': 's0', 'initial_target': 't0'},
    }
    return data, bundle, observations


def finite_two_plan_fixture(bad_alternative=False):
    data = {'kind': 'finite', 'objects': ['a', 'b'],
            'predicates': {'P': [1, 0], 'R': [1, 0], 'Q': [1, 0]},
            'queries': [{'premises': ['P', 'R'], 'conclusion': 'Q'}]}
    trace = [{'rule': 'ZERO_FACE', 'id': 'z', 'coefficients': ['0', '2'], 'zero': [0], 'positive': [1]}]
    plans, plots, observations = [], [], []
    alternatives = [('unit', '1', '2', '1'), ('tight', '1/4', '1/2', '-1/2') if bad_alternative else ('tight', '1/2', '1', '0')]
    for name, scale, total_b, residual_b in alternatives:
        pid, rid, qid = name, name+'-r', name+'-q'
        columns = [['0', '0'], [residual_b, '1']]
        trace.extend([
            {'rule': 'REFINE', 'id': rid, 'sort': 'vector', 'total': ['0', total_b], 'part': ['0', '1'], 'remainder': ['0', residual_b], 'reason': 'scaled defect'},
            {'rule': 'QUOTIENT', 'id': qid, 'columns': columns, 'groups': [{'coords': col, 'members': [i]} for i, col in enumerate(columns)]},
        ])
        tick0 = ['-1/2', '0'] if residual_b == '-1/2' else ['0', '1'] if residual_b == '1' else ['0']
        plots.append({'id': pid, 'title': name, 'axes': ['r', 'h'], 'quotient_id': qid, 'marks': [{'id': pid+'-m'+str(i), 'coords': col, 'members': ['s'+str(i)]} for i, col in enumerate(columns)], 'ticks': [tick0, ['0', '1']], 'explanation': 'A scaled refinement'})
        plans.append({'name': name, 'scale': scale, 'r': ['0', residual_b], 'plot_id': pid, 'refine_id': rid, 'zero_face_id': 'z'})
        observations.extend({'plot': pid, 'mark': pid+'-m'+str(i), 'axis': j, 'relation': 'eq' if x == '0' else 'lt' if x.startswith('-') else 'gt'} for i, col in enumerate(columns) for j, x in enumerate(col))
    bundle = {'version': 'q54-refine-1', 'kind': 'finite', 'input_digest': digest(data), 'title': 'Two constructions',
              'algebra': {'queries': [{'premises': ['P', 'R'], 'conclusion': 'Q', 'g': ['0', '2'], 'h': ['0', '1'], 'plans': plans, 'witness': None}]},
              'trace': trace, 'plots': plots, 'equations': [], 'views': [{'id': 'source', 'title': 'Sources', 'groups': [{'id': 'sig0', 'label': 'P, Q, R'}, {'id': 'sig1', 'label': 'No named predicates'}], 'nodes': [{'id': 's0', 'label': 'a', 'group': 'sig0', 'meta': 'P=1; Q=1; R=1'}, {'id': 's1', 'label': 'b', 'group': 'sig1', 'meta': 'P=0; Q=0; R=0'}]}]}
    return data, bundle, observations


class CheckerContract(unittest.TestCase):
    def check(self, data, bundle, observations):
        self.assertIsNotNone(importlib.util.find_spec('checker'), 'The independent executable checker must exist')
        from checker import check
        return check(data, bundle, observations)

    def reject(self, values):
        with self.assertRaises(ValueError):
            self.check(*values)

    def test_positive_and_negative_finite_evidence(self):
        self.assertEqual(self.check(*finite_fixture())['results'][0]['verdict'], 'proved')
        self.assertEqual(self.check(*finite_fixture(True))['results'][0]['verdict'], 'refuted')

    def test_answer_labels_are_irrelevant(self):
        data, bundle, obs = finite_fixture()
        bundle['answer_labels'] = {'verdict': 'false', 'oracle': 0}
        self.assertEqual(self.check(data, bundle, obs)['results'][0]['verdict'], 'proved')
        del bundle['answer_labels']
        self.assertEqual(self.check(data, bundle, obs)['results'][0]['verdict'], 'proved')

    def test_every_alternative_positive_construction_has_nonnegative_residual(self):
        self.assertEqual(self.check(*finite_two_plan_fixture())['results'][0]['verdict'], 'proved')
        self.reject(finite_two_plan_fixture(bad_alternative=True))

    def test_finite_signature_membership_and_predicate_metadata_are_bound(self):
        values = finite_two_plan_fixture()
        values[1]['views'][0]['nodes'][1]['group'] = 'sig0'
        self.reject(values)
        values = finite_fixture()
        values[1]['views'][0]['nodes'][0]['meta'] = 'P=0; Q=0'
        self.reject(values)
        values = finite_fixture()
        values[1]['views'][0]['groups'][0]['label'] = 'No named predicates'
        self.reject(values)

    def test_proof_survives_deletion_of_all_equations_explanations_and_answer_labels(self):
        for factory in (finite_fixture, quadratic_fixture, system_fixture):
            with self.subTest(family=factory.__name__):
                data, bundle, obs = factory()
                expected = self.check(data, bundle, obs)['results']
                bundle['equations'] = []
                bundle.pop('answer_labels', None)
                for plot in bundle['plots']:
                    plot['explanation'] = ''
                self.assertEqual(self.check(data, bundle, obs)['results'], expected)

    def test_exact_rationals_beyond_default_python_decimal_guard(self):
        data, bundle, obs = quadratic_fixture()
        huge = '1' + '0' * 5000
        data['A'][0][0] = huge
        bundle['input_digest'] = digest(data)
        bundle['algebra']['D'][0] = huge
        bundle['trace'][0]['residual'][0][0] = huge
        square = bundle['trace'][1]
        square['total'][0][0] = huge
        square['part'][0][0] = huge
        square['d'] = huge
        quotient = bundle['trace'][3]
        quotient['columns'][0][0] = huge
        quotient['groups'][0]['coords'][0] = huge
        bundle['trace'][4]['coefficients'][0] = huge
        bundle['plots'][0]['marks'][0]['coords'][0] = huge
        bundle['plots'][0]['ticks'][0][1] = huge
        code = 'import json,sys; from checker import check; print(json.dumps(check(*json.load(sys.stdin))))'
        result = subprocess.run([sys.executable, '-c', code], input=json.dumps([data, bundle, obs]), text=True, capture_output=True, cwd=Path(__file__).resolve().parent)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['results'][0]['verdict'], 'proved')

    def test_tampered_arithmetic_rejected(self):
        values = finite_fixture()
        values[1]['trace'][0]['remainder'][0] = '1'
        self.reject(values)

    def test_missing_false_duplicate_extra_observations_rejected(self):
        for mode in ('missing', 'false', 'duplicate', 'extra'):
            with self.subTest(mode=mode):
                data, bundle, obs = finite_fixture()
                if mode == 'missing':
                    obs.pop()
                elif mode == 'false':
                    obs[0]['relation'] = 'gt'
                elif mode == 'duplicate':
                    obs.append(copy.deepcopy(obs[0]))
                else:
                    obs.append({'plot': 'p', 'mark': 'unknown', 'axis': 0, 'relation': 'eq'})
                self.reject((data, bundle, obs))

    def test_input_digest_and_defects_bound(self):
        values = finite_fixture()
        values[0]['predicates']['Q'][0] = 0
        self.reject(values)
        values[1]['input_digest'] = digest(values[0])
        self.reject(values)

    def test_false_witness_or_witness_omission_rejected(self):
        values = finite_fixture(True)
        values[1]['algebra']['queries'][0]['witness'] = None
        self.reject(values)
        values = finite_fixture()
        values[1]['algebra']['queries'][0]['witness'] = 0
        self.reject(values)

    def test_plot_coordinates_ticks_and_members_bound(self):
        for field in ('coords', 'ticks', 'members', 'quotient'):
            with self.subTest(field=field):
                data, bundle, obs = finite_fixture()
                if field == 'coords':
                    bundle['plots'][0]['marks'][0]['coords'][0] = '1'
                    obs[0]['relation'] = 'gt'
                    bundle['plots'][0]['ticks'][0].append('1')
                elif field == 'ticks':
                    bundle['plots'][0]['ticks'][0].append('2')
                elif field == 'members':
                    bundle['plots'][0]['marks'][0]['members'] = ['s1']
                else:
                    bundle['trace'][2]['groups'][0]['members'] = []
                self.reject((data, bundle, obs))

    def test_positive_and_negative_quadratic_evidence(self):
        self.assertEqual(self.check(*quadratic_fixture())['results'][0]['verdict'], 'proved')
        self.assertEqual(self.check(*quadratic_fixture(True))['results'][0]['verdict'], 'refuted')

    def test_kernel_omission_rejected(self):
        values = quadratic_fixture()
        values[1]['algebra']['kernel_basis'] = []
        self.reject(values)

    def test_quadratic_witness_and_chart_tampering_rejected(self):
        values = quadratic_fixture(True)
        values[1]['algebra']['witness'] = ['0', '1']
        self.reject(values)
        values = quadratic_fixture()
        values[1]['algebra']['B'][0][0] = '2'
        self.reject(values)


    def test_quadratic_trace_is_connected_to_the_input(self):
        values = quadratic_fixture()
        values[1]['trace'][0]['residual'][0][0] = '3'
        self.reject(values)
        values = quadratic_fixture()
        values[1]['trace'][1]['original_ell'][0] = '2'
        self.reject(values)
        values = quadratic_fixture()
        values[1]['trace'].pop(2)
        self.reject(values)

    def test_tagged_disabled_outcome_does_not_collide_with_target_label(self):
        result = self.check(*system_fixture())['results'][0]
        self.assertEqual(result['verdict'], 'exact')
        self.assertEqual(result['fibers'], [{'target': 0, 'outcome_codes': [0, 1], 'witnesses': [0, 1]}])

    def test_target_outcome_leakage_rejected(self):
        values = system_fixture()
        values[1]['interaction']['operations'][0]['outcomes']['t0'].append({'node': 't0', 'witness': 's1'})
        self.reject(values)
        values = system_fixture()
        values[1]['algebra']['operations'][0]['outcome_codes'][1] = 0
        self.reject(values)

    def test_unbound_static_edges_and_extra_scene_views_rejected(self):
        values = system_fixture()
        values[1]['views'][1]['edges'] = [{'id': 'leak', 'from': 't0', 'to': 't0', 'label': 'unverified result'}]
        self.reject(values)
        values = system_fixture()
        values[1]['views'].append({'id': 'unbound', 'title': 'Extra claim', 'groups': [], 'nodes': []})
        self.reject(values)

    def test_partition_witness_and_source_fiber_omissions_rejected(self):
        values = system_fixture()
        values[1]['algebra']['operations'][0]['fibers'][0]['groups'][1]['witness'] = 0
        self.reject(values)
        values = system_fixture()
        values[1]['views'][0]['nodes'].pop()
        self.reject(values)
        values = system_fixture()
        values[2].pop()
        self.reject(values)

    def test_float_boolean_decimal_and_nonfinite_rationals_rejected(self):
        for bad in (1.0, True, '1.0', 'nan', '1/0', '1/-2', '1/+2', '١/٢', '1/2\n', None):
            with self.subTest(bad=bad):
                values = quadratic_fixture()
                values[0]['A'][0][0] = bad
                values[1]['input_digest'] = digest(values[0])
                self.reject(values)

    def test_unrecognized_trace_rule_rejected(self):
        for factory in (finite_fixture, quadratic_fixture, system_fixture):
            with self.subTest(family=factory.__name__):
                data, bundle, obs = factory()
                bundle['trace'].append({'id': 'rogue', 'rule': 'UNRECOGNIZED_RULE'})
                self.reject((data, bundle, obs))

    def test_malformed_input_has_value_error(self):
        for bad in (None, [], {}, {'kind': 'quadratic', 'A': [[1, 2]]}, {'kind': 'finite', 'objects': [], 'predicates': {}, 'queries': []}):
            values = finite_fixture()
            self.reject((bad, values[1], values[2]))


if __name__ == '__main__':
    unittest.main()
