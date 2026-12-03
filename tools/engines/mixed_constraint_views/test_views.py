"""Compare the public readers with direct membership in the supplied tuples."""
import copy
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from app import Application
from build import build
from check import verify
from compare import compare
from fixtures import mixed, homogeneous, pair


EXAMPLES = Path(__file__).with_name('examples')


def completions(raw, commitments):
    names = sorted({name for bag in raw['nodes'] for name in bag['vars']})
    for bits in itertools.product((0, 1), repeat=len(names)):
        assignment = dict(zip(names, bits))
        if all(assignment[v] == b for v, b in commitments.items()) and all(
            ''.join(str(assignment[v]) for v in bag['vars']) in bag['rows'] for bag in raw['nodes']
        ):
            yield assignment


class Views(unittest.TestCase):
    def test_signed_indicators_and_raw_projection(self):
        source = json.loads((EXAMPLES / 'relay.json').read_text())
        app = Application()
        loaded = app.load(source)
        self.assertEqual(loaded['mode'], 'ruler')
        self.assertEqual(len(list(completions(source, {}))), 6)
        self.assertTrue(loaded['source_insights'])
        for name, bit in [('inlet', 0), ('lamp', 0), ('inlet', None), ('alarm', 1), ('lamp', None)]:
            app.edit(name, bit)
            expected = list(completions(source, app.index.commitments))
            for v in loaded['variables']:
                status = app.select(v)
                self.assertEqual(status['domain'], sorted({a[v] for a in expected}))
                self.assertEqual(status['cut_count'], len(expected))
            report, _ = build(source, app.index.commitments.items(), 'gate')
            self.assertTrue(verify(source, report))
            witness = report['one_witness']
            self.assertTrue(witness in expected if expected else witness is None)

    def test_same_endpoint_edit_costs(self):
        for m in (1, 3, 16, 65):
            raw = mixed(m)
            result = compare(raw, ('x0', 0), (f'x{m}', 1))
            eager = result['readers']['eager']
            self.assertEqual((eager['changed_masks'], eager['changed_feasibility_bits']), (2*m-1, 3*m-1))
            for reader in result['readers'].values():
                self.assertEqual(reader['domain_before_edit'], (0,))
                self.assertEqual(reader['domain_after_edit'], ())
            self.assertEqual(result['common_evidence']['checking']['reason_records_checked'], 2)
            balanced = result['readers']['balanced_joint_path_dp']['edit']
            self.assertEqual(balanced['leaf_recomputations'], 1)
            self.assertLessEqual(balanced['product_recomputations'], (2*m-1).bit_length())
            self.assertEqual(result['commitments'], {'x0': 0, f'x{m}': 1})

    def test_joint_separator_and_single_row_edits(self):
        for changed in (False, True):
            raw = pair(changed)
            for values in ([('x', 1)], [('w', 1)], [('x', 1), ('w', 1)]):
                subject, _ = build(raw, values, 'w')
                expected = list(completions(raw, dict(values)))
                self.assertEqual(subject['domain'], sorted({a['w'] for a in expected}))
                self.assertTrue(verify(raw, subject))
            self.assertEqual(subject['feasible'], changed)
        for name in ('matched_weaken_order', 'matched_weaken_parity'):
            raw = json.loads((EXAMPLES / (name + '.json')).read_text())
            edits = [('x0', 0), ('x4', 1)]
            subject, _ = build(raw, edits, 'y2')
            self.assertTrue(verify(raw, subject))
            self.assertEqual(list(completions(raw, dict(edits))), [subject['one_witness']])

    def test_each_factor_essential_to_endpoint_refusal(self):
        raw = mixed(3)
        edits = [('x0', 0), ('x3', 1)]
        for position in range(len(raw['nodes'])):
            changed = copy.deepcopy(raw)
            changed['nodes'][position]['rows'] += ['101' if position % 2 else '011']
            result, _ = build(changed, edits, 'x3')
            self.assertTrue(verify(changed, result))
            self.assertIn(result['one_witness'], list(completions(changed, dict(edits))))

    def test_branching_empty_separator_and_empty_table(self):
        raw = {'nodes': [{'id': 'root', 'vars': ['x'], 'rows': ['0', '1']},
                         {'id': 'first', 'vars': ['a', 'x'], 'rows': ['00', '11']},
                         {'id': 'second', 'vars': ['b', 'x'], 'rows': ['00', '11']},
                         {'id': 'third', 'vars': ['c'], 'rows': ['0']}],
               'edges': [['root', name] for name in ('first', 'second', 'third')]}
        result = compare(raw, ('a', 0), ('b', 1))
        self.assertIn('joint_tree_dp', result['readers'])
        for possible in (True, False):
            if not possible:
                raw['nodes'][-1]['rows'] = []
            subject, _ = build(raw, [('a', 1)], 'b')
            self.assertEqual(subject['domain'], [1] if possible else [])
            self.assertTrue(verify(raw, subject))

    def test_unbounded_depth_and_one_node(self):
        for raw in (homogeneous(1100, parity=True), {'nodes': [{'id': '', 'vars': [''], 'rows': []}], 'edges': []}):
            subject, _ = build(raw)
            self.assertTrue(verify(raw, subject))

    def test_claims_checked_against_source(self):
        for raw in (pair(), mixed(2)):
            subject, _ = build(raw)
            self.assertTrue(verify(raw, subject))
            for key, wrong in [('domain', []), ('feasible', False), ('one_witness', {})]:
                self.assertFalse(verify(raw, dict(subject, **{key: wrong})))
            subject['metadata']['nodes'][raw['nodes'][0]['id']]['affine'] = []
            self.assertFalse(verify(raw, subject))

    def test_browser_selected_coordinate_reuse(self):
        app = Application()
        app.load(mixed(4))
        app.edit('x0', 0)
        self.assertFalse(app.probe('x4', 1)['feasible'])
        self.assertEqual(app.index.commitments, {'x0': 0})
        self.assertFalse(app.edit('x4', 1)['feasible'])
        self.assertEqual(app.compact_certificate()['certificate']['proof']['rule'], 'separated_bounds')
        app.edit('x4', None)
        app.edit('x0', None)
        app.edit('y2', 0)
        self.assertEqual(app.select('x1')['domain'], [1])
        self.assertTrue(app.edit('x1', 1)['feasible'])
        self.assertIsNotNone(app.witness()['assignment'])

    def test_entry_point_exports_svg_and_checkable_answer(self):
        with tempfile.TemporaryDirectory() as directory:
            answer, svg = (Path(directory) / filename for filename in ('answer.json', 'source.svg'))
            source = EXAMPLES / 'relay.json'
            root = EXAMPLES.parent
            subprocess.run([sys.executable, str(root/'build.py'), str(source),
                            '--commit', 'lamp=0', '--commit', 'inlet=0', '--withdraw', 'lamp',
                            '--select', 'lamp', '--out', str(answer), '--svg', str(svg)], check=True)
            self.assertEqual(json.loads(answer.read_text())['domain'], [1])
            self.assertTrue(ElementTree.parse(svg).getroot().tag.endswith('svg'))
            checker = subprocess.run([sys.executable, str(root/'check.py'), str(source), str(answer)],
                                     check=True, capture_output=True)
            self.assertTrue(json.loads(checker.stdout)['verified'])
