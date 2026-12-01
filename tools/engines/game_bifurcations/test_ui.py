#!/usr/bin/env python3
"""Optional real-browser replay using Chromium and Python's standard library.

No server, network access, browser automation package, or application dependency
is needed. The obligatory exact agreement suite is `node test_explorer.js`.
"""
import argparse
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


BROWSER_TEST = r"""
(function(){
  var result={checks:[],failures:[]};
  function check(condition,message){if(!condition)throw new Error(message);result.checks.push(message);}
  function select(id){var element=document.getElementById('control-select');element.value=id;element.dispatchEvent(new Event('change',{bubbles:true}));check(!document.getElementById('app-error').textContent,'control '+id+' loads without an error');}
  try{
    check(!!globalThis.Q66_APP,'offline browser booted the actual application');
    var data=JSON.parse(document.getElementById('q66-data').textContent);
    for(var entry of data.controls){
      select(entry.spec.id);
      var state=Q66_APP.getState();
      check(state.game.A.length>0,'game '+entry.spec.id+' has a live normal form');
      for(var pane of ['matrix-pane','tree-pane','envelope-pane','nash-pane','ce-pane','selection-pane']){
        var element=document.getElementById(pane);check(element.textContent.trim().length>0,pane+' renders for '+entry.spec.id);
        check(!/(?:NaN|Infinity)/.test(element.innerHTML),pane+' has finite drawn coordinates for '+entry.spec.id);
      }
      check(document.querySelectorAll('#tree-pane svg').length===1,'tree SVG exists for '+entry.spec.id);
      check(document.querySelectorAll('#envelope-pane svg').length>=1,'best-response SVG exists for '+entry.spec.id);
      if(entry.spec.kind==='family'){
        var slider=document.getElementById('payoff-slider');
        var lo=Q66.rat(entry.spec.segments[0].lo),hi=Q66.rat(entry.spec.segments[entry.spec.segments.length-1].hi);
        slider.value=String((Number(lo.n)/Number(lo.d)+Number(hi.n)/Number(hi.d))/2);
        var actualDecimal=slider.value;slider.dispatchEvent(new Event('input',{bubbles:true}));
        check(Q66_APP.getState().parameter===Q66.str(actualDecimal),'native slider value is parsed exactly for '+entry.spec.id);
        var rationalButtons=[...document.querySelectorAll('#boundary-buttons button[data-parameter]')];
        if(rationalButtons.length){var button=rationalButtons[rationalButtons.length-1];var exact=button.dataset.parameter;button.click();check(Q66_APP.getState().parameter===Q66.str(exact),'native exact-boundary button works for '+entry.spec.id);}
        var algebraicButton=document.querySelector('#boundary-buttons button[data-algebraic]');
        if(algebraicButton){var t=Q66_APP.getState().parameter;algebraicButton.click();check(Q66_APP.getState().parameter===t&&!!Q66_APP.getState().algebraicPoint,'algebraic proof view preserves rational live state');check(document.querySelector('#threshold-note .algebraic-record')!==null,'algebraic boundary has a separate visible exact certificate');}
      }
      var ce=document.querySelector('#ce-pane select[data-ce-select]');ce.value='0';ce.dispatchEvent(new Event('change',{bubbles:true}));
      check(Q66_APP.getState().selection.kind==='ce'&&Q66_APP.getState().inspection.isCE,'native CE selector chooses a full certified vector for '+entry.spec.id);
      var cell=document.querySelector('#matrix-pane button[data-cell] strong');cell.click();
      check(Q66_APP.getState().selection.kind==='matrix','a nested matrix label click selects its actual cell for '+entry.spec.id);
      var ns=document.querySelector('#nash-pane select[data-nash-cell]');ns.value=String(Q66_APP.getState().solution.nash.cells.length-1);ns.dispatchEvent(new Event('change',{bubbles:true}));
      check(Q66_APP.getState().selection.kind==='nash','native Nash selector restores an exact equilibrium for '+entry.spec.id);
      var arrow=document.querySelector('#ce-pane [data-ce-index]');arrow.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
      check(Q66_APP.getState().selection.kind==='ce','CE plot vertex is keyboard selectable for '+entry.spec.id);
      check(!document.getElementById('app-error').textContent,'linked interaction sequence finishes without an error for '+entry.spec.id);
    }
    var show=__SHOW__;
    var chosen=show?data.controls.find(e=>e.spec.id===show):data.controls.find(e=>e.certificate&&Q66.rat(e.certificate.welfare.gap).cmp(0)>0);
    if(chosen){select(chosen.spec.id);var witness=document.querySelector('#ce-pane [data-welfare]');if(witness)witness.click();}
    check(document.documentElement.scrollWidth<=window.innerWidth,'the overall page fits the browser viewport');
  }catch(error){result.failures.push(error.stack||error.message);}
  var report=document.createElement('pre');report.id='q66-browser-test-results';report.hidden=true;report.textContent=JSON.stringify(result);document.body.appendChild(report);
})();
"""


def run(root, browser, screenshot=None, show=None, width=1440, height=2200):
    source = (root / "explorer.html").read_text(encoding="utf-8")
    script = BROWSER_TEST.replace("__SHOW__", json.dumps(show))
    document = source.replace("</body>", f"<script>{script}</script></body>")
    with tempfile.TemporaryDirectory(prefix="q66-ui-") as temporary:
        directory = Path(temporary)
        target = directory / "replay.html"
        target.write_text(document, encoding="utf-8")
        command = [browser, "--headless", "--no-sandbox", "--disable-dev-shm-usage",
                   "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                   "--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND",
                   f"--user-data-dir={directory / 'profile'}", f"--window-size={width},{height}",
                   "--virtual-time-budget=1000", "--dump-dom"]
        if screenshot:
            screenshot.parent.mkdir(parents=True, exist_ok=True)
            command.append(f"--screenshot={screenshot.resolve()}")
        command.append(target.as_uri())
        completed = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
        if completed.returncode:
            raise RuntimeError(f"Chromium exited {completed.returncode}: {completed.stderr[-4000:]}")
        match = re.search(r'<pre id="q66-browser-test-results"[^>]*>(.*?)</pre>', completed.stdout, re.S)
        if not match:
            raise RuntimeError("Chromium did not emit a browser test result")
        result = json.loads(html.unescape(match.group(1)))
        result["check_count"] = len(result["checks"])
        if screenshot:
            result["screenshot"] = str(screenshot.resolve())
        return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--browser", default=shutil.which("chromium") or shutil.which("google-chrome"))
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--show", help="control identifier to leave visible in the optional screenshot")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--height", type=int, default=2200)
    parser.add_argument("--require-browser", action="store_true", help="fail instead of skipping if no usable Chromium executable is installed")
    args = parser.parse_args(argv)
    available = False
    if args.browser:
        try:
            available = subprocess.run([args.browser, "--version"], capture_output=True, timeout=10, check=False).returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            available = False
    if not available:
        reason = "No usable Chromium executable is installed. The mandatory Node exact-agreement suite is independent of this optional browser replay."
        print(json.dumps({"status": "skipped", "reason": reason, "check_count": 0}))
        if args.require_browser:
            raise SystemExit(2)
        return
    try:
        result = run(args.root.resolve(), args.browser, args.screenshot, args.show, args.width, args.height)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"browser replay failed: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
