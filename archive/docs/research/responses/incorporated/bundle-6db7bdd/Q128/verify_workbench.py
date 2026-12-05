#!/usr/bin/env python3
"""Exercise the actual local workbench DOM in an installed QtWebEngine browser."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent

SCRIPT = r"""
(function () {
  try {
    const tests = __TESTS__;
    const must = (ok, message) => { if (!ok) throw Error(message); };
    const equal = ContextReader.equal, key = ContextReader.key;
    const sort = rows => rows.map(key).sort();
    const normalized = rows => sort(rows.map(r=>({scope:[...r.scope].sort(),value:r.value,whole:r.whole,assignment:r.assignment})));
    const el = id => document.getElementById(id);
    const app = window.ContextWorkbench, models = window.CONTEXT_MODELS;
    const counts = {library_binary_sites:0,displayed_key_checks:0,native_reference_checks:0,native_record_overlap_checks:0,ui_queries:0,ui_native_returns:0,ui_overview_returns:0,setup_native_returns:0,response_sites:0,button_actions:0,continuation_checks:0};
    const set = (id,value) => { el(id).value=value; el(id).dispatchEvent(new Event('change',{bubbles:true})); };
    const click = id => { el(id).click();counts.button_actions++;must(!el('error').textContent,'UI error: '+el('error').textContent); };
    const spelling = value => typeof value === 'string' && /^[A-Za-z0-9_.:/+-]+$/.test(value) ? value :
      JSON.stringify(value).replace(/[\u007f-\uffff]/g,c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0')).replace(/ /g,'\\u0020');
    function auditGraph() {
      const model=models[app.modelIndex],svg=el('native-picture').querySelector('svg');
      const records=new Map();
      svg.querySelectorAll('[data-native-kind]').forEach(g=>{
        const rect=g.querySelector('rect'),r={};['x','y','width','height'].forEach(a=>r[a]=Number(rect.getAttribute(a)));
        records.set(key([g.dataset.nativeKind,JSON.parse(g.dataset.nativeIdJson)]),r);
      });
      const boxes=[...records.values()];
      boxes.forEach((a,i)=>boxes.slice(i+1).forEach(b=>{
        must(!(Math.max(a.x,b.x)<Math.min(a.x+a.width,b.x+b.width)&&Math.max(a.y,b.y)<Math.min(a.y+a.height,b.y+b.height)),'Native record rectangles overlap');
        counts.native_record_overlap_checks++;
      }));
      const expected=[];model.nodes.forEach(n=>n.arguments.forEach((r,i)=>{if(r.constant===undefined)expected.push({source:r.input!==undefined?['input',r.input]:['node',r.node],target:['node',n.id],port:i,arity:n.arguments.length});}));
      const paths=Array.from(svg.querySelectorAll('path.reference'));
      must(paths.length===expected.length,'Native reference count changed');
      paths.forEach((path,i)=>{
        const e=expected[i],source=records.get(key(e.source)),target=records.get(key(e.target));
        const total=path.getTotalLength(),first=path.getPointAtLength(0),last=path.getPointAtLength(total);
        const near=(x,y)=>Math.abs(x-y)<0.1;
        must(near(first.x,source.x+source.width)&&near(first.y,source.y+source.height/2),'Reference starts at the wrong native record');
        must(near(last.x,target.x)&&near(last.y,target.y+target.height/2+(e.port-(e.arity-1)/2)*17),'Reference ends at the wrong ordered port');
        for(let t=1;t<total;t+=3){const p=path.getPointAtLength(t);boxes.forEach(b=>must(!(p.x>b.x+0.5&&p.x<b.x+b.width-0.5&&p.y>b.y+0.5&&p.y<b.y+b.height-0.5),'A native reference crosses an opaque record rectangle'));}
        counts.native_reference_checks++;
      });
      const ports=Array.from(svg.querySelectorAll('.port')).map(p=>p.textContent);
      must(equal(ports,model.nodes.flatMap(n=>n.arguments.map((r,i)=>String(i+1)))),'Displayed ordered-port labels changed');
    }
    models.forEach((model,index)=>{
      const section=document.querySelector('[data-library-model="'+index+'"]');
      const tables=new Map(model.primitive_tables.map(t=>['primitive:'+t.id,t]));
      model.polynomial_banks.forEach(b=>b.functions.forEach(t=>tables.set(t.id,t)));
      const cards=Array.from(section.querySelectorAll('.map-card>svg'));
      must(cards.length===tables.size,'Compiled maps are not all inspectable');
      cards.forEach(svg=>{
        const sites=Array.from(svg.querySelectorAll('.incidence-site'));
        must(sites.length>0,'Map has no incidence sites');
        const table=tables.get(sites[0].dataset.tableId);
        must(table,'Unknown displayed map key');
        const labels=Array.from(svg.querySelectorAll('text')).map(t=>t.textContent);
        must(labels.length===3+table.rows.length+table.columns.length,'Wrong axis-key count');
        table.columns.forEach((v,j)=>{must(labels[3+j]===spelling(v),'Displayed output key changed');counts.displayed_key_checks++;});
        table.rows.forEach((v,i)=>{must(labels[3+table.columns.length+i]===spelling(v),'Displayed input-tuple key changed');counts.displayed_key_checks++;});
        const xs=[...new Set(sites.map(s=>Number(s.querySelector('rect').getAttribute('x'))))].sort((a,b)=>a-b);
        const ys=[...new Set(sites.map(s=>Number(s.querySelector('rect').getAttribute('y'))))].sort((a,b)=>a-b);
        must(sites.length===table.rows.length*table.columns.length,'Wrong physical map size');
        sites.forEach(site=>{
          const rect=site.querySelector('rect'),i=ys.indexOf(Number(rect.getAttribute('y'))),j=xs.indexOf(Number(rect.getAttribute('x')));
          const dot=site.querySelector('circle[fill="#172d3a"]')?1:0;
          must(dot===table.marks[i][j],'Physical membership dot differs from compiled native map');
          must(Number(site.dataset.row)===i&&Number(site.dataset.column)===j,'Site key differs from its geometric row/column');
          counts.library_binary_sites++;
        });
      });
      set('model',String(index));auditGraph();
    });
    function setQuery(spec) {
      set('selected-input',JSON.stringify(spec.selected));
      set('intention',spec.kind);set('scope-mode',spec.scope_mode);
      el('require-change').checked=!!spec.require_change;
      if(spec.kind==='substitution')el('replacement').value=JSON.stringify(spec.value);
      el('targets').querySelectorAll('input').forEach(box=>box.checked=(spec.targets||[]).includes(JSON.parse(box.value)));
      if(spec.scope_mode==='chosen')el('scope-records').querySelectorAll('input').forEach(box=>box.checked=spec.scope.includes(JSON.parse(box.value)));
      click('find');
    }
    function choiceIndex(choice) {
      const index=app.result.realizations.findIndex(r=>equal([...r.scope].sort(),[...choice.scope].sort())&&r.value===choice.value);
      must(index>=0,'Precommitted later choice is unavailable');return index;
    }
    function prepare(modelId,spec,setupSteps=[]) {
      const index=models.findIndex(m=>m.model_id===modelId);must(index>=0,'Missing query model');
      set('model',String(index));el('error').textContent='';click('reset');
      setupSteps.forEach(step=>{
        setQuery(step.specification);set('realization',String(choiceIndex(step.choice)));click('apply-overview');counts.setup_native_returns++;
      });
      setQuery(spec);
    }
    function readResponse(choice) {
      const before=JSON.parse(el('app').dataset.nativeState);
      click('enter');must(el('app').dataset.phase==='response','Failed to enter response view');
      must(equal(before,JSON.parse(el('app').dataset.nativeState)),'Entering a view changed native data');
      const profile=app.result.profiles.find(p=>equal(p.scope,choice.scope));
      const sites=Array.from(el('response-picture').querySelectorAll('.response-site'));
      sites.forEach(site=>{
        const bit=site.querySelector('.membership')?1:0;
        must(bit===profile.diagram.marks[Number(site.dataset.row)][Number(site.dataset.column)],'Active response dot changed');
        counts.response_sites++;
      });
      const current=Array.from(el('response-picture').querySelectorAll('.current-frame'));
      const selected=Array.from(el('response-picture').querySelectorAll('.choice-ring'));
      must(current.length===1&&selected.length===1,'Response lost current or selected replacement binding');
      const record=app.result.record;
      must(el('commitment').textContent.includes(record.selected),'Response omits selected native record');
      must(choice.scope.every(p=>el('commitment').textContent.includes(p)),'Response omits exact edit scope');
    }
    tests.forEach((test,testIndex)=>{
      prepare(test.model_id,test.specification,test.setup_steps||[]);
      must(equal(normalized(app.result.realizations),normalized(test.expected.realizations)),'DOM query differs from independently evaluated native result');
      must(equal(sort(app.result.minimal_successful_scopes),sort(test.expected.minimal_successful_scopes)),'DOM minimal scopes differ');
      counts.ui_queries++;
      if(!app.result.realizations.length){must(el('enter').disabled,'Empty fiber entered as a selected result');return;}
      must(el('enter').disabled,'Ambiguous native commitment was selected implicitly');
      const selectedIndex=test.preferred_choice?choiceIndex(test.preferred_choice):0;
      const choice=app.result.realizations[selectedIndex];set('realization',String(selectedIndex));
      if(testIndex%3===0){click('apply-overview');counts.ui_overview_returns++;}
      else{
        readResponse(choice);click('back');must(el('app').dataset.phase==='overview','Return without editing did not restore overview');
        readResponse(choice);click('commit');
      }
      must(equal(JSON.parse(el('app').dataset.nativeState),choice.assignment),'DOM native return changed different records');
      must(JSON.parse(el('app').dataset.nativeOutput)===choice.whole,'DOM whole output differs from native expected return');
      must(Number(el('version').textContent)===(test.starting_version||0)+1,'DOM assignment version did not advance');
      counts.ui_native_returns++;
    });
    const word=models.find(m=>m.name==='Four distinct word-position records');
    const wordModel=word||models.find(m=>m.inputs.some(p=>p.id==='position0')&&m.use.scope_permission==='uniform_equal_inputs');
    if(wordModel){
      prepare(wordModel.model_id,{selected:'position0',kind:'substitution',scope_mode:'chosen',scope:['position0','position2'],value:'B',require_change:true});
      set('realization','0');click('enter');click('commit');must(JSON.parse(el('app').dataset.nativeOutput)==='BBBB','Block control did not produce BBBB');
      click('resume-scope');set('intention','substitution');el('replacement').value=JSON.stringify('A');click('find');
      must(app.result.realizations.length===1&&app.result.realizations[0].whole==='ABAB','Resuming old role silently regrouped BBBB');
      set('realization','0');click('enter');click('commit');must(JSON.parse(el('app').dataset.nativeOutput)==='ABAB','Old-role native return failed');
      counts.continuation_checks++;
    }
    const mask=models.find(m=>m.name==='Constant whole masks distinct native updates');
    const law=models.find(m=>m.name==='Changed law retains the command but changes the effect');
    if(mask&&law){
      prepare(mask.model_id,{selected:'x',kind:'substitution',scope_mode:'one',value:'1',require_change:true});
      set('realization','0');click('enter');click('commit');
      set('model',String(models.indexOf(law)));click('rebase-command');
      must(app.result.realizations.length===1&&app.result.realizations[0].whole==='1','Law change lost command continuation');
      must(el('intention').value==='substitution'&&JSON.parse(el('replacement').value)==='1','Rebase form differs from retained command');
      click('rebase-effect');must(app.result.realizations.length===0,'Law change silently changed the desired effect');
      must(el('intention').value==='achievement','Rebase form conceals effect intention');counts.continuation_checks+=2;
    }
    return JSON.stringify({status:'passed',...counts,basis:'Actual SVG dots, geometric row/column positions, printed keys, DOM controls, selected scope, and native patch readback. Browser events are scripted; no human usability claim.'});
  } catch(error){return JSON.stringify({status:'failed',message:String(error),stack:error.stack});}
})()
"""


def browser_tests():
    cases = json.loads((ROOT / "reader-cases.json").read_text())
    wanted = []
    for group in cases["models"]:
        seen = set()
        for test in group["cases"]:
            spec = test["specification"]
            if test["state_index"] or not spec["require_change"]:
                continue
            category = (spec["kind"], spec["scope_mode"], bool(test["expected"]["realizations"]))
            if category in seen or len(seen) >= 7:
                continue
            seen.add(category)
            wanted.append({"model_id": group["model_id"], **test})
    late = ROOT / "late-reader-cases.json"
    if late.is_file():
        for group in json.loads(late.read_text())["models"]:
            for test in group["cases"]:
                wanted.append({"model_id": group["model_id"], **test})
    return wanted


def embedded_run():
    import qt
    import slicer
    html = ROOT / "Q128-04-workbench.html"
    script = SCRIPT.replace("__TESTS__", json.dumps(browser_tests(), ensure_ascii=True, separators=(",", ":")))
    web = slicer.qSlicerWebWidget()
    web.size = qt.QSize(1440, 1200)
    done = {"finished": False}

    def finish(result):
        if done["finished"]:
            return
        done["finished"] = True
        result["html_sha256"] = hashlib.sha256(html.read_bytes()).hexdigest()
        (ROOT / "browser-verification.json").write_text(json.dumps(result, indent=2) + "\n")
        print("UI_CHECK " + json.dumps(result), flush=True)
        slicer.app.exit(0 if result.get("status") == "passed" else 1)

    def evaluated(source, value):
        if source == script:
            try:
                result = json.loads(value)
            except Exception as error:
                result = {"status": "failed", "message": str(error), "result": str(value)}
            qt.QTimer.singleShot(300, lambda: finish(result))

    def loaded(ok):
        if ok:
            web.evalJS(script)
        else:
            finish({"status": "failed", "message": "Local workbench did not load"})

    web.connect("evalResult(QString,QString)", evaluated)
    web.connect("loadFinished(bool)", loaded)
    qt.QTimer.singleShot(45000, lambda: finish({"status": "failed", "message": "Browser verification timed out"}))
    web.setUrl(html.as_uri())
    globals()["_q128_workbench_browser"] = (web, done, finish, evaluated, loaded)


def launch():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slicer", default="/opt/slicer/5.12.4/Slicer")
    parser.add_argument("--qt-platform-plugins", default="/usr/lib/x86_64-linux-gnu/qt5/plugins")
    args = parser.parse_args()
    if not Path(args.slicer).is_file():
        parser.error("An installed QtWebEngine host is required; supply its Slicer path")
    env = dict(os.environ)
    env.update({"QT_QPA_PLATFORM": "offscreen", "QT_QPA_PLATFORM_PLUGIN_PATH": args.qt_platform_plugins,
                "QTWEBENGINE_DISABLE_SANDBOX": "1",
                "QTWEBENGINE_CHROMIUM_FLAGS": "--no-sandbox --disable-gpu --disable-software-rasterizer --disable-dev-shm-usage"})
    result = subprocess.run([args.slicer, "--no-splash", "--no-main-window", "--disable-modules",
                             "--python-script", str(Path(__file__).resolve())], env=env, timeout=55, check=False)
    return result.returncode


if "slicer" in sys.modules and hasattr(sys.modules["slicer"], "app"):
    embedded_run()
elif __name__ == "__main__":
    raise SystemExit(launch())
