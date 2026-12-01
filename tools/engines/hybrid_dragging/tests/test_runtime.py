"""Black-box tests for the exact browser evaluator and real UI handlers.

The DOM adapter supplies layout/event delivery only. Runtime expressions, guards,
hysteresis, pointer conversion, scene construction, and playback execute unchanged.
"""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def specimen():
    return {
        "schema": "q72-1", "id": "runtime_fixture", "title": "Runtime fixture",
        "variables": ["u", "v"], "bounds": [["-2", "2"], ["-2", "2"]],
        "eta": "1/4",
        "walls": [{"id": "u", "expr": "u", "scale": "1"},
                  {"id": "v", "expr": "v", "scale": "1"},
                  {"id": "sum", "expr": ["add", "u", "v"], "scale": "2"}],
        "facts": [{"id": "u_positive", "guard": {"wall": "u", "in": [1]}},
                  {"id": "zero_sum", "guard": {"wall": "sum", "in": [0]}},
                  {"id": "both_negative", "guard": {"all": [
                      {"wall": "u", "in": [-1]}, {"wall": "v", "in": [-1]}]}}],
        "samples": [{"id": "start", "point": ["-1", "-1"]}],
        "paths": [], "traces": [], "homotopies": [], "corners": [],
        "scene": {"points": [{"id": "p", "xy": ["u", "v"], "label": "P"}],
                  "segments": [], "polygons": [],
                  "handles": [{"point": "p", "variables": [0, 1]}],
                  "view": [-2, 2, -2, 2]}, "notes": []}


