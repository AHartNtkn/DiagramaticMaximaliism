#!/usr/bin/env python3
"""Emit an offline interactive HTML/SVG workbench for verified Q81 certificates."""
import argparse
import subprocess
import tempfile
import json
import sys
from pathlib import Path


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Q81 · Gluing workbench</title>
<style>
:root{color-scheme:light;--paper:#f6f5ef;--panel:#fffefa;--ink:#192a2c;--muted:#4e6265;--line:#c9d1ca;--teal:#146b65;--rust:#a84826;--gold:#88620e;--dark:#152e30;--mono:"SFMono-Regular",Consolas,"Liberation Mono",monospace;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.55 system-ui,sans-serif}header,main,footer{max-width:1320px;margin:auto;padding:0 clamp(16px,4vw,58px)}header{padding-top:25px}.mast{display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--ink);padding-bottom:13px;font:600 12px var(--mono);letter-spacing:.07em;color:var(--muted)}
h1,h2,h3,p{margin:0}h1,h2{font-family:var(--serif);font-weight:normal;letter-spacing:-.035em}h1{font-size:clamp(42px,6.2vw,82px);line-height:1.05;margin:.42em 0 .2em}h2{font-size:clamp(26px,3.1vw,36px);line-height:1.18}h3{font-size:16px;line-height:1.35;margin:14px 0 5px}p{color:var(--muted);margin:5px 0;overflow-wrap:anywhere}
.lede{max-width:78ch;margin:0 0 23px}.controls,.panel,.chart,.composite{border:1px solid var(--line);background:var(--panel)}.controls{padding:15px 20px;display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:16px;border-top:3px solid var(--teal)}
label{display:block;font-size:13px;font-weight:650;color:var(--muted)}label select,label input{margin-top:4px}select,input,button{font:inherit;color:inherit}select,input{display:block;max-width:100%;width:100%;min-height:38px;background:var(--panel);border:1px solid #889c96;border-radius:3px;padding:6px 8px}button{cursor:pointer;border-radius:3px;padding:8px 14px;font-weight:650;border:1px solid var(--teal);background:var(--teal);color:white}button:hover{background:#0f554e}button:focus-visible,select:focus-visible,input:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid #9e761d;outline-offset:2px}a{color:var(--teal);text-underline-offset:3px}
.jump{display:flex;flex-wrap:wrap;gap:7px 22px;padding:15px 0;border-bottom:1px solid var(--line);font-size:13px}.world{padding:25px 0 12px}.code,small,.status,.id{font:12px/1.45 var(--mono)}.id{color:var(--teal);overflow-wrap:anywhere}.world h2{margin:5px 0}.charts,.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.chart,.panel,.composite{min-width:0;border-radius:4px}.chart{overflow:hidden;border-top:3px solid var(--teal)}.chart.right-card{border-top-color:var(--rust)}.chart header{padding:12px 16px 10px}.chart h3{margin:0}.chart header p{font-size:13px;margin:2px 0}.subinfo{padding:4px 14px;font-size:12px;border-top:1px solid var(--line)}
svg{display:block;width:100%;height:auto;background:#f5f7f1}svg line,svg circle,svg path,svg polygon{vector-effect:non-scaling-stroke}.grid{stroke:#dce3da;stroke-width:.7}.segment{stroke-width:2;fill:none}.segment.left{stroke:var(--teal)}.segment.right{stroke:var(--rust);stroke-dasharray:7 3}.hull{stroke-width:1.4}.hull.left{stroke:var(--teal);fill:#15776c19}.hull.right{stroke:var(--rust);fill:#a848261a}.site{stroke:#fff;stroke-width:1.4}.site.left{fill:var(--teal)}.site.right{fill:var(--rust)}.site.seam{fill:var(--gold)}.halo{stroke:#76631e;stroke-width:2;fill:#f4d86866}.site-label{font:13px var(--mono);fill:#203332;paint-order:stroke;stroke:#f5f7f1;stroke-width:3px;stroke-linejoin:round}.pointer{stroke:#182625;stroke-width:2;pointer-events:none}.bad-hull{stroke:#ab321a;stroke-width:2.5;fill:#b5462833;stroke-dasharray:3 2}.verdict{font-size:15px}.verdict.safe{color:var(--teal)}.verdict.clash{color:var(--rust)}.unavailable{fill:var(--muted);font:18px var(--serif)}
.guard{display:flex;align-items:end;gap:20px;flex-wrap:wrap;margin-top:10px}.guard label{min-width:170px;max-width:100%}.section{margin-top:25px}.section>h2{margin:0 0 12px}.composite{display:grid;grid-template-columns:minmax(0,1.85fr) minmax(228px,1fr);overflow:hidden}.plotpane{min-width:0}.plothead{display:flex;align-items:start;justify-content:space-between;gap:12px;padding:14px 18px}.plothead h3{margin:1px 0;overflow-wrap:anywhere}.plothead p{font-size:12px}.status,.blocks span{border-radius:3px;padding:3px 8px}.good{background:#dceee4;color:#19533d}.bad{background:#f7dfd7;color:#883618}.readout{background:var(--dark);color:#f3f6ed;padding:19px;border-left:1px solid var(--line);min-width:0}.readout p,.readout small{color:#c8dad3}.readout strong{display:block;font:normal 28px var(--serif);overflow-wrap:anywhere}.readout .code{color:#e8ecdf}.coords{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}.readout label{color:#e4eee8}.coords input{background:#f6f6ef;color:var(--ink);font-family:var(--mono)}.readout button{background:#dfebe1;color:#183831;border-color:#dfebe1}.readout button:hover{background:white}#plot{touch-action:none;cursor:crosshair;box-shadow:inset 0 1px var(--line),inset 0 -1px var(--line)}.legend{display:flex;gap:15px;flex-wrap:wrap;padding:8px 16px;font-size:12px;color:var(--muted)}.legend i{display:inline-block;width:9px;height:9px;border-radius:100%;margin-right:4px}.legend .l{background:var(--teal)}.legend .r{background:var(--rust)}.legend .s{background:var(--gold)}
.metrics{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));margin-top:12px;border:1px solid var(--line);border-radius:3px;background:var(--panel)}.metrics>div{padding:10px 12px;min-width:0;overflow-wrap:anywhere}.metrics>div+div{border-left:1px solid var(--line)}.metrics small{font-size:11px;color:var(--muted)}.metrics strong{display:block;font:23px var(--serif);margin-top:4px}.panel{padding:16px 19px;margin-bottom:14px}.panel>h2{margin-bottom:12px}.panel h3{margin-top:18px}.scroll-table{overflow:auto;max-height:390px;margin:8px 0}table{width:100%;border-collapse:collapse;text-align:left;font-size:13px}th,td{padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:12px;color:var(--muted);background:#eef1e9;position:sticky;top:0}td{overflow-wrap:anywhere}.panel p,details{font-size:13px}details{margin-top:8px}summary{cursor:pointer;color:var(--teal)}pre{font:12px/1.5 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere;color:var(--ink);background:#f0f2ec;padding:10px;max-height:320px;overflow:auto}.blocks{display:flex;gap:6px;flex-wrap:wrap}.blocks span{background:#e4eee5;color:#235046;font:12px var(--mono)}.pair-inputs{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:10px 0}.pair-out{display:flex;flex-wrap:wrap;gap:8px 17px;margin-top:10px}.pair-out span{font:13px var(--mono);padding:5px 8px;background:#edf0e7}.error{color:#ffdb91!important;min-height:1em}footer{margin:30px auto 20px;color:var(--muted);font-size:12px}[hidden]{display:none!important}
@media(max-width:850px){.metrics{grid-template-columns:repeat(3,minmax(0,1fr))}.metrics>div{border-bottom:1px solid var(--line)}.composite{grid-template-columns:minmax(0,1.55fr) minmax(205px,1fr)}}@media(max-width:680px){.controls,.charts,.two,.composite{grid-template-columns:1fr}.readout{border-left:0}.mast{font-size:10px}.charts,.two{gap:10px}.panel{padding:13px}.charts svg{max-height:155px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.controls{padding:12px}}
</style>
</head>
<body>
<header><div class="mast"><span>DIAGRAMATIC MAXIMALISM</span><span>RESEARCH TOOLKIT / Q81</span></div>
<h1>Gluing workbench</h1>
<p class="lede">Compare two boundary spaces, inspect their glued quotient, and move an exact nearest-site probe across the interface.</p></header>
<main>
<div class="controls"><label>Gluing system<select id="world"></select></label><label>Bridge candidate<select id="bridge"></select></label></div>
<nav class="jump" aria-label="Workbench sections"><a href="#composite">Composite</a><a href="#laws">Law ledger</a><a href="#coupled">Coupled edits</a><a href="#charts">Chart atlas</a><a href="#comparison">Pareto frontier</a></nav>
<section aria-label="Component substrates"><div class="world"><span class="id" id="world-id"></span><h2 id="world-title"></h2></div>
<div class="charts"><article class="chart"><header><h3 id="left-title"></h3><p id="left-desc"></p></header><svg id="left-plot" viewBox="0 0 500 220" role="img" aria-label="Left component anchors in local coordinates"></svg><div class="subinfo" id="left-info"></div></article>
<article class="chart right-card"><header><h3 id="right-title"></h3><p id="right-desc"></p></header><svg id="right-plot" viewBox="0 0 500 220" role="img" aria-label="Right component anchors in local coordinates"></svg><div class="subinfo" id="right-info"></div></article></div></section>
<section class="section" id="composite"><h2>Glued composite</h2><div class="composite"><div class="plotpane"><div class="plothead"><div><h3 id="candidate-id"></h3><p id="contract"></p><p id="reasons"></p></div><span id="admission"></span></div>
<svg id="plot" viewBox="0 0 700 320" role="img" aria-label="Glued targets and exact selection; use the coordinate fields for keyboard input"></svg>
<div class="legend"><span><i class="l"></i>Left</span><span><i class="r"></i>Right</span><span><i class="s"></i>Interface</span><span>+ Probe</span></div></div>
<div class="readout"><small>Nearest-site probe</small><strong id="selection" aria-live="polite"></strong><p class="code" id="site-names"></p><p>Distance² <span id="distance" class="code"></span></p>
<p>Drag on the plot or enter exact coordinates.</p><div class="coords"><label>x<input id="px" autocomplete="off" spellcheck="false"></label><label>y<input id="py" autocomplete="off" spellcheck="false"></label></div>
<button id="apply-point" type="button">Apply point</button><p id="input-error" class="error" role="status"></p><p id="drag-route" aria-live="polite"></p></div></div>
<div class="metrics" id="metrics"></div><div class="guard"><label>Displacement reference<select id="reference"></select></label><p id="noise" class="code"></p></div><p id="gain" class="code"></p><div id="barycentric"></div>
</section>
<section class="section panel"><h2>Continuous simplex placement</h2><div id="continuous"></div></section>
<div class="section two" id="laws"><article class="panel"><h2>Absorption ledger</h2><div id="ledger"></div><p>A · native &nbsp; L · local search &nbsp; E · external table &nbsp; U · unavailable</p></article><article class="panel"><h2>Bridge contract</h2><div id="checks"></div></article></div>
<section class="section" id="coupled"><h2>Coupled edits</h2><div class="two"><article class="panel"><h3>Shared view</h3><p id="no-coupling">No coupling declared for this input.</p>
<div id="coupling-controls"><label>Coupling<select id="coupling"></select></label><div class="pair-inputs"><label>Pair state<select id="pair-state"></select></label><label>Requested view<select id="view"></select></label></div><button id="apply-view" type="button">Apply view</button>
<div class="pair-out" aria-live="polite"><span id="sync-left"></span><span id="sync-right"></span></div><p class="code" id="edit-result"></p>
<p>A unique target edits a common view when the component getter or an exact view-name match identifies it. A failed put keeps the previous pair.</p></div></article><article class="panel"><h3>Lens laws</h3><div id="lens-laws"></div></article></div></section>
<div class="section two"><article class="panel" id="charts"><h2>Chart atlas</h2><div id="atlas"></div></article><article class="panel" id="comparison"><h2>Pareto frontier</h2><div id="frontier"></div></article></div>
<section class="panel"><h2>Pushout classes</h2><div id="order-reflection"></div><div id="pushout"></div></section>
</main><footer>Exact rational decisions · Offline HTML / SVG</footer>
<script id="q81-data" type="application/json">@@DATA@@</script>
<script id="q81-script">@@SCRIPT@@</script>
</body></html>
"""


def canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False)


def wide_integers(value, path=()):
    """Locations whose exact decimal text a JS JSON decoder would round."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from wide_integers(item, (*path, key))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from wide_integers(item, (*path, i))
    elif type(value) is int and abs(value) > 2**53 - 1:
        yield [list(path), str(value)]


def emit(inputs, certificates, output):
    if not inputs or len(inputs) != len(certificates):
        raise ValueError("supply one certificate per input in matching order")
    specs, certs = [], []
    checker = Path(__file__).resolve().with_name("checker.py")
    # Verify the same bytes we embed even if an input file is replaced as the
    # page is built. Keep malformed or forged pairs away from the output path.
    with tempfile.TemporaryDirectory(prefix="q81-render-") as scratch:
        staged_input = Path(scratch, "input.json")
        staged_cert = Path(scratch, "certificate.json")
        for input_path, cert_path in zip(inputs, certificates):
            source = Path(input_path).read_bytes()
            claim = Path(cert_path).read_bytes()
            staged_input.write_bytes(source)
            staged_cert.write_bytes(claim)
            check = subprocess.run(
                [sys.executable, "-I", str(checker), str(staged_input), str(staged_cert)],
                capture_output=True, text=True, check=False,
            )
            if check.returncode:
                raise ValueError(f"independent verification failed for {input_path} / {cert_path}: "
                                 f"{check.stderr.strip()}")
            specs.append(json.loads(source))
            certs.append(json.loads(claim))
    data = canonical({"specs": specs, "certificates": certs,
                      "wide_integers": [list(wide_integers(spec)) for spec in specs]})
    # In HTML raw-text script elements, a less-than sign can begin an end tag
    # even between JSON quotes. Escaping every '<' preserves all user strings.
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    script = Path(__file__).with_name("workbench.js").read_text(encoding="utf-8")
    if "</script" in script.lower():
        raise ValueError("inline script has an HTML end tag")
    # Substitute source before data to keep literal marker text in user labels intact.
    html = PAGE.replace("@@SCRIPT@@", script).replace("@@DATA@@", data)
    Path(output).write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", nargs="+", required=True)
    parser.add_argument("--certificates", nargs="+", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        emit(args.inputs, args.certificates, args.out)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
