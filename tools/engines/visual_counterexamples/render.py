#!/usr/bin/env python3
"""Render one or more checked Q74 results into a deterministic offline explorer.

Usage: python3 render.py OUTPUT.html RESULT.json [RESULT.json ...]
The independent checker validates every result before any output is replaced.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key!r}")
        value[key] = item
    return value


def reject_float(value):
    raise ValueError(f"JSON floating-point values are forbidden: {value}")


def load_result(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        result = json.load(stream, object_pairs_hook=unique_object,
                           parse_float=reject_float, parse_constant=reject_float)
    if not isinstance(result, dict) or result.get("schema") != "q74-result-v1":
        raise ValueError(f"{path.name}: expected q74-result-v1")
    checker = Path(__file__).resolve().with_name("checker.py")
    with tempfile.TemporaryDirectory(prefix="q74-render-check-") as directory:
        claim_path = Path(directory) / "claim.json"
        claim_path.write_text(json.dumps(result.get("claim"), ensure_ascii=True), encoding="utf-8")
        checked = subprocess.run([sys.executable, "-I", str(checker), str(path.resolve()),
                                  "--claim", str(claim_path)],
                                 text=True, encoding="utf-8", capture_output=True, check=False)
    if checked.returncode:
        detail = (checked.stderr or checked.stdout).strip()
        raise ValueError(f"{path.name}: independent checker rejected the result: {detail}")
    try:
        report = json.loads(checked.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path.name}: checker returned invalid JSON") from exc
    if report.get("ok") is not True:
        raise ValueError(f"{path.name}: checker did not affirm verification")
    return result


STYLE = r"""
:root{color-scheme:light dark;--paper:#f6f8fb;--panel:#fff;--ink:#1c2f49;--muted:#617188;--line:#dce3eb;--teal:#007f70;--orange:#b74c17;--soft:#edf2f7;--boundary:#755a17}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}button,input,select{font:inherit}button,select,input{color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:6px}button{padding:8px 13px;cursor:pointer;font-size:13px;font-weight:650}button:hover{border-color:var(--teal)}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #42bfb1;outline-offset:3px}button:disabled,input:disabled,select:disabled{opacity:.45;cursor:default}select{padding:9px 32px 9px 11px;max-width:100%}input[type=text]{padding:8px 10px;width:145px;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}input[type=range]{width:100%;accent-color:var(--teal);margin:15px 0 10px;cursor:pointer}code,.math{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}code{overflow-wrap:anywhere}.masthead{border-bottom:1px solid var(--line);background:var(--panel)}.masthead-inner{max-width:1320px;margin:auto;padding:22px 34px;display:flex;justify-content:space-between;align-items:center;gap:20px}.brand{display:flex;align-items:center;gap:14px}.badge{background:var(--ink);color:var(--panel);padding:7px 10px;font-size:15px;font-weight:750;letter-spacing:.06em;border-radius:4px}.masthead strong{display:block;font-size:16px;letter-spacing:-.015em}.masthead small{color:var(--muted);font-size:12px}.offline{font-size:11px;color:var(--muted);font-weight:650;text-transform:uppercase;letter-spacing:.12em}.offline:before{content:"";display:inline-block;width:7px;height:7px;border-radius:100%;background:var(--teal);margin-right:8px}.wrap{max-width:1320px;margin:auto;padding:28px 34px 40px}.selectors{display:flex;gap:22px;align-items:end;flex-wrap:wrap;margin-bottom:26px}.field{display:flex;flex-direction:column;gap:5px;min-width:240px}.field label,.eyebrow{font-size:10px;font-weight:750;letter-spacing:.13em;text-transform:uppercase;color:var(--muted)}.field:last-child{flex:1}.field select{width:100%}.heading{display:flex;justify-content:space-between;align-items:start;gap:30px}.heading h1{font-size:27px;font-weight:700;line-height:1.25;letter-spacing:-.03em;margin:0 0 9px;overflow-wrap:anywhere}.summary{margin:0;color:var(--muted);max-width:830px}.status{white-space:nowrap;font-size:10px;letter-spacing:.08em;font-weight:800;padding:7px 10px;border-radius:5px;border:1px solid currentColor;margin-top:5px}.status[data-state=true]{color:var(--teal);background:color-mix(in srgb,var(--teal) 6%,var(--panel))}.status[data-state=false]{color:var(--orange);background:color-mix(in srgb,var(--orange) 6%,var(--panel))}.status[data-state=boundary]{color:var(--boundary)}.quality{font-size:12px;color:var(--muted);margin:12px 0 20px}.main-grid{display:grid;grid-template-columns:minmax(0,1fr) 270px;border:1px solid var(--line);border-radius:10px;background:var(--panel);overflow:hidden}.figure{min-width:0;padding:10px 4px 0}svg{display:block;width:100%;height:auto;font-family:ui-sans-serif,system-ui,sans-serif}svg .plot-bg{fill:var(--panel)}svg .grid{stroke:var(--line);stroke-width:.7}svg .axis{stroke:var(--muted);stroke-width:1}svg .tick{fill:var(--muted);font-size:11px}svg .axis-label{fill:var(--ink);font-size:14px;font-style:italic}svg .panel-kicker{fill:var(--muted);font-size:10px;letter-spacing:1.4px;font-weight:750}svg .panel-heading{fill:var(--ink);font-size:14px;font-weight:650}svg .panel-body{fill:var(--ink);font-size:14px}svg .panel-small{fill:var(--muted);font-size:11px}svg .legend{fill:var(--muted);font-size:11px}svg .small-label{fill:var(--muted);font-size:10px}svg .point-label{fill:var(--ink);font-size:12px;font-weight:750;paint-order:stroke;stroke:var(--panel);stroke-width:3px}svg .big-number{fill:var(--orange);font-size:25px;font-weight:750}svg .separator{stroke:var(--line)}svg .empty-heading{fill:var(--ink);font-size:20px;font-weight:650}.controls{border-left:1px solid var(--line);padding:26px 22px;background:color-mix(in srgb,var(--soft) 35%,var(--panel))}.controls h2{font-size:14px;font-weight:700;line-height:1.4;margin:5px 0 18px}.controls .time{font:700 20px/1.3 ui-monospace,SFMono-Regular,Consolas,monospace;margin:15px 0 5px;overflow-wrap:anywhere}.range-ends{display:flex;justify-content:space-between;color:var(--muted);font-size:10px;letter-spacing:.06em;text-transform:uppercase}.button-row{display:flex;gap:7px;flex-wrap:wrap;margin:13px 0}.button-row button{flex:1;white-space:nowrap}.exact{display:flex;gap:6px;align-items:center;margin-top:12px}.exact input{min-width:0;flex:1}.exact button{padding:8px 10px}.path-description{font-size:11px;color:var(--muted);line-height:1.5;margin:10px 0 20px}.threshold{border-top:1px solid var(--line);padding-top:18px;margin-top:20px}.threshold p{font:600 12px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace;margin:8px 0;overflow-wrap:anywhere}.threshold .button-row button{font-size:11px;padding:7px 8px}.readout{border-top:1px solid var(--line);padding-top:15px;margin-top:15px;display:grid;gap:3px}.readout span{font-size:10px;color:var(--muted);margin-top:8px}.readout strong{font:600 14px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;overflow-wrap:anywhere}.error{color:var(--orange);font-size:12px;margin:12px 0;min-height:0}.error:empty{display:none}.evidence{display:grid;grid-template-columns:1fr 1.15fr 1.15fr;gap:25px;margin:28px 0 0}.evidence-cell{min-width:0}.evidence h3{font-size:13px;font-weight:750;margin:0 0 11px}.evidence p{font-size:12px;color:var(--muted);line-height:1.7;margin:8px 0}.evidence .math{color:var(--ink);font-size:12px;overflow-wrap:anywhere}.evidence dl{display:grid;grid-template-columns:1fr auto;gap:5px;margin:0 0 12px;font-size:12px}.evidence dt{color:var(--muted)}.evidence dd{margin:0;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.evidence table{border-collapse:collapse;width:100%;font-size:11px}.evidence th{text-align:left;font-size:10px;color:var(--muted);font-weight:600}.evidence td,.evidence th{padding:5px;border-bottom:1px solid var(--line);overflow-wrap:anywhere}.evidence td{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.audit-line{grid-column:1/-1;border-top:1px solid var(--line);padding-top:15px;font-size:10px;color:var(--muted);overflow-wrap:anywhere}.evidence pre{white-space:pre-wrap;font-size:12px}.footer{margin-top:20px;color:var(--muted);font-size:10px;display:flex;justify-content:space-between;gap:18px}.footer strong{font-weight:650}.noscript{margin:30px;padding:20px;border:1px solid var(--orange)}
@media(prefers-color-scheme:dark){:root{--paper:#101b2b;--panel:#14243a;--ink:#e0e8f3;--muted:#a1b0c4;--line:#32445b;--teal:#64d4c3;--orange:#ffa572;--soft:#1c3049;--boundary:#e4c273}.badge{background:#b5d9dc;color:#152c40}svg .grid{stroke:#35465b}svg .axis{stroke:#75879c}}
@media(max-width:960px){.main-grid{grid-template-columns:1fr}.controls{border-left:0;border-top:1px solid var(--line);display:grid;grid-template-columns:1fr 1fr;gap:0 24px;padding:18px 22px}.controls>.readout{grid-column:2;grid-row:1/8;margin-top:0;border:0;padding:0}.controls>.threshold{grid-column:1/-1;margin-top:6px}.controls>.error{grid-column:1/-1}.evidence{grid-template-columns:1fr 1fr}.evidence-cell:first-child{grid-column:1/-1}.heading{display:block}.status{display:inline-block;margin-top:16px}}
@media(max-width:620px){.masthead-inner{padding:17px 18px}.offline{display:none}.wrap{padding:20px 15px}.heading h1{font-size:23px}.selectors{gap:12px}.field{width:100%;min-width:0}.evidence{grid-template-columns:1fr}.evidence-cell:first-child{grid-column:auto}.figure{overflow:auto}.figure svg{min-width:670px}.footer{display:block}.controls{padding:18px 16px;gap:0 16px}}
"""

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'"><title>Q74 · Exact counterexample explorer</title><style>__STYLE__</style></head>
<body><header class="masthead"><div class="masthead-inner"><div class="brand"><span class="badge">Q74</span><div><strong>Exact counterexample explorer</strong><small>Structural witnesses · rational paths · independent certificates</small></div></div><div class="offline">Offline / <span id="case-count"></span></div></div></header>
<main class="wrap"><div class="selectors"><div class="field"><label for="case-select">Claim</label><select id="case-select" aria-label="Choose claim"></select></div><div class="field"><label for="front-select">Pareto-front certificate</label><select id="front-select" aria-label="Choose Pareto-front certificate"></select></div></div>
<div class="heading"><div><h1 id="title"></h1><p id="summary" class="summary"></p></div><output id="status" class="status" aria-live="polite"></output></div><p id="quality" class="quality"></p>
<section class="main-grid" aria-label="Interactive structural witness"><div class="figure"><svg id="diagram" viewBox="0 0 880 550" role="img" aria-label="Structural witness with current path state"></svg></div><aside class="controls"><div class="eyebrow" id="axis-label"></div><h2 id="slider-label"></h2><output id="time-value" class="time"></output><input id="path-slider" type="range" min="0" max="1000" value="0" step="1" aria-label="Path parameter"><div class="range-ends"><span>Deceptive</span><span>Refuting</span></div><div class="button-row"><button id="restart" type="button">Start</button><button id="finish" type="button">Witness</button></div><label class="eyebrow" for="exact-t">Exact rational t</label><div class="exact"><input id="exact-t" type="text" inputmode="text" value="0" autocomplete="off" spellcheck="false" aria-label="Exact rational path parameter"><button id="apply-t" type="button">Apply</button></div><p id="path-description" class="path-description"></p><div class="threshold"><div class="eyebrow">First failure threshold</div><p id="threshold"></p><div class="button-row"><button id="threshold-before" type="button">Before crossing</button><button id="threshold-after" type="button">After crossing</button></div></div><div id="readout" class="readout" aria-live="polite"></div><p id="error" class="error" role="alert"></p></aside></section>
<section id="evidence" class="evidence" aria-label="Exact certificate details"></section><footer class="footer"><span><strong>Exact arithmetic:</strong> BigInt fractions determine truth, margins and boundary flags.</span><span>SVG coordinates and sampled contours are illustrative. No network access is required.</span></footer></main>
<noscript><div class="noscript">Enable JavaScript to move through exact certificate states. All result certificates and the complete evaluator are embedded in this HTML file.</div></noscript>
<script id="q74-data" type="application/json">__DATA__</script>
<script id="q74-runtime">__RUNTIME__</script>
</body></html>
"""


def render(results):
    runtime = Path(__file__).resolve().with_name("viewer.js").read_text(encoding="utf-8")
    if "</script" in runtime.lower():
        raise ValueError("runtime source cannot embed a closing script tag")
    data = json.dumps({"schema": "q74-explorer-v1", "results": results},
                      ensure_ascii=True, separators=(",", ":"))
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    substitutions = {"STYLE": STYLE, "DATA": data, "RUNTIME": runtime}
    return re.sub(r"__(STYLE|DATA|RUNTIME)__", lambda match: substitutions[match.group(1)], PAGE)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("results", nargs="+", type=Path)
    args = parser.parse_args(argv)
    try:
        resolved_output = args.output.resolve()
        if resolved_output in {p.resolve() for p in args.results}:
            raise ValueError("output path must differ from every result input")
        results = [load_result(path) for path in args.results]
        page = render(results)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=args.output.parent,
                                         prefix=".q74-render-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(page)
        try:
            temporary.replace(args.output)
        finally:
            temporary.unlink(missing_ok=True)
        print(json.dumps({"ok": True, "results": len(results), "output": str(args.output),
                          "bytes": len(page.encode("utf-8"))}, sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        print(json.dumps({"ok": False, "error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
