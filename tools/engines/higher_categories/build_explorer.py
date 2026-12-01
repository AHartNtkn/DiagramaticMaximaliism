#!/usr/bin/env python3
"""Compile checked finite certificate graphs into a self-contained offline explorer."""
import argparse
import json
from pathlib import Path


def compile_html(certificates, javascript):
    if not certificates:
        raise ValueError("no q79.certificate.v1 files supplied")
    data = json.dumps(certificates, ensure_ascii=True, sort_keys=True, separators=(",", ":")).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    # No input text can terminate either script element.
    javascript = javascript.replace("</script", "<\\/script")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light"><title>Q79 · Certified rewrite explorer</title>
<style>
:root{font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#213d46;background:#edf2f1;font-synthesis:none}*{box-sizing:border-box}body{margin:0}header{padding:28px 32px 22px;background:#173f49;color:#eff8f5;border-bottom:4px solid #b98455}.eyebrow{font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:#c4d9d7}h1{font-size:28px;font-weight:600;letter-spacing:-.02em;margin:7px 0 9px}header p{font-size:13px;color:#c8dcda;max-width:1000px;line-height:1.6;margin:0}.layout{padding:23px 28px;max-width:1530px;margin:auto}.toolbar{display:flex;gap:16px;flex-wrap:wrap;align-items:end;margin-bottom:16px}label{font-size:11px;font-weight:650;text-transform:uppercase;letter-spacing:.07em;display:flex;flex-direction:column;gap:7px}select,button,input{font:inherit}select{min-height:37px;max-width:100%;padding:6px 30px 6px 11px;border:1px solid #b8cacb;border-radius:5px;color:#254b56;background:#fff;font-size:13px}#world{min-width:280px}#job{min-width:260px}button{border:1px solid #b4c9c9;border-radius:5px;padding:8px 13px;background:#fff;color:#2a5962;cursor:pointer;font-size:12px;font-weight:550}button:hover{background:#e8f4ef}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid #c98b50;outline-offset:2px}button:disabled{color:#96a6aa;background:#f2f5f4;cursor:default;border-color:#d9e1e0}button[aria-pressed="true"]{background:#276d72;color:#fff;border-color:#276d72}.mode-controls{display:flex;gap:5px}#mode-status{font-size:12px;line-height:1.5;color:#5b747b;margin:0 0 17px}.panels{display:grid;grid-template-columns:minmax(0,2.2fr) minmax(275px,1fr);gap:18px}.panel{background:#fff;border:1px solid #d0dddc;border-radius:9px;overflow:hidden;box-shadow:0 2px 6px #163a4406}.panel-title{font-size:12px;display:flex;align-items:center;justify-content:space-between;padding:15px 18px;border-bottom:1px solid #e0e8e7;font-weight:650;color:#315c65;letter-spacing:.02em}.panel-title span{font-size:11px;font-weight:400;color:#71868c}svg{display:block;width:100%;height:auto}#scene{touch-action:none;min-height:320px}#detail{max-height:260px}.controls{padding:15px 18px;background:#f9fbfa;border-top:1px solid #e0e8e7}.control-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.control-row+.control-row{margin-top:12px}#scrub{flex:1;min-width:100px;accent-color:#2a756f}#movie-label{font:11px ui-monospace,SFMono-Regular,Consolas,monospace;color:#597179;white-space:nowrap}#face{min-width:220px}#state{max-width:100%;width:100%}#rotation{width:110px;accent-color:#2a756f}#status{font-size:12px;line-height:1.6;min-height:42px;padding:12px 18px;color:#365d66;border-top:1px solid #e0e8e7;background:#eff6f3}.info-block{padding:16px 18px;border-top:1px solid #e0e8e7}.info-block h2{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#6a8389;margin:0 0 10px}pre{margin:0;font:11px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;color:#3f6470;max-height:225px;overflow:auto}.target-list{display:flex;gap:7px;flex-wrap:wrap}.target-list button{text-align:left;font-size:11px}.target-list span{display:block;color:#70898f;font-weight:400;font-size:10px;margin-top:4px}.draggable{cursor:grab}.draggable:active{cursor:grabbing}.vertex,.move-anchor{cursor:pointer}.vertex:hover circle,.move-anchor:hover circle{fill:#e1efe7;stroke:#ac662e}.note{font-size:11px;line-height:1.7;color:#6e8389;margin:15px 2px 0}.compact{max-width:100%;margin-bottom:0}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}@media(max-width:950px){.panels{grid-template-columns:1fr}.layout{padding:16px}.toolbar{gap:12px}#world,#job{min-width:0;width:100%}header{padding:23px 19px}h1{font-size:23px}}@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
</style></head><body>
<header><div class="eyebrow">Diagrammatic Maximalism / Q79</div><h1>Certified rewrite explorer</h1><p>Inspect rational string diagrams, compare ambient dimensions, and follow explicit rewrite paths and coherence faces. Every selectable move belongs to the supplied certificate graph.</p></header>
<main class="layout">
<div class="toolbar"><label>World<select id="world"></select></label><label>Calculus<select id="job"></select></label><label>Ambient strand comparison<div class="mode-controls"><button id="mode2" type="button">2D planar</button><button id="mode3" type="button">3D braided</button><button id="mode4" type="button">4D symmetric</button></div></label></div>
<p id="mode-status"></p>
<div class="panels"><section class="panel"><div class="panel-title">Diagram / coherence geometry<span>Rational certificate → SVG view</span></div><svg id="scene" viewBox="0 0 760 470" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Interactive certified diagram"></svg>
<div class="controls"><div class="control-row"><button id="previous" type="button" aria-label="Previous movie frame">←</button><button id="play" type="button">Play</button><button id="next" type="button" aria-label="Next movie frame">→</button><button id="reset" type="button">Reset</button><input id="scrub" type="range" min="0" max="0" step="1" value="0" aria-label="Movie frame"><span id="movie-label"></span></div><div class="control-row"><select id="face" aria-label="Coherence face"></select><button id="route0" type="button">Path 1</button><button id="route1" type="button">Path 2</button><label style="display:block;font-size:10px">Rotate <input id="rotation" type="range" min="-180" max="180" value="25" aria-label="Polytope rotation"></label></div></div><div id="status" role="status" aria-live="polite"></div><div class="info-block"><h2>Legal outgoing moves</h2><div id="target-list" class="target-list"></div></div></section>
<aside class="panel"><div class="panel-title">Typed frame<span>Inspect exact state</span></div><div class="info-block"><label class="compact">State<select id="state"></select></label></div><svg id="detail" viewBox="0 0 360 260" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Parenthesization tree or state invariant"></svg><div class="info-block"><h2>Verified claims and defects</h2><pre id="claims"></pre></div><details class="info-block"><summary style="font-size:12px;cursor:pointer">Exact state data</summary><pre id="details" style="margin-top:12px"></pre></details></aside></div>
<p class="note">The numbered targets distinguish move identities, including distinct proofs with the same endpoint. Pointer coordinates are rounded to a rational grid of 1/1000 SVG unit; nearest-target comparisons then use exact integers. Equal nearest distances perform no move. The drawing projection uses display coordinates only. The page makes no network requests.</p>
</main>
<script id="certificate-data" type="application/json">""" + data + """</script>
<script>""" + javascript + """</script>
<script>Q79.mount(document,JSON.parse(document.getElementById('certificate-data').textContent));</script>
</body></html>
"""


def build(directory, destination):
    paths = sorted(Path(directory).glob("*.json"))
    certificates = []
    for path in paths:
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("schema") == "q79.certificate.v1":
            certificates.append(value)
    javascript = Path(__file__).with_name("explorer.js").read_text(encoding="utf-8")
    output = compile_html(certificates, javascript)
    Path(destination).write_text(output, encoding="utf-8")
    return {"status": "ok", "certificates": len(certificates), "jobs": sum(len(c["jobs"]) for c in certificates), "bytes": len(output.encode("utf-8"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificates", help="directory of certificate JSON files")
    parser.add_argument("output", help="offline HTML output path")
    args = parser.parse_args()
    print(json.dumps(build(args.certificates, args.output), sort_keys=True))


if __name__ == "__main__":
    main()
