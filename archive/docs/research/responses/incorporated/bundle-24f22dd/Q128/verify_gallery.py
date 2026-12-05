#!/usr/bin/env python3
"""Verify the actual gallery DOM with the installed Slicer QtWebEngine.

No packages are installed. Run `python verify_gallery.py`. An alternate
installed Slicer or Qt platform-plugin path may be supplied explicitly.
The browser opens only the local generated HTML file.
"""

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
    const expected = __EXPECTED__;
    const app = document.querySelector('#reader');
    const models = JSON.parse(document.querySelector('#display-data').textContent);
    const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
    const key = row => JSON.stringify(row);
    const must = (ok, message) => { if (!ok) throw Error(message); };
    const set = (select, value) => { select.value = value; select.dispatchEvent(new Event('change', {bubbles:true})); };
    const pin = name => app.querySelector('[aria-label="Pin '+name+'"]');
    const choice = app.querySelector('[data-choice]');
    const selected = () => JSON.parse(app.dataset.selectedAssignment || 'null');
    const compatible = () => Number(app.dataset.compatibleCount);
    const checks = {pin_contexts:0, complete_selections:0, route_edges:0, button_actions:0, mark_clicks:0};
    models.forEach((model,index) => {
      set(app.querySelector('[data-mode]'),String(index));
      expected[index].forEach(context => {
        model.variables.forEach(variable => set(pin(variable.name), Object.prototype.hasOwnProperty.call(context.pins,variable.name) ? String(context.pins[variable.name]) : ''));
        const rows = context.completions.map(row => row.map(String));
        const readRows = Array.from(choice.options).filter(option => option.value).map(option => option.value).sort();
        must(equal(readRows,rows.map(key).sort()),'DOM options differ from original native enumeration');
        must(compatible()===rows.length,'Wrong DOM compatible count');
        checks.pin_contexts++;
        rows.forEach(row => {
          set(choice,key(row));
          must(equal(selected(),row),'DOM selection changed native values');
          const board = app.querySelector('[data-reader-board="'+index+'"]');
          const visible = Array.from(board.querySelectorAll('.selection-marker')).filter(marker => marker.style.display !== 'none').map(marker => JSON.parse(marker.parentElement.dataset.tuple));
          if(model.kind==='witness') {
            must(visible.length===model.variables.length,'Wrong witness marker count');
            must(new Set(visible.map(tuple=>tuple[0])).size===1,'Witness selection split across different rows');
            model.variables.forEach((variable,i)=>must(visible.some(tuple=>tuple[1]===variable.name&&tuple[2]===row[i]),'Wrong visible witness value'));
          } else {
            const wanted=model.charts.map(chart=>chart.scope.map(name=>row[model.variables.findIndex(v=>v.name===name)]));
            must(equal(visible,wanted),'Native-chart markers lost the same assignment');
            const routes = Array.from(app.querySelectorAll('[data-route-model="'+index+'"]')).filter(node=>!node.hidden);
            must(routes.length===1,'A step endpoint has no unique visible route');
            const record=model.routeEvidence.paths.find(p=>equal(p.target,row));
            const stageValues={};
            Array.from(routes[0].querySelectorAll('g.incidence-site[data-mark="1"]')).forEach(site=>{
              const [stage,name,value]=JSON.parse(site.dataset.tuple);
              if(!stageValues[stage])stageValues[stage]={};stageValues[stage][name]=value;
            });
            const decoded=Object.keys(stageValues).sort((a,b)=>Number(a)-Number(b)).map(stage=>model.variables.map(v=>stageValues[stage][v.name]));
            must(equal(decoded,record.rows),'Route rows do not decode to the supplied path');
            decoded.forEach(values=>{const nums=values.map(Number);const maximum=Math.max.apply(null,nums);must(nums.filter(x=>x===maximum).length>=2,'Visible route violates original ultrametric axiom');});
            record.stepIndices.forEach((edgeIndex,j)=>{
              const edge=model.routeEvidence.edges[edgeIndex];
              must(equal(edge.from,decoded[j])&&equal(edge.to,decoded[j+1]),'Visible route edge lacks supplied source evidence');
              must(decoded[j].filter((value,i)=>value!==decoded[j+1][i]).length===1,'Visible route changes more than one native distance');
              checks.route_edges++;
            });
          }
          checks.complete_selections++;
        });
      });
      app.querySelector('[data-clear]').click();checks.button_actions++;
      must(compatible()===(index===0?12:7),'Clear pins did not restore complete alternative relation');
      must(equal(selected(),['3','3','3']),'Removing pins lost a still-compatible selection');
    });
    set(choice,key(['3','1','3']));
    set(pin('d_AC'),'1');
    must(compatible()===1 && equal(selected(),['3','1','3']),'Compatible pin failed to retain 313');
    const marked=Array.from(app.querySelectorAll('[data-reader-board="1"] g.incidence-site')).find(site=>site.dataset.tableId==='c003'&&site.dataset.tuple==='["3","3"]');
    marked.dispatchEvent(new MouseEvent('click',{bubbles:true}));checks.mark_clicks++;
    must(compatible()===3 && selected()===null,'Chart click failed to set simultaneous pins');
    app.querySelector('[data-focus]').click();checks.button_actions++;
    must(equal(selected(),['2','3','3'])&&compatible()===7,'Return-to-focus control failed');
    set(app.querySelector('[data-mode]'),'0');
    const witness=Array.from(app.querySelectorAll('[data-reader-board="0"] g.incidence-site')).find(site=>site.dataset.tuple==='["w001","d_AB","1"]');
    witness.dispatchEvent(new MouseEvent('click',{bubbles:true}));checks.mark_clicks++;
    must(equal(selected(),['1','2','2']),'Witness-row click did not select the decoded full tuple');
    set(app.querySelector('[data-mode]'),'1');
    must(selected()===null,'Changing use silently retained an unreachable endpoint');
    set(choice,key(['3','1','3']));
    app.scrollIntoView();
    return JSON.stringify({status:'passed',engine:navigator.userAgent,checks,
      endpoint_semantics:'Actual DOM controls and markers checked against independent native distance-function enumeration.',
      route_semantics:'Visible argument rows decoded from their incidences; every edge checked against supplied source edges and original ultrametric axioms.',
      scope:'Programmatically dispatched browser events; no human usability measurement.'});
  } catch(error) {return JSON.stringify({status:'failed',message:String(error),stack:error.stack});}
})()
"""


def embedded_run():
    import qt
    import slicer
    html = ROOT / "Q128-03-figures.html"
    native = json.loads((ROOT / "fresh" / "native-verification.json").read_text())
    expected = [native["sources"][name]["all_64_pin_contexts"] for name in
                ("ultrametric-replacement.json", "ultrametric-steps.json")]
    script = SCRIPT.replace("__EXPECTED__", json.dumps(expected, separators=(",", ":")))
    web = slicer.qSlicerWebWidget()
    web.size = qt.QSize(1280, 1100)
    done = {"finished": False}

    def finish(result):
        if done["finished"]:
            return
        done["finished"] = True
        result["html_sha256"] = hashlib.sha256(html.read_bytes()).hexdigest()
        output = ROOT / "browser-ui-verification.json"
        figure_count = len(json.loads((ROOT / "figure-data.json").read_text())["figures"])
        result["visual_inspection"] = str(figure_count) + " PNG figures exported by Inkscape and inspected separately; this check verifies the actual offscreen browser DOM."
        output.write_text(json.dumps(result, indent=2) + "\n")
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
            finish({"status": "failed", "message": "Local HTML did not load"})

    web.connect("evalResult(QString,QString)", evaluated)
    web.connect("loadFinished(bool)", loaded)
    qt.QTimer.singleShot(25000, lambda: finish({"status": "failed", "message": "Browser verification timed out"}))
    web.setUrl(html.as_uri())
    globals()["_q128_gallery_browser"] = (web, done, finish, evaluated, loaded)


def launch():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slicer", default="/opt/slicer/5.12.4/Slicer")
    parser.add_argument("--qt-platform-plugins", default="/usr/lib/x86_64-linux-gnu/qt5/plugins")
    args = parser.parse_args()
    if not Path(args.slicer).is_file():
        parser.error("Slicer is not installed at the supplied path")
    env = dict(os.environ)
    env.update({"QT_QPA_PLATFORM": "offscreen", "QT_QPA_PLATFORM_PLUGIN_PATH": args.qt_platform_plugins,
                "QTWEBENGINE_DISABLE_SANDBOX": "1",
                "QTWEBENGINE_CHROMIUM_FLAGS": "--no-sandbox --disable-gpu --disable-software-rasterizer --disable-dev-shm-usage"})
    result = subprocess.run([args.slicer, "--no-splash", "--no-main-window", "--disable-modules",
                             "--python-script", str(Path(__file__).resolve())], env=env, timeout=40, check=False)
    return result.returncode


if "slicer" in sys.modules and hasattr(sys.modules["slicer"], "app"):
    embedded_run()
elif __name__ == "__main__":
    raise SystemExit(launch())
