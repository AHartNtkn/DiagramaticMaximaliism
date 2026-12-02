import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent


def scene():
    return {
        'title': '</script><img src=x onerror="bad()"> & π',
        'plots': [{
            'id': 'rail', 'title': 'Rank rail', 'axes': ['value'],
            'ticks': [['0', '2/2', '1', '1000000']],
            'marks': [
                {'id': 'zero', 'coords': ['0'], 'members': ['z']},
                {'id': 'one', 'coords': ['1'], 'members': ['a & b']},
                {'id': 'same', 'coords': ['2/2'], 'members': ['q']},
                {'id': 'far', 'coords': ['1000000'], 'members': ['r']},
            ], 'explanation': 'Only order and equality are geometric evidence.'
        }],
        'equations': ['a < b & b > c'],
        'views': [
            {'id': 'source', 'title': 'Source', 'groups': [{'id':'g','label':'all'}],
             'nodes': [{'id': s, 'label': s, 'group': 'g', 'meta': 'object '+s} for s in ['p','q']]},
            {'id': 'target', 'title': 'Related', 'groups': [{'id':'h','label':'related'}],
             'nodes': [{'id': t, 'label': t, 'group': 'h', 'meta': 'target '+t} for t in ['z']]
                      + [{'id':'bottom','label':'disabled (no edit)','group':'h','meta':'tagged disabled outcome'}]}
        ],
        'interaction': {
            'source_view':'source', 'target_view':'target',
            'projection':{'p':'z','q':'z'},
            'operations': [
                {'name':'shift', 'steps':{'p':'q','q':None},
                 'outcomes':{'z':[{'node':'z','witness':'p'},{'node':'bottom','witness':'q'}]}},
                {'name':'remove p', 'steps':{'p':None,'q':None},
                 'outcomes':{'z':[{'node':'bottom','witness':'p'}]}},
            ], 'initial_source':'p', 'initial_target':'z'
        }
    }


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            self.current = [dict(attrs), '']
            self.scripts.append(self.current)
    def handle_endtag(self, tag):
        if tag == 'script':
            self.current = None
    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data


