#!/usr/bin/env python3
"""Build one self-contained HTML gallery from the generated certified scenes."""
import html
import json
from pathlib import Path

from synth import render_svg


def build(results, destination):
    results=Path(results)
    summaries=json.loads((results/'summary.json').read_text())['inputs']
    parts=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Q55 certified substrate gallery</title>',
    '<style>body{font:15px system-ui;color:#172033;background:#f5f7fb;max-width:1400px;margin:24px auto;padding:0 20px}h1{font-size:30px}h2{font-size:23px}h3{font-size:18px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{padding:9px;text-align:left;border-bottom:1px solid #d9e0ea}th{background:#edf2f7}.input{margin-top:35px;background:white;border:1px solid #d1dbe8;border-radius:10px;padding:22px}.scene{border-top:2px solid #e7edf5;margin-top:25px;padding-top:8px}.drawing{max-height:850px;overflow:auto;border:1px solid #e4e9f2}pre{overflow:auto;font:12px ui-monospace;max-height:500px}.note{line-height:1.55;max-width:1000px}select{font:inherit;padding:7px}nav{position:sticky;top:0;background:#f5f7fb;padding:12px 0;z-index:2}.chips{font:13px ui-monospace;color:#334155}details{margin-top:12px}@media print{nav{display:none}.drawing{max-height:none;overflow:visible}.input{break-before:page}}</style>',
    '<h1>Q55: certified visual substrates from finite tables</h1><p class="note">Each section was generated from the same JSON grammar. The input supplies finite tables and formal tasks. Congruences, quotient products, incidence concepts and distance cuts determine the available scenes. The certificate checker independently verifies mathematical readings, spatial bindings and reported costs. All diagrams and data in this file are embedded; no network access is required.</p>',
    '<p class="note">Probe totals count the declared reader’s cell, edge and coordinate inspections. They do not measure human time. A semantic mark is one node, cell or edge; its text label spells its address. Crossing minima apply to the declared two-layer or convex-order layout class. Every scene below retains all input element identities. Missing signature tables, if any, are counted explicitly.</p>',
    '<nav><label>Input <select id="choice"><option value="all">All</option>']
    for record in summaries:
        name=record['input'];parts.append(f'<option value="{html.escape(name)}">{html.escape(name)}</option>')
    parts.append('</select></label></nav>')
    for record in summaries:
        name=record['input'];bundle=json.loads((results/name/'certificate.json').read_text())
        parts.append(f'<section class="input" data-input="{html.escape(name)}"><h2>{html.escape(name)}</h2>')
        parts.append('<table><thead><tr><th>View</th><th>Marks</th><th>Cells</th><th>Crossings</th><th>Omitted table entries</th><th>Task probe totals</th><th>Pareto tasks</th></tr></thead><tbody>')
        for q,scene in zip(bundle['quality'],bundle['scenes']):
            costs=', '.join('unsupported' if t['unsupported'] else str(sum(t['costs'])) for t in q['tasks'])
            frontier=', '.join(str(c['task']) for c in bundle['comparisons'] if scene['id'] in c['frontier']) or 'none'
            parts.append(f'<tr><td>{scene["id"]}: {html.escape(scene["substrate"])}</td><td>{q["marks"]}</td><td>{q["cells"]}</td><td>{q["crossings"]}</td><td>{q["loss"]["omitted_entries"]}</td><td>{costs}</td><td>{frontier}</td></tr>')
        parts.append('</tbody></table>')
        parts.append('<details><summary>Input identity bindings and task syntax</summary><pre>'+html.escape(json.dumps({'maps':bundle['maps'],'tasks':bundle['tasks']},indent=2))+'</pre></details>')
        parts.append('<details><summary>Structural certificate</summary><pre>'+html.escape(json.dumps(bundle['structural'],indent=2))+'</pre></details>')
        for scene in bundle['scenes']:
            parts.append(f'<div class="scene"><h3>{scene["id"]}: {html.escape(scene["substrate"])}</h3><div class="drawing">{render_svg(scene,bundle)}</div><details><summary>Unlabelled semantic scene and exact coordinates</summary><pre>{html.escape(json.dumps(scene,indent=2))}</pre></details></div>')
        parts.append('</section>')
    parts.append('<script>document.getElementById("choice").addEventListener("change",function(){for(const e of document.querySelectorAll(".input"))e.hidden=this.value!=="all"&&e.dataset.input!==this.value;});</script></html>')
    Path(destination).write_text(''.join(parts),encoding='utf-8')
    return len(summaries)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('results');p.add_argument('destination')
    a=p.parse_args();print(json.dumps({'inputs':build(a.results,a.destination),'gallery':a.destination}))
