import copy
import json
import pathlib
import re
import subprocess
import tempfile
import unittest


HERE = pathlib.Path(__file__).resolve().parent


def fixture(repaired=False):
    rows = [
        {'w': 'a0', 'target': 'A', 'readings': {'identity': 'a0'},
         'ports': {'e': 'b0', 'f': None}},
        {'w': 'a1', 'target': 'A', 'readings': {'identity': 'a1'},
         'ports': {'e': None, 'f': None}},
        {'w': 'b0', 'target': 'B', 'readings': {'identity': 'b0'},
         'ports': {'e': None, 'f': 'c' if repaired else None}},
        {'w': 'b1', 'target': 'B', 'readings': {'identity': 'b1'},
         'ports': {'e': None, 'f': 'c'}},
        {'w': 'c', 'target': 'C', 'readings': {'identity': 'c'},
         'ports': {'e': None, 'f': None}},
    ]
    targets = []
    for v in ['A', 'B', 'C']:
        fibre = [r['w'] for r in rows if r['target'] == v]
        targets.append({'v': v, 'readings': {'name': v}, 'fibre': fibre,
                        'possible': {'identity': fibre},
                        'inference': {'identity': {
                            'descends': len(fibre) == 1,
                            'value': fibre[0] if len(fibre) == 1 else None,
                            'counterexample': fibre[:2] if len(fibre) > 1 else None}}})
    return {'kind': 'finite', 'brief': {'name': 'Trace control',
            'tasks': {'source': ['identity'], 'target': ['identity'],
                      'retain': ['identity'], 'exact': True}, 'lifts': {}},
            'view': {'source_rows': rows, 'target_rows': targets,
                     'quotient': [[r['w']] for r in rows],
                     'conventions': {'layout': 'fixed rows'}},
            'previews': [], 'requests': []}


def uniform_fixture():
    return {'kind': 'uniform', 'n': 3, 'start_hist': [2, 1],
            'script': [[0, 'up'], [0, 'up']], 'requested': None,
            'selected': ['0', '1', '0'],
            'seed': {'A': ['0', '1'], 'B': ['0', '1'],
                     'q': {'0': '0', '1': '1'}, 'edits': {}, 'readings': {}},
            'view': {'positions': [{'position': i, 'state': a, 'readings': {}, 'ports': {}}
                                   for i, a in enumerate(['0', '1', '0'])],
                     'bins': [{'label': '0', 'count': 2}, {'label': '1', 'count': 1}],
                     'local_legend': [
                         {'state': '0', 'projected': '0', 'readings': {'bit': '0'},
                          'ports': {'up': '1', 'down': None}},
                         {'state': '1', 'projected': '1', 'readings': {'bit': '1'},
                          'ports': {'up': None, 'down': '0'}}]},
            'result': {'success': {'allowed': [[], ['0', '1'], ['0', '1']],
                                  'layers': [[[[2, 1], 0]], [], [], []],
                                  'count': 0, 'sample': None},
                       'failures': [], 'selected_trace': None},
            'conventions': {'layout': 'named position grid'}}


def node(program, model=None):
    source = 'const H=require(' + json.dumps(str(HERE / 'renderer_helpers.js')) + ');\n'
    source += 'const M=' + json.dumps(model) + ';\n' + program
    result = subprocess.run(['node', '-e', source], text=True, capture_output=True)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def dom_smoke(artifact, action):
    """Exercise DOM construction/events without claiming a browser layout test."""
    from render import interaction_model, render
    page, model = render(artifact), interaction_model(artifact)
    ids = re.findall(r'\bid="([^"]+)"', page)
    selectors = {}
    for name in ('source-index', 'select-source', 'preview-index', 'target-lift-index'):
        selectors[name] = re.findall(r'data-' + name + r'="(\d+)"', page)
    program = r'''
class Element {
 constructor(tag){this.tagName=tag;this.childNodes=[];this.dataset={};this.style={};
   this.events={};this.attributes={};this._text="";this.nodeType=1;this.value="";
   this.classList={toggle(){}};}
 get firstChild(){return this.childNodes[0]||null;}
 get textContent(){return this._text+this.childNodes.map(x=>x.textContent).join("");}
 set textContent(x){this._text=String(x);this.childNodes=[];}
 appendChild(x){this.childNodes.push(x);return x;}
 removeChild(x){this.childNodes.splice(this.childNodes.indexOf(x),1);return x;}
 setAttribute(k,v){this.attributes[k]=v;}
 addEventListener(k,f){(this.events[k]||(this.events[k]=[])).push(f);}
 click(){if(!this.disabled)for(const f of this.events.click||[])f();}
}
const nodes=Object.fromEntries(IDS.map(id=>[id,new Element("div")]));
nodes["linked-witness-data"].textContent=JSON.stringify(M);
const sets={};for(const [key,values] of Object.entries(SELECTORS)) {
 sets["[data-"+key+"]"]=values.map(value=>{
   const n=new Element("button");const camel=key.replace(/-([a-z])/g,(_,c)=>c.toUpperCase());
   n.dataset[camel]=value;return n;});
}
global.document={readyState:"complete",getElementById:id=>nodes[id]||null,
 createElement:tag=>new Element(tag),createElementNS:(ns,tag)=>{const n=new Element(tag);n.namespaceURI=ns;return n;},
 querySelectorAll:selector=>sets[selector]||[]};
function descendants(n){return [n,...n.childNodes.flatMap(descendants)];}
function clickText(id,text){const b=descendants(nodes[id]).find(x=>x.tagName==="button"&&x.textContent===text);if(!b)throw Error("missing button "+text);b.click();}
require(HELPER);
ACTION
'''
    source = 'const M=' + json.dumps(model) + ';\n'
    source += 'const IDS=' + json.dumps(ids) + ';\n'
    source += 'const SELECTORS=' + json.dumps(selectors) + ';\n'
    source += 'const HELPER=' + json.dumps(str(HERE / 'renderer_helpers.js')) + ';\n'
    source += program.replace('ACTION', action)
    result = subprocess.run(['node', '-e', source], text=True, capture_output=True)
    if result.returncode:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


