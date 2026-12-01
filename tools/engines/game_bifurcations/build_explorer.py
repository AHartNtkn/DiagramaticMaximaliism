#!/usr/bin/env python3
"""Package frozen Q66 browser logic and current data into one offline HTML file.

This builder does no equilibrium computation. New normal/tree controls, including
the post-freeze holdout, are discovered by schema and embedded as data.
"""
import argparse
import json
import re
from pathlib import Path


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def make_bundle(root):
    controls, obstructions = [], []
    for path in sorted((root / "controls").glob("*.json")):
        spec = load(path)
        if spec.get("kind") not in ("normal", "tree", "family"):
            obstructions.append(spec)
            continue
        game_id = spec["id"]
        if Path(game_id).name != game_id:
            raise ValueError("control identifiers must be file-safe basenames")
        entry = {"spec": spec, "certificate": None, "samples": [], "strata": None}
        if spec["kind"] == "family":
            for index, t in enumerate(spec.get("samples", [])):
                certificate_path = root / "certificates" / f"{game_id}__{index}.json"
                if not certificate_path.exists():
                    raise ValueError(f"missing rational sample certificate: {certificate_path}")
                entry["samples"].append({"t": t, "certificate": load(certificate_path)})
            strata_path = root / "strata" / f"{game_id}.json"
            if strata_path.exists():
                entry["strata"] = load(strata_path)
        else:
            certificate_path = root / "certificates" / f"{game_id}.json"
            if not certificate_path.exists():
                raise ValueError(f"missing game certificate: {certificate_path}")
            entry["certificate"] = load(certificate_path)
        controls.append(entry)
    if not controls:
        raise ValueError("no supported controls found")
    controls.sort(key=lambda e: (e["spec"]["kind"] != "family", e["spec"]["id"]))
    return {"schema": "q66/offline1", "controls": controls, "obstructions": obstructions}