class RendererTests(unittest.TestCase):
    def renderer(self):
        path = ROOT / 'render.py'
        self.assertTrue(path.exists(), 'render.py implementation is missing')
        spec = importlib.util.spec_from_file_location('q54_renderer', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_svg_escapes_user_labels_and_has_no_external_resources(self):
        rendered = self.renderer().render_svg(scene())
        tree = ET.fromstring(rendered)
        self.assertEqual(tree.tag, '{http://www.w3.org/2000/svg}svg')
        text = ''.join(tree.itertext())
        self.assertIn(scene()['title'], text)
        self.assertIn('a < b & b > c', text)
        self.assertFalse(any(element.tag.endswith(('image', 'script', 'foreignObject')) for element in tree.iter()))
        for element in tree.iter():
            for key, value in element.attrib.items():
                if key.endswith('href'):
                    self.assertTrue(value.startswith('#'))

    def test_rank_geometry_preserves_rational_equality_and_not_magnitude(self):
        tree = ET.fromstring(self.renderer().render_svg(scene()))
        marks = {e.get('data-mark-id'): e for e in tree.iter() if e.get('data-mark-id')}
        positions = {key: -float(value.get('data-y')) for key, value in marks.items()}
        self.assertEqual(positions['one'], positions['same'])
        self.assertGreater(positions['one'], positions['zero'])
        self.assertAlmostEqual(positions['one'] - positions['zero'], positions['far'] - positions['one'])
        self.assertLess(float(tree.get('viewBox').split()[2]), 2000)
        ticks = [e.get('data-tick-value') for e in tree.iter() if e.get('data-axis') == '0']
        self.assertEqual(ticks, ['0', '1', '1000000'])

    def test_html_preserves_exact_interaction_data_without_script_injection(self):
        rendered = self.renderer().render_html(scene())
        parsed = Scripts()
        parsed.feed(rendered)
        self.assertEqual(len(parsed.scripts), 2)
        embedded = [s for s in parsed.scripts if s[0].get('id') == 'bundle-data']
        self.assertEqual(len(embedded), 1)
        self.assertEqual(json.loads(embedded[0][1]), scene())
        self.assertNotIn('<img src=x', rendered)
        self.assertNotIn(' src="http', rendered)
        self.assertIn('data-node-id="bottom"', rendered)
        self.assertIn('data-view-id="source"', rendered)
        self.assertIn('data-view-id="target"', rendered)

    def test_mark_labels_agree_with_object_views_in_all_artifacts(self):
        bundle = scene()
        bundle['views'][0]['nodes'][0]['label'] = 'Named source'
        bundle['plots'][0]['marks'][0]['members'] = ['p']
        rendered = self.renderer()
        for svg in (rendered.render_svg(bundle), rendered.render_svg(bundle, evidence_only=True)):
            tree = ET.fromstring(svg)
            mark = next(e for e in tree.iter() if e.get('data-mark-id') == 'zero')
            self.assertIn('Named source', ''.join(mark.itertext()))
        html = rendered.render_html(bundle)
        self.assertIn('1 member: Named source</li>', html)

    def test_two_axis_geometry_preserves_zero_incidence(self):
        bundle = scene()
        bundle['plots'] = [{'id':'orthant','title':'Two axes','axes':['x','y'],
            'ticks':[['-2','0','3'],['-7','0','11']],
            'marks':[{'id':'origin','coords':['0','0'],'members':['o']},
                     {'id':'up','coords':['3','11'],'members':['p']},
                     {'id':'down','coords':['-2','-7'],'members':['q']}], 'explanation':''}]
        tree = ET.fromstring(self.renderer().render_svg(bundle))
        marks = {e.get('data-mark-id'): e for e in tree.iter() if e.get('data-mark-id')}
        self.assertGreater(float(marks['up'].get('data-x')), float(marks['origin'].get('data-x')))
        self.assertLess(float(marks['up'].get('data-y')), float(marks['origin'].get('data-y')))
        self.assertLess(float(marks['down'].get('data-x')), float(marks['origin'].get('data-x')))
        self.assertGreater(float(marks['down'].get('data-y')), float(marks['origin'].get('data-y')))

    def test_viewer_model_steps_witnesses_and_disabled_outcomes(self):
        path = ROOT / 'viewer.js'
        self.assertTrue(path.exists(), 'viewer.js implementation is missing')
        program = r'''
const fs = require('fs');
const assert = require('assert').strict;
const {makeModel} = require(process.argv[1]);
const m = makeModel(JSON.parse(fs.readFileSync(0, 'utf8')));
assert.equal(m.snapshot().source, 'p');
assert.equal(m.snapshot().preview, 'q');
assert.deepEqual(m.snapshot().outcomes.map(o => o.node), ['z','bottom']);
m.selectOutcome(1);
assert.equal(m.snapshot().source, 'q');
assert.equal(m.snapshot().preview, null);
assert.equal(m.snapshot().witness, 'q');
m.selectOperation(1);
assert.equal(m.snapshot().preview, null);
assert.deepEqual(m.snapshot().outcomes.map(o => o.node), ['bottom']);
assert.equal(m.apply(), false);
assert.equal(m.snapshot().source, 'q');
m.selectOperation(0);
m.selectSource('p');
assert.equal(m.apply(), true);
assert.equal(m.snapshot().source, 'q');
assert.equal(m.snapshot().target, 'z');
assert.equal(m.snapshot().preview, null);
assert.deepEqual(m.snapshot().outcomes, [{node:'z',witness:'p'},{node:'bottom',witness:'q'}]);
m.selectSource('p');
m.selectTarget('bottom');
assert.equal(m.apply(), false);
assert.equal(m.snapshot().source, 'p');
assert.deepEqual(m.snapshot().outcomes, []);
m.selectTarget('z');
m.selectOutcome(0);
assert.equal(m.snapshot().source, 'p');
assert.equal(m.snapshot().target, 'z');
'''
        result = subprocess.run(['node','-e',program,str(path)],input=json.dumps(scene()),text=True,capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_empty_views_are_explicit_and_need_no_interaction(self):
        bundle = {'title':'Empty system','plots':[],'equations':[],
                  'views':[{'id':'source','title':'Source','groups':[],'nodes':[]}]}
        rendered = self.renderer().render_html(bundle)
        self.assertIn('No states', rendered)
        self.assertNotIn('id="apply-edit"', rendered)

    def test_standalone_svg_draws_initial_steps_and_distinct_disabled_outcome(self):
        tree = ET.fromstring(self.renderer().render_svg(scene()))
        views = {e.get('data-view-id'):e for e in tree.iter() if e.get('data-view-id')}
        source_edges = [(e.get('data-from'),e.get('data-to')) for e in views['source'].iter() if e.get('data-edge-id')]
        target_edges = [(e.get('data-from'),e.get('data-to')) for e in views['target'].iter() if e.get('data-edge-id')]
        self.assertEqual(source_edges, [('p','q')])
        self.assertEqual(target_edges, [('z','z'),('z','bottom')])
        bottom = [e for e in views['target'].iter() if e.get('data-node-id') == 'bottom'][0]
        self.assertEqual(bottom.get('data-outcome-kind'), 'disabled')
        self.assertTrue(any(e.get('class') == 'disabled-glyph' for e in bottom.iter()))


if __name__ == '__main__':
    unittest.main()