class RendererTests(unittest.TestCase):
    def test_entire_trace_keeps_original_sources(self):
        from render import interaction_model
        model = interaction_model(fixture())
        result = node('console.log(JSON.stringify(H.previewFinite(M,{target:"A"},["e","f"],["A","B","C"])));', model)
        self.assertEqual(result['compatible'], [])
        self.assertEqual([x['failure']['step'] for x in result['executions']], [2, 1])
        model = interaction_model(fixture(True))
        result = node('console.log(JSON.stringify(H.previewFinite(M,{target:"A"},["e","f"],["A","B","C"])));', model)
        self.assertEqual(result['compatible'], ['a0'])
        self.assertEqual(result['executions'][0]['states'], ['a0', 'b0', 'c'])

    def test_resume_keeps_original_distinct_from_example(self):
        from render import interaction_model
        result = node('''
let s=H.initialState(M); s=H.selectFinite(M,s,"a1");
s=H.pauseFinite(M,s); const preview=H.previewFinite(M,{target:"A"},["e"],null);
s=H.selectFinite(M,s,preview.compatible[0]);
const result=H.resumeFinite(M,s);
console.log(JSON.stringify({example:preview.compatible[0], selected:result.state.selected,
 status:result.status}));''', interaction_model(fixture()))
        self.assertEqual(result, {'example': 'a0', 'selected': 'a1', 'status': 'restored'})

    def test_lift_loss_and_ambiguity_use_visible_relation(self):
        from render import interaction_model
        f = fixture()
        f['brief']['lifts'] = {'change': [['a0', 'b0'], ['a0', 'b1'], ['a1', 'b1']]}
        result = node('console.log(JSON.stringify(H.liftFinite(M,"a0","change","B")));', interaction_model(f))
        self.assertEqual(result['eligible'], ['b0', 'b1'])
        self.assertEqual(result['status'], 'ambiguous')
        self.assertEqual(result['selected'], None)
        self.assertEqual(result['forced_loss'], ['identity'])

    def test_uniform_edit_and_pause_use_legend(self):
        from render import interaction_model
        result = node('''
let s=H.initialState(M); const e=H.executeUniform(M,s.selected,[[0,"up"],[0,"up"]],null);
s=H.pauseUniform(M,s); s.selected=["1","0","0"];
s=H.resumeUniform(M,s).state;
console.log(JSON.stringify({failure:e.failure, hist:e.targets,
 restored:s.selected}));''', interaction_model(uniform_fixture()))
        self.assertEqual(result['failure']['step'], 2)
        self.assertEqual(result['hist'], [[2, 1], [1, 2]])
        self.assertEqual(result['restored'], ['0', '1', '0'])

    def test_exact_reading_literals_survive_browser_number_limits(self):
        from render import interaction_model
        f = fixture()
        f['brief']['lifts'] = {'change': [['a0', 'b0'], ['a0', 'b1']]}
        f['view']['source_rows'][0]['readings']['identity'] = {'n': 2 ** 60 + 1, 'k': 7}
        f['view']['source_rows'][2]['readings']['identity'] = {'k': 7, 'n': 2 ** 60 + 1}
        f['view']['source_rows'][3]['readings']['identity'] = {'n': 2 ** 60 + 2, 'k': 7}
        result = node('console.log(JSON.stringify(H.liftFinite(M,"a0","change","B")));', interaction_model(f))
        self.assertEqual(result['retention'][0]['preserved'], ['identity'])
        self.assertEqual(result['retention'][1]['lost'], ['identity'])

    def test_dom_mount_and_original_resume_events(self):
        result = dom_smoke(fixture(), r'''
sets["[data-select-source]"][1].click();
clickText("retention-controls","Pause source → target-only display");
nodes["script-input"].value='["e"]';nodes["requested-input"].value='null';
nodes["preview-run"].click();
clickText("trace-output","Choose this example source");
const chosen=nodes["selected-pane"].textContent;
clickText("retention-controls","Resume retained source");
console.log(JSON.stringify({chosen,restored:nodes["selected-pane"].textContent,status:nodes.status.textContent}));
''')
        self.assertIn('Selected source a0', result['chosen'])
        self.assertIn('Selected source a1', result['restored'])
        self.assertEqual(result['status'], 'Restored the actual retained source.')

    def test_uniform_dom_mount_and_edit_event(self):
        result = dom_smoke(uniform_fixture(), r'''
clickText("selected-pane","up → 1");
console.log(JSON.stringify({source:nodes["selected-pane"].textContent,
 trace:nodes["trace-output"].textContent, families:nodes["family-panels"].textContent}));
''')
        self.assertIn('Position 0', result['source'])
        self.assertIn('First disabled step: None', result['trace'])
        self.assertIn('Accept only paths ending at the final quota [2,1]', result['families'])

    def test_unique_losing_lift_requires_explicit_apply(self):
        f = fixture()
        f['brief']['lifts'] = {'change': [['a1', 'b1']]}
        result = dom_smoke(f, r'''
sets["[data-select-source]"][1].click();
nodes["lift-name"].value="change";nodes["lift-target"].value="B";
nodes["lift-run"].click();
const before=nodes["selected-pane"].textContent, warning=nodes["lift-output"].textContent;
clickText("lift-output","Apply unique lift b1");
console.log(JSON.stringify({before,warning,after:nodes["selected-pane"].textContent,status:nodes.status.textContent}));
''')
        self.assertIn('Selected source a1', result['before'])
        self.assertIn('Unavoidable named loss: identity', result['warning'])
        self.assertIn('No authorized lift preserves all required readings', result['warning'])
        self.assertIn('Selected source b1', result['after'])
        self.assertIn('Lost named readings: identity', result['status'])

    def test_stale_lift_cannot_replace_a_different_selected_source(self):
        f = fixture()
        f['brief']['lifts'] = {'change': [['a1', 'b1']]}
        result = dom_smoke(f, r'''
sets["[data-select-source]"][1].click();
nodes["lift-name"].value="change";nodes["lift-target"].value="B";nodes["lift-run"].click();
sets["[data-select-source]"][0].click();
clickText("lift-output","Apply unique lift b1");
console.log(JSON.stringify({source:nodes["selected-pane"].textContent,status:nodes.status.textContent}));
''')
        self.assertIn('Selected source a0', result['source'])
        self.assertIn('selected source changed', result['status'])

    def test_equal_projection_choices_have_distinct_visible_arcs(self):
        u = uniform_fixture()
        u['n'], u['start_hist'], u['selected'], u['script'] = 1, [1, 0], None, []
        u['view']['local_legend'].append({'state': '0x', 'projected': '0',
            'readings': {'bit': '0x'}, 'ports': {'up': '1', 'down': None}})
        u['result']['success'] = {'allowed': [['0', '0x']],
            'layers': [[[[0, 0], 1]], [[[1, 0], 2]]], 'count': 2,
            'sample': {'origin': ['0'], 'states': [['0']], 'targets': [[1, 0]],
                       'failure': None, 'mismatch': None}}
        result = dom_smoke(u, r'''
console.log(JSON.stringify(descendants(nodes["family-panels"]).filter(n=>n.tagName==="path").map(n=>n.attributes.d)));
''')
        self.assertEqual(len(result), 2)
        self.assertNotEqual(result[0], result[1])

    def test_target_only_lift_keeps_origins_even_with_equal_successor(self):
        from render import interaction_model
        f = fixture()
        f['brief']['lifts'] = {'change': [['a0', 'b0'], ['a1', 'b0']]}
        result = node('console.log(JSON.stringify(H.previewTargetLift(M,"A","change","B")));', interaction_model(f))
        self.assertEqual(result['pairs'], [['a0', 'b0'], ['a1', 'b0']])
        self.assertEqual([item['source'] for item in result['source_results']], ['a0', 'a1'])
        f['brief']['lifts'] = {'change': [['a0', 'b0']]}
        result = node('console.log(JSON.stringify(H.previewTargetLift(M,"A","change","B")));', interaction_model(f))
        self.assertEqual(result['source_results'][1]['result']['eligible'], [])
        self.assertEqual(result['source_results'][1]['result']['forced_loss'], [])

    def test_target_only_lift_does_not_consult_or_replace_paused_source(self):
        f = fixture()
        f['brief']['lifts'] = {'change': [['a0', 'b0'], ['a1', 'b0']]}
        result = dom_smoke(f, r'''
sets["[data-select-source]"][0].click();
clickText("retention-controls","Pause source → target-only display");
nodes["lift-name"].value="change";nodes["lift-target"].value="B";
nodes["target-lift-run"].click();
const sourceBefore=nodes["selected-pane"].textContent, preview=nodes["lift-output"].textContent;
clickText("lift-output","Select example source a1");
const example=nodes["selected-pane"].textContent;
clickText("retention-controls","Resume retained source");
console.log(JSON.stringify({sourceBefore,preview,example,restored:nodes["selected-pane"].textContent}));
''')
        self.assertIn('No source is currently selected', result['sourceBefore'])
        self.assertIn('a0', result['preview'])
        self.assertIn('a1', result['preview'])
        self.assertIn('Selected source a1', result['example'])
        self.assertIn('Selected source a0', result['restored'])

    def test_count_only_resume_distinguishes_deduction_from_retention(self):
        from render import interaction_model
        f = fixture()
        f['brief']['tasks'] = {}
        for row in f['view']['source_rows']:
            row['ports'] = {}
        result = node("""
let s = H.selectFinite(M, H.initialState(M), "c");
const singleton = H.resumeFinite(M, H.pauseFinite(M, s));
s = H.selectFinite(M, singleton.state, "a0");
s = H.selectFinite(M, H.pauseFinite(M, s), "c");
const ambiguous = H.resumeFinite(M, s);
console.log(JSON.stringify({singleton, ambiguous}));
""", interaction_model(f))
        self.assertEqual(result['singleton']['status'], 'deduced')
        self.assertEqual(result['singleton']['state']['selected'], 'c')
        self.assertIsNone(result['ambiguous']['state']['selected'])
        self.assertEqual(result['ambiguous']['candidates'], ['a0', 'a1'])

    def test_edited_target_only_histogram_exposes_fixed_position_assignments(self):
        u = uniform_fixture()
        result = dom_smoke(u, r'''nodes["word-input"].value='["1","1","1"]';
nodes["word-choose"].click();
clickText("retention-controls","Pause source → target-only display");
console.log(JSON.stringify({target:nodes["target-pane"].textContent,
 anchor:nodes["projection-diagram"].textContent}));''')
        self.assertIn('No positions project here.', result['target'])
        self.assertIn('All positions project here.', result['target'])
        self.assertIn('supplied starting histogram [2,1]', result['anchor'])

    def test_bad_atlas_is_rejected(self):
        from render import render
        f = fixture()
        f['view']['source_rows'][0]['ports']['e'] = 'missing'
        with self.assertRaisesRegex(ValueError, 'successor'):
            render(f)

    def test_script_termination_and_html_are_escaped(self):
        from render import render
        f = fixture()
        attack = '</script><img src=x onerror="alert(1)">'
        f['brief']['name'] = attack
        f['view']['source_rows'][0]['readings']['identity'] = attack
        page = render(f)
        self.assertNotIn(attack, page)
        self.assertIn('&lt;/script&gt;', page)
        self.assertIn('\\u003c/script\\u003e', page)
        self.assertIn('Source semantic atlas', page)
        self.assertIn('First disabled step', page)
        self.assertNotIn('src="http', page)

    def test_cli_produces_self_contained_uniform_diagram(self):
        with tempfile.TemporaryDirectory() as directory:
            source = pathlib.Path(directory) / 'input.json'
            target = pathlib.Path(directory) / 'output.html'
            source.write_text(json.dumps(uniform_fixture()))
            result = subprocess.run(['python', str(HERE / 'render.py'), str(source),
                                     '-o', str(target)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            page = target.read_text()
            self.assertIn('Named position diagram', page)
            self.assertIn('Supplied target-only preview', page)
            self.assertIn('Local reading and edit legend', page)
            self.assertIn('linked-witness-data', page)
            self.assertNotIn('renderer_helpers.js', page)


if __name__ == '__main__':
    unittest.main()