STYLE = r"""
:root{color-scheme:light;--ink:#17312a;--muted:#546b62;--paper:#f3f5ef;--card:#fff;--line:#d6ded5;--accent:#117a78;--warn:#8b4e20}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}header,main,footer{max-width:1500px;margin:auto;padding:26px 30px}header{padding-bottom:14px}.kicker{font-size:12px;text-transform:uppercase;letter-spacing:.13em;font-weight:750;color:var(--accent);margin:0 0 9px}h1{font-size:clamp(26px,3.2vw,42px);letter-spacing:-.035em;line-height:1.12;font-weight:700;margin:0 0 14px}header>p{max-width:930px;margin:0;color:var(--muted)}nav{display:flex;flex-wrap:wrap;gap:17px;margin:20px 0 0}a{color:var(--accent)}nav a{text-decoration:none;font-size:13px;font-weight:650}.controls{background:#e7eee5;border:1px solid #cbd8c8;border-radius:14px;padding:19px 22px;margin-bottom:20px}.control-top{display:grid;grid-template-columns:minmax(240px,1fr) minmax(380px,1.8fr);gap:22px;align-items:end}label{display:block;color:var(--muted);font-size:12px;font-weight:650;letter-spacing:.015em;margin:8px 0}select,input,button{font:inherit;color:var(--ink)}select,input[type=text]{width:100%;border:1px solid #b8cbbf;background:white;border-radius:7px;padding:8px 10px;margin-top:5px;font-size:14px;min-height:39px}select{max-width:100%;text-overflow:ellipsis}input[type=range]{width:100%;accent-color:var(--accent);margin:8px 0;height:24px}.parameter-row{display:grid;grid-template-columns:1fr 130px 75px;gap:10px;align-items:center}.parameter-row input[type=text]{margin-top:0;font-family:ui-monospace,SFMono-Regular,Consolas,monospace}.parameter-row button{height:39px}.button-row{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.small-heading{font-size:12px;font-weight:700;color:var(--muted);margin:12px 0 5px}button{border:1px solid #b9c9bd;border-radius:7px;background:white;padding:6px 10px;cursor:pointer;font-size:13px}button:hover,button:focus-visible{background:#dbece2;border-color:#5b8b78;outline:2px solid transparent}button.selected{background:var(--accent);color:white;border-color:var(--accent)}.anchor-button{font-weight:650}.algebraic-button{border-color:#a7814f;background:#fff5df}.boundary-button{border-color:#587f6b;font-weight:750}#status{display:flex;flex-wrap:wrap;gap:8px 22px;border-top:1px solid #c6d6c5;padding-top:12px;margin-top:15px;font-size:13px}#app-error{color:#9a2541;font-weight:650;white-space:pre-wrap}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}.card{background:var(--card);border:1px solid var(--line);border-radius:13px;padding:20px 22px;min-width:0;scroll-margin-top:18px}.card.wide{grid-column:1/-1}.card h2{font-size:20px;letter-spacing:-.02em;margin:0 0 14px;display:flex;align-items:center;gap:11px}.number{font-size:11px;background:#e6eee5;color:#4d7060;border-radius:50%;width:26px;height:26px;display:inline-grid;place-items:center;letter-spacing:0}.card h3{font-size:15px;margin:8px 0 10px}.card p{margin:10px 0}.eyebrow{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:700}.note{font-size:12px;color:var(--muted);line-height:1.55}.table-scroll,.svg-scroll{overflow:auto;max-width:100%}.payoffs{border-collapse:separate;border-spacing:4px;width:100%;text-align:center}.payoffs th{font-size:13px;font-weight:650;padding:8px}.payoffs td{border:1px solid #d1ddd3;border-radius:8px;background:#f4f6f1;min-width:100px}.payoffs td.active-cell{background:#dcece2;border-color:#6b9a85}.payoffs td button{background:transparent;border:0;border-radius:7px;padding:13px 8px;width:100%;line-height:1.6}.payoffs small{display:block;color:var(--muted);font-size:11px;font-weight:500}.payoffs strong{font-size:15px}.envelope-grid{display:grid;grid-template-columns:1fr 1fr;gap:24px}.subpane{min-width:0}.subpane+.subpane{border-left:1px solid var(--line);padding-left:24px}svg{width:100%;height:auto;display:block;overflow:visible}svg text{font:12px system-ui,-apple-system,sans-serif;fill:#314a40}svg .edge-label{font-size:10px;paint-order:stroke;stroke:white;stroke-width:4px;stroke-linejoin:round}svg .terminal-payoff{font-size:11px;font-weight:650}svg .terminal-prob{font-size:11px;font-weight:700}svg .node-id{font-size:9px;fill:#75887d}svg .info-label{font-size:10px;fill:#7552a0}svg .player-label{font-size:11px;font-weight:700}svg [role=button]{cursor:pointer}.legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;color:var(--muted);margin:7px 0 12px}.legend span{display:flex;align-items:center;gap:5px}.legend i{width:10px;height:10px;border-radius:2px;display:inline-block}.axis-controls{display:grid;grid-template-columns:1fr 1fr;gap:12px}.mono,pre{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace}.exact-vector{font-size:14px;padding:13px 15px;background:#eff4ee;border:1px solid #d5e1d4;border-radius:7px;overflow-wrap:anywhere}.good{color:#0f6955}.bad{color:#a53248}details{border-top:1px solid #e2e8df;padding-top:10px;margin-top:12px}summary{cursor:pointer;font-size:12px;font-weight:650;color:#365a49}pre{font-size:11px;line-height:1.5;max-height:440px;overflow:auto;background:#f6f7f3;padding:13px;border-radius:6px;white-space:pre-wrap;overflow-wrap:anywhere}.constraints{border-collapse:collapse;font-size:11px;width:100%}.constraints td,.constraints th{border-bottom:1px solid #e0e6dd;text-align:left;padding:8px 10px}.constraints .mono{white-space:nowrap}li{margin:5px 0}footer{font-size:12px;color:var(--muted);padding-top:8px;padding-bottom:35px}footer p{margin:5px 0}.algebraic-record{background:#fff4df;border:1px solid #d1ad73;border-radius:8px;padding:13px 16px;margin:12px 0}.algebraic-record h3{font-size:15px;margin:0 0 7px}.algebraic-record p{font-size:12px}.scope{background:#e9eee5;border-radius:10px;padding:12px 16px;margin-top:16px}.scope summary{font-size:12px}#tree-pane svg{min-width:540px}
@media(max-width:1050px){header,main,footer{padding-left:18px;padding-right:18px}.control-top{grid-template-columns:1fr}.grid{grid-template-columns:1fr}.card.wide{grid-column:auto}.envelope-grid{grid-template-columns:1fr 1fr}.card{padding:18px}.parameter-row{grid-template-columns:1fr 115px 70px}}
@media(max-width:650px){header,main,footer{padding-left:12px;padding-right:12px}.controls{padding:15px}.envelope-grid{grid-template-columns:1fr}.subpane+.subpane{border-left:0;border-top:1px solid var(--line);padding-left:0;padding-top:14px}.parameter-row{grid-template-columns:1fr 90px 65px}.grid{gap:12px}.card{padding:15px}h1{font-size:29px}nav{gap:9px 15px}.axis-controls{grid-template-columns:1fr 1fr}}
@media print{body{background:white}header,main,footer{max-width:none;padding:10px}.controls,button,select,input,nav{display:none}.grid{display:block}.card{break-inside:avoid;margin-bottom:12px}details:not([open]){display:none}}
"""


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'">
<title>Q66 · Linked strategic geometry</title><style>__STYLE__</style></head><body>
<header><p class="kicker">Q66 · Exact linked game geometry</p><h1>One game. Five synchronized views.</h1><p>Drag a payoff through a certified parameter family, select an equilibrium law, and trace its probabilities through the matrix, decision tree, best responses and correlated-equilibrium polytope. Every mathematical decision uses exact rational arithmetic.</p><nav aria-label="Explorer sections"><a href="#matrix-section">Payoff matrix</a><a href="#tree-section">Extensive tree</a><a href="#envelope-section">Best responses</a><a href="#nash-section">Nash support cells</a><a href="#ce-section">Correlated equilibrium</a><a href="#selection-section">Exact selected law</a></nav></header>
<main><section class="controls" aria-label="Game and parameter controls"><div class="control-top"><label>Game or payoff family<select id="control-select"></select></label><div id="slider-wrap"><label for="payoff-slider">Live parameter t · type a fraction for an exact boundary</label><div class="parameter-row"><input id="payoff-slider" type="range" aria-label="Payoff parameter"><input id="parameter-input" type="text" spellcheck="false" aria-label="Exact rational parameter"><button id="parameter-apply">Apply</button></div></div></div><div id="boundary-buttons"></div><div id="threshold-note"></div><div id="status" aria-live="polite"></div><p id="app-error" role="alert"></p></section>
<div class="grid"><section class="card" id="matrix-section"><h2><span class="number">01</span>Payoff matrix</h2><div id="matrix-pane"></div></section><section class="card" id="tree-section"><h2><span class="number">02</span>Extensive tree</h2><div id="tree-pane"></div></section><section class="card wide" id="envelope-section"><h2><span class="number">03</span>Best-response geometry</h2><div id="envelope-pane"></div></section><section class="card" id="nash-section"><h2><span class="number">04</span>Nash support cells</h2><div id="nash-pane"></div></section><section class="card" id="ce-section"><h2><span class="number">05</span>Correlated-equilibrium polytope</h2><div id="ce-pane"></div></section><section class="card wide" id="selection-section"><h2>Selected full joint law</h2><div id="selection-pane"></div></section><section class="card wide"><h2>Exact computation and scope</h2><div id="certificate-pane"></div><details class="scope"><summary>Rational solver boundary and multi-player obstruction</summary><p>The live solver accepts finite two-player rational bimatrix games. Tree reductions are supplied by the independently checkable exact synthesizer. General games with three or more players can have irrational isolated equilibria, so no rational-only universal solver is claimed. Parameter thresholds can also be algebraic. An algebraic-boundary button opens its exact certificate separately from the rational live state.</p><p>The packaged PROOFS.md and Q66-resolution.md give the counterexamples, proofs, and the precise implemented contract.</p><pre id="obstruction-data"></pre></details></section></div></main>
<footer><p>Offline artifact · no account, package installation, hosted service or external connection required. Open this HTML file directly in a modern browser.</p><p>Geometry is drawn in approximate pixels. Fractions, support incidences, convex hull orientation, incentive slacks, domination margins, and displayed membership decisions are exact.</p></footer>
<script id="q66-data" type="application/json">__DATA__</script><script>__JAVASCRIPT__</script><script>
(function(){try{var data=JSON.parse(document.getElementById('q66-data').textContent);globalThis.Q66_APP=Q66.mount(document,data);document.getElementById('obstruction-data').textContent=JSON.stringify(data.obstructions,null,2);}catch(error){document.getElementById('app-error').textContent=error.stack||error.message;}})();
</script></body></html>
"""


def build(root, output):
    bundle = make_bundle(root)
    data = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    javascript = (root / "explorer.js").read_text(encoding="utf-8")
    if "</script" in javascript.lower():
        raise ValueError("executable JavaScript may not terminate its embedding script")
    substitutions = {"STYLE": STYLE, "DATA": data, "JAVASCRIPT": javascript}
    page = re.sub(r"__(STYLE|DATA|JAVASCRIPT)__", lambda match: substitutions[match.group(1)], PAGE)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(page, encoding="utf-8")
    return {"output": str(output), "controls": len(bundle["controls"]), "bytes": output.stat().st_size}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--bundle-only", action="store_true", help="print the current data bundle without HTML")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.bundle_only:
            print(json.dumps(make_bundle(root), ensure_ascii=False))
        else:
            print(json.dumps(build(root, args.output or root / "explorer.html")))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(2, f"cannot package explorer: {exc}\n")


if __name__ == "__main__":
    main()
