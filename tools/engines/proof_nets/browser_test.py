#!/usr/bin/env python3
"""Exercise the actual offline HTML controls in headless Chromium (no libraries)."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


class ResultParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collect = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "pre" and dict(attrs).get("id") == "q65-browser-results":
            self.collect = True

    def handle_endtag(self, tag):
        if tag == "pre":
            self.collect = False

    def handle_data(self, data):
        if self.collect:
            self.parts.append(data)


HARNESS = r"""
<script>
(function(){
  const output = document.createElement('pre'); output.id='q65-browser-results'; document.body.append(output);
  const requests=__REQUESTS__, expected=__EXPECTED__;
  const data=JSON.parse(document.getElementById('q65-data').textContent);
  const get=id=>document.getElementById(id), records=new Map(data.records.map(r=>[r.name,r]));
  const ensure=(p,m)=>{if(!p)throw new Error(m);};
  let states=0, steps=0, edges=0, switches=0;
  try {
    ensure(window.Q65InspectorState,'initial render failed');
    for(let i=0;i<requests.length;i++) {
      const request=requests[i], record=records.get(request.record);
      document.querySelector('[data-world="'+record.kind+'"]').click();
      get('example').value=record.name;get('example').dispatchEvent(new Event('change'));
      if(record.kind==='rewrite' && request.controls.peak!==undefined) {
        get('peak').value=String(request.controls.peak);get('peak').dispatchEvent(new Event('change'));
      }
      for(let k=0;k<(request.controls.step||0);k++){ensure(!get('next').disabled,'next disabled early');get('next').click();steps++;}
      for(const [id,side] of Object.entries(request.controls.switching||{})) {
        if(window.Q65InspectorState.view.switching[id]!==side){
          const button=[...get('switches').querySelectorAll('button')].find(b=>b.getAttribute('aria-label').startsWith('Switch par '+id+';'));
          ensure(button,'missing par control '+id);button.click();switches++;
        }
      }
      const state=window.Q65InspectorState;
      ensure(Q65.same(state.view,expected[i]),'DOM/Python state mismatch '+JSON.stringify(request));
      if(record.kind==='mll') {
        const drawn=[...get('first').querySelectorAll('[data-edge-id][data-active="true"]')].map(e=>
          ({id:e.getAttribute('data-edge-id'),u:e.getAttribute('data-source'),v:e.getAttribute('data-target')}));
        drawn.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
        ensure(Q65.same(drawn,state.view.edges),'SVG active edges disagree with checker '+record.name);
        edges+=drawn.length;
      }
      if(record.kind==='sharing') {
        const expectedEdges=[];
        for(const [id,n]of Object.entries(state.view.nodes)) {
          n.ports.forEach((target,port)=>expectedEdges.push({id:id+':'+port,u:id,v:target}));
          if(n.op==='var')expectedEdges.push({id:id+':binder',u:id,v:n.binder});
        }
        const drawn=[...get('first').querySelectorAll('[data-edge-id]')].map(e=>
          ({id:e.getAttribute('data-edge-id'),u:e.getAttribute('data-source'),v:e.getAttribute('data-target')}));
        const sort=arr=>arr.sort((a,b)=>a.id<b.id?-1:a.id>b.id?1:0);
        ensure(Q65.same(sort(drawn),sort(expectedEdges)),'SVG sharing ports disagree '+record.name);edges+=drawn.length;
      }
      if(record.kind==='rewrite') {
        const drawn=[...get('first').querySelectorAll('[data-rewrite-step]')].map(e=>JSON.parse(e.getAttribute('data-rewrite-step')));
        if(state.view.count) {
          const pk=record.certificate.peaks[state.view.peak], wanted=[];
          for(const arm of ['left','right']) wanted.push(pk[arm],...pk[arm+'_steps'].slice(0,state.view.step));
          ensure(Q65.same(drawn,wanted),'drawn diamond skips or invents a rule step '+record.name);
        } else ensure(drawn.length===0,'fake rule edge in empty catalogue');
        for(const s of drawn)ensure(Q65.same(Q65.ruleStep(record.input,s),s.after),'invalid drawn rule step');
        edges+=drawn.length;
      }
      ensure(document.documentElement.scrollWidth<=innerWidth+2,'horizontal document overflow');
      states++;
    }
    output.textContent=JSON.stringify({ok:true,states,button_steps:steps,switch_toggles:switches,drawn_edges:edges,width:innerWidth});
  } catch(e) {output.textContent=JSON.stringify({ok:false,error:String(e.stack||e),states});}
})();
</script>
"""


def run_browser(html_path, width=1280, screenshot=None):
    html_path = Path(html_path).resolve()
    html = html_path.read_text(encoding="utf-8")
    marker = '<script id="q65-data" type="application/json">\n'
    if marker not in html:
        raise ValueError("missing embedded evidence")
    text = html.split(marker, 1)[1].split("\n</script>", 1)[0]
    evidence = json.loads(text)
    with tempfile.TemporaryDirectory(prefix="q65-browser-") as temporary:
        temporary = Path(temporary)
        input_file, requests_file = temporary / "evidence.json", temporary / "requests.json"
        input_file.write_text(json.dumps(evidence), encoding="utf-8")
        code = "const V=require('./viewer.js'),fs=require('node:fs');process.stdout.write(JSON.stringify(V.requests(JSON.parse(fs.readFileSync(process.argv[1],'utf8')))));"
        actions = subprocess.run(["node", "-e", code, str(input_file)], cwd=ROOT,
                                 capture_output=True, text=True, check=True)
        requests_file.write_text(actions.stdout, encoding="utf-8")
        checked = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), str(input_file),
                                  "--views", str(requests_file)], capture_output=True, text=True, check=True)
        injection = HARNESS.replace("__REQUESTS__", actions.stdout.replace("<", "\\u003c")).replace(
            "__EXPECTED__", checked.stdout.replace("<", "\\u003c"))
        before, separator, after = html.rpartition("</body>")
        if not separator:
            raise ValueError("missing body closing tag")
        test_page = temporary / "test.html"
        test_page.write_text(before + injection + separator + after, encoding="utf-8")
        command = ["chromium", "--headless", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
                   "--no-first-run", "--disable-background-networking", "--disable-extensions",
                   "--user-data-dir=" + str(temporary / "profile"), "--window-size=" + str(width) + ",1100",
                   "--virtual-time-budget=8000", "--dump-dom"]
        result = subprocess.run(command + [test_page.as_uri()], capture_output=True, text=True, timeout=60)
        if result.returncode:
            raise RuntimeError("Chromium failed: " + result.stderr[-2000:])
        parsed = ResultParser()
        parsed.feed(result.stdout)
        if not parsed.parts:
            raise RuntimeError("browser produced no verification result")
        report = json.loads("".join(parsed.parts))
        if not report.get("ok"):
            raise RuntimeError(json.dumps(report))
        if screenshot:
            shot_command = command[:-1] + ["--screenshot=" + str(Path(screenshot).resolve()), html_path.as_uri()]
            subprocess.run(shot_command, capture_output=True, text=True, timeout=30, check=True)
        return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--screenshot")
    args = parser.parse_args()
    print(json.dumps(run_browser(args.html, args.width, args.screenshot)))


if __name__ == "__main__":
    main()
