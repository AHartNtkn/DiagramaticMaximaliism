#!/usr/bin/env python3
"""Compile one Q61 certificate to an entirely inline offline HTML application."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path


CSS = r"""
.reference-bar{fill:#b7c6ce}.reflection-axis{stroke:#7d8e9b;stroke-width:1;stroke-dasharray:5 5}.information-square{fill:#eef6f4;stroke:#70a294;stroke-width:1.5}
.operation th[data-row] svg text{font-size:44px;font-weight:650}
input[type=range]{touch-action:none}.witness-controls{border-top:1px solid var(--line);margin-top:22px;padding-top:14px}.witness-controls h3{font-size:.85rem}.witness-controls .button-row{display:grid}.witness-controls button{text-align:left;overflow-wrap:anywhere}
:root{color-scheme:light;--ink:#172536;--muted:#5c6c7b;--line:#d9e0e5;--paper:#f3f5f6;--card:#fff;--accent:#19736f;--blue:#3869ab;--orange:#a95621;--red:#a23737;--green:#226d4a;font-family:system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;font-size:15px}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);line-height:1.5}button,input,select{font:inherit}button,select,input{border:1px solid #b9c6cd;border-radius:6px;background:#fff;color:var(--ink)}button{cursor:pointer;padding:7px 12px;font-weight:600;line-height:1.35}button:hover{border-color:var(--accent);background:#eff9f7}button:focus-visible,input:focus-visible,select:focus-visible,[tabindex]:focus-visible{outline:3px solid #ffbe57;outline-offset:2px}button:disabled{opacity:.42;cursor:not-allowed}input,select{padding:6px 8px;min-width:0}input[type=range]{accent-color:var(--accent);padding:0;min-width:65px}input[type=number]{appearance:textfield}input[type=number]::-webkit-inner-spin-button{appearance:none}
.app-shell{max-width:1580px;margin:0 auto}.app-header{position:relative;padding:34px 34px 29px;border-bottom:1px solid var(--line);background:#fff}.eyebrow{font-size:.72rem;letter-spacing:.18em;color:var(--accent);font-weight:750}h1{font-size:clamp(1.65rem,2.7vw,2.55rem);font-weight:650;letter-spacing:-.035em;margin:8px 170px 5px 0;line-height:1.15}.app-header p{margin:8px 0 0;color:var(--muted)}.kind-pill{position:absolute;right:34px;top:54px;border:1px solid #b9d9d0;color:var(--accent);border-radius:24px;padding:5px 13px;font-size:.82rem;font-weight:650}.workspace{display:grid;grid-template-columns:265px minmax(0,1fr);align-items:start}.controls{padding:25px 20px;position:sticky;top:0;max-height:100vh;overflow:auto;border-right:1px solid var(--line)}.controls h2{font-size:1rem;margin:0 0 18px}.controls>#q61-reset{width:100%;margin-bottom:8px}.control{margin:20px 0}.control>label{display:block;font-weight:650;font-size:.82rem;margin-bottom:7px}.control-row{display:flex;align-items:center;gap:8px}.control-row>*{flex:1}.control-row>.exact-input{width:78px;flex:0 1 85px}.control select{max-width:100%}.control-row>button{flex:0 0 auto}.control small{display:block;font-size:.73rem;color:var(--muted);margin-top:7px}.exact-input{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.87rem}.layout-box{border-top:1px solid var(--line);padding-top:16px;margin-top:24px;font-size:.8rem}.layout-box p{color:var(--muted);font-size:.75rem}.layout-box svg{max-height:160px;max-width:100%}main{min-width:0;padding:24px}.status{font-size:.82rem;padding:10px 13px;border-left:3px solid var(--accent);background:#e9f4ef;margin:0 0 20px;min-height:43px}.status.refused{border-color:var(--red);background:#fbecec;color:#812727}.panes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}.pane{min-width:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;padding:22px}.pane.wide{grid-column:1/-1}.pane header{margin-bottom:18px}.pane h2{font-size:1.06rem;letter-spacing:-.015em;margin:0 0 5px}.pane header p{font-size:.78rem;color:var(--muted);line-height:1.5;margin:0}.pane h3{font-size:.83rem;margin:20px 0 9px}.pane p{font-size:.83rem}.pane svg{width:100%;height:auto;display:block;overflow:hidden}svg text{font-family:system-ui,sans-serif;font-size:13px;fill:var(--muted)}svg .plot-label{font-size:12px}.axis{stroke:#a8b6c2;stroke-width:1}.guide{stroke:#a6b6bd;stroke-width:1;stroke-dasharray:4 5}.anchor,.dot,.marker{fill:var(--accent)}.handle{fill:#edb453;stroke:#644919;stroke-width:2;cursor:grab;touch-action:none}.handle:active{cursor:grabbing}.matching{stroke:var(--blue);stroke-width:1.5;opacity:.7}.green-text{fill:var(--green);font-size:12px}.red-text{fill:var(--red);font-size:12px}.order-edge{stroke:var(--blue);stroke-width:2}.order-node{fill:#edf4f9;stroke:var(--blue);stroke-width:2}.bar{fill:var(--blue)}.bar.alternate{fill:var(--accent)}.fiber-line{stroke:var(--blue);stroke-width:3}.copy-line{stroke:var(--orange);stroke-width:3}.potential-curve{fill:none;stroke:var(--accent);stroke-width:2.5}.energy-line{stroke:var(--orange);stroke-width:1.5;stroke-dasharray:7 4}.phase-curve{fill:none;stroke:#8faac0;stroke-width:2}.phase-curve.chosen-sheet{stroke:var(--blue);stroke-width:3}.vector{stroke:#95a5b3;stroke-width:1;opacity:.7}.vector-tip{fill:#95a5b3}.geometry-edge{stroke:var(--blue);stroke-width:2}.aligned-plots{max-width:950px;margin:auto}.aligned-plots svg+svg{border-top:1px solid var(--line)}
table{border-collapse:collapse;width:100%;font-size:.84rem}th,td{padding:8px 10px;text-align:center;border-bottom:1px solid #e8edef}thead th{font-size:.75rem;color:var(--muted);font-weight:650;background:#f7f9fa}tbody th{font-weight:600}.table-scroll{overflow:auto}.max-height{max-height:430px}.operation td{padding:2px}.operation td input{width:100%;max-width:52px;text-align:center;border-color:transparent;border-radius:4px;font-family:ui-monospace,monospace;background:#f6f8fa;padding:8px 2px}.operation td input:hover{border-color:var(--blue)}.operation th[data-row]{cursor:grab;padding:0;min-width:55px}.operation th[data-row] svg{width:78px;height:46px;overflow:visible}.operation .grab{color:#94a2ac;font-size:.8rem;padding-left:4px}.incidence.on{color:var(--accent);background:#ecf5f1}.incidence{color:#bec9d0}.marginals{margin:15px 0 22px}.badges{display:flex;gap:7px;flex-wrap:wrap;margin:18px 0 12px}.badge{display:inline-block;border-radius:20px;padding:4px 9px;font-size:.72rem;font-weight:600;white-space:nowrap}.badge.good{background:#eaf4ee;color:#245f42}.badge.warn{background:#fcf0e5;color:#8c451d}.diagnostics code{background:#f2f4f6;padding:2px 5px;border-radius:4px}.diagnostics p{font-size:.78rem}.subtle{color:var(--muted);font-size:.77rem!important}.button-row{display:flex;gap:8px;flex-wrap:wrap}.button-row button{font-size:.77rem}.selected{background:#e8f3ee;border-color:#78a993}dl{display:grid;grid-template-columns:minmax(120px,1fr) minmax(0,1.2fr);font-size:.83rem;gap:12px;margin:20px 0}dt{color:var(--muted)}dd{margin:0;font-family:ui-monospace,monospace;overflow-wrap:anywhere}.predicate-list>div{padding:13px 0;display:flex;justify-content:space-between;gap:10px;border-bottom:1px solid #edf0f3}.predicate-list small{color:var(--muted);margin-left:8px}.task-result{padding:14px;background:#f1f5f7;border-radius:6px}.audit{margin-top:24px;border-top:1px solid var(--line)}details{border-bottom:1px solid var(--line);padding:13px 2px}summary{cursor:pointer;font-size:.83rem;font-weight:600;color:#425568}pre{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.72rem;white-space:pre-wrap;overflow-wrap:anywhere;background:#eaf0f3;padding:14px;border-radius:7px;max-height:450px;overflow:auto}.audit-columns{display:grid;grid-template-columns:1fr 1.6fr;gap:18px}.audit h3{font-size:.82rem}.audit ol{padding-left:23px;font-size:.77rem}.audit li{padding:8px 0;color:var(--muted);overflow-wrap:anywhere}.audit li.failed{color:var(--red)}footer{padding:22px 34px;border-top:1px solid var(--line);font-size:.73rem;color:var(--muted)}
@media(max-width:1100px){.workspace{grid-template-columns:230px minmax(0,1fr)}main{padding:18px}.panes{grid-template-columns:1fr}.pane.wide{grid-column:auto}.app-header{padding:26px}.controls{padding:22px 15px}.kind-pill{right:25px}}@media(max-width:700px){.workspace{display:block}.controls{position:static;max-height:none;border-right:0;border-bottom:1px solid var(--line);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px 18px}.controls h2{grid-column:1/-1;margin-bottom:0}.control{margin:5px 0}.layout-box{display:none}.app-header h1{margin-right:0}.kind-pill{position:static;display:inline-block;margin-top:12px}.audit-columns{grid-template-columns:1fr}.pane{padding:17px}.status{margin-bottom:15px}.panes{gap:15px}footer{padding:20px}.controls>#q61-reset{align-self:start}}
"""


def render(certificate: dict) -> str:
    """Return a complete offline document. This compiler does not certify input."""
    if not isinstance(certificate, dict) or certificate.get('schema') != 'q61/1':
        raise ValueError('Unsupported certificate schema')
    for key in ('source', 'initial_state', 'analysis', 'replay'):
        if key not in certificate:
            raise ValueError(f'Missing certificate field: {key}')
    runtime = Path(__file__).with_name('runtime.js').read_text(encoding='utf-8')
    runtime = runtime.replace('</script', '<\\/script')
    payload = json.dumps(certificate, ensure_ascii=False, separators=(',', ':'))
    # Script-data parsing is independent of JavaScript string parsing.
    payload = payload.replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
    title = html.escape(str(certificate['source'].get('title', certificate['source'].get('id', 'Q61'))))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'">
<title>{title} · Q61</title><style>{CSS}</style></head><body>
<div id="q61-root"></div><noscript>This application requires JavaScript for its exact rational state transitions.</noscript>
<script id="q61-certificate" type="application/json">{payload}</script>
<script>{runtime}</script>
<script>'use strict';window.q61App=Q61.mount(document.getElementById('q61-root'),JSON.parse(document.getElementById('q61-certificate').textContent));</script>
</body></html>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate', type=Path)
    parser.add_argument('-o', '--output', type=Path)
    args = parser.parse_args()
    document = render(json.loads(args.certificate.read_text(encoding='utf-8')))
    if args.output:
        args.output.write_text(document, encoding='utf-8')
    else:
        print(document, end='')


if __name__ == '__main__':
    main()
