#!/usr/bin/env python3
"""Compile a standalone offline HTML/SVG explorer from input/certificate pairs.

The compiler checks source binding, not mathematical validity. Run the isolated
checker first. Runtime code is embedded verbatim; data cannot terminate a script
element. Integers larger than IEEE's exact range are embedded as decimal strings
so that JavaScript's BigInt fraction parser preserves their value.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def reject_float(value):
    raise ValueError("Floating-point JSON tokens are not allowed: " + value)


def load(path):
    with Path(path).open(encoding="utf8") as stream:
        return json.load(stream, parse_float=reject_float, parse_constant=reject_float)


def exact_json(value):
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return str(value) if abs(value) > 9007199254740991 else value
    if isinstance(value, list):
        return [exact_json(v) for v in value]
    if isinstance(value, dict):
        return {k: exact_json(v) for k, v in value.items()}
    return value


HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><title>Q77 · Native diagram explorer</title>
<style>
:root{--paper:#f5f5f0;--card:#fff;--ink:#192f3d;--muted:#526775;--line:#d6e0e3;--blue:#2063af;--left:#9b3a91;--right:#ce571e;--teal:#007f78}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}header{background:#193847;color:#fff;padding:30px 36px 27px;border-bottom:5px solid #79c8ba}.eyebrow{font-size:12px;letter-spacing:.13em;text-transform:uppercase;color:#b8ddd9;margin:0 0 8px}h1{font-size:29px;line-height:1.15;margin:0;font-weight:650;letter-spacing:-.025em}header p:last-child{margin:11px 0 0;color:#d0e0e5;max-width:930px;font-size:14px}main{max-width:1660px;margin:auto;padding:26px 30px 38px}.selection{display:grid;grid-template-columns:minmax(280px,440px) 1fr;gap:24px;align-items:end;margin-bottom:22px}label{display:block;font-size:12px;font-weight:700;letter-spacing:.02em;margin-bottom:6px}select,input[type=text]{display:block;width:100%;font:inherit;color:var(--ink);border:1px solid #b9c9ce;background:#fff;border-radius:7px;padding:9px 10px;min-height:42px}input:focus,select:focus,button:focus-visible{outline:3px solid #88bbdb;outline-offset:2px}h2{margin:0;font-size:22px;font-weight:650;line-height:1.3}.status{display:inline-block;border:1px solid #c0d5d1;background:#edf9f3;color:#1c6558;border-radius:30px;padding:3px 10px;font-size:12px;margin:0 0 7px}.status[data-status=obstructed]{background:#fff1e9;border-color:#ebcab4;color:#9a4926}.summary{font-size:12px;color:var(--muted);margin:6px 0 0}.workspace{display:grid;grid-template-columns:350px minmax(0,1fr);gap:22px;align-items:start}.controls,.drawing{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}.tabs{display:flex;gap:3px;padding:8px;background:#eaf0f1;border-bottom:1px solid var(--line)}button{font:inherit;cursor:pointer;border:1px solid #c4d3d7;background:#fff;color:var(--ink);border-radius:6px;padding:8px 10px}.tabs button{flex:1;font-size:12px;font-weight:650;padding:8px 5px;border-color:transparent;background:transparent}.tabs button[aria-pressed=true]{background:#fff;border-color:#c6d3d8;box-shadow:0 1px 3px #1b2f3d12}button:disabled{opacity:.4;cursor:default}.pane{padding:18px}.field{margin-bottom:15px}.hint{font-size:12px;line-height:1.45;color:var(--muted);margin:6px 0 12px}.check{display:flex;align-items:center;gap:8px;font-weight:500;font-size:13px}.check input{width:16px;height:16px}.run{width:100%;background:#20546d;color:#fff;border-color:#20546d;font-size:13px;font-weight:650}.path-card{border:1px solid #dce3e7;border-left:4px solid var(--left);border-radius:7px;padding:11px;margin:12px 0;background:#fdfbfd}.path-card.right{border-left-color:var(--right);background:#fffcf9}.path-heading{font-size:11px;font-weight:750;text-transform:uppercase;letter-spacing:.06em;color:var(--left);margin-bottom:4px}.right .path-heading{color:var(--right)}code,pre,.vector{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace}.vector{font-size:16px;font-weight:650;overflow-wrap:anywhere;white-space:pre-wrap}.path-code{font:12px/1.5 ui-monospace,monospace;overflow-wrap:anywhere;color:var(--muted)}.source-result{font-size:12px;border-bottom:1px solid var(--line);padding:8px 0 12px}.source-result .vector{font-size:13px}.verdict{font-size:13px;font-weight:700;color:#216d58;margin:12px 0}.verdict[data-valid=false]{color:#a24724}.error{font-size:12px;color:#a12e29;margin:10px 0}.steps{font:11px/1.5 ui-monospace,monospace;padding-left:20px;color:var(--muted);overflow-wrap:anywhere}.readout{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.7 ui-monospace,monospace;background:#f1f5f5;border-radius:6px;padding:10px;margin:8px 0 13px}h3{font-size:13px;margin:18px 0 5px}h4{font-size:12px;margin:10px 0 4px}.paired{display:grid;grid-template-columns:1fr 1fr;gap:9px}.truth{display:inline-block;border-radius:4px;background:#e9f2ef;color:#1a6558;font:700 12px/1.5 ui-monospace,monospace;padding:1px 6px}.inequality{font:12px/1.7 ui-monospace,monospace;overflow-wrap:anywhere;margin:8px 0}.drawing-top{padding:15px 18px 12px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:15px;align-items:center}.drawing-title{font-size:13px;font-weight:700}.legend{display:flex;flex-wrap:wrap;gap:13px;font-size:11px;color:var(--muted)}.legend span:before{content:"";display:inline-block;width:8px;height:8px;border:2px solid currentColor;border-radius:100%;margin-right:5px}.legend .source{color:var(--blue)}.legend .left{color:var(--left)}.legend .right{color:var(--right)}.legend .fiber{color:var(--teal)}#native-scene{overflow:auto;padding:10px}#native-scene svg{display:block;width:100%;min-width:690px}.native-panel{fill:#fbfcfc;stroke:#d4e0e3}.native-title{font:650 15px ui-sans-serif,system-ui;fill:#1b3545}.native-kind{font:11px ui-sans-serif,system-ui;fill:#536b79}.point-label{font:600 11px ui-sans-serif,system-ui;fill:#213b4a}.point-coord{font:10px ui-monospace,monospace;fill:#516c7b}.panel-note{font:9px ui-sans-serif,system-ui;fill:#637d88}.hasse-edge{stroke:#9fbfbd;stroke-width:2}.arrow-label{font:600 11px ui-monospace,monospace;fill:#344e5d;paint-order:stroke;stroke:#fff;stroke-width:4px;stroke-linejoin:round}.overview-label{font:650 12px ui-sans-serif,system-ui;fill:#294453}.drawing-note{padding:12px 18px;margin:0;border-top:1px solid var(--line);font-size:12px;color:var(--muted);background:#fafcfb}.bottom{margin-top:22px;display:grid;grid-template-columns:1fr 1fr;gap:22px}.box{padding:18px 20px;border:1px solid var(--line);border-radius:10px;background:#fff}.box h3{margin:0 0 8px;font-size:14px}.box p{margin:7px 0;font-size:12px;color:var(--muted)}details summary{cursor:pointer;font-size:13px;font-weight:650;line-height:1.6}.register-object{border-top:1px solid var(--line);padding:9px 0}.register-object:first-child{border-top:0}.register-object p{overflow-wrap:anywhere}.register-object table{border-collapse:collapse;width:100%;font-size:11px;margin-top:8px}.register-object th,.register-object td{text-align:left;border-bottom:1px solid #e1e8ea;padding:5px 7px;vertical-align:top;overflow-wrap:anywhere}.register-object th{color:var(--muted);font-weight:600}.register-object code{font-size:11px}.obligations{white-space:pre-wrap;font:12px/1.7 ui-monospace,monospace;overflow-wrap:anywhere}.footer{margin:20px 0 0;font-size:11px;color:var(--muted)}[hidden]{display:none!important}@media(max-width:1060px){.workspace{grid-template-columns:310px minmax(0,1fr)}main{padding:20px 15px}.drawing-top{display:block}.legend{margin-top:8px}}@media(max-width:760px){header{padding:24px 20px}.selection,.workspace,.bottom{grid-template-columns:1fr}.controls{max-width:none}.drawing{order:-1}h1{font-size:25px}.selection{gap:13px}.pane{padding:16px}}
</style></head><body>
<header><p class="eyebrow">Q77 · Functorial geometric realizability</p><h1>Native diagram explorer</h1><p>Chase exact coordinates through native maps, inspect quotient fibers, and compare both adjunction inequalities. Every diagram and calculation runs locally in this file.</p></header>
<main><section class="selection"><div><label for="diagram-select">DIAGRAM</label><select id="diagram-select"></select></div><div><div id="diagram-status" class="status"></div><h2 id="diagram-title"></h2><p id="diagram-summary" class="summary"></p></div></section>
<div class="workspace"><aside class="controls"><nav class="tabs" aria-label="Inspection mode"><button id="mode-paths" type="button">Path chase</button><button id="mode-fibers" type="button">Exact fibers</button><button id="mode-adjunctions" type="button">Adjunction</button></nav>
<section id="pane-paths" class="pane"><p id="no-equations" class="hint">This diagram has no declared path equations. Inspect its native coordinates below.</p><div id="path-controls"><div class="field"><label for="equation-select">EQUATION</label><select id="equation-select"></select><p id="equation-scope" class="hint"></p></div><div class="field"><label for="source-index">SOURCE ELEMENT / GENERATING POINT</label><select id="source-index"></select></div><div id="mixture-control" class="field"><label class="check"><input id="mixture-enable" type="checkbox">Use a rational convex mixture</label><label for="mixture-weights">Weights in generating-point order</label><input id="mixture-weights" type="text" spellcheck="false" autocomplete="off"><p class="hint">Use integers or fractions, separated by commas. Weights must be nonnegative and sum to 1.</p></div><button id="chase-run" class="run" type="button">Chase both paths</button><p id="chase-error" class="error" role="alert"></p><div class="source-result">Native source <span id="chase-source" class="vector"></span></div><div class="path-card"><div class="path-heading">Left path</div><div id="path-left-code" class="path-code"></div><div id="chase-left" class="vector"></div><ol id="path-left-steps" class="steps"></ol></div><div class="path-card right"><div class="path-heading">Right path</div><div id="path-right-code" class="path-code"></div><div id="chase-right" class="vector"></div><ol id="path-right-steps" class="steps"></ol></div><p id="chase-verdict" class="verdict" aria-live="polite"></p></div></section>
<section id="pane-fibers" class="pane" hidden><div class="field"><label for="exact-select">EXACT-SEQUENCE OBLIGATION</label><select id="exact-select"></select></div><p id="fiber-summary" class="hint"></p><div class="field"><label for="quotient-select">QUOTIENT ELEMENT</label><select id="quotient-select"></select></div><h3>Selected native quotient</h3><div id="fiber-quotient" class="vector"></div><h3>Its projection fiber</h3><pre id="fiber-output" class="readout"></pre><h3>Kernel: the fiber above zero</h3><pre id="kernel-output" class="readout"></pre><h3>Section and splitting</h3><p id="split-output" class="hint"></p><pre id="section-output" class="readout"></pre><h3>Transversal carry c(q,r)</h3><p class="hint">The normalized transversal uses the least input index in each fiber, with the middle zero above the quotient zero. A split extension can still have a nonzero carry for this chosen transversal.</p><div class="paired"><div><label for="carry-left">q</label><select id="carry-left"></select></div><div><label for="carry-right">r</label><select id="carry-right"></select></div></div><pre id="carry-output" class="readout"></pre></section>
<section id="pane-adjunctions" class="pane" hidden><div class="field"><label for="adj-select">ADJUNCTION OBLIGATION</label><select id="adj-select"></select></div><div class="field"><label for="adj-x">SOURCE x</label><select id="adj-x"></select></div><div class="field"><label for="adj-y">TARGET y</label><select id="adj-y"></select></div><h3>Left inequality</h3><div id="adj-left-inequality" class="inequality"></div><span id="adj-left-truth" class="truth"></span><h3>Right inequality</h3><div id="adj-right-inequality" class="inequality"></div><span id="adj-right-truth" class="truth"></span><p id="adj-verdict" class="verdict"></p><h3>Closure RL(x)</h3><div id="closure-output" class="vector"></div><h3>Interior LR(y)</h3><div id="interior-output" class="vector"></div><h3>Closure fixed points</h3><pre id="fixed-source" class="readout"></pre><h3>Interior fixed points</h3><pre id="fixed-target" class="readout"></pre><p id="adj-images" class="hint"></p></section>
</aside><section class="drawing"><div class="drawing-top"><div class="drawing-title">Native geometry and map paths</div><div class="legend"><span class="source">Source / selected pair</span><span class="left">Left path / L(x)</span><span class="right">Right path / R(y)</span><span class="fiber">Fiber / kernel</span></div></div><div id="native-scene"></div><p class="drawing-note">The drawing is a projection for inspection. Coincident screen positions do not imply equal native points. Exact vectors, modular arithmetic, coordinate comparisons and affine maps determine every displayed result.</p></section></div>
<div class="bottom"><section class="box"><h3>Exact coordinate register</h3><p>Indices refer to the original labels or listed generating points. Polytope states include the entire real convex hull; rational mixtures can be chased above.</p><div id="native-register"></div></section><section class="box"><h3>Proof boundary</h3><p><strong>Independent checker:</strong> <code>python3 -I checker.py INPUT CERTIFICATE</code> verifies source binding, native operations and arrows, coefficient identities, exactness, adjunctions, dimensions and pullbacks.</p><p><strong>This explorer:</strong> the compiler verifies the input hash. The browser recomputes selected paths, fibers, native sections, transversal carries and adjunction comparisons from the embedded native coordinates. A certificate status is a recorded claim until checked independently.</p><p><strong>SVG layout:</strong> positions, color and projection are explanatory. They contribute no proof or equality test. Order drawings show finite evaluation points; the order envelope also has real points subject to the displayed inclusion inequalities.</p><h3>Additional certificate obligations</h3><div id="additional-obligations" class="obligations"></div></section></div><p class="footer">Offline · no network dependencies · exact BigInt rational calculations · input-bound certificate data</p></main>
<script id="q77-data" type="application/json">__Q77_DATA__</script>
<script id="q77-runtime">__Q77_RUNTIME__</script>
</body></html>
'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("pairs", nargs="+", help="INPUT CERTIFICATE pairs")
    args = parser.parse_args(argv)
    if len(args.pairs) % 2:
        parser.error("Provide INPUT CERTIFICATE pairs (an even number of paths).")
    try:
        diagrams, ids = [], set()
        for i in range(0, len(args.pairs), 2):
            spec, certificate = load(args.pairs[i]), load(args.pairs[i + 1])
            if not isinstance(spec, dict) or spec.get("schema") != "Q77/1":
                raise ValueError("Input schema must be Q77/1.")
            if not isinstance(certificate, dict) or certificate.get("schema") != "Q77/certificate/1":
                raise ValueError("Certificate schema must be Q77/certificate/1.")
            if spec.get("id") != certificate.get("id"):
                raise ValueError("Input and certificate identifiers differ.")
            if spec["id"] in ids:
                raise ValueError("Duplicate diagram identifier: " + spec["id"])
            ids.add(spec["id"])
            digest = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf8")).hexdigest()
            if certificate.get("input_sha256") != digest:
                raise ValueError("Input hash does not match the certificate: " + spec["id"])
            diagrams.append({"spec": spec, "certificate": certificate})
        runtime = Path(__file__).with_name("explorer.js").read_text(encoding="utf8")
        if "</script" in runtime.lower():
            raise ValueError("Runtime source cannot include a closing script tag.")
        data = json.dumps(exact_json(diagrams), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
        result = re.sub(r"__Q77_(DATA|RUNTIME)__", lambda match: data if match[1] == "DATA" else runtime, HTML)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf8")
        print(json.dumps({"ok": True, "output": str(args.output), "diagrams": len(diagrams)}))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print("Explorer compilation failed: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