class RuntimeTests(unittest.TestCase):
    def node(self, body, spec=None, node_args=()):
        source = (
            "const assert = require('node:assert/strict');\n"
            f"const R = require({json.dumps(str(ROOT / 'runtime.js'))});\n"
            f"const spec = {json.dumps(spec or specimen())};\n" + body)
        result = subprocess.run(["node", *node_args, "-e", source], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_exact_rationals_and_determinant_ignore_float_rounding(self):
        # Floating evaluation would erase the 1/10^30 determinant sign.
        self.node("""
const e = ['det', [['9007199254740993', '1'],
                   ['9007199254740993', ['add','1','1/1000000000000000000000000000000']]]];
assert.equal(R.evalExpr(e, {}).toString(), '9007199254740993/1000000000000000000000000000000');
assert.equal(R.evalExpr(['add'], {}).toString(), '0');
assert.equal(R.evalExpr(['mul'], {}).toString(), '1');
assert.equal(R.evalExpr(['pow', '-2/3', 4], {}).toString(), '16/81');
assert.throws(() => R.evalExpr(['mystery', 'u'], {u:R.Rational.from(1)}));
assert.throws(() => R.Rational.from(0.5));
""")

    def test_json_loader_preserves_arbitrarily_large_integer_coefficients(self):
        self.node("""
const raw=R.parseJSON('{"coefficient":9007199254740993,"quoted":"9007199254740993","small":3,"negative":-9007199254740993}');
assert.equal(R.evalExpr(raw.coefficient,{}).toString(),'9007199254740993');
assert.equal(R.evalExpr(raw.negative,{}).toString(),'-9007199254740993');
assert.equal(raw.small,3);assert.equal(raw.quoted,'9007199254740993');
assert.throws(()=>R.parseJSON('{"x":0.5}'));
assert.throws(()=>R.parseJSON('{"x":1e3}'));
""")

    def test_svg_numeric_conversion_does_not_turn_finite_ratios_into_nan(self):
        self.node("""
const n=10n**500n;
assert.equal(new R.Rational(n+1n,n).toNumber(),1);
assert.equal(new R.Rational(-2n*n-1n,n).toNumber(),-2);
""")

    def test_whole_vector_hysteresis_never_composes_wall_bits(self):
        # Updating u while v or sum remain within their band would invent a vector.
        self.node("""
const rows = R.replay(spec, [['-1','-1'], ['1','1/8'], ['1','1/2'], ['0','1'], ['-1','-1']]);
assert.deepEqual(rows.map(x=>x.actual_signs), [[-1,-1,-1],[1,1,1],[1,1,1],[0,1,1],[-1,-1,-1]]);
assert.deepEqual(rows.map(x=>x.retained_signs), [[-1,-1,-1],[-1,-1,-1],[1,1,1],[1,1,1],[-1,-1,-1]]);
assert.deepEqual(rows[1].actual_state, ['u_positive']);
assert.deepEqual(rows[1].retained_state, ['both_negative']);
""")

    def test_zero_stratum_and_threshold_equality_are_exact(self):
        self.node("""
const rows = R.replay(spec, [['0','0'], ['1/4','1/4'], ['1','-1']]);
assert.deepEqual(rows[0].retained_signs, [0,0,0]);
assert.deepEqual(rows[1].retained_signs, [1,1,1]);
assert.deepEqual(rows[2].retained_signs, [1,1,1]);
assert.deepEqual(rows[2].actual_state, ['u_positive','zero_sum']);
assert.throws(() => R.evaluate(spec, ['3','0']));
""")

    def test_invalid_scene_handle_is_rejected_before_mount(self):
        self.node("""
spec.scene.points[0].xy[0] = ['add','u','1'];
assert.throws(() => R.validateSpec(spec), /handle/i);
""")

    def test_real_pointer_handlers_quantize_and_keep_history(self):
        self.node(f"""
const {{DocumentStub, pointerReplay}} = require({json.dumps(str(ROOT / 'replay.js'))});
const doc = new DocumentStub();
const ui = R.mount([spec], [], doc);
const result = pointerReplay(ui, [['-1','-1'], ['1','1/8'], ['1','1/2'], ['0','1']]);
assert.deepEqual(result.map(x=>x.point), [['-1','-1'],['1','1/8'],['1','1/2'],['0','1']]);
assert.deepEqual(result.map(x=>x.retained_signs), [[-1,-1,-1],[-1,-1,-1],[1,1,1],[1,1,1]]);
assert.ok(doc.getElementById('q72-actual').textContent.includes('zero'));
assert.ok(doc.getElementById('q72-geometry').children.length > 0);
""")

    def test_legal_playback_follows_selected_candidate_and_reports_rejection(self):
        self.node(f"""
const {{DocumentStub}} = require({json.dumps(str(ROOT / 'replay.js'))});
spec.homotopies = [{{id:'avoid_origin', invariants:[{{id:'radius',expr:['add',['pow','u',2],['pow','v',2]],relation:'>'}}],
  candidates:[{{vertices:[['-1','0'],['1','0']]}},{{vertices:[['-1','0'],['0','1'],['1','0']]}}]}}];
const cert = {{homotopies:[{{id:'avoid_origin',selected:1,status:'certified',candidates:[{{index:0,legal:false,edges:[]}},{{index:1,legal:true,edges:[]}}]}}]}};
const doc = new DocumentStub(), ui = R.mount([spec],[cert],doc);
assert.equal(ui.motions.length,1);
doc.getElementById('q72-motion').dispatchEvent({{type:'change'}});
const slider=doc.getElementById('q72-progress');slider.value='2048';slider.dispatchEvent({{type:'input'}});
assert.deepEqual(ui.point,['0','1']);
assert.ok(doc.getElementById('q72-motion-report').textContent.includes('false'));
const noCert=R.mount([spec],[],new DocumentStub());assert.equal(noCert.motions.length,0);
""")

    def test_handle_drag_and_nonplotted_text_input_use_real_handlers(self):
        spec = specimen()
        spec['variables'].append('z')
        spec['bounds'].append(['-2', '2'])
        spec['samples'][0]['point'].append('0')
        self.node(f"""
const {{DocumentStub}} = require({json.dumps(str(ROOT / 'replay.js'))});
const doc=new DocumentStub(),ui=R.mount([spec],[],doc);
const handle=ui.geometrySvg.children.find(e=>e.getAttribute('data-handle')==='p');
handle.dispatchEvent({{type:'pointerdown',clientX:460,clientY:140,pointerId:2}});
ui.geometrySvg.dispatchEvent({{type:'pointerup',pointerId:2}});
assert.deepEqual(ui.point,['1','1','0']);
const z=doc.getElementById('q72-input-2');z.value='1/3';z.dispatchEvent({{type:'change'}});
assert.deepEqual(ui.point,['1','1','1/3']);
z.value='3';z.dispatchEvent({{type:'change'}});assert.deepEqual(ui.point,['1','1','1/3']);
assert.ok(doc.getElementById('q72-status').textContent.includes('outside'));
""", spec)

    def test_corner_action_composition_preserves_history(self):
        self.node("""
const c={id:'cycle',kind:'finite_action',degree:3,generators:{s:[1,0,2],t:[0,2,1]},
 lhs:['s','t','s'],rhs:['t','s','t'],expect:'equal',inverses:[['s','s'],['t','t']]};
const a=R.cornerActions(c);assert.equal(a.equal,true);assert.deepEqual(a.lhs,[2,1,0]);
assert.deepEqual(a.action(['s']),[1,0,2]);
assert.deepEqual(a.action(['s','t']),[2,0,1]);
const f=R.cornerActions({id:'free',kind:'free_group_action',degree:2,
 generators:{s:[[1,2,-1],[1]],S:[[2],[-2,1,2]]},lhs:['s','S'],rhs:[],expect:'equal',inverses:[['s','S']]});
assert.equal(f.equal,true);assert.deepEqual(f.lhs,[[1],[2]]);
""")

    def test_bound_corner_paths_are_playable_and_binding_remains_visible(self):
        self.node(f"""
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.paths=[{{id:'loop',vertices:[['-1','-1'],['1','-1'],['1','1'],['-1','1'],['-1','-1']],invariants:[]}}];
spec.corners=[{{id:'holonomy',kind:'finite_action',degree:2,generators:{{s:[1,0]}},lhs:['s'],rhs:[],expect:'different',lhs_path:'loop',rhs_path:'loop'}}];
const cert={{paths:[{{id:'loop',edges:[],legal:true}}],corners:[{{id:'holonomy',path_binding:{{lhs_path:'loop',rhs_path:'loop',lhs_actions:['s'],rhs_actions:[],holds:true}}}}]}};
const doc=new DocumentStub(),ui=R.mount([spec],[cert],doc);
assert.equal(ui.motions.length,1);assert.equal(ui.motions[0].id,'loop');
assert.ok(doc.getElementById('q72-corners').textContent.includes('lhs_actions'));
ui.playbackAt(1024,true);assert.deepEqual(ui.point,['1','-1']);
""")

    def test_certified_root_comparison_and_playback_branch_prefix_are_exact(self):
        self.node(f"""
const p=['-1/2','0','1'],root={{exact:null,interval:['0','1'],multiplicity:1,event:'crossing'}};
assert.equal(R.compareCertifiedRoot('2/3',root,p),-1);
assert.equal(R.compareCertifiedRoot('3/4',root,p),1);
assert.equal(R.compareCertifiedRoot('1/2',{{exact:'1/2',interval:['1/2','1/2']}},['-1/2','1']),0);
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.paths=[{{id:'cross',vertices:[['-1','-1'],['1','-1']],invariants:[]}}];
spec.corners=[{{id:'transport',kind:'finite_action',degree:2,generators:{{s:[1,0]}},lhs:['s'],rhs:['s'],expect:'equal',lhs_path:'cross',rhs_path:'cross'}}];
const cert={{paths:[{{id:'cross',legal:true,edges:[{{joint:{{polynomial:['-1','2'],events:[{{root:{{exact:'1/2',interval:['1/2','1/2']}},actions:['s'],action_status:'ordered'}}]}}}}]}}],
 corners:[{{id:'transport',path_binding:{{lhs_path:'cross',rhs_path:'cross',lhs_actions:['s'],rhs_actions:['s'],holds:true}}}}]}};
const doc=new DocumentStub(),ui=R.mount([spec],[cert],doc);
ui.playbackAt(2048,true);assert.deepEqual(ui.branchWords.transport,[]);
ui.playbackAt(2049);assert.deepEqual(ui.branchWords.transport,['s']);
ui.playbackAt(1000);assert.deepEqual(ui.branchWords.transport,[]);
""")

    def test_automatic_search_candidate_vertices_drive_playback(self):
        self.node(f"""
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.homotopies=[{{id:'search',search:{{start:['-1','0'],end:['1','0'],subdivisions:2}},invariants:[]}}];
const cert={{homotopies:[{{id:'search',status:'certified',selected:1,candidates:[
 {{index:0,vertices:[['-1','0'],['1','0']],legal:false,edges:[]}},
 {{index:1,vertices:[['-1','0'],['0','1'],['1','0']],legal:true,edges:[]}}]}}]}};
const ui=R.mount([spec],[cert],new DocumentStub());ui.playbackAt(2048,true);
assert.deepEqual(ui.point,['0','1']);
""")

    def test_exact_live_segment_kernel_resolves_skipped_walls(self):
        self.node("""
spec.walls=[{id:'double',expr:['mul',['sub','u','1/2'],['add','u','1/2']],scale:'1'}];
spec.facts=[];spec.event_rules=[{wall:'double',action:'s'}];
const events=R.segmentEvents(spec,['-1','1'],['1','1']);
assert.deepEqual(events.events.map(e=>e.root.exact),['1/4','3/4']);
assert.deepEqual(events.events.map(e=>e.before_signs),[[1],[-1]]);
assert.deepEqual(events.events.map(e=>e.after_signs),[[-1],[1]]);
assert.deepEqual(events.events.map(e=>e.actions),[['s'],['s']]);
assert.deepEqual(events.events.map(e=>e.action_status),['ordered','ordered']);
const tangent=R.analyzePolynomial(['1/4','-1','1']);
assert.deepEqual(tangent.roots,[{exact:'1/2',interval:['1/2','1/2'],multiplicity:2,event:'tangency'}]);
assert.deepEqual(tangent.signs,[0,1]);
const endpoints=R.analyzePolynomial(['0','0','1','-2','1']);
assert.deepEqual(endpoints.roots.map(r=>[r.exact,r.multiplicity,r.event]),[['0',2,'endpoint'],['1',2,'endpoint']]);
assert.deepEqual(R.analyzePolynomial(['-1/2','0','1']).signs,[-1,0,1]);
""")

    def test_live_branch_transport_keeps_inverse_history_and_singularity_failure(self):
        self.node(f"""
const {{DocumentStub,pointerReplay}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.walls=[{{id:'x',expr:'u',scale:1}},{{id:'y',expr:'v',scale:1}},{{id:'r',expr:['add',['pow','u',2],['pow','v',2]],scale:1}}];spec.facts=[];
spec.event_rules=[{{wall:'y',before:{{wall:'y',in:[1]}},at:{{wall:'x',in:[-1]}},action:'a'}},{{wall:'y',before:{{wall:'y',in:[-1]}},at:{{wall:'x',in:[-1]}},action:'A'}}];
spec.paths=[{{id:'loop',vertices:[['1','1'],['-1','1'],['-1','-1'],['1','-1'],['1','1']],invariants:[{{id:'avoid_origin',expr:['add',['pow','u',2],['pow','v',2]],relation:'>'}}]}}];
spec.corners=[{{id:'cover',kind:'finite_action',degree:3,generators:{{a:[1,2,0],A:[2,0,1]}},inverses:[['a','A']],lhs:['a'],rhs:[],expect:'different',lhs_path:'loop',rhs_path:'loop'}}];
const ui=R.mount([spec],[],new DocumentStub());
pointerReplay(ui,[['1','1'],['-1','1'],['-1','-1'],['1','-1'],['1','1'],['1','-1'],['-1','-1'],['-1','1'],['1','1']]);
assert.deepEqual(ui.branchWords.cover,['a','A']);assert.deepEqual(ui.branchProblems,{{}});
ui.setPoint(['-1','-1']);assert.ok(ui.branchProblems.cover.includes('avoid_origin'));
const old=ui.branchWords.cover.slice();ui.setPoint(['1','-1']);ui.setPoint(['1','1']);
assert.deepEqual(ui.branchWords.cover,old);assert.ok(ui.branchProblems.cover);
ui.reset(['1','1']);assert.deepEqual(ui.branchProblems,{{}});assert.deepEqual(ui.branchWords.cover,[]);
""")

    def test_catalogue_playback_updates_all_compatible_registers(self):
        self.node(f"""
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.walls=[{{id:'x',expr:'u',scale:1}}];spec.facts=[];
spec.event_rules=[{{wall:'x',action:'s'}}];
spec.homotopies=[{{id:'unrelated_name',candidates:[{{vertices:[['-1','1'],['1','1']]}}],invariants:[]}}];
spec.corners=[{{id:'register_a',kind:'finite_action',degree:2,generators:{{s:[1,0]}},lhs:['s'],rhs:['s'],expect:'equal'}},
 {{id:'register_b',kind:'finite_action',degree:3,generators:{{s:[1,2,0]}},lhs:['s'],rhs:['s'],expect:'equal'}},
 {{id:'unavailable',kind:'finite_action',degree:2,generators:{{q:[1,0]}},lhs:[],rhs:[],expect:'equal'}}];
const cert={{homotopies:[{{id:'unrelated_name',selected:0,status:'certified',candidates:[{{index:0,legal:true,vertices:[['-1','1'],['1','1']],edges:[{{joint:R.segmentEvents(spec,['-1','1'],['1','1'])}}]}}]}}]}};
const ui=R.mount([spec],[cert],new DocumentStub());ui.playbackAt(4096,true);
assert.deepEqual(ui.branchWords.register_a,['s']);assert.deepEqual(ui.branchWords.register_b,['s']);
assert.ok(ui.branchProblems.unavailable.includes('no generator'));
ui.playbackAt(1024);assert.deepEqual(ui.branchWords.register_a,[]);assert.deepEqual(ui.branchWords.register_b,[]);
""")

    def test_root_isolation_has_no_javascript_call_stack_limit(self):
        self.node("""
const denominator=1n<<1100n;
const roots=R.analyzePolynomial(['0','-1/'+denominator,'1']).roots;
assert.deepEqual(roots.map(r=>r.exact),['0','1/'+denominator]);
assert.deepEqual(roots.map(r=>r.multiplicity),[1,1]);
""", node_args=['--stack-size=128'])

    def test_signed_rational_literals_match_checker_language(self):
        self.node("""
spec.eta='+1/8';assert.equal(R.evalExpr('+3/-4',{}).toString(),'-3/4');
assert.equal(R.evalExpr('-3/+4',{}).toString(),'-3/4');
assert.deepEqual(R.replay(spec,[['-1','-1'],['+1/8','+1/8']])[1].retained_signs,[1,1,1]);
""")

    def test_default_wall_scale_matches_checker_language(self):
        self.node("""
spec.walls.forEach(w=>delete w.scale);
assert.deepEqual(R.evaluate(spec,['1','1']).normalized,['1','1','2']);
""")

    def test_rational_scene_view_matches_checker_language(self):
        self.node(f"""
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
spec.scene.view=['-1/2','+1/2','-1','1'];spec.samples=[{{id:'zero',point:['0','0']}}];
R.validateSpec(spec);
const ui=R.mount([spec],[],new DocumentStub());
const p=ui.geometrySvg.children.find(e=>e.getAttribute('data-handle')==='p');
assert.equal(p.getAttribute('cx'),'320');assert.equal(p.getAttribute('cy'),'240');
""")

    def test_one_parameter_without_optional_scene_or_samples_remains_interactive(self):
        self.node(f"""
const {{DocumentStub,pointerReplay}}=require({json.dumps(str(ROOT / 'replay.js'))});
const minimal={{schema:'q72-1',id:'minimal',variables:['t'],bounds:[['-1','1']],eta:'1/8',walls:[{{id:'w',expr:'t'}}]}};
const doc=new DocumentStub(),ui=R.mount([minimal],[],doc);
assert.deepEqual(ui.point,['0']);assert.deepEqual(ui.axes,[0,-1]);
assert.deepEqual(pointerReplay(ui,[['-1'],['1']]).map(r=>r.actual_signs),[[-1],[1]]);
doc.getElementById('q72-sample').dispatchEvent({{type:'change'}});
assert.deepEqual(ui.point,['0']);
""")

    def test_generator_is_self_contained_and_embedded_input_is_not_executable(self):
        # Removing script-safe JSON escaping would execute a spec note as HTML.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            spec = specimen()
            spec['notes'] = ['</script><script>globalThis.INJECTED=1</script>']
            source, output = folder / 'raw.json', folder / 'demo.html'
            source.write_text(json.dumps(spec))
            generated = subprocess.run(['python3', str(ROOT / 'generate_html.py'),
                                        '--specs', str(source), '--output', str(output)],
                                       text=True, capture_output=True)
            self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)
            self.node(f"""
const fs=require('node:fs'),vm=require('node:vm');
const {{DocumentStub}}=require({json.dumps(str(ROOT / 'replay.js'))});
const html=fs.readFileSync({json.dumps(str(output))},'utf8'),doc=new DocumentStub();
const context={{document:doc,console}};context.globalThis=context;vm.createContext(context);
const scripts=Array.from(html.matchAll(/<script(?: [^>]*)?>([\\s\\S]*?)<\\/script>/g));
assert.equal(scripts.length,1);vm.runInContext(scripts[0][1],context);
assert.equal(context.INJECTED,undefined);
assert.ok(doc.getElementById('q72-actual').textContent.includes('-1'));
assert.ok(!/<(?:script|link)[^>]*(?:src|href)=['"]https?:/.test(html));
""")


if __name__ == '__main__':
    unittest.main()
